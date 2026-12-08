"""Targeted printability corrections to the checked Phase 8 body."""
from hashlib import file_digest

import FreeCAD as App
import Part

from build_enclosure import TILT, seat_bore, world_seat
from build_final_mechanical import ASSEMBLY as BASE, SEAT
from build_integrated import common
from build_nfc import BLACK
from build_packaging import ROOT, V, box, group, new, place, world
from build_weighing import cross_section, cut, fusion

ASSEMBLY=ROOT/"cad/assemblies/Live Spool V2 - Phase 8 Production Fit.FCStd"
SOURCE_COMMIT="7d6fee3cb071ea70ed05a146a7cad886f0d4be1a"
SOURCE_SHA="4f254a81309048eb18e2ea35c893eafd59ea1d0ca1a0e8b83c2bfdba267d49ff"


def parameters(sheet):
    for row,(name,value,basis) in enumerate((
        ("p8ShelfPortWidth","12.40 mm","Widen the original shelf corridor only along X"),
        ("p8SnapRadial","0.07 mm","Radial relief past the existing 0.85 mm retention ribs"),
        ("p8SnapAxial","0.06 mm","Seated allowance at both ends of the existing straight rib"),
        ("p8SnapRamp","0.16 mm","Entry-side transition under the snap lip"),
        ("p8SnapSeatLead","0.24 mm","Longer seat-side taper clears the existing lead-in"),
    ),370):
        assert not sheet.getContents(f"B{row}")
        for col,entry in zip("ABC",(name,value,basis)):
            sheet.set(f"{col}{row}",entry)
        sheet.setAlias(f"B{row}",name)


def bezel_recesses(doc,tree):
    tools=[]
    radius="Layout.p8RibRadius+Layout.p8SnapRadial"
    end_radius=f"({radius})-0.28 mm"
    start=f"({SEAT})+0.15 mm+Layout.p8RibLead-0.01 mm-Layout.p8SnapAxial"
    length="1 mm+2*Layout.p8SnapAxial"
    for i,(side,v) in enumerate(((-1,-40),(-1,40),(1,-40),(1,40)),1):
        x=f"{side}*(Layout.p8BezelW/2-Layout.p8RibRadius+Layout.p8RibBulge)"
        tools.append(seat_bore(doc,tree,f"SnapPocket{i}","Matching rounded bezel rib recess",
                               x,v,start,f"2*({radius})",length))
        for edge,n,r1,r2,ramp in (
            ("Seat",f"({start})-Layout.p8SnapSeatLead",end_radius,radius,"Layout.p8SnapSeatLead"),
            ("Entry",f"({start})+({length})",radius,end_radius,"Layout.p8SnapRamp"),
        ):
            cone=new(doc,tree,"Part::Cone",f"Snap{edge}Ramp{i}","Tapered snap recess edge",BLACK)
            cone.setExpression("Radius1",r1)
            cone.setExpression("Radius2",r2)
            cone.setExpression("Height",ramp)
            place(cone,world_seat(x,v,n),TILT)
            cone.setExpression("Placement.Rotation.Angle","Layout.tilt")
            tools.append(cone)
    return tools


def display_ramp(doc,tree,side,index):
    # A near-45 degree X/Z rise under each upper tab, swept along the screen edge.
    # Cut the existing driver envelope through the new material only.
    n="-Layout.postFace-Layout.p8GlassSetback-Layout.p8TabT"
    v="Layout.p8PostV/2-Layout.p8PostBias+5.15 mm"
    rotation=TILT.multiply(App.Rotation(V(1,0,0),90))
    sketch=doc.addObject("Sketcher::SketchObject","UpperDisplayRampSketch"+str(index))
    tree.addObject(sketch)
    place(sketch,world_seat(0,v,n),rotation)
    points=[V(x*side,h,0) for x,h in ((73.2,.42),(97.4,.42),(97.4,-29.1))]
    sketch.addGeometry([Part.LineSegment(a,b) for a,b in zip(points,points[1:]+points[:1])],False)
    wedge=doc.addObject("Part::Extrusion","UpperDisplayRamp"+str(index))
    tree.addObject(wedge)
    wedge.Base,wedge.DirMode,wedge.LengthFwd,wedge.Solid=sketch,"Normal",10.3,True
    return cut(doc,tree,"VentilatedDisplayRamp"+str(index),"Slope under approved tab, clear of rear driver",
               wedge,doc.getObject(f"DirectDriver{index}"))


