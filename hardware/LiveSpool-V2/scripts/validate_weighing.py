"""Verify Phase 4 physical-model pairs, motion sweeps, old shell, print fit and exports."""
from hashlib import sha256
from itertools import combinations
import json
from math import cos, sin, tan, radians, isclose
from pathlib import Path
import FreeCAD as App
import Mesh
import MeshPart
import Part

from build_weighing import ASSEMBLY, PHASE3, ROOT, V, world
from validate_enclosure import protected_source_checks
from validate_packaging import measure
from verify_printer_fit import profile, rectangular_bounds, margins

STATUS = ROOT / "validation/phase4-results.json"
BRACES = tuple(f"Bridge{k}" for k in ("RD","RU","LD","LU"))
NEW = ("WeighingShell","StationaryFrame","MovingCradle")
PHYSICAL = (*NEW, "MeasuredBar","MeasuredPi","MeasuredGlass","MeasuredFrame","Floor","NFCBoard",
            "NFCPlug","NFCSkin","NFCRear","ADC","GPIOBoard","GPIOTerminals","GPIORibbonPort","GPIOStandoff1",
            "GPIOStandoff2","Foot1","Foot2","Foot3","Foot4","MaximumSpool","MinimumSpool",*BRACES,
            "StopHeadL","StopHeadR","StopShaftL","StopShaftR",*(f"StopHex{k}{i}" for k in "LR" for i in (1,2)),
            *(f"BarCap{i}" for i in range(1,5)),*(f"FrameCap{k}{i}" for k in "LR" for i in (1,2)),
            *(f"FrameNut{k}{i}" for k in "LR" for i in (1,2)))
WIRES = ("Ribbon70","Ribbon75","Power70","Power75","RibbonRoute","PowerRoute","LoadWire","NFCWireRun","ADCGPIO")
SERVICE = (*tuple(f"BarTool{i}" for i in range(1,5)),*tuple(f"FrameDriver{k}{i}" for k in "LR" for i in (1,2)),
           "DriverGPIO","DriverADC")
CHECKED = (*PHYSICAL, *WIRES, *SERVICE, "WeighingAir","GPIOClearance","InterboardAir","MidChannel")
TOL = .02


def assert_close(result, expected, tolerance=.01):
    if not isclose(result,expected,abs_tol=tolerance):
        raise AssertionError(f"{result} differs from {expected}")


def volume_clear(table, first, second):
    result=measure(table[first],table[second])
    if result["overlap_mm3"]>TOL:
        raise AssertionError(f"Unexpected overlap {first}/{second}: {result}")
    return result


def solid_map(doc):
    results={}
    for k in CHECKED:
        obj=doc.getObject(k)
        if not obj:
            raise RuntimeError(f"Missing {k}")
        shape=world(obj)
        if shape.isNull() or not shape.isValid() or len(shape.Solids)!=1:
            raise RuntimeError(f"Expected a valid single solid: {k}")
        results[k]=shape
    return results


def geometry(doc,shapes):
    lb=shapes["MeasuredBar"].BoundBox
    for a,b in [(lb.XLength,12.69),(lb.YLength,75.30),(lb.ZLength,12.69),
                (shapes["MovingCradle"].BoundBox.XLength,150),
                (shapes["MaximumSpool"].BoundBox.ZMin,40.5),
                (shapes["Ribbon70"].Solids[0].Volume,shapes["Ribbon70"].Volume)]:
        assert_close(a,b)
    for i,dist in enumerate((5,15,60.3,70.3),1):
        tool=world(doc.getObject(f"BarBore{i}"))
        assert_close(tool.BoundBox.Center.y-lb.YMin,dist)
    for k,depth in (("Ribbon70",70),("Ribbon75",75),("Power70",70),("Power75",75)):
        assert_close(doc.getObject(k).Shape.BoundBox.ZMax,depth)
    mask=world(doc.MaskPlateR).BoundBox
    lip=world(doc.GreenOverlapR).BoundBox
    lap=lip.XMax-mask.XMin
    floor_gap=lip.ZMin-mask.ZMax
    assert_close(lap,2)
    assert_close(floor_gap,3)
    return {"large_bottom_z":40.5,"small_bottom_z":shapes["MinimumSpool"].BoundBox.ZMin,
            "tag_z":88.50,"bar_height_z":lb.ZMin,"mask_lap_x":lap,"mask_vertical_gap":floor_gap,
            "full_usable_span_small_spool":doc.Layout.get("usableCradle").Value}


