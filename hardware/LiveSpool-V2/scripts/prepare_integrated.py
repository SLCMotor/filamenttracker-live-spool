"""Validate the Phase 8 integrated assembly and prepare its fit-test plates."""
import argparse
import json
from pathlib import Path
from xml.etree import ElementTree as ET
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import FreeCAD as App
import Part

from build_enclosure import TILT
from build_integrated import ASSEMBLY, ROOT, SOURCE_COMMIT, V, world
from prepare_nfc_structural import write_mesh
from prepare_phase8 import (
    PLAN, bed_extents, bounds, fmt, inherited, invoke, margins, process_settings,
    retain_project_overrides, sha, transform,
)

OUT = ROOT/"prototypes/phase8/08-integrated-fit"
STEP = ROOT/"exports/STEP/Phase 8 Integrated"
REPORT = ROOT/"manufacturing/phase8/integrated-validation.json"
PARTS = {
    "01-display-mount-corner": ("IntegratedCase",0,(-99,7,0,35,43,51)),
    "02-display-bezel-corner": ("IntegratedBezel",145,(-94,0,18,30,30,33)),
    "03-fixed-load-cell-seat": ("IntegratedBottom",0,(-26,105,0,52,30,18)),
    "04-nfc-mating-interface": ("IntegratedCase",0,(-33,186,37,66,18,20)),
    "90-HOLD-main-enclosure": ("IntegratedCase",0,None),
    "91-HOLD-structural-bottom-plate": ("IntegratedBottom",0,None),
    "92-HOLD-cradle": ("IntegratedCradle",0,None),
    "93-HOLD-front-bezel": ("IntegratedBezel",145,None),
}


def valid(s,name):
    if not s.isValid() or len(s.Solids) != 1:
        raise RuntimeError(f"{name} is not a valid single solid")
    return s


def clearance(a,b):
    return round(a.distToShape(b)[0],3)


def overlap(a,b):
    return round(a.common(b).Volume,5)


def contact_area(a,b):
    """Sum coplanar bearing faces without cutting every face against a whole body."""
    def planes(shape):
        return [(face,face.Surface.Axis,face.CenterOfMass,face.BoundBox)
                for face in shape.Faces if isinstance(face.Surface,Part.Plane)]

    total=0.0
    other=planes(b)
    for face,normal,center,box in planes(a):
        for match,axis,origin,limit in other:
            if (box.intersect(limit) and normal.cross(axis).Length<1e-5
                    and abs((origin-center).dot(normal))<1e-5):
                total+=face.common(match).Area
    return round(total,3)


