"""Targeted validation and owner-editable print package for final Phase 8."""
import argparse
import json
from shutil import copy2

import FreeCAD as App
import Part

from build_enclosure import TILT
from build_final_mechanical import ASSEMBLY, BASE, ROOT, SOURCE_COMMIT, SOURCE_SHA, V, world
from prepare_integrated import (
    OUT as PREVIOUS_OUT, REPORT as PREVIOUS_REPORT, STEP as PREVIOUS_STEP,
    clearance, contact_area, mesh_files, overlap, projects,
)
from prepare_phase8 import sha
from validate_nfc_gravity import close, same_solid

OUT=ROOT/"prototypes/phase8/09-final-mechanical-fit"
STEP=ROOT/"exports/STEP/Phase 8 Final Mechanical"
REPORT=ROOT/"manufacturing/phase8/final-mechanical-validation.json"
FIT="00-print-first-bezel-retention-x2d"
PARTS={
    "01-body-bezel-retention-corner": ("FinalCase",0,(-99,0,0,31,32,51)),
    "02-bezel-retention-corner": ("FinalBezel",145,(-96,0,18,31,32,33)),
    "90-HOLD-main-enclosure": ("FinalCase",0,None),
    "91-HOLD-structural-bottom-plate": ("FinalBottom",0,None),
    "93-HOLD-front-bezel": ("FinalBezel",145,None),
}
CRADLE="92-HOLD-cradle"


