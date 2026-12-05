"""Build Phase 2 concept geometry from the immutable Phase 1 hardware model."""
from math import cos, radians, sin, sqrt
from pathlib import Path
import FreeCAD as App
import Part

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "cad/hardware/Live Spool V2 Hardware.FCStd"
MODEL = ROOT / "cad/assemblies/Live Spool V2 - Packaging Study.FCStd"
LOCAL = ROOT / "cad/reference/Live Spool V2 - Packaging Study - LOCAL.FCStd"
V = App.Vector
ZERO = V()
NAVY = (0.22, 0.28, 0.31)
GLASS = (0.16, 0.26, 0.32)
HARDWARE = (0.69, 0.72, 0.76)
GREEN = (0.28, 0.67, 0.31)
BOARD = (0.20, 0.52, 0.37)
RED = (0.70, 0.22, 0.20)
WIRE = (0.24, 0.53, 0.91)
AIR = (0.11, 0.77, 0.76)
SERVICE = (0.68, 0.39, 0.84)
AMBER = (1.0, 0.64, 0.21)
GRAY = (0.42, 0.47, 0.51)
TILT = radians(35)
C, S = cos(TILT), sin(TILT)
DISPLAY_ROT = App.Rotation(V(-1, 0, 0), V(0, C, S), V(0, S, -C), "ZXY")
LOAD_ROT = App.Rotation(V(0, 0, 1), 90)
READER_ROT = App.Rotation(V(-1, 0, 0), V(0, 0, 1), V(0, 1, 0), "ZXY")


def expr(value):
    return f"{value} mm" if isinstance(value, (int, float)) else value


def design_parameters(doc):
    sheet = doc.addObject("Spreadsheet::Sheet", "Layout")
    sheet.Label = "Layout dimensions and datums"
    for col, title, width in zip("ABC", ("Alias", "Dimension", "Evidence or decision"), (180, 115, 400)):
        sheet.set(col + "1", title)
        sheet.setColumnWidth(col, width)
    sheet.setBackground("A1:C1", (0.77, 0.88, 0.93))
    sheet.setStyle("A1:C1", "bold", "add")
    spec = ROOT / "hardware/measurements/packaging-parameters.psv"
    lines = spec.read_text(encoding="utf-8-sig").splitlines()
    for row, text in enumerate((s for s in lines if not s.startswith("#")), 2):
        key, value, basis = text.split("|")
        for col, entry in zip("ABC", (key, value, basis)):
            sheet.set(f"{col}{row}", entry)
        sheet.setAlias(f"B{row}", key)
    return sheet


def group(doc, key, label, xyz=None, rotation=None, parent=None):
    obj = doc.addObject("App::Part" if xyz is not None else "App::DocumentObjectGroup", key)
    obj.Label = label
    if parent:
        parent.addObject(obj)
    if xyz is not None:
        place(obj, xyz, rotation)
    return obj


def place(obj, xyz, rotation=None):
    if rotation is not None:
        obj.Placement = App.Placement(ZERO, rotation)
    for axis, value in zip("xyz", xyz):
        obj.setExpression(f"Placement.Base.{axis}", expr(value))


def new(doc, parent, type_id, name, label, color, alpha=0):
    obj = doc.addObject(type_id, name)
    parent.addObject(obj)
    obj.Label = label
    obj.addProperty("App::PropertyColor", "StudyColor", "Packaging").StudyColor = color
    obj.addProperty("App::PropertyInteger", "StudyTransparency", "Packaging").StudyTransparency = alpha
    if obj.ViewObject:
        obj.ViewObject.ShapeColor = color
        obj.ViewObject.Transparency = alpha
        obj.ViewObject.LineColor = (0.12, 0.16, 0.19)
    return obj


def box(doc, parent, name, label, xyz, dims, color=NAVY, alpha=0):
    obj = new(doc, parent, "Part::Box", name, label, color, alpha)
    place(obj, xyz)
    for field, value in zip(("Length", "Width", "Height"), dims):
        obj.setExpression(field, expr(value))
    return obj


