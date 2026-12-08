"""Final Phase 8 mechanical features on the physically checked integrated source."""
from math import sqrt

import FreeCAD as App
import Part

from build_enclosure import TILT, bore, corner_round, seat_bore, seat_box, world_seat
from build_integrated import ASSEMBLY as BASE, common
from build_nfc import BLACK, FRONT, GREEN
from build_nfc_rev4 import PORT_CHAMFER, PORT_FRONT, PORT_HEIGHT, PORT_WIDTH, profile, symmetric
from build_packaging import ROOT, V, box, group, new, place, world
from build_weighing import cell_center, cross_section, cut, fusion
from prepare_phase8 import sha

ASSEMBLY = ROOT / "cad/assemblies/Live Spool V2 - Phase 8 Final Mechanical.FCStd"
SOURCE_COMMIT = "ce776ac9c4a1f012919a021de7e139c707b9ceb9"
SOURCE_SHA = "fa7cf1835cc1670e22cad30e5beecad272b7cd1ea9042116e3b8ea9480870e70"
SEAT = "Layout.bezelRecess-Layout.p8BezelT"
TOP = f"({SEAT})+Layout.p8FinalBezel"
FLOOR = "Layout.p8FinalFloor"
STOP_TOP = "16 mm"
PARAMS = (
    ("p8FinalBezel", "3.00 mm", "Feed outward from the previous bezel seat"),
    ("p8RibBulge", "0.28 mm", "Local friction rib beyond the bezel side; nominal pocket play is 0.20"),
    ("p8RibRadius", "0.85 mm", "Rounded side rib at four locations"),
    ("p8RibLead", "0.80 mm", "Lead-in cone length normal to fascia"),
    ("p8FinalFloor", "4.00 mm", "Structural plate skin between integral ribs"),
    ("p8BodyHead", "2.20 mm", "Body screw head recess from underside"),
    ("p8BodyPilot", "2.05 mm", "Trial PETG blind pilot for M2.6 x 10"),
    ("p8BodyPilotDepth", "8.80 mm", "Blind depth from the bearing surface"),
    ("p8LoadHead", "4.50 mm", "Socket-head counterbore from underside"),
    ("p8StopNutSeat", "2.20 mm", "Open underside nut seating recess"),
)


def params(sheet):
    for row,(name,value,basis) in enumerate(PARAMS,350):
        assert not sheet.getContents(f"B{row}")
        for col,entry in zip("ABC",(name,value,basis)):
            sheet.set(f"{col}{row}",entry)
        sheet.setAlias(f"B{row}",name)


def round_section(doc,parent,name,width,height,radius,n):
    """A rounded perimeter drawn in the existing display coordinate system."""
    sketch = new(doc,parent,"Sketcher::SketchObject",name,name,BLACK)
    x,y = width/2,height/2
    r,q = radius,radius/sqrt(2)
    def v(x, y):
        return V(x,y,0)
    edges = [
        Part.LineSegment(v(-x+r,-y),v(x-r,-y)),
        Part.Arc(v(x-r,-y),v(x-r+q,-y+r-q),v(x,-y+r)),
        Part.LineSegment(v(x,-y+r),v(x,y-r)),
        Part.Arc(v(x,y-r),v(x-r+q,y-r+q),v(x-r,y)),
        Part.LineSegment(v(x-r,y),v(-x+r,y)),
        Part.Arc(v(-x+r,y),v(-x+r-q,y-r+q),v(-x,y-r)),
        Part.LineSegment(v(-x,y-r),v(-x,-y+r)),
        Part.Arc(v(-x,-y+r),v(-x+r-q,-y+r-q),v(-x+r,-y)),
    ]
    sketch.addGeometry(edges,False)
    place(sketch,world_seat(0,.10,n),TILT)
    sketch.setExpression("Placement.Rotation.Angle","Layout.tilt")
    return sketch


