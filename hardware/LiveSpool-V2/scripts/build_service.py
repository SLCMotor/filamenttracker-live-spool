"""Phase 6 native service cover, electronics carriers and removable power grip."""
import FreeCAD as App

from build_packaging import ROOT, V, box, clear_path, group, new, place, world
from build_enclosure import bore
from build_weighing import cut, fusion, role
from build_nfc import ASSEMBLY as PHASE5, BLACK, CABLE, STEEL, ALONG_Y


ASSEMBLY = ROOT / "cad/assemblies/Live Spool V2 - Phase 6 Service.FCStd"
BOARD = (0.23, 0.43, 0.29)
TERMINAL = (0.35, 0.54, 0.37)
AMBER = (0.90, 0.55, 0.21)
CLIP = (0.21, 0.25, 0.28)
AIR = (0.20, 0.63, 0.79)
COVER = "Layout.p6CoverT"
LUG_TOP = "Layout.p6BossTop"
RIM_X = "Layout.width/2"


def params(sheet):
    sheet.set("A220", "PHASE 6 ELECTRONICS AND SERVICE")
    sheet.setBackground("A220:C220", (0.76, 0.88, 0.76))
    path = ROOT / "hardware/measurements/phase6-service-parameters.psv"
    rows = (line for line in path.read_text(encoding="utf-8-sig").splitlines() if line and not line.startswith("#"))
    for row, line in enumerate(rows, 221):
        alias, value, evidence = line.split("|")
        sheet.set(f"A{row}", alias)
        sheet.set(f"B{row}", value)
        sheet.setAlias(f"B{row}", alias)
        sheet.set(f"C{row}", evidence)


def tool_set(doc, tree, key, shapes):
    return fusion(doc, tree, key, key, shapes)


def finish(obj, tint=BLACK):
    role(obj, tint)
    return obj


def side_x(direction, inset, width):
    return f"-({inset})" if direction < 0 else f"({inset})-({width})"


def hexagon(doc, tree, key, x, y, z, height, color=STEEL, pocket=False):
    obj = new(doc, tree, "Part::Prism", key, "M4 nut pocket" if pocket else "Existing M4 nut", color)
    obj.Polygon = 6
    obj.setExpression("Circumradius", "Layout.p6NutAF/sqrt(3)" if pocket else "7 mm/sqrt(3)")
    obj.setExpression("Height", height)
    place(obj, (x, y, z))
    return obj


