"""Build, check, and package the Rev 5 heat-set and locating-tab housing."""
import json
from shutil import copyfile
from pathlib import Path
from sys import argv
from zipfile import ZipFile

import FreeCAD as App
import Mesh
import Part

from build_enclosure import bore
from build_nfc_rev4 import BLACK
from build_packaging import ROOT, V, box, group, new, place, world
from build_weighing import cut, fusion
from prepare_integrated import contact_area
from prepare_nfc_gravity import inspect
from prepare_nfc_rev4 import OUT as REV4_OUT, PLATE as REV4_PLATE, REPORT as REV4_REPORT
from prepare_nfc_structural import assemble_project, write_mesh
from prepare_phase8 import PLAN, bed_extents, fmt, inherited, sha
from validate_nfc_gravity import close, gap

CAD = ROOT / "cad/assemblies"
SOURCE = CAD / "Live Spool V2 - Phase 8 Production Fit.FCStd"
ASSEMBLY = CAD / "Live Spool V2 - Phase 8 NFC Revision 5.FCStd"
MANUFACTURING = ROOT / "manufacturing/phase8"
OUT = ROOT / "prototypes/phase8/11-nfc-full-rev5"
PLATE = "11-00-nfc-full-rev5-x2d"
HOUSING = "11-01-nfc-full-rev5-housing"
SLIDE = "03-02-nfc-full-rev4-slide"
PARTS = {HOUSING: ("Rev5Housing", 90, 15, "gyroid"),
         SLIDE: ("Rev4Slide", -90, 15, "gyroid")}

REPORT = MANUFACTURING / "nfc-full-rev5-validation.json"

SEAT_Z = 52.00
PILOT = 3.77
DEPTH = 8.50
CHAMFER = .40
BOSS = 8.00
ROOF = 1.80
INSERT_OD = 4.12
INSERT_LENGTH = 7.96
LOCATOR_WIDTH = 11.80
LOCATOR_LENGTH = 2.30
LOCATOR_Y = 193.15
LOCATOR_HEIGHT = 1.50
TAB_WIDTH = 2.65
LEAD = .30


def build():
    baseline = json.loads((MANUFACTURING / "production-fit-validation.json").read_text(encoding="utf-8"))
    assert sha(SOURCE) == baseline["cad_sha256"]
    doc = App.openDocument(str(SOURCE))
    try:
        doc.Label = "Live Spool V2 | Phase 8 NFC Revision 5"
        tree = group(doc, "Rev5Features", "Revision 5 | insert pockets and locating tabs")
        output = group(doc, "Rev5Parts", "Revision 5 | printable housing")
        stock = [doc.Rev4Housing]
        tools = []
        for index in (1, 2):
            old_axis = world(doc.getObject(f"NFCHousingPilot{index}")).BoundBox.Center
            x, y = old_axis.x, old_axis.y
            stock.append(bore(doc, tree, f"InsertBoss{index}", "Internal boss reinforcement",
                              (x, y, SEAT_Z), f"{BOSS} mm", f"{DEPTH + ROOF} mm", BLACK))
            tools.append(bore(doc, tree, f"InsertPilot{index}", "Heat-set insert pocket",
                              (x, y, SEAT_Z - .10), f"{PILOT} mm", f"{DEPTH + .10} mm", BLACK))
            entry = new(doc, tree, "Part::Cone", f"InsertLead{index}", "Pocket entry chamfer", BLACK)
            entry.Radius1 = PILOT/2 + CHAMFER + .10
            entry.Radius2 = PILOT/2
            entry.Height = CHAMFER + .10
            place(entry, (x, y, SEAT_Z - .10))

        for side, x in (("Left", -LOCATOR_WIDTH/2), ("Right", LOCATOR_WIDTH/2 - TAB_WIDTH)):
            z = SEAT_Z - LOCATOR_HEIGHT
            tab = box(doc, tree, f"Locator{side}", f"{side} front locator blank",
                      (x, LOCATOR_Y, z), (TAB_WIDTH, LOCATOR_LENGTH, LOCATOR_HEIGHT + .20), BLACK)
            doc.recompute()
            edges = [(i, LEAD, LEAD) for i, edge in enumerate(tab.Shape.Edges, 1)
                     if abs(edge.BoundBox.ZMin - z) < 1e-6 and abs(edge.BoundBox.ZMax - z) < 1e-6]
            assert len(edges) == 4
            finished = new(doc, tree, "Part::Chamfer", f"LocatorLead{side}",
                           f"{side} locator insertion chamfer", BLACK)
            finished.Base = tab
            finished.Edges = edges
            stock.append(finished)

        reinforced = fusion(doc, tree, "Rev5Reinforced", "Housing with bosses and locating tabs", stock)
        pockets = fusion(doc, tree, "Rev5PocketTools", "Both heat-set pocket cuts", tools)
        housing = cut(doc, output, "Rev5Housing", "Revision 5 | heat-set housing", reinforced, pockets)
        doc.recompute(None, True)
        assert housing.Shape.isValid() and len(housing.Shape.Solids) == 1
        if App.GuiUp:
            visible = {"ProductionCase", "FinalBezel", "IntegratedCradle", "MeasuredGlass",
                       "FinalBottom", "Rev5Housing", "Rev4Slide"}
            for obj in doc.Objects:
                if hasattr(obj, "Shape"):
                    obj.Visibility = obj.Name in visible
            import FreeCADGui as Gui
            Gui.activeDocument().activeView().viewAxonometric()
            Gui.activeDocument().activeView().fitAll()
        doc.saveAs(str(ASSEMBLY))
    finally:
        App.closeDocument(doc.Name)