def validate(doc):
    def g(key):
        return world(doc.getObject(key))
    interfaces = {}
    def test(name,a,b):
        intersections = overlap(a,b)
        interfaces[name] = {"overlap_mm3":intersections,"gap_mm":clearance(a,b)}
        print(name,interfaces[name],flush=True)
        return intersections

    case,bottom,tray,bezel = (g(k) for k in ("IntegratedCase","IntegratedBottom","IntegratedCradle","IntegratedBezel"))
    fixed,cover= g("Rev4Housing"),g("Rev4Slide")
    for a,b,an,bn in (
        (case,bottom,"case","bottom"),(case,tray,"case","cradle"),(bottom,tray,"bottom","cradle"),
        (case,bezel,"case","bezel"),(case,fixed,"case","NFC"),(case,cover,"case","NFC slide"),
        (tray,fixed,"cradle","NFC"),(tray,cover,"cradle","NFC slide")):
        test(f"{an} / {bn}",a,b)
    glass=g("MeasuredGlass")
    test("glass / bezel",glass,bezel)
    # Active mask is a projected opening. Move its thin reference out to bezel level.
    normal=TILT.multVec(V(0,0,1))
    active=g("ActiveArea").translated(normal*1.1)
    test("active touchscreen / bezel",active,bezel)
    parts=("MeasuredGlass","MeasuredFrame","MeasuredPi",*(f"MeasuredPost{i}" for i in range(1,5)),"MeasuredUSBSide")
    for part in parts:
        hw=g(part)
        rear=min(hw.Faces,key=lambda face:face.CenterOfMass.dot(normal))
        n0=min(v.Point.dot(normal) for v in hw.Vertexes)
        n1=max(v.Point.dot(normal) for v in hw.Vertexes)
        assert all(abs(v.Point.dot(normal)-n0)<1e-5 for v in rear.Vertexes),part
        swept=rear.extrude(normal*(n1-n0+60))
        interfaces[f"display insertion / {part}"]={"maximum_overlap_mm3":overlap(swept,case)}
        print("display insertion",part,interfaces[f"display insertion / {part}"],flush=True)
    for i in range(1,5):
        post,pilot=g(f"MeasuredPost{i}"),g(f"DirectPilot{i}")
        # Shaft and boss share the same screen-normal axis.
        drift=(post.CenterOfMass-pilot.CenterOfMass).cross(normal).Length
        assert drift < .001, (i,drift)
        test(f"driver {i} / case",g(f"DirectDriver{i}"),case)
        face=[f for f in post.Faces if f.CenterOfMass.dot(normal)<post.CenterOfMass.dot(normal)-3]
        interfaces[f"display screw {i}"]={"axis_error_mm":round(drift,5),
                                          "case_post_contact_mm2":round(sum(f.common(case).Area for f in face),3)}
    for key in ("MeasuredPi","InterboardAir","Power70","Power75","MeasuredUSBSide","DirectGPIO68","FallbackGPIO","FallbackRibbon79","LocalGPIO85","IntegratedADCPCB",
                "IntegratedADCSolder","IntegratedADCConnectors","MeasuredBar"):
        ref=g(key)
        test(f"{key} / case",ref,case)
        test(f"{key} / bottom",ref,bottom)
        test(f"{key} / cradle",ref,tray)
    for key in ("PowerUpperJaw","PowerLowerJaw","PowerPortLiner"):
        test(f"{key} / bottom",g(key),bottom)
    interfaces["bezel seat contact_mm2"]=contact_area(bezel,case)
    interfaces["fixed cell contact_mm2"]=contact_area(g("MeasuredBar"),bottom)
    interfaces["case-to-bottom bearing_mm2"]=contact_area(bottom,case)
    interfaces["NFC shoe contact_mm2"]=contact_area(fixed,case)
    for i in (1,2):
        deck=g(f"NFCDeckHole{i}").BoundBox
        pilot=g(f"NFCHousingPilot{i}").BoundBox
        assert abs(deck.Center.x-pilot.Center.x)<.001 and abs(deck.Center.y-pilot.Center.y)<.001
        test(f"NFC tool {i} / case",g(f"NFCMountDriver{i}"),case)
        test(f"NFC tool {i} / bottom",g(f"NFCMountDriver{i}"),bottom)
    wire=Part.makeBox(8,3.2,22,V(-4,196.5,40))
    test("NFC harness / case",wire,case)
    test("NFC harness / plate",wire,bottom)
    for s in ("MaximumSpool","MinimumSpool"):
        spool=g(s)
        test(f"{s} / NFC",spool,fixed)
        assert abs(interfaces[f"{s} / NFC"]["gap_mm"]-1.50)<.002,s
        test(f"{s} / guide fill",spool,g("GuideBridgeL").fuse(g("GuideBridgeR")))
    for lift in (0,1,5,15,30,45,60):
        assert not overlap(cover.translated(V(0,0,lift)),case)
    for name, item in interfaces.items():
        if not isinstance(item,dict) or (name.startswith("NFC tool ") and name.endswith(" / bottom")):
            continue
        assert item.get("overlap_mm3",item.get("maximum_overlap_mm3",0))<=.001,(name,item)
    for label in ("fixed cell contact_mm2","case-to-bottom bearing_mm2","NFC shoe contact_mm2","bezel seat contact_mm2"):
        assert interfaces[label]>0,(label,interfaces[label])
    return interfaces


def mesh_files(doc, *, out=OUT, step_dir=STEP, parts_map=PARTS):
    out.mkdir(parents=True,exist_ok=True)
    step_dir.mkdir(parents=True,exist_ok=True)
    result={}
    for name,(source,angle,clip) in parts_map.items():
        shape=world(doc.getObject(source))
        if clip:
            x,y,z,w,l,h=clip
            shape=shape.common(Part.makeBox(w,l,h,V(x,y,z))).removeSplitter()
        valid(shape,name)
        step=step_dir/f"{name}.step"
        shape.exportStep(str(step))
        reopened=valid(Part.read(str(step)),name)
        assert abs(shape.Volume-reopened.Volume)<.05
        shape.rotate(V(),V(1,0,0),angle)
        bb=shape.BoundBox
        shape.translate(V(-bb.XMin,-bb.YMin,-bb.ZMin))
        path=out/f"{name}.stl"
        mesh=write_mesh(shape,path)
        bb=mesh.BoundBox
        result[name]={"stl_sha256":sha(path),"step_sha256":sha(step),"facets":mesh.CountFacets,
                      "bounds_mm":fmt((bb.XLength,bb.YLength,bb.ZLength))}
        print("Closed STL and valid STEP",name,result[name]["bounds_mm"],flush=True)
    return result


