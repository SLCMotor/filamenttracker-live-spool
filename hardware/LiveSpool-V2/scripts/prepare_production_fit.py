"""Check the production-fit body and assemble the complete local print folder."""
import argparse
import json
import re
from math import pi
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile
from shutil import copy2

import FreeCAD as App
import Part

from build_enclosure import TILT
from build_final_mechanical import ASSEMBLY as BASE
from build_production_fit import ASSEMBLY, SOURCE_COMMIT, SOURCE_SHA, ROOT, V, world
from prepare_integrated import contact_area, mesh_files, overlap, projects
from prepare_phase8 import sha
from validate_nfc_gravity import close, same_solid

AREA=ROOT/"prototypes/phase8"
OUT=AREA/"10-production-intent"
STEP=ROOT/"exports/STEP/Phase 8 Production Fit"
REPORT=ROOT/"manufacturing/phase8/production-fit-validation.json"
CASE="90-main-enclosure"
PARTS={CASE:("ProductionCase",0,None)}


def validate(doc, reference):
    current=world(doc.ProductionCase)
    former=world(reference.FinalCase)
    def g(name):
        return world(doc.getObject(name))
    report={}
    def clear(label,a,b):
        amount=overlap(a,b)
        distance=round(a.distToShape(b)[0],3)
        print(label,amount,distance,flush=True)
        close(amount,0)
        report[label]=distance
        return distance

    for name in ("FinalBezel","FinalBottom","IntegratedCradle","Rev4Housing","Rev4Slide","PowerPortLiner",
                 "MeasuredGlass","MeasuredFrame","MeasuredPi","MeasuredBar","IntegratedADCPCB",
                 "NFCDeckHole1","NFCDeckHole2","NFCDeckSpotface1","NFCDeckSpotface2","NFCHousingPilot1","NFCHousingPilot2",
                 *(f"MeasuredPost{i}" for i in range(1,5)),*(f"DirectTab{i}" for i in range(1,5)),
                 *(f"ClosurePilot{i}" for i in range(1,5))):
        same_solid(g(name),world(reference.getObject(name)))

    # Compare the rear skin with the uncut stock, the source before the erroneous slit.
    rear=Part.makeBox(13.0,2.4,58,V(-6.5,201.2,0))
    repaired=current.common(rear)
    expected=g("FinalCaseStock").common(rear)
    same_solid(repaired,expected)
    report["restored_rear_wall_mm3"]=round(repaired.cut(former).Volume,3)
    assert report["restored_rear_wall_mm3"]>20
    inside=Part.makeBox(12.4,8.3,25,V(-6.2,192.9,35))
    clear("shelf rectangle",inside,current)
    # The connector passes the original-depth shelf and the approved reader separately.
    # Only flexible wires cross both openings once the reader is fastened down.
    model=g("Rev4Connector").BoundBox
    boot=Part.makeBox(model.XLength,model.YLength,42,V(model.XMin,193.25,20))
    clear("shelf connector sweep",boot,current)
    lead=Part.makeBox(8,3.2,34,V(-4,196.5,40))
    clear("installed NFC wires through case",lead,current)
    clear("installed NFC wires through housing",lead,g("Rev4Housing"))
    for z in (0,1,5,15,30,45,60):
        clear(f"NFC cover removal {z}",g("Rev4Slide").translated(V(0,0,z)),current)
    old_bearing=contact_area(g("Rev4Housing"),former)
    new_bearing=contact_area(g("Rev4Housing"),current)
    # Widening the middle throat can change central contact. Preserve the
    # verified clamp-bearing regions on either side of the wiring passage.
    regions=[]
    for x in (-17,17):
        region=Part.makeBox(14,18,17,V(x-7,187,45))
        same_solid(former.common(region),current.common(region))
        regions.append(contact_area(g("Rev4Housing"),current.common(region)))
    assert min(regions)>10
    print("NFC shoe bearing",old_bearing,new_bearing,regions,flush=True)
    report["NFC bearing mm2"]={"previous":old_bearing,"revised":new_bearing,"unchanged_clamp_regions_mm2":regions}
    for key in ("MaximumSpool","MinimumSpool"):
        close(clear(key+" to NFC",g(key),g("Rev4Housing")),1.5)

    # Exact surfaces and axes from the approved M4 interface.
    shelf_top=52.00
    fastening=[]
    for i in (1,2):
        pilot=g(f"NFCHousingPilot{i}").BoundBox
        seat=g(f"NFCDeckSpotface{i}").BoundBox
        bore=g(f"NFCDeckHole{i}").BoundBox
        point=pilot.Center
        close(abs(point.x-bore.Center.x)+abs(point.y-bore.Center.y),0)
        open_axis=Part.makeLine(V(point.x,point.y,45),V(point.x,point.y,65))
        along=g("Rev4Housing").common(open_axis)
        roof=min(e.BoundBox.ZMin for e in along.Edges)
        close(roof,pilot.ZMax)
        annulus=Part.makeLine(V(point.x+1.65,point.y,45),V(point.x+1.65,point.y,65))
        bounds=g("Rev4Housing").common(annulus).BoundBox
        close(bounds.ZMin,shelf_top)
        grip=shelf_top-seat.ZMax
        entry=8-grip
        fastening.append({"pilot_diameter_mm":round(pilot.XLength,2),"pilot_depth_mm":round(roof-shelf_top,2),
                          "shelf_clearance_mm":round(bore.XLength,2),"clamp_stack_mm":round(grip,2),
                          "M4x8_engagement_mm":round(entry,2),"M4x8_tip_reserve_mm":round(roof-shelf_top-entry,2),
                          "boss_roof_mm":round(bounds.ZMax-roof,2)})
        clear(f"NFC driver {i}, base removed",g(f"NFCMountDriver{i}"),current)
    report["NFC mounting axes check"]=fastening

    trim=g("FinalBezel")
    normal=TILT.multVec(V(0,0,1))
    clear("seated bezel",trim,current)
    close(clear("glass below bezel",g("MeasuredGlass"),trim),.35)
    close(clear("projected active opening",g("ActiveArea").translated(normal*3),trim),.235)
    insert=[overlap(trim.translated(normal*x),current) for x in (0,.15,.35,.60,1,1.5,2.4,4)]
    assert insert[0]==0 and insert[-1]==0 and .025<max(insert)<.4,insert
    report["trim snap contact by lifted offset mm3"]=insert
    for i in range(1,5):
        clear(f"seated rib {i} in its recess",g(f"TrimRib{i}"),current)
        assert overlap(g(f"SnapPocket{i}"),former)>.008
    report["bezel seat contact mm2"]=contact_area(trim,current)
    assert report["bezel seat contact mm2"]>0

    for key in ("MeasuredGlass","MeasuredFrame","MeasuredPi","MeasuredUSBSide",*(f"MeasuredPost{i}" for i in range(1,5))):
        part=g(key)
        rear=min(part.Faces,key=lambda face:face.CenterOfMass.dot(normal))
        n_min=min(p.Point.dot(normal) for p in part.Vertexes)
        n_max=max(p.Point.dot(normal) for p in part.Vertexes)
        clear(f"60 mm display sweep {key}",rear.extrude(normal*(n_max-n_min+60)),current)
    for i in range(1,5):
        clear(f"display driver {i}",g(f"DirectDriver{i}"),current)
        post=min(g(f"MeasuredPost{i}").Faces,key=lambda f:f.CenterOfMass.dot(normal))
        close(post.common(current).Area,post.common(former).Area,.01)

    for key in ("FinalBottom","IntegratedCradle","MeasuredBar","IntegratedADCPCB","IntegratedADCConnectors",
                "Power70","Power75","InterboardAir","DirectGPIO68","FallbackGPIO","FallbackRibbon79",
                "LocalGPIO85","PowerPortLiner","P6PowerCable"):
        clear(f"{key} to case",g(key),current)
    # Keep the existing replaceable plug corridor free from the new tether, with the liner installed.
    # The 22 mm plug length can enter from the rear datum (Y = 202.60).
    plug=Part.makeBox(12,25.4,9,V(78,180.6,7.5))
    clear("power plug to new tether",plug,g("PowerTieAnchor"))
    clear("power plug to enclosure",plug,current)
    clear("power plug to liner",plug,g("PowerPortLiner"))
    slot=g("PowerTieSlot")
    clear("tether slot access",slot,current)
    report["case floor contact mm2"]=contact_area(g("FinalBottom"),current)
    assert report["case floor contact mm2"]>1400
    report["body volume before and after mm3"]=[round(former.Volume,2),round(current.Volume,2)]
    report["print orientation"]="same vertical print Z as the existing main enclosure project"
    return report


