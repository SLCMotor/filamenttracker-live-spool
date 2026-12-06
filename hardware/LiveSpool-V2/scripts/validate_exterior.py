"""Reopen and verify Phase 7 using the approved service and NFC checks."""
import json
from hashlib import file_digest
from pathlib import Path
from zipfile import ZipFile

import FreeCAD as App
import Mesh
import MeshPart
import Part

from build_exterior import ASSEMBLY, FINISHED, PHASE6, ROOT, V, assert_valid, world
from validate_packaging import equivalent
from validate_nfc import antenna, dimensions, motion as nfc_motion, service as nfc_service
from validate_service import (PHYSICAL, access, clashes, isolation_and_support, minimum, slide,
                              thermal_and_plate)
from verify_printer_fit import margins, profile, rectangular_bounds

P6_SHA = "f343122527dc3f918674d3b526c81db192f20c85e7e2f6ae03c21b950359de39"
OUT = ROOT / "validation/exterior-results.json"
PRINT = {
    "ExteriorCase": ("Main Enclosure", 10, 0),
    "ExteriorCradle": ("Universal Cradle", 5, 0),
    "ExteriorNFCHousing": ("Fixed NFC Housing", 5, -90),
    "ExteriorNFCSlide": ("NFC Slide", 5, 90),
    "ExteriorServiceCover": ("Bottom Service Cover", 10, 0),
}
TOL = .02


def intact(shape, label):
    assert not shape.isNull() and shape.isValid() and len(shape.Solids) == 1, label
    return shape


def named(doc, key):
    return world(doc.getObject(FINISHED.get(key,key)))


def region(shape, corner, size):
    return shape.common(Part.makeBox(*size, V(*corner))).Volume


def same_solid(first, second, key):
    assert first.cut(second).Volume < TOL and second.cut(first).Volume < TOL, key


def bounded_delta(doc, shape, key):
    """Check the exact spatial region where the finishing feature may cut."""
    if key == "BottomServiceCover":
        assert shape.BoundBox.ZMax < .45
        keepouts = [(-85,12.0,-.1),(-85,169,-.1),(63,12.0,-.1),(63,169,-.1)]
        for corner in keepouts:
            equivalent(region(shape,corner,(22,22,1)),0,TOL)
        assert region(shape,(-70,68,-.1),(141,30,1)) < TOL
    elif key == "NFCSlidingCover":
        assert shape.BoundBox.YMax < 189.69
        equivalent(region(shape,(-18,189.3,79),(36,3,20)),0,TOL)
    elif key == "NFCFixedHousing":
        assert shape.BoundBox.ZMin > 113.04
        equivalent(region(shape,(-23.5,190,54),(47,2.12,59.6)),0,TOL)
    elif key == "MovingCradle":
        wing_left = Part.makeBox(7,5,1,V(-75.1,114.0,77.1))
        wing_right = Part.makeBox(7,5,1,V(68.1,114.0,77.1))
        apron_left = Part.makeBox(1.1,53,1.0,V(-74.7,130.5,51.1))
        apron_right = Part.makeBox(1.1,53,1.0,V(73.65,130.5,51.1))
        difference = shape.cut(Part.makeCompound([wing_left,wing_right,apron_left,apron_right]))
        equivalent(difference.Volume,0,TOL)
    elif key == "ServiceShell":
        # Preserve the load-bearing floor ring, rear grommet, NFC seat screw footprints and inner lands.
        assert shape.BoundBox.ZMin > 22.7
        for x in (-17,17):
            equivalent(region(shape,(x-4.3,190.1,46),(8.6,9.4,8)),0,TOL)
        bevel = world(doc.ExteriorShoulder).cut(named(doc,"ServiceShell"))
        local = bevel.copy()
        local.Placement = doc.MeasuredDisplayTilt.Placement.inverse().multiply(local.Placement)
        assert local.BoundBox.ZMin > .14 and local.BoundBox.ZMax < .56
        assert local.BoundBox.XMin > -83.48 and local.BoundBox.XMax < 83.48
        assert local.BoundBox.YMin > -52.05 and local.BoundBox.YMax < 52.05


