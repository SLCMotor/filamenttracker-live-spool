from pathlib import Path
from hashlib import sha256
from collections import defaultdict
import json
import re
import xml.etree.ElementTree as ET
from zipfile import ZipFile

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "references"
OUTPUT = ROOT / "cad" / "reference"
NS = "{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}"
PRODUCTION = "{http://schemas.microsoft.com/3dmanufacturing/production/2015/06}"
FACET = np.dtype([("normal", "<f4", (3,)), ("vertices", "<f4", (3, 3)), ("tag", "<u2")])
OBJECTS = {2: 1, 4: 2, 6: 3, 7: 4, 9: 5, 11: 6}


def stl(path):
    count = np.fromfile(path, offset=80, dtype="<u4", count=1).item()
    if path.stat().st_size != 84 + count * FACET.itemsize:
        raise ValueError(f"Invalid binary STL length: {path.name}")
    return np.fromfile(path, offset=84, dtype=FACET)["vertices"]


def bounds(points):
    points = points.reshape(-1, 3)
    lower, upper = points.min(axis=0), points.max(axis=0)
    return {"min": lower.tolist(), "max": upper.tolist(), "size": (upper - lower).tolist()}


def transform(points, serialized):
    matrix = np.fromstring(serialized, sep=" ")
    if len(matrix) != 12:
        raise ValueError(f"3MF transform requires 12 elements: {serialized}")
    return points @ matrix[:9].reshape(3, 3) + matrix[9:]


def native_vertices(package, path):
    # Bambu model files store one vertex or triangle per line.
    vertices = []
    triangle_count = 0
    with package.open(path.lstrip("/")) as stream:
        for line in stream:
            line = line.strip()
            if line.startswith(b"<vertex "):
                vertices.append([float(x) for x in re.findall(rb'[xyz]="([^"]+)"', line)])
            elif line.startswith(b"<triangle "):
                triangle_count += 1
    points = np.array(vertices)
    if points.ndim != 2 or points.shape[1] != 3 or not triangle_count:
        raise ValueError(f"Unexpected Bambu mesh layout: {path}")
    return points, triangle_count


def sections(triangles, axis, value):
    coordinates = triangles[:, :, axis]
    selected = triangles[(coordinates.min(axis=1) < value) & (coordinates.max(axis=1) > value)]
    starts = selected.reshape(-1, 3)
    ends = np.roll(selected, -1, axis=1).reshape(-1, 3)
    offsets = starts[:, axis] - value
    other_offsets = ends[:, axis] - value
    crossings = (offsets < 0) != (other_offsets < 0)
    fraction = offsets[crossings] / (offsets[crossings] - other_offsets[crossings])
    hits = starts[crossings] + fraction[:, None] * (ends[crossings] - starts[crossings])
    return hits.reshape(-1, 2, 3)


def crossings(segments, axis, coordinate):
    offsets = segments[:, :, axis] - coordinate
    cut = segments[offsets[:, 0] * offsets[:, 1] < 0]
    fraction = (coordinate - cut[:, 0, axis]) / (cut[:, 1, axis] - cut[:, 0, axis])
    return np.unique(np.round(cut[:, 0, 1-axis] + fraction * (cut[:, 1, 1-axis] - cut[:, 0, 1-axis]), 3))


def contours(segments):
    # Weld section endpoints within the output reporting precision.
    points, reverse = np.unique(segments.reshape(-1, 2).round(2), axis=0, return_inverse=True)
    first, second = reverse.reshape(-1, 2).T
    graph = coo_matrix((np.ones(len(first)), (first, second)), shape=(len(points), len(points)))
    _, clusters = connected_components(graph, directed=False)
    groups = defaultdict(list)
    for cluster, point in zip(clusters, points):
        groups[cluster].append(point)
    result = []
    for group in groups.values():
        points = np.array(group)
        lo, hi = points.min(axis=0), points.max(axis=0)
        if len(points) > 5 and ((hi - lo) > 0.45).all():
            result.append({"center": ((lo + hi) / 2).round(3).tolist(), "size": (hi - lo).round(3).tolist()})
    return sorted(result, key=lambda contour: contour["center"])


def display_plane(body):
    edge_a = body[:, 1] - body[:, 0]
    edge_b = body[:, 2] - body[:, 0]
    cross = np.cross(edge_a, edge_b)
    lengths = np.linalg.norm(cross, axis=1)
    keep = lengths > 0.0001
    normal = cross[keep] / lengths[keep, None]
    # Upward-facing inclined facets on the front half. Weight by area to
    # distinguish broad seating surfaces from rounded trim tessellation.
    centers = body[keep].mean(axis=1)
    select = (
        (abs(normal[:, 0]) < 0.0002) & (normal[:, 1] < -0.3)
        & (normal[:, 2] > 0.6) & (centers[:, 1] < 165)
    )
    nz = normal[select, 2]
    angles = np.degrees(np.arccos(np.clip(nz, 0, 1)))
    buckets = np.round(angles, 2)
    dominant = max(np.unique(buckets), key=lambda k: lengths[keep][select][buckets == k].sum())
    selected = select.nonzero()[0][buckets == dominant]
    direction = np.average(normal[selected], axis=0, weights=lengths[keep][selected])
    direction /= np.linalg.norm(direction)
    levels = centers[selected] @ direction
    planes = {}
    for level, area in zip(np.round(levels, 2), lengths[keep][selected] / 2):
        planes[float(level)] = planes.get(float(level), 0) + float(area)
    return float(np.degrees(np.arccos(direction[2]))), sorted(planes.items(), key=lambda p:p[1], reverse=True)[:10]


