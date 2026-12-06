"""Native Phase 4 weighing geometry built on the approved Phase 3 assembly."""
from pathlib import Path
import FreeCAD as App
import Part
import Sketcher
from build_enclosure import ASSEMBLY as PHASE3, ROOT, V, bore, corner_round, rear_xyz, remove_tree, shape_op
from build_packaging import GREEN, NAVY, HARDWARE, AMBER, WIRE, SERVICE, box, group, new, place, world, clear_path

ASSEMBLY = ROOT / "cad/assemblies/Live Spool V2 - Phase 4 Weighing.FCStd"
GRAPHITE = (0.12, 0.16, 0.18)
MATTE_GREEN = (0.20, 0.60, 0.30)
STEEL = (0.71, 0.74, 0.76)
CENTER_PLANE = App.Rotation(V(1,0,0),V(0,0,1),V(0,-1,0),"ZXY")


def design_parameters(sheet):
    path = ROOT / "hardware/measurements/phase4-weighing-parameters.psv"
    row = 95
    sheet.set(f"A{row}", "PHASE 4 WEIGHING")
    sheet.setBackground(f"A{row}:C{row}", (0.76,0.88,0.76))
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if not line or line.startswith("#"):
            continue
        row += 1
        key,val,info = line.split("|")
        sheet.set(f"A{row}",key)
        sheet.set(f"B{row}",val)
        sheet.setAlias(f"B{row}",key)
        sheet.set(f"C{row}",info)


def fusion(doc, parent, key, label, shapes):
    result=shape_op(doc,parent,"Part::MultiFuse",key,label,shapes)
    result.Refine=True
    return result


def cut(doc,parent,key,label,base,tools):
    result=shape_op(doc,parent,"Part::Cut",key,label,base,tools)
    result.Refine=True
    return result


def role(obj, color):
    obj.StudyColor=color
    if obj.ViewObject:
        obj.ViewObject.ShapeColor=color


def cross_section(doc, tree, key, stations, y_end, run):
    """Extrude a constrained XZ polygon forward from its world Y datum."""
    s=doc.addObject("Sketcher::SketchObject",key+"Sketch")
    tree.addObject(s)
    # Offset the sketch origin so all driving dimensions stay positive.
    place(s,(-135,y_end,-15),CENTER_PLANE)
    points=[V(x+135,z+15,0) for x,z,_,_ in stations]
    count=len(points)
    for i in range(count):
        s.addGeometry(Part.LineSegment(points[i],points[(i+1)%count]),False)
    for i in range(count):
        s.addConstraint(Sketcher.Constraint("Coincident",i,2,(i+1)%count,1))
    for i,(x,z,ex,ez) in enumerate(stations):
        for axis,val,calc,offset in (("X",x+135,ex,135),("Y",z+15,ez,15)):
            j=s.addConstraint(Sketcher.Constraint("Distance"+axis,i,1,val))
            if calc:
                s.setExpression(f"Constraints[{j}]",f"{offset} mm + ({calc})")
    ext=doc.addObject("Part::Extrusion",key)
    tree.addObject(ext)
    ext.Base=s
    ext.DirMode="Normal"
    if isinstance(run,str):
        ext.setExpression("LengthFwd",run)
    else:
        ext.LengthFwd=run
    ext.Solid=True
    return ext


def mark_stock(doc, tree):
    length=box(doc,tree,"BarStock","Existing 5 kg aluminum load cell",
               ("-Layout.cellW/2","Layout.loadStart","Layout.loadZ"),
               ("Layout.cellW","Layout.cellL","Layout.cellH"),STEEL)
    bores=[]
    for idx in range(4):
        y=cell_center(idx)
        z="Layout.loadZ-1 mm" if idx<2 else "Layout.loadZ+Layout.cellH-Layout.tapProxy"
        bores.append(bore(doc,tree,f"BarBore{idx+1}","Nominal thread envelope",
                          (0,y,z),"Layout.tapOD","Layout.tapProxy+1 mm"))
    return length, fusion(doc,tree,"BarBores","Four nominal bar thread envelopes",bores)


