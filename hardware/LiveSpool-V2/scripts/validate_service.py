"""Validate the Phase 6 assembly and export print-oriented X2D prototypes."""
import json
from hashlib import file_digest
from itertools import combinations
from math import cos, hypot, pi, radians, sin
from pathlib import Path

import FreeCAD as App
import Mesh
import MeshPart
import Part

from build_service import ASSEMBLY, PHASE5, ROOT, V, world
from validate_packaging import equivalent, measure
from validate_nfc import dimensions
from verify_printer_fit import margins, profile, rectangular_bounds

P5_HASH = "6238eaeb8774a301f19c2b815fabfa911f0dc3096deb763b585186f571bf3a3f"
OUT = ROOT / "validation/service-results.json"
EXPORTS = {
    "ServiceShell": ("Stationary Case", 10, 0),
    "BottomServiceCover": ("Bottom Service Cover", 10, 0),
    "GPIOMount": ("GPIO Carrier", 5, 0),
    "ADCMount": ("NAU7802 Carrier", 5, 0),
    "ADCEndLatch": ("NAU7802 Latch", 5, 0),
    "PowerUpperJaw": ("Power Upper Jaw", 5, 180),
    "PowerLowerJaw": ("Power Lower Jaw", 5, 0),
    "PowerPortLiner": ("Power Port Liner", 5, -90),
}
PHYSICAL = ("ServiceShell", "BottomServiceCover", "GPIOMount", "ADCMount", "ADCEndLatch", "PowerUpperJaw",
    "PowerLowerJaw", "PowerPortLiner", "MovingCradle", "StationaryFrame", "MeasuredBar", "MeasuredPi",
    "MeasuredGlass", "MeasuredFrame", "NFCSlidingCover", "NFCFixedHousing",
    "P6GPIOPCB", "P6GPIOStandoff1", "P6GPIOStandoff2", "P6GPIOTerminals", "P6GPIORibbonHeader",
    "P6ADCPCB", "P6ADCTerminal", "P6ADCQTL", "P6ADCQTR", "P6ADCSolder", "P6FootFL", "P6FootFR", "P6FootRL",
    "P6FootRR", "BridgeLU", "BridgeLD", "BridgeRU", "BridgeRD")
CABLES = ("P6PowerRoute", "P6LoadWire", "P6ADCLogic", "P6RibbonTail", "USBRoute", "HDMIRoute", "PN532Harness",
          "PN532Drop", "P6RibbonRoute")
HARDWARE_TOOLS = ("P6GPIODriver1", "P6GPIODriver2", "P6ADCDriver1", "P6ADCDriver2", "P6ADCTermDriver",
                  "P6ADCLatchTool", "P6PowerDriver1", "P6PowerDriver2", "DriverGPIO", "NFCMountDriver1", "NFCMountDriver2",
                  *(f"FrameDriver{s}{i}" for s in "LR" for i in (1,2)),
                  *(f"Driver{s}{i}" for s in ("LU","LD","RU","RD") for i in (1,2)),
                  "BarTool1","BarTool2")
TOL = .02


def scalar(doc, alias):
    return getattr(doc.Layout, alias).Value


def geom(doc, name):
    obj = doc.getObject(name)
    assert obj and not any(s in obj.State for s in ("Invalid","Error")), name
    return world(obj)


def valid(shape, name):
    assert shape.isValid() and len(shape.Solids) == 1, name
    return shape


def check_overlap(a, b, pair):
    if a.BoundBox.intersect(b.BoundBox):
        common = a.common(b).Volume
        assert common < TOL, (pair, round(common,4))


def ensure_clear(a, b, pair):
    check_overlap(a,b,pair)
    return a.distToShape(b)[0]


def bbox_distance(a, b):
    return hypot(max(a.XMin-b.XMax,b.XMin-a.XMax,0),
                 max(a.YMin-b.YMax,b.YMin-a.YMax,0),
                 max(a.ZMin-b.ZMax,b.ZMin-a.ZMax,0))