def validate(doc,source):
    def g(name):
        return world(doc.getObject(name))
    case,plate,trim,tray=(g(k) for k in ("FinalCase","FinalBottom","FinalBezel","IntegratedCradle"))
    nfc,slide=g("Rev4Housing"),g("Rev4Slide")
    normal=TILT.multVec(V(0,0,1))
    result={}
    def gap(key,one,two):
        common=overlap(one,two)
        value=clearance(one,two)
        print(key,common,value,flush=True)
        close(common,0)
        result[key]=value
        return value

    locked=("Rev4Housing","Rev4Slide","IntegratedCradle","MeasuredBar","MeasuredGlass","MeasuredPi",
            "MeasuredFrame","IntegratedADCPCB","IntegratedADCSolder","IntegratedADCConnectors","DirectGPIO68",
            "PowerUpperJaw","PowerLowerJaw","PowerPortLiner","NFCDeckHole1","NFCDeckHole2",
            "StrikePadL","StrikePadR",*(f"DirectADCPost{i}" for i in range(1,5)),
            *(f"DirectTab{i}" for i in range(1,5)),*(f"DirectPilot{i}" for i in range(1,5)),
            *(f"MeasuredPost{i}" for i in range(1,5)))
    for name in locked:
        same_solid(g(name),world(source.getObject(name)))

    for desc,a,b in (
        ("case_to_plate",case,plate),("case_to_cradle",case,tray),("plate_to_cradle",plate,tray),
        ("case_to_nfc",case,nfc),("nfc_to_cradle",nfc,tray),("load_cell_to_plate",g("MeasuredBar"),plate),
        ("load_cell_to_case",g("MeasuredBar"),case),("bezel_to_glass",trim,g("MeasuredGlass")),
    ):
        gap(desc,a,b)
    close(result["bezel_to_glass"],.35)
    result["case_plate_bearing_mm2"]=contact_area(case,plate)
    result["fixed_cell_bearing_mm2"]=contact_area(g("MeasuredBar"),plate)
    result["nfc_mating_area_mm2"]=contact_area(nfc,case)
    result["bezel_seat_contact_mm2"]=contact_area(trim,case)
    for name in ("case_plate_bearing_mm2","fixed_cell_bearing_mm2","nfc_mating_area_mm2","bezel_seat_contact_mm2"):
        print(name,result[name],flush=True)
        assert result[name]>0

    active=g("ActiveArea").translated(normal*3.0)
    close(gap("active_mask_to_bezel",active,trim),.235)
    stock=g("FinalTrimRound")
    contacts=[]
    for offset in (0,.25,.5,1,2,3,4):
        moved=trim.translated(normal*offset)
        plain=stock.translated(normal*offset)
        # Trim blank includes the glass aperture; compare only the material surrounding it.
        gap(f"trim body along removal {offset:g}",plain.cut(g("FinalTrimWindow").translated(normal*offset)),case)
        contacts.append(overlap(moved,case))
    assert 0<contacts[0]<.5 and contacts[-1]==0,contacts
    result["bezel_interference_during_lift_mm3"]=contacts
    result["plate_skin_mm"]=doc.Layout.p8FinalFloor.Value
    result["bezel_thickness_mm"]=doc.Layout.p8FinalBezel.Value
    result["rib_bulge_mm"]=doc.Layout.p8RibBulge.Value
    result["rib_seated_interference_mm"]=round(doc.Layout.p8RibBulge.Value-doc.Layout.p8BezelPlay.Value,3)

    display=("MeasuredGlass","MeasuredFrame","MeasuredPi","MeasuredUSBSide",*(f"MeasuredPost{i}" for i in range(1,5)))
    for key in display:
        hw=g(key)
        back=min(hw.Faces,key=lambda face:face.CenterOfMass.dot(normal))
        n0=min(v.Point.dot(normal) for v in hw.Vertexes)
        n1=max(v.Point.dot(normal) for v in hw.Vertexes)
        gap(f"display sweep {key}",back.extrude(normal*(n1-n0+60)),case)
    for i in range(1,5):
        gap(f"display screwdriver {i}",g(f"DirectDriver{i}"),case)
        bearing=min((f for f in g(f"MeasuredPost{i}").Faces),key=lambda f:f.CenterOfMass.dot(normal))
        assert bearing.common(case).Area>10,i

    # Check the rectangular passage and full-height sweep of the approved connector envelope.
    rectangle=Part.makeBox(12.4,8,42,V(-6.2,195.75,20))
    gap("case NFC clear rectangle",rectangle,case)
    boot=g("Rev4Connector").BoundBox
    swept=Part.makeBox(boot.XLength,boot.YLength,boot.ZMax-20,V(boot.XMin,boot.YMin,20))
    gap("connector sweep through case",swept,case)
    gap("connector sweep through NFC shoe",swept,nfc)
    for i in (1,2):
        station=g(f"NFCDeckHole{i}").BoundBox.Center
        boss=g(f"NFCHousingPilot{i}").BoundBox.Center
        close((V(station.x,station.y,0)-V(boss.x,boss.y,0)).Length,0)
        gap(f"NFC driver {i} with base off",g(f"NFCMountDriver{i}"),case)
    for z in (0,1,4,10,40,60):
        gap(f"NFC slide lift {z}",slide.translated(V(0,0,z)),case)
    for key in ("MaximumSpool","MinimumSpool"):
        close(gap(f"{key} to NFC",g(key),nfc),1.50)

    for key in ("IntegratedADCPCB","IntegratedADCSolder","IntegratedADCConnectors","Power70",
                "MeasuredPi","InterboardAir","DirectGPIO68","FallbackGPIO","FallbackRibbon79","LocalGPIO85",
                "PowerLowerJaw","PowerUpperJaw","PowerPortLiner"):
        hw=g(key)
        gap(f"{key} / base",hw,plate)
        if key not in ("PowerLowerJaw","PowerUpperJaw","PowerPortLiner"):
            gap(f"{key} / case",hw,case)
    gap("Power75 provisional reserve / base",g("Power75"),plate)

    floor=doc.Layout.p8FinalFloor.Value
    body_head=doc.Layout.p8BodyHead.Value
    load_head=doc.Layout.p8LoadHead.Value
    body_into=10-(floor-body_head)
    depth=doc.Layout.p8BodyPilotDepth.Value
    result["body_screw_mm"]={"plate_grip":round(floor-body_head,2),"entry_with_tip":round(body_into,2),
                             "tip_reserve":round(depth-body_into,2)}
    for i in range(1,5):
        cap=g(f"ClosureHeadRecess{i}").BoundBox
        pilot=g(f"ClosurePilot{i}").BoundBox
        x,y=cap.Center.x,cap.Center.y
        close(abs(x-pilot.Center.x)+abs(y-pilot.Center.y),0)
        gap(f"body screw cap and driver {i}",Part.makeCylinder(2.55,body_head+15,V(x,y,-15)),plate)
        gap(f"body clearance shank {i}",Part.makeCylinder(1.30,floor-body_head,V(x,y,body_head)),plate)
        # The threads are expected to cut the pilot wall. Prove axis clearance and blind web.
        gap(f"body pilot core {i}",Part.makeCylinder(1,body_into,V(x,y,floor)),case)
        assert case.isInside(V(x,y,floor+depth+.25),1e-5,True),i
    result["load_cell_screw_mm"]={"grip":round(16.5-load_head,2),"entry":round(16-(16.5-load_head),2),
                                  "reserve_to_modeled_5mm_bottom":1}
    for i in (1,2):
        c=g(f"LoadCellHeadRecess{i}").BoundBox.Center
        gap(f"load bolt cap and driver {i}",Part.makeCylinder(3.6,load_head+15,V(c.x,c.y,-15)),plate)
        shank=Part.makeCylinder(2,16,V(c.x,c.y,load_head))
        gap(f"load bolt shaft {i} through plate",shank,plate)
        # Compare against the smooth nominal tap clearance in the physical bar model.
        close(overlap(shank,g("MeasuredBar")),0,.001)
        assert g("MeasuredBar").isInside(V(c.x,c.y,21.70),1e-6,True),i

    nutseat=doc.Layout.p8StopNutSeat.Value
    trial_top=25.3
    for side in ("L","R"):
        c=g(f"SolidStopClear{side}").BoundBox.Center
        old=g(f"ReceiverBore{side}").BoundBox.Center
        close(abs(c.x-old.x)+abs(c.y-old.y),0)
        stop=Part.makeCylinder(2,25,V(c.x,c.y,trial_top-4-25))
        head=Part.makeCylinder(3.55,4,V(c.x,c.y,trial_top-4))
        gap(f"overload shaft {side} through base",stop,plate)
        close(gap(f"illustrative stop gap {side}",head,g(f"StrikePad{side}")),2.2)
        case_axis=Part.makeCylinder(5,14+nutseat,V(c.x,c.y,-14))
        gap(f"open overload nut tool {side}",case_axis,plate)
    result["overload_trial_status"]="Uncommissioned. Derive safe adjustment from measured actual travel."
    return result


