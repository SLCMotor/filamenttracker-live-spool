"""Render the new U rim and its dimensional sections from the saved CAD."""
import FreeCAD as App

from build_nfc_structural import ASSEMBLY, ROOT, world
from build_packaging import V
from section_nfc_gravity import page, view
from section_packaging import AMBER, BLUE, INK, dimension, note, plane_section, save, style

OUT = ROOT / "cad/assemblies/phase8-nfc-structural-views"
OLD = ("GravityHousing","#91a0a7")
NEW = ("StructuralHousing",INK)
SLIDE = ("GravitySlide","#3d7778")
RIM = ("StructuralRim",AMBER)


def figures(doc):
    fig,axes = page("NFC housing retaining rim",
                    "The new continuous U rim is built outside the approved slide path.",3)
    original = world(doc.GravityHousing)
    finished = world(doc.StructuralHousing)
    slide = world(doc.GravitySlide)
    extra = finished.cut(original)
    shade,highlight,teal = (.25,.30,.34),(.91,.55,.25),(.40,.62,.63)
    view(axes[0],[(original,shade),(extra,highlight)],"Full housing · added material")
    view(axes[1],[(finished,shade),(slide,teal)],"Full assembly · seated")
    coupon = world(doc.StructuralCouponHousing)
    view(axes[2],[(coupon,shade),(world(doc.StructuralCouponSlide).translated(V(31,-2,11)),teal)],
         "Housing and slide coupons")
    save(fig,"01 Continuous rim and coupon views.png",OUT)

    fig,(a,b,c) = page("Roof gauge, retaining lips and bottom rail",
                        "The 2.00 mm structural rim meets the roof gauge. The 0.60 mm working tip stays at its approved datum.",3)
    plane_section(doc,a,2,82,[OLD,NEW,SLIDE])
    style(a,"A · Right side guide","X   Width","Y   Depth",((21.5,28.2),(188.7,194.5)))
    dimension(a,(24.55,189.65),(27.35,189.65),"2.80 root",(25.95,190.12),AMBER)
    note(a,(22.48,189.72),(22.0,188.97),"0.60 working tip",INK)
    note(a,(24.15,191.75),(22.25,193.25),"Approved tongue",SLIDE[1])
    plane_section(doc,b,0,0,[OLD,NEW,SLIDE,("PN532Connector",BLUE)])
    style(b,"B · Bottom cross rail","Y   Depth","Z   Height",((188.65,201.9),(51.7,63.3)))
    dimension(b,(189.4,54.35),(191.4,54.35),"2.00 depth",(191.1,54.78),AMBER)
    note(b,(190.3,53.3),(191.85,52.6),"2.00 backing height",INK)
    note(b,(195.3,60.15),(195.55,58.5),"Connector above and behind",BLUE)
    plane_section(doc,c,0,0,[NEW,SLIDE,("PN532PCB",BLUE)])
    style(c,"C · Solid roof datum","Y   Depth","Z   Height",((188.5,204),(106.7,116.4)))
    dimension(c,(197.8,111.6),(197.8,113.6),"2.00 roof",(199.3,112.6),AMBER)
    note(c,(192.85,112.75),(194,115.2),"Finger recess",INK)
    note(c,(193.05,108.8),(195.15,107.85),"PN532",BLUE)
    save(fig,"02 Roof gauge and retaining rim sections.png",OUT)


if __name__=="__main__":
    OUT.mkdir(parents=True,exist_ok=True)
    doc = App.openDocument(str(ASSEMBLY))
    try:
        figures(doc)
    finally:
        App.closeDocument(doc.Name)