def minimum(a, targets, name):
    bound = a.BoundBox
    ranked = sorted((bbox_distance(bound,b.BoundBox),k,b) for k,b in targets.items())
    best = float("inf")
    for lower_bound,key,b in ranked:
        if lower_bound > best:
            break
        best = min(best,ensure_clear(a,b,f"{name} / {key}"))
    return round(best,3)

def shape_map(doc, keys):
    return {k: geom(doc,k) for k in keys}


def baseline(doc, shapes):
    saved = App.openDocument(str(PHASE5))
    preserve = ("NFCShell","MeasuredPi","MeasuredGlass","MeasuredFrame","Ribbon70","Ribbon75","Power70","Power75",
                "StationaryFrame","MovingCradle","StopHeadL","StopHeadR","MeasuredBar","BridgeLU","BridgeLD",
                "BridgeRU","BridgeRD","NFCFixedHousing","NFCSlidingCover","PN532PCB","PN532Connector",
                "PN532Drop","PN532Harness","MaximumSpool","MinimumSpool")
    for key in preserve:
        former, current = geom(saved,key), geom(doc,key)
        equivalent(former.cut(current).Volume,0,TOL)
        equivalent(current.cut(former).Volume,0,TOL)
    App.closeDocument(saved.Name)
    shell, original = shapes["ServiceShell"], geom(doc,"NFCShell")
    plus, minus = shell.cut(original), original.cut(shell)
    assert plus.cut(geom(doc,"OuterPlan")).Volume < TOL
    if minus.Volume > TOL:
        assert minus.cut(geom(doc,"P6CaseBores")).Volume < TOL
    envelope = [*dimensions(shell)[:2], round(shapes["NFCFixedHousing"].BoundBox.ZMax,3)]
    assert envelope == [197,203.6,113.6]
    reserve = dimensions(geom(doc,"GPIOClearance"))
    assert reserve == [35,70,35]
    board = dimensions(shapes["P6GPIOPCB"])
    assert board == [17.5,63,1.6]
    standoffs = [shapes[k].BoundBox.Center for k in ("P6GPIOStandoff1","P6GPIOStandoff2")]
    equivalent((standoffs[0]-standoffs[1]).Length,58)
    assert dimensions(geom(doc,"P6GPIOWired")) == [29.27,63,26.33]
    return {"protected_solids": list(preserve), "housing_envelope_mm": envelope, "added_case_mm3": round(plus.Volume,3),
            "local_clearance_material_removed_mm3": round(minus.Volume,3), "gpio_board_world_xyz_mm": board,
            "gpio_reserved_world_xyz_mm": reserve}


def clashes(doc, shapes):
    tested = 0
    allowed = {
        # The nominal two jaws each preload the actual jacket by a tenth of a millimeter radially.
        frozenset(("PowerUpperJaw","P6PowerCable")), frozenset(("PowerLowerJaw","P6PowerCable")),
    }
    for a,b in combinations(PHYSICAL,2):
        check_overlap(shapes[a],shapes[b],f"{a}/{b}")
        tested += 1
    wires = shape_map(doc, (*CABLES,"P6PowerCable"))
    reports = {}
    for key,a in wires.items():
        for b in PHYSICAL:
            pair = frozenset((key,b))
            if pair not in allowed:
                # Hub-end reservations terminate in their socket bodies. Legs remain clear of other hardware.
                if (key,b) in (("P6RibbonRoute","P6GPIORibbonHeader"),("USBRoute","MeasuredPi"),("HDMIRoute","MeasuredPi"),
                               ("USBRoute","MeasuredFrame"),("HDMIRoute","MeasuredFrame")):
                    continue
                check_overlap(a,shapes[b],f"{key}/{b}")
                if b in ("ServiceShell","BottomServiceCover","MovingCradle","StationaryFrame","GPIOMount","ADCMount"):
                    reports[f"{key}/{b}"] = round(a.distToShape(shapes[b])[0],3)
                tested += 1
    for aa,bb in (("P6PowerRoute","P6ADCLogic"),("P6PowerRoute","P6RibbonRoute"),("P6LoadWire","P6ADCLogic"),
                  ("P6ADCLogic","P6RibbonRoute"),("P6ADCLogic","P6RibbonTail"),("P6LoadWire","PN532Harness")):
        reports[aa+"/"+bb] = round(ensure_clear(wires[aa],wires[bb],f"{aa}/{bb}"),3)
    return {"full_screen_pairs": tested, "selected_clearances_mm": reports,
            "intentional_jacket_compression_mm_on_diameter": round(scalar(doc,"p6PowerJacket")-scalar(doc,"p6Grip"),3)}