def cell_center(idx):
    return (
        "Layout.loadStart+Layout.cellInset",
        "Layout.loadStart+Layout.cellInset+Layout.cellPitch",
        "Layout.loadStart+Layout.cellL-Layout.cellInset-Layout.cellPitch",
        "Layout.loadStart+Layout.cellL-Layout.cellInset",
    )[idx]


def receiver(doc,tree,side,sign):
    x=f"{sign}*Layout.stopX"
    pad=box(doc,tree,"Receiver"+side,"Fixed overload adjuster receiver",
            (f"({x})-7 mm","Layout.stopY-7 mm","Layout.receiverBase"),(14,14,7.5))
    drill=bore(doc,tree,"ReceiverBore"+side,"Through M4 stop clearance",
               (x,"Layout.stopY","Layout.receiverBase-1 mm"),"Layout.barClear","10 mm")
    pocket=bore(doc,tree,"ReceiverPocket"+side,"Bottom jam nut and wrench clearance",
                (x,"Layout.stopY","Layout.standBase-1 mm"),"11.8 mm","Layout.receiverBase-Layout.standBase+1 mm")
    return pad,drill,pocket


def mount(doc, tree, finished):
    load_support=box(doc,tree,"FixedMachinedPad","Flat fixed-end seat and thickened screw lands",
        (-15,"Layout.loadStart","Layout.standBase"),(30,20,"Layout.loadZ-Layout.standBase"))
    # Deep beam shoulders taper to the central seat. The narrowed neck keeps
    # the bar and service space free.
    sections=[
        (-94.75,6,"-Layout.rootX-5.25 mm","Layout.standBase"),(-7,6,None,"Layout.standBase"),
        (94.75,6,"Layout.rootX+5.25 mm","Layout.standBase"),(94.75,21,"Layout.rootX+5.25 mm","Layout.landingZ"),
        (83,21,None,"Layout.landingZ"),(70,17,None,None),(43,27,None,None),(24,27,None,None),(11,15.5,None,"Layout.loadZ-1 mm"),
        (-11,15.5,None,"Layout.loadZ-1 mm"),(-24,27,None,None),(-43,27,None,None),(-70,17,None,None),(-83,21,None,"Layout.landingZ"),
        (-94.75,21,"-Layout.rootX-5.25 mm","Layout.landingZ"),
    ]
    trans=cross_section(doc,tree,"FrameBeam",sections,"Layout.rootRear+4 mm",13.5)
    keel=box(doc,tree,"SeatKeel","Low central keel ahead of the gauge span",
             (-12,100,"Layout.standBase"),(24,29,"Layout.loadZ-Layout.standBase-0.8 mm"))
    gusset=[(-42,4.1,None,"Layout.standBase"),(42,4.1,None,"Layout.standBase"),
            (42,22,None,None),(22,22,None,None),(11,15.4,None,"Layout.loadZ-1.1 mm"),
            (-11,15.4,None,"Layout.loadZ-1.1 mm"),(-22,22,None,None),(-42,22,None,None)]
    aft=cross_section(doc,tree,"AftFrameFlange",gusset,"Layout.loadStart+19 mm",13)
    stock=[load_support,trans,keel,aft]
    cutters=[]
    ledges=[]
    root_tools=[]
    stop_mounts=group(doc,"Stops","Overload adjusters | backed-off service example")
    for side,sign in (("L",-1),("R",1)):
        root=f"({sign})*Layout.rootX"
        ledge=box(doc,tree,"Landing"+side,"Integral stationary case landing | inside side wall",
                  (f"{root}-7.5 mm","Layout.rootFront-5 mm","Layout.landingZ"),(15,18,6))
        ledges.append(ledge)
        for i,y in enumerate(("Layout.rootFront","Layout.rootRear"),1):
            k=f"{side}{i}"
            holes=bore(doc,tree,"SideBore"+k,"Side landing and fixed frame through hole",
                       (root,y,"Layout.standBase-1 mm"),"Layout.barClear","Layout.landingZ-Layout.standBase+8 mm")
            root_tools.append(holes)
            cutters.append(holes)
            cutters.append(bore(doc,tree,"FixedHead"+k,"Frame underside head entry",
                                (root,y,"Layout.standBase-1 mm"),"Layout.headPocket",
                                "Layout.landingZ-Layout.standBase+1 mm-7 mm"))
        x=f"({sign})*Layout.stopX"
        rail=box(doc,tree,"Rail"+side,"Stationary longitudinal rib for the overload receiver",
                (f"{x}-5 mm","Layout.rootRear-1 mm","Layout.standBase"),
                (10,"Layout.stopY-Layout.rootRear+7 mm",8.5))
        stock.append(rail)
        pad,drill,pocket=receiver(doc,tree,side,sign)
        stock.append(pad)
        cutters.extend((drill,pocket))
        h=bore(doc,stop_mounts,"StopHead"+side,"M4 × 16 adjustable stop head | not set for service",
               (x,"Layout.stopY","Layout.strikeFace-Layout.stopTrial-4 mm"),"7.1 mm","4 mm",STEEL)
        h.addProperty("App::PropertyString","SettingBasis","Overload").SettingBasis="Shown retracted. Determine actual safe gap before enabling."
        bore(doc,stop_mounts,"StopShaft"+side,"M4 adjuster shank",
             (x,"Layout.stopY","Layout.strikeFace-Layout.stopTrial-20 mm"),"4 mm","16 mm",STEEL)
        capture=group(doc,"StopNut"+side,"M4 nut and jam-nut positions",parent=stop_mounts)
        # Hexes have a clearance bore parameter, retaining the screw/tool datum.
        for j,z in enumerate(("Layout.receiverBase-3.2 mm","Layout.receiverBase+7.5 mm"),1):
            nut=doc.addObject("Part::Prism",f"StopNutProxy{side}{j}")
            capture.addObject(nut)
            nut.Polygon=6
            nut.Circumradius=4.04
            nut.Height=3.2
            place(nut,(x,"Layout.stopY",z))
            hole=bore(doc,tree,f"StopNutBore{side}{j}","Nominal M4 nut bore",
                      (x,"Layout.stopY",f"{z}-1 mm"),"4 mm","5.2 mm")
            cut(doc,capture,f"StopHex{side}{j}","M4 jam nut | nominal face dimensions",nut,hole)

    for idx in range(2):
        y=cell_center(idx)
        cutters.append(bore(doc,tree,f"FixedCellClear{idx}","Fixed face M4 passage",
                            (0,y,"Layout.standBase-1 mm"),"Layout.barClear","Layout.loadZ-Layout.standBase+2 mm"))
        cutters.append(bore(doc,tree,f"FixedCellPocket{idx}","Fixed face screw-head and driver well",
                            (0,y,"Layout.standBase-1 mm"),"Layout.headPocket","Layout.loadZ-Layout.standBase-Layout.cellSeatStock+1 mm"))
    # The leading edge of the existing GPIO service volume passes above the
    # aft corner of the right beam. Keep its full rectangular clearance.
    cutters.append(box(doc,tree,"GPIOFrameRelief","Right beam corner relief for GPIO access",
                       (47.5,114,3.5), (36.5,4.5,26)))
    frame=cut(doc,finished,"StationaryFrame","Stationary PETG mount with tapered crossweb and overload arms",
              fusion(doc,tree,"FrameStock","Structural frame and receiver stock",stock),
              fusion(doc,tree,"FrameTooling","M4 and service hole tools",cutters))
    role(frame,GRAPHITE)
    # No external surfaces are replaced. Added shoulders and bores are internal.
    case=doc.MainEnclosure
    case.Label="Approved Phase 3 shell | internal build stock"
    tree.addObject(case)
    case_parts=[case,*ledges]
    for side,sign in (("L",-1),("R",1)):
        x="-Layout.maskHalf-12 mm" if sign<0 else "Layout.maskHalf"
        anchor="-85 mm" if sign<0 else "80 mm"
        case_parts.append(box(doc,tree,"MaskPlate"+side,"Integral lower shadow ledge (non-contact)",
                          (x,"Layout.spoolRear-57 mm","Layout.maskZ-2 mm"),(12,"Layout.lipRun",2)))
        case_parts.append(box(doc,tree,"MaskWeb"+side,"Ledge root fused under retained Phase 3 deck",
                              (anchor,"Layout.spoolRear-57 mm","Layout.maskZ-2 mm"),(5,"Layout.lipRun",8)))
    complete=cut(doc,finished,"WeighingShell","Approved outer shell with integral internal scale ledges",
                 fusion(doc,tree,"CaseWithShoulders","Case + interior load ledges and shadow masks",case_parts),
                 fusion(doc,tree,"ShellM4Tool","Scale frame case clamp bores and local GPIO relief",[
                     *root_tools, box(doc,tree,"GPIOLedgeRelief","Pocket outside the GPIO reserve",
                                      (81.5,114,19),(2.5,6,9))]))
    role(complete,GRAPHITE)
    return frame,complete,stop_mounts


