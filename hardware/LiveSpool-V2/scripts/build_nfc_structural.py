"""Build the Phase 8 retaining rim on the bench-approved gravity-slide model."""
import FreeCAD as App

from build_nfc import BLACK, FRONT, RAIL_OUT, SEAT, TOP
from build_nfc_gravity import ASSEMBLY as GRAVITY, SLIDE, coupon_sections
from build_packaging import ROOT, box, group, new, world
from build_weighing import cut, fusion
from prepare_phase8 import sha

ASSEMBLY = ROOT / "cad/assemblies/Live Spool V2 - Phase 8 NFC Structural.FCStd"
BASE_HASH = "9a68e0116dba1009f0e20c62a869308fff95bfe283a2912a0c57fd96527543a9"
GAUGE = "Layout.p8RimGauge"
RIM_BOTTOM = f"{SEAT}-2.30 mm"
OUTBOARD = f"{RAIL_OUT}+2.80 mm"
JOIN = f"{RAIL_OUT}-0.12 mm"


def build():
    assert sha(GRAVITY) == BASE_HASH, GRAVITY
    doc = App.openDocument(str(GRAVITY))
    try:
        doc.Label = "Live Spool V2 | Phase 8 NFC retaining rim"
        doc.Comment = "Continuous 2 mm structural rim outside the unchanged gravity guide surfaces."
        sheet = doc.Layout
        assert not any(sheet.getContents(cell) for cell in ("A286","A287","B287","C287"))
        sheet.set("A286","PHASE 8 NFC STRUCTURAL RIM")
        sheet.set("A287","p8RimGauge")
        sheet.set("B287","2.00 mm")
        sheet.setAlias("B287","p8RimGauge")
        sheet.set("C287","Measured roof gauge, X0 and Y195.2–200.1. Cross rail and external rim depth.")
        features = group(doc,"StructuralConstruction","Phase 8 | retaining rim features")
        output = group(doc,"StructuralFabrication","Phase 8 | structural NFC housing")
        coupons = group(doc,"StructuralCoupons","Phase 8 | retaining rim coupon pair")
        left = box(doc,features,"RimLeft","Left outboard leg", (f"-({OUTBOARD})",FRONT,RIM_BOTTOM),
                   (f"({OUTBOARD})-({JOIN})",GAUGE,f"{TOP}-({RIM_BOTTOM})"),BLACK)
        right = box(doc,features,"RimRight","Right outboard leg", (JOIN,FRONT,RIM_BOTTOM),
                    (f"({OUTBOARD})-({JOIN})",GAUGE,f"{TOP}-({RIM_BOTTOM})"),BLACK)
        bottom = box(doc,features,"RimCrossRail","Continuous back-supported bottom rail",
                     (f"-({OUTBOARD})",FRONT,RIM_BOTTOM),(f"2*({OUTBOARD})",GAUGE,GAUGE),BLACK)
        stock = fusion(doc,features,"RimBlank","One-piece off-channel U rim",[left,right,bottom])
        grooves = fusion(doc,features,"RimKeepRunningFit","Preserve both channels and their flared entrances",
                         [doc.NFCGuideL,doc.NFCGuideR,doc.GravityFunnelL,doc.GravityFunnelR])
        rim = cut(doc,features,"StructuralRim","Rim with unchanged channel openings",stock,grooves)
        housing = fusion(doc,output,"StructuralHousing","PN532 housing | continuous structural rim",
                         [doc.GravityHousing,rim])
        housing.StudyColor = BLACK
        doc.recompute()
        solid = world(housing)
        assert solid.isValid() and len(solid.Solids) == 1
        revised = new(doc,coupons,"Part::Feature","StructuralCouponHousing",
                      "Structural housing coupon | upright on its lower cut",BLACK)
        revised.Shape = coupon_sections(solid)
        assert revised.Shape.isValid() and len(revised.Shape.Solids) == 1
        sample = new(doc,coupons,"Part::Feature","StructuralCouponSlide","Bench-approved slide coupon",SLIDE)
        sample.Shape = world(doc.GravityCouponSlide)
        if App.GuiUp:
            doc.GravityHousing.Visibility = False
            features.Visibility = coupons.Visibility = False
            housing.Visibility = doc.GravitySlide.Visibility = True
        doc.recompute()
        doc.saveAs(str(ASSEMBLY))
    finally:
        App.closeDocument(doc.Name)
    print(ASSEMBLY)


if __name__ == "__main__":
    build()
