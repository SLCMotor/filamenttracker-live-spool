"""Native parametric Phase 3 enclosure and measured ELECROW/Pi model."""
from pathlib import Path
import FreeCAD as App
import Part
import Sketcher
from build_packaging import (ROOT, MODEL as PHASE2, V, AIR, WIRE, SERVICE, AMBER, expr,
                             NAVY, GLASS, group, box, new, place, world, clear_path)

ASSEMBLY = ROOT / "cad/assemblies/Live Spool V2 - Phase 3 Enclosure.FCStd"
FIT = ROOT / "cad/assemblies/Live Spool V2 - Phase 3 Hardware Fit.FCStd"
GRAPHITE = (0.12, 0.16, 0.18)
STEEL = (0.62, 0.67, 0.70)
SCREEN_ACTIVE = (0.09, 0.21, 0.26)

# Glass-local hardware uses rear-as-viewed X, up the glass, and inward normal.
# Shell and bracket construction uses world +X and outward normal instead.
PROFILE_ROT = App.Rotation(V(0, 1, 0), V(0, 0, 1), V(1, 0, 0), "ZXY")
FLIP = App.Rotation(V(0, 1, 0), 180)
TILT = App.Rotation(V(1, 0, 0), 35)


def setup_sheet(sheet):
    raw = (ROOT / "hardware/measurements/phase3-display-parameters.psv").read_text(encoding="utf-8-sig")
    sheet.set("A35", "PHASE 3 DISPLAY AND MOUNT")
    sheet.setBackground("A35:C35", (0.77, 0.88, 0.93))
    for i, line in enumerate((line for line in raw.splitlines() if not line.startswith("#")), 36):
        alias, value, description = line.split("|")
        sheet.set(f"A{i}", alias)
        sheet.set(f"B{i}", value)
        sheet.setAlias(f"B{i}", alias)
        sheet.set(f"C{i}", description)
    sheet.setColumnWidth("C", 540)
    sheet.set(sheet.getCellFromAlias("frontLipY"), "7.5 mm")


def remove_tree(doc, obj):
    for child in list(obj.Group):
        if hasattr(child, "Group"):
            remove_tree(doc, child)
        else:
            doc.removeObject(child.Name)
    doc.removeObject(obj.Name)


def angled_group(doc, key, text, parent=None):
    rot = group(doc, key + "Tilt", text, (0, "Layout.screenY", "Layout.screenZ"), TILT, parent)
    rot.setExpression("Placement.Rotation.Angle", "Layout.tilt")
    front = group(doc, key, text + " | rear-glass datum", (0, 0, 0), FLIP, rot)
    return rot, front


def rear_xyz(left, bottom, normal):
    return (f"({left}) - Layout.glassWidth/2", f"({bottom}) - Layout.screenHeight/2", normal)


def corner_datum(side, high):
    left = "Layout.postInset + Layout.postW" if side else "Layout.postInset"
    bottom = "Layout.postInset + Layout.postH" if high else "Layout.postInset"
    return left, bottom


def bore(doc, parent, key, label, xyz, diameter, depth, color=STEEL, rotation=None):
    obj = new(doc, parent, "Part::Cylinder", key, label, color)
    obj.setExpression("Radius", f"({diameter})/2")
    obj.setExpression("Height", depth)
    place(obj, xyz, rotation)
    return obj


