"""Validate Revision 4 and package the two full-size X2D parts."""
import argparse
import json
from zipfile import ZipFile

import FreeCAD as App
import Part

from build_nfc_rev4 import ASSEMBLY, BASE, BASE_SHA, ROOT, V, world
from prepare_nfc_full import OUTPUT as PRIOR_OUTPUT, PLATE as PRIOR_PLATE, RESULT as PRIOR_REPORT
from prepare_nfc_gravity import inspect, register_overrides
from prepare_nfc_structural import assemble_project, write_mesh
from prepare_phase8 import PLAN, bed_extents, fmt, inherited, sha
from validate_nfc_gravity import close, gap

OUT=ROOT/"prototypes/phase8/03-nfc-full-rev4"
STEP=ROOT/"exports/STEP/Phase 8 NFC Revision 4"
WORK=ROOT/"prototypes/phase8/.studio-work/nfc-full-rev4"
REPORT=ROOT/"manufacturing/phase8/nfc-full-rev4-validation.json"
PLATE="03-00-nfc-full-rev4-x2d"
PARTS={"03-01-nfc-full-rev4-housing":("Rev4Housing",90,25,"gyroid"),
       "03-02-nfc-full-rev4-slide":("Rev4Slide",-90,95,"cubic")}


def validate(doc):
    def g(name):
        return world(doc.getObject(name))
    fixed,slide,case,cradle=g("Rev4Housing"),g("Rev4Slide"),g("ExteriorCase"),g("ExteriorCradle")
    for shape in (fixed,slide):
        assert shape.isValid() and len(shape.Solids)==1
        gap(shape,case)
        gap(shape,cradle)
    pcb,components,plug=g("Rev4PCB"),g("Rev4RearComponents"),g("Rev4Connector")
    for part in (pcb,components,plug):
        gap(part,fixed)
        gap(part,slide)
    spools={}
    for key in ("MaximumSpool","MinimumSpool"):
        spool=g(key)
        dist=min(gap(spool,shape) for shape in (fixed,slide))
        close(dist,1.5)
        spools[key]=round(dist,3)
    # Full rectangular passage behind the case. The chamfers sit above this rectangle.
    throat=Part.makeBox(12.4,8,8,V(-6.2,203.65,47))
    boot=Part.makeBox(11,7.05,12,V(-5.5,204.1,49))
    for shape in (throat,boot):
        gap(shape,fixed)
        gap(shape,case)
        gap(shape,slide)
    for lift in (0,.1,.5,*range(1,61)):
        shifted=slide.translated(V(0,0,lift))
        for part in (fixed,case,pcb,components,plug):
            gap(shifted,part)
    assert slide.BoundBox.ZMin+60>fixed.BoundBox.ZMax
    for shift in (V(0,-.65,0),V(0,.90,0),V(0,0,-.10)):
        assert fixed.common(slide.translated(shift)).Volume>.5,shift
    # The rear PCB can be withdrawn along +Y with the cover removed.
    for step in (1,3,5,8,12,20,30):
        gap(pcb.translated(V(0,step,0)),fixed)
    for key in ("Rev4PilotUpperRight","Rev4PilotLowerLeft"):
        close(g(key).BoundBox.YMin,190.8)
    data={"prior_cad_sha256":BASE_SHA,"rev4_cad_sha256":sha(ASSEMBLY),
          "housing_station_xyz_mm":fmt([fixed.BoundBox.XLength,fixed.BoundBox.YLength,fixed.BoundBox.ZLength]),
          "seated_depth_with_flange_mm":round(slide.BoundBox.YMax-fixed.BoundBox.YMin,2),
          "nominal_spool_clearance_mm":spools,"rear_cover_lift_verified_mm":60,
          "connector_rectangle_mm":[12.4,8.0],"upper_corner_chamfer_mm":2,
          "estimated_antenna_to_tag_before_recess_mm":7.0,
          "physical_status":"Full-size Revision 4 fit, cable routing and NFC test pending"}
    return data


def stage():
    assert sha(BASE)==BASE_SHA
    prior=json.loads(PRIOR_REPORT.read_text(encoding="utf-8"))
    template=PRIOR_OUTPUT/f"{PRIOR_PLATE}.3mf"
    assert sha(template)==prior["project_sha256"]
    settings={**prior["common_process"],"support_on_build_plate_only":"0"}
    for directory in (OUT,WORK,STEP):
        directory.mkdir(parents=True,exist_ok=True)
    doc=App.openDocument(str(ASSEMBLY))
    geometry={}
    try:
        doc.recompute(None,True)
        assert not [o.Name for o in doc.Objects if {"Invalid","Error"}&set(o.State)]
        data=validate(doc)
        for name,(obj,angle,_,_) in PARTS.items():
            shape=world(doc.getObject(obj))
            step=STEP/f"{name}.step"
            shape.exportStep(str(step))
            back=Part.read(str(step))
            assert back.isValid() and len(back.Solids)==1
            close(back.Volume,shape.Volume,.02)
            shape.rotate(V(),V(1,0,0),angle)
            bb=shape.BoundBox
            shape.translate(V(-bb.XMin,-bb.YMin,-bb.ZMin))
            target=OUT/f"{name}.stl"
            mesh=write_mesh(shape,target)
            geometry[name]={"stl_sha256":sha(target),"step_sha256":sha(step),
                            "triangles":mesh.CountFacets,"xyz_mm":fmt([bb.XLength,bb.YLength,bb.ZLength])}
    finally:
        App.closeDocument(doc.Name)
    project=WORK/f"{PLATE}.3mf"
    assemble_project(project,{**settings,"outer_wall_speed":["45"]},template,OUT,PARTS,PLATE)
    bed,_=bed_extents(inherited("machine",PLAN["printer"]))
    placement=inspect(project,tuple(PARTS),geometry,settings,bed,False,PARTS)
    data.update(common_process=settings,meshes=geometry,**placement)
    (WORK/"cad.json").write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
    print(project)


def collect():
    data=json.loads((WORK/"cad.json").read_text(encoding="utf-8"))
    assert sha(ASSEMBLY)==data["rev4_cad_sha256"]
    editable=WORK/f"{PLATE}-desktop.3mf"
    sliced=WORK/f"{PLATE}.gcode.3mf"
    settings=data["common_process"]
    register_overrides(editable,settings)
    bed,_=bed_extents(inherited("machine",PLAN["printer"]))
    args=(tuple(PARTS),data["meshes"],settings,bed)
    assert inspect(editable,*args,False,PARTS)["model_boxes_mm"]==data["model_boxes_mm"]
    data.update(inspect(sliced,*args,True,PARTS))
    with ZipFile(sliced) as package:
        assert b"; FEATURE: Prime tower" not in package.read("Metadata/plate_1.gcode")
    out=OUT/f"{PLATE}.3mf"
    out.write_bytes(editable.read_bytes())
    data.update(project_sha256=sha(out),toolpath_sha256=sha(sliced))
    REPORT.write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
    print(f"PASS actual slice, {data['estimated_seconds']} sec, {data['estimated_grams']} g")


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("step",choices=("stage","collect"))
    {"stage":stage,"collect":collect}[cli.parse_args().step]()
