"""Build the native Phase 5 NFC module on the immutable Phase 4 assembly."""
import FreeCAD as App

from build_packaging import ROOT, V, box, clear_path, group, place, world
from build_enclosure import bore, corner_round, profile, remove_tree, shape_op
from build_weighing import ASSEMBLY as PHASE4, cross_section, cut, fusion, role

ASSEMBLY = ROOT / "cad/assemblies/Live Spool V2 - Phase 5 NFC.FCStd"
BLACK = (0.13, 0.15, 0.16)
GREEN = (0.23, 0.66, 0.30)
RED = (0.73, 0.19, 0.17)
COPPER = (0.86, 0.57, 0.23)
CABLE = (0.24, 0.58, 0.83)
STEEL = (0.71, 0.73, 0.74)
ALONG_Y = App.Rotation(V(1, 0, 0), -90)
FRONT = "Layout.p5Front"
TOP = "Layout.p5Top"
SEAT = "Layout.p5StopZ"
BOARD_Y = "Layout.p5BoardY"
BI = "Layout.p5BoardBottom"
X = "Layout.p5BoardX"
BA = "Layout.p5BoardZ"
RAIL_OUT = "Layout.p5GuideOut"
TONGUE_OUT = f"{RAIL_OUT}-Layout.p5RailPlay"
TONGUE_Y = f"{FRONT}+Layout.p5TongueY"
RAIL_Y = f"{FRONT}+Layout.p5RailY"
RAIL_BACK = f"{TONGUE_Y}+Layout.p5TongueT+Layout.p5RailBackPlay"
THROAT = "Layout.p5GuideIn+0.20 mm"
FACE_EDGE = f"({THROAT})-Layout.p5FacePlay"
REAR = "Layout.depth-Layout.p5BackWeb"


def params(sheet):
    path = ROOT / "hardware/measurements/phase5-nfc-parameters.psv"
    sheet.set("A140", "PHASE 5 ENCLOSED PN532")
    sheet.setBackground("A140:C140", (0.76, 0.88, 0.76))
    for row, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 140):
        if not line or line.startswith("#"):
            continue
        key, value, source = line.split("|")
        sheet.set(f"A{row}", key)
        sheet.set(f"B{row}", value)
        sheet.setAlias(f"B{row}", key)
        sheet.set(f"C{row}", source.strip())


def hole_centers():
    for sign in (-1, 1):
        yield (f"{X}+Layout.p5HoleMidX+({sign})*Layout.p5HoleDX/2",
               f"{BA}+Layout.p5HoleMidZ-({sign})*Layout.p5HoleDZ/2")


def rod(doc, tree, key, label, x, y, z, diameter, depth, color=STEEL):
    return bore(doc, tree, key, label, (x, y, z), diameter, depth, color, ALONG_Y)


def build_shell_interface(doc, tree, prints, hardware, tools):
    shell = doc.WeighingShell
    drill = []
    mount_pilots = []
    for index, sign in enumerate((-1, 1), 1):
        x = f"({sign})*Layout.p5AttachX"
        drill.append(bore(doc, tree, f"NFCDeckHole{index}", "M4 deck pass-through",
                          (x, "Layout.p5AttachY", 48.8), "Layout.p5CaseClear", "5 mm"))
        drill.append(bore(doc, tree, f"NFCDeckSpotface{index}", "Flat underside M4 bearing seat",
                          (x, "Layout.p5AttachY", 39), "8.0 mm", "9.8 mm"))
        mount_pilots.append(bore(doc, tree, f"NFCHousingPilot{index}", "M4 pilot, tap after print",
                                (x, "Layout.p5AttachY", 46), "Layout.p5CasePilot", "13.55 mm"))
        bore(doc, hardware, f"NFCMountHead{index}", "Stationary M4 head allowance",
             (x, "Layout.p5AttachY", 45.6), "7 mm", "3.2 mm")
        bore(doc, tools, f"NFCMountDriver{index}", "Vertical driver access from open underside",
             (x, "Layout.p5AttachY", -10), "5.5 mm", "55.6 mm")
    case = cut(doc, prints, "NFCShell", "Stationary case | two rear M4 pass-throughs",
               shell, fusion(doc, tree, "NFCDeckDrills", "Stationary deck drilling", drill))
    role(case, BLACK)
    return mount_pilots