def rectangular_sweep(bounds, y, low, high):
    return Part.makeBox(bounds.XLength, bounds.YLength, high - low, V(bounds.XMin, y, low))


def validate(doc):
    def g(name):
        return world(doc.getObject(name))

    def axis_floor(shape, x, y):
        axis = Part.makeLine(V(x, y, 50), V(x, y, 69))
        return min(edge.BoundBox.ZMin for edge in shape.common(axis).Edges)

    original, housing, case, slide = map(g, ("Rev4Housing", "Rev5Housing", "ProductionCase", "Rev4Slide"))
    assert housing.isValid() and len(housing.Solids) == 1
    close(gap(housing, case), 0)
    added = housing.cut(original)
    removed = original.cut(housing)
    close(removed.cut(g("Rev5PocketTools")).Volume, 0)
    clamp_regions = []
    fasteners = []
    for i in (1, 2):
        old = g(f"NFCHousingPilot{i}").BoundBox.Center
        axis = g(f"NFCDeckHole{i}").BoundBox.Center
        pilot = g(f"InsertPilot{i}").BoundBox
        x, y = axis.x, axis.y
        close((V(x, y, 0) - V(old.x, old.y, 0)).Length, 0)
        close((V(x, y, 0) - V(pilot.Center.x, pilot.Center.y, 0)).Length, 0)
        close(axis_floor(original, x, y) - SEAT_Z, 7.55)
        close(axis_floor(housing, x, y) - SEAT_Z, DEPTH)
        close(pilot.XLength, PILOT)
        close(pilot.YLength, PILOT)

        # Prove that the intended post-install plastic annulus and pocket roof are fully solid.
        def cylinder(radius, low, height):
            return Part.makeCylinder(radius, height, V(x, y, low))

        annulus = cylinder(BOSS/2, SEAT_Z+CHAMFER, DEPTH-CHAMFER).cut(
            cylinder(INSERT_OD/2, SEAT_Z+CHAMFER, DEPTH-CHAMFER))
        mouth = cylinder(BOSS/2, SEAT_Z, CHAMFER).cut(cylinder(PILOT/2+CHAMFER, SEAT_Z, CHAMFER))
        roof = cylinder(BOSS/2, SEAT_Z+DEPTH, ROOF)
        for ligament in (annulus, mouth, roof):
            close(ligament.cut(housing).Volume, 0)
        region = Part.makeBox(14, 18, 17, V(x-7, 187, 45))
        bearing = contact_area(housing, case.common(region))
        assert bearing > 10
        clamp_regions.append(bearing)
        shelf = SEAT_Z - g(f"NFCDeckSpotface{i}").BoundBox.ZMax
        close(shelf, 3.20)
        washer = .50
        engagement = 10 - shelf - washer
        screw = cylinder(1.5, SEAT_Z-shelf, 10-washer)
        gap(screw, case)
        gap(screw, housing)
        fasteners.append({"axis_xy_mm": [round(x, 3), round(y, 3)],
                          "old_pocket_depth_mm": 7.55, "shelf_grip_mm": round(shelf, 2),
                          "shelf_hole_mm": round(g(f"NFCDeckHole{i}").BoundBox.XLength, 2),
                          "m3x10_engagement_with_0_5_washer_mm": round(engagement, 2),
                          "insert_tip_reserve_mm": round(INSERT_LENGTH - engagement, 2),
                          "pocket_floor_reserve_mm": round(DEPTH - engagement, 2)})

    locator = Part.makeCompound([g("LocatorLeadLeft"), g("LocatorLeadRight")])
    projected = locator.common(Part.makeBox(12, 9, LOCATOR_HEIGHT, V(-6, 192.8, SEAT_Z - LOCATOR_HEIGHT)))
    close(projected.BoundBox.XLength, LOCATOR_WIDTH)
    close(projected.BoundBox.ZLength, LOCATOR_HEIGHT)
    measured_void = Part.makeBox(12.20, 8.20, LOCATOR_HEIGHT, V(-6.10, 192.95, SEAT_Z-LOCATOR_HEIGHT))
    close(projected.cut(measured_void).Volume, 0)
    seated = {"tab_exterior_width_mm": LOCATOR_WIDTH, "tab_front_to_back_length_mm": LOCATOR_LENGTH,
              "tab_engagement_mm": LOCATOR_HEIGHT, "tab_entry_chamfer_mm": LEAD,
              "cad_opening_side_clearance_mm": .30, "cad_opening_front_clearance_mm": .25,
              "measured_opening_side_clearance_mm": .20, "measured_opening_front_clearance_mm": .20,
              "clamp_bearing_area_mm2": clamp_regions}

    plug = g("Rev4Connector").BoundBox
    housing_sweep = rectangular_sweep(plug, plug.YMin, housing.BoundBox.ZMin - plug.ZLength - .1, plug.ZMax)
    case_sweep = rectangular_sweep(plug, 193.25, 20, 62)
    wire = Part.makeBox(8, 3.2, 34, V(-4, 196.5, 40))
    housing_boot = gap(housing_sweep, housing)
    close(housing_boot, gap(housing_sweep, original))
    case_boot = gap(case_sweep, case)
    close(case_boot, .30)
    clear = {name: round(gap(housing, g(name)), 3)
             for name in ("Rev4PCB", "Rev4RearComponents", "Rev4Connector", "IntegratedCradle")}
    clear["wire_to_housing"] = round(gap(wire, housing), 3)
    clear["wire_to_case"] = round(gap(wire, case), 3)
    clear["housing_connector_sweep"] = round(housing_boot, 3)
    clear["case_connector_sweep"] = round(case_boot, 3)

    for name in ("MaximumSpool", "MinimumSpool"):
        spool = g(name)
        clear[name] = round(min(gap(spool, housing), gap(spool, slide)), 3)
        close(clear[name], 1.50)
    # All changes are below the slide mating region or outside the swept slide envelope.
    cover_sweep = Part.makeBox(slide.BoundBox.XLength, slide.BoundBox.YLength,
                               slide.BoundBox.ZLength+60,
                               V(slide.BoundBox.XMin, slide.BoundBox.YMin, slide.BoundBox.ZMin))
    for delta in (added, removed):
        close(delta.common(cover_sweep).Volume, 0)
    for z in (0, 1, 5, 15, 30, 45, 60):
        gap(slide.translated(V(0, 0, z)), case)
    box_dims = lambda shape: fmt([shape.BoundBox.XLength, shape.BoundBox.YLength, shape.BoundBox.ZLength])
    assert box_dims(housing) == box_dims(original)
    return {"source_cad_sha256": sha(SOURCE), "cad_sha256": sha(ASSEMBLY),
            "housing_station_xyz_mm": box_dims(housing),
            "pocket_mm": {"pilot_diameter": PILOT, "depth": DEPTH, "chamfer": CHAMFER,
                          "min_radial_after_install": (BOSS-INSERT_OD)/2,
                          "min_entry_radial": round((BOSS-PILOT)/2-CHAMFER, 3), "roof": ROOF},
            "fasteners": fasteners, "locator": seated, "clearances_mm": clear,
            "slide_sweep_unchanged": True}


