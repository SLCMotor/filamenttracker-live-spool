"""Generate the Phase 1 reference document using FreeCAD's native parametric objects."""
from pathlib import Path
import re

import FreeCAD as App
import Part

HARDWARE = (0.69, 0.73, 0.78)
GLASS = (0.20, 0.30, 0.38)
BOARD = (0.15, 0.53, 0.34)
SPOOL = (0.29, 0.66, 0.31)
WIRING = (0.25, 0.55, 0.90)
AIRFLOW = (0.09, 0.78, 0.77)
SERVICE = (0.65, 0.41, 0.83)
UNVERIFIED = (1.0, 0.60, 0.18)
ROOT = Path(__file__).resolve().parents[1]
MODEL = ROOT / "cad" / "hardware" / "Live Spool V2 Hardware.FCStd"


def expression(value):
    if isinstance(value, str):
        import re
        return re.sub(r"\b[a-z][A-Za-z0-9]+\b", lambda match:
                      match[0] if match[0] in {"mm", "deg"} else "Parameters." + match[0], value)
    return f"{value} mm"


def place(obj, xyz):
    for axis, value in zip("xyz", xyz):
        obj.setExpression(f"Placement.Base.{axis}", expression(value))


def add(doc, group, type_id, name, label, color, opacity, source):
    obj = doc.addObject(type_id, name)
    obj.Label = label
    group.addObject(obj)
    obj.addProperty("App::PropertyString", "Evidence", "Phase 1").Evidence = source
    obj.addProperty("App::PropertyColor", "ReferenceColor", "Phase 1").ReferenceColor = color
    obj.addProperty("App::PropertyPercent", "ReferenceTransparency", "Phase 1").ReferenceTransparency = opacity
    if obj.ViewObject:
        obj.ViewObject.ShapeColor = color
        obj.ViewObject.Transparency = opacity
    return obj


def box(doc, group, name, label, xyz, dimensions, color=HARDWARE, opacity=0, source="Measurement register"):
    obj = add(doc, group, "Part::Box", name, label, color, opacity, source)
    for key, dimension in zip(("Length", "Width", "Height"), dimensions):
        obj.setExpression(key, expression(dimension))
    place(obj, xyz)
    return obj


def cylinder(doc, group, name, label, xyz, diameter, depth, color=HARDWARE,
             opacity=0, source="Measurement register", spool=False):
    obj = add(doc, group, "Part::Cylinder", name, label, color, opacity, source)
    obj.setExpression("Radius", expression(f"({diameter}) / 2" if isinstance(diameter, str) else diameter / 2))
    obj.setExpression("Height", expression(depth))
    if spool:
        obj.Placement = App.Placement(App.Vector(), App.Rotation(App.Vector(1, 0, 0), -90))
    place(obj, xyz)
    return obj


def cut(doc, group, name, label, body, tools, color, source):
    if len(tools) == 1:
        tool = tools[0]
    else:
        tool = doc.addObject("Part::Compound", name + "HoleTools")
        group.addObject(tool)
        tool.Links = tools
    result = add(doc, group, "Part::Cut", name, label, color, 0, source)
    result.Base = body
    result.Tool = tool
    for item in [body, tool, *tools]:
        if item.ViewObject:
            item.Visibility = False
        if not hasattr(item, "Construction"):
            item.addProperty("App::PropertyBool", "Construction", "Phase 1").Construction = True
    return result


def spreadsheet(doc):
    sheet = doc.addObject("Spreadsheet::Sheet", "Parameters")
    sheet.Label = "Parameters and measurement evidence"
    for column, heading in zip("ABCD", ("Alias", "Value", "Evidence", "Meaning")):
        sheet.set(column + "1", heading)
    sheet.setStyle("A1:D1", "bold", "add")
    sheet.setBackground("A1:D1", (0.75, 0.86, 0.91))
    for index, line in enumerate((ROOT / "hardware/measurements/parameters.psv").read_text(encoding="utf-8-sig").splitlines(), 2):
        alias, value, evidence, meaning = line.split("|")
        for column, content in zip("ABCD", (alias, value, evidence, meaning)):
            sheet.set(f"{column}{index}", content)
        sheet.setAlias(f"B{index}", alias)
    for column, width in zip("ABCD", (180, 115, 285, 480)):
        sheet.setColumnWidth(column, width)
    return sheet


def group(doc, key, label):
    obj = doc.addObject("App::DocumentObjectGroup", key)
    obj.Label = label
    return obj