def compare(doc):
    with PHASE6.open("rb") as f:
        assert file_digest(f,"sha256").hexdigest() == P6_SHA
    prior = App.openDocument(str(PHASE6))
    changes = {}
    preserve = ("MeasuredGlass","MeasuredFrame","MeasuredPi","Ribbon70","Ribbon75","Power70","Power75",
                "BridgeLU","BridgeLD","BridgeRU","BridgeRD","StationaryFrame","MeasuredBar","StopHeadL","StopHeadR",
                "StopShaftL","StopShaftR","P6GPIOPCB","GPIOMount","ADCMount","ADCEndLatch","PowerUpperJaw",
                "PowerLowerJaw","PowerPortLiner","PN532PCB","PN532Connector","PN532Antenna","PN532Tag",
                "PN532Drop","PN532Harness","P6GPIOStandoff1","P6GPIOStandoff2","P6RibbonTail","P6RibbonRoute",
                "P6ADCLogic","P6LoadWire","P6PowerRoute","P6IntakeAir","P6ReturnAir","InterboardAir","CoolerTransfer",
                "P6FootFL","P6FootFR","P6FootRL","P6FootRR","MaximumSpool","MinimumSpool")
    try:
        for key in preserve:
            same_solid(world(prior.getObject(key)),named(doc,key),key)
        for key, role in FINISHED.items():
            old = world(prior.getObject(key))
            updated = intact(named(doc,key),role)
            same_solid(old,world(doc.getObject(key)),key)
            added = updated.cut(old).Volume
            delta = old.cut(updated)
            assert added < TOL and delta.isValid() and delta.Volume > 1, role
            for axis in "XYZ":
                for bound in ("Min","Max"):
                    prop = axis+bound
                    equivalent(getattr(updated.BoundBox,prop),getattr(old.BoundBox,prop),.012)
            bounded_delta(doc,delta,key)
            changes[role] = {"previous_shape":key,"removed_mm3":round(delta.Volume,3),"added_mm3":round(added,5),
                             "prior_size_mm":dimensions(old),"finished_size_mm":dimensions(updated)}
    finally:
        App.closeDocument(prior.Name)
    cover = named(doc,"BottomServiceCover")
    case = named(doc,"ServiceShell")
    z,y = 1.6,101.8
    gauge = Part.makeLine(V(95,y,z),V(96,y,z))
    x_cover = cover.section(gauge).Vertexes[0].Point.x
    x_seat = min(v.Point.x for v in case.section(gauge).Vertexes)
    equivalent(x_seat-x_cover,.22)
    shell_xy = dimensions(case)[:2]
    display_angle = doc.Layout.tilt.Value
    equivalent(display_angle,35)
    envelope = [*shell_xy,round(named(doc,"NFCFixedHousing").BoundBox.ZMax,3)]
    assert envelope == [197,203.6,113.6]
    with ZipFile(ASSEMBLY) as package:
        assert b"Mesh::Feature" not in package.read("Document.xml")
        assert not any(Path(n).suffix.lower() in (".stl",".obj",".ply",".pdf",".step") for n in package.namelist())
    return {"changes":changes,"protected_geometry":list(preserve),"stationary_envelope_mm":envelope,
            "touchscreen_inclination_deg":display_angle,"sampled_bottom_cover_side_seam_mm":round(x_seat-x_cover,3)}


def material_trial(doc):
    changes = {"ExteriorCradle":.63,"ExteriorNFCSlide":.25,"ExteriorServiceCover":.39}
    for name,new in changes.items():
        obj=doc.getObject(name)
        original = list(obj.Edges)
        stock = obj.Base.Shape.Volume
        cut_before = stock-obj.Shape.Volume
        obj.Edges = [(index,new,new) for index,_,_ in original]
        doc.recompute(None,True)
        assert 0 < stock-assert_valid(obj).Volume < cut_before, name
        obj.Edges = original
        doc.recompute(None,True)
        equivalent(stock-assert_valid(obj).Volume,cut_before,.001)
    return changes