def access(doc, shapes):
    shared = {k:shapes[k] for k in ("ServiceShell","StationaryFrame","MovingCradle","GPIOMount","ADCMount","ADCEndLatch",
                                   "PowerUpperJaw","PowerLowerJaw","NFCFixedHousing")}
    result = {}
    for key in HARDWARE_TOOLS:
        a = geom(doc,key)
        result[key] = minimum(a,shared,key)
    for side, x in (("L",-19),("R",19)):
        wrench = Part.makeCylinder(5.75,35.25,V(x,174.5,-30))
        choices = {k:shared[k] for k in ("ServiceShell","StationaryFrame","GPIOMount","ADCMount")}
        result[f"StopAdjust{side}"] = minimum(wrench,choices,"lower overload jam nut approach")
    screw_tools = {}
    for i in range(1,5):
        s = geom(doc,f"P6CoverDriver{i}")
        screw_tools[str(i)] = minimum(s,{k:shapes[k] for k in ("ServiceShell","P6FootFL","P6FootFR","P6FootRL","P6FootRR")},
                                      f"cover screw {i}")
        screw = geom(doc,f"P6CoverHead{i}")
        ensure_clear(screw,shapes["BottomServiceCover"],f"cover head {i}")
        nut = geom(doc,f"P6Nut{i}")
        ensure_clear(nut,shapes["ServiceShell"],f"captive hex nut {i}")
    strengths = {
        "cover_screw_thread_beyond_nut_mm": round(scalar(doc,"p6CapSeat")+8-(scalar(doc,"p6NutZ")+.12+3.2),3),
        "cover_head_recession_mm": round(scalar(doc,"p6CapSeat")-4,3),
        "gpio_standoff_screw_insertion_mm": 6-(scalar(doc,"p6GPIOPlateT")-1),
        "gpio_case_screw_insertion_mm": 8-scalar(doc,"p6GPIOPlateT"),
        "adc_case_screw_insertion_mm": 8-3.15,
        "power_screw_insertion_mm": 16-9.3,
    }
    assert all(v > 0 for v in strengths.values())
    return {"tool_min_mm_cover_off": result,"closure_tool_gaps_mm": screw_tools,"screw_stack": strengths}