def display(doc, physical, wires, air, service):
    front = ("-displayWidth / 2", "-displayHeight / 2")
    box(doc, physical, "DisplayGlass", "ELECROW front glass", (*front, 0),
        ("displayWidth", "displayHeight", "glassThickness"), GLASS)
    box(doc, physical, "DisplayFrame", "ELECROW frame envelope", (*front, "glassThickness"),
        ("displayWidth", "displayHeight", "frameThickness - glassThickness"))
    box(doc, physical, "PiStack", "Pi 5, active cooler, NVMe and SSD | rigid envelope",
        ("stackOffsetX - stackWidth / 2", "stackOffsetY - stackHeight / 2", "frameThickness"),
        ("stackWidth", "stackHeight", "rigidDepth - frameThickness"), UNVERIFIED, 35,
        "Rigid overall depth measured. Planar footprint and XY placement are placeholders.")
    for index, (sx, sy) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1)), 1):
        x = f"postOffsetX + ({sx}) * postPitchX / 2"
        y = f"postOffsetY + ({sy}) * postPitchY / 2"
        z = "frameThickness"
        post = cylinder(doc, physical, f"Post{index}Stock", "Display post stock", (x, y, z),
                        "postOD", "postFaceDepth - frameThickness")
        drill = cylinder(doc, physical, f"Post{index}Pilot", "Illustrative post bore", (x, y, "postFaceDepth - 3 mm"),
                         "postThread", 4)
        cut(doc, physical, f"DisplayPost{index}", f"Display mounting post {index} | centered-pattern hypothesis",
            post, [drill], HARDWARE, "Pitch and outside diameter measured. Pattern datum and bore depth unverified.")
        cylinder(doc, service, f"DisplayTool{index}", f"Post {index} driver and removal reservation",
                 (x, y, "postFaceDepth"), "toolDiameter", "toolDepth", SERVICE, 78, "Proposed")
    box(doc, wires, "USBPlug", "Touch USB protrusion | rear view right",
        ("displayWidth / 2", "plugOffsetY - plugSpan / 2", "glassThickness"),
        ("usbExtension", "plugSpan", "plugSpan"), WIRING, 65, "Protrusion measured. Plug footprint unverified.")
    box(doc, wires, "DisplayRibbon", "GPIO ribbon bend | provisional",
        ("stackOffsetX - ribbonSpan / 2", "stackOffsetY - ribbonRun / 2", "rigidDepth"),
        ("ribbonSpan", "ribbonRun", "gpioRise"), WIRING, 72, "Estimated 28 mm reserve, actual fold and routing open.")
    box(doc, wires, "DisplayPower", "USB-C elbow and rear power bend | provisional",
        ("stackOffsetX + stackWidth / 2 - powerSpan", "stackOffsetY - stackHeight / 2", "frameThickness"),
        ("powerSpan", "powerRun", "totalDepth - frameThickness"), WIRING, 78,
        "The nominal 6 mm depth budget is additive. Connector datum and bend sweep require measurement.")
    box(doc, air, "PiAirflow", "Active cooler airflow | provisional inspection volume",
        ("stackOffsetX - airSpan / 2", "stackOffsetY + stackHeight / 2 - airRun", "rigidDepth - airDepth / 2"),
        ("airSpan", "airRun", "airDepth"), AIRFLOW, 75, "Illustrative keepout. Actual fan location and flow path open.")


def load_cell(doc, physical, service, uncertain):
    stock = box(doc, physical, "LoadStock", "Load cell stock", (0, 85, 0), ("loadLength", "loadWidth", "loadHeight"))
    drills = []
    for index in range(1, 5):
        center = f"loadCenter{index}"
        z = -1 if index < 3 else "loadHeight - loadBoreDepth"
        drills.append(cylinder(doc, physical, f"LoadHole{index}", f"Load cell M4 thread envelope {index}",
                                (center, "85 mm + loadWidth / 2", z), "loadScrew", "loadBoreDepth + 1 mm"))
    cut(doc, physical, "LoadCell", "5 kg bar load cell", stock, drills, HARDWARE,
        "External envelope measured. Mounting face, depth and opposite-end symmetry unverified.")
    for end, x in [("Fixed", 0), ("Moving", "loadLength - loadEndPad")]:
        box(doc, uncertain, f"Load{end}End", f"{end} end | assignment to verify",
            (x, 85, "loadHeight"), ("loadEndPad", "loadWidth", 1), UNVERIFIED, 65,
            "End assignment and face orientation are illustrative until verified.")
    for name, z in (("Above", "loadHeight"), ("Below", "-loadFlexHeight")):
        box(doc, service, f"Flex{name}", f"Free flexure | {name.lower()} the bar",
            ("loadEndPad", 85, z), ("loadLength - 2 * loadEndPad", "loadWidth", "loadFlexHeight"),
            SERVICE, 75, "Proposed visualization; no overload-stop gap is set.")


