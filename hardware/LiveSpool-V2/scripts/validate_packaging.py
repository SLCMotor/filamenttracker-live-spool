"""Geometry, scenario, fit and source-integrity checks for Phase 2."""
from hashlib import file_digest
from itertools import combinations
import json
from math import asin, cos, degrees, isclose
from zipfile import ZipFile

import FreeCAD as App
from build_packaging import LOCAL, MODEL, ROOT, SOURCE, C, S, V, bounds, world

OUTPUT = ROOT / "validation" / "packaging-results.json"
OLD_LOCAL = ROOT / "cad/reference/T-Scale Original - LOCAL.FCStd"
IMMUTABLE = {
    SOURCE: "a1497a7f84ab83ca6fd8fb28acc34ee1b912525fd383403aa9c44b62bc7603e4",
    OLD_LOCAL: "47357e88521c57932adeb2fa6138af0bb5af3afac5a256090c74a129f81f6bc3",
}
CONTACT = [
    ("LoadCell", "FixedSupport"), ("LoadCell", "MovingSaddle"), ("CradleSurface", "MovingSaddle"),
    ("MaximumSpool", "CradleSurface"), ("MinimumSpool", "CradleSurface"),
    ("MaximumSpool", "RearAxialStop"), ("MinimumSpool", "RearAxialStop"),
]
CLEARANCE = [
    ("PiStack", "Floor"), ("PiStack", "LoadCell"), ("PiStack", "CradleSurface"), ("PiStack", "MaximumSpool"),
    ("DisplayGlass", "MaximumSpool"), ("DisplayGlass", "MinimumSpool"),
    ("MaximumSpool", "NFCSkin"), ("MinimumSpool", "NFCSkin"), ("CradleSurface", "NFCSkin"),
    ("RearAxialStop", "NFCSkin"), ("NFCPlug", "NFCRear"), ("FixedSupport", "MovingSaddle"),
    ("GPIOStandoff1", "CradleSurface"), ("GPIOStandoff2", "CradleSurface"),
    ("GPIOClearance", "CradleSurface"), ("GPIOClearance", "MaximumSpool"),
    ("RibbonFold", "Floor"), ("RibbonFold", "LoadCell"), ("RibbonFold", "CradleSurface"),
    ("OptimizedPower", "Floor"), ("OptimizedPower", "CradleSurface"), ("PowerRoute", "Floor"),
    ("PowerRoute", "GPIOClearance"), ("RibbonRoute", "PowerRoute"), ("ADCGPIO", "FixedSupport"),
    ("RibbonRoute", "FixedSupport"), ("RibbonRoute", "ADCGPIO"), ("USBRoute", "PiStack"),
    ("NFCWireRun", "CradleSurface"), ("NFCWireRun", "FlexUnderBar"), ("LoadWire", "FlexUnderBar"),
    ("RibbonRoute", "FlexUnderBar"), ("ADCGPIO", "FlexUnderBar"),
    ("FanReservation", "RibbonFold"), ("FanReservation", "RibbonRoute"), ("FanReservation", "OptimizedPower"),
    ("MidChannel", "CradleSurface"), ("MidChannel", "LoadCell"), ("MidChannel", "RibbonRoute"),
    ("DisplayLift", "Floor"), ("DisplayLift", "CradleSurface"), ("DisplayLift", "MaximumSpool"),
    ("DriverGPIO", "PowerRoute"), ("DriverGPIO", "RibbonRoute"), ("DriverADC", "LoadWire"),
    *[(f"DisplayTool{i}", "Floor") for i in range(1, 5)],
    *[(f"M4Approach{i}", f"Pad{i}") for i in range(1, 5)],
    ("LowerPowerSensitivity", "Floor"),
]

SYSTEM = ("DisplayFrame", "DisplayGlass", "PiStack", "LoadCell", "FixedSupport", "MovingSaddle", "CradleSurface",
          "FrontAxialStop", "RearAxialStop", "NFCBoard", "NFCPlug", "NFCSkin", "NFCRear", "GPIOBoard",
          "GPIORibbonPort", "GPIOTerminals", "ADC", "Floor")