def model_checks(doc,shapes):
    relevant_pairs=[(a,b) for a,b in combinations(PHYSICAL,2) if not ({a,b}=={"MaximumSpool","MinimumSpool"})]
    for a,b in relevant_pairs:
        aa,bb=shapes[a].BoundBox,shapes[b].BoundBox
        intersects=all(getattr(aa,k+"Max")>getattr(bb,k+"Min") and getattr(bb,k+"Max")>getattr(aa,k+"Min")
                       for k in "XYZ")
        if intersects:
            volume_clear(shapes,a,b)
    critical={}
    for a,b in [*(("MovingCradle",k) for k in (*WIRES,"WeighingShell","StationaryFrame","MeasuredPi",
                "StopHeadL","StopHeadR","BarCap3","BarCap4")),*(("StationaryFrame",k) for k in (*WIRES,
                "GPIOClearance","Floor","WeighingShell","MeasuredBar","WeighingAir")),
                ("NFCSkin","MaximumSpool"),("NFCSkin","MinimumSpool"),("Floor","StopShaftL"),
                ("BarCap3","MinimumSpool"),("BarCap4","MinimumSpool"),("InterboardAir","RibbonRoute"),
                ("WeighingShell","NFCWireRun"),("WeighingShell","PowerRoute"),("WeighingShell","GPIOClearance"),
                ("ADCGPIO","PowerRoute"),("ADCGPIO","RibbonRoute")]:
        critical[f"{a} / {b}"]=volume_clear(shapes,a,b)
    for a,b in (("RibbonRoute","Ribbon70"),("PowerRoute","Power70"),("LoadWire","MeasuredBar")):
        critical[f"{a} / {b}"]=measure(shapes[a],shapes[b])
    # Driver tips join bores and hardware heads only. Bottom cover is off.
    for k in SERVICE:
        for target in ("StationaryFrame","WeighingShell","MovingCradle"):
            critical[f"{k} / {target}"]=volume_clear(shapes,k,target)
    for a,b in (("StationaryFrame","WeighingShell"),("StationaryFrame","MeasuredBar"),("MovingCradle","MeasuredBar"),
                ("MovingCradle","MaximumSpool"),("MovingCradle","MinimumSpool")):
        assert_close(critical.get(f"{a} / {b}",measure(shapes[a],shapes[b]))["mm"],0)
    approved=world(doc.MainEnclosure)
    installed=shapes["WeighingShell"]
    assert_close(approved.cut(installed).Volume,0,.04)
    for property in ("XMin","XMax","YMin","YMax","ZMin","ZMax"):
        assert_close(getattr(approved.BoundBox,property),getattr(installed.BoundBox,property))
    return len(relevant_pairs),critical


def test_spools(shapes):
    tests={}
    # A small lateral load riding a slope lifts geometrically by tan(20°)*dx.
    # Use bound cases tested within the combined guides and short axial gate.
    for k,dx,travel in (("MaximumSpool",2,1),("MinimumSpool",5,38.5)):
        for x,y in ((0,0),(dx,0),(-dx,0),(0,-travel),(dx,-travel),(-dx,-travel)):
            spool=shapes[k].copy()
            spool.translate(V(x,y,abs(x)*tan(radians(20))))
            targets=("WeighingShell","MeasuredPi","MeasuredGlass","NFCSkin","MovingCradle")
            result={target:measure(spool,shapes[target]) for target in targets}
            for target,m in result.items():
                assert_close(m["overlap_mm3"],0,TOL)
            assert_close(result["MovingCradle"]["mm"],0)
            tests[f"{k} X={x:+} Y={y:+}"]=result
    for k,offs in (("MaximumSpool",(0,-4)),("MaximumSpool",(4,0))):
        t=shapes[k].copy()
        t.translate(V(offs[0],offs[1],abs(offs[0])*tan(radians(20))))
        # This virtual overlap means the moving keeper obstructs the maneuver.
        stop=measure(t,shapes["MovingCradle"])
        if stop["overlap_mm3"]<=.1:
            raise AssertionError(f"Guide did not intercept {offs}: {stop}")
        tests[f"{k} keeper interception at X={offs[0]:+} Y={offs[1]:+}"]=stop
    return tests


