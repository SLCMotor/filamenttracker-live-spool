"""Reopen the Phase 5 assembly, test clearance and export prototype solids."""
from hashlib import file_digest
import json
from math import hypot, sqrt
from pathlib import Path

import FreeCAD as App
import Mesh
import MeshPart
import Part

from build_nfc import ASSEMBLY, PHASE4, ROOT, V, world
from validate_packaging import equivalent, measure
from verify_printer_fit import margins, profile, rectangular_bounds

P4_HASH = "6ad22ca94671e9daee6e97b28758359598b0cde77033020594951209d68a1e64"
OUT = ROOT / "validation/nfc-results.json"
EXPORTS = {
    "NFCShell": ("Stationary Case", 10, 0),
    "NFCFixedHousing": ("Fixed PN532 Housing", 5, -90),
    "NFCSlidingCover": ("Sliding NFC Cover", 5, 90),
    "NFCCouponRail": ("Rail Coupon", 5, -90),
    "NFCCouponSlide": ("Slide Coupon", 5, 90),
}
TOL = 0.02


def solid(doc, name):
    obj = doc.getObject(name)
    assert obj and not any(status in obj.State for status in ("Invalid", "Error")), name
    shape = world(obj)
    assert shape.isValid() and len(shape.Solids) == 1, name
    return shape


def no_contact(first, second, minimum=0):
    data = measure(first, second)
    assert data["overlap_mm3"] <= TOL and data["mm"] >= minimum-TOL, data
    return data


def smallest(first, parts):
    return min(no_contact(first, other)["mm"] for other in parts)


def scalar(doc, name):
    return getattr(doc.Layout, name).Value


def basic(doc, g):
    source = App.openDocument(str(PHASE4))
    keys = ("WeighingShell", "MovingCradle", "StationaryFrame", "StopHeadL", "StopHeadR", "MeasuredBar",
            "MeasuredGlass", "MeasuredPi", "BridgeLU", "BridgeLD", "BridgeRU", "BridgeRD",
            "PowerRoute", "Ribbon70", "Ribbon75", "Power70", "Power75", "MaximumSpool", "MinimumSpool", "GPIOBoard", "GPIOTerminals",
            "GPIORibbonPort", "GPIOClearance", "GPIOStandoff1", "GPIOStandoff2", "RearLipBlank")
    checked = []
    for name in keys:
        before = source.getObject(name)
        assert before is not None, name
        a, b = world(before), g(name)
        assert max(a.cut(b).Volume, b.cut(a).Volume) < TOL, name
        checked.append(name)
    assert len(checked) == len(keys), checked
    old = g("WeighingShell")
    case = g("NFCShell")
    cut = old.cut(case)
    equivalent(cut.Volume, old.Volume-case.Volume, TOL)
    assert case.cut(old).Volume < TOL
    assert cut.cut(g("NFCDeckDrills")).Volume < TOL
    assert len(cut.Solids) == 2
    size = [*dimensions(case)[:2], max(g("NFCFixedHousing").BoundBox.ZMax, g("NFCSlidingCover").BoundBox.ZMax)]
    for actual, target in zip(size, (197, 203.6, 113.6)):
        equivalent(actual, target)
    for i in range(1, 3):
        drill = g(f"NFCDeckSpotface{i}")
        floor = drill.BoundBox.ZMax
        pilot = g(f"NFCHousingPilot{i}")
        equivalent(pilot.BoundBox.ZMax - (floor + 10), .75)
    App.closeDocument(source.Name)
    return {"approved_features_compared": checked, "case_change_mm3": round(cut.Volume, 3),
            "stationary_envelope_mm": size, "case_change_location": "two isolated rear-deck bore and spotface cuts"}