def cover_and_seats(doc, tree, printed, hardware, service, air):
    bx, by, radius = "-Layout.width/2+Layout.p6Inset", "Layout.p6Inset", "Layout.p6CoverR"
    width, depth = "Layout.width-2*Layout.p6Inset", "Layout.depth-2*Layout.p6Inset"
    pieces = [
        box(doc, tree, "P6FloorStock", "Straight left and right edge stock",
            (bx, f"{by}+{radius}", 0), (width, f"{depth}-2*{radius}", COVER), BLACK),
        box(doc, tree, "P6FloorSpan", "Straight front and rear edge stock",
            (f"{bx}+{radius}", by, 0), (f"{width}-2*{radius}", depth, COVER), BLACK),
    ]
    for i, (x, y) in enumerate(((f"{bx}+{radius}", f"{by}+{radius}"),
                                 (f"{bx}+{radius}", f"{by}+{depth}-{radius}"),
                                 (f"{bx}+{width}-{radius}", f"{by}+{radius}"),
                                 (f"{bx}+{width}-{radius}", f"{by}+{depth}-{radius}")), 1):
        pieces.append(bore(doc,tree,f"P6FloorRound{i}","Concentric R12-offset corner",
                         (x,y,0),f"2*{radius}",COVER,BLACK))
    stock = fusion(doc, tree, "P6FloorPlan", "Parametric R12-offset cover outline", pieces)
    cover_bits = [stock]
    case_bits, case_voids, cover_voids = [], [], []
    for i, (side, station) in enumerate(((-1, "F"), (1, "F"), (-1, "R"), (1, "R")), 1):
        x = f"({side})*Layout.p6ScrewX"
        y = "Layout.p6ScrewRL" if station == "R" and side < 0 else "Layout.p6Screw" + station
        case_bits += [
            box(doc, tree, f"P6CoverWeb{i}", "Low shell web to closure compression lug",
                (side_x(side, f"{RIM_X}-1 mm", f"{RIM_X}-Layout.p6ScrewX+5.2 mm"),
                 f"{y}-4.8 mm", COVER),
                (f"{RIM_X}-Layout.p6ScrewX+5.2 mm", 9.6, 3.0), BLACK),
            box(doc, tree, f"P6Lug{i}", "Fixed M4 closure lug with side-loaded nut",
                (f"{x}-5.0 mm", f"{y}-5.8 mm", f"{COVER}+2.6 mm"),
                (10, 11.6, f"Layout.p6NutZ+Layout.p6NutH+1.4 mm-{COVER}-2.6 mm"), BLACK),
        ]
        # A local cover tower carries the compression seat. Round pocket mouth clears a socket head.
        cover_bits.append(bore(doc, tree, f"P6ClosureTower{i}", "Reinforced cover screw column",
            (x, y, f"{COVER}-0.25 mm"), "12.2 mm", f"{LUG_TOP}-{COVER}+0.25 mm", BLACK))
        cover_voids += [
            bore(doc, tree, f"P6CapPocket{i}", "M4 head recessed above desk side",
                 (x, y, -.2), "Layout.p6CapPD", "Layout.p6CapSeat+0.2 mm"),
            bore(doc, tree, f"P6CoverThrough{i}", "M4 plate pass-through", (x, y, "Layout.p6CapSeat-0.1 mm"),
                 "Layout.p6M4Clear", f"{LUG_TOP}-Layout.p6CapSeat+0.2 mm"),
        ]
        nutslot = hexagon(doc, tree, f"P6NutCut{i}", x, y, "Layout.p6NutZ", "Layout.p6NutH", pocket=True)
        case_voids += [
            nutslot,
            box(doc, tree, f"P6NutEntry{i}", "Side-loading slot, held by pocket flats and cover screw",
                (x if side < 0 else f"{x}-4.35 mm", f"{y}-Layout.p6NutAF/2", "Layout.p6NutZ"),
                (4.35, "Layout.p6NutAF", "Layout.p6NutH")),
            box(doc, tree, f"P6NutDimple{i}", "Narrow nut-entry throat for retention without adhesive",
                (f"{x}+4.30 mm" if side < 0 else f"{x}-5.15 mm", f"{y}-3.47 mm", "Layout.p6NutZ"),
                (0.85, 6.94, "Layout.p6NutH")),
            bore(doc, tree, f"P6CaseBoltHole{i}", "Case clearance for captive M4",
                (x, y, f"{COVER}-0.1 mm"), "Layout.p6M4Clear", "11.5 mm"),
            bore(doc, tree, f"P6SeatBossRelief{i}", "Relieve case web around cover tower",
                (x, y, f"{COVER}-0.03 mm"), "12.32 mm", f"{LUG_TOP}-{COVER}+0.03 mm"),
        ]
        hexagon(doc, hardware, f"P6Nut{i}", x, y, "Layout.p6NutZ+0.12 mm", "3.2 mm")
        bore(doc, hardware, f"P6CoverHead{i}", "Existing M4 × 8 socket head",
             (x, y, "Layout.p6CapSeat-4 mm"), "7 mm", "4 mm")
        bore(doc, service, f"P6CoverDriver{i}", "Straight access from beneath station",
             (x, y, -40), "5.5 mm", "40 mm+Layout.p6CapSeat-4 mm", STEEL)
        # Foot face retains the inherited position. A short top seat delivers the support reaction to the shell.
        fy = "Layout.footFrontY" if station == "F" else "Layout.footRearY"
        fx = f"({side})*Layout.footX"
        cover_voids.append(box(doc, tree, f"P6FootPocket{i}", "Shallow 22 square foot landing",
            (f"{fx}-Layout.p6Pad/2", f"{fy}-Layout.p6Pad/2", -.10),
            ("Layout.p6Pad", "Layout.p6Pad", "Layout.p6PadPocket+0.1 mm")))
        sx = f"({side})*(Layout.footX+7 mm)"
        sy = f"{fy}-6 mm" if station == "F" else f"{fy}-5 mm"
        cover_bits.append(box(doc, tree, f"P6FootSeat{i}", "Upper foot compression pad",
            (f"{sx}-4 mm", f"{sy}-4 mm", f"{COVER}-0.2 mm"), (8,8,2.55)))
        # The covering seat slides straight down without entering the stationary beam.
        case_bits.append(box(doc, tree, f"P6FootBridge{i}", "Fixed shell-to-foot compression bridge",
            (side_x(side, f"{RIM_X}-0.8 mm", f"{RIM_X}-Layout.footX-3.4 mm"),
             f"{sy}-4 mm", f"{COVER}+2.35 mm"),
            (f"{RIM_X}-Layout.footX-3.4 mm", 8, 1.25), BLACK))
    for i, y in enumerate((39, 191), 1):
        cover_bits.append(box(doc, tree, f"P6SkinRib{i}", "Low internal cover stiffening rib",
                           (-71, y, f"{COVER}-0.10 mm"), (142, 4.5, 1.50)))
    for label, x0 in (("Intake", -48), ("Return", 18)):
        for i in range(7):
            x = f"{x0} mm+{i}*Layout.p6VentPitch"
            y = "Layout.p6VentY"
            key = f"P6{label}{i}"
            cover_voids.append(box(doc, tree, key+"Web", "Molded vent straight section",
                (f"{x}-Layout.p6VentW/2", f"{y}-(Layout.p6VentL-Layout.p6VentW)/2", -1),
                ("Layout.p6VentW", "Layout.p6VentL-Layout.p6VentW", f"{COVER}+2 mm")))
            for s, t in (("F",-1),("R",1)):
                cover_voids.append(bore(doc, tree, key+s, "Round end protects vent web",
                    (x, f"{y}+({t})*(Layout.p6VentL-Layout.p6VentW)/2", -1), "Layout.p6VentW", f"{COVER}+2 mm"))
        box(doc, air, f"P6{label}Air", f"Discreet bottom {label.lower()} plenum",
            (x0-2.1, "Layout.p6VentY-10 mm", -5), (40.2, 20, f"{COVER}+7 mm"), AIR, 80)
    body = fusion(doc, tree, "P6CoverSolid", "Single-piece reinforced bottom plate", cover_bits)
    cover = finish(cut(doc, printed, "BottomServiceCover", "Matte black PETG | removable bottom service cover",
                body, tool_set(doc, tree, "P6FloorCuts", cover_voids)))
    # The original feet remain reference copies and move only 0.18 mm into their locating pockets.
    for i in range(1,5):
        position = doc.getObject(f"FootSeat{i}")
        position.setExpression("Placement.Base.z", "Layout.p6PadPocket-Layout.p6FeetH")
    return cover, case_bits, case_voids