def hardware(doc):
    rot, front = angled_group(doc, "MeasuredDisplay", "Measured ELECROW and installed Pi")
    origin = rear_xyz("0 mm", "0 mm", 0)
    box(doc, front, "MeasuredGlass", "Glass | actual outer dimensions", origin,
        ("Layout.glassWidth", "Layout.screenHeight", "Layout.glassThick"), GLASS)
    box(doc, front, "MeasuredFrame", "Glass-to-metal assembly | measured thickness",
        rear_xyz("0 mm", "0 mm", "Layout.glassThick"),
        ("Layout.glassWidth", "Layout.screenHeight", "Layout.displayFrame - Layout.glassThick"), STEEL)
    box(doc, front, "ActiveArea", "Published 154.21 × 85.92 active area | graphical XY",
        rear_xyz("Layout.activeRearLeft", "Layout.activeBottom", -0.025),
        ("Layout.activeW", "Layout.activeH", 0.025), SCREEN_ACTIVE)
    for i in range(4):
        x, y = corner_datum(*divmod(i, 2))
        bore(doc, front, f"MeasuredPost{i+1}", f"Measured display post {i+1}",
             rear_xyz(x, y, "Layout.displayFrame"), "Layout.postOD", "Layout.postFace - Layout.displayFrame")
    box(doc, front, "MeasuredPi", "Raspberry Pi, active cooler and NVMe | measured rigid assembly",
        rear_xyz("Layout.piLeft", "Layout.screenHeight - Layout.piTop - Layout.piHeight", "Layout.displayFrame"),
        ("Layout.piWidth", "Layout.piHeight", "Layout.rigidDepth - Layout.displayFrame"), AMBER, 24)
    reference, details = angled_group(doc, "DrawingFeatures", "ELECROW engineering drawing | reference surfaces")
    group_note = doc.getObject("DrawingFeatures")
    group_note.addProperty("App::PropertyString", "DatumNote", "Evidence").DatumNote = (
        "Connector X and active origin estimated graphically. Drawing spacing, tolerances and measured precedence in PHASE_3_DISPLAY.")
    # Envelope markers are separate from measured hardware solids.
    box(doc, details, "DrawingWindow", "Front mask window, published size",
        rear_xyz("Layout.activeRearLeft - (Layout.clearW - Layout.activeW)/2",
                 "Layout.activeBottom - (Layout.clearH - Layout.activeH)/2", -0.10),
        ("Layout.clearW", "Layout.clearH", 0.05), WIRE, 75)
    for i in range(4):
        sr, top = divmod(i, 2)
        x = "Layout.pcbInnerX + Layout.pcbInnerPitchX" if sr else "Layout.pcbInnerX"
        y = "Layout.pcbInnerZ + Layout.pcbInnerPitchY" if top else "Layout.pcbInnerZ"
        bore(doc, details, f"PCBReferenceHole{i+1}", "Inner PCB hole datum | diameter schematic",
             rear_xyz(x, y, "Layout.displayFrame"), "3 mm", "1 mm", WIRE)
    box(doc, details, "DrawingHDMI", "B | Display HDMI receptacle reference",
        rear_xyz("Layout.hdmiFromLeft - 6 mm", "Layout.drawingH - Layout.hdmiFromTop - 4 mm", "Layout.displayFrame"),
        (12, 8, "Layout.drawingDepth - Layout.displayFrame"), GRAY, 43)
    box(doc, details, "DrawingUSB", "A | Display Type-C power receptacle reference",
        rear_xyz("Layout.usbCFromLeft - 4.5 mm", "Layout.usbCFromBottom - 3 mm", "Layout.displayFrame"),
        (9, 6, "Layout.drawingDepth - Layout.displayFrame"), GRAY, 43)
    box(doc, details, "DrawingUpperHeader", "Top rear connector datum from drawing",
        rear_xyz("Layout.ribbonHeaderX - 6 mm", "Layout.drawingH - Layout.ribbonHeaderTop - 2 mm", "Layout.displayFrame"),
        (12, 4, 2), GRAY, 68)
    box(doc, details, "DrawingFins", "Published display fin zone | separate from Pi cooler",
        rear_xyz("Layout.drawingW - Layout.finWidth", "Layout.drawingH - Layout.finTop - Layout.finHeight", "Layout.displayFrame"),
        ("Layout.finWidth", "Layout.finHeight", 3), GRAY, 77)
    cable_root, local_cables = angled_group(doc, "UpdatedDisplayWiring", "Measured and reserved local cable depth")
    box(doc, local_cables, "MeasuredUSBSide", "Physical USB protrusion | along-edge location provisional",
        rear_xyz("Layout.glassWidth", "Layout.screenHeight/2 - 8 mm", "Layout.glassThick"), ("Layout.sideUSB", 16, 12), WIRE, 57)
    box(doc, local_cables, "Ribbon70", "Naturally folded GPIO ribbon | measured depth, location provisional",
        rear_xyz("Layout.piLeft + 2 mm", "Layout.screenHeight - Layout.piTop - 22 mm", "Layout.rigidDepth - 1 mm"),
        (30, 16, "Layout.cabledDepth - Layout.rigidDepth + 1 mm"), WIRE, 64)
    box(doc, local_cables, "AGVEE70", "Fitted AGVEE 90° local zone | measured maximum depth",
        rear_xyz("Layout.piLeft + 55 mm", "Layout.screenHeight - Layout.piTop - 28 mm", "Layout.rigidDepth - 10 mm"),
        (26, 12, "Layout.cabledDepth - Layout.rigidDepth + 10 mm"), WIRE, 59)
    box(doc, local_cables, "Local75", "75 mm allowance only at ribbon and AGVEE exits",
        rear_xyz("Layout.piLeft + 2 mm", "Layout.screenHeight - Layout.piTop - 28 mm", "Layout.cabledDepth"),
        (79, 22, "Layout.localDepth - Layout.cabledDepth"), WIRE, 83)
    air_root, fan = angled_group(doc, "UpdatedCooling", "Active cooler between Pi PCB and NVMe")
    box(doc, fan, "InterboardAir", "Inter-board fan and heatsink free-air reservation | location provisional",
        rear_xyz("Layout.piLeft + 30 mm", "Layout.screenHeight - Layout.piTop - 50 mm", 33),
        (24, 17, 14), AIR, 57)
    box(doc, fan, "CoolerTransfer", "Lateral fan-to-floor air path placeholder",
        rear_xyz("Layout.piLeft + 54 mm", "Layout.screenHeight - Layout.piTop - 48 mm", 32),
        (37, 14, 12), AIR, 73)
    return rot, reference, cable_root, air_root