def service(doc, g):
    fixed = g("NFCFixedHousing")
    shell = g("NFCShell")
    green = g("NFCSlidingCover")
    core = g("NFCCoverCore")
    bump = g("NFCDetentBump")
    board = g("PN532PCB")
    components = g("PN532Components")
    connect = g("PN532Connector")
    harness = (g("PN532Drop"), g("PN532Harness"))
    screws = tuple(g(f"NFCBoardScrew{i}") for i in (1, 2))
    others = (shell, board, components, connect, *harness, *screws, g("MovingCradle"), g("MeasuredGlass"))
    no_contact(green, fixed)
    no_contact(board, fixed)
    no_contact(g("NFCSeatContour"), shell)
    slide = {}
    detent = {}
    stroke = scalar(doc, "p5Stroke")
    deflection = scalar(doc, "p5DetBump") - scalar(doc, "p5RailPlay") + .07
    for delta in sorted({0, .10, .5, 1, 1.5, *range(2, int(stroke)+1, 2), stroke-1, stroke}):
        translation = V(0, 0, delta)
        moved = core.translated(translation)
        slide[str(delta)] = min(smallest(moved, others), no_contact(moved, fixed)["mm"])
        undeflected = bump.translated(translation)
        interference = measure(undeflected, fixed)["overlap_mm3"]
        elastic = undeflected.translated(V(-deflection, 0, 0))
        no_contact(elastic, fixed)
        smallest(elastic, others)
        detent[str(delta)] = interference
    assert detent["0"] == 0 and max(detent.values()) > .1
    assert core.translated(V(0, 0, stroke)).BoundBox.ZMin > fixed.BoundBox.ZMax

    extraction = {}
    for travel in (0, .25, 1, 2, 4, 8, 12, 20, 30, 45):
        shift = V(0, -travel, 0)
        extraction[str(travel)] = min(smallest(part.translated(shift), (fixed, shell, g("MovingCradle"), g("MeasuredGlass")))
                                      for part in (board, components))
    plug_travel = {str(d): no_contact(connect.translated(V(0, 0, -d)), fixed)["mm"]
                   for d in (0, .5, 1, 2, 3, 4, 5)}
    equivalent(plug_travel["0"], scalar(doc, "p5ConnGap"))
    assert min(plug_travel.values()) >= 1.5 - TOL

    drivers = {}
    for i in (1, 2):
        drivers[f"pcb_{i}"] = smallest(g(f"NFCBoardDriver{i}"),
                                         (fixed, shell, g("MeasuredGlass"), g("MovingCradle"), connect))
        drivers[f"case_{i}"] = smallest(g(f"NFCMountDriver{i}"),
                                          (fixed, shell, g("StationaryFrame"), g("MovingCradle"), *harness))
        no_contact(g(f"NFCMountHead{i}"), shell)
        no_contact(g(f"NFCMountHead{i}"), fixed)
        no_contact(screws[i-1], green, .15)
    tail = {name: smallest(g(name), (fixed, shell, green, g("MovingCradle"), g("MeasuredBar"),
                                   g("StationaryFrame"), g("StopShaftL"), g("StopShaftR"), g("GPIOClearance"),
                                   g("PowerRoute"), g("LoadWire"))) for name in ("PN532Drop", "PN532Harness")}
    assert min(tail.values()) >= 1.05
    return {"cover_lift_mm": stroke, "rigid_cover_sweep_min_mm_at_lift": slide,
            "undetented_bump_overlap_mm3_at_lift": detent, "detent_clearance_allowance_deflection_mm": round(deflection, 3),
            "pcb_slide_toward_front_mm_and_min_clearance": extraction, "plug_downward_mm_and_min_clearance": plug_travel,
            "driver_access_min_mm": drivers, "static_harness_min_gap_mm": tail,
            "installed_case_to_housing_mm": no_contact(shell, fixed)["mm"],
            "installed_cover_to_pcb_mm": no_contact(green, board)["mm"],
            "installed_cover_to_head_min_mm": min(smallest(green, screws), .15)}