def run():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode",choices=("mesh","projects"))
    mode=parser.parse_args().mode
    if mode=="projects":
        projects(out=OUT,assembly=ASSEMBLY,report=REPORT,parts_map=PARTS,fit_name=FIT,fit_count=2,fit_slice=False)
        approved=json.loads(PREVIOUS_REPORT.read_text(encoding="utf-8"))
        data=json.loads(REPORT.read_text(encoding="utf-8"))
        mass=approved["meshes"][CRADLE]
        project=approved["editable_projects"][CRADLE]
        for source,destination,expected in (
            (PREVIOUS_OUT/f"{CRADLE}.stl",OUT/f"{CRADLE}.stl",mass["stl_sha256"]),
            (PREVIOUS_STEP/f"{CRADLE}.step",STEP/f"{CRADLE}.step",mass["step_sha256"]),
            (PREVIOUS_OUT/f"{CRADLE}.3mf",OUT/f"{CRADLE}.3mf",project["sha256"]),
        ):
            assert sha(source)==expected
            copy2(source,destination)
        data["meshes"][CRADLE]=mass
        data["editable_projects"][CRADLE]={**project,"reused_from":SOURCE_COMMIT}
        REPORT.write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
        return

    assert sha(BASE)==SOURCE_SHA
    source=App.openDocument(str(BASE))
    doc=App.openDocument(str(ASSEMBLY))
    try:
        doc.recompute(None,True)
        errors=[item.Name for item in doc.Objects if {"Invalid","Error"}&set(item.State)]
        assert not errors,errors
        facts=validate(doc,source)
        meshes=mesh_files(doc,out=OUT,step_dir=STEP,parts_map=PARTS)
        REPORT.write_text(json.dumps({"cad_sha256":sha(ASSEMBLY),"source_checkpoint":SOURCE_COMMIT,
                                     "cad_checks":facts,"meshes":meshes},indent=2)+"\n",encoding="utf-8")
    finally:
        App.closeDocument(doc.Name)
        App.closeDocument(source.Name)


if __name__=="__main__":
    run()