def bezel(doc, tree, products):
    base=round_section(doc,tree,"FasciaBlendFoot",188.96,114.66,6.03,"Layout.bezelRecess-0.03 mm")
    top=round_section(doc,tree,"FasciaBlendFace",185.30,111,4.2,TOP)
    loft=new(doc,tree,"Part::Loft","FasciaBlend","Localized 45 degree fascia extension",BLACK)
    loft.Sections,loft.Solid,loft.Ruled=[base,top],True,True
    # The trim uses the previous rounded perimeter and the verified rear seat.
    stock=seat_box(doc,tree,"FinalTrimBlank","3 mm trim from the verified seat",
                   "-Layout.p8BezelW/2","-Layout.p8BezelH/2",SEAT,
                   ("Layout.p8BezelW","Layout.p8BezelH","Layout.p8FinalBezel"),GREEN)
    ring=corner_round(doc,tree,"FinalTrimRound",stock,2.8)
    opening=seat_box(doc,tree,"FinalTrimWindow","Unchanged active window through thicker bezel",
                     "Layout.glassWidth/2-Layout.activeRearLeft-(Layout.activeW+Layout.p8MaskW)/2",
                     "Layout.activeBottom-Layout.screenHeight/2-(Layout.p8MaskH-Layout.activeH)/2",
                     f"({SEAT})-1 mm",("Layout.p8MaskW","Layout.p8MaskH","Layout.p8FinalBezel+2 mm"))
    ribs=[]
    for i,(side,y) in enumerate(((-1,-40),(-1,40),(1,-40),(1,40)),1):
        x=f"{side}*(Layout.p8BezelW/2-Layout.p8RibRadius+Layout.p8RibBulge)"
        lead=new(doc,tree,"Part::Cone",f"TrimRibLead{i}","Friction rib angled entry",GREEN)
        lead.setExpression("Radius1","Layout.p8RibRadius-Layout.p8RibBulge-0.08 mm")
        lead.setExpression("Radius2","Layout.p8RibRadius")
        lead.setExpression("Height","Layout.p8RibLead")
        place(lead,world_seat(x,y,f"({SEAT})+0.15 mm"),TILT)
        lead.setExpression("Placement.Rotation.Angle","Layout.tilt")
        ribs.extend((lead,seat_bore(doc,tree,f"TrimRib{i}","Rounded localized friction land",x,y,
                     f"({SEAT})+0.15 mm+Layout.p8RibLead-0.01 mm","2*Layout.p8RibRadius","1.00 mm",GREEN)))
    trim=cut(doc,products,"FinalBezel","Flush removable bezel with local ribs",
             fusion(doc,tree,"FinalTrimStock","Trim with four molded-in ribs",[ring,*ribs]),opening)
    trim.StudyColor=GREEN
    pocket=seat_box(doc,tree,"FinalTrimRecess","Same rear seat; pocket opens through new fascia",
                    "-Layout.p8BezelW/2-Layout.p8BezelPlay","-Layout.p8BezelH/2-Layout.p8BezelPlay",
                    SEAT,("Layout.p8BezelW+2*Layout.p8BezelPlay","Layout.p8BezelH+2*Layout.p8BezelPlay",
                          "Layout.p8FinalBezel+0.20 mm"))
    pocket=corner_round(doc,tree,"FinalTrimPocket",pocket,3)
    finger=seat_bore(doc,tree,"TrimFingerRelief","Shallow finger purchase in body rim",
                     "Layout.p8BezelW/2+0.28 mm",0,f"({TOP})-0.80 mm","7 mm","1.1 mm")
    return trim,loft,pocket,finger


