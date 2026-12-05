"""Render dimensioned packaging sections from saved FreeCAD solids."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.patches import Circle, Rectangle
import numpy as np
import FreeCAD as App
import Part

from build_packaging import MODEL, ROOT, V, world
from inspect_reference import sections as mesh_section, stl

OUTPUT = ROOT / "cad/assemblies/phase2-views"
LOCAL_OUTPUT = ROOT / "cad/reference"
BLUE, INK, AMBER, GREEN, VIOLET, CYAN = "#2369ae", "#22353f", "#a65d16", "#257446", "#764796", "#127b7e"
COLORS = {"floor": INK, "display": BLUE, "stack": AMBER, "cradle": GREEN, "large": INK,
          "small": "#799595", "NFC": GREEN, "service": VIOLET}


def layout(title, subtitle, columns=2):
    fig, axes = plt.subplots(1, columns, figsize=(13, 7.1), gridspec_kw={"width_ratios": [1.2, 1]} if columns == 2 else None)
    fig.subplots_adjust(top=0.79, bottom=0.14, left=0.085, right=0.96, wspace=0.29)
    fig.text(0.075, 0.935, title, fontsize=23, fontweight="bold", color=INK)
    fig.text(0.075, 0.889, subtitle, fontsize=11, color="#516670")
    fig.text(0.075, 0.035, "LIVE SPOOL V2   /   PRELIMINARY PACKAGING   /   DIMENSIONS IN MM", fontsize=9, color="#516670")
    return fig, np.atleast_1d(axes)


def style(ax, title, x, y, limits):
    ax.set(xlim=limits[0], ylim=limits[1], xlabel=x, ylabel=y, title=title, aspect="equal")
    ax.grid(alpha=0.22, zorder=0)
    ax.tick_params(labelsize=8, colors="#53656c")
    for spine in ax.spines.values():
        spine.set_color("#abb9bf")


def plane_section(doc, ax, axis, offset, keys):
    axes = [k for k in range(3) if k != axis]
    vertices = []
    for a, b in ((-280, -280), (450, -280), (450, 450), (-280, 450)):
        coords = [0, 0, 0]
        coords[axis], coords[axes[0]], coords[axes[1]] = offset, a, b
        vertices.append(V(*coords))
    plane = Part.Face(Part.makePolygon([*vertices, vertices[0]]))
    for key, color in keys:
        shape = world(doc.getObject(key))
        segments = []
        for edge in shape.section(plane).Edges:
            if edge.Length > 0.001:
                p = np.array([(pt.x, pt.y, pt.z) for pt in edge.discretize(Deflection=0.15)])
                segments.append(p[:, axes])
        ax.add_collection(LineCollection(segments, colors=color, linewidths=1.55, zorder=3))


def dimension(ax, p1, p2, label, at, color=BLUE):
    ax.annotate("", xy=p2, xytext=p1, arrowprops={"arrowstyle": "<->", "color": color, "lw": 1.2}, zorder=6)
    ax.text(*at, label, ha="center", va="center", fontsize=8.5, color=color,
            bbox={"facecolor":"white", "edgecolor":"none", "pad":2, "alpha":0.95}, zorder=7)


def note(ax, target, text_at, text, color=INK, align="left"):
    ax.annotate(text, target, text_at,
                arrowprops={"arrowstyle":"-", "color":color, "lw":1}, color=color, fontsize=8.5,
                ha=align, va="center", bbox={"facecolor":"white", "edgecolor":"none", "pad":2, "alpha":0.95}, zorder=8)


def save(fig, filename, folder=OUTPUT):
    fig.savefig(folder / filename, dpi=160, facecolor="white")
    plt.close(fig)


def centerline(doc):
    fig, (ax, detail) = layout("Display and Pi centerline", "The display rotates 35° about X. The ribbon, adapter and fan have separate local envelopes.")
    center = [("Floor", INK), ("DisplayFrame", BLUE), ("PiStack", AMBER), ("LoadCell", INK),
              ("CradleSurface", GREEN), ("MaximumSpool", INK), ("NFCSkin", GREEN), ("NFCRear", GREEN)]
    plane_section(doc, ax, 0, 0.133, center)
    style(ax, "A–A   Enclosure centerline", "Y   Front to rear", "Z   Height", ((-9, 218), (-15, 256)))
    dimension(ax, (0, -7), (203.6, -7), "203.60 depth", (101.8, -7))
    dimension(ax, (211, 0), (211, 113.6), "113.60 height", (190, 126))
    note(ax, (43, 60), (5, 135), "35° display", BLUE)
    note(ax, (135, 222), (24, 214), "Ø200 spool")
    note(ax, (119.9, 144), (36, 172), "Large spool front\nY = 119.90")
    note(ax, (195, 91), (148, 164), "Fixed rear NFC", GREEN)
    plane_section(doc, detail, 0, 0.133, center[:4] + [("FanReservation", CYAN), ("MidChannel", CYAN)])
    style(detail, "B   Pi stack and lower cover", "Y   Front to rear", "Z   Height", ((-1, 121), (-4, 114)))
    dimension(detail, (56.7, 3), (56.7, 6.487), "3.49 to cover", (45, 14), AMBER)
    turn = np.linspace(0, np.deg2rad(35), 35)
    detail.plot(9+21*np.cos(turn), 35+21*np.sin(turn), color=BLUE, lw=1)
    detail.plot([9,35], [35,35], "--", color=BLUE, lw=1)
    detail.text(33, 41, "35°", fontsize=9, color=BLUE)
    dimension(detail, (50.88, 64.32), (80.13, 22.54), "51.00 normal", (76, 52), AMBER)
    note(detail, (89, 93.3), (41, 105), "Upper glass edge", BLUE)
    save(fig, "10 Display and Pi centerline.png")


def load_section(doc):
    fig, (ax, detail) = layout("Load cell and spool cradle", "Both spool envelopes sit at the same nominal bottom tangent. Test axial retention and roll with real flanges.")
    plane_section(doc, ax, 1, 160.123, [("CradleSurface",GREEN),("MaximumSpool",INK),("MinimumSpool","#879899"),("Floor",GRAY)])
    style(ax, "C–C   Across spool and cradle, both load cases", "X   Width", "Z   Height", ((-107,107),(-12,254)))
    dimension(ax, (-98.5,-5),(98.5,-5),"197.00 enclosure width",(0,-5))
    dimension(ax, (-62,29),(62,29),"124 seating width",(0,23), GREEN)
    note(ax, (60, 140), (95, 128), "Ø140 spool", align="right")
    note(ax, (-99, 141), (-88, 211), "Ø200 spool")
    note(ax, (0,40.5), (70,79), "Z = 40.50\nshared tangent", GREEN, "right")
    plane_section(doc, detail, 0, 0.135, [("Floor",INK),("LoadCell",INK),("FixedSupport",BLUE),("MovingSaddle",GREEN),
                  ("CradleSurface",GREEN),("FlexUnderBar",VIOLET),("OverloadCandidate",AMBER),("RearAxialStop",GREEN)])
    style(detail, "D   Load path and service space", "Y   Front to rear", "Z   Height", ((99,202),(-4,67)))
    dimension(detail, (109.5,50),(184.8,50),"75.30 load cell",(147,53))
    dimension(detail, (112.9,62),(187.9,62),"75.00 usable cradle depth",(150.4,65), GREEN)
    note(detail, (115,11), (105,6.5), "Fixed end", BLUE)
    note(detail, (181,34), (170,41), "Moving end", GREEN)
    note(detail, (150,17.4), (127,8), "3.00 motion reserve", VIOLET)
    note(detail, (177,14), (149,4), "Stop study area", AMBER)
    save(fig, "11 Load cell and spool cradle.png")


def nfc_section(doc):
    fig, (ax, detail) = layout("Rear NFC alignment", "The fixed reader is aligned to the Bambu six-o’clock tag at Z = 88.50 mm in the large spool case.")
    plane_section(doc, ax, 0, 0.133, [("MaximumSpool",INK),("MinimumSpool","#879899"),("NFCSkin",GREEN),
                 ("NFCBoard",AMBER),("NFCRear",INK),("CradleSurface",GREEN),("RearAxialStop",GREEN),
                 ("NFCWireRun",BLUE),("Floor",INK)])
    style(ax, "E–E   Both rear-aligned spool envelopes", "Y   Front to rear", "Z   Height", ((108,214),(22,249)))
    dimension(ax, (184,40.5),(184,88.5),"48.00 tag height",(155,67))
    ax.plot(187.9, 88.5, "o", ms=6, color=AMBER, zorder=9)
    note(ax, (199,61), (177,33), "Wiring down", BLUE)
    note(ax, (188,89), (137,109), "Tag center", AMBER)
    plane_section(doc, detail, 2, 88.51, [("MaximumSpool",INK),("NFCSkin",GREEN),("NFCBoard",AMBER),("NFCRear",INK)])
    style(detail, "F   Scan gap, plan section at tag center", "X   Width", "Y   Front to rear", ((-30,30),(181,207)))
    detail.plot(0,187.9,"o",ms=6,color=AMBER,zorder=9)
    dimension(detail, (-19,187.9),(-19,189.4),"1.50 air",(-19,184.4))
    dimension(detail, (13,189.4),(13,190.6),"1.20 cover",(17.3,186.2), GREEN)
    dimension(detail, (26,190.6),(26,200.6),"10.00 cavity",(28,196.3), AMBER)
    note(detail, (2,193.6), (-17,204.9), "Antenna center\nassumed at PCB center", AMBER)
    save(fig, "12 Rear NFC alignment.png")


def original_compare(doc):
    src = ROOT / "references"
    if not src.exists():
        return
    body = stl(next(src.rglob("obj_5*.stl"))).astype(float) + [-147.5,-58.19939,0]
    floor = stl(next(src.rglob("obj_6*.stl"))).astype(float) + [-561,-52.21939,3]
    fig, (ax, plan) = layout("Original and proposed outline", "Shared front, center and bottom datums. The original base seating height is provisional.")
    original = [mesh_section(tri, 0, 0.137)[:, :, 1:] for tri in (body, floor)]
    for seg in original:
        ax.add_collection(LineCollection(seg, colors="#a65d16", linewidths=1.1, linestyles="--", zorder=4))
    plane_section(doc, ax, 0, 0.137, [("ConceptMass",INK),("DisplayFrame",BLUE),("NFCSkin",GREEN),("NFCRear",GREEN)])
    style(ax, "Side comparison  •  dashed original", "Y   Front to rear", "Z   Height", ((-14,222),(-17,130)))
    dimension(ax, (0,-9),(203.6,-9),"203.60 depth",(101.8,-9))
    dimension(ax, (213,0),(213,113.6),"113.60 height",(199,122))
    for tri in (body,floor):
        seg = mesh_section(tri,2,8.13)[:,:,:2]
        plan.add_collection(LineCollection(seg, colors="#a65d16", linewidths=1.0, linestyles="--", zorder=4))
    plane_section(doc, plan, 2, 8.13, [("ConceptMass",INK)])
    style(plan, "Plan section at Z = 8.13", "X   Width", "Y   Front to rear", ((-112,112),(-15,215)))
    dimension(plan, (-98.5,208),(98.5,208),"197.00 outer width",(0,208))
    save(fig, "14 Original versus proposed outline.png", LOCAL_OUTPUT)


def measurement_sheet(doc):
    fig, (ax, detail) = layout("Measurements that affect this layout",
                               "Use the bare display glass as the datum. Measure the installed cables with their natural bends.")
    style(ax, "Rear view   •   display-local datum", "Width from lower-left glass corner", "Up from lower glass edge",
          ((-13,182),(-13,121)))
    ax.add_patch(Rectangle((0,0),165.1,102.25,fill=False,ec=INK,lw=1.3))
    for x in (5.05,160.05):
        for y in (5.125,97.125):
            ax.add_patch(Circle((x,y),2.75,fill=False,edgecolor=BLUE))
    ax.add_patch(Rectangle((40,23),85,56, ec=AMBER, fc="#fff2d9", lw=1.4))
    ax.add_patch(Rectangle((42,67),29,15, fill=False, ec=BLUE,lw=1.1))
    ax.add_patch(Rectangle((112,70),14,14, fill=False, ec=CYAN,lw=1.1))
    ax.plot(0,0,"o",ms=4,color=BLUE)
    note(ax,(0,0),(14,12),"Datum corner",BLUE)
    note(ax,(50,76),(13,110),"Ribbon connector and\nfirst natural fold",BLUE)
    note(ax,(116,78),(106,108),"Fan inlet and exhaust edges",CYAN)
    note(ax,(125,42),(91,15),"Stack corner and\nadapter/HDMI positions",AMBER)
    style(detail, "Side view   •   normal-depth checks", "Up the glass from lower edge", "Depth behind glass",
          ((-10,112),(-8,103)))
    detail.plot([0,102.25],[0,0],color=INK,lw=2)
    detail.add_patch(Rectangle((23.125,5.6),56,45.4,ec=AMBER,fc="#fff2d9"))
    detail.add_patch(Rectangle((66.125,49),15,30,fill=False,ec=BLUE))
    detail.add_patch(Rectangle((70.125,49),9,36,fill=False,ec=GREEN))
    dimension(detail,(12,0),(12,51),"51 rigid depth",(13,26),AMBER)
    dimension(detail,(96,0),(96,85),"Record local max",(92,89),BLUE)
    note(detail,(72,85),(42,97),"Mark where the adapter bend reaches\nits farthest point normal to the glass",GREEN)
    note(detail,(67,65),(18,71),"Record ribbon fold height\nand closest point to fan",BLUE)
    save(fig,"16 Display datum measurements.png")


GRAY = "#74858c"
if __name__ == "__main__":
    OUTPUT.mkdir(parents=True, exist_ok=True)
    doc = App.openDocument(str(MODEL))
    for render in (centerline, load_section, nfc_section, original_compare, measurement_sheet):
        render(doc)
    App.closeDocument(doc.Name)
