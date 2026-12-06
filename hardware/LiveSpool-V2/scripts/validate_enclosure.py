"""Reopen Phase 3 deliverables, check BRep clearances and verify neutral exports."""
import json
from hashlib import sha256
from itertools import combinations
from math import radians, sin, cos
import FreeCAD as App
import Mesh
import MeshPart
import Part
from build_enclosure import ASSEMBLY, FIT, ROOT, V, world
from validate_packaging import measure

PHASE3 = ROOT / "validation/phase3-results.json"
BRIDGES = ("BridgeLU", "BridgeLD", "BridgeRU", "BridgeRD")
PHYSICAL = ("MeasuredGlass", "MeasuredFrame", "MeasuredPi", "Floor", "LoadCell", "FixedSupport",
            "CradleSurface", "MovingSaddle", "RearAxialStop", "FrontAxialStop", "ADC", "GPIOBoard",
            "GPIOTerminals", "NFCBoard", "NFCPlug", "NFCSkin", "NFCRear", "GPIOStandoff1",
            "GPIOStandoff2", "Foot1", "Foot2", "Foot3", "Foot4")
RESERVES = ("MeasuredUSBSide", "Ribbon70", "AGVEE70", "Local75", "InterboardAir", "CoolerTransfer",
            "PowerRoute", "RibbonRoute", "NFCWireRun", "StrainRelief",
            *tuple(f"Driver{corner}{i}" for corner in ("LU","LD","RU","RD") for i in (1,2)))


def solid(doc, key):
    obj = doc.getObject(key)
    shape = world(obj)
    if shape.isNull() or not shape.isValid() or len(shape.Solids) != 1:
        raise ValueError(f"Invalid or compound manufactured/hardware solid: {key}")
    return shape


def approx(value, target, error=0.01):
    if abs(value - target) > error:
        raise AssertionError(f"{value} != {target}")


def close_document(doc):
    App.closeDocument(doc.Name)


def exports(doc):
    folders = ROOT/"exports/STEP", ROOT/"exports/STL"
    result = {}
    for folder in folders:
        folder.mkdir(parents=True, exist_ok=True)
    for key in ("MainEnclosure", *BRIDGES):
        shape = solid(doc, key)
        name = f"Phase 3 - {key}"
        step = folders[0] / (name + ".step")
        stl = folders[1] / (name + ".stl")
        shape.exportStep(str(step))
        MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.08, AngularDeflection=0.14, Relative=False).write(str(stl))
        imported = Part.read(str(step))
        if not imported.isValid() or len(imported.Solids) != 1:
            raise AssertionError(step.name)
        approx(imported.Volume, shape.Volume, 0.15)
        mesh = Mesh.Mesh(str(stl))
        if not mesh.isSolid():
            raise AssertionError(stl.name)
        for prop in ("XLength", "YLength", "ZLength"):
            approx(getattr(mesh.BoundBox,prop), getattr(shape.BoundBox,prop), 0.11)
        result[key] = {"stl_triangles": mesh.CountFacets, "step_valid_solid": True}
    return result


def parametric_trial(doc):
    settings = {"width": "197.8 mm", "depth": "204.4 mm", "height": "114.0 mm", "wall": "3.2 mm",
                "tilt": "34.5 deg", "bezelGap": "0.65 mm"}
    sheet = doc.Layout
    old = {key: sheet.getContents(sheet.getCellFromAlias(key)) for key in settings}
    for key, val in settings.items():
        sheet.set(sheet.getCellFromAlias(key), val)
    doc.recompute(None, True)
    bb = solid(doc, "MainEnclosure").BoundBox
    approx(bb.XLength, 197.8)
    approx(bb.YLength, 204.4)
    approx(doc.OuterLimit.Shape.BoundBox.ZLength, 114)
    approx(world(doc.MeasuredGlass).Placement.Rotation.multVec(V(0,1,0)).z, sin(radians(34.5)), 1e-6)
    for key in BRIDGES:
        solid(doc, key)
    for key, val in old.items():
        sheet.set(sheet.getCellFromAlias(key), val)
    doc.recompute(None, True)
    solid(doc, "MainEnclosure")
    return settings


def protected_source_checks():
    manifest = json.loads((ROOT / "validation/reference-sha256.json").read_text(encoding="utf-8-sig"))
    result = {}
    for label, folder in (("workspace", ROOT.parents[2] / "references"), ("mechanical", ROOT / "references")):
        if folder.is_dir():
            for name, expected in manifest.items():
                assert sha256((folder / name).read_bytes()).hexdigest() == expected, name
            result[label] = len(manifest)
    return result