def green_cradle(doc,tree,finished):
    # The flat center is relief around the tool heads. The two continuous ramp
    # faces provide genuine tangent seats for both bounding radii.
    stations=[
        (-62,51,"-Layout.seatHalf","Layout.vTop-Layout.railBed"),
        (-8,33,"-Layout.centerRelief","Layout.seatCenter-Layout.railBed"),
        (8,33,"Layout.centerRelief","Layout.seatCenter-Layout.railBed"),
        (62,51,"Layout.seatHalf","Layout.vTop-Layout.railBed"),
        (62,57,"Layout.seatHalf","Layout.vTop"),
        (8,37,"Layout.centerRelief","Layout.seatCenter"),
        (-8,37,"-Layout.centerRelief","Layout.seatCenter"),
        (-62,57,"-Layout.seatHalf","Layout.vTop"),
    ]
    cradle_deck=cross_section(doc,tree,"SeatingProfile",stations,"Layout.spoolRear","Layout.usableCradle")
    stock=[cradle_deck]
    tools=[]
    for key,y in (("Front","Layout.trayFront-1.5 mm"),("Rear","Layout.spoolRear")):
        wall=box(doc,tree,key+"LipBlank",f"{key} moving axial keeper",
                 (-16,y,"Layout.seatCenter-Layout.railBed-0.15 mm"),(32,1.5,"Layout.railBed+6.15 mm"))
        wall=corner_round(doc,tree,key+"LipRound",wall,0.65)
        # Small overlap with the floor solely for robust union.
        root=box(doc,tree,key+"LipRoot","Keeper root under contact edge",
                 (-13,"Layout.trayFront-0.3 mm" if key=="Front" else "Layout.spoolRear-0.6 mm",
                  "Layout.seatCenter-Layout.railBed"),(26,0.9,2.2))
        stock.extend((wall,root))
    saddle=box(doc,tree,"MovingSeat","Rear bar moving-face saddle",
               (-12,"Layout.loadStart+Layout.cellL-21 mm","Layout.loadZ+Layout.cellH"),
               (24,21,"Layout.seatCenter-Layout.loadZ-Layout.cellH"))
    stock.append(saddle)
    for idx in (2,3):
        y=cell_center(idx)
        tools.append(bore(doc,tree,f"MovingBolt{idx+1}","Through M4 at rear pair",
                          (0,y,"Layout.loadZ+Layout.cellH-1 mm"),"Layout.barClear","12 mm"))
    strikers=[]
    for side,sign in (("L",-1),("R",1)):
        x="-Layout.lipHalf" if sign<0 else "Layout.seatHalf-3 mm"
        ledge=box(doc,tree,"GreenOverlap"+side,"Moving outer wing over stationary shadow ledge",
                  (x,"Layout.spoolRear-57 mm","Layout.lipZ"),
                  ("Layout.lipHalf-Layout.seatHalf+3 mm","Layout.lipRun",4))
        web=box(doc,tree,"GreenWeb"+side,"Printed wing return at sloping seat",
                 ("-Layout.seatHalf" if sign<0 else "Layout.seatHalf-4 mm",
                    "Layout.spoolRear-57 mm","Layout.lipZ"),
                 (4,"Layout.lipRun","Layout.vTop-Layout.lipZ-1.5 mm"))
        stock.extend((ledge,web))
        stations=[(56,51,None,"Layout.vTop-6 mm"),(62,50,None,"Layout.vTop-7 mm"),
                  (73.5,65,None,None),(74.8,73,None,None),(74.8,78,None,None),
                  (69.5,78,None,None),(68.0,74,None,None),(62,58,None,None),(56,55,None,"Layout.vTop-1 mm")]
        if sign<0:
            stations=[(-x,z,eqx,eqz) for x,z,eqx,eqz in reversed(stations)]
        gate=cross_section(doc,tree,"SizeGuide"+side,stations,
                           "Layout.spoolRear-Layout.bigAxial-1 mm",4.8)
        stock.append(gate)
        roll=[(59,51,None,"Layout.vTop-6 mm"),(62,51,None,"Layout.vTop-6 mm"),
              (75,63,None,None),(75,68,None,None),(74.5,69.55,None,None),
              (72,69.55,None,None),(64,56,None,None),(59,54,None,"Layout.vTop-2 mm")]
        if sign<0:
            roll=[(-x,z,eqx,eqz) for x,z,eqx,eqz in reversed(roll)]
        stock.append(cross_section(doc,tree,"RollGuide"+side,roll,
                                   "Layout.spoolRear-Layout.bigAxial+9.5 mm",9))
        slot=bore(doc,tree,"MovingHeadWell"+side,"Top tool and screw head clearance",
                  (0,cell_center(2 if sign<0 else 3),"Layout.loadZ+Layout.cellH+Layout.movingScrewWeb"),
                  "Layout.headPocket","8 mm")
        tools.append(slot)
        stopbox=box(doc,tree,"StrikePad"+side,"Moving flat strike face above stationary stop",
                     (f"{sign}*Layout.stopX-5 mm","Layout.stopY-6 mm","Layout.strikeFace"),
                     (10,12,"Layout.seatCenter-Layout.strikeFace+2 mm"))
        stock.append(stopbox)
        strikers.append(stopbox)
    tray=cut(doc,finished,"MovingCradle","Universal removable Bambu-green weighing cradle",
             fusion(doc,tree,"TrayBlank","Continuous ramps, keepers, side returns and strike faces",stock),
             fusion(doc,tree,"TrayTools","Moving pair anchor and tool holes",tools))
    role(tray,MATTE_GREEN)
    return tray,strikers