GRAY = (0.42, 0.47, 0.51)


def shape_op(doc, parent, type_id, key, label, a, b=None):
    obj = new(doc, parent, type_id, key, label, GRAPHITE)
    if b is None:
        obj.Shapes = a
    else:
        obj.Base, obj.Tool = a, b
    return obj


def profile(doc, parent, key, points):
    # Positive local coordinates for numerical constraints. The sketch sits in the YZ plane.
    sketch = doc.addObject("Sketcher::SketchObject", key + "Sketch")
    parent.addObject(sketch)
    place(sketch, ("-Layout.width/2 - 1 mm", -15, -15), PROFILE_ROT)
    vec = [V(y + 15, z + 15, 0) for y, z, _, _ in points]
    n = len(points)
    for i in range(n):
        sketch.addGeometry(Part.LineSegment(vec[i], vec[(i + 1) % n]), False)
    for i in range(n):
        sketch.addConstraint(Sketcher.Constraint("Coincident", i, 2, (i + 1) % n, 1))
    for i, (y, z, dy, dz) in enumerate(points):
        for axis, number, formula in (("X", y + 15, dy), ("Y", z + 15, dz)):
            index = sketch.addConstraint(Sketcher.Constraint("Distance" + axis, i, 1, number))
            if formula:
                sketch.setExpression(f"Constraints[{index}]", f"15 mm + ({formula})")
    solid = doc.addObject("Part::Extrusion", key)
    parent.addObject(solid)
    solid.Base = sketch
    solid.DirMode = "Normal"
    solid.setExpression("LengthFwd", "Layout.width + 2 mm")
    solid.Solid = True
    return solid


def corner_round(doc, parent, key, base, rad):
    fillet = new(doc, parent, "Part::Fillet", key, "Rounded plan edges", GRAPHITE)
    fillet.Base = base
    fillet.Edges = [(i, rad, rad) for i in (1, 3, 5, 7)]
    return fillet


def slope_end(overhang, depth, axis):
    datum, fun_t, fun_n = ("Y", "cos", "-sin") if axis == 0 else ("Z", "sin", "cos")
    return f"Layout.frontLip{datum} + ({overhang}) * {fun_t}(Layout.tilt) + ({depth}) * {fun_n}(Layout.tilt)"