def gpio(doc, tree, printed, tools, hardware):
    # A narrow beam passes over the two existing standoffs. Two ribs tie the beam to the right case wall.
    x = "Layout.p6GPIOPinX"
    z = "Layout.p6GPIOPlane"
    y = "Layout.p6GPIOFront+(Layout.p6GPIOL-Layout.p6GPIOPitch)/2"
    stock = [box(doc, tree, "P6GPIOSpine", "Backbone above current downward-facing terminal assembly",
                (f"{x}-3.5 mm", f"{y}-3.8 mm", z),
                (7, "Layout.p6GPIOPitch+7.6 mm", "Layout.p6GPIOPlateT"), BLACK)]
    cuts, lands, land_cuts = [], [], []
    for i, mount_y in enumerate((145, 167), 1):
        stock.append(box(doc, tree, f"P6GPIORib{i}", "Draw-down bridge outboard of GPIO",
                (x, mount_y-3.8, z), (f"Layout.p6GPIOFitX-{x}+4.7 mm", 7.6, "Layout.p6GPIOPlateT"), BLACK))
        lands.append(box(doc, tree, f"P6GPIOLand{i}", "Short receiver transfers mounting loads into side wall",
                ("Layout.p6GPIOFitX-4.3 mm", mount_y-4.7, f"{z}+Layout.p6GPIOPlateT"),
                (f"{RIM_X}-Layout.p6GPIOFitX+3.5 mm", 9.4, 5.9), BLACK))
        hx = "Layout.p6GPIOFitX"
        cuts.append(bore(doc, tree, f"P6GPIOClear{i}", "M4 carrier through hole",
                (hx, mount_y, f"{z}-0.2 mm"), "Layout.p6M4Clear", "Layout.p6GPIOPlateT+0.35 mm"))
        land_cuts.append(bore(doc, tree, f"P6GPIOPilot{i}", "Case boss M4 trial pilot",
                (hx,mount_y,f"{z}+Layout.p6GPIOPlateT-0.2 mm"), "3.25 mm", "5.2 mm"))
        bore(doc, hardware, f"P6GPIOM4{i}", "Existing M4 × 8 carrier screw",
                (hx,mount_y,f"{z}-4 mm"), "7 mm", "4 mm")
        bore(doc, tools, f"P6GPIODriver{i}", "Right bay carrier socket access",
                (hx,mount_y,-25), "5 mm", f"{z}+21 mm")
    for i, hy in enumerate((y,f"{y}+Layout.p6GPIOPitch"), 1):
        cuts.append(bore(doc, tree, f"P6GPIOStandoffSeat{i}", "Recess for existing M2.5 × 6 head",
                (x,hy,f"{z}+Layout.p6GPIOPlateT-1 mm"), "5 mm", "1.15 mm"))
        cuts.append(bore(doc, tree, f"P6GPIOBoardHole{i}", "Retain verified 58 mm standoff spacing",
                (x,hy,f"{z}-0.1 mm"), "2.65 mm", "Layout.p6GPIOPlateT+0.2 mm"))
        bore(doc, hardware, f"P6GPIOM25{i}", "Existing M2.5 × 6 standoff head",
              (x, hy, f"{z}+Layout.p6GPIOPlateT-1 mm"), "4.4 mm", "1.6 mm")

    # Keep the package dimensions in the Phase 6 sheet. Inherited reference parts keep their orientation.
    doc.GPIO.setExpression("Placement.Base.x", "Layout.p6GPIOPinX-Layout.p6GPIOW/2")
    doc.GPIO.setExpression("Placement.Base.y", "Layout.p6GPIOFront")
    doc.GPIO.setExpression("Placement.Base.z", "Layout.p6GPIOPlane")
    body = fusion(doc, tree, "P6GPIOStock", "Stationary removable GPIO carrier stock", stock)
    return finish(cut(doc, printed, "GPIOMount", "Removable GPIO screw-terminal carrier", body,
                      tool_set(doc,tree,"P6GPIOCuts",cuts))), lands, land_cuts


