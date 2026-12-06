"""Add the Phase 8 gravity-slide revision to a separate copy of Phase 7."""
import FreeCAD as App
import Part

from build_exterior import ASSEMBLY as PHASE7
from build_nfc import BLACK, FRONT, RAIL_BACK, RAIL_OUT, RAIL_Y, SEAT, TOP, TONGUE_OUT
from build_packaging import ROOT, V, box, group, new, place, world
from build_weighing import cut, fusion
from prepare_phase8 import source_check

ASSEMBLY = ROOT / "cad/assemblies/Live Spool V2 - Phase 8 NFC Gravity.FCStd"
SLIDE = (0.25, 0.30, 0.32)
UPPER_START = 81.0
LOWER_END = 66.2
JOIN_OVERLAP = .15
SHORTEN_BY = UPPER_START - LOWER_END + JOIN_OVERLAP


def common(doc, tree, name, label, base, tool):
    result = new(doc, tree, "Part::Common", name, label, BLACK)
    result.Base, result.Tool, result.Refine = base, tool, True
    return result


def loft(doc, tree, name, label, side, stations):
    sections = []
    for index, (height, polygon) in enumerate(stations, 1):
        sketch = new(doc, tree, "Sketcher::SketchObject", f"{name}Section{index}",
                     f"{label} · station {index}", BLACK)
        points = [V(side*x, y, 0) for x,y in polygon]
        sketch.addGeometry([Part.LineSegment(a, b) for a,b in zip(points, points[1:]+points[:1])], False)
        place(sketch, (f"({side})*{RAIL_OUT}", FRONT, height))
        sections.append(sketch)
    result = new(doc, tree, "Part::Loft", name, label, BLACK)
    result.Sections, result.Solid, result.Ruled = sections, True, True
    return result


def rib_profile(width):
    # Coordinates relative to the outside groove edge and front scan plane.
    return [(.15, .75), (width-.55, .75), (width, 1.50),
            (width, 10.25), (width-.70, 11.60), (.15, 11.60)]


def entry_profile(flare):
    return [(-2.33, .60-.25*flare), (.66*flare, .60-.25*flare),
            (.66*flare, 2.63+.32*flare), (-2.33, 2.63+.32*flare)]


def housing(doc, tree, output):
    # Refill the original pockets only where the original wall existed.
    detent_stock = common(doc, tree, "GravityPocketStock", "Original right wall at the pocket",
                          doc.NFCSeatContour, doc.NFCDetentPocket)
    detent_fill = cut(doc, tree, "GravityPocketFill", "Restore nominal right channel wall",
                      detent_stock, doc.NFCGuideR)
    scoop_stock = common(doc, tree, "GravityScoopStock", "Original top behind the entry",
                         doc.NFCSeatContour, doc.NFCFingerScoop)
    scoop_fill = cut(doc, tree, "GravityScoopFill", "Restore broad access opening",
                     scoop_stock, doc.NFCFaceThroat)
    add = [doc.ExteriorNFCHousing, detent_fill, scoop_fill]
    remove = []
    for side, suffix in ((-1,"L"), (1,"R")):
        add.append(loft(doc, tree, f"GravityRib{suffix}", "External rail reinforcement", side, (
            (f"{SEAT}+0.60 mm", rib_profile(1.45)),
            (f"{SEAT}+4.40 mm", rib_profile(2.80)),
            (f"{TOP}-3.80 mm", rib_profile(2.80)),
            (TOP, rib_profile(2.05)),
        )))
        remove.append(loft(doc, tree, f"GravityFunnel{suffix}", "Tapered guide entry", side, (
            (f"{TOP}-3.25 mm", entry_profile(0)),
            (TOP, entry_profile(1)),
        )))
        add.append(box(doc, tree, f"GravityStop{suffix}", "Flat bottom stop with back support",
                       ((-20 if side < 0 else 15), f"{FRONT}+0.24 mm", f"{SEAT}-1.45 mm"),
                       (5, 1.42, 1.45), BLACK))
    notch = new(doc, tree, "Part::Cylinder", "GravityGripNotch",
                "10 mm wide radiused finger purchase in top cap", BLACK)
    place(notch, (-5, f"{RAIL_BACK}-0.25 mm", f"{TOP}+0.23 mm"), App.Rotation(V(0,1,0),90))
    notch.Radius, notch.Height = 1.60, 10
    remove.append(notch)
    remove.append(box(doc, tree, "GravityLowerFaceClearance", "Relieve the front of the lower bosses for the thicker slide",
                      (-22.34, f"{FRONT}+1.35 mm", SEAT),
                      (44.68, "Layout.p8NFCFace-1.10 mm", 5.75), BLACK))
    stock = fusion(doc, tree, "GravityHousingStock", "Housing, outside ribs and stops", add)
    relieved = cut(doc, output, "GravityHousing", "Fixed NFC housing | reinforced gravity guides",
                   stock, fusion(doc, tree, "GravityEntryCuts", "Guide funnels and finger recess", remove))
    relieved.StudyColor = BLACK
    return relieved