def build_housing(doc, tree, prints, hardware, tools, pilots):
    stock = box(doc, tree, "NFCHousingStock", "Integrated rounded black stock",
                ("-Layout.p5Width/2", FRONT, "Layout.p5BlankZ"),
                ("Layout.p5Width", f"Layout.depth-{FRONT}", f"{TOP}-Layout.p5BlankZ"))
    rounded = corner_round(doc, tree, "NFCHousingRound", stock, 1.35)
    underside = profile(doc, tree, "NFCSeatProfile", [
        (188.4, 40, f"{FRONT}-1 mm", None),
        (188.4, 52, f"{FRONT}-1 mm", None),
        (195.6, 52, "Layout.depth-8 mm", None),
        (204.6, 47, "Layout.depth+1 mm", None),
        (204.6, 40, "Layout.depth+1 mm", None),
    ])
    exterior = cut(doc, tree, "NFCSeatContour", "Sits above the planar Phase 4 rear deck faces",
                   rounded, underside)
    voids = [
        box(doc, tree, "NFCMainWell", "Board and harness enclosure",
            (f"-({THROAT})", f"{FRONT}+0.50 mm", "Layout.p5FloorZ"),
            (f"2*({THROAT})", f"{REAR}-{FRONT}-0.50 mm", f"{TOP}-2 mm-Layout.p5FloorZ")),
        box(doc, tree, "NFCFaceThroat", "Full front PCB extraction throat and cover entry",
            (f"-({THROAT})", f"{FRONT}-1 mm", SEAT),
            (f"2*({THROAT})", f"{RAIL_BACK}-{FRONT}+1.1 mm", f"{TOP}-{SEAT}+1 mm")),
        box(doc, tree, "NFCConnectorRelief", "Local rear connector recess with roof and side wall",
            (f"{X}+Layout.p5ConnX-Layout.p5ConnW/2-2 mm", f"{REAR}-0.35 mm",
             f"{BI}-Layout.p5WireAllowance-1 mm"),
            ("Layout.p5ConnW+4 mm", f"{BOARD_Y}+Layout.p5Stack+Layout.p5ConnGap-({REAR})+0.35 mm",
             "Layout.p5WireAllowance+10 mm")),
        box(doc, tree, "NFCExit", "Downward covered passage aligned to existing Phase 4 chute",
            (-4.35, 192.95, 45),
            (8.70, f"{BOARD_Y}+Layout.p5Stack+Layout.p5ConnGap-192.95 mm", 16)),
        box(doc, tree, "NFCFingerScoop", "Top access behind green grip edge",
            (-6.7, f"{RAIL_BACK}-0.1 mm", f"{TOP}-1.75 mm"), (13.4, 3.1, 2.75)),
        box(doc, tree, "NFCDetentPocket", "Right-wall detent seat, blanked from exterior",
            (f"{RAIL_OUT}-0.15 mm", f"{TONGUE_Y}-0.06 mm", "Layout.p5DetZ-1.10 mm"),
            ("Layout.p5DetPocket+0.15 mm", f"{RAIL_BACK}-({TONGUE_Y})+0.06 mm",
             "2.20 mm")),
    ]
    for suffix, start in (("L", f"-{RAIL_OUT}"), ("R", "Layout.p5GuideIn")):
        voids.append(box(doc, tree, f"NFCGuide{suffix}", "Vertically captive slide groove",
                         (start, RAIL_Y, SEAT),
                         (f"{RAIL_OUT}-Layout.p5GuideIn", f"{RAIL_BACK}-({RAIL_Y})",
                          f"{TOP}-{SEAT}+0.5 mm")))
    hollow = cut(doc, tree, "NFCHollow", "Housing with guide rails and local cable channel",
                 exterior, fusion(doc, tree, "NFCHousingVoids", "Front cavity, cable and rail cuts", voids))
    bases = [hollow]
    for side, land_x in (("L", "-Layout.p5GuideIn-0.77 mm"), ("R", "Layout.p5GuideIn+0.25 mm")):
        for key, y, depth in (
            ("Front", f"({RAIL_Y})-0.12 mm", "Layout.p5TongueY-Layout.p5RailY-Layout.p5SeatPlay+0.12 mm"),
            ("Back", f"{TONGUE_Y}+Layout.p5TongueT+Layout.p5SeatPlay", "Layout.p5RailBackPlay-Layout.p5SeatPlay+0.12 mm"),
        ):
            bases.append(box(doc, tree, f"NFCSeatLand{side}{key}", "Close-fitting lower rail land",
                             (land_x, y, f"{SEAT}-0.12 mm"), (0.52, depth, 2.85)))
    fastener_cuts = list(pilots)
    for i, (x, z) in enumerate(hole_centers(), 1):
        bases.append(rod(doc, tree, f"NFCStandoff{i}", "Independent flat PCB seating post",
                         x, f"{BOARD_Y}+Layout.p5PcbT", z, "Layout.p5BossOD",
                         f"{REAR}-{BOARD_Y}-Layout.p5PcbT+0.9 mm"))
        fastener_cuts.append(rod(doc, tree, f"NFCBoardPilot{i}", "M2.5 mounting pilot, no metal insert",
                                 x, f"{BOARD_Y}+Layout.p5PcbT-0.15 mm", z, "Layout.p5Pilot", "4.9 mm"))
        rod(doc, hardware, f"NFCBoardScrew{i}", "Existing low-head M2.5 screw allowance", x,
            f"{BOARD_Y}-Layout.p5Head", z, "4.5 mm", "Layout.p5Head")
        rod(doc, tools, f"NFCBoardDriver{i}", "Straight screwdriver approach with spool and cover removed",
            x, f"{FRONT}-70 mm", z, "4.0 mm", f"70 mm+{BOARD_Y}-{FRONT}-Layout.p5Head")
    for i, side in enumerate((-1, 1), 1):
        # Rear-backed bosses leave the center opening clear for the harness.
        x = f"({side})*Layout.p5AttachX-4.3 mm"
        bases.append(box(doc, tree, f"NFCMountBoss{i}", "Rear-backed stationary M4 tapped boss",
                         (x, "Layout.p5AttachY-3.6 mm", "Layout.p5FloorZ-0.1 mm"),
                         (8.6, f"{REAR}-Layout.p5AttachY+4.3 mm", 7.85)))
    # A reusable tie can pass through this open web. Leave slack below the plug.
    for key, pos, dims in (
        ("NFCStrainAnchorLow", (7.75, 198.3, 55.2), (4.1, 4.0, 1.6)),
        ("NFCStrainAnchorHigh", (7.75, 198.3, 60.4), (4.1, 4.0, 1.6)),
        ("NFCStrainAnchorBridge", (10.1, 198.3, 55.2), (1.75, 2.1, 6.8)),
    ):
        bases.append(box(doc, tree, key, "Integrated cable tie eye", pos, dims))
    root = fusion(doc, tree, "NFCPostFusion", "Housing, standoffs, bosses and tie eye", bases)
    rear = cut(doc, prints, "NFCFixedHousing", "Matte black PETG | fixed rear PN532 housing",
               root, fusion(doc, tree, "NFCPilots", "Mounting pilot cuts", fastener_cuts))
    role(rear, BLACK)