def adc(doc, tree, printed, hardware, service):
    # Two horizontal edge channels support the verified PCB outline. The slide avoids assuming hole positions.
    x, y, z = "Layout.p6ADCX", "Layout.p6ADCY", "Layout.p6ADCZ"
    end = f"{x}+Layout.p6ADCL"
    base = []
    for j, key in enumerate(("Front", "Rear")):
        yp = f"{y}-1.95 mm" if j == 0 else f"{y}+Layout.p6ADCW-1.2 mm"
        base.append(box(doc, tree, f"P6ADC{key}Rail", "Edge channel with clear open solder span",
                  (f"{x}-1.4 mm", yp, f"{z}-Layout.p6ADCT-1.15 mm"),
                  ("Layout.p6ADCL+2.8 mm", 3.15, "Layout.p6ADCT+3.6 mm"), BLACK))
    base.append(box(doc, tree, "P6ADCBridge", "Closes outboard end of ADC slide",
                    (f"{x}-7.5 mm", f"{y}-1.2 mm", f"{z}+0.4 mm"),
                    (7.9, "Layout.p6ADCW+2.4 mm", 3.15), BLACK))
    lands, drills, cuts = [], [], []
    for i, sy in enumerate((132.9, 148.4), 1):
        ax = f"{x}-4.5 mm"
        cuts.append(bore(doc, tree, f"P6ADCThrough{i}", "Carrier case M4 pass-through",
              (ax,sy,f"{z}+0.3 mm"), "Layout.p6M4Clear", "3.4 mm"))
        lands.append(box(doc, tree, f"P6ADCLand{i}", "Separate left bay shell-fixed mount seat",
              ("-Layout.width/2+1 mm", sy-4.2, f"{z}+3.55 mm"),
              (f"{x}+Layout.width/2-1 mm", 8.4, 5.45), BLACK))
        drills.append(bore(doc, tree, f"P6ADCPilot{i}", "M4 PETG carrier pilot",
                (ax,sy,f"{z}+3.43 mm"), "3.25 mm", "5.20 mm"))
        bore(doc, hardware, f"P6ADCM4{i}", "Existing M4 × 8 ADC carrier screw",
             (ax, sy, f"{z}-3.60 mm"), "7 mm", "4 mm")
        bore(doc, service, f"P6ADCDriver{i}", "Straight ADC tray removal driver",
             (ax,sy,-25),"5 mm",f"{z}+21.4 mm")
    slot = box(doc, tree, "P6ADCEdgeSlot", "Slip allowance leaves only laminate edge captured",
         (f"{x}-0.28 mm", f"{y}-Layout.p6ADCPlay/2", f"{z}-Layout.p6ADCT-Layout.p6ADCPlay/2"),
         ("Layout.p6ADCL+8.5 mm", "Layout.p6ADCW+Layout.p6ADCPlay", "Layout.p6ADCT+Layout.p6ADCPlay"))
    cuts.append(slot)
    # A U-shaped end tie eye feeds the fixed-side leads without pulling the cell.
    base += [
        box(doc, tree, "P6ADCTieL", "ADC loom tie eye cheek", (f"{x}-2 mm", f"{y}-5 mm", f"{z}+0.8 mm"), (2,4.1,2.8)),
        box(doc, tree, "P6ADCTieR", "ADC loom tie eye cheek", (f"{x}+2.5 mm", f"{y}-5 mm", f"{z}+0.8 mm"), (2,4.1,2.8)),
        box(doc, tree, "P6ADCTieBridge", "Reusable tie eye bridge", (f"{x}-1.1 mm", f"{y}-5 mm", f"{z}+2.6 mm"), (4.5,1.2,1.0)),
    ]
    latch_x, latch_y = f"{end}+4.4 mm", f"{y}+Layout.p6ADCW+0.6 mm"
    base.append(box(doc, tree, "P6ADCLatchBoss", "Captive ADC latch pilot seat",
                (f"{end}-0.55 mm",f"{latch_y}-3.1 mm",f"{z}-2.74 mm"),(8.4,6.2,5.59), BLACK))
    cuts.append(bore(doc, tree, "P6ADCLatchPilot", "M4 × 6 pilot for replaceable latch",
                (latch_x,latch_y,f"{z}-2.82 mm"),"3.25 mm","4.95 mm"))
    cuts.append(box(doc, tree, "P6ADCLatchNotch", "Free downward withdrawal of hook",
          (f"{end}+0.19 mm", f"{latch_y}-2.65 mm", f"{z}-3.25 mm"), (1.48,1.5,4.16)))
    latch_parts = [
        box(doc, tree, "P6ADCLatchPlate", "Latch base resting beneath right-hand rail",
                  (f"{end}+0.35 mm",f"{latch_y}-3.2 mm",f"{z}-4.59 mm"),(7.55,6.4,1.85),BLACK),
        box(doc, tree, "P6ADCLatchHook", "Releasable stop against bare laminate end",
                  (f"{end}+0.35 mm",f"{latch_y}-2.5 mm",f"{z}-3.15 mm"),(1.08,1.2,3.90),BLACK),
    ]
    latch = fusion(doc, tree, "P6ADCLatchStock", "ADC cassette removable end stop", latch_parts)
    finish(cut(doc, printed, "ADCEndLatch", "Removable ADC edge-slide end latch",
               latch,bore(doc,tree,"P6ADCLatchHole","M4 retained latch through-hole",
                          (latch_x,latch_y,f"{z}-4.70 mm"), "Layout.p6M4Clear","2.14 mm")))
    bore(doc,hardware,"P6ADCLatchScrew","Existing M4 × 6 latch screw",
         (latch_x,latch_y,f"{z}-8.59 mm"),"7 mm","4 mm")
    bore(doc,service,"P6ADCLatchTool","Straight latch release path from beneath",
         (latch_x,latch_y,-26),"5 mm",f"26 mm+{z}-8.59 mm")
    body = fusion(doc, tree, "P6ADCStock", "ADC edge carrier and tie eye", base)
    model = finish(cut(doc, printed, "ADCMount", "Removable NAU7802 edge cassette", body,
                tool_set(doc, tree, "P6ADCCuts", cuts)))

    board = box(doc, hardware, "P6ADCPCB", "NAU7802 candidate-size laminate | terminal facing down",
                (x,y,f"{z}-Layout.p6ADCT"), ("Layout.p6ADCL","Layout.p6ADCW","Layout.p6ADCT"), BOARD)
    box(doc, hardware, "P6ADCTerminal", "Photographed four-way terminal | measured profile pending",
        (f"{x}+4.4 mm", f"{y}+2.15 mm", f"{z}-Layout.p6ADCT-Layout.p6ADCTerm"),
        (16.6,7.2,"Layout.p6ADCTerm"),TERMINAL)
    for key, px in (("L",f"{x}-0.3 mm"),("R",f"{end}-4.8 mm")):
        box(doc, hardware, "P6ADCQT"+key, "Side plug envelope | exact socket orientation open",
            (px, f"{y}+9.5 mm", f"{z}-Layout.p6ADCT-4.4 mm"), (5.1,6.0,4.4), CLIP)
    box(doc, hardware, "P6ADCSolder", "Keep clear of solder and pads on back of board",
        (f"{x}+3 mm",f"{y}+3 mm",z),("Layout.p6ADCL-6 mm","Layout.p6ADCW-6 mm","Layout.p6ADCSolder"), AMBER,72)
    box(doc, service, "P6ADCTermDriver", "Four-position terminal tool corridor from below",
        (f"{x}+4.1 mm",f"{y}+3.8 mm",-28),(17.2,4.5,f"28 mm+{z}-Layout.p6ADCT-Layout.p6ADCTerm"), CLIP,72)
    box(doc, service, "P6ADCWired", "52.30 × 25.94 wiring reservation | axes pending physical confirmation",
        (f"{x}-0.30 mm",f"{y}-14.65 mm",5),("Layout.p6ADCWireW","Layout.p6ADCWireL",19), AMBER,83)
    return model, lands, drills