def body(doc,tree,products,loft,pocket,finger):
    former=[doc.getObject(f"P6{name}{i}") for i in range(1,5) for name in ("CoverWeb","Lug","FootBridge")]
    legacy=fusion(doc,tree,"OldClosureStock","Retired nut cages and thin bearing tabs",former)
    extra=cut(doc,tree,"OldClosureInterior","Remove internal stock only",legacy,doc.PlugPocketShell)
    shell=cut(doc,tree,"CaseWithoutOldSeats","Retain existing skin and display mounts",doc.IntegratedCase,extra)
    reinforcements=[]
    pilots=[]
    for i,(side,station) in enumerate(((-1,"F"),(1,"F"),(-1,"R"),(1,"R")),1):
        x=f"{side}*Layout.p6ScrewX"
        y="Layout.p6ScrewRL" if station=="R" and side<0 else f"Layout.p6Screw{station}"
        # The inside return is solid at the screw axis. The wide root joins the side wall.
        section=[(76*side,4,None,FLOOR),(97.6*side,4,None,FLOOR),
                 (97.6*side,21.7,None,None),(94.6*side,21.7,None,None),
                 (87*side,14.1,None,None),(76*side,14.1,None,None)]
        if side<0:
            section.reverse()
        reinforcements.append(cross_section(doc,tree,f"ClosureSolid{i}",section,f"{y}+5.8 mm",11.6))
        pilots.append(bore(doc,tree,f"ClosurePilot{i}","Blind PETG self-tapping pilot",
                           (x,y,f"{FLOOR}-0.10 mm"),"Layout.p8BodyPilot","Layout.p8BodyPilotDepth+0.10 mm"))
        fy="Layout.footFrontY-6 mm" if station=="F" else "Layout.footRearY-5 mm"
        st=[(78*side,4,None,FLOOR),(97.6*side,4,None,FLOOR),
            (97.6*side,14,None,None),(87*side,14,None,None),(78*side,5,None,None)]
        if side<0:
            st.reverse()
        reinforcements.append(cross_section(doc,tree,f"DirectFootSupport{i}",st,f"{fy}+4 mm",8))
    roots=common(doc,tree,"ClosureRootsWithinSkin","Confine bearing roots to original skin",
                 fusion(doc,tree,"ClosureRoots","Solid closure bosses and direct feet transfer",reinforcements),doc.OuterShellStock)
    half=PORT_WIDTH/2
    port=profile(doc,tree,"FinalNFCChute","NFC opening aligned to approved housing profile",
                 symmetric([(half,0),(half,PORT_HEIGHT),(half-PORT_CHAMFER,PORT_HEIGHT+PORT_CHAMFER)]),
                 "-5 mm","67 mm",f"{FRONT}+{PORT_FRONT} mm")
    return cut(doc,products,"FinalCase","Phase 8 final enclosure",
               fusion(doc,tree,"FinalCaseStock","Existing case, flush fascia and solid-bearing roots",[shell,loft,roots]),
               fusion(doc,tree,"FinalCaseTools","Bezel recess, connector passage and closure pilots",[pocket,finger,port,*pilots]))


def floor_skin(doc,tree):
    bx,by,r="-Layout.width/2+Layout.p6Inset","Layout.p6Inset","Layout.p6CoverR"
    w,d="Layout.width-2*Layout.p6Inset","Layout.depth-2*Layout.p6Inset"
    pieces=[
        box(doc,tree,"FinalSkinWide","Rounded plate perimeter stock",(bx,f"{by}+{r}",0),(w,f"{d}-2*{r}",FLOOR)),
        box(doc,tree,"FinalSkinLong","Rounded plate perimeter stock",(f"{bx}+{r}",by,0),(f"{w}-2*{r}",d,FLOOR)),
    ]
    for i,(x,y) in enumerate(((f"{bx}+{r}",f"{by}+{r}"),(f"{bx}+{w}-{r}",f"{by}+{r}"),
                              (f"{bx}+{r}",f"{by}+{d}-{r}"),(f"{bx}+{w}-{r}",f"{by}+{d}-{r}")),1):
        pieces.append(bore(doc,tree,f"FinalSkinRound{i}","Original plan radius",(x,y,0),f"2*{r}",FLOOR,BLACK))
    stock=fusion(doc,tree,"FinalSkin","Native 4 mm structural floor",pieces)
    doc.recompute()
    toe=new(doc,tree,"Part::Chamfer","FinalSkinToe","Retained 0.44 mm underside edge break",BLACK)
    toe.Base=stock
    toe.Edges=[(i,.44,.44) for i,e in enumerate(world(stock).Edges,1)
               if max(abs(e.BoundBox.ZMin),abs(e.BoundBox.ZMax))<1e-6]
    return toe