def shell_skin(doc, tree):
    outer_plan = box(doc, tree, "OuterPlanStock", "Stock nominal package",
                     ("-Layout.width/2", 0, 0), ("Layout.width", "Layout.depth", "Layout.height"))
    outer_round = corner_round(doc, tree, "OuterPlan", outer_plan, 12)
    inner_plan = box(doc, tree, "InnerPlanStock", "Wall offset stock",
                     ("-Layout.width/2 + Layout.wall", "Layout.wall", -2),
                     ("Layout.width-2*Layout.wall", "Layout.depth-2*Layout.wall", "Layout.height+2 mm"))
    inner_round = corner_round(doc, tree, "InnerPlan", inner_plan, 9)
    seat = "Layout.bezelRecess"
    inner = "Layout.bezelRecess - Layout.wall"
    points = [(-1, -1, None, None), (-1, 20, None, None),
              (4, 31, slope_end("-6 mm", seat, 0), slope_end("-6 mm", seat, 1)),
              (98, 98, slope_end("Layout.screenHeight + 7 mm", seat, 0),
               slope_end("Layout.screenHeight + 7 mm", seat, 1)),
              (105, 98, "Layout.frontLipY + (Layout.screenHeight+7 mm)*cos(Layout.tilt)+7 mm",
               slope_end("Layout.screenHeight + 7 mm", seat, 1)),
              (115, 86, "Layout.frontLipY + (Layout.screenHeight+7 mm)*cos(Layout.tilt)+16 mm", None),
              (129, 57, None, None), (148, 52, None, None),
              (195.6, 52, "Layout.depth - 8 mm", None), (204.6, 47, "Layout.depth+1 mm", None),
              (204.6, -1, "Layout.depth+1 mm", None)]
    inside = [(-1, -2, None, None), (-1, 18, None, None),
              (5.4, 29, slope_end("-6 mm", inner, 0), slope_end("-6 mm", inner, 1)),
              (99, 96, slope_end("Layout.screenHeight + 7 mm", inner, 0),
               slope_end("Layout.screenHeight + 7 mm", inner, 1)),
              (104, 95, "Layout.frontLipY + (Layout.screenHeight+7 mm)*cos(Layout.tilt)+6 mm",
               slope_end("Layout.screenHeight + 7 mm", inner, 1)),
              (112.5, 84, "Layout.frontLipY + (Layout.screenHeight+7 mm)*cos(Layout.tilt)+13.5 mm", "86 mm - Layout.wall"),
              (128, 54, "129 mm - Layout.wall/3", "57 mm - Layout.wall"),
              (147.5, 49, "148 mm - Layout.wall/6", "52 mm - Layout.wall"),
              (195, 49, "Layout.depth - 8.6 mm", "52 mm - Layout.wall"),
              (204.6, 44, "Layout.depth+1 mm", "47 mm - Layout.wall"),
              (204.6, -2, "Layout.depth+1 mm", None)]
    outside = shape_op(doc, tree, "Part::Common", "OuterShellStock", "Outer skin blank", outer_round,
                       profile(doc, tree, "OuterSideProfile", points))
    vacuum = shape_op(doc, tree, "Part::Common", "HollowCore", "Open-bottom volume", inner_round,
                      profile(doc, tree, "InnerSideProfile", inside))
    return shape_op(doc, tree, "Part::Cut", "HollowShell", "Hollow rounded shell", outside, vacuum)


def world_seat(x, v, n):
    v, n = expr(v), expr(n)
    return (x, f"Layout.screenY + ({v})*cos(Layout.tilt)-({n})*sin(Layout.tilt)",
            f"Layout.screenZ + ({v})*sin(Layout.tilt)+({n})*cos(Layout.tilt)")


def seat_box(doc, tree, key, label, x, v, n, sizes, color=NAVY, alpha=0):
    obj = box(doc, tree, key, label, world_seat(x, v, n), sizes, color, alpha)
    obj.Placement = App.Placement(obj.Placement.Base, TILT)
    obj.setExpression("Placement.Rotation.Angle", "Layout.tilt")
    return obj


def seat_bore(doc, tree, key, label, x, v, n, diameter, depth, color=STEEL):
    obj = bore(doc, tree, key, label, world_seat(x, v, n), diameter, depth, color, TILT)
    obj.setExpression("Placement.Rotation.Angle", "Layout.tilt")
    return obj