def cable_hardware(doc, tree, printed, hardware, tools, wiring):
    x,z = "Layout.p6PortX","Layout.p6PowerZ"
    y = "Layout.depth-13.6 mm"
    grip_y = f"{y}-3.1 mm"
    channel = bore(doc, tree, "P6PowerGripTool", "Rounded conforming cable saddle",
          (x,f"({grip_y})-0.5 mm",z),"Layout.p6Grip","7.8 mm", rotation=ALONG_Y)
    lands, drills, jaw_drills = [], [], []
    for i,side in enumerate((-1,1),1):
        axis = f"{x}+({side})*7.9 mm"
        lands.append(box(doc, tree, f"P6PowerLand{i}", "Rear port wing with blind reusable M4 pilot",
              (f"{axis}-3.6 mm", f"{y}-3.1 mm","Layout.p6PowerZ+6.3 mm"), (8.7 if side > 0 else 7.4,14.8,8.8)))
        drills.append(bore(doc, tree, f"P6PowerPilot{i}", "Blind M4 tapped PETG wing",
             (axis,y,"Layout.p6PowerZ+6.18 mm"),"3.25 mm","8.2 mm"))
        jaw_drills.append(bore(doc, tree, f"P6JawBore{i}", "M4 jaw through-hole",
             (axis,y,"Layout.p6PowerZ-3.1 mm"),"Layout.p6M4Clear","9.6 mm"))
        bore(doc, hardware, f"P6PowerM4{i}", "M4 × 16 low-deck strain-relief screw",
             (axis,y,"Layout.p6PowerZ-7 mm"),"7 mm","4 mm")
        bore(doc, tools, f"P6PowerDriver{i}", "Accessible from open underside",
             (axis,y,-30),"5.5 mm","30 mm+Layout.p6PowerZ-7 mm")
    jaw_tools = tool_set(doc,tree,"P6JawTools",[channel,*jaw_drills])
    for side, dz, depth in (("Upper",0,6.3),("Lower",-3,3)):
        stock = box(doc, tree, f"P6{side}JawStock", "Removable rear power cable grip stock",
           (f"{x}-12.25 mm",grip_y,f"{z}+({dz})*1 mm"),(23.5,6.2,depth),BLACK)
        finish(cut(doc,printed,f"Power{side}Jaw",f"Power strain relief | {side.lower()} removable jaw",stock,jaw_tools))
    # A larger inner flange retains the wear sleeve against outward cable drag.
    sleeve = box(doc, tree, "P6PortLinerStock", "Replaceable rear throat",
                 (76.25,"Layout.depth-4.1 mm",5.75),(15.5,3.9,13.5),BLACK)
    flange = box(doc, tree, "P6PortFlange","Captive inner flange stops outward withdrawal",
                 (75.96,"Layout.depth-4.72 mm",5.61),(16.08,1.03,13.78),BLACK)
    liner = fusion(doc, tree, "P6PortLinerSolid","Body and inner pull stop",[sleeve,flange])
    mouth_y = "Layout.depth-5 mm"
    hollow = [
        box(doc,tree,"P6PortOpeningX","Long straight sides of rounded exit",
             (77.5,mouth_y,7.4),(13,5.2,10.2)),
        box(doc,tree,"P6PortOpeningZ","Flat top and bottom of rounded exit",
             (78.15,mouth_y,6.75),(11.7,5.2,11.5)),
    ]
    for i, (cx,cz) in enumerate(((78.15,7.4),(89.85,7.4),(78.15,17.6),(89.85,17.6)),1):
        hollow.append(bore(doc,tree,f"P6PortFillet{i}","Rounded power aperture corner",
                            (cx,mouth_y,cz),"1.3 mm","5.2 mm",rotation=ALONG_Y))
    finish(cut(doc,printed,"PowerPortLiner","Captured insert for a radiused rear cable exit",
               liner,tool_set(doc,tree,"P6PortMouth",hollow)))
    drills.append(box(doc, tree, "P6LinerFit", "Rear wing liner clearance inside the existing port",
          (75.82, "Layout.depth-4.82 mm", 5.48), (16.36, 2.95, 14.05)))
    box(doc, tools,"P6PowerPlug","Straight-through rigid connector replacement test envelope",
        (f"{x}-Layout.p6PullW/2", "Layout.depth+1 mm", f"{z}-Layout.p6PullH/2+1 mm"),
        ("Layout.p6PullW","Layout.p6PlugL","Layout.p6PullH"), AMBER,78)
    bore(doc,wiring,"P6PowerCable","Replaceable power cord through printed saddle center",
         (x,"Layout.depth-17.4 mm",z),"Layout.p6PowerJacket","32 mm",CABLE,ALONG_Y)
    box(doc, wiring, "P6RibbonTail", "Full-width flexible ribbon tail at GPIO header",
        (65, f"Layout.p6GPIOFront+(Layout.p6GPIOL-Layout.p6RibbonW)/2",
         "Layout.p6GPIOPlane-Layout.p6GPIOStandoff-12.7 mm"),
        (7.3, "Layout.p6RibbonW", 1.1), CABLE,42)
    # A case-fixed tie eye for the display USB bundle retains a service loop from the underside.
    eye = [
        box(doc, tree, "P6USBBridge", "Integrated loom eye along the left side wall", (-97,68,35),(9.5,4,2.0),BLACK),
        box(doc, tree, "P6USBEyeFront", "Closed eye cheek", (-97,67.9,36.8),(9.5,1.3,5.4),BLACK),
        box(doc, tree, "P6USBEyeBack", "Closed eye cheek", (-97,71,36.8),(9.5,1.3,5.4),BLACK),
    ]
    return lands+eye, drills