def motion(doc, g):
    fixed, green = g("NFCFixedHousing"), g("NFCSlidingCover")
    stops = (g("StopHeadL"), g("StopHeadR"))
    cable = (g("PN532Drop"), g("PN532Harness"))
    cradle = g("MovingCradle")
    nominal = {}
    disturbed = {}
    pivot = V(0, 168, 26.5)
    for name in ("MaximumSpool", "MinimumSpool"):
        spool = g(name)
        nominal[name] = smallest(spool, (fixed, green))
        equivalent(nominal[name], 1.5)
        samples = []
        for shift_x in (-5, 0, 5):
            for pitch in (-.35, 0, .35):
                rolled = spool.copy()
                rolled.rotate(pivot, V(1, 0, 0), pitch)
                rolled.translate(V(shift_x, .30, -.40))
                samples.append(smallest(rolled, (fixed, green)))
        disturbed[name] = min(samples)
        for lift in (5, 15, 30, 50, 80, 120, 180):
            smallest(spool.translated(V(0, 0, lift)), (fixed, green, *cable))
    nominal["MovingCradle"] = smallest(cradle, (fixed, green, *cable))
    interactions = []
    for pitch in (-.35, 0, .35):
        for roll in (-.35, 0, .35):
            moved = cradle.copy()
            moved.rotate(pivot, V(1, 0, 0), pitch)
            moved.rotate(pivot, V(0, 1, 0), roll)
            moved.translate(V(.30, .25, -.40))
            interactions.append(smallest(moved, (fixed, green, *cable)))
    disturbed["MovingCradle"] = min(interactions)
    assert min(disturbed.values()) > .45
    for obj in stops:
        equivalent(no_contact(obj, cradle)["mm"], scalar(doc, "stopTrial"))
    trial = cradle.translated(V(0, 0, -scalar(doc, "stopTrial")))
    assert min(smallest(trial, (stop,)) for stop in stops) < TOL
    stop_screen = smallest(trial, (fixed, green, *cable))
    return {"nominal_min_mm": nominal, "disturbed_min_mm": disturbed,
            "spool_placement_tests": "120 and 180 mm vertical lift plus intermediate samples, Ø200 and Ø140",
            "dummy_drop_stop_setting_mm": scalar(doc, "stopTrial"), "minimum_nfc_gap_at_stop_mm": stop_screen,
            "input_sensitivities": "spools ±5 X, +0.30 rear, −0.40 Z, ±0.35° pitch; cradle +0.30 X, +0.25 Y, −0.40 Z, ±0.35° pitch/roll"}


def antenna(doc, g):
    tag_z = scalar(doc, "tagZ")
    flange = scalar(doc, "spoolRear")
    cover = scalar(doc, "p5Front")
    skin = scalar(doc, "p5Face")
    front = scalar(doc, "p5BoardY")
    copper = scalar(doc, "p5TraceDepth")
    recess = scalar(doc, "p5TagInset")
    trace_bounds = g("PN532Antenna").BoundBox
    tag_bounds = g("PN532Tag").BoundBox
    screw_distance = smallest(g("PN532Antenna"), tuple(g(f"NFCBoardScrew{i}") for i in (1, 2)))
    equivalent(trace_bounds.Center.z, tag_z)
    equivalent(trace_bounds.Center.x, tag_bounds.Center.x)
    equivalent(g("MaximumSpool").BoundBox.ZMin + 48, tag_z)
    equivalent(trace_bounds.YMin, front + copper)
    equivalent(tag_bounds.YMax, flange - recess)
    logo_floor = skin-scalar(doc, "p5Mark")
    assert logo_floor >= .95 - TOL
    return {"tag_and_estimated_band_center_z_mm": tag_z, "spool_air_mm": cover-flange,
            "cover_mm": skin, "cover_min_at_symbol_mm": logo_floor, "cover_to_laminate_mm": front-cover-skin,
            "provisional_copper_depth_mm": copper, "placeholder_tag_recess_mm": recess,
            "tag_to_near_trace_mm_before_unknown_recess": round(front+copper-flange, 3),
            "modeled_head_to_perimeter_band_min_mm": screw_distance,
            "hole_diagonal_from_approximate_offsets_mm": round(hypot(scalar(doc, "p5HoleDX"), scalar(doc, "p5HoleDZ")), 3)}


def trial(doc, g):
    params = {
        "p5PcbW": "41.2 mm", "p5PcbH": "42.5 mm", "p5HoleDX": "26 mm", "p5HoleDZ": "26.3 mm",
        "p5HoleMidX": "0.25 mm", "p5BossOD": "6.2 mm", "p5TraceX": "0.35 mm", "p5TraceZ": "=-0.2 mm",
        "p5Face": "1.24 mm", "p5Air": "1.54 mm", "p5ConnGap": "1.55 mm", "p5RailPlay": "0.32 mm",
        "p5RailBackPlay": "0.3 mm", "p5DetBump": "0.64 mm",
    }
    sheet = doc.Layout
    cells = {key: sheet.getCellFromAlias(key) for key in params}
    before = {key: sheet.getContents(cell) for key, cell in cells.items()}
    for key, value in params.items():
        sheet.set(cells[key], value)
    doc.recompute(None, True)
    assert "Invalid" not in sheet.State, sheet.getStatusString()
    for name in (*EXPORTS, "PN532PCB", "PN532Connector", "PN532Antenna"):
        solid(doc, name)
    equivalent(g("PN532Antenna").BoundBox.Center.z, scalar(doc, "tagZ"))
    equivalent(g("PN532PCB").BoundBox.Center.x, -.35)
    equivalent(g("PN532Connector").distToShape(g("NFCFixedHousing"))[0], 1.55)
    no_contact(g("NFCSlidingCover"), g("NFCFixedHousing"))
    for alias, value in before.items():
        sheet.set(cells[alias], value)
    doc.recompute(None, True)
    return params