def enclosure(doc):
    tree = group(doc, "CaseConstruction", "Case construction | native sketches and feature tools")
    shell = shell_skin(doc, tree)
    aperture = seat_box(doc, tree, "PassageStock", "Display passage allowance", "-Layout.glassWidth/2 - Layout.bezelGap",
                        "-Layout.screenHeight/2-Layout.bezelGap", "-17 mm",
                        ("Layout.glassWidth + 2*Layout.bezelGap", "Layout.screenHeight + 2*Layout.bezelGap", 24))
    aperture = corner_round(doc, tree, "DisplayPassage", aperture, 0.8)
    shell = shape_op(doc, tree, "Part::Cut", "BezelShell", "Slip-fit display opening", shell, aperture)
    shell = shape_op(doc, tree, "Part::Cut", "TrayBayShell", "Independent scale opening", shell,
                     box(doc, tree, "TraySweep", "Moving cradle and spool window",
                         (-79, "Layout.trayFront - 3 mm", 3), (158, "Layout.usableCradle + 5 mm", 85)))
    shell = shape_op(doc, tree, "Part::Cut", "PowerExitShell", "Rear cable pass-through reserve", shell,
                     box(doc, tree, "PowerExit", "Cable passage behind strain relief",
                         (76, "Layout.depth - 5 mm", 5.5), (16, 7, 14)))
    shell = shape_op(doc, tree, "Part::Cut", "RearChute", "Hidden NFC wiring relief through rear shelf", shell,
                     box(doc, tree, "NFCWireChute", "NFC harness clearance", (-4.5, "Layout.depth - 10.7 mm", 35),
                         (9, 8.3, 25)))
    shell = shape_op(doc, tree, "Part::Cut", "PlugPocketShell", "Internal USB plug pocket behind uninterrupted front", shell,
                     seat_box(doc, tree, "MeasuredPlugPocket", "Local side USB clearance tool",
                              "-Layout.glassWidth/2-Layout.sideUSB-0.8 mm", -9.5, -15,
                              ("Layout.sideUSB + 1.6 mm", 19, 14.4)))
    # Four discrete side ledges carry the clamps and avoid a full-width crossmember behind the Pi.
    anchors, anchor_drills = [], []
    finished = group(doc, "Fabrication", "Manufactured components | Phase 3 review")
    for i in range(4):
        rear_right, high = divmod(i, 2)
        letter = ("L" if rear_right else "R") + ("U" if high else "D")
        u, v = corner_datum(rear_right, high)
        x_post = f"Layout.glassWidth/2 - ({u})"
        v_post = f"({v}) - Layout.screenHeight/2"
        x_anchor = f"({'-1' if rear_right else '1'})*(Layout.width/2 - Layout.anchorInset)"
        x_start = f"({x_anchor}) - 4 mm" if rear_right else f"({x_post}) - 5 mm"
        x_length = f"({x_post}) - ({x_anchor}) + 9 mm" if rear_right else f"({x_anchor}) - ({x_post}) + 9 mm"
        tab_stock = seat_box(doc, tree, f"TabStock{letter}", "Corner bridge stock", x_start, f"({v_post}) - 5 mm",
                             "-Layout.postFace - Layout.bracketT", (x_length, 10, "Layout.bracketT"))
        tab_stock = corner_round(doc, tree, f"TabRounded{letter}", tab_stock, 1.8)
        holes = [seat_bore(doc, tree, f"{prefix}{letter}", label, x, v_post, "-Layout.postFace - Layout.bracketT - 1 mm",
                          diameter, "Layout.bracketT + 2 mm")
                 for prefix, label, x, diameter in (("PostTool", "M2.5 clearance", x_post, "Layout.m2Clear"),
                                                     ("AnchorTool", "M4 clearance", x_anchor, "Layout.m4Clear"))]
        drill = shape_op(doc, tree, "Part::MultiFuse", f"TabTool{letter}", "Bracket drilling tools", holes)
        bridge = shape_op(doc, finished, "Part::Cut", f"Bridge{letter}", f"Removable corner bridge {letter}", tab_stock, drill)
        bridge.addProperty("App::PropertyString", "FastenerPath", "Display").FastenerPath = (
            "Through M2.5 into measured post and separate M4 through anchor; verify screw engagement and nut access.")
        anchor_x = f"({x_anchor}) - {7 if rear_right else 6} mm"
        anchor = seat_box(doc, tree, f"Anchor{letter}", "Side ledge and local load path", anchor_x,
                          f"({v_post}) - 7 mm", "-Layout.postFace",
                          (13, 14, "Layout.anchorT"))
        anchors.append(anchor)
        anchor_drills.append(seat_bore(doc, tree, f"AnchorBore{letter}", "M4 through ledge",
                                      x_anchor, v_post, "-Layout.postFace - 1 mm",
                                      "Layout.m4Clear", "Layout.anchorT + 2 mm"))
        service = doc.getObject("Service")
        for j, (x, dia) in enumerate(((x_post, "9 mm"), (x_anchor, "9 mm")), 1):
            driver = seat_bore(doc, service, f"Driver{letter}{j}", "Bottom-access socket driver reservation", x, v_post,
                               "-Layout.postFace - Layout.bracketT - 45 mm", dia, "45 mm", SERVICE)
            if driver.ViewObject:
                driver.ViewObject.Transparency = 83
    shell_anchors = shape_op(doc, tree, "Part::MultiFuse", "AnchoredCase", "Shell with side ledges", [shell, *anchors])
    merged_drills = shape_op(doc, tree, "Part::MultiFuse", "ShellAnchorBores", "Ledge through-hole tools", anchor_drills)
    final = shape_op(doc, finished, "Part::Cut", "MainEnclosure", "Main enclosure | matte black PETG", shell_anchors, merged_drills)
    final.Refine = True
    return tree, finished, final