def route_connections(doc):
    routes=doc.RearRoutes
    # Retain the verified local display/ribbon/AGVEE envelopes. Only the
    # onward harness corridor changes around the new transverse structure.
    for key in ("LoadWire","RibbonRoute","PowerRoute","ADCGPIO"):
        doc.removeObject(key)
    cable_group=doc.UpdatedDisplayWiring
    # The installed depth observations stay 51/70/75 mm. The planar origins
    # from Phase 3 were reservations; separate them to fit the load frame.
    for key in ("Ribbon70","AGVEE70","Local75"):
        doc.removeObject(key)
    clear_path(doc,cable_group,"Ribbon70","Naturally folded ribbon swept corridor | measured 70 mm rear limit",
               [(-10,22,51),(-12,25,57),(-13,26,62),(-13,31,67.5)],2.5)
    for key,label,left,bottom in (("Ribbon","GPIO ribbon folded band",69,82),
                                  ("Power","AGVEE local bend band",112,54)):
        if key=="Power":
            box(doc,cable_group,key+"70",label+" | measured depth, proposed X/Y",
                rear_xyz(f"{left} mm",f"{bottom} mm","Layout.rigidDepth-1 mm"),
                (18,10,"Layout.cabledDepth-Layout.rigidDepth+1 mm"),WIRE,73)
        box(doc,cable_group,key+"75",label+" | 5 mm local allowance",
            rear_xyz(f"{left} mm",f"{bottom} mm","Layout.cabledDepth"),
            (18,10,"Layout.localDepth-Layout.cabledDepth"),WIRE,84)
    clear_path(doc,routes,"LoadWire","Fixed-side load-cell wire, free service bend to left ADC",
        [(0,109,23),(-8,105,25),(-21,109,32),(-41,115,33),(-61,126,25),(-66,130,12)],2.5)
    clear_path(doc,routes,"RibbonRoute","GPIO ribbon over right crown with removable route holders",
        [(11,118,28),(24,121,30),(41,121,32),(58,121,32),(75,120,30),
         (75,125,19),(71,128,17),(67,128,17)],2.7)
    clear_path(doc,routes,"PowerRoute","Under-frame PETG routing clearance to rear strain relief",
        [(-39,94,15),(-31,95,14),(-15,93,11),(10,93,11),(43,95,12),(68,98,20),
         (83,100,37),(88,111,37),(90,125,36),(90,139,12),(90,183,12),(84,195,11),(84,204,11)],4.0)
    clear_path(doc,routes,"ADCGPIO","NAU7802/logic loom crossover ahead of fixed frame",
        [(-66,141,12),(-70,124,24),(-74,113,30),(-72,103,29),(-59,94,18),(-42,87,9),
         (20,84,8),(53,86,8),(60,88,22),(62,97,36),(67,108,40),(70,131,38),
         (70,138,23),(66,140,17)],2.4)