def reuse_parts():
    data=json.loads(REPORT.read_text(encoding="utf-8"))
    prev=json.loads((ROOT/"manufacturing/phase8/final-mechanical-validation.json").read_text(encoding="utf-8"))
    nfc=json.loads((ROOT/"manufacturing/phase8/nfc-full-rev4-validation.json").read_text(encoding="utf-8"))
    phase8=json.loads((ROOT/"manufacturing/phase8/verified-package.json").read_text(encoding="utf-8-sig"))
    sources=[]
    for old,new in (("91-HOLD-structural-bottom-plate","91-structural-bottom-plate"),
                    ("92-HOLD-cradle","92-spool-cradle"),("93-HOLD-front-bezel","93-front-bezel")):
        for ext,record in (("stl",prev["meshes"][old]["stl_sha256"]),
                           ("3mf",prev["editable_projects"][old]["sha256"])):
            sources.append((AREA/"09-final-mechanical-fit"/f"{old}.{ext}",f"{new}.{ext}",record,SOURCE_COMMIT))
    for stem,record in nfc["meshes"].items():
        sources.append((AREA/"03-nfc-full-rev4"/f"{stem}.stl",f"{stem}.stl",record["stl_sha256"],"63b8213"))
    index="03-00-nfc-full-rev4-x2d.3mf"
    sources.append((AREA/"03-nfc-full-rev4"/index,index,nfc["project_sha256"],"63b8213"))
    liner="06-07-rear-power-port-liner-black"
    for ext,key in (("stl","stl_sha256"),("3mf","project_sha256")):
        sources.append((AREA/"06-service-and-electronics"/f"{liner}.{ext}",f"{liner}.{ext}",
                        phase8["parts"][liner][key],"57f237e"))
    for source,name,expected,commit in sources:
        assert sha(source)==expected,source
        copy2(source,OUT/name)
        assert sha(OUT/name)==expected
        data.setdefault("unchanged_print_files",{})[name]={"sha256":expected,"source_checkpoint":commit}
    REPORT.write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")


