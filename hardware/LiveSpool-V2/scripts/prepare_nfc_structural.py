"""Export the structural NFC parts and stage a by-layer X2D coupon plate."""
import argparse
from collections import Counter
import json
import re
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import FreeCAD as App
import Mesh
import MeshPart
import Part

from build_nfc_structural import ASSEMBLY, ROOT, sha, world
from build_packaging import V
from prepare_nfc_gravity import (COMBINED as GRAVITY_PLATE, FILAMENT, OUTPUT as GRAVITY_OUTPUT,
                                PLATE, PREFIX, RESULT as GRAVITY_REPORT, SETTINGS_PATH,
                                STAGED as GRAVITY_STAGED, inspect, register_overrides)
from prepare_phase8 import PLAN, bed_extents, fmt, inherited, process_overrides
from validate_nfc_structural import REPORT

OUTPUT = ROOT / "prototypes/phase8/01-nfc-structural"
STAGED = ROOT / "prototypes/phase8/.studio-work/nfc-structural"
RESULT = ROOT / "manufacturing/phase8/nfc-structural-plate.json"
COMBINED = "01-00-nfc-structural-pair-x2d"
HOUSING = "01-01-nfc-structural-housing-coupon"
SLIDE = "01-02-nfc-approved-slide-coupon"
PARTS = {HOUSING:("StructuralCouponHousing",0,25,"gyroid"),
         SLIDE:("StructuralCouponSlide",90,95,"cubic")}
STEP = ROOT / "exports/STEP/Phase 8 NFC Structural"
STL = ROOT / "exports/STL/Phase 8 NFC Structural"
CORE = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"


def xml_bytes(root):
    return ET.tostring(root,encoding="utf-8",xml_declaration=True)


def draft_project(path, overrides):
    """Use the verified gravity project for Studio's X2D-specific project schema."""
    prior = json.loads(GRAVITY_REPORT.read_text(encoding="utf-8"))["plates"][GRAVITY_PLATE]
    templates = [folder/f"{GRAVITY_PLATE}.3mf" for folder in (GRAVITY_OUTPUT,GRAVITY_STAGED)]
    template = next(p for p in templates if p.is_file() and sha(p)==prior["project_sha256"])
    assemble_project(path,overrides,template,OUTPUT,PARTS,COMBINED)


def assemble_project(path,overrides,template,folder,parts,plate_name):
    ET.register_namespace("",CORE)
    ET.register_namespace("p",PREFIX)
    with ZipFile(template) as old, ZipFile(path,"w") as output:
        project_tree = ET.fromstring(old.read("3D/3dmodel.model"))
        settings = ET.fromstring(old.read("Metadata/model_settings.config"))
        resources = {node.get("id"):node.find(".//{*}component")
                     for node in project_tree.findall(".//{*}object")}
        for item in project_tree.findall(".//{*}item"):
            item.set("transform","1 0 0 0 1 0 0 0 1 0 0 0")
        replacements = {}
        objects = sorted(settings.findall("object"),key=lambda node:int(node.get("id")))
        assert len(objects) == len(parts) == 2
        for index,(node,(name,(_,_,density,pattern)),(x,y)) in enumerate(zip(
                objects,parts.items(),((65,120),(148,101)))):
            component = resources[node.get("id")]
            model_file = component.get(f"{{{PREFIX}}}path").lstrip("/")
            model = ET.fromstring(old.read(model_file))
            mesh = Mesh.Mesh(str(folder/f"{name}.stl"))
            points,faces = mesh.Topology
            c = mesh.BoundBox.Center
            tr = (x+c.x,y+c.y,c.z)
            component.set("transform","1 0 0 0 1 0 0 0 1 "+" ".join(map(str,tr)))
            model_mesh = model.find(".//{*}mesh")
            model_mesh.clear()
            vertices = ET.SubElement(model_mesh,f"{{{CORE}}}vertices")
            for point in points:
                ET.SubElement(vertices,f"{{{CORE}}}vertex",{k:format(norm,".10g") for k,norm in zip("xyz",point-c)})
            triangles = ET.SubElement(model_mesh,f"{{{CORE}}}triangles")
            for face in faces:
                ET.SubElement(triangles,f"{{{CORE}}}triangle",{f"v{i}":str(n) for i,n in enumerate(face,1)})
            replacements[model_file] = xml_bytes(model)
            part = node.find("part")
            for parent,values in (
                (node,{"name":name,"sparse_infill_density":f"{density}%","sparse_infill_pattern":pattern}),
                (part,{"name":name,"source_file":f"{name}.stl",
                       "matrix":f"1 0 0 {tr[0]} 0 1 0 {tr[1]} 0 0 1 {tr[2]} 0 0 0 1",
                       **{f"source_offset_{k}":str(n) for k,n in zip("xyz",c)}}),
            ):
                for key,value in values.items():
                    parent.find(f"metadata[@key='{key}']").set("value",value)
            node.find("metadata[@face_count]").set("face_count",str(len(faces)))
            part.find("mesh_stat").set("face_count",str(len(faces)))
            if index == 1:
                support = node.find("metadata[@key='enable_support']")
                if support is None:
                    support = ET.SubElement(node,"metadata",{"key":"enable_support"})
                support.set("value","0")
        settings.find("plate/metadata[@key='plater_name']").set("value",plate_name)
        config = json.loads(old.read(SETTINGS_PATH))
        config.update(overrides)
        replacements.update({"3D/3dmodel.model":xml_bytes(project_tree),
                             "Metadata/model_settings.config":xml_bytes(settings),
                             SETTINGS_PATH:json.dumps(config,indent=2).encode("utf-8")})
        for member in old.infolist():
            output.writestr(member,replacements[member.filename] if member.filename in replacements
                            else old.read(member.filename))
    register_overrides(path,overrides)