def hardware_and_tools(doc, tree):
    screws=group(doc,"WeighingScrews","Existing M4 hardware positions | provisional cap and stack sizes")
    tools=doc.Service
    for i in range(4):
        y=cell_center(i)
        moving=i>=2
        mount_face=("Layout.loadZ+Layout.cellH+Layout.movingScrewWeb" if moving else
                    "Layout.loadZ-Layout.cellSeatStock")
        z=mount_face if moving else f"{mount_face}-4.8 mm"
        bore(doc,screws,f"BarCap{i+1}","M4 socket head envelope" + (" | x8" if moving else " | x12 with washer"),
             (0,y,z),"7.0 mm","4 mm",STEEL)
        driver=bore(doc,tools,f"BarTool{i+1}","Vertical hex driver access",
                    (0,y,f"{mount_face}+4 mm" if moving else f"{mount_face}-34 mm"),
                    "4 mm","32 mm" if moving else "29.2 mm",SERVICE)
        driver.StudyTransparency=85
        if driver.ViewObject:
            driver.ViewObject.Transparency=85
    for side,sign in (("L",-1),("R",1)):
        for i,y in enumerate(("Layout.rootFront","Layout.rootRear"),1):
            x=f"{sign}*Layout.rootX"
            bore(doc,screws,f"FrameCap{side}{i}","M4 × 20 frame clamp head",(x,y,"Layout.landingZ-11 mm"),
                 "7.0 mm","4 mm",STEEL)
            bolt=doc.addObject("Part::Prism",f"FrameNutRaw{side}{i}")
            tree.addObject(bolt)
            bolt.Polygon,bolt.Circumradius,bolt.Height=6,4.04,3.2
            place(bolt,(x,y,"Layout.landingZ+6 mm"))
            hole=bore(doc,tree,f"FrameNutWell{side}{i}","Nominal M4 nut bore",
                      (x,y,"Layout.landingZ+5 mm"),"4 mm","5 mm",STEEL)
            nut=cut(doc,screws,f"FrameNut{side}{i}","Stationary crossframe M4 nut clearance",bolt,hole)
            role(nut,STEEL)
            driver=bore(doc,tools,f"FrameDriver{side}{i}","Crossframe screw access from open bottom",
                        (x,y,-22),"5 mm","32 mm",SERVICE)
            if driver.ViewObject:
                driver.ViewObject.Transparency=85