def cover(doc, tree, prints):
    face = box(doc, tree, "NFCGreenFace", "Thin nonconductive scan face",
               (f"-({FACE_EDGE})", FRONT, SEAT),
               (f"2*({FACE_EDGE})", "Layout.p5Face", f"{TOP}-{SEAT}"))
    rails = []
    for side, sign in (("L", -1), ("R", 1)):
        stations = [
            (sign*21.75, 55.6, f"({sign})*(({FACE_EDGE})-0.43 mm)", SEAT),
            (sign*23.15, 55.6, f"({sign})*({TONGUE_OUT}-1.1 mm)", SEAT),
            (sign*24.25, 57.8, f"({sign})*({TONGUE_OUT})", f"{SEAT}+Layout.p5Lead"),
            (sign*24.25, 113.6, f"({sign})*({TONGUE_OUT})", TOP),
            (sign*21.75, 113.6, f"({sign})*(({FACE_EDGE})-0.43 mm)", TOP),
        ]
        rail = cross_section(doc, tree, f"NFCTongue{side}", stations, 191.75, "Layout.p5TongueT")
        place(rail.Base, (-135, f"{TONGUE_Y}+Layout.p5TongueT", -15))
        rails.append(rail)
    detent = cross_section(doc, tree, "NFCDetentBump", [
        (24.03, 103.7, f"{TONGUE_OUT}-0.22 mm", "Layout.p5DetZ-1.50 mm"),
        (24.95, 104.85, f"{TONGUE_OUT}+Layout.p5DetBump", "Layout.p5DetZ-0.35 mm"),
        (24.95, 105.55, f"{TONGUE_OUT}+Layout.p5DetBump", "Layout.p5DetZ+0.35 mm"),
        (24.03, 106.7, f"{TONGUE_OUT}-0.22 mm", "Layout.p5DetZ+1.50 mm"),
    ], 191.65, "Layout.p5TongueT-0.20 mm")
    place(detent.Base, (-135, f"{TONGUE_Y}+Layout.p5TongueT-0.10 mm", -15))
    relief_ep = f"{FRONT}-0.1 mm"
    voids = [box(doc, tree, "NFCFlexSlit", "Detent flexure stress-relief slit",
                 ("Layout.p5FlexX", relief_ep, "Layout.p5FlexRoot"),
                 ("Layout.p5FlexSlot", f"{RAIL_BACK}-{FRONT}+1 mm", f"{TOP}-Layout.p5FlexRoot+1 mm")),
             rod(doc, tree, "NFCFlexRound", "Round-ended flexure root",
                 "Layout.p5FlexX+Layout.p5FlexSlot/2", relief_ep, "Layout.p5FlexRoot",
                 "Layout.p5FlexSlot", f"{RAIL_BACK}-{FRONT}+1 mm")]
    icon_depth = "Layout.p5Mark+0.10 mm"
    voids.append(rod(doc, tree, "NFCLogoDot", "NFC symbol transmitter dot",
                     "-2.3 mm", relief_ep, "Layout.tagZ", "2.3 mm", icon_depth))
    logo_clip = box(doc, tree, "NFCArcClip", "Clip symbol waves to forward sector",
                    (0.45, f"{FRONT}-0.2 mm", "Layout.tagZ-7.0 mm"),
                    (8, "Layout.p5Mark+0.5 mm", 14))
    for i, radius in enumerate((3.35, 5.45, 7.55), 1):
        out = rod(doc, tree, f"NFCLogoOuter{i}", "Recessed symbol arc",
                  -2.3, relief_ep, "Layout.tagZ", f"{2*radius} mm", icon_depth)
        inside = rod(doc, tree, f"NFCLogoInner{i}", "Symbol stroke relief",
                     -2.3, f"{FRONT}-0.2 mm", "Layout.tagZ", f"{2*(radius-.68)} mm", "2 mm")
        stroke = cut(doc, tree, f"NFCLogoCircle{i}", "Recessed symbol stroke", out, inside)
        common = shape_op(doc, tree, "Part::Common", f"NFCLogoWave{i}", "Recessed NFC wave", stroke, logo_clip)
        voids.append(common)
    base = fusion(doc, tree, "NFCGreenStock", "Cover face and tapered guide tongues", [face, *rails])
    rigid = cut(doc, tree, "NFCCoverCore", "Cover with slit and symbol, no detent",
                base, fusion(doc, tree, "NFCCoverVoids", "Recessed mark and flexure relief", voids))
    green = fusion(doc, prints, "NFCSlidingCover", "Bambu green PETG | downward sliding cover", [rigid, detent])
    role(green, GREEN)