def amplifier_and_reader(doc, physical, wires, uncertain):
    box(doc, physical, "ADC", "NAU7802 board and rigid components | revision unverified", (111, 85, 0),
        ("adcWidth", "adcHeight", "adcDepth"), BOARD, 0, "Published candidate bounds; Adafruit revision open.")
    for i, (x, y) in enumerate((("111 mm + adcEdgeInset", "85 mm + adcEdgeInset"),
                                ("111 mm + adcWidth - adcEdgeInset", "85 mm + adcEdgeInset"),
                                ("111 mm + adcEdgeInset", "85 mm + adcHeight - adcEdgeInset"),
                                ("111 mm + adcWidth - adcEdgeInset", "85 mm + adcHeight - adcEdgeInset")), 1):
        cylinder(doc, uncertain, f"ADCLocator{i}", f"NAU7802 mounting locator {i} | illustration only",
                 (x, y, "adcDepth"), 2, 1, UNVERIFIED, 35, "Exact mounting hole diameter and coordinates open.")
    box(doc, wires, "ADCFirstWire", "NAU7802 wiring | first extent, axis unverified",
        ("111 mm + adcWidth", "85 mm + adcHeight - adcWireBand", 0), ("adcWire1", "adcWireBand", "adcWireBand"),
        WIRING, 72, "First measured extent drawn on an illustrative approach axis from a placeholder datum.")
    box(doc, wires, "ADCSecondWire", "NAU7802 wiring | second extent, axis unverified",
        (111, "85 mm - adcWire2", 0), ("adcWireBand", "adcWire2", "adcWireBand"), WIRING, 72,
        "Second measured extent shown separately; do not use these placeholder axes to add the measurements.")
    box(doc, physical, "NFCBoard", "PN532 V3-style rigid module envelope", (218, 85, 0),
        ("nfcWidth", "nfcHeight", "nfcModuleDepth"), (0.72, 0.20, 0.19), 0,
        "Measured outline with published nominal module thickness.")
    plug_x = "218 mm + (nfcWidth - nfcPlugSpan) / 2"
    box(doc, physical, "NFCPlug", "PN532 right-angle connector | illustrative footprint",
        (plug_x, 85, "nfcModuleDepth"), ("nfcPlugSpan", "nfcPlugRun", "nfcAssemblyDepth - nfcModuleDepth"),
        UNVERIFIED, 25, "Connector occupies measured overall thickness; position and footprint unverified.")
    box(doc, wires, "NFCWire", "PN532 wiring | exits downward in the proposed orientation",
        (plug_x, "85 mm - nfcWireRun", 0), ("nfcPlugSpan", "nfcWireRun", "nfcAssemblyDepth"),
        WIRING, 72, "15 mm run measured; wiring footprint approximate.")
    for i, sign in enumerate((-1, 1), 1):
        cylinder(doc, uncertain, f"NFCHole{i}", f"PN532 diagonal locator {i} | 25 × 25 hypothesis",
                 (f"218 mm + (nfcWidth + ({sign}) * nfcPitchX) / 2",
                  f"85 mm + (nfcHeight + ({sign}) * nfcPitchY) / 2", "nfcModuleDepth"),
                 "nfcScrew", 1, UNVERIFIED, 35, "The reported 37 mm diagonal conflicts with this 35.36 mm hypothesis.")


