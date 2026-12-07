"""Validate Revision 4 and package the two full-size X2D parts."""
import argparse
import json
from math import hypot
from zipfile import ZipFile

import FreeCAD as App
import Part

from build_nfc_rev4 import (
    ASSEMBLY, BASE, BASE_SHA, CHAMFER_SUM, NECK_X, PORT_FRONT, PORT_HEIGHT,
    PORT_WIDTH, ROOT, SLIDE_TIP_Y, V, world,
)
from prepare_nfc_full import OUTPUT as PRIOR_OUTPUT, PLATE as PRIOR_PLATE, RESULT as PRIOR_REPORT
from prepare_nfc_gravity import inspect, register_overrides
from prepare_nfc_structural import assemble_project, write_mesh
from prepare_phase8 import PLAN, bed_extents, fmt, inherited, sha
from validate_nfc_gravity import close, gap

OUT=ROOT/"prototypes/phase8/03-nfc-full-rev4"
STEP=ROOT/"exports/STEP/Phase 8 NFC Revision 4"
WORK=ROOT/"prototypes/phase8/.studio-work/nfc-full-rev4-final-fit"
REPORT=ROOT/"manufacturing/phase8/nfc-full-rev4-validation.json"
PLATE="03-00-nfc-full-rev4-x2d"
PARTS={"03-01-nfc-full-rev4-housing":("Rev4Housing",90,25,"gyroid"),
       "03-02-nfc-full-rev4-slide":("Rev4Slide",-90,25,"cubic")}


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
    front = fixed.BoundBox.YMin
    port_y = front + PORT_FRONT
    # Count connected openings across the central bottom wall below the cavity floor.
    section = Part.makeBox(16, fixed.BoundBox.YLength-0.4, 1, V(-8,front+0.2,53))
    openings = section.cut(fixed).Solids
    assert len(openings) == 1
    clear = openings[0].BoundBox
    close(clear.XLength, PORT_WIDTH)
    close(clear.YMin, port_y)
    close(clear.YMax, port_y+PORT_HEIGHT+2)
    rectangle = Part.makeBox(PORT_WIDTH, PORT_HEIGHT, 10, V(-PORT_WIDTH/2,port_y,51))
    gap(rectangle, fixed)
    # Swept volume from seated connector to fully below the housing, on its installed axis.
    sweep_z = fixed.BoundBox.ZMin-plug.BoundBox.ZLength-0.1
    swept = Part.makeBox(plug.BoundBox.XLength,plug.BoundBox.YLength,
                         plug.BoundBox.ZMax-sweep_z,
                         V(plug.BoundBox.XMin,plug.BoundBox.YMin,sweep_z))
    gap(swept,fixed)
    boot_clearance = gap(swept,slide)
    close(boot_clearance,.70)
    # The existing case chute carries the wires. The wide boot is fed through
    # the detached housing before mounting it to the case.
    wire_path = Part.makeBox(8.0,3.2,22,V(-4,196.5,40))
    for part in (fixed,case,slide):
        gap(wire_path,part)
    assert case.common(swept).Volume > 0
    screw_heads = []
    mounting = {}
    for suffix, (expected_x, expected_z) in (
        ("UpperRight", (-13.75, 101.40)), ("LowerLeft", (12.75, 72.90))
    ):
        pilot = g("Rev4Pilot"+suffix).BoundBox
        post = g("Rev4Post"+suffix).BoundBox
        center = post.Center
        for actual,expected in ((center.x,expected_x),(center.z,expected_z),
                                (post.YMax,194.6),(post.XLength,7),
                                (pilot.YMin,190.8),(pilot.XLength,2.4),
                                (pilot.Center.x,center.x),(pilot.Center.z,center.z)):
            close(actual,expected)
        mounting[suffix] = fmt([center.x,post.YMax,center.z])
        head = Part.makeCylinder(3.0,2.0,V(center.x,pcb.BoundBox.YMax,center.z),V(0,1,0))
        screw_heads.append(head)
        gap(head,fixed)
    screw_clearance = min(gap(head,slide) for head in screw_heads)
    for lift in (0,.1,.5,*range(1,61)):
        shifted=slide.translated(V(0,0,lift))
        for part in (fixed,case,pcb,components,plug,*screw_heads):
            gap(shifted,part)
    assert slide.BoundBox.ZMin+60>fixed.BoundBox.ZMax
    for shift in (V(0,-.65,0),V(0,.90,0),V(0,0,-.10)):
        assert fixed.common(slide.translated(shift)).Volume>.5,shift
    # The rear PCB can be withdrawn along +Y with the cover removed.
    for step in (1,3,5,8,12,20,30):
        gap(pcb.translated(V(0,step,0)),fixed)
    y_shift = slide.BoundBox.YMin-SLIDE_TIP_Y
    clearances = {}
    # Probe the working portion near the neck, past the main cavity relief.
    taper_y = CHAMFER_SUM-NECK_X-0.10
    for label,(x,y) in {
        "neck_per_side": (NECK_X,25),
        "chamfer_normal": (CHAMFER_SUM-taper_y,taper_y),
    }.items():
        for sign in (-1,1):
            point = Part.Vertex(V(sign*x,y+y_shift,82))
            close(point.distToShape(slide)[0],0)
            measured = point.distToShape(fixed)[0]
            close(measured,.20)
        clearances[label] = round(measured,3)
    for actual,expected in zip((fixed.BoundBox.XLength,fixed.BoundBox.YLength,
                               fixed.BoundBox.ZLength,slide.BoundBox.YMax-front),
                               (58.00,19.40,66.044,21.60)):
        close(actual,expected)
    data={"prior_cad_sha256":BASE_SHA,"rev4_cad_sha256":sha(ASSEMBLY),
          "housing_station_xyz_mm":fmt([fixed.BoundBox.XLength,fixed.BoundBox.YLength,fixed.BoundBox.ZLength]),
          "seated_depth_with_flange_mm":round(slide.BoundBox.YMax-fixed.BoundBox.YMin,2),
          "nominal_spool_clearance_mm":spools,"rear_cover_lift_verified_mm":60,
          "bottom_wiring_openings":len(openings),
          "pcb_mount_station_xyz_mm":mounting,
          "pcb_mount_diagonal_mm":round(hypot(26.5,28.5),2),
          "slide_clearances_mm":clearances,
          "connector_rectangle_mm":[PORT_WIDTH,PORT_HEIGHT],"upper_corner_chamfer_mm":2,
          "provisional_boot_to_slide_clearance_mm":round(boot_clearance,2),
          "provisional_screw_head_to_slide_clearance_mm":round(screw_clearance,2),
          "modeled_case_wire_corridor_mm":[8,3.2],
          "boot_passes_housing":True,"boot_passes_existing_case_chute":False,
          "estimated_antenna_to_tag_before_recess_mm":7.0,
          "physical_status":"Prior full-size print approved for housing, print quality and connector passage. Revised rail feel, lower PCB hole and NFC testing pending."}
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