def projects(*, out=OUT, assembly=ASSEMBLY, report=REPORT, parts_map=PARTS,
             fit_name="00-print-first-integration-fit-tests", fit_count=4, fit_slice=True):
    data=json.loads(report.read_text(encoding="utf-8"))
    assert data["cad_sha256"]==sha(assembly)
    machine=inherited("machine",PLAN["printer"])
    left,_=bed_extents(machine)
    all_names=list(parts_map)
    selections={
        fit_name: all_names[:fit_count],
        **{name:[name] for name in all_names[fit_count:]},
    }
    for name,parts in selections.items():
        large=name.startswith(("90","91"))
        recipe={"layer":.20,"walls":4,"infill":20,"brim":10 if large else 4,
                "auto_support":name.startswith(("00","90")),"material":"green" if name.startswith(("92","93")) else "black"}
        with TemporaryDirectory(prefix="livespool-x2d-") as tmp:
            scratch=Path(tmp)
            options=process_settings(recipe,machine,scratch)
            editable=scratch/"editable.3mf"
            if len(parts)>1:
                positions=((45,55),(100,55),(48,124),(133,124))
                objects=[{"path":str(out/f"{part}.stl"),"count":1,"filaments":[1],
                          "pos_x":[x],"pos_y":[y],"pos_z":[0]}
                         for part,(x,y) in zip(parts,positions)]
                plate={"plate_name":"Phase 8 integration fit tests","need_arrange":False,"objects":objects}
                layout=scratch/"fit-plate.json"
                layout.write_text(json.dumps({"plates":[plate]}),encoding="utf-8")
                options[options.index("--arrange")+1]="0"
                source=["--load-assemble-list",str(layout)]
            else:
                source=[str(out/f"{parts[0]}.stl")]
            invoke([*options,"--export-3mf",str(editable),*source],scratch)
            retain_project_overrides(editable,recipe)
            with ZipFile(editable) as package:
                assert package.testzip() is None
                model=ET.fromstring(package.read("3D/3dmodel.model"))
                items=model.findall("./{*}build/{*}item")
                catalog={node.get("id"):node for node in model.findall("./{*}resources/{*}object")}
                assert len(items)==len(parts)
                assert not any(key.endswith(".gcode") for key in package.namelist())
                cfg=json.loads(package.read("Metadata/project_settings.config"))
                assert cfg["printer_settings_id"]==PLAN["printer"] and cfg["printer_variant"]=="0.4"
                build_boxes=[]
                for part,item in zip(parts,items):
                    component,=catalog[item.get("objectid")].findall("./{*}components/{*}component")
                    mesh_path=next(v for k,v in component.attrib.items() if k.endswith("}path"))
                    mesh=ET.fromstring(package.read(mesh_path.lstrip("/")))
                    points=[tuple(float(v.get(k)) for k in "xyz") for v in mesh.findall(".//{*}vertex")]
                    bb=bounds(transform(transform(pt,component.get("transform")),item.get("transform")) for pt in points)
                    xyz=[bb[i+3]-bb[i] for i in range(3)]
                    expected=data["meshes"][part]["bounds_mm"]
                    assert all(abs(a-b)<.075 for a,b in zip(xyz,expected)) or (
                        abs(xyz[2]-expected[2])<.075 and all(abs(a-b)<.075 for a,b in
                        zip(sorted(xyz[:2]),sorted(expected[:2])))),(part,xyz,expected)
                    assert abs(bb[2])<.03 and min(margins(bb,left,recipe["brim"]))>0,(name,bb)
                    build_boxes.append(fmt(bb))
            project={"parts":parts,"sha256":sha(editable),"build_boxes_xyz_mm":build_boxes}
            if len(parts)>1 and fit_slice:
                sliced=scratch/"offline-checked.3mf"
                invoke([*options,"--slice","0","--export-3mf",str(sliced),*source],scratch)
                with ZipFile(sliced) as package:
                    plate=ET.fromstring(package.read("Metadata/slice_info.config")).find("plate")
                    facts={m.get("key"):m.get("value") for m in plate.findall("metadata")}
                    assert facts["outside"]=="false"
                    objects=plate.findall("object")
                    assert len(objects)==len(parts) and all(o.get("skipped")=="false" for o in objects)
                    project.update(estimated_seconds=int(facts["prediction"]),estimated_grams=float(facts["weight"]))
            target=out/f"{name}.3mf"
            target.write_bytes(editable.read_bytes())
            data.setdefault("editable_projects",{})[name]=project
            print("Editable X2D",name,project,flush=True)
    report.write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step",choices=("check","meshes","projects"))
    mode=parser.parse_args().step
    if mode=="projects":
        projects()
        return
    doc=App.openDocument(str(ASSEMBLY))
    try:
        doc.recompute(None,True)
        errors=[o.Name for o in doc.Objects if {"Invalid","Error"} & set(o.State)]
        assert not errors,errors
        result=validate(doc)
        if mode=="meshes":
            data={"cad_sha256":sha(ASSEMBLY),"source_checkpoint":SOURCE_COMMIT,
                  "assembly_clearance":result,"meshes":mesh_files(doc)}
            REPORT.write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
    finally:
        App.closeDocument(doc.Name)


if __name__=="__main__":
    main()