def build(with_case=True):
    doc = App.openDocument(str(PHASE2))
    doc.Label = "Live Spool V2 | Phase 3 enclosure" if with_case else "Live Spool V2 | Phase 3 updated hardware fit"
    doc.Comment = "Measured display/Pi stack and native Phase 3 parametric geometry. Earlier checkpoint remains separate."
    setup_sheet(doc.Layout)
    for key in ("Display", "DisplayLocalWiring", "CoolerLocal", "DisplayToolAxis"):
        group_obj = doc.getObject(key)
        if group_obj:
            remove_tree(doc, group_obj)
    for name in ("Appearance", "OriginalReference"):
        remove_tree(doc, doc.getObject(name))
    doc.NFCRear.setExpression("Placement.Base.z", "Layout.nfcCavity - 1 mm + Layout.nfcPocket")
    doc.NFCRear.setExpression("Height", "Layout.wall - Layout.nfcPocket")
    front, drawing, cable, cooling = hardware(doc)
    for key in ("PowerRoute", "RibbonRoute", "StrainRelief"):
        doc.removeObject(key)
    routes = doc.RearRoutes
    clear_path(doc, routes, "PowerRoute", "AGVEE power to rear with corner sweep",
               [(-37,101,23),(-28,104,20),(-15,98,15),(10,94,12),(43,99,11),
                (60,106,11),(87,105,11),(90,117,11),(90,183,11),(84,195,11),(84,204,11)], 4.5)
    clear_path(doc, routes, "RibbonRoute", "Measured fold to downward-facing GPIO bay",
               [(18,106,24),(28,106,22),(43,102,21),(56,110,20),(63,123,19)], 3.5)
    box(doc, routes, "StrainRelief", "Removable cable release reservation", (76,187,4), (16,11,15), WIRE, 63)
    if with_case:
        tree, manufactured, final = enclosure(doc)
        doc.removeObject("Floor")
        clearance = group(doc, "CoverReference", "Removable cover interface | Phase 3 clearance only")
        floor_stock = box(doc, clearance, "FloorStock3", "Clearance from shell rim stock",
                          ("-Layout.width/2 + Layout.wall + 0.2 mm","Layout.wall + 0.2 mm",0),
                          ("Layout.width-2*Layout.wall-0.4 mm","Layout.depth-2*Layout.wall-0.4 mm","Layout.wall"))
        floor = corner_round(doc, clearance, "Floor", floor_stock, 8.8)
        floor.Label = "Bottom cover interface | full cover design deferred"
    doc.recompute(None, True)
    if App.GuiUp:
        for obj in (drawing, cable, cooling, doc.Wiring, doc.Airflow, doc.Service, doc.Small, doc.OuterLimit):
            obj.Visibility = False
        if with_case:
            for obj in tree.Group:
                obj.Visibility = False
            doc.Floor.Visibility = False
            doc.FloorStock3.Visibility = False
    return doc


if __name__ == "__main__":
    model = build()
    for o in model.Objects:
        if "Invalid" in o.State or "Error" in o.State:
            print(o.Name, o.State)
    for name in ("MainEnclosure", "BridgeLU", "BridgeLD", "BridgeRU", "BridgeRD", "MeasuredPi", "MeasuredGlass"):
        shape = world(model.getObject(name))
        print(name, shape.isValid(), len(shape.Solids), round(shape.Volume, 3), shape.BoundBox)
    model.saveAs(str(ASSEMBLY))