def package():
    approved = json.loads(REV4_REPORT.read_text(encoding="utf-8"))
    template = REV4_OUT / f"{REV4_PLATE}.3mf"
    assert sha(template) == approved["project_sha256"]
    slide_file = REV4_OUT / f"{SLIDE}.stl"
    assert sha(slide_file) == approved["meshes"][SLIDE]["stl_sha256"]
    doc = App.openDocument(str(ASSEMBLY))
    OUT.mkdir(parents=True, exist_ok=True)
    try:
        doc.recompute(None, True)
        assert not [obj.Name for obj in doc.Objects if {"Invalid", "Error"} & set(obj.State)]
        report = validate(doc)
        shape = world(doc.Rev5Housing)
        shape.rotate(V(), V(1, 0, 0), 90)
        bounds = shape.BoundBox
        shape.translate(V(-bounds.XMin, -bounds.YMin, -bounds.ZMin))
        housing_file = OUT / f"{HOUSING}.stl"
        mesh = write_mesh(shape, housing_file)
        meshes = {HOUSING: {"stl_sha256": sha(housing_file), "triangles": mesh.CountFacets,
                            "xyz_mm": fmt([bounds.XLength, bounds.YLength, bounds.ZLength])},
                  SLIDE: {key: value for key, value in approved["meshes"][SLIDE].items() if key != "step_sha256"}}
    finally:
        App.closeDocument(doc.Name)

    copyfile(slide_file, OUT / slide_file.name)
    assert Mesh.Mesh(str(OUT / slide_file.name)).isSolid()
    copyfile(ASSEMBLY, OUT / ASSEMBLY.name)
    settings = approved["common_process"]
    project = OUT / f"{PLATE}.3mf"
    assemble_project(project, {**settings, "outer_wall_speed": ["45"]}, template, OUT, PARTS, PLATE)
    bed, _ = bed_extents(inherited("machine", PLAN["printer"]))
    report.update(meshes=meshes, common_process=settings, project_sha256=sha(project),
                  **inspect(project, tuple(PARTS), meshes, settings, bed, False, PARTS))
    REPORT.write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print("Rev 5 CAD, printable meshes, and editable X2D project validated.")




def check_slice(path):
    report = json.loads(REPORT.read_text(encoding="utf-8"))
    assert sha(OUT / f"{PLATE}.3mf") == report["project_sha256"]
    bed, _ = bed_extents(inherited("machine", PLAN["printer"]))
    report.update(inspect(path, tuple(PARTS), report["meshes"], report["common_process"], bed, True, PARTS))
    with ZipFile(path) as archive:
        assert b"; FEATURE: Prime tower" not in archive.read("Metadata/plate_1.gcode")
    report["toolpath_sha256"] = sha(path)
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Studio sliced both parts: {report['estimated_seconds']} s, {report['estimated_grams']} g.")


if __name__ == "__main__":
    if argv[1] == "check-slice":
        check_slice(Path(argv[2]))
    else:
        {"build": build, "package": package}[argv[1]]()
