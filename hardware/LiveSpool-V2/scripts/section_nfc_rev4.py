"""Draw the reduced housing depth and single opening from FreeCAD sections."""
import FreeCAD as App
from matplotlib.ticker import FuncFormatter

from build_nfc_rev4 import ASSEMBLY, ROOT
from section_packaging import AMBER, CYAN, INK, dimension, layout, note, plane_section, save, style


def render(doc):
    fig, (side, port) = layout(
        "NFC housing · Revision 4 refinement",
        "The rear slide moves 7.40 mm forward. The spool-facing wall and PCB stay at their approved datums."
    )
    fig.texts[2].set_text("LIVE SPOOL V2   /   PHASE 8   /   DIMENSIONS IN MM")
    parts = [("Rev4Housing", INK), ("Rev4Slide", CYAN)]
    plane_section(doc, side, 0, 0, [*parts, ("Rev4Connector", AMBER), ("Rev4PCB", AMBER)])
    style(side, "Center section · installed orientation", "Y   Front to rear", "Z   Height",
          ((185, 222), (43, 100)))
    side.axvline(216.2, color="#87989e", linestyle="--", linewidth=1)
    note(side, (216.2, 87), (220, 94), "Old housing rear", "#697b81", "right")
    note(side, (208.8, 80), (218.8, 74), "Rear slide", CYAN, "right")
    note(side, (199, 68), (188, 77), "Connector boot", AMBER)
    side.annotate("", xy=(199.7, 46), xytext=(199.7, 61.5),
                  arrowprops={"arrowstyle":"->", "color":AMBER, "linestyle":"--"})
    dimension(side, (189.4, 88), (208.8, 88), "19.40 housing", (199.1, 88))
    dimension(side, (189.4, 96), (211.0, 96), "21.60 seated", (200.2, 96), CYAN)

    plane_section(doc, port, 2, 53, [("Rev4Housing", INK)])
    style(port, "Bottom wall section · flat print orientation",
          "X   Station width", "Y   Height above front datum",
          ((-18, 18), (187.8, 211.0)))
    port.yaxis.set_major_formatter(FuncFormatter(lambda y, _: f"{y-189.4:g}"))
    note(port, (5.4, 204.55), (15.8, 207.8), "45° corners", AMBER, "right")
    note(port, (-9.5, 206.1), (-16, 209.5), "Solid upper wall", INK)
    dimension(port, (-6.2, 199.6), (6.2, 199.6), "12.40 clear", (0, 199.6), CYAN)
    dimension(port, (-10, 195.75), (-10, 203.75), "8.00", (-12.7, 199.75), CYAN)
    note(port, (-9, 189.4), (-16.5, 188.45), "Build plate datum", INK)
    folder = ROOT / "cad/assemblies/phase8-nfc-rev4-views"
    folder.mkdir(parents=True, exist_ok=True)
    save(fig, "02 Reduced depth and lower port.png", folder)


if __name__ == "__main__":
    doc = App.openDocument(str(ASSEMBLY))
    try:
        render(doc)
    finally:
        App.closeDocument(doc.Name)
