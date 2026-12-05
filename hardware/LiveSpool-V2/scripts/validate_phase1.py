"""Verify Phase 1 measurements, saved documents and optional source integrity."""
import argparse
from hashlib import file_digest
import json
from math import isclose
from pathlib import Path
from zipfile import ZipFile

import FreeCAD as App
import Mesh
import Part

from build_hardware import MODEL, ROOT, validate_shapes


def close(actual, expected):
    if not isclose(actual, expected, abs_tol=0.006):
        raise AssertionError(f"{actual} differs from expected {expected}")


def verify_hardware():
    with ZipFile(MODEL) as archive:
        if "GuiDocument.xml" not in archive.namelist():
            raise AssertionError("GUI appearance data is absent")
    doc = App.openDocument(str(MODEL))
    doc.recompute(None, True)
    count = validate_shapes(doc)
    params = doc.Parameters

    for alias, expected in {
        "usbWidth": 171.96, "ribbonDepth": 79, "totalDepth": 85, "loadCenter1": 5,
        "loadCenter2": 15, "loadCenter3": 60.30, "loadCenter4": 70.30,
        "nfcWiredHeight": 57.70, "nfcDiagCalculated": 35.3553,
        "nfcDiagMeasured": 37, "viewAngle": 35,
    }.items():
        close(params.get(alias).Value, expected)

    bounds = {
        "DisplayGlass": (165.10, 102.25, 1.62), "DisplayFrame": (165.10, 102.25, 3.98),
        "PiStack": (85, 56, 45.4), "DisplayPost1": (5.50, 5.50, 7.65),
        "DisplayPost2": (5.50, 5.50, 7.65), "DisplayPost3": (5.50, 5.50, 7.65),
        "DisplayPost4": (5.50, 5.50, 7.65), "USBPlug": (6.86, 18, 18),
        "DisplayRibbon": (45, 30, 28), "DisplayPower": (30, 25, 79.4),
        "LoadCell": (75.30, 12.69, 12.69), "ADC": (25.30, 23, 4.50),
        "NFCBoard": (41, 42.70, 4), "NFCWire": (12, 15, 8.65),
        "GPIOReserve": (70, 35, 35), "MaximumSpool": (200, 68, 200),
        "MinimumSpool": (140, 36.5, 140), **{f"Foot{i}": (20.57, 20.57, 7.62) for i in range(1, 5)},
    }
    for name, expected in bounds.items():
        box = doc.getObject(name).Shape.BoundBox
        for actual, nominal in zip((box.XLength, box.YLength, box.ZLength), expected):
            close(actual, nominal)
    close(doc.PiStack.Shape.BoundBox.ZMax, 51)
    close(doc.DisplayPower.Shape.BoundBox.ZMax, 85)
    close(doc.DisplayPost2.Shape.BoundBox.Center.x - doc.DisplayPost1.Shape.BoundBox.Center.x, 155)
    close(doc.DisplayPost3.Shape.BoundBox.Center.y - doc.DisplayPost1.Shape.BoundBox.Center.y, 92)
    for name, length in (("ADCFirstWire", 52.30), ("ADCSecondWire", 25.94)):
        obj = doc.getObject(name)
        close(max(obj.Shape.BoundBox.XLength, obj.Shape.BoundBox.YLength), length)
    assert all(getattr(doc, key).ReferenceTransparency > 0
               for key in ("USBPlug", "PiAirflow", "DisplayTool1", "NFCHole1"))
    assert len({tuple(getattr(doc, key).ReferenceColor) for key in ("USBPlug", "PiAirflow", "DisplayTool1", "NFCHole1")}) == 4
    load = doc.LoadCell
    for i, x in enumerate((5.0, 15.0, 60.30, 70.30), 1):
        pilot = doc.getObject(f"LoadHole{i}")
        close(pilot.Shape.BoundBox.Center.x, x)
        close(load.Shape.common(pilot.Shape).Volume, 0)
    # An in-memory edit exercises spreadsheet, placements, solids and dependent formulas.
    cell = params.getCellFromAlias("displayWidth")
    params.set(cell, "166.1 mm")
    doc.recompute(None, True)
    close(doc.DisplayGlass.Shape.BoundBox.XLength, 166.1)
    close(doc.USBPlug.Shape.BoundBox.XMin, 83.05)
    close(params.get("usbWidth").Value, 172.96)
    params.set(cell, "165.10 mm")
    doc.recompute(None, True)
    close(doc.DisplayGlass.Shape.BoundBox.XLength, 165.10)
    validate_shapes(doc)
    App.closeDocument(doc.Name)
    print(f"PASS: saved GUI data, {count} valid directional-reference and clearance solids, dimensions, and edit/recompute round trip.")


def verify_local_sources(original):
    expected = json.loads((ROOT / "validation/reference-sha256.json").read_text(encoding="utf-8-sig"))
    for directory in (ROOT / "references", original):
        actual = {}
        for path in directory.rglob("*"):
            if path.is_file():
                with path.open("rb") as stream:
                    actual[path.relative_to(directory).as_posix()] = file_digest(stream, "sha256").hexdigest()
        if actual != expected:
            raise AssertionError(f"Reference inventory or checksums differ at {directory}")
    doc = App.openDocument(str(ROOT / "cad/reference/T-Scale Original - LOCAL.FCStd"))
    for idx, expected_faces in enumerate((25026, 1544, 15116, 15116, 1275086, 213824), 1):
        mesh = doc.getObject(f"SourceMesh{idx}").Mesh
        assert mesh.CountFacets == expected_faces
        assert mesh.isSolid() and not mesh.hasNonManifolds()
    App.closeDocument(doc.Name)
    sections = json.loads((ROOT / "cad/reference/mesh-results.json").read_text(encoding="utf-8"))
    close(sections["angle_degrees"], 35)
    assert sections["display_pocket_mm"] == [193.0, 111.0]
    assert sections["display_throat_mm"] == [189.0, 102.0]
    assert len(sections["body_holes"]) == len(sections["base_counterbores"]) == 9
    for rev, target in (("B", (25.40, 22.86, 4.53)), ("C", (25.40, 22.86, 12.00))):
        shape = Part.read(str(ROOT / "hardware/vendor-models" / f"4538 NAU7802 Rev {rev}.step"))
        assert shape.isValid()
        b = shape.BoundBox
        for actual, nominal in zip((b.XLength, b.YLength, b.ZLength), target):
            close(actual, nominal)
    print(f"PASS: all {len(expected)} source files match the pre-copy hashes in both locations, six FreeCAD meshes reopened, both official STEP models read and dimensioned.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--original-references", type=Path)
    args = parser.parse_args()
    print("FreeCAD", ".".join(App.Version()[:3]))
    verify_hardware()
    if args.original_references:
        verify_local_sources(args.original_references)
