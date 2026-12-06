"""Validate the NFC revision against the protected assembly and part datums."""
import json

import FreeCAD as App
import Part

from build_nfc_gravity import ASSEMBLY, PHASE7, ROOT, V, world
from prepare_phase8 import sha, source_check
from validate_exterior import FINISHED

REPORT = ROOT / "validation/phase8-nfc-gravity-cad.json"
EPS = .001


def close(actual, expected, tol=EPS):
    assert abs(actual-expected) <= tol, (actual, expected)


def gap(one, two):
    close(one.common(two).Volume, 0)
    return one.distToShape(two)[0]


def same_solid(one, two):
    close(one.cut(two).Volume, 0)
    close(two.cut(one).Volume, 0)


def beam_width(shape, y, z):
    ray = Part.makeLine(V(24.55,y,z), V(28,y,z))
    return sum(edge.Length for edge in shape.common(ray).Edges)


def thickness(shape, x, z, front, rear):
    ray = Part.makeLine(V(x,front-.10,z), V(x,rear+.60,z))
    return sum(edge.Length for edge in shape.common(ray).Edges)


def slide_path(fixed, slide, stationary, stroke):
    deltas = sorted({.02, .10, .25, .75, stroke, *(i/2 for i in range(2*stroke+1))})
    for dz in deltas:
        moved = slide.translated(V(0,0,dz))
        try:
            gap(moved, fixed)
            for other in stationary:
                if moved.BoundBox.intersect(other.BoundBox):
                    gap(moved, other)
        except AssertionError as exc:
            raise AssertionError(f"Slide interference at lift {dz:g} mm: {exc}") from exc
    assert slide.BoundBox.ZMin + stroke > fixed.BoundBox.ZMax
    overtravel = fixed.common(slide.translated(V(0,0,-.10))).Volume
    assert overtravel > .5, overtravel
    return {"samples":len(deltas),"upward_travel_mm":stroke,"downward_0.10mm_overlap_mm3":round(overtravel,3)}