def slide(doc, shapes):
    paths = {}
    groups = {
        "cover": ("BottomServiceCover","P6FootFL","P6FootFR","P6FootRL","P6FootRR"),
        "GPIO": ("GPIOMount","P6GPIOPCB","P6GPIOStandoff1","P6GPIOStandoff2","P6GPIOTerminals","P6GPIORibbonHeader"),
        "ADC": ("ADCMount","ADCEndLatch","P6ADCPCB","P6ADCTerminal","P6ADCQTL","P6ADCQTR","P6ADCSolder"),
        "power jaws": ("PowerUpperJaw","PowerLowerJaw"),
    }
    for label,list_keys in groups.items():
        shared = {k:shapes[k] for k in ("ServiceShell","StationaryFrame","MovingCradle","MeasuredPi","GPIOMount",
                                       "ADCMount","ADCEndLatch","PowerPortLiner") if k not in list_keys}
        row = {}
        for distance in (0,.25,1,2,5,10,15,25,40):
            shift = V(0,0,-distance)
            row[str(distance)] = min(minimum(shapes[k].translated(shift),shared,k) for k in list_keys)
        paths[label] = row
    # Withdraw the plug after the two jaws and the base are removed. Hold the sleeve in its register.
    plug = geom(doc,"P6PowerPlug")
    paths["rigid plug through liner"] = {
        str(d): minimum(plug.translated(V(0,-d,0)),{k:shapes[k] for k in ("ServiceShell","PowerPortLiner","StationaryFrame")}, "power plug")
        for d in range(0,40)
    }
    # The PCB slides out of its edge channels with the cassette on a bench after removing the end latch.
    rail = {"ADCMount":shapes["ADCMount"]}
    paths["ADC edge release on bench"] = {
        str(d): min(minimum(shapes[k].translated(V(d,0,0)),rail,k) for k in ("P6ADCPCB","P6ADCTerminal","P6ADCQTL","P6ADCQTR","P6ADCSolder"))
        for d in (0,1,3,8,16,28,36)
    }
    removal = {}
    screen = ("MeasuredGlass","MeasuredFrame","MeasuredPi",*(f"MeasuredPost{i}" for i in range(1,5)))
    obligations = {k:shapes[k] for k in ("ServiceShell","StationaryFrame","MovingCradle","GPIOMount","ADCMount","NFCFixedHousing")}
    for key in screen:
        a = geom(doc,key)
        values = []
        for d in range(0,46,5):
            move = V(0,-d*sin(radians(35)), d*cos(radians(35)))
            values.append(minimum(a.translated(move),obligations,key))
        removal[key] = min(values)
    return {"service_sweeps_mm": paths, "display_removal_45mm_after_bridge_release": removal}


def thermal_and_plate(doc, shapes):
    cooling = ("InterboardAir","CoolerTransfer")
    targets = (*EXPORTS,"P6PowerRoute","P6LoadWire","P6ADCLogic","P6RibbonTail","PN532Harness")
    corridor = {k:minimum(geom(doc,k),shape_map(doc,targets),k) for k in cooling}
    hits = {}
    for p in ("P6FullPlateLow","P6FullPlateRaised"):
        row = {}
        for k in ("MeasuredPi","CoolerTransfer","InterboardAir","P6PowerRoute","USBRoute","HDMIRoute","MovingCradle",
                  "GPIOMount","ADCMount","DriverLU1","DriverRU1"):
            item,other=geom(doc,p),geom(doc,k)
            volume = item.common(other).Volume if item.BoundBox.intersect(other.BoundBox) else 0
            if volume>.01:
                row[k]=round(volume,3)
        assert row,p
        hits[p]=row
    size,length = scalar(doc,"p6VentW"),scalar(doc,"p6VentL")
    openings = []
    for x0 in (-48,18):
        for i in range(7):
            x = x0+i*scalar(doc,"p6VentPitch")
            pin = Part.makeCylinder(size/2-.16,scalar(doc,"p6CoverT")+9,
                             V(x,scalar(doc,"p6VentY"),-4.5))
            openings.append(minimum(pin,{k:shapes[k] for k in ("BottomServiceCover","ServiceShell","MeasuredPi",
                                     "StationaryFrame","GPIOMount","ADCMount")},"open vent"))
    return {"measured_open_probe_count":len(openings),"smallest_probe_wall_gap_mm":min(openings),
            "open_area_per_bank_mm2":round(7*(size*(length-size)+pi*(size/2)**2),3),
            "cooler_reservation_min_mm":corridor,"rejected_full_width_trials_overlap_mm3":hits}