def current_references(doc, tree, hardware, wiring):
    left = "Layout.p6GPIOPinX-Layout.p6GPIOW/2"
    front, z = "Layout.p6GPIOFront", "Layout.p6GPIOPlane-Layout.p6GPIOStandoff"

    board_holes = []
    for i, s in enumerate((-1, 1), 1):
        y = f"{front}+(Layout.p6GPIOL+({s})*Layout.p6GPIOPitch)/2"
        bore(doc, hardware, f"P6GPIOStandoff{i}", "Existing Ø4 approximate plastic standoff",
             ("Layout.p6GPIOPinX", y, z), "4 mm", "Layout.p6GPIOStandoff", BLACK)
        board_holes.append(bore(doc,tree,f"P6GPIOPCBDrill{i}","PCB through-hole reservation at verified pitch",
             ("Layout.p6GPIOPinX",y,f"{z}-1.8 mm"),"2.7 mm","2 mm"))
    blank = box(doc, tree, "P6GPIOPCBBasic", "Current GPIO screw terminal laminate",
        (left,front,f"{z}-1.6 mm"),("Layout.p6GPIOW","Layout.p6GPIOL",1.6),BOARD)
    finish(cut(doc,hardware,"P6GPIOPCB","Installed 63 mm GPIO screw-terminal PCB",
           blank,tool_set(doc,tree,"P6GPIOBoardHoles",board_holes)),BOARD)
    for name, x, tint in (("Terminals", left, TERMINAL), ("RibbonHeader", f"{left}+Layout.p6GPIOW-7 mm", CLIP)):
        box(doc, hardware, "P6GPIO"+name, "Current downward-facing GPIO hardware reservation",
            (x,f"{front}+(Layout.p6GPIOL-51.8 mm)/2",f"{z}-11.6 mm"),(7,51.8,10),tint)
    box(doc, wiring, "P6GPIOWired", "Measured wired geometry reservation",
        (f"{left}-4 mm",front,"Layout.p6GPIOPlane-Layout.p6GPIOThickness"),
        ("Layout.p6GPIOWired","Layout.p6GPIOL","Layout.p6GPIOThickness"),CABLE,84)
    clear_path(doc,wiring,"P6LoadWire","Fixed load cell sense lead with a descending free loop",
        [(0,107.0,23),(-8,105,25),(-21,109,32),(-41,115,33),(-55,121,33),(-60.5,124.1,24),
         (-62,124.6,14),(-65,125,10),(-67,128.5,10)],2)
    clear_path(doc,wiring,"P6ADCLogic","NAU7802 logic to the right GPIO bay",
        [(-55.9,142,14),(-53.7,140,17),(-54.5,123,24),(-65,110,29),(-65,101,25),
         (-57,93,18),(-42,87,9),(20,84,8),(48,85,8),(57,87,12),(62,95,28),(65,105,37),(64,111,38),
         (59,113,30),(63.7,116.3,21.2),(62,118,13),(56,120.4,13)],1.7)
    clear_path(doc,wiring,"P6RibbonRoute","GPIO ribbon reserve around the forward standoff",
        [(11,118,28),(24,121,30),(41,124,32),(52,127,33),(66,126.5,31),(75,126.5,29),
         (75,127.5,20),(74,129,15)],2.7,CABLE)
    clear_path(doc,wiring,"P6PowerRoute","Power to rear | follows approved inner right wall",
        [(-39,94,15),(-31,95,14),(-15,93,11),(10,93,11),(43,95,12),(68,98,20),
         (83,100,37),(88,111,37),(90,125,36),(90,139,12),(90,157,12),(89,172,11),
         (86,179,11),(84,184.2,11)],2.4,CABLE)
    for suffix, sign, station in (("FL",-1,"Front"),("FR",1,"Front"),("RL",-1,"Rear"),("RR",1,"Rear")):
        box(doc, hardware, "P6Foot"+suffix, "Nominal FurniMate adhesive pad",
            (f"({sign})*Layout.footX-Layout.p6FootW/2",f"Layout.foot{station}Y-Layout.p6FootW/2",
             "Layout.p6PadPocket-Layout.p6FeetH"),("Layout.p6FootW","Layout.p6FootW","Layout.p6FeetH"), BLACK)

