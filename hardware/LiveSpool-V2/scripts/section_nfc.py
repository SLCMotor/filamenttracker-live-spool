"""Generate the dimensioned Phase 5 review figures from native CAD sections."""
from math import ceil

import FreeCAD as App
import matplotlib
matplotlib.use("Agg")
from matplotlib.patches import Rectangle

from build_nfc import ASSEMBLY, ROOT, V, world
from section_packaging import AMBER, BLUE, GREEN, INK, VIOLET, dimension, layout, note, plane_section, save, style

OUT = ROOT / "cad/assemblies/phase5-views"
GRAY = "#83929b"
RED = "#ae332b"
FIXED = ("NFCFixedHousing", INK)
COVER = ("NFCSlidingCover", GREEN)
SHELL = ("NFCShell", GRAY)
PCB = ("PN532PCB", RED)
CRADLE = ("MovingCradle", GREEN)
ROUTE = [("PN532Drop", BLUE), ("PN532Harness", BLUE)]
TAG = ("PN532Tag", AMBER)
PLUG = ("PN532Connector", VIOLET)


def sheet(title, subtitle, columns=2):
    fig, axes = layout(title, subtitle, columns)
    fig.texts[-1].set_text("LIVE SPOOL V2   /   PHASE 5 NFC HOUSING   /   DIMENSIONS IN MM")
    return fig, axes


def slide(doc):
    fig, axes = sheet("Slide down to install. Lift to service.",
                     "Remove the spool first. Pull upward to cam the detent free. Reserve 60 mm directly above the installed cover.", 3)
    for idx, (ax, (stroke, title)) in enumerate(zip(axes, ((60, "1   Free of the rails"), (24, "2   Guided travel"), (0, "3   Seated")))):
        component = doc.addObject("Part::Feature", f"SectionSlide{idx}")
        component.Shape = world(doc.NFCSlidingCover).translated(V(0, 0, stroke))
        plane_section(doc, ax, 1, 190.42, [FIXED, (component.Name, GREEN)])
        style(ax, title, "X   Width", "Z   Height", ((-33, 38), (45, 181)))
        if idx < 2:
            ax.annotate("", (31, 75+stroke), (31, 99+stroke), arrowprops={"arrowstyle": "-|>", "color": GREEN})
        else:
            note(ax, (23, 56), (7, 67), "Bottom stop", GREEN, "right")
        doc.removeObject(component.Name)
    save(fig, "10 Sliding cover sequence.png", OUT)


def guide(doc):
    fig, (ax, zoom) = sheet("Captive guide rails", "The face shoulder and rear rail clearance let the cover slide without bearing on the PN532.")
    for pane in (ax, zoom):
        plane_section(doc, pane, 2, 83.3, [FIXED, COVER, PCB])
    style(ax, "A–A   Plan section below the detent", "X   Width", "Y   Front to rear",
          ((-31, 31), (185, 208)))
    note(ax, (0, 190), (-9, 186.5), "Spool-facing scan skin", GREEN)
    note(ax, (19, 193), (-2, 200), "PN532 board plane", RED)
    note(ax, (23.8, 191.6), (15, 206), "Right captured tongue", GREEN, "right")
    style(zoom, "B   Right-hand tongue and black lip", "X   Width", "Y   Front to rear",
          ((19.2, 27.4), (188.6, 195)))
    dimension(zoom, (24.25, 191.08), (24.55, 191.08), "0.30 outer play", (25.4, 190.5))
    dimension(zoom, (23.55, 191.75), (23.55, 192.03), "0.28 rear play", (22.5, 192.7))
    dimension(zoom, (23.45, 190.0), (23.45, 190.25), "0.25 front play", (25.2, 189.24))
    save(fig, "11 Guide rail cross-section.png", OUT)


def latch(doc):
    fig, (ax, zoom) = sheet("Reusable PETG detent", "A rounded relief forms one broad flexure. The ramp cams inward on insertion and intentional removal.")
    plane_section(doc, ax, 1, 191.0, [FIXED, COVER])
    style(ax, "C–C   Right rail in elevation", "X   Width", "Z   Height", ((14, 28), (89, 117)))
    note(ax, (21.1, 95), (14.7, 92), "Round flexure root", GREEN)
    note(ax, (20.9, 109), (15.6, 115), "Relief slit", GREEN)
    style(zoom, "D   Engaged planar section", "X   Width", "Y   Front to rear", ((19, 28), (188.8, 195.4)))
    plane_section(doc, zoom, 2, 105.2, [FIXED, COVER])
    dimension(zoom, (24.55, 191.1), (24.95, 191.1), "0.40 engagement", (25.5, 189.35))
    note(zoom, (25.6, 191.7), (26.7, 194.1), "Closed outer wall", INK, "right")
    note(zoom, (24.92, 190.7), (19.5, 193.1), "Ramped detent nose", GREEN)
    save(fig, "12 Detent retention.png", OUT)