CRITICAL_ROUTES = [
    ("PowerRoute", "GPIOClearance"), ("RibbonRoute", "PowerRoute"), ("RibbonRoute", "ADCGPIO"),
    ("ADCGPIO", "FixedSupport"), ("RibbonFold", "CradleSurface"), ("RibbonRoute", "FixedSupport"),
]
RELEASE_BLOCKERS = ("Floor", "LoadCell", "CradleSurface", "NFCBoard", "NFCSkin")
SOURCE_SIZES = ((107.806, 121.191, 83.8), (40.154, 42.165, 66.454), (192.6, 12, 4),
                (192.6, 12, 4), (197, 203.60124, 113.6), (192.4, 184.15, 22))


def rounded(val):
    return round(val, 3)


def equivalent(actual, expected, tolerance=0.01):
    if not isclose(actual, expected, abs_tol=tolerance):
        raise AssertionError(f"Expected {expected}, obtained {actual}")


def measure(a, b):
    return {"mm": rounded(a.distToShape(b)[0]), "overlap_mm3": rounded(a.common(b).Volume)}


def shape_map(doc, keys):
    return {key: world(doc.getObject(key)) for key in keys}


def test_shapes(doc):
    for obj in doc.Objects:
        if "Invalid" in obj.State or "Error" in obj.State:
            raise RuntimeError(f"{obj.Name}: {obj.State}")
        if hasattr(obj, "StudyColor"):
            geometry = world(obj)
            if geometry.isNull() or not geometry.isValid() or not geometry.Solids:
                raise RuntimeError(f"{obj.Name} has invalid geometry")
    return sum(hasattr(obj, "StudyColor") for obj in doc.Objects)


def test_meshes():
    if not LOCAL.exists():
        return None
    with ZipFile(MODEL) as package:
        public_xml = package.read("Document.xml")
        if b"Mesh::Feature" in public_xml or any(name.lower().endswith(".stl") for name in package.namelist()):
            raise RuntimeError("Restricted mesh data present in the publishable assembly")
    doc = App.openDocument(str(LOCAL))
    sizes = {}
    for idx, ref in enumerate(SOURCE_SIZES, 1):
        obj = doc.getObject(f"OriginalMesh{idx}")
        bb = obj.Mesh.BoundBox
        extents = (bb.XLength, bb.YLength, bb.ZLength)
        for actual, expected in zip(extents, ref):
            equivalent(actual, expected)
        sizes[str(idx)] = [rounded(value) for value in extents]
    for key, expected in ((5, (-147.5, -58.19939, 0)), (6, (-561, -52.21939, 3))):
        offset = doc.getObject(f"OriginalMesh{key}").Placement.Base
        for actual, target in zip((offset.x, offset.y, offset.z), expected):
            equivalent(actual, target)
    App.closeDocument(doc.Name)
    return sizes


def set_values(sheet, settings):
    for key, value in settings.items():
        sheet.set(sheet.getCellFromAlias(key), f"{value} mm")
    sheet.Document.recompute(None, True)


def alternatives(doc):
    sheet = doc.Layout
    result = []
    for name, depth, height, z in (("Low original-outline trial", 203.6, 113.6, 29),
                                  ("Shortened plan trial", 197, 113.6, 35),
                                  ("Near-width-preserving trim", 203, 113.6, 35),
                                  ("Recommended layout", 203.6, 113.6, 35),
                                  ("Raised contingency", 210, 119.6, 41)):
        set_values(sheet, {"depth": depth, "height": height, "frontLipZ": z})
        keys = (("PiStack", "Floor"), ("OptimizedPower", "Floor"), ("RibbonFold", "Floor"),
                ("PiStack", "CradleSurface"), ("RibbonFold", "CradleSurface"),
                ("OptimizedPower", "CradleSurface"), ("MidChannel", "CradleSurface"),
                ("FanReservation", "RibbonRoute"), ("MidChannel", "RibbonRoute"))
        geometry = shape_map(doc, {key for pair in keys for key in pair})
        result.append({"trial":name, "width_depth_height_mm":[197, depth, height], "glass_lower_edge_z":z,
                       "clearance": {f"{a} / {b}": measure(geometry[a], geometry[b]) for a,b in keys}})
    set_values(sheet, {"depth": 203.6, "height": 113.6, "frontLipZ": 35})
    return result