def board(doc, tree, hardware, wiring):
    origin = (f"{X}-Layout.p5PcbW/2", BOARD_Y, BI)
    blank = box(doc, tree, "PN532Blank", "Measured approximate red PN532 PCB stock",
                origin, ("Layout.p5PcbW", "Layout.p5PcbT", "Layout.p5PcbH"), RED)
    holes = [rod(doc, tree, f"PN532Hole{i}", "Provisional diagonal PCB hole",
                 hx, f"{BOARD_Y}-1 mm", hz, "Layout.p5HoleOD", "Layout.p5PcbT+2 mm")
             for i, (hx, hz) in enumerate(hole_centers(), 1)]
    pcb = cut(doc, hardware, "PN532PCB", "PN532 V3-style red PCB reference",
              blank, fusion(doc, tree, "PN532HoleCuts", "Editable PN532 hole pattern", holes))
    role(pcb, RED)
    box(doc, hardware, "PN532Components", "Rear-facing component envelope",
        (f"{X}-10 mm", f"{BOARD_Y}+Layout.p5PcbT", f"{BA}-10 mm"), (20, 4.1, 20), BLACK)
    box(doc, wiring, "PN532Connector", "Existing downward plug, outer boot envelope",
        (f"{X}+Layout.p5ConnX-Layout.p5ConnW/2", f"{BOARD_Y}+Layout.p5PcbT", f"{BI}-7.0 mm"),
        ("Layout.p5ConnW", "Layout.p5Stack-Layout.p5PcbT", 14), BLACK)
    bore(doc, wiring, "PN532Drop", "Concealed vertical cable corridor inside rear channel",
         (0, 197, 31), "5.0 mm", f"{BI}-6 mm-31 mm", CABLE)
    clear_path(doc, wiring, "PN532Harness", "Concealed under-deck route toward GPIO",
               [(0, 197, 31), (0, 193, 23), (-7, 188.4, 16), (-26, 186.5, 14), (-41, 182, 13), (-59, 162, 14)], 2.5, CABLE)
    # Trace and tag are independent projection datums. The mask and electrical center need a bench check.
    antenna = box(doc, hardware, "PN532TraceOuter", "Approximate perimeter antenna outside",
                  (f"-Layout.p5PcbW/2+1 mm", f"{BOARD_Y}+Layout.p5TraceDepth", "Layout.tagZ-Layout.p5PcbH/2+1.4 mm"),
                  ("Layout.p5PcbW-2 mm", 0.08, "Layout.p5PcbH-2.8 mm"), COPPER)
    interior = box(doc, tree, "PN532TraceInner", "Perimeter band construction",
                   (f"-Layout.p5PcbW/2+3 mm", f"{BOARD_Y}+Layout.p5TraceDepth-0.1 mm",
                    "Layout.tagZ-Layout.p5PcbH/2+3.4 mm"),
                   ("Layout.p5PcbW-6 mm", 0.3, "Layout.p5PcbH-6.8 mm"), COPPER)
    trace = cut(doc, hardware, "PN532Antenna", "Estimated footprint of visible perimeter antenna band", antenna, interior)
    role(trace, COPPER)
    rod(doc, hardware, "PN532Tag", "Large-spool six-o'clock tag reference",
        0, "Layout.spoolRear-Layout.p5TagInset-0.35 mm", "Layout.tagZ", "18 mm", "0.35 mm", COPPER)