def write_mesh(shape, path):
    MeshPart.meshFromShape(Shape=shape,LinearDeflection=.035,AngularDeflection=.095,Relative=False).write(str(path))
    body = Mesh.Mesh(str(path))
    assert body.isSolid() and body.CountFacets>0, path
    return body


def exports():
    for folder in (OUTPUT,STEP,STL):
        folder.mkdir(parents=True,exist_ok=True)
    cavities = {}
    neutral = {}
    doc = App.openDocument(str(ASSEMBLY))
    try:
        for name,key in ((HOUSING,PARTS[HOUSING][0]),(SLIDE,PARTS[SLIDE][0]),
                         ("NFC Structural Housing","StructuralHousing"),("NFC Approved Gravity Slide","GravitySlide")):
            shape = world(doc.getObject(key))
            assert shape.isValid() and len(shape.Solids)==1, name
            step = STEP/f"{name}.step"
            shape.exportStep(str(step))
            opened = Part.read(str(step))
            assert opened.isValid() and len(opened.Solids)==1 and abs(opened.Volume-shape.Volume)<.01, step
            if name in PARTS:
                angle = PARTS[name][1]
                if angle:
                    shape.rotate(V(),V(1,0,0),angle)
                bb = shape.BoundBox
                shape.translate(V(-bb.XMin,-bb.YMin,-bb.ZMin))
                stl = OUTPUT/f"{name}.stl"
                mesh = write_mesh(shape,stl)
                assert abs(mesh.BoundBox.ZMin)<.01
                cavities[name] = {"stl_sha256":sha(stl),"triangles":mesh.CountFacets,
                                  "xyz_mm":fmt([bb.XLength,bb.YLength,bb.ZLength])}
                neutral[name] = {"station_step_sha256":sha(step)}
            else:
                stl = STL/f"{name}.stl"
                write_mesh(shape,stl)
                neutral[name] = {"station_step_sha256":sha(step),"station_stl_sha256":sha(stl)}
    finally:
        App.closeDocument(doc.Name)
    return cavities,neutral


def stage():
    geometry,neutral = exports()
    machine = inherited("machine",PLAN["printer"])
    printable,_ = bed_extents(machine)
    overrides = process_overrides({"layer":.16,"walls":4,"infill":25,"brim":7,"auto_support":True})
    overrides.update(curr_bed_type=PLATE,print_sequence="by layer")
    overrides.update(initial_layer_print_height="0.2",brim_object_gap="0.1",outer_wall_speed=["45"],
                     support_on_build_plate_only="1")
    STAGED.mkdir(parents=True,exist_ok=True)
    project = STAGED/f"{COMBINED}.3mf"
    draft_project(project,overrides)
    overrides["outer_wall_speed"] = "45"
    checks = inspect(project,tuple(PARTS),geometry,overrides,printable,False,PARTS)
    data = {"cad_sha256":sha(ASSEMBLY),"printer":PLAN["printer"],"slicer_plate":PLATE,
            "physical_plate":"BIQU Frostbite","bed_initial_and_run_C":[60,60],
            "nozzle_initial_and_run_C":[245,245],"common_process":overrides,
            "meshes":geometry,"neutral_exports":neutral,**checks}
    (STAGED/"geometry.json").write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
    print(f"STAGED {project}",flush=True)