def plot_sections(plots, filename, title):
    figure, axes = plt.subplots(2, 2, figsize=(12, 9), layout="constrained")
    figure.suptitle(title, fontsize=18, fontweight="bold")
    for ax, plot in zip(axes.flat, plots):
        title, lines, dims, labels = plot
        for segments, color in lines:
            ax.add_collection(LineCollection(segments, colors=color, linewidths=0.65))
        ax.autoscale()
        ax.set_aspect("equal")
        ax.set_title(title)
        ax.set_xlabel(labels[0] + " (mm)")
        ax.set_ylabel(labels[1] + " (mm)")
        ax.grid(alpha=0.2)
        if dims:
            ax.update_datalim([point for start, end, _, shift in dims
                               for point in (start, end, (np.asarray(start) + end) / 2 + shift)])
            ax.autoscale_view()
        for start, end, label, shift in dims:
            ax.annotate("", end, start, arrowprops={"arrowstyle":"<->", "color":"#ba3900"})
            middle = (np.asarray(start) + end) / 2 + shift
            ax.text(*middle, label, color="#9d3400", ha="center", va="center", fontsize=9,
                    bbox={"fc":"white", "ec":"none", "alpha":0.9})
    figure.savefig(OUTPUT / filename, dpi=165)
    plt.close(figure)