def export(doc):
    folder=Path("C:/Program Files/Bambu Studio/resources/profiles/BBL/machine")
    cfg=profile(folder,"Bambu Lab X2D")
    left,aux=(rectangular_bounds(v.split(",")) for v in cfg["extruder_printable_area"][:2])
    assert not cfg.get("bed_exclude_area")
    result={}
    for name,(file,brim,angle) in PRINT.items():
        exact=intact(world(doc.getObject(name)),name)
        oriented=exact.copy()
        if angle:
            oriented.rotate(V(),V(1,0,0),angle)
        bb=oriented.BoundBox
        oriented.translate(V(-bb.XMin,-bb.YMin,-bb.ZMin))
        step=ROOT/"exports/STEP"/f"Phase 7 - {file}.step"
        stl=ROOT/"exports/STL"/f"Phase 7 - {file}.stl"
        for p in (step,stl):
            p.parent.mkdir(parents=True,exist_ok=True)
        exact.exportStep(str(step))
        MeshPart.meshFromShape(Shape=oriented,LinearDeflection=.035,AngularDeflection=.095,Relative=False).write(str(stl))
        other=intact(Part.read(str(step)),name)
        equivalent(exact.Volume,other.Volume,.25)
        mesh=Mesh.Mesh(str(stl))
        assert mesh.isSolid(),name
        for axis in "XYZ":
            equivalent(getattr(mesh.BoundBox,axis+"Length"),getattr(oriented.BoundBox,axis+"Length"),.06)
        w,d,h=dimensions(oriented)
        edge_gaps=[]
        for plate,height_limit in ((left,260),(aux,256)):
            x,y=(plate[0]+plate[2])/2,(plate[1]+plate[3])/2
            bounds=(x-w/2-brim,y-d/2-brim,x+w/2+brim,y+d/2+brim)
            gap=min(margins(bounds,plate))
            assert gap>0 and h<height_limit,name
            edge_gaps.append(round(gap,3))
        result[name]={"print_xyz_mm":[w,d,h],"brim_mm":brim,"brim_xy_mm":[round(w+2*brim,3),round(d+2*brim,3)],
                      "min_left_and_aux_edge_margin_mm":edge_gaps,"closed_mesh_facets":mesh.CountFacets}
    return {"profile":"Bambu Lab X2D 0.4 nozzle","left_xy_mm":left,"shared_aux_xy_mm":aux,"print_parts":result}


def run():
    doc=App.openDocument(str(ASSEMBLY))
    doc.recompute(None,True)
    for obj in doc.Objects:
        assert not any(s in obj.State for s in ("Invalid","Error")),(obj.Name,obj.getStatusString())
    for name in PRINT:
        assert_valid(doc.getObject(name))
    comparison=compare(doc)
    print("PASS checkpoint and subtractive feature audit",flush=True)
    shapes={k:named(doc,k) for k in PHYSICAL}
    clearance=clashes(doc,shapes)
    tools=access(doc,shapes)
    print("PASS installed interference and tools",flush=True)
    service=slide(doc,shapes)
    thermal=thermal_and_plate(doc,shapes)
    thermal["finished_parts_to_cooler_mm"]={
        k:minimum(named(doc,k),{f:world(doc.getObject(f)) for f in FINISHED.values()},k)
        for k in ("InterboardAir","CoolerTransfer")
    }
    scale=isolation_and_support(doc,shapes)
    print("PASS component removal, cooling and scale motion",flush=True)

    def nfc_shape(name):
        return named(doc,"ServiceShell" if name=="NFCShell" else name)

    nfc = {"stack":antenna(doc,nfc_shape),"service":nfc_service(doc,nfc_shape),"motion":nfc_motion(doc,nfc_shape)}
    print("PASS NFC, including the revised cover and housing",flush=True)
    edited=material_trial(doc)
    release=export(doc)
    report={"before_and_after":comparison,"physical_interference":clearance,"fastener_access":tools,
            "removal":service,"ventilation":thermal,"weighing_hardware":scale,"nfc":nfc,
            "native_size_trial_mm":edited,"x2d_and_exports":release}
    OUT.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    App.closeDocument(doc.Name)
    print(f"PASS {OUT}")


if __name__ == "__main__":
    run()