def coupon(doc, tree):
    nfc = group(doc, "NFCCoupons", "Phase 5 | rail fit and detent coupons")
    clip = box(doc, tree, "NFCCouponSection", "Coupon retains the real flexure root and rail pair",
               (-27, 188, "Layout.p5FlexRoot-2.0 mm"),
               (54, 17, "Layout.p5Top-Layout.p5FlexRoot+3 mm"))
    for name, base, tint in (("Rail", doc.NFCFixedHousing, BLACK), ("Slide", doc.NFCSlidingCover, GREEN)):
        sample = shape_op(doc, nfc, "Part::Common", f"NFCCoupon{name}",
                          f"{name} fit and detent coupon", base, clip)
        sample.Refine = True
        role(sample, tint)


def visibility(doc, prints):
    for name in ("NFCConstruction", "NFCCoupons", "NFCFasteners", "NFCService", "NFCHardware", "NFCWiring", "WeighingShell"):
        doc.getObject(name).Visibility = False
    for obj in prints.Group:
        obj.Visibility = True


def build():
    doc = App.openDocument(str(PHASE4))
    doc.Label = "Live Spool V2 | Phase 5 enclosed PN532"
    doc.Comment = "Phase 5 only. PCB registration, printer tolerances and actual NFC performance require physical confirmation."
    params(doc.Layout)
    remove_tree(doc, doc.NFC)
    doc.removeObject("NFCWireRun")
    tree = group(doc, "NFCConstruction", "Phase 5 | native solid features")
    prints = group(doc, "NFCFabrication", "Phase 5 | case and two PETG housing parts")
    ref = group(doc, "NFCHardware", "Phase 5 | PN532 board, antenna and tag datums")
    hardware = group(doc, "NFCFasteners", "Phase 5 | existing screw reservations")
    wiring = group(doc, "NFCWiring", "Phase 5 | connector and concealed cable")
    tools = group(doc, "NFCService", "Phase 5 | screw tool reservations")
    pilots = build_shell_interface(doc, tree, prints, hardware, tools)
    build_housing(doc, tree, prints, hardware, tools, pilots)
    cover(doc, tree, prints)
    board(doc, tree, ref, wiring)
    coupon(doc, tree)
    doc.recompute(None, True)
    if App.GuiUp:
        visibility(doc, prints)
    return doc


if __name__ == "__main__":
    doc = build()
    for obj in doc.Objects:
        if any(status in obj.State for status in ("Invalid", "Error")):
            raise RuntimeError(f"{obj.Name}: {obj.State}")
    for key in ("NFCShell", "NFCFixedHousing", "NFCSlidingCover", "PN532PCB", "PN532Connector", "PN532Drop"):
        shape = world(doc.getObject(key))
        print(key, shape.isValid(), len(shape.Solids), round(shape.Volume, 3), shape.BoundBox)
        assert shape.isValid() and len(shape.Solids) == 1, key
    doc.saveAs(str(ASSEMBLY))