def cable_anchor(doc,tree):
    # Inboard toe stays outside the straight 12 mm power-plug approach.
    contour=[(97.7,4.9,None,None),(97.7,17.4,None,None),(91.35,17.4,None,None),
             (91.35,11.25,None,None)]
    solid=cross_section(doc,tree,"PowerTieGusset",contour,191.2,7.4)
    slot=box(doc,tree,"PowerTieSlot","Thread an ordinary narrow cable tie through the built-in anchor",
             (92.2,185.7,6),(2.1,3.4,13))
    return cut(doc,tree,"PowerTieAnchor","Ramped integrated low-voltage cable tie anchor",solid,slot)


def closed_case(doc,tree,prints):
    former=("MaskPlateL","MaskPlateR","MaskWebL","MaskWebR","P6PowerLand1","P6PowerLand2",
            "P6USBBridge","P6USBEyeFront","P6USBEyeBack","P6GPIOLand1","P6GPIOLand2")
    old=fusion(doc,tree,"RetiredSupportTraps","Historical cosmetic shelves and cable brackets",
               [doc.getObject(k) for k in former])
    only_added=cut(doc,tree,"RetiredInboardStock","Retire additions without cutting original case skin",
                   old,doc.MainEnclosure)
    stock=cut(doc,tree,"ReclaimedCaseStock","Keep original rear wall, tabs and seating surfaces",
              doc.FinalCaseStock,only_added)

    reinforcement=fusion(doc,tree,"NewPrintRamps","Ramped upper display mounts and power tether",
                          [display_ramp(doc,tree,1,2),display_ramp(doc,tree,-1,4),cable_anchor(doc,tree)])
    reinforcement=common(doc,tree,"KeptInsideSkin","Confine all reinforcement to the approved outer contours",
                         reinforcement,doc.OuterShellStock)

    # The Phase 3 chute is 8.30 mm deep and stops 2.40 mm before the exterior rear plane.
    chute=box(doc,tree,"WidenedNFCShelfChute","12.4 mm transverse width within the original shelf footprint",
              ("-Layout.p8ShelfPortWidth/2","Layout.depth-10.7 mm",35),
              ("Layout.p8ShelfPortWidth",8.3,25))
    original_tools=[doc.FinalTrimPocket,doc.TrimFingerRelief,
                    *[doc.getObject(f"ClosurePilot{i}") for i in range(1,5)]]
    return cut(doc,prints,"ProductionCase","Phase 8 enclosure with closed rear wall and snap pockets",
               fusion(doc,tree,"ProductionCaseStock","Final stock with self-supporting internal supports",[stock,reinforcement]),
               fusion(doc,tree,"ProductionCaseTools","Shelf chute, local snap pockets and existing passages",
                      [chute,*original_tools,*bezel_recesses(doc,tree)]))


def build():
    with BASE.open("rb") as src:
        assert file_digest(src,"sha256").hexdigest()==SOURCE_SHA
    doc=App.openDocument(str(BASE))
    try:
        doc.Label="Live Spool V2 | Phase 8 production fit"
        doc.Comment=f"Targeted manufacturing correction from {SOURCE_COMMIT}"
        parameters(doc.Layout)
        tree=group(doc,"ProductionFitFeatures","Phase 8 manufacturing corrections")
        prints=group(doc,"ProductionFitAssembly","Phase 8 production enclosure")
        case=closed_case(doc,tree,prints)
        doc.recompute(None,True)
        shape=world(case)
        assert not shape.isNull() and shape.isValid() and len(shape.Solids)==1,case.getStatusString()
        visible={case.Name,"FinalBottom","FinalBezel","IntegratedCradle","Rev4Housing","Rev4Slide",
                 "PowerPortLiner","MeasuredGlass"}
        for obj in doc.Objects:
            if hasattr(obj,"Shape"):
                obj.Visibility=obj.Name in visible
        print(shape.BoundBox,round(shape.Volume,2),flush=True)
        doc.saveAs(str(ASSEMBLY))
    finally:
        App.closeDocument(doc.Name)


if __name__=="__main__":
    build()