def extrusion_regions(path, model_box):
    """Count labeled extrusion segments in the upright housing's working regions."""
    with ZipFile(path) as data:
        gcode = data.read("Metadata/plate_1.gcode").decode("utf-8",errors="replace")
    x0,y0,_,x1,y1,height = model_box
    x = y = z = None
    role = ""
    in_layers = False
    cross,straight,entry,other = Counter(),Counter(),Counter(),Counter()
    paths = {"bottom_cross_rail":cross,"straight_retaining_lips":straight,
             "tapered_entry":entry,"elsewhere_on_housing":other}
    for row in gcode.splitlines():
        if row.startswith("; Z_HEIGHT:"):
            z = float(row.rsplit(":",1)[1])
            in_layers = True
        elif row.startswith("; FEATURE:"):
            role = row.split(":",1)[1].strip()
        if row.startswith("; EXECUTABLE_BLOCK_END"):
            break
        command = row.split(";",1)[0].strip()
        if not in_layers or not re.match(r"^G(?:0|1|2|3) ",command):
            continue
        args = {axis:float(value) for axis,value in re.findall(r"([XYE])(-?(?:\d+(?:\.\d+)?|\.\d+))",command)}
        nx,ny = args.get("X",x),args.get("Y",y)
        if None not in (x,y,nx,ny) and args.get("E",0)>0 and (nx,ny)!=(x,y):
            mx,my = (nx+x)/2,(ny+y)/2
            if x0<=mx<=x1 and y0<=my<=y1:
                side = min(mx-x0,x1-mx) < 5.1 and my-y0 < 2.1
                if my-y0<2.1 and z<=2.30:
                    cross[role]+=1
                elif side and 3.2<=z<=height-3.25:
                    straight[role]+=1
                elif side and z>height-3.25:
                    entry[role]+=1
                else:
                    other[role]+=1
        x,y = nx,ny
    assert sum(cross.values())>0 and sum(straight.values())>200 and sum(entry.values())>0, paths
    return {name:dict(sorted(counter.items())) for name,counter in paths.items()}


def collect():
    manifest = json.loads((STAGED/"geometry.json").read_text(encoding="utf-8"))
    assert sha(ASSEMBLY) == manifest["cad_sha256"] == json.loads(REPORT.read_text())["assembly_sha256"]
    machine = inherited("machine",PLAN["printer"])
    printable,_ = bed_extents(machine)
    draft = STAGED/f"{COMBINED}-desktop.3mf"
    register_overrides(draft,manifest["common_process"])
    slice_file = STAGED/f"{COMBINED}.gcode.3mf"
    args = (tuple(PARTS),manifest["meshes"],manifest["common_process"],printable)
    assert inspect(draft,*args,False,PARTS)["model_boxes_mm"] == manifest["model_boxes_mm"]
    proof = inspect(slice_file,*args,True,PARTS)
    for name,box in manifest["model_boxes_mm"].items():
        footprint = proof["first_layer_footprints_with_brim_mm"][name]
        assert max(abs(a-b) for a,b in zip(footprint,(box[0],box[1],box[3],box[4])))<7.4
    regions = extrusion_regions(slice_file,manifest["model_boxes_mm"][HOUSING])
    for zone in ("bottom_cross_rail","straight_retaining_lips"):
        assert not any(regions[zone].get(role,0) for role in
                       ("Bridge","Floating vertical shell","Support","Support interface")), regions
    saved = OUTPUT/f"{COMBINED}.3mf"
    saved.write_bytes(draft.read_bytes())
    manifest.update(proof,project_sha256=sha(saved),test_slice_sha256=sha(slice_file),extrusion_regions=regions)
    RESULT.write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
    print(f"PASS actual Bambu Studio slice: {proof['estimated_grams']} g, {proof['estimated_seconds']} s")
    verify()


def verify():
    manifest = json.loads(RESULT.read_text(encoding="utf-8"))
    assert sha(ASSEMBLY) == manifest["cad_sha256"]
    assert sha(OUTPUT/f"{COMBINED}.3mf") == manifest["project_sha256"]
    for name,row in manifest["meshes"].items():
        assert sha(OUTPUT/f"{name}.stl") == row["stl_sha256"], name
    for name,row in manifest["neutral_exports"].items():
        assert sha(STEP/f"{name}.step") == row["station_step_sha256"], name
        if "station_stl_sha256" in row:
            assert sha(STL/f"{name}.stl") == row["station_stl_sha256"], name
    print("PASS editable X2D project, oriented coupon STLs and validated STEP/STL geometry exports")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("step",choices=("stage","collect","verify"))
    {"stage":stage,"collect":collect,"verify":verify}[cli.parse_args().step]()