def screws(doc):
    fig, (ax, deck) = sheet("Independent PCB screws and hidden case attachment",
                          "The two PCB posts support the laminate. The black housing bolts to the stationary case from below.")
    plane_section(doc, ax, 0, -12.5, [FIXED, PCB, ("NFCBoardScrew1", AMBER), COVER])
    style(ax, "E–E   Through upper M2.5 axis", "Y   Front to rear", "Z   Height", ((185, 207), (88, 113)))
    dimension(ax, (190.6, 102.5), (190.75, 102.5), "0.15 head gap", (189.6, 108))
    note(ax, (197, 102.8), (199, 109), "PETG pilot and standoff", INK, "right")
    note(ax, (192.75, 100.6), (191, 92), "Board seated on boss", RED)
    plane_section(doc, deck, 0, 17, [FIXED, SHELL, ("NFCMountHead2", AMBER)])
    style(deck, "F–F   Through lower M4 case axis", "Y   Front to rear", "Z   Height", ((184, 207), (38, 66)))
    note(deck, (194.4, 58.3), (198, 63), "M4 blind pilot", INK, "right")
    note(deck, (192.5, 48.8), (185, 43), "Flat screw bearing seat", AMBER)
    dimension(deck, (192.225, 50), (196.575, 50), "Ø4.35 case pass-through", (196.5, 40))
    save(fig, "13 PCB and case screw sections.png", OUT)


def concealed(doc):
    fig, (ax, detail) = sheet("Concealed cable route",
                               "The plug and wire drop are behind the PCB. The path enters the existing rear chute and stays off the weighing assembly.")
    plane_section(doc, ax, 0, .15, [FIXED, COVER, SHELL, PLUG, PCB, *ROUTE])
    style(ax, "G–G   Down through rear deck", "Y   Front to rear", "Z   Height",
          ((183.5, 207), (26, 116)))
    note(ax, (197, 64), (185, 81), "Downward connector", VIOLET)
    note(ax, (197, 46), (185, 39), "Enclosed drop corridor", BLUE)
    plane_section(doc, detail, 2, 60.45, [FIXED, COVER, PLUG, *ROUTE])
    style(detail, "H–H   Plug relief and tie eye", "X   Width", "Y   Front to rear", ((-16, 16), (187, 208)))
    dimension(detail, (1, 200.9), (1, 202.6), "1.70 rear gap", (-5, 205.4))
    note(detail, (10.4, 199.5), (15, 191), "Fixed tie eye", BLUE, "right")
    save(fig, "14 Concealed wire path.png", OUT)


def alignment(doc):
    fig, (ax, zoom) = sheet("Tag and PN532 alignment at Z88.50",
        "Stack from flange to modeled copper is 4.65 mm plus the measured tag recess. The trace depth is a provisional allowance.")
    plane_section(doc, ax, 0, 0, [("MaximumSpool", GRAY), TAG, COVER, PCB, FIXED])
    style(ax, "J–J   Large-spool centerline", "Y   Front to rear", "Z   Height", ((111, 209), (37, 126)))
    ax.axhline(88.5, color=AMBER, ls="--", lw=1)
    note(ax, (187.9, 88.5), (149, 105), "Tag at six o’clock\n48 above spool bottom", AMBER)
    note(ax, (196, 88.5), (158, 64), "Fixed reader", INK)
    for a, b, name, tint in ((187.9, 189.4, "Air", BLUE), (189.4, 190.6, "PETG", GREEN),
                             (190.6, 192.25, "Internal air", VIOLET), (192.25, 192.55, "Copper allowance", AMBER)):
        zoom.add_patch(Rectangle((a, 87.5), b-a, 2, fc=tint, ec=tint, alpha=.28))
        dimension(zoom, (a, 88.5), (b, 88.5), f"{b-a:.2f}", ((a+b)/2, 89.86 if name != "Copper allowance" else 90.75), tint)
    style(zoom, "K   Tag datum and scan stack", "Y   Front to rear", "Z   Height", ((187, 194), (86.3, 93.7)))
    note(zoom, (187.9, 89.5), (187.1, 92.8), "Flange plane", GRAY)
    note(zoom, (192.55, 89.5), (193.6, 92.35), "Copper estimate", AMBER, "right")
    note(zoom, (189.98, 87.5), (188.8, 86.55), "Green PETG", GREEN)
    save(fig, "15 NFC antenna to tag.png", OUT)