def floor(doc,tree,products):
    stock=[floor_skin(doc,tree),doc.IntegratedFixedSeat,
           *[doc.getObject(k) for k in ("FloorCrossRib1","FloorCrossRib2","FloorLongRibL","FloorLongRibR")],
           *[doc.getObject(f"DirectADCPost{i}") for i in range(1,5)]]
    holes=[doc.getObject(f"P6FootPocket{i}") for i in range(1,5)]
    holes.append(box(doc,tree,"PowerServiceRelief","Retain previous local 75 mm adapter allowance",
                     (-48,94.6,"Layout.p6CoverT"),(19.1,1.7,f"{FLOOR}-Layout.p6CoverT+0.15 mm")))
    holes.extend(doc.getObject(f"P6{bank}{i}{suffix}") for bank in ("Intake","Return")
                 for i in range(7) for suffix in ("Web","F","R"))
    holes.extend(doc.getObject(f"DirectADCPilot{i}") for i in range(1,5))
    for i,(side,station) in enumerate(((-1,"F"),(1,"F"),(-1,"R"),(1,"R")),1):
        x=f"{side}*Layout.p6ScrewX"
        y="Layout.p6ScrewRL" if station=="R" and side<0 else f"Layout.p6Screw{station}"
        holes.extend((
            bore(doc,tree,f"ClosurePlateClear{i}","M2.6 free clearance through plate",
                 (x,y,-.10),"3.00 mm",f"{FLOOR}+0.20 mm"),
            bore(doc,tree,f"ClosureHeadRecess{i}","Recessed self-tapping screw head",
                 (x,y,-.10),"5.60 mm","Layout.p8BodyHead+0.10 mm"),
        ))
    for i in range(2):
        y=cell_center(i)
        holes.extend((
            doc.getObject(f"IntegratedFixedM4_{i+1}"),
            bore(doc,tree,f"LoadCellHeadRecess{i+1}","M4 socket cap drops in from underside",
                 (0,y,-.10),"8.60 mm","Layout.p8LoadHead+0.10 mm"),
        ))
    for side,sign in (("L",-1),("R",1)):
        x=f"{sign}*Layout.stopX"
        y="Layout.stopY"
        # Trapezoidal side roots broaden toward the skin without bridging a cavity.
        stations=[(sign*19-10,3.8,f"{x}-10 mm",f"{FLOOR}-0.2 mm"),
                  (sign*19+10,3.8,f"{x}+10 mm",f"{FLOOR}-0.2 mm"),
                  (sign*19+5.5,8.3,f"{x}+5.5 mm",f"{FLOOR}+4.3 mm"),
                  (sign*19+5.5,16,f"{x}+5.5 mm",STOP_TOP),
                  (sign*19-5.5,16,f"{x}-5.5 mm",STOP_TOP),
                  (sign*19-5.5,8.3,f"{x}-5.5 mm",f"{FLOOR}+4.3 mm")]
        stock.append(cross_section(doc,tree,"SolidStop"+side,stations,f"{y}+7 mm",14))
        holes.extend((
            bore(doc,tree,"SolidStopClear"+side,"Simple adjustable M4 through bore",
                 (x,y,-.1),"Layout.barClear",f"{STOP_TOP}+0.2 mm"),
            bore(doc,tree,"SolidStopNutSeat"+side,"Open round underside spotface for M4 jam nut",
                 (x,y,-.1),"10.6 mm","Layout.p8StopNutSeat+0.1 mm"),
        ))
    return cut(doc,products,"FinalBottom","Structural base with solid supports and recessed fasteners",
               fusion(doc,tree,"FinalBottomStock","Rigid floor, seat, reinforced receivers and ADC posts",stock),
               fusion(doc,tree,"FinalBottomTools","Vents, feet, M4 and self-tapper passages",holes))


def build():
    assert sha(BASE)==SOURCE_SHA
    doc=App.openDocument(str(BASE))
    try:
        params(doc.Layout)
        doc.Label="Live Spool V2 | Phase 8 final mechanical"
        doc.Comment=f"Final mechanical fit candidate from {SOURCE_COMMIT}."
        tree=group(doc,"FinalMechanicalFeatures","Final Phase 8 native geometry")
        prints=group(doc,"FinalMechanicalPrints","Final Phase 8 printable components")
        trim,loft,pocket,finger=bezel(doc,tree,prints)
        case=body(doc,tree,prints,loft,pocket,finger)
        bottom=floor(doc,tree,prints)
        doc.recompute(None,True)
        for item in (trim,case,bottom):
            shape=world(item)
            assert not shape.isNull() and shape.isValid() and len(shape.Solids)==1,item.Name
            print(item.Name,shape.BoundBox,round(shape.Volume,2),flush=True)
        visible={"FinalBezel","FinalCase","FinalBottom","IntegratedCradle","Rev4Housing","Rev4Slide","MeasuredGlass"}
        for item in doc.Objects:
            if hasattr(item,"Shape"):
                item.Visibility=item.Name in visible
        doc.saveAs(str(ASSEMBLY))
        print(sha(ASSEMBLY),flush=True)
    finally:
        App.closeDocument(doc.Name)


if __name__=="__main__":
    build()