def dimensions(shape):
    bb = shape.BoundBox
    return [round(x, 3) for x in (bb.XLength, bb.YLength, bb.ZLength)]


def fabrication(g):
    profiles = Path("C:/Program Files/Bambu Studio/resources/profiles/BBL/machine")
    cfg = profile(profiles, "Bambu Lab X2D")
    bed, aux = [rectangular_bounds(s.split(",")) for s in cfg["extruder_printable_area"]]
    assert not cfg.get("bed_exclude_area")
    report = {"X2D_profile": "Bambu Lab X2D 0.4 nozzle", "left_plate_bounds_mm": bed,
              "aux_plate_bounds_mm": aux, "parts": {}}
    for key, (label, brim, angle) in EXPORTS.items():
        src = g(key)
        work = src.copy()
        if angle:
            work.rotate(V(), V(1, 0, 0), angle)
        bb = work.BoundBox
        work.translate(V(-bb.XMin, -bb.YMin, -bb.ZMin))
        step, stl = (ROOT / f"exports/{folder}/Phase 5 - {label}.{suffix}"
                     for folder, suffix in (("STEP", "step"), ("STL", "stl")))
        step.parent.mkdir(parents=True, exist_ok=True)
        stl.parent.mkdir(parents=True, exist_ok=True)
        src.exportStep(str(step))
        MeshPart.meshFromShape(Shape=work, LinearDeflection=.045, AngularDeflection=.12, Relative=False).write(str(stl))
        back, mesh = Part.read(str(step)), Mesh.Mesh(str(stl))
        assert back.isValid() and len(back.Solids) == 1 and mesh.isSolid(), label
        equivalent(src.Volume, back.Volume, .2)
        for axis in "XYZ":
            equivalent(getattr(mesh.BoundBox, axis+"Length"), getattr(work.BoundBox, axis+"Length"), .06)
        w, depth, height = dimensions(work)
        gaps = []
        for bounds, max_height in ((bed, 260), (aux, 256)):
            x, y = (bounds[0]+bounds[2])/2, (bounds[1]+bounds[3])/2
            edges = margins((x-w/2-brim,y-depth/2-brim,x+w/2+brim,y+depth/2+brim),bounds)
            assert min(edges) > 0 and height < max_height, label
            gaps.append(round(min(edges), 3))
        report["parts"][key] = {"model_xyz_mm": dimensions(src), "print_xyz_mm": [w,depth,height], "brim_mm": brim,
                                 "brim_xy_mm": [w+2*brim,depth+2*brim], "plate_edge_gap_left_and_aux_mm": gaps,
                                 "stl_facets": mesh.CountFacets}
    return report


def run():
    with PHASE4.open("rb") as original:
        assert file_digest(original, "sha256").hexdigest() == P4_HASH
    doc = App.openDocument(str(ASSEMBLY))
    doc.recompute(None, True)
    for obj in doc.Objects:
        assert not any(s in obj.State for s in ("Invalid", "Error")), (obj.Name, obj.getStatusString())
    for name in (*EXPORTS, "PN532PCB", "MovingCradle", "StationaryFrame", "PN532Drop", "PN532Harness"):
        solid(doc, name)

    def g(name):
        return world(doc.getObject(name))

    result = {
        "baseline": basic(doc, g), "service": service(doc, g), "isolation": motion(doc, g),
        "antenna": antenna(doc, g), "parameter_recompute": trial(doc, g), "fabrication": fabrication(g),
    }
    OUT.write_text(json.dumps(result, indent=2, sort_keys=True)+"\n", encoding="utf-8")
    App.closeDocument(doc.Name)
    print(f"PASS {OUT}")


if __name__ == "__main__":
    run()
