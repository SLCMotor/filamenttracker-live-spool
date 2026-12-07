"""Measure the rim and verify clearances against the approved gravity checkpoint."""
import json

import FreeCAD as App
import Part

from build_nfc_structural import ASSEMBLY, BASE_HASH, GRAVITY, ROOT, sha, world
from build_packaging import V
from validate_nfc_gravity import close, gap, same_solid, slide_path

REPORT = ROOT / "validation/phase8-nfc-structural-cad.json"


def segment(shape, start, end):
    line = Part.makeLine(V(*start),V(*end))
    return round(sum(edge.Length for edge in shape.common(line).Edges),3)


def stable(one, two):
    if one.exportBrepToString() != two.exportBrepToString():
        same_solid(one,two)


def verify():
    assert sha(GRAVITY) == BASE_HASH
    prior = App.openDocument(str(GRAVITY))
    revised = App.openDocument(str(ASSEMBLY))
    try:
        prior.recompute()
        revised.recompute(None,True)
        assert not [(obj.Name,obj.State) for obj in revised.Objects if {"Invalid","Error"} & set(obj.State)]

        def old(key):
            return world(prior.getObject(key))

        def new(key):
            return world(revised.getObject(key))

        fixed, slide, sample, slide_sample = map(new,("StructuralHousing","GravitySlide",
                                                     "StructuralCouponHousing","StructuralCouponSlide"))
        original = old("GravityHousing")
        for shape in (fixed,slide,sample,slide_sample,new("StructuralRim")):
            assert shape.isValid() and len(shape.Solids)==1
        protected = (
            "GravitySlide","GravityCouponSlide","GravityGripNotch","GravityStopL","GravityStopR",
            "ExteriorCase","ExteriorCradle","ExteriorServiceCover","GPIOMount","ADCMount","ADCEndLatch",
            "PowerUpperJaw","PowerLowerJaw","PowerPortLiner","BridgeLU","BridgeLD","BridgeRU","BridgeRD",
            "StationaryFrame","StopHeadL","StopHeadR","PN532PCB","PN532Components","PN532Antenna",
            "PN532Tag","PN532Connector","PN532Drop","PN532Harness","NFCExit","NFCDeckDrills",
            "NFCBoardScrew1","NFCBoardScrew2","NFCBoardPilot1","NFCBoardPilot2",
            "NFCHousingPilot1","NFCHousingPilot2","MaximumSpool","MinimumSpool",
        )
        for key in protected:
            try:
                stable(old(key),new(key))
            except AssertionError as exc:
                raise AssertionError(f"Preserved component changed: {key}: {exc}") from exc
        added = fixed.cut(original)
        assert added.isValid() and added.Volume>1
        close(original.cut(fixed).Volume,0)
        for key in ("NFCFaceThroat","NFCGuideL","NFCGuideR","GravityFunnelL","GravityFunnelR"):
            close(added.common(new(key)).Volume,0)
        close(fixed.BoundBox.YMin,189.4)
        close(fixed.BoundBox.YMax,203.6)
        close(fixed.BoundBox.XLength,54.70)
        close(fixed.BoundBox.ZMax,slide.BoundBox.ZMax)
        close(sample.BoundBox.ZMax,slide_sample.BoundBox.ZMax)
        close(sample.BoundBox.ZMin,53.3)

        roof = [segment(original,(0,y,110),(0,y,114)) for y in (195.2,197.8,200.1)]
        for thick in roof:
            close(thick,2)
        tips = {}
        roots = {}
        for label,side in (("left",-1),("right",1)):
            tip = ((side*22.8,188,82),(side*22.8,191,82))
            root = ((side*24.55,189.55,82),(side*28,189.55,82))
            tips[label] = [segment(shape,*tip) for shape in (original,fixed)]
            roots[label] = [segment(shape,*root) for shape in (original,fixed)]
            assert tips[label] == [.60,.60] and roots[label][1] > 2.0
            leg = new("RimLeft" if side<0 else "RimRight")
            close(segment(leg,(side*26,188,82),(side*26,192,82)),2)
        cross = [(x,segment(original,(x,189,54.4),(x,191.4,54.4)),
                  segment(fixed,(x,189,54.4),(x,191.4,54.4))) for x in (-26,-17.5,0,17.5,26)]
        assert all(item[2]==2 for item in cross) and cross[2][1]==.50
        close(segment(new("RimCrossRail"),(0,191.15,52),(0,191.15,56)),2)
        close(segment(slide,(0,189,82),(0,192,82)),2)

        gaps = {key:round(gap(added,new(key)),3) for key in (
            "PN532PCB","PN532Connector","PN532Drop","PN532Harness","NFCExit","NFCHousingPilot1",
            "NFCHousingPilot2","ExteriorCase","ExteriorCradle",
        )}
        assert min(gaps.values()) > .10, gaps
        close(gap(fixed,new("PN532Connector")),.9)
        close(gap(slide,new("NFCBoardScrew1")),.15)
        close(gap(slide,new("NFCBoardScrew2")),.15)
        close(gap(slide,new("PN532PCB")),1.65)
        stationary = tuple(new(key) for key in (
            "PN532PCB","PN532Components","PN532Connector","NFCBoardScrew1","NFCBoardScrew2",
            "PN532Drop","PN532Harness","ExteriorCase","ExteriorCradle",
        ))
        travel = slide_path(fixed,slide,stationary,60)
        coupon_travel = slide_path(sample,slide_sample,(),45)
        spool_result = {}
        for diameter,key in ((200,"MaximumSpool"),(140,"MinimumSpool")):
            spool = new(key)
            close(min(gap(spool,part) for part in (fixed,slide)),1.5)
            sampled = []
            for dx in (-5,0,5):
                for angle in (-.35,0,.35):
                    moved = spool.copy()
                    moved.rotate(V(0,168,26.5),V(1,0,0),angle)
                    moved.translate(V(dx,.3,-.4))
                    sampled.append(min(gap(moved,part) for part in (fixed,slide)))
            assert min(sampled) > .45
            lift = [gap(spool.translated(V(0,0,dz)),fixed) for dz in (5,15,30,50,80,120,180)]
            assert min(lift) >= 1.5-.001
            spool_result[str(diameter)] = {"nominal_mm":1.5,"offset_sample_min_mm":round(min(sampled),3),
                                           "vertical_placement_min_mm":round(min(lift),3)}
        data = {"base_gravity_sha256":BASE_HASH,"assembly_sha256":sha(ASSEMBLY),"protected_solids":protected,
                "roof_gauge_Z_mm_at_y_195.2_197.8_200.1":roof,"structural_rim_depth_mm":2.0,
                "working_tip_depth_previous_revised_mm":tips,
                "outboard_root_width_at_y_189.55_previous_revised_mm":roots,
                "bottom_cross_rail_rows_x_previous_revised_depth_mm":cross,
                "bottom_web_height_mm":2.0,"added_material_mm3":round(added.Volume,3),
                "added_rim_clearances_mm":gaps,"spools":spool_result,"motion":travel,"coupon_motion":coupon_travel,
                "physical_status":"Gravity cover and fit approved. Structural rim coupons and NFC read/write pending."}
        REPORT.write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
        print(json.dumps(data,indent=2))
    finally:
        App.closeDocument(revised.Name)
        App.closeDocument(prior.Name)


if __name__ == "__main__":
    verify()