def travel(shapes):
    output={}
    targets=("WeighingShell","StationaryFrame","MeasuredPi","StopHeadL","StopHeadR","LoadWire","RibbonRoute","Ribbon70")
    # Deliberate geometric load cases only. Actual bar travel must be measured.
    rotated=[(-.35,.35,-.4,.35,.35),(.35,.35,-.4,.35,-.35),
             (-.35,-.35,-.4,-.35,.35),(.35,-.35,-.4,-.35,-.35)]
    for i,(x,y,z,rx,ry) in enumerate(rotated,1):
        cradle=shapes["MovingCradle"].copy()
        cradle.rotate(V(0,174.8,29.19),V(1,0,0),rx)
        cradle.rotate(V(0,174.8,29.19),V(0,1,0),ry)
        cradle.translate(V(x,y,z))
        shifted=shapes.copy()
        shifted["MovingCradle"]=cradle
        output[f"loaded tilt sample {i}"]={k:volume_clear(shifted,"MovingCradle",k) for k in targets}
        for s in ("MaximumSpool","MinimumSpool"):
            item=shapes[s].copy()
            item.rotate(V(0,174.8,29.19),V(1,0,0),rx)
            item.rotate(V(0,174.8,29.19),V(0,1,0),ry)
            item.translate(V(x,y,z))
            shifted[s]=item
            output[f"{s} loaded tilt sample {i}"]={k:volume_clear(shifted,s,k)
                                                    for k in ("WeighingShell","NFCSkin","MeasuredPi","MeasuredGlass")}
    # Gauge omitted in this rigid dummy test: only the sequence of contacts is checked.
    for z in (1.0,2.2):
        cradle=shapes["MovingCradle"].copy()
        cradle.translate(V(0,0,-z))
        shifted=shapes.copy()
        shifted["MovingCradle"]=cradle
        output[f"rigid dummy down {z} mm"]={k:volume_clear(shifted,"MovingCradle",k) for k in targets}
    for name in ("StopHeadL","StopHeadR"):
        assert_close(output["rigid dummy down 2.2 mm"][name]["mm"],0)
    return output


def screen_release(shapes):
    records={}
    for part in ("MeasuredGlass","MeasuredFrame","MeasuredPi"):
        for target in ("WeighingShell","StationaryFrame","MovingCradle"):
            gaps=[]
            for k in range(10):
                item=shapes[part].copy()
                item.translate(V(0,-k*5*sin(radians(35)),k*5*cos(radians(35))))
                m=measure(item,shapes[target])
                assert_close(m["overlap_mm3"],0,TOL)
                gaps.append(m["mm"])
            records[f"{part} / {target}"]=min(gaps)
    return records


def beam_proxy(shape):
    """Measure section I_y and estimate a simply supported transverse frame."""
    inertia=[]
    root=89.5
    dx=3.0
    x=-88.5
    integral=0
    assert_close(central_volume_moment(Part.makeBox(1,2,3)),4.5)
    while x<=88.5:
        section=shape.common(Part.makeBox(.25,30,29,V(x-.125,99.5,3.5)))
        iy=central_volume_moment(section)/.25
        if iy<=0:
            raise ValueError(f"Beam section missing at X={x}")
        inertia.append((x,iy))
        unit=(root-abs(x))/2
        integral+=unit*unit/iy*dx
        x+=dx
    return {"weakest_sample_I_y_mm4": min(v for _,v in inertia),
            "apparent_midspan_deflection_mm_at_49N": {str(E):49*integral/E for E in (1000,1600,2200)},
            "limits":"Sensitivity only. Simplified supports, linear modulus assumptions, no joint compliance, layer split, creep, torsion or strength credit."}


def central_volume_moment(shape):
    # Integrate the Z moment of signed tetrahedra between the surface mesh and
    # the origin. Short X slices reduce the volume moment to a section I_y.
    vertices, triangles=shape.tessellate(.12)
    volume=first=second=0.0
    origin=shape.BoundBox.Center
    for i,j,k in triangles:
        a,b,c=(vertices[v]-origin for v in (i,j,k))
        v=a.dot(b.cross(c))/6
        volume+=v
        first+=v*(a.z+b.z+c.z)/4
        second+=v*(a.z*a.z+b.z*b.z+c.z*c.z+a.z*b.z+a.z*c.z+b.z*c.z)/10
    assert_close(abs(volume),shape.Volume,max(.07,shape.Volume*.025))
    return abs(second-first*first/volume)