def run(export=True):
    fit = App.openDocument(str(FIT))
    fit.recompute(None, True)
    solid(fit, "MeasuredGlass")
    # Measure in local glass axes, including the now-confirmed five-mm post datum.
    for i in range(4):
        g = fit.getObject(f"MeasuredPost{i+1}").Shape.BoundBox
        x, y = 5 + (155 if i//2 else 0), 5 + (92 if i%2 else 0)
        approx(g.Center.x, x - 165.1/2)
        approx(g.Center.y, y - 102.25/2)
        approx(g.ZMax, 13.25)
    pi = fit.MeasuredPi.Shape.BoundBox
    for actual, target in ((pi.XMin+165.10/2,49.45),(102.25/2-pi.YMax,12),(pi.XLength,89),
                           (pi.YLength,57.56),(pi.ZMax,51),(fit.Ribbon70.Shape.BoundBox.ZMax,70),
                           (fit.AGVEE70.Shape.BoundBox.ZMax,70),(fit.Local75.Shape.BoundBox.ZMax,75),
                           (fit.ActiveArea.Shape.BoundBox.XLength,154.21),(fit.ActiveArea.Shape.BoundBox.YLength,85.92)):
        approx(actual,target)
    close_document(fit)
    doc = App.openDocument(str(ASSEMBLY))
    doc.recompute(None, True)
    for obj in doc.Objects:
        if any(s in obj.State for s in ("Invalid", "Error")):
            raise RuntimeError((obj.Name,obj.State))
    solids = {key: solid(doc,key) for key in ("MainEnclosure", *BRIDGES, *PHYSICAL, "MaximumSpool",
              "MinimumSpool", *RESERVES)}
    shell = solids["MainEnclosure"]
    for target, measurement in zip((197,203.6,98.114),(shell.BoundBox.XLength,shell.BoundBox.YLength,shell.BoundBox.ZLength)):
        approx(measurement,target)
    def check(x, y):
        return measure(solids[x], solids[y])
    shell_pairs = {key: check("MainEnclosure",key) for key in (*BRIDGES,*PHYSICAL,"MaximumSpool","MinimumSpool",*RESERVES)}
    for k, result in shell_pairs.items():
        if result["overlap_mm3"] > 0.01:
            raise RuntimeError(f"Shell interference {k}: {result}")
    physical_pairs = 0
    for a, b in combinations((*PHYSICAL, *BRIDGES, "MaximumSpool", "MinimumSpool"), 2):
        if {a, b} == {"MaximumSpool", "MinimumSpool"}:
            continue
        physical_pairs += 1
        intersection = solids[a].common(solids[b]).Volume
        if intersection > 0.01:
            raise RuntimeError(f"Physical interference {a} / {b}: {intersection:.3f} mm³")
    fits = {}
    for key in BRIDGES:
        for other in ("MeasuredGlass","MeasuredFrame","MeasuredPi","MaximumSpool","MinimumSpool"):
            result = check(key,other)
            assert result["overlap_mm3"] < 0.01, (key,other,result)
            fits[f"{key} / {other}"] = result
    for a,b in (("MeasuredPi","Floor"),("MeasuredPi","CradleSurface"),("Local75","Floor"),
                ("NFCPlug","NFCRear"),("NFCSkin","MaximumSpool"),("NFCSkin","MinimumSpool"),
                ("CoolerTransfer","PowerRoute"),("InterboardAir","RibbonRoute"),("PowerRoute","RibbonRoute"),
                ("Ribbon70","RibbonRoute"),("AGVEE70","PowerRoute")):
        fits[f"{a} / {b}"] = check(a,b)
    removal = {}
    for key in ("MeasuredGlass","MeasuredFrame","MeasuredPi", *(f"MeasuredPost{i}" for i in range(1,5))):
        shape = solid(doc,key)
        targets = ("MainEnclosure","LoadCell","CradleSurface","Floor")
        for i in range(16):
            t = 45*i/15
            copy = shape.copy()
            copy.translate(V(0,-t*sin(radians(35)),t*cos(radians(35))))
            for target in targets:
                m = measure(copy,solids[target])
                if m["overlap_mm3"] > 0.01:
                    raise ValueError(f"Extraction collision {key}/{target} @ {t}mm")
                name = f"{key} / {target}"
                removal[name] = min(removal.get(name,1e4),m["mm"])
    # Check stationary envelope under small provisional movement and floor service.
    trial_motions = {}
    for key in ("CradleSurface","RearAxialStop","MaximumSpool","MinimumSpool"):
        for dy in (-0.5, 0.5):
            shifted = solids[key].copy()
            shifted.translate(V(0,dy,-0.5))
            m = measure(shifted, shell)
            assert m["overlap_mm3"] < 0.01
            trial_motions[f"{key} Y{dy:+} Z-0.5"] = m["mm"]
    # Check the plan-wall reserve in straight low side bands with geometric sections.
    wall_probe = {}
    for y in (45.5,148.5):
        for sign in (-1,1):
            beam = Part.makeBox(5,0.05,0.05,V(94 if sign==1 else -99,y,4))
            m = shell.common(beam).Volume / (0.05*0.05)
            approx(m,3)
            wall_probe[f"xside {sign:+} at y{y}"] = round(m,3)
    edited = parametric_trial(doc)
    export_results = exports(doc) if export else {}
    floor = doc.OuterLimit.Shape.BoundBox
    data = {"physical_and_reservation_shell_distances":shell_pairs, "component_distance_checks":fits,
            "physical_pairs_excluding_alternate_spool_overlap":physical_pairs,
            "minimum_clearance_over_45mm_extraction":removal, "moving_platform_test":trial_motions,
            "sampled_wall_mm":wall_probe,"parameter_edit":edited,"exports":export_results,
            "envelope_mm":[floor.XLength,floor.YLength,floor.ZLength],
            "case_bed_footprint_with_10mm_brim_mm":[217,223.6], "protected_reference_checks":protected_source_checks(),
            "source_drawing_sha256":"919aaea964e2fcb347a7eb6e42b4a872c00c66fef54adca1b76de5d6fd631062"}
    if (ROOT/"hardware/vendor-models/7inch-D_Size.pdf").is_file():
        with (ROOT/"hardware/vendor-models/7inch-D_Size.pdf").open("rb") as stream:
            assert sha256(stream.read()).hexdigest() == data["source_drawing_sha256"]
    PHASE3.write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
    close_document(doc)
    print(f"PASS: {len(shell_pairs)} shell checks, {physical_pairs} physical pairs, {len(fits)} recorded critical checks, "
          f"45 mm display extraction, {len(wall_probe)} wall samples, parameter edits, "
          f"{len(export_results)} STEP/STL part pairs.")


if __name__ == "__main__":
    run()