def report():
    paths = sorted(SOURCE.rglob("*.stl"))
    meshes = {int(path.name.split("_")[1]): stl(path) for path in paths}
    files = {}
    for path in [*paths, *SOURCE.glob("*.3mf")]:
        files[path.relative_to(SOURCE).as_posix()] = sha256(path.read_bytes()).hexdigest()
    meta = {}
    with ZipFile(next(SOURCE.glob("*.3mf"))) as package:
        root = ET.fromstring(package.read("3D/3dmodel.model"))
        if root.get("unit") != "millimeter":
            raise ValueError("Expected millimeter units")
        settings = ET.fromstring(package.read("Metadata/model_settings.config"))
        objects = {int(o.get("id")): o for o in root.findall(f"{NS}resources/{NS}object")}
        build = {int(item.get("objectid")): item for item in root.findall(f"{NS}build/{NS}item")}
        arrange = {int(item.get("object_id")): item for item in settings.findall("assemble/assemble_item")
                   if item.get("instance_id") == "0"}
        native_tray = None
        for object_id, index in OBJECTS.items():
            part = objects[object_id].find(f"{NS}components/{NS}component")
            points, faces = native_vertices(package, part.get(f"{PRODUCTION}path"))
            points = transform(points, part.get("transform"))
            assembled = transform(points, arrange[object_id].get("transform"))
            placed = transform(points, build[object_id].get("transform"))
            triangles = meshes[index]
            zero_area = (np.linalg.norm(np.cross(triangles[:, 1]-triangles[:, 0],
                                                  triangles[:, 2]-triangles[:, 0]), axis=1) == 0).sum()
            stl_bounds = bounds(triangles)
            placed_bounds = bounds(placed)
            if faces != len(triangles) or not all(np.allclose(stl_bounds[k], placed_bounds[k], atol=0.001)
                                                 for k in ("min", "max")):
                raise ValueError(f"STL and 3MF print placements disagree for {index}")
            meta[index] = {"stl_bounds": stl_bounds, "faces": faces, "zero_area_facets": int(zero_area),
                           "local_3mf_bounds": bounds(points), "build_3mf_bounds": placed_bounds,
                           "arrange_3mf_bounds": bounds(assembled)}
            if index == 1:
                matrix = np.fromstring(build[object_id].get("transform"), sep=" ")
                native_tray = (triangles - matrix[9:]) @ np.linalg.inv(matrix[:9].reshape(3, 3))
        licensing = next(e.text for e in root.findall(f"{NS}metadata") if e.get("name") == "License")
    angle, planes = display_plane(meshes[5])
    body, base = meshes[5], meshes[6].copy()
    body_section = sections(body, 0, 147.501)[:, :, 1:]
    base[:, :, 0] -= 413.5
    body_bottom = sections(body, 2, 8.13)[:, :, :2]
    base_footprint = sections(base, 2, 1.17)[:, :, :2]
    retainer = sections(meshes[3], 2, 1.2)[:, :, :2]
    nfc = sections(meshes[2], 2, 9.3)[:, :, :2]
    tray = sections(native_tray, 0, 0.137)[:, :, 1:]
    arc_points = tray.reshape(-1, 2)
    arc_points = arc_points[(abs(arc_points[:, 0]) > 18) & (abs(arc_points[:, 0]) < 56) & (arc_points[:, 1] > -10)]
    fit = np.linalg.lstsq(np.column_stack((2 * arc_points, np.ones(len(arc_points)))),
                         np.sum(arc_points ** 2, axis=1), rcond=None)[0]
    tray_radius = float(np.sqrt(fit[-1] + fit[:2] @ fit[:2]))
    nfc_angle = np.deg2rad(47)
    nfc_s, nfc_c = np.sin(nfc_angle), np.cos(nfc_angle)
    nfc_aligned = nfc @ np.array([[nfc_c, -nfc_s], [nfc_s, nfc_c]])
    load_boss = sections(base, 2, 7.13)[:, :, :2]
    bottom_holes = [p for p in contours(body_bottom) if np.allclose(p["size"], (2.2, 2.2), atol=0.03)]
    base_holes = [p for p in contours(base_footprint) if np.allclose(p["size"], (5.5, 5.5), atol=0.03)]
    shift_y = np.median(np.array([p["center"] for p in bottom_holes])[:, 1]
                        - np.array([p["center"] for p in base_holes])[:, 1])
    s, c = np.sin(np.deg2rad(angle)), np.cos(np.deg2rad(angle))
    rotation = np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    inclined = body @ rotation
    seat = sections(inclined, 2, -19.35)[:, :, :2]
    opening = sections(inclined, 2, -21.34)[:, :, :2]
    opening_center = (147.501, 116.123)
    pocket_x = crossings(seat, 1, opening_center[1])
    pocket_y = crossings(seat, 0, opening_center[0])
    throat_x = crossings(opening, 1, opening_center[1])
    throat_y = crossings(opening, 0, opening_center[0])
    base_results = []
    for shift_z in (0, 3):
        registered = (base + np.array([0, shift_y, shift_z])) @ rotation
        base_center = sections(registered, 0, opening_center[0])[:, :, 1:]
        base_results.append({"Z_shift": shift_z, "normals_at_face_axis_88_123":
                             crossings(base_center, 0, 88.123).tolist()})
    plot_sections([
        ("Main body, center section", [(body_section, "#154e70")],
         [((58.2,-4),(261.8,-4),"203.60",(0,-3)), ((268,0),(268,113.6),"113.60",(0,0))],
         ("Front to rear Y", "Height Z")),
        ("Display seat and recessed throat", [(seat, "#154e70"), (opening, "#278861")],
         [((pocket_x[1],53),(pocket_x[2],53),"193.00",(0,-4)),
          ((147.5,throat_y[1]),(147.5,throat_y[2]),"102.00",(0,0))],
         ("Width X", "Up display face")),
        ("Main body above bottom", [(body_bottom, "#154e70")],
         [((49,265),(246,265),"197.00",(0,4))], ("Width X","Front to rear Y")),
        ("Base plate, counterbores and recesses", [(base_footprint, "#154e70")],
         [((51.3,256),(243.7,256),"192.40",(0,4)), ((45,67.925),(45,252.075),"184.15",(0,0))],
         ("Width X", "Front to rear Y before registration")),
    ], "T-Scale sections.png", "7-inch T-Scale | Local mesh review")
    plot_sections([
        ("Display retainer, plane of through holes", [(retainer, "#154e70")],
         [((83.48,63),(209.68,63),"126.20 pitch",(0,4))], ("Width X", "Print Y")),
        ("Load cell support and screw holes", [(load_boss, "#154e70")],
         [((194.89,215),(209.89,215),"15.00 pitch",(0,1.5))], ("Body width X", "Base print Y")),
        ("Cradle profile, native width center", [(tray, "#154e70")],
         [], ("Across cradle", "Height")),
        ("NFC cover, straight-wall section", [(nfc_aligned - [14.365, -323.875], "#154e70")],
         [((-22.55,-9),(22.55,-9),"≈45.1 interior",(0,-2))], ("Along pocket", "Across pocket")),
    ], "T-Scale hardware interfaces.png", "7-inch T-Scale | Hardware interface sections")
    results = {"files": files, "objects": meta, "license_metadata": licensing,
               "angle_degrees": angle, "display_surface_plane_levels_and_areas": planes,
               "display_pocket_mm": [float(pocket_x[2] - pocket_x[1]), float(pocket_y[2] - pocket_y[1])],
               "display_throat_mm": [float(throat_x[2] - throat_x[1]), float(throat_y[2] - throat_y[1])],
               "body_holes": bottom_holes, "base_counterbores": base_holes,
               "base_registration_xy": [-413.5, float(shift_y)], "base_normal_ray": base_results,
               "retainer_contours": contours(retainer), "nfc_contours_aligned": contours(nfc_aligned),
               "tray_seating_radius_mm": tray_radius,
               "load_boss_contours": contours(load_boss)}
    (OUTPUT / "mesh-results.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    report()
