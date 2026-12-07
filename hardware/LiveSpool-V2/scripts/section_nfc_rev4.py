"""Draw the seated rear slide and the retaining detail from FreeCAD sections."""
import FreeCAD as App

from build_nfc_rev4 import ASSEMBLY, ROOT
from section_packaging import AMBER, CYAN, INK, dimension, layout, note, plane_section, save, style


def render(doc):
    fig, (whole, detail) = layout(
        "NFC housing · Revision 4 rear slide",
        "Horizontal section at Z = 82 mm with the full-width cover seated."
    )
    fig.texts[2].set_text("LIVE SPOOL V2   /   PHASE 8   /   DIMENSIONS IN MM")
    parts = [("Rev4Housing", INK), ("Rev4Slide", CYAN), ("Rev4PCB", "#9b781d")]
    for ax in (whole, detail):
        plane_section(doc, ax, 2, 82, parts)
    style(whole, "Full housing section", "X   Station width", "Y   Front to rear",
          ((-33, 33), (184.5, 226)))
    note(whole, (-10, 189.4), (-31, 186), "1.20 scan wall · spool side")
    note(whole, (13, 195.4), (-19, 200), "PN532 · antenna toward spool", AMBER)
    dimension(whole, (-29, 222), (29, 222), "58.00 housing and cover", (0, 222), CYAN)
    note(whole, (-8, 217.7), (-26, 213.2), "Rear flange", CYAN)

    style(detail, "One side of the concealed T profile", "X   Station width", "Y   Front to rear",
          ((18, 32), (208.5, 223.5)))
    note(detail, (24.6, 212.45), (18.3, 210.1), "Matched 45° faces", CYAN)
    note(detail, (23.55, 215), (18.3, 216.1), "0.30 neck gap")
    dimension(detail, (30.2, 216.4), (30.2, 218.4), "2.00", (30.8, 217.4), CYAN)
    note(detail, (29, 216.5), (31.7, 221), "Flush sides", INK, "right")
    folder = ROOT / "cad/assemblies/phase8-nfc-rev4-views"
    folder.mkdir(parents=True, exist_ok=True)
    save(fig, "01 Rear T slide section.png", folder)


if __name__ == "__main__":
    doc = App.openDocument(str(ASSEMBLY))
    try:
        render(doc)
    finally:
        App.closeDocument(doc.Name)