def shape_object(doc, parent, name, label, shape, color, alpha=0):
    obj = new(doc, parent, "Part::Feature", name, label, color, alpha)
    obj.Shape = shape
    return obj


def reused(doc, src, parent, items, anchor):
    for source_key, label, color, alpha in items:
        source = src.getObject(source_key)
        shape = source.Shape.copy()
        shape.translate(V(*anchor).negative())
        obj = shape_object(doc, parent, source_key, label, shape, color, alpha)
        obj.addProperty("App::PropertyString", "SourceModel", "Packaging").SourceModel = f"Phase 1 hardware document / {source_key}"


def clear_path(doc, parent, name, label, points, radius, color=WIRE):
    # A union of capsules represents a rounded routing corridor with endpoint clearance.
    geo = [Part.makeSphere(radius, V(*p)) for p in points]
    for first, last in zip(points, points[1:]):
        start, end = V(*first), V(*last)
        delta = end - start
        geo.append(Part.makeCylinder(radius, delta.Length, start, delta))
    result = geo[0].multiFuse(geo[1:]).removeSplitter()
    return shape_object(doc, parent, name, label, result, color, 67)


def cradle(doc, parent):
    # A native box + cylinder cut preserves an editable analytical contact surface.
    start = new(doc, parent, "Part::Box", "CradleBlank", "Analytical cradle stock", GREEN)
    for field, value in (("Length", "2 * Layout.trayHalf"), ("Width", "Layout.usableCradle"),
                         ("Height", "Layout.trayBed - Layout.trayBottom + 26 mm")):
        start.setExpression(field, value)
    place(start, ("-Layout.trayHalf", "Layout.trayFront", "Layout.trayBottom"))
    sweep = new(doc, parent, "Part::Cylinder", "CradleArc", "Analytical seating tool", GREEN)
    sweep.setExpression("Radius", "Layout.trayRadius")
    sweep.setExpression("Height", "Layout.usableCradle + 2 mm")
    place(sweep, (0, "Layout.trayFront - 1 mm", "Layout.trayBed + Layout.trayRadius"),
          App.Rotation(V(1, 0, 0), -90))
    profile = new(doc, parent, "Part::Cut", "CradleSurface", "Moving cradle, R104 study surface", GREEN)
    profile.Base, profile.Tool = start, sweep
    for key, y in (("FrontAxialStop", "Layout.trayFront - 1 mm"), ("RearAxialStop", "Layout.spoolRear")):
        box(doc, parent, key, "Moving axial stop reservation",
            (-15, y, "Layout.trayBottom"), (30, 1, "Layout.trayBed - Layout.trayBottom + 2 mm"), GREEN)
    box(doc, parent, "MovingSaddle", "Moving interface envelope under cradle",
        (-7, "Layout.loadStart + 54 mm", "Layout.loadZ + 12.69 mm"),
        (14, 20, "Layout.trayBottom - Layout.loadZ - 12.69 mm"), GREEN)
    return start, sweep


def install_spool(doc, src, key, label, source_key, anchor, width, radius):
    assembly = group(doc, key, label, (0, f"Layout.spoolRear - {width} mm", f"Layout.trayBed + {radius} mm"))
    reused(doc, src, assembly, [(source_key, label, GRAY, 12)], anchor)
    return assembly


def section_profile(doc, parent, key, yz_outline, x0, thickness, color, alpha=0):
    vertices = [V(x0, y, z) for y, z in yz_outline]
    face = Part.Face(Part.makePolygon([*vertices, vertices[0]]))
    return shape_object(doc, parent, key, "Appearance and packaging proxy", face.extrude(V(thickness, 0, 0)),
                        color, alpha)