def build():
    doc=App.openDocument(str(PHASE3))
    doc.Label="Live Spool V2 | Phase 4 isolated weighing system"
    doc.Comment="Native parametric Phase 4 weighing study. Overload stop gap is only a backed-off illustration."
    design_parameters(doc.Layout)
    doc.Layout.set(doc.Layout.getCellFromAlias("loadZ"), "16.5 mm")
    for key in ("Load","Cradle"):
        remove_tree(doc,doc.getObject(key))
    for key in ("FlexUnderBar","OverloadCandidate"):
        doc.removeObject(key)
    # The inherited generic hand-access box extended 2.5 mm forward of the
    # installed ADC board. Keep the actual terminal zone open from below.
    doc.DriverADC.setExpression("Placement.Base.y","Layout.depth-85.1 mm")
    doc.DriverADC.setExpression("Width","34.1 mm")
    tree=group(doc,"WeighingConstruction","Weighing construction | native features")
    stack=group(doc,"WeighingHardware","Measured load cell | M4 face hypothesis")
    finished=group(doc,"WeighingFabrication","Phase 4 | case, removable load mount and moving cradle")
    bar=cut(doc,stack,"MeasuredBar","5 kg bar | front fixed, rear moving",*mark_stock(doc,tree))
    role(bar,STEEL)
    frame,case,stops=mount(doc,tree,finished)
    tray,strikers=green_cradle(doc,tree,finished)
    hardware_and_tools(doc,tree)
    doc.Large.setExpression("Placement.Base.y","Layout.spoolRear-Layout.bigAxial")
    doc.Large.setExpression("Placement.Base.z","Layout.trayBed+Layout.bigR")
    doc.Small.setExpression("Placement.Base.y","Layout.spoolRear-Layout.smallAxial")
    doc.Small.setExpression("Placement.Base.z","Layout.sBottom+Layout.smallR")
    box(doc,doc.Service,"WeighingAir","Free flexure & underside access | motion range unresolved",
        (-8,"Layout.loadStart+20 mm","Layout.loadZ-3 mm"),(16,"Layout.cellL-19 mm",3),SERVICE,80)
    route_connections(doc)
    doc.recompute(None, True)
    if App.GuiUp:
        for o in tree.Group:
            o.Visibility=False
        for name in ("DrawingFeaturesTilt","UpdatedDisplayWiringTilt","UpdatedCoolingTilt","Wiring","Airflow","Service",
                     "CoverReference","Small","OuterLimit","Tag","WeighingConstruction","Stops","CaseConstruction"):
            o=doc.getObject(name)
            if o:
                o.Visibility=False
    return doc


if __name__=="__main__":
    d=build()
    for o in d.Objects:
        if any(status in o.State for status in ("Invalid","Error")):
            print(o.Name,o.State)
    for key in ("MeasuredBar","StationaryFrame","MovingCradle","WeighingShell"):
        s=world(d.getObject(key))
        print(key,s.isValid(),len(s.Solids),round(s.Volume,3),s.BoundBox)