def isolation_and_support(doc, shapes):
    added = {k:shapes[k] for k in (*EXPORTS,"NFCFixedHousing","NFCSlidingCover")}
    for k in CABLES:
        added[k]=geom(doc,k)
    pivot = V(0,168,26.5)
    dynamic = {}
    for name in ("MovingCradle","MaximumSpool","MinimumSpool"):
        src = geom(doc,name)
        static = {k:a for k,a in added.items()}
        dynamic[name] = {"nominal":minimum(src,static,name)}
        for tilt in (-.35,.35):
            for offset in (-2,2):
                moved = src.copy()
                moved.rotate(pivot,V(1,0,0),tilt)
                moved.translate(V(offset if name!="MovingCradle" else offset*.15, .25, -.35))
                dynamic[name][f"{tilt}:{offset}"] = minimum(moved,static,name)
    gap = scalar(doc,"stopTrial")
    dummy = shapes["MovingCradle"].translated(V(0,0,-gap))
    for k in ("StopHeadL","StopHeadR"):
        equivalent(dummy.distToShape(geom(doc,k))[0],0,TOL)
    dummy_gap = minimum(dummy,added,"dummy at both stops")
    contacts = {}
    for i in range(1,5):
        post=geom(doc,f"P6FootSeat{i}")
        deck=geom(doc,f"P6FootBridge{i}")
        equivalent(ensure_clear(post,deck,f"foot seat{i}"),0,TOL)
        a,b=post.BoundBox,deck.BoundBox
        contacts[str(i)]=round((min(a.XMax,b.XMax)-max(a.XMin,b.XMin))*(min(a.YMax,b.YMax)-max(a.YMin,b.YMin)),3)
    feet = {k:shapes[k].BoundBox for k in ("P6FootFL","P6FootFR","P6FootRL","P6FootRR")}
    desk = min(x.ZMin for x in feet.values())
    equivalent(desk,scalar(doc,"p6PadPocket")-scalar(doc,"p6FeetH"))
    cg = {}
    for name,spool_mass in (("MaximumSpool",1.20),("MinimumSpool",.8)):
        # Illustrative input masses for a comparative static overturning sensitivity.
        unit_mass,unit_y = 1.5,97
        center = (unit_mass*unit_y+spool_mass*geom(doc,name).BoundBox.Center.y)/(unit_mass+spool_mass)
        rear_arm,front_arm = scalar(doc,"footRearY")-center, center-scalar(doc,"footFrontY")
        lever = 97-desk
        critical = (unit_mass+spool_mass)*9.81*rear_arm/lever
        assert min(rear_arm,front_arm)>0 and critical>10
        cg[name]={"assumed_spool_kg":spool_mass,"assembly_y_mm":round(center,3),"rear_lever_mm":round(rear_arm,3),
                  "rear_tip_horizontal_force_N":round(critical,3),"front_lever_mm":round(front_arm,3)}
    return {"motion_min_by_setting_mm":dynamic,"dummy_clearance_at_both_stops_mm":dummy_gap,
            "nominal_foot_compression_contacts_mm2":contacts,"nominal_floor_clearance_mm":round(-desk,3),
            "illustrative_1.5kg_station_10N_input_at_Z97":cg}


def trial(doc):
    trial = {"p6CoverT":"3.75 mm","p6Seam":"0.28 mm","p6VentW":"3.3 mm","p6VentL":"17.8 mm",
        "p6ScrewRL":"164 mm","p6NutAF":"7.28 mm","p6GPIOPitch":"58.15 mm","p6GPIOStandoff":"10.15 mm",
        "p6ADCL":"25.45 mm","p6ADCPlay":"0.37 mm","p6PadPocket":"0.20 mm","p6Grip":"4.65 mm",
        "p6RibbonW":"50.5 mm"}
    sheet = doc.Layout
    cells = {k:sheet.getCellFromAlias(k) for k in trial}
    old = {k:sheet.getContents(cell) for k,cell in cells.items()}
    for k, val in trial.items():
        sheet.set(cells[k],val)
    doc.recompute(None,True)
    for key in (*EXPORTS,"P6ADCPCB","P6GPIOPCB","P6RibbonTail"):
        valid(geom(doc,key),key)
    assert "Invalid" not in sheet.State,sheet.getStatusString()
    equivalent(geom(doc,"P6GPIOStandoff2").BoundBox.Center.y-geom(doc,"P6GPIOStandoff1").BoundBox.Center.y,58.15)
    equivalent(geom(doc,"P6ADCPCB").BoundBox.XLength,25.45)
    equivalent(geom(doc,"BottomServiceCover").BoundBox.XLength,190.44)
    for k, val in old.items():
        sheet.set(cells[k],val)
    doc.recompute(None,True)
    return trial