def width_evaluation(doc, tools):
    for suffix, y, z in (("Low",76,10),("Raised",77,52)):
        box(doc,tools,f"P6FullPlate{suffix}","Full-width stationary plate feasibility trial",
            (-94,y,z),(188,29,3.2),AMBER,74)


def build():
    doc = App.openDocument(str(PHASE5))
    doc.Label = "Live Spool V2 | Phase 6 electronics and bottom service"
    doc.Comment = "Dedicated removable carriers and bottom closure. ADC revision and physical checks remain pending."
    params(doc.Layout)
    construct = group(doc, "ServiceConstruction", "Phase 6 | native construction features")
    printed = group(doc, "ServiceFabrication", "Phase 6 | manufactured stationary assemblies")
    boards = group(doc, "InstalledElectronics", "Phase 6 | hardware and fastener references")
    tools = group(doc, "ServiceAccess6", "Phase 6 | tool envelopes and plate evaluation")
    air = group(doc, "Ventilation6", "Phase 6 | bottom inlet and return reservations")
    wiring = group(doc, "ServiceWiring6", "Phase 6 | harness retention and rear cable")
    cover, cover_lugs, cover_drills = cover_and_seats(doc,construct,printed,boards,tools,air)
    gm, gpio_lugs, gpio_drills = gpio(doc,construct,printed,tools,boards)
    am, adc_lugs, adc_drills = adc(doc,construct,printed,boards,tools)
    grommet_lugs, power_cuts = cable_hardware(doc,construct,printed,boards,tools,wiring)
    current_references(doc, construct, boards, wiring)
    width_evaluation(doc,tools)
    original = doc.NFCShell
    stock = fusion(doc,construct,"P6CaseStock","Approved stationary shell plus underside attachment lands",
        [original,*cover_lugs,*gpio_lugs,*adc_lugs,*grommet_lugs])
    plan_trim = new(doc,construct,"Part::Common","P6CaseInsidePlan","All local lands contained by original R12 plan",BLACK)
    plan_trim.Base, plan_trim.Tool = stock, doc.OuterPlan
    plan_trim.Refine = True
    finish(cut(doc,printed,"ServiceShell","Matte black enclosure with stationary service seats",
              plan_trim,tool_set(doc,construct,"P6CaseBores",[ *cover_drills,*gpio_drills,*adc_drills,*power_cuts ])))
    doc.recompute(None,True)
    if App.GuiUp:
        for key in ("ServiceConstruction","ServiceAccess6","Ventilation6","CoverReference","Amplifier","NFCShell","GPIO","Feet"):
            doc.getObject(key).Visibility=False
    return doc


if __name__ == "__main__":
    doc = build()
    for obj in doc.Objects:
        if "Invalid" in obj.State or "Error" in obj.State:
            print(obj.Name, obj.getStatusString())
    for key in ("ServiceShell","BottomServiceCover","GPIOMount","ADCMount","PowerUpperJaw","PowerLowerJaw","PowerPortLiner","ADCEndLatch"):
        s = world(doc.getObject(key))
        print(key,s.isValid(),len(s.Solids),round(s.Volume,3),s.BoundBox)
    doc.saveAs(str(ASSEMBLY))