def gpio(doc, physical, wires, service):
    stock = box(doc, physical, "GPIOStock", "GPIO breakout laminate stock", (100, -69, "gpioStandoff"),
                ("gpioLength", "gpioWidth", "gpioBoardThickness"), BOARD)
    holes = []
    for i, sign in enumerate((-1, 1), 1):
        x = f"100 mm + (gpioLength + ({sign}) * gpioHolePitch) / 2"
        y = "-69 mm + gpioWidth / 2"
        holes.append(cylinder(doc, physical, f"GPIOHole{i}", f"GPIO mounting hole stock {i}",
                              (x, y, "gpioStandoff - 1 mm"), "gpioScrew", "gpioBoardThickness + 2 mm"))
        cylinder(doc, physical, f"GPIOStandoff{i}", f"GPIO plastic standoff {i}", (x, y, 0), 4, "gpioStandoff",
                 UNVERIFIED, 30, "Published height. Diameter and centerline are approximated.")
    cut(doc, physical, "GPIOBoard", "GPIO screw-terminal breakout PCB", stock, holes, BOARD,
        "Owner drawing pitch; centered row and bore modeled at nominal screw diameter.")
    block = ("100 mm + (gpioLength - terminalLength) / 2", -69)
    z = "gpioStandoff + gpioBoardThickness"
    box(doc, physical, "GPIOTerminals", "GPIO terminal blocks", (*block, z),
        ("terminalLength", "gpioTerminalWidth", "gpioBareHeight - gpioBoardThickness"), (0.26, 0.47, 0.26))
    box(doc, physical, "GPIORibbonPort", "GPIO ribbon connector | simplified body",
        (block[0], "-69 mm + gpioWidth - gpioTerminalWidth", z),
        ("terminalLength", "gpioTerminalWidth", "gpioBareHeight - gpioBoardThickness"), UNVERIFIED, 25,
        "Published height of breakout, connector footprint and position unverified.")
    box(doc, wires, "GPIOReserve", "GPIO breakout and cable reservation | 70 × 35 × 35",
        ("100 mm + (gpioLength - gpioReserveLength) / 2", "-69 mm - (gpioReserveWidth - gpioWidth) / 2", 0),
        ("gpioReserveLength", "gpioReserveWidth", "gpioReserveHeight"), WIRING, 79, "Proposed planning reservation.")
    box(doc, service, "GPIODriver", "GPIO terminal screwdriver access",
        (*block, "gpioStandoff + gpioBareHeight"),
        ("terminalLength", "gpioTerminalWidth", "gpioToolDepth"), SERVICE, 70, "Illustrative vertical access.")


def build():
    doc = App.newDocument("LiveSpoolV2Hardware")
    doc.Label = "Live Spool V2 | Phase 1 hardware references"
    doc.Comment = "Component review layout. Display is drawn rear-side up, Z normal to glass. No installed positions."
    spreadsheet(doc)
    display_parts = group(doc, "DisplayHardware", "01 | ELECROW display and Raspberry Pi 5 stack")
    load = group(doc, "LoadCellHardware", "02 | 5 kg weighing load cell")
    adc = group(doc, "NFCAndADC", "03–04 | NAU7802 amplifier and PN532 reader")
    breakout = group(doc, "GPIOHardware", "05 | GPIO terminal breakout")
    spools = group(doc, "Spools", "06 | Large and small spool bounds")
    feet = group(doc, "RubberFeet", "07 | FurniMate rubber feet")
    wires = group(doc, "WiringReservations", "Wiring and connector volumes | blue")
    air = group(doc, "AirflowReservations", "Airflow volume | cyan")
    service = group(doc, "ServiceReservations", "Service and free flexure volumes | violet")
    uncertain = group(doc, "UnverifiedGeometry", "Unverified locators and load ends | amber")
    display(doc, display_parts, wires, air, service)
    load_cell(doc, load, service, uncertain)
    amplifier_and_reader(doc, adc, wires, uncertain)
    gpio(doc, breakout, wires, service)
    cylinder(doc, spools, "MaximumSpool", "Maximum spool | round 200 × 68 envelope",
             (12, 178, "maxDiameter / 2"), "maxDiameter", "maxWidth", SPOOL, 45,
             "Bounding cylinder, axis along review layout Y.", spool=True)
    cylinder(doc, spools, "MinimumSpool", "Minimum spool | 140 × 36.5 envelope",
             (211, 178, "minDiameter / 2"), "minDiameter", "minWidth", SPOOL, 45,
             "Bounding cylinder, axis along review layout Y.", spool=True)
    for i, (x, y) in enumerate(((208, -70), (238, -70), (208, -40), (238, -40)), 1):
        box(doc, feet, f"Foot{i}", f"FurniMate foot {i}", (x, y, 0), ("footWidth", "footWidth", "footHeight"),
            (0.21, 0.22, 0.24), 0, "Uncompressed nominal envelope, 22 mm pad is a separate design allowance.")
    doc.recompute()
    validate_shapes(doc)
    return doc


def validate_shapes(doc):
    shapes = [obj for obj in doc.Objects if hasattr(obj, "ReferenceColor")
              and not getattr(obj, "Construction", False)]
    for obj in doc.Objects:
        if "Invalid" in obj.State or "Error" in obj.State:
            raise RuntimeError(f"{obj.Name}: {obj.State}")
    for obj in shapes:
        if obj.Shape.isNull() or not obj.Shape.isValid() or len(obj.Shape.Solids) != 1:
            raise RuntimeError(f"Invalid solid: {obj.Name}")
    return len(shapes)


def save_model():
    doc = build()
    if App.GuiUp:
        import FreeCADGui as Gui
        Gui.activeDocument().activeView().viewAxonometric()
        Gui.activeDocument().activeView().fitAll()
    doc.saveAs(str(MODEL))
    return doc


if __name__ == "__main__":
    save_model()