def isolation(doc):
    fig, (ax, xy) = sheet("Fixed NFC module and moving weighing cradle",
                          "Both nominal spool flanges have 1.50 mm at the scan face. The lower housing and wiring stay clear of the moving keeper.")
    plane_section(doc, ax, 0, .23, [SHELL, CRADLE, FIXED, COVER, ("MaximumSpool", GRAY), *ROUTE])
    style(ax, "L–L   Cradle, rear deck and spool", "Y   Front to rear", "Z   Height", ((167, 208), (28, 110)))
    dimension(ax, (187.9, 88.5), (189.4, 88.5), "1.50 nominal air", (180, 96))
    note(ax, (187.8, 40), (169, 34), "Moving rear keeper", GREEN)
    note(ax, (195.5, 54), (188, 63), "Stationary housing", INK, "right")
    plane_section(doc, xy, 2, 51.7, [CRADLE, FIXED, SHELL, ("PN532Drop", BLUE)])
    style(xy, "M–M   Existing wire chute below housing", "X   Width", "Y   Front to rear", ((-32, 32), (154, 207)))
    note(xy, (1.5, 197.5), (20, 184), "Fixed wire drop", BLUE, "right")
    note(xy, (-24, 191.2), (-21, 176), "Stationary footprint", INK)
    save(fig, "16 Weighing isolation.png", OUT)


def drawing(doc):
    fig, (ax, side) = sheet("Dimensioned NFC housing",
                           "Station coordinate origin is at the front floor centerline. Bore datums remain editable in the Layout spreadsheet.")
    plane_section(doc, ax, 1, 191.02, [FIXED, COVER])
    style(ax, "N–N   Face and rail elevation", "X   Width", "Z   Height", ((-35, 35), (42, 124)))
    dimension(ax, (-26, 118), (26, 118), "52.00 black width", (0, 118))
    dimension(ax, (-24.25, 52), (24.25, 52), "48.50 across tongues", (0, 49))
    dimension(ax, (29, 55.6), (29, 113.6), "58.00 slide height", (21, 79))
    note(ax, (24.6, 105.2), (11, 108), "Detent Z105.20", GREEN, "right")
    plane_section(doc, side, 0, 11.5, [FIXED, COVER, SHELL])
    style(side, "O–O   Housing and rear deck", "Y   Front to rear", "Z   Height", ((180, 210), (41, 123)))
    dimension(side, (189.4, 118), (203.6, 118), "14.20 depth", (196.5, 119))
    note(side, (196, 113.6), (182, 110), "Top Z113.60")
    note(side, (197, 51.22), (208, 45), "Matched deck slope", GRAY, "right")
    save(fig, "17 Dimensioned housing.png", OUT)


def printing(doc):
    fig, (black, green) = sheet("X2D print orientations",
         "STL files are oriented for the plate. Start with the coupon pair. Use auxiliary support interface only where indicated by layer preview.")
    cases = (
        (black, FIXED, 8.7, "Black housing on flat back", 203.60, -1, (52, 14.20), [
            ((3.1, 58), (9.5, 76), "Inspect rail lip and roof"),
            ((8.9, 88), (7, 104), "PCB posts grow from the rear wall"),
        ]),
        (green, COVER, 23.0, "Green cover on scan face", 189.40, 1, (49.20, 2.35), [
            ((1.05, 62), (5, 73), "Support tongue toe as needed"),
            ((1.5, 104), (6, 113), "Keep flexure slit clear"),
        ]),
    )
    for ax, (obj, color), x, title, datum, direction, (width, height), labels in cases:
        ghost = doc.addObject("Part::Feature", "OrientationSection")
        shape = world(doc.getObject(obj))
        if direction == -1:
            shape.rotate(V(), V(0, 0, 1), 180)
        shape.translate(V(0, -direction*datum, 0))
        ghost.Shape = shape
        plane_section(doc, ax, 0, direction*x, [(ghost.Name, color)])
        ax.plot([0, 0], [45, 121], color=BLUE, lw=3)
        ax.text(.32, 48, "PLATE", color=BLUE, fontsize=8)
        style(ax, f"{title}\n{width:.2f} × {58 if direction == 1 else 66.044:.2f} on plate",
              "Height off plate", "Part length", ((-2, max(17, ceil(height)+4)), (43, 122)))
        for point, label, description in labels:
            note(ax, point, label, description, color)
        doc.removeObject(ghost.Name)
    save(fig, "18 X2D print orientations.png", OUT)


def run():
    OUT.mkdir(parents=True, exist_ok=True)
    doc = App.openDocument(str(ASSEMBLY))
    for render in (slide, guide, latch, screws, concealed, alignment, isolation, drawing, printing):
        render(doc)
    App.closeDocument(doc.Name)


if __name__ == "__main__":
    run()