def compare_classic(sliced_project):
    """Record one Bambu Studio desktop slice of the saved Classic case project."""
    source=OUT/f"{CASE}.3mf"
    with ZipFile(source) as project, ZipFile(sliced_project) as output:
        profile=json.loads(project.read("Metadata/project_settings.config"))
        assert profile["wall_generator"]=="classic" and float(profile["layer_height"])==.20
        plate=ET.fromstring(output.read("Metadata/slice_info.config")).find("plate")
        info={m.get("key"):m.get("value") for m in plate.findall("metadata")}
        objects=plate.findall("object")
        assert info["outside"]=="false" and len(objects)==1
        assert objects[0].get("name").removesuffix("_1").removesuffix(".stl")==CASE and objects[0].get("skipped")=="false"
        path=output.read("Metadata/plate_1.gcode").decode()
        sliced_plate=json.loads(output.read("Metadata/plate_1.json"))
    assert "M83 ; use relative distances for extrusion" in path
    assert re.search(r"(?m)^; wall_generator = classic$",path)
    assert re.search(r"(?m)^; layer_height = 0\.2(?:0)?$",path)
    density=float(re.search(r"(?m)^; filament_density: ([\d.]+)",path)[1])
    diameter=float(re.search(r"(?m)^; filament_diameter: ([\d.]+)",path)[1])
    grams_mm=pi*(diameter/2)**2*density/1000
    types={key:0.0 for key in ("Support","Support interface","Gap infill")}
    role=""
    for line in path.splitlines():
        if line.startswith("; FEATURE: "):
            role=line.removeprefix("; FEATURE: ")
        elif role in types and re.match(r"G[123] ",line):
            move=re.search(r" E([-.\d]+)",line)
            if move and re.search(r" [XY][-.\d]",line):
                types[role]+=max(0,float(move[1]))
    support=round((types["Support"]+types["Support interface"])*grams_mm,2)
    data=json.loads(REPORT.read_text(encoding="utf-8"))
    data["classic_comparison"]={
        "sliced_project_sha256":sha(sliced_project),
        "slice_bed_type":sliced_plate["bed_type"],
        "profile_source":"saved local X2D body project",
        "owner_classic_baseline_seconds":37140,
        "owner_classic_baseline_grams":262.27,
        "owner_classic_baseline_support_grams":37.28,
        "current_total_seconds":int(info["prediction"]),
        "current_total_grams":float(info["weight"]),
        "current_support_and_interface_grams":support,
        "current_gap_fill_grams":round(types["Gap infill"]*grams_mm,2),
    }
    REPORT.write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
    print(data["classic_comparison"],flush=True)


def run():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode",choices=("mesh","projects","compare"))
    parser.add_argument("--sliced-project",type=Path)
    args=parser.parse_args()
    mode=args.mode
    if mode=="compare":
        if args.sliced_project is None:
            parser.error("compare requires the desktop --sliced-project export")
        compare_classic(args.sliced_project)
        return
    if mode=="projects":
        projects(out=OUT,assembly=ASSEMBLY,report=REPORT,parts_map=PARTS,fit_name=CASE,fit_count=1,fit_slice=False)
        reuse_parts()
        return
    assert sha(BASE)==SOURCE_SHA
    reference=App.openDocument(str(BASE))
    doc=App.openDocument(str(ASSEMBLY))
    try:
        doc.recompute(None,True)
        errors=[o.Name for o in doc.Objects if {"Invalid","Error"}&set(o.State)]
        assert not errors,errors
        checks=validate(doc,reference)
        geometry=mesh_files(doc,out=OUT,step_dir=STEP,parts_map=PARTS)
        REPORT.write_text(json.dumps({"cad_sha256":sha(ASSEMBLY),"source_checkpoint":SOURCE_COMMIT,
                                     "cad_checks":checks,"meshes":geometry},indent=2)+"\n",encoding="utf-8")
    finally:
        App.closeDocument(doc.Name)
        App.closeDocument(reference.Name)


if __name__=="__main__":
    run()
