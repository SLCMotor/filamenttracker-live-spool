"""Verify the exported case and a 10 mm brim against installed Bambu Studio profiles."""
import argparse
import json
from math import hypot
from pathlib import Path

import FreeCAD  # Initializes FreeCAD's bundled modules before reading the mesh.
import Mesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

from build_enclosure import ROOT

OFFICIAL = {
    "X2D, left nozzle": 260,
    "X2D, auxiliary or both": 256,
    "X1 Carbon": 256,
    "P1S": 256,
}
CANDIDATES = (
    ("X2D, left nozzle", "Bambu Lab X2D", 0, (128, 128)),
    ("X2D, auxiliary or both", "Bambu Lab X2D", 1, (138.25, 128)),
    ("X1 Carbon", "Bambu Lab X1 Carbon", None, (131, 131)),
    ("P1S", "Bambu Lab P1S", None, (131, 131)),
)
BRIM = 10.0
OUT = ROOT / "cad/assemblies/phase3-views/18 Printer build area.png"


def profile(folder, model):
    settings = {}
    stem = f"{model} 0.4 nozzle"
    visited = set()
    while stem:
        if stem in visited:
            raise ValueError(f"Circular profile inheritance: {stem}")
        visited.add(stem)
        data = json.loads((folder / f"{stem}.json").read_text(encoding="utf-8-sig"))
        for key, value in data.items():
            settings.setdefault(key, value)
        stem = data.get("inherits")
    return settings


def rectangular_bounds(raw):
    points = tuple(tuple(float(n) for n in item.strip().split("x")) for item in raw)
    xs, ys = zip(*points)
    bounds = min(xs), min(ys), max(xs), max(ys)
    x1, y1, x2, y2 = bounds
    if set(points) != {(x1, y1), (x1, y2), (x2, y1), (x2, y2)}:
        raise ValueError(f"Check non-rectangular profile manually: {points}")
    return bounds


def margins(a, b):
    return tuple(a[i] - b[i] if i < 2 else b[i] - a[i] for i in range(4))


def gap(a, b):
    dx = max(a[0] - b[2], b[0] - a[2], 0)
    dy = max(a[1] - b[3], b[1] - a[3], 0)
    if not (dx or dy):
        raise ValueError("Brim intersects a printer exclusion")
    return hypot(dx, dy)


def build_result(folder, shell_size):
    w, d, h = shell_size
    results = {}
    for key, model, tool, (x, y) in CANDIDATES:
        cfg = profile(folder, model)
        raw_area = cfg["printable_area"] if tool is None else cfg["extruder_printable_area"][tool].split(",")
        bed = rectangular_bounds(raw_area)
        height = float(cfg["printable_height"] if tool is None else cfg["extruder_printable_height"][tool])
        conservative_height = min(height, OFFICIAL[key])
        raw_exclusions = cfg.get("bed_exclude_area", [])
        exclusions = [] if not raw_exclusions else [rectangular_bounds(raw_exclusions)]
        brim_bounds = (x - w/2 - BRIM, y - d/2 - BRIM, x + w/2 + BRIM, y + d/2 + BRIM)
        edges = margins(brim_bounds, bed)
        exclusion_gaps = [gap(brim_bounds, exclusion) for exclusion in exclusions]
        assert min(edges) > 0 and conservative_height > h, key
        results[key] = {
            "profile": f"{model} 0.4 nozzle", "bed_xy_bounds_mm": bed,
            "keepouts_xy_bounds_mm": exclusions, "height_limit_mm": conservative_height,
            "shell_center_xy_mm": (x,y), "brim_xy_bounds_mm": brim_bounds,
            "edge_gaps_left_front_right_rear_mm": edges, "keepout_gaps_mm": exclusion_gaps,
            "height_gap_mm": conservative_height - h,
        }
    return results


def draw(results, size):
    fig, axes = plt.subplots(1,3,figsize=(13.8,6.8),facecolor="white")
    fig.subplots_adjust(left=.065,right=.98,top=.77,bottom=.15,wspace=.28)
    fig.text(.062,.935,"Shell and 10 mm brim fit",fontsize=24,fontweight="bold",color="#1d3038")
    fig.text(.062,.88,"Stock Bambu Studio 0.4 mm profiles  •  matte black PETG in the X2D left nozzle",
             fontsize=11,color="#425861")
    for ax, (name, entry) in zip(axes,((key,results[key]) for key in ("X2D, left nozzle","X1 Carbon","P1S"))):
        a,b,c,d=entry["bed_xy_bounds_mm"]
        ax.add_patch(Rectangle((a,b),c-a,d-b,facecolor="#f3f7f8",edgecolor="#365159",lw=1.6))
        ox,oy,ex,ey=entry["brim_xy_bounds_mm"]
        ax.add_patch(Rectangle((ox,oy),ex-ox,ey-oy,facecolor="#d1edd9",edgecolor="#2c7550",lw=1.4))
        ax.add_patch(Rectangle((ox+BRIM,oy+BRIM),size[0],size[1],facecolor="#3f535b",edgecolor="#25383f"))
        for x1,y1,x2,y2 in entry["keepouts_xy_bounds_mm"]:
            ax.add_patch(Rectangle((x1,y1),x2-x1,y2-y1,facecolor="#f39779",edgecolor="#a54029",hatch="///"))
        ax.set(xlim=(-6,262),ylim=(-6,262),aspect="equal",xlabel="X  (mm)",ylabel="Y  (mm)",title=name)
        label = f"Smallest plate-edge gap {min(entry['edge_gaps_left_front_right_rear_mm']):.1f} mm"
        if entry["keepout_gaps_mm"]:
            label += f"\nCorner exclusion gap {min(entry['keepout_gaps_mm']):.1f} mm"
        ax.text(.5,-.25,label,transform=ax.transAxes,ha="center",fontsize=9,color="#394f55")
    fig.text(.062,.035,"DARK  CASE     GREEN  BRIM ENVELOPE     HATCHED  STOCK PROFILE EXCLUSION",
             fontsize=9,color="#425861")
    fig.savefig(OUT,dpi=160)
    plt.close(fig)


def run(folder):
    mesh = Mesh.Mesh(str(ROOT / "exports/STL/Phase 3 - MainEnclosure.stl"))
    assert mesh.isSolid()
    b = mesh.BoundBox
    measured = [b.XLength,b.YLength,b.ZLength]
    assert abs(measured[0]-197)<.06 and abs(measured[1]-203.6)<.06
    # Outward rounding preserves a conservative estimate for the comparison.
    from math import ceil
    size = [ceil((value-0.00002)*100)/100 for value in measured]
    results = build_result(folder,size)
    output={"case_export_bounds_mm": measured, "conservative_shell_size_mm":size,
            "brim_per_side_mm":BRIM, "footprint_including_brim_mm":[size[0]+2*BRIM,size[1]+2*BRIM],
            "profiles":results}
    (ROOT / "validation/phase3-printer-fit.json").write_text(json.dumps(output,indent=2)+"\n",encoding="utf-8")
    draw(results,size)
    for name,entry in results.items():
        print(name, 'min edge', round(min(entry["edge_gaps_left_front_right_rear_mm"]),3),
              'physical keepout clearance', [round(g,3) for g in entry["keepout_gaps_mm"]],
              'height gap',round(entry["height_gap_mm"],3))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--profile-dir",type=Path,default=Path("C:/Program Files/Bambu Studio/resources/profiles/BBL/machine"))
    run(parser.parse_args().profile_dir)