def fabrication(doc):
    folder=Path("C:/Program Files/Bambu Studio/resources/profiles/BBL/machine")
    cfg=profile(folder,"Bambu Lab X2D")
    left,dual=(rectangular_bounds(b.split(",")) for b in cfg["extruder_printable_area"][:2])
    assert not cfg.get("bed_exclude_area")
    parts={}
    for name,(label,brim,angle) in EXPORTS.items():
        src=geom(doc,name)
        mesh_source=src.copy()
        if angle:
            mesh_source.rotate(V(),V(1,0,0),angle)
        bb=mesh_source.BoundBox
        mesh_source.translate(V(-bb.XMin,-bb.YMin,-bb.ZMin))
        files=[ROOT/f"exports/{folder}/Phase 6 - {label}.{format}"
               for folder,format in (("STEP","step"),("STL","stl"))]
        for p in files:
            p.parent.mkdir(parents=True,exist_ok=True)
        src.exportStep(str(files[0]))
        MeshPart.meshFromShape(Shape=mesh_source,LinearDeflection=.045,AngularDeflection=.12,Relative=False).write(str(files[1]))
        back=valid(Part.read(str(files[0])),name)
        equivalent(back.Volume,src.Volume,.25)
        mesh=Mesh.Mesh(str(files[1]))
        assert mesh.isSolid(),name
        for axis in "XYZ":
            equivalent(getattr(mesh.BoundBox,axis+"Length"),getattr(mesh_source.BoundBox,axis+"Length"),.07)
        w,l,h=dimensions(mesh_source)
        plate_gaps=[]
        for plate,height in ((left,260),(dual,256)):
            cx,cy=(plate[0]+plate[2])/2,(plate[1]+plate[3])/2
            brim_edges=(cx-w/2-brim,cy-l/2-brim,cx+w/2+brim,cy+l/2+brim)
            gap=min(margins(brim_edges,plate))
            assert gap>0 and h<height,name
            plate_gaps.append(round(gap,3))
        parts[name]={"model_and_print_size_mm":[dimensions(src),[w,l,h]],"brim_mm":brim,
                     "brim_footprint_mm":[round(w+2*brim,3),round(l+2*brim,3)],"min_left_and_dual_gap_mm":plate_gaps}
    return {"plate_left_bounds_mm":left,"plate_dual_bounds_mm":dual,"parts":parts}


def run():
    with PHASE5.open("rb") as f:
        assert file_digest(f,"sha256").hexdigest()==P5_HASH
    doc=App.openDocument(str(ASSEMBLY))
    doc.recompute(None,True)
    for obj in doc.Objects:
        assert not any(key in obj.State for key in ("Invalid","Error")),(obj.Name,obj.getStatusString())
    full=shape_map(doc,PHYSICAL)
    for key in EXPORTS:
        valid(full[key],key)
    checks = (
        ("baseline",baseline), ("interference",clashes), ("access",access), ("removal",slide),
        ("cooling_and_plate",thermal_and_plate), ("isolation_and_foot_support",isolation_and_support),
    )
    modules = {}
    for key,check in checks:
        modules[key] = check(doc,full)
        print(f"PASS {key}",flush=True)
    modules["parameter_trial"] = trial(doc)
    print("PASS parameter_trial",flush=True)
    modules["X2D_and_exports"] = fabrication(doc)
    OUT.write_text(json.dumps(modules,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    App.closeDocument(doc.Name)
    print(f"PASS: {OUT}")


if __name__ == "__main__":
    run()
