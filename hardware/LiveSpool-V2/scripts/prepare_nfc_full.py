"""Prepare the approved full-size NFC pair and verify its desktop slice."""
import argparse
import json
from zipfile import ZipFile

import FreeCAD as App

from build_nfc_gravity import coupon_sections
from build_nfc_structural import ASSEMBLY, ROOT, sha, world
from build_packaging import V
from prepare_nfc_gravity import SETTINGS_PATH, inspect, register_overrides
from prepare_nfc_structural import (COMBINED as PRIOR_PLATE, OUTPUT as PRIOR_OUTPUT, RESULT as PRIOR_REPORT,
                                    assemble_project, write_mesh)
from prepare_phase8 import PLAN, bed_extents, fmt, inherited
from validate_nfc_gravity import same_solid
from validate_nfc_structural import REPORT as CAD_REPORT

OUTPUT = ROOT / "prototypes/phase8/03-nfc-full-rev3"
WORK = ROOT / "prototypes/phase8/.studio-work/nfc-full-rev3"
RESULT = ROOT / "manufacturing/phase8/nfc-full-rev3-plate.json"
PLATE = "03-00-nfc-full-rev3-x2d"
PARTS = {"03-01-nfc-full-rev3-housing":("StructuralHousing",0,25,"gyroid"),
         "03-02-nfc-full-rev3-slide":("GravitySlide",90,95,"cubic")}
SEPARATION = ("support_top_z_distance","support_bottom_z_distance","support_object_xy_distance",
              "support_object_first_layer_gap","support_interface_spacing","support_bottom_interface_spacing",
              "support_interface_top_layers","support_interface_bottom_layers")


def stage():
    original = json.loads(PRIOR_REPORT.read_text(encoding="utf-8"))
    assert sha(ASSEMBLY) == original["cad_sha256"] == json.loads(CAD_REPORT.read_text())["assembly_sha256"]
    template = PRIOR_OUTPUT/f"{PRIOR_PLATE}.3mf"
    assert sha(template)==original["project_sha256"]
    with ZipFile(template) as project:
        baseline=json.loads(project.read(SETTINGS_PATH))
    overrides = {**original["common_process"], **{key:baseline[key] for key in SEPARATION}}
    overrides.update(brim_object_gap="0",enable_prime_tower="0",support_style="default")
    OUTPUT.mkdir(parents=True,exist_ok=True)
    WORK.mkdir(parents=True,exist_ok=True)
    geometry = {}
    doc=App.openDocument(str(ASSEMBLY))
    try:
        doc.recompute(None,True)
        assert not [o.Name for o in doc.Objects if {"Invalid","Error"} & set(o.State)]
        for (name,(key,angle,_,_)),coupon in zip(PARTS.items(),("StructuralCouponHousing","StructuralCouponSlide")):
            shape=world(doc.getObject(key))
            assert shape.isValid() and len(shape.Solids)==1
            same_solid(coupon_sections(shape),world(doc.getObject(coupon)))
            if angle:
                shape.rotate(V(),V(1,0,0),angle)
            bb=shape.BoundBox
            shape.translate(V(-bb.XMin,-bb.YMin,-bb.ZMin))
            path=OUTPUT/f"{name}.stl"
            mesh=write_mesh(shape,path)
            assert abs(mesh.BoundBox.ZMin)<.01
            geometry[name]={"stl_sha256":sha(path),"triangles":mesh.CountFacets,
                            "xyz_mm":fmt([bb.XLength,bb.YLength,bb.ZLength])}
    finally:
        App.closeDocument(doc.Name)
    scan=WORK/f"{PLATE}.3mf"
    assemble_project(scan,{**overrides,"outer_wall_speed":["45"]},template,OUTPUT,PARTS,PLATE)
    bed,_=bed_extents(inherited("machine",PLAN["printer"]))
    inspect(scan,tuple(PARTS),geometry,overrides,bed,False,PARTS)
    data={"cad_sha256":sha(ASSEMBLY),"coupon_project_sha256":sha(template),
          "coupon_sections_match":True,"common_process":overrides,"meshes":geometry}
    (WORK/"geometry.json").write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
    print(scan)


def collect():
    data=json.loads((WORK/"geometry.json").read_text(encoding="utf-8"))
    assert sha(ASSEMBLY)==data["cad_sha256"]
    editable=WORK/f"{PLATE}-desktop.3mf"
    sliced=WORK/f"{PLATE}.gcode.3mf"
    settings=data["common_process"]
    register_overrides(editable,settings)
    bed,_=bed_extents(inherited("machine",PLAN["printer"]))
    args=(tuple(PARTS),data["meshes"],settings,bed)
    data.update(inspect(editable,*args,False,PARTS),**inspect(sliced,*args,True,PARTS))
    with ZipFile(editable) as project:
        from xml.etree import ElementTree as ET
        config=ET.fromstring(project.read("Metadata/model_settings.config"))
        slide=next(node for node in config.findall("object") if node.find("metadata[@key='name']").get("value").endswith("-slide"))
        assert slide.find("metadata[@key='enable_support']").get("value")=="0"
    with ZipFile(sliced) as project:
        assert "; FEATURE: Prime tower" not in project.read("Metadata/plate_1.gcode").decode("utf-8")
    for name,entry in data["meshes"].items():
        assert sha(OUTPUT/f"{name}.stl")==entry["stl_sha256"]
    final=OUTPUT/f"{PLATE}.3mf"
    final.write_bytes(editable.read_bytes())
    data.update(project_sha256=sha(final),sliced_sha256=sha(sliced))
    RESULT.write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
    print(f"PASS: {data['estimated_seconds']} sec / {data['estimated_grams']} g")


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("step",choices=("stage","collect"))
    {"stage":stage,"collect":collect}[cli.parse_args().step]()