def run():
    for path, expected in IMMUTABLE.items():
        if path.is_file():
            with path.open("rb") as stream:
                assert file_digest(stream, "sha256").hexdigest() == expected, path.name
    doc = App.openDocument(str(MODEL))
    doc.recompute(None, True)
    count = test_shapes(doc)
    geom = shape_map(doc, set(SYSTEM) | {name for pair in CONTACT + CLEARANCE for name in pair} |
                     {"MinimumSpool", "MaximumSpool", "Tag", "OuterLimit", "NFCPlug"})
    exact_pairs = list(combinations(SYSTEM, 2))
    physical_contacts = {f"{a} / {b}": m for a, b in exact_pairs
                         if (m := measure(geom[a], geom[b]))["overlap_mm3"] > 0.01}
    if physical_contacts:
        raise RuntimeError(f"Physical model interpenetration: {physical_contacts}")
    contact = {f"{a} / {b}": measure(geom[a], geom[b]) for a, b in CONTACT}
    for value in contact.values():
        equivalent(value["mm"], 0)
        equivalent(value["overlap_mm3"], 0)
    gaps = {f"{a} / {b}": measure(geom[a], geom[b]) for a, b in CLEARANCE}
    for a, b in CRITICAL_ROUTES:
        gaps.setdefault(f"{a} / {b}", measure(geom[a], geom[b]))
    for key, expected in (("PiStack / Floor", 3.487), ("MaximumSpool / NFCSkin", 1.5),
                          ("MinimumSpool / NFCSkin", 1.5), ("NFCPlug / NFCRear", 0.35)):
        equivalent(gaps[key]["mm"], expected)
    equivalent(doc.Display.Placement.Rotation.multVec(V(0, 1, 0)).z, S, 1e-5)
    for spool in ("MaximumSpool", "MinimumSpool"):
        for target in ("DisplayFrame", "PiStack", "LoadCell", "Floor", "ADC", "GPIOTerminals", "NFCRear", "NFCSkin"):
            key = f"{spool} / {target}"
            check = measure(geom[spool], geom[target])
            equivalent(check["overlap_mm3"], 0)
            gaps.setdefault(key, check)
    removal = {}
    for key in ("DisplayFrame", "PiStack"):
        shape = geom[key]
        for step in range(0, 39, 2):
            moved = shape.copy()
            moved.translate(V(0, -S*step, C*step))
            for target in RELEASE_BLOCKERS:
                gap = measure(moved, geom[target])
                equivalent(gap["overlap_mm3"], 0)
                label = f"{key} / {target}"
                removal[label] = min(removal.get(label, float("inf")), gap["mm"])
    positions = {name: [[rounded(x) for x in corner] for corner in bounds(shape)] for name, shape in geom.items()}
    trials = alternatives(doc)
    # Verify a second editable layout dimension moves dependent placements coherently.
    set_values(doc.Layout, {"airGap": 2})
    equivalent(measure(world(doc.MaximumSpool), world(doc.NFCSkin))["mm"], 2)
    set_values(doc.Layout, {"airGap": 1.5})
    test_shapes(doc)
    App.closeDocument(doc.Name)
    angle = asin(62/104)
    model = {"solid_objects": count, "physical_pairs": len(exact_pairs), "physical_overlaps": physical_contacts,
             "intended_contacts": contact, "clearances": gaps, "release_38mm_at_2mm_intervals": removal,
             "bounds": positions, "alternatives": trials, "height_to_tag": 40.5+48,
             "cradle_edge_angle_degrees": degrees(angle),
             "radial_center_rise_mm": {"large": (104-100)*(1-cos(angle)), "small": (104-70)*(1-cos(angle))},
             "local_mesh_bounds": test_meshes()}
    OUTPUT.write_text(json.dumps(model, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {count} valid packaging features, {len(exact_pairs)} physical pairs, "
          f"{len(gaps)} clearance checks, two spool cases, {len(trials)} layout trials and parametric edit round trip.")
    return model


if __name__ == "__main__":
    run()