def slide(doc, tree, output):
    flank = box(doc, tree, "GravityDetentTrim", "Right side beyond the working tongue",
                (TONGUE_OUT, f"{FRONT}-0.1 mm", f"{SEAT}-1 mm"), (2, 3, 60), SLIDE)
    trimmed = cut(doc, tree, "GravitySlideTrim", "Remove protruding detent from Phase 7 cover",
                  doc.ExteriorNFCSlide, flank)
    slit = fusion(doc, tree, "GravitySlitVolume", "Previous flexure opening",
                  [doc.NFCFlexSlit, doc.NFCFlexRound])
    fill = common(doc, tree, "GravitySlitFill", "Restore continuous face and tongue", doc.NFCGreenStock, slit)
    cap = box(doc, tree, "GravitySlideCap", "Flush cap closes the central upper seam",
              ("-Layout.p5GuideIn-0.20 mm+Layout.p5FacePlay", f"{FRONT}+0.92 mm", f"{TOP}-1.70 mm"),
              ("2*(Layout.p5GuideIn+0.20 mm-Layout.p5FacePlay)", f"{RAIL_BACK}-{FRONT}-1.10 mm", 1.70), SLIDE)
    inner = box(doc, tree, "GravityFaceBacking", "Rigid 2 mm scan face, added inside the throat",
                ("-Layout.p5GuideIn-0.20 mm+Layout.p5FacePlay", f"{FRONT}+Layout.p5Face-0.15 mm", SEAT),
                ("2*(Layout.p5GuideIn+0.20 mm-Layout.p5FacePlay)",
                 "Layout.p8NFCFace-Layout.p5Face+0.15 mm", f"{TOP}-{SEAT}"), SLIDE)
    result = fusion(doc, output, "GravitySlide", "NFC slide | gravity seated, color by owner",
                    [trimmed, fill, inner, cap])
    result.StudyColor = SLIDE
    return result


def coupon_sections(shape):
    lower = Part.makeBox(58, 17, LOWER_END-53.3, V(-29,188.5,53.3))
    upper = Part.makeBox(58, 17, 114-UPPER_START, V(-29,188.5,UPPER_START))
    bottom = shape.common(lower)
    top = shape.common(upper).translated(V(0,0,-SHORTEN_BY))
    return bottom.fuse(top).removeSplitter()


def build():
    assert source_check() == PHASE7
    doc = App.openDocument(str(PHASE7))
    doc.Label = "Live Spool V2 | Phase 8 NFC gravity slide"
    doc.Comment = "Phase 8 NFC coupon revision. Original Phase 7 parts are retained for comparison."
    sheet = doc.Layout
    assert not any(sheet.getContents(cell) for cell in ("A280","A281","B281","C281"))
    sheet.set("A280", "PHASE 8 NFC GRAVITY SLIDE")
    sheet.set("A281", "p8NFCFace")
    sheet.set("B281", "2.00 mm")
    sheet.setAlias("B281", "p8NFCFace")
    sheet.set("C281", "Inward thickening from the fixed spool-facing scan plane")
    sheet.set(sheet.getCellFromAlias("p5BoardY"), "=p5Front+p8NFCFace+p5SkinGap")
    sheet.set(sheet.getCellFromAlias("p5ConnGap"), "=1.70 mm-(p8NFCFace-p5Face)")
    tree = group(doc, "GravityConstruction", "Phase 8 | editable NFC revision features")
    output = group(doc, "GravityFabrication", "Phase 8 | proposed full-size NFC pair")
    coupons = group(doc, "GravityCoupons", "Phase 8 | shortened entry and stop coupons")
    pair = (housing(doc, tree, output), slide(doc, tree, output))
    doc.recompute()
    for obj, title, color in zip(pair, ("Housing", "Slide"), (BLACK, SLIDE)):
        shape = world(obj)
        assert shape.isValid() and len(shape.Solids) == 1, obj.Name
        sample = new(doc, coupons, "Part::Feature", f"GravityCoupon{title}",
                     f"{title} coupon | original entry and seat sections", color)
        sample.Shape = coupon_sections(shape)
        assert sample.Shape.isValid() and len(sample.Shape.Solids) == 1, sample.Name
    if App.GuiUp:
        tree.Visibility = coupons.Visibility = False
        doc.ExteriorNFCHousing.Visibility = doc.ExteriorNFCSlide.Visibility = False
        output.Visibility = True
        for obj in pair:
            obj.Visibility = True
    doc.recompute()
    doc.saveAs(str(ASSEMBLY))
    App.closeDocument(doc.Name)
    print(ASSEMBLY)


if __name__ == "__main__":
    build()