def parameter_trial(doc):
    params={"seatSlope":"19 deg","usableCradle":"76 mm","cellPitch":"10.15 mm","stopTrial":"1.8 mm","maskZ":"44.9 mm"}
    sheet=doc.Layout
    before={k:sheet.getContents(sheet.getCellFromAlias(k)) for k in params}
    for k,v in params.items():
        sheet.set(sheet.getCellFromAlias(k),v)
    doc.recompute(None,True)
    for key in (*NEW,"MeasuredBar"):
        form=world(doc.getObject(key))
        assert form.isValid() and len(form.Solids)==1,key
    assert_close(world(doc.MovingCradle).distToShape(world(doc.StopHeadL))[0],1.8)
    for key,val in before.items():
        sheet.set(sheet.getCellFromAlias(key),val)
    doc.recompute(None,True)
    return params


def export(shapes):
    manifest={}
    profiles=Path("C:/Program Files/Bambu Studio/resources/profiles/BBL/machine")
    cfg=profile(profiles,"Bambu Lab X2D")
    plate=rectangular_bounds(cfg["extruder_printable_area"][0].split(","))
    aux_plate=rectangular_bounds(cfg["extruder_printable_area"][1].split(","))
    if cfg.get("bed_exclude_area"):
        raise ValueError("Unexpected new stock X2D exclusions")
    for key,shape_id in (("MainEnclosure","WeighingShell"),("StationaryFrame","StationaryFrame"),("MovingCradle","MovingCradle")):
        src=shapes[shape_id]
        name="Phase 4 - "+key
        step=ROOT/"exports/STEP"/(name+".step")
        stl=ROOT/"exports/STL"/(name+".stl")
        src.exportStep(str(step))
        MeshPart.meshFromShape(Shape=src,LinearDeflection=.07,AngularDeflection=.15,Relative=False).write(str(stl))
        back=Part.read(str(step))
        triangulated=Mesh.Mesh(str(stl))
        assert back.isValid() and len(back.Solids)==1 and triangulated.isSolid(),name
        assert_close(back.Volume,src.Volume,.2)
        foot=src.BoundBox
        size=[round(i,3) for i in (foot.XLength,foot.YLength,foot.ZLength)]
        for k in ("XLength","YLength","ZLength"):
            assert_close(getattr(triangulated.BoundBox,k),getattr(foot,k),.08)
        a,b,d=size
        x,y=(128,128)
        pad10=(x-a/2-10,y-b/2-10,x+a/2+10,y+b/2+10)
        edges=margins(pad10,plate)
        aux_center=(aux_plate[0]+aux_plate[2])/2
        aux_edges=margins((aux_center-a/2-10,y-b/2-10,aux_center+a/2+10,y+b/2+10),aux_plate)
        assert min(edges)>0 and d<260 and min(aux_edges)>0 and d<256,name
        manifest[key]={"model_xyz_mm":size,"brim_xy_mm":[a+20,b+20],
                       "left_X2D_plate_edge_gap_mm":min(edges),
                       "aux_X2D_plate_edge_gap_mm_without_tower":min(aux_edges),"stl_facets":triangulated.CountFacets}
    return manifest


def run():
    assert sha256(PHASE3.read_bytes()).hexdigest()=="4759c618fcde4d2f1812833834253b7f413f1a92843426f50cdcc9f38cf343c6"
    doc=App.openDocument(str(ASSEMBLY))
    doc.recompute(None,True)
    for o in doc.Objects:
        if any(s in o.State for s in ("Invalid","Error")):
            raise RuntimeError((o.Name,o.State))
    shapes=solid_map(doc)
    details=geometry(doc,shapes)
    pairs,clearances=model_checks(doc,shapes)
    moves=test_spools(shapes)
    motion=travel(shapes)
    release=screen_release(shapes)
    beam=beam_proxy(shapes["StationaryFrame"])
    edited=parameter_trial(doc)
    exports=export(shapes)
    STATUS.write_text(json.dumps({"datums_mm":details,"physical_pairs":pairs,"critical_pairs":clearances,
        "spool_cases":moves,"motion_checks":motion,"display_release_45mm":release,"linear_beam_sensitivity":beam,
        "edit_test":edited,"X2D_exports":exports,"protected_reference_checks":protected_source_checks()},
        indent=2)+"\n",encoding="utf-8")
    App.closeDocument(doc.Name)
    print(f"PASS: {pairs} physical pairs, {len(clearances)} clearance pairs, {len(moves)} spool positions, "
          f"{len(motion)} motion cases, display release, parameter edits and {len(exports)} verified X2D export pairs.")


if __name__=="__main__":
    run()