def add_meshes(doc, parent):
    import Mesh
    offsets = {5: (-147.5, -58.19939, 0), 6: (-561, -52.21939, 3)}
    paths = sorted((ROOT / "references").rglob("*.stl"))
    if len(paths) != 6:
        raise ValueError("The local packaging view requires all six Phase 1 reference meshes")
    registration = group(doc, "RegisteredMeshes", "Normalized shell and base | Z seating provisional", parent=parent)
    loose = group(doc, "LooseReference", "Tray, cover and retainers | original print placement", parent=parent)
    for path in paths:
        idx = int(path.name.split("_")[1])
        mesh = doc.addObject("Mesh::Feature", f"OriginalMesh{idx}")
        mesh.Label = path.stem.split("_", 2)[2]
        mesh.Mesh = Mesh.Mesh(str(path))
        (registration if idx in offsets else loose).addObject(mesh)
        if idx in offsets:
            mesh.Placement.Base = V(*offsets[idx])
        if mesh.ViewObject:
            mesh.ViewObject.ShapeColor = GRAY
            if "Shaded" in mesh.ViewObject.listDisplayModes():
                mesh.ViewObject.DisplayMode = "Shaded"
            mesh.Visibility = False


def build(doc, src, local=False):
    doc.Label = "Live Spool V2 | preliminary packaging study" + (" | local reference overlay" if local else "")
    doc.Comment = "X operator right, Y rear, Z up. Origin at front center and exterior floor. Phase 2 concept."
    design_parameters(doc)
    display = group(doc, "Display", "Display and Raspberry Pi assembly", (0, "Layout.screenY", "Layout.screenZ"), DISPLAY_ROT)
    reused(doc, src, display, [
        ("DisplayGlass", "ELECROW display glass", GLASS, 0), ("DisplayFrame", "ELECROW metal frame", HARDWARE, 0),
        ("PiStack", "Pi, cooler and SSD | measured depth, provisional footprint", AMBER, 25),
        *[(f"DisplayPost{i}", f"Display post {i}", HARDWARE, 0) for i in range(1, 5)],
    ], (0, 0, 0))
    load = group(doc, "Load", "Load cell | fixed front, moving rear", (0, "Layout.loadStart", "Layout.loadZ"), LOAD_ROT)
    reused(doc, src, load, [("LoadCell", "5 kg bar | Phase 1 mounting hypothesis", HARDWARE, 0)], (0, 85 + 12.69/2, 0))
    box(doc, load, "FixedSupport", "Stationary fixed-end support reservation", (0, -7, "Layout.wall - Layout.loadZ"),
        (20, 14, "Layout.loadZ - Layout.wall"), NAVY)
    motion = group(doc, "Cradle", "Spool cradle and moving platform | analytical reference")
    helpers = cradle(doc, motion)
    large = install_spool(doc, src, "Large", "Large spool | Ø200 × 68", "MaximumSpool", (12, 178, 100), 68, 100)
    small = install_spool(doc, src, "Small", "Small spool | Ø140 × 36.5", "MinimumSpool", (211, 178, 70), 36.5, 70)

    nfc = group(doc, "NFC", "Fixed rear PN532 and tag alignment", (0, "Layout.coverY + Layout.nfcSkin + 1 mm", "Layout.tagZ"), READER_ROT)
    reused(doc, src, nfc, [("NFCBoard", "PN532 module | centered antenna hypothesis", RED, 0),
                          ("NFCPlug", "PN532 connection allowance", AMBER, 35)], (218 + 41/2, 85 + 42.7/2, 0))
    box(doc, nfc, "NFCSkin", "Fixed NFC front skin reservation", (-24, "-Layout.tagZ + 56 mm", "-Layout.nfcSkin - 1 mm"),
        (48, "Layout.height - 56 mm", "Layout.nfcSkin"), GREEN)
    box(doc, nfc, "NFCRear", "Fixed NFC rear frame volume", (-24, "-Layout.tagZ + 52 mm", "Layout.nfcCavity - 1 mm"),
        (48, "Layout.height - 52 mm", "Layout.wall"), NAVY)
    tag = shape_object(doc, nfc, "Tag", "Bambu tag center at six o'clock",
                       Part.makeSphere(0.55, V(0, 0, 0)), AMBER)
    place(tag, (0, 0, "-1 mm - Layout.nfcSkin - Layout.airGap"))

    adc = group(doc, "Amplifier", "NAU7802 | left sheltered bay", (-84, "Layout.depth - 83.6 mm", 8))
    reused(doc, src, adc, [("ADC", "NAU7802 envelope | revision open", BOARD, 0)], (111, 85, 0))
    gpio = group(doc, "GPIO", "GPIO breakout | right bay, terminals down", (53, "Layout.depth - 85.6 mm", 35),
                 App.Rotation(V(0, 0, 1), 90).multiply(App.Rotation(V(1, 0, 0), 180)))
    reused(doc, src, gpio, [(k, src.getObject(k).Label, BOARD if k != "GPIORibbonPort" else AMBER, 0)
                           for k in ("GPIOBoard", "GPIOTerminals", "GPIORibbonPort", "GPIOStandoff1", "GPIOStandoff2")],
           (100, -69, 0))
    feet = group(doc, "Feet", "Four rubber feet and blocked pad areas")
    for ix, sign in enumerate((-1, 1)):
        for iy, y in enumerate(("Layout.footFrontY", "Layout.footRearY")):
            i = 1 + ix*2 + iy
            coords = (f"({sign}) * Layout.footX", y)
            foot = group(doc, f"FootSeat{i}", f"Foot {i} with 22 mm pad reservation", (*coords, "-Layout.footTall"), parent=feet)
            xx, yy = ((208, -70), (238, -70), (208, -40), (238, -40))[i-1]
            reused(doc, src, foot, [(f"Foot{i}", f"FurniMate foot {i}", NAVY, 0)], (xx+20.57/2, yy+20.57/2, 0))
            box(doc, foot, f"Pad{i}", f"22 × 22 pad {i}", (-11, -11, "Layout.footTall - 0.10 mm"), (22, 22, 0.10), GRAY)

    reserve = group(doc, "Wiring", "Wiring clearance volumes | blue")
    diplug = group(doc, "DisplayLocalWiring", "Local display connectors | provisional", (0, "Layout.screenY", "Layout.screenZ"), DISPLAY_ROT, reserve)
    reused(doc, src, diplug, [("USBPlug", "Touch USB rear-right protrusion", WIRE, 55)], (0, 0, 0))
    box(doc, diplug, "RibbonFold", "Localized 79 mm ribbon reserve", (12, 15, 49), (29, 15, 30), WIRE, 73)
    box(doc, diplug, "OptimizedPower", "Upper/lateral 85 mm provision | datum to verify", (-55, 19, 49),
        (15, 9, 36), WIRE, 72)
    box(doc, diplug, "LowerPowerSensitivity", "Alternate low adapter sweep | collision scenario", (-48, -14, 47),
        (12, 17, 38), AMBER, 79)
    box(doc, diplug, "HDMIPlug", "HDMI plug position placeholder", (37, -3, 17), (18, 14, 23), WIRE, 72)
    box(doc, reserve, "GPIOClearance", "70 × 35 × 35 preliminary wired envelope",
        (48, "Layout.depth - 89.1 mm", 0), (35, 70, 35), WIRE, 83)
    rear_routes = group(doc, "RearRoutes", "Rear channel and wiring to boards", (0, "Layout.depth - 203.6 mm", 0), parent=reserve)
    clear_path(doc, rear_routes, "PowerRoute", "Power | right inside wall to rear strain relief",
               [(47, 108, 11), (60, 106, 11), (87, 105, 11), (90, 117, 11), (90, 183, 11), (84, 195, 11), (84, 204, 11)], 4.5)
    clear_path(doc, rear_routes, "USBRoute", "Touch USB cable | operator left, short service loop",
               [(-86, 62, 58), (-89, 72, 51), (-88, 84, 42), (-70, 92, 35), (-47, 93, 32)], 3.2)
    clear_path(doc, rear_routes, "HDMIRoute", "Display HDMI cable | stack-local service loop",
               [(-47, 69, 61), (-51, 76, 54), (-49, 83, 47), (-35, 91, 37)], 3.3)
    clear_path(doc, rear_routes, "RibbonRoute", "Ribbon fold to GPIO connector, schematic corridor",
               [(-23, 109, 13), (-14, 103, 11), (10, 101, 10), (39, 98, 22), (52, 100, 23), (63, 123, 19)], 4)
    clear_path(doc, rear_routes, "NFCWireRun", "NFC connector down to side channel",
               [(0, 197, 66), (0, 197, 52), (0, 197, 31), (-15, 193, 17), (-41, 182, 13), (-59, 162, 14)], 3)
    clear_path(doc, rear_routes, "LoadWire", "Load cell fixed end to NAU7802 | sense leads",
               [(0, 110, 24), (-14, 109, 21), (-25, 113, 17), (-43, 121, 15), (-63, 127, 14)], 3)
    clear_path(doc, rear_routes, "ADCGPIO", "ADC bus | crossover below forward electronics",
               [(-66, 144, 12), (-71, 128, 10), (-55, 110, 10), (-38, 93, 6), (29, 93, 6), (44, 112, 7), (61, 130, 14)], 2.5)
    box(doc, rear_routes, "StrainRelief", "Rear cable strain relief volume", (76, 190, 4), (16, 12, 15), WIRE, 60)

    air = group(doc, "Airflow", "Bottom ventilation and Pi airflow volumes | cyan")
    box(doc, air, "IntakeFootprint", "Bottom inlet window reservation", (-52, 70, -4), (42, 25, 11), AIR, 74)
    box(doc, air, "DischargeFootprint", "Separated bottom discharge reservation", (16, 71, -4), (40, 24, 11), AIR, 74)
    air_local = group(doc, "CoolerLocal", "Fan and NVMe air channel at display", (0, "Layout.screenY", "Layout.screenZ"), DISPLAY_ROT, air)
    box(doc, air_local, "FanReservation", "Estimated fan inlet and discharge volume", (-17, -1, 51), (27, 20, 13), AIR, 69)
    box(doc, air_local, "SSDChannel", "Estimated air pass over SSD", (9, -5, 45), (24, 18, 13), AIR, 77)
    box(doc, air, "MidChannel", "Open plenum rear boundary | preserve around wiring", (-49, 85, 15), (83, 8, 22), AIR, 84)

    tools = group(doc, "Service", "Service and motion volumes | violet")
    tool_display = group(doc, "DisplayToolAxis", "Four standoff tool paths and removal sweep", (0, "Layout.screenY", "Layout.screenZ"), DISPLAY_ROT, tools)
    reused(doc, src, tool_display, [(f"DisplayTool{i}", f"Display driver axis {i}", SERVICE, 79) for i in range(1,5)], (0,0,0))
    box(doc, tool_display, "DisplayLift", "Display glass removal sweep outward along normal",
        (-82.55, -51.125, "-Layout.release"), (165.10, 102.25, "Layout.release"), SERVICE, 87)
    box(doc, tools, "DriverGPIO", "GPIO driver approach from open bottom", (52, "Layout.depth - 80 mm", -40),
        (10, 53, 53.4), SERVICE, 76)
    box(doc, tools, "DriverADC", "ADC terminal and mount hand access with base removed", (-86, "Layout.depth - 88 mm", 0),
        (34, 37, 8), SERVICE, 79)
    box(doc, tools, "FlexUnderBar", "Flexure and moving end | uncalibrated motion reserve",
        (-9, "Layout.loadStart + 20 mm", "Layout.loadZ - 3 mm"), (18, 56, 3), SERVICE, 72)
    box(doc, tools, "OverloadCandidate", "Candidate adjustable gap station | sizing deferred",
        (-9, "Layout.loadStart + 62 mm", "Layout.loadZ - 6 mm"), (18, 9, 3), AMBER, 77)
    for sx, sign in enumerate((-1, 1)):
        for sy, ly in enumerate(("Layout.frontScrewY", "Layout.rearScrewY")):
            idx = 1 + sx*2 + sy
            hole = new(doc, tools, "Part::Cylinder", "M4Approach" + str(idx), "Bottom M4 recessed head and driver reserve", SERVICE, 80)
            hole.Radius, hole.Height = 5, 17
            place(hole, (f"({sign}) * Layout.screwX", ly, -14))

    enclosure = group(doc, "Enclosure", "Preliminary enclosure boundaries | concept only")
    limit = box(doc, enclosure, "OuterLimit", "Overall package bounds excluding feet and spool",
                ("-Layout.width / 2", 0, 0), ("Layout.width", "Layout.depth", "Layout.height"), GRAY, 91)
    floor = box(doc, enclosure, "Floor", "Removable cover planning plane", ("-Layout.width / 2", 0, 0),
                ("Layout.width", "Layout.depth", "Layout.wall"), NAVY)
    # Displayed only in the clean appearance view. This is a neutral shape proxy with no
    # mounting interfaces or openings, independent of the restricted third-party meshes.
    appearance = group(doc, "Appearance", "Appearance massing | solid visual proxy")
    section_profile(doc, appearance, "ConceptMass",
                    [(0, 0), (203.6, 0), (203.6, 50), (188, 53), (114, 53),
                     (94, 95), (86, 96), (8, 42), (0, 34)], -98.5, 197, NAVY)
    presentation_screen = group(doc, "AppearanceFace", "Presentation glass and perimeter seat",
                               (0, "Layout.screenY", "Layout.screenZ"), DISPLAY_ROT, appearance)
    box(doc, presentation_screen, "BezelProxy", "Display face perimeter | appearance only",
        (-91, -54, -0.2), (182, 110, 2.5), NAVY)
    box(doc, presentation_screen, "GlassProxy", "Display glass | appearance only",
        (-82.55, -51.125, -0.9), (165.1, 102.25, 1), GLASS)
    ref = group(doc, "OriginalReference", "Original T-Scale reference geometry | local overlay")
    if local:
        add_meshes(doc, ref)
    else:
        ref.addProperty("App::PropertyString", "LocalReference", "Packaging").LocalReference = LOCAL.name

    doc.recompute()
    if App.GuiUp:
        for obj in (*helpers, limit, small, reserve, air, tools, appearance, ref, tag):
            obj.Visibility = False
    return doc


def bounds(shape):
    b = shape.BoundBox
    return (b.XMin, b.YMin, b.ZMin), (b.XMax, b.YMax, b.ZMax)


def world(obj):
    own = obj.Shape.copy()
    parents = [p for p in obj.InList if p.TypeId == "App::Part" and obj in p.Group]
    if parents:
        own.Placement = parents[0].getGlobalPlacement().multiply(own.Placement)
    return own


def concept(local=False):
    src = App.openDocument(str(SOURCE))
    doc = App.newDocument("PackagingLocal" if local else "PackagingStudy")
    build(doc, src, local)
    App.closeDocument(src.Name)
    return doc


if __name__ == "__main__":
    doc = concept()
    for key in ["DisplayGlass", "PiStack", "RibbonFold", "OptimizedPower", "LoadCell", "CradleSurface", "MaximumSpool", "MinimumSpool",
                "NFCBoard", "NFCSkin", "NFCRear", "Tag", "GPIOBoard", "GPIOTerminals", "ADC", "Floor", "PowerRoute"]:
        obj = doc.getObject(key)
        print(key, bounds(world(obj)), world(obj).isValid())