def validate():
    source_check()
    old = App.openDocument(str(PHASE7))
    revise = App.openDocument(str(ASSEMBLY))
    try:
        old.recompute(None, True)
        revise.recompute(None, True)
        for obj in revise.Objects:
            assert not ({"Invalid","Error"} & set(obj.State)), (obj.Name,obj.getStatusString())
        g = lambda name: world(revise.getObject(name))
        baseline = lambda name: world(old.getObject(name))
        fixed, slide, coupon_fixed, coupon_slide = map(g, (
            "GravityHousing","GravitySlide","GravityCouponHousing","GravityCouponSlide",
        ))
        for shape in (fixed,slide,coupon_fixed,coupon_slide):
            assert shape.isValid() and len(shape.Solids) == 1
        original_fixed, original_slide = map(baseline, ("ExteriorNFCHousing","ExteriorNFCSlide"))
        unlike_nfc = [
            name for name in FINISHED.values() if name not in {"ExteriorNFCHousing","ExteriorNFCSlide"}
        ] + ["GPIOMount","ADCMount","ADCEndLatch","PowerUpperJaw","PowerLowerJaw","PowerPortLiner",
             "BridgeLU","BridgeLD","BridgeRU","BridgeRD","StationaryFrame","StopHeadL","StopHeadR",
             "MaximumSpool","MinimumSpool","PN532Drop","PN532Harness","NFCDeckDrills"]
        for name in unlike_nfc:
            try:
                same_solid(g(name), baseline(name))
            except AssertionError as exc:
                raise AssertionError(f"Unrelated solid {name}: {exc}") from exc
        for name in ("PN532PCB","PN532Antenna","PN532Connector","NFCBoardScrew1","NFCBoardScrew2",
                     "NFCBoardPilot1","NFCBoardPilot2"):
            same_solid(g(name),baseline(name).translated(V(0,.80,0)))
        for name in ("NFCHousingPilot1","NFCHousingPilot2","NFCExit","NFCStrainAnchorBridge"):
            same_solid(g(name), baseline(name))
        front = revise.Layout.p5Front.Value
        rear = revise.Layout.p5BoardY.Value
        tag_z = revise.Layout.tagZ.Value
        close(thickness(slide,0,82,front,rear),2)
        close(thickness(slide,-2.3,tag_z,front,rear),1.75)
        close(slide.BoundBox.YMin,original_slide.BoundBox.YMin)
        close(fixed.BoundBox.ZMax,113.6)
        close(slide.BoundBox.ZMax,fixed.BoundBox.ZMax)
        close(coupon_slide.BoundBox.ZMax,coupon_fixed.BoundBox.ZMax)
        close(fixed.BoundBox.YMax,203.6)
        close(fixed.BoundBox.XLength,54.70)
        close(beam_width(original_fixed,191.25,82),1.45)
        close(beam_width(fixed,191.25,82),2.80)
        close(g("NFCGreenStock").common(g("GravitySlitVolume")).cut(slide).Volume,0)
        close(g("NFCDetentPocket").cut(g("NFCGuideR")).cut(fixed).Volume,0)
        close(slide.BoundBox.XMax,24.25)
        # Compare actual guided cross-sections and the original lower anti-rattle lands.
        for side in (-1,1):
            start = 22.23 if side > 0 else -24.55
            throat = Part.makeBox(2.32,2.63,1.8,V(start,front,68))
            same_solid(fixed.common(throat),original_fixed.common(throat))
            same_solid(slide.common(throat),original_slide.common(throat))
            lands = Part.makeBox(2.32,2.63,2.65,V(start,front,55.75))
            same_solid(fixed.common(lands),original_fixed.common(lands))
        # At the top the new cap closes the regular center opening. The finger
        # recess is independent of the ordinary rear seam.
        normal_seam = Part.makeLine(V(8,front+.08,113.4), V(8,195,113.4))
        a = slide.common(normal_seam).BoundBox.YMax
        b = fixed.common(normal_seam).BoundBox.YMin
        close(b-a,.28)
        board = g("PN532PCB")
        for name in ("NFCBoardScrew1","NFCBoardScrew2"):
            close(gap(slide,g(name)),.15)
        close(gap(fixed,g("PN532Connector")),.90)
        close(gap(fixed,board),0)
        close(gap(slide,board),1.65)
        for name in ("PN532Components","PN532Drop","PN532Harness","ExteriorCase","ExteriorCradle"):
            gap(fixed,g(name))
            gap(slide,g(name))
        stationary = tuple(g(name) for name in (
            "ExteriorCase","ExteriorCradle","PN532PCB","PN532Components","PN532Connector",
            "PN532Drop","PN532Harness","NFCBoardScrew1","NFCBoardScrew2",
        ))
        full_motion = slide_path(fixed,slide,stationary,60)
        coupon_motion = slide_path(coupon_fixed,coupon_slide,(),45)
        for housing,lid in ((fixed,slide),(coupon_fixed,coupon_slide)):
            for suffix in ("L","R"):
                pad = g(f"GravityStop{suffix}").common(housing)
                assert pad.common(lid.translated(V(0,0,-.10))).Volume > .35
        spool_results = {}
        for name,diameter in (("MaximumSpool",200),("MinimumSpool",140)):
            spool = g(name)
            nominal = min(gap(spool,x) for x in (fixed,slide))
            close(nominal,1.50)
            disturbance = []
            for dx in (-5,0,5):
                for pitch in (-.35,0,.35):
                    moved = spool.copy()
                    moved.rotate(V(0,168,26.5),V(1,0,0),pitch)
                    moved.translate(V(dx,.30,-.40))
                    disturbance.append(min(gap(moved,x) for x in (fixed,slide)))
            assert min(disturbance) > .45
            lifts = [min(gap(spool.translated(V(0,0,dz)),x) for x in (fixed,slide))
                     for dz in (5,15,30,50,80,120,180)]
            spool_results[str(diameter)] = {"nominal_mm":nominal,"offset_sample_min_mm":round(min(disturbance),3),
                                           "lift_sample_min_mm":round(min(lifts),3)}
        report = {
            "protected_phase7_sha256":sha(PHASE7),"revision_sha256":sha(ASSEMBLY),
            "unchanged_solids_checked":unlike_nfc,"housing_width_mm":54.70,
            "guide_side_wall_mm":{"phase7":1.45,"revision":2.80},
            "running_gaps_mm":{"tongue_side":.30,"face_shoulder":.27,"front":.25,"rear":.28,"lower_lands":.12},
            "flush_height_mm":113.60,"regular_top_seam_mm":.28,
            "scan_face_mm":2.00,"minimum_at_recessed_symbol_mm":1.75,
            "pn532_rearward_shift_mm":.80,"pn532_head_clearance_mm":.15,"behind_connector_mm":.90,
            "nominal_flange_to_copper_before_tag_recess_mm":round(rear+.30-revise.Layout.spoolRear.Value,2),
            "spools":spool_results,"full_slide_motion":full_motion,"coupon_slide_motion":coupon_motion,
            "physical_status":"Revised coupon fit, strength, RF and full-length fit pending",
        }
        REPORT.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
        print(json.dumps(report,indent=2))
    finally:
        App.closeDocument(revise.Name)
        App.closeDocument(old.Name)


if __name__ == "__main__":
    validate()
