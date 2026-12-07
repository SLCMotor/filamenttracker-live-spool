"""Build the rear-service NFC housing on the approved Phase 8 assembly."""
from math import sqrt

import FreeCAD as App
import Part
import Sketcher

from build_enclosure import bore
from build_nfc import BLACK, FRONT, TOP, rod
from build_nfc_structural import ASSEMBLY as BASE
from build_packaging import ROOT, V, box, group, new, place, world
from build_weighing import cut, fusion
from prepare_phase8 import sha

ASSEMBLY = ROOT/"cad/assemblies/Live Spool V2 - Phase 8 NFC Revision 4.FCStd"
BASE_SHA = "d813a7db1c5854c3e35fb83826ac22fa9ac212a121b466d0de19a1b8bb6b58ed"
SEAT = "Layout.r4Seat"
FACE = "Layout.r4Face"
BOARD = f"{FRONT}+{FACE}+Layout.r4Post"
REAR_SHIFT = "Layout.r4Depth-26.80 mm"
PORT_FRONT = 6.35
PORT_HEIGHT = 8.00
PORT_WIDTH = 12.40
PORT_CHAMFER = 2.00
BOARD_THICKNESS = 1.60
CONNECTOR_STACK = 8.65
BOOT_HEIGHT = CONNECTOR_STACK - BOARD_THICKNESS
NECK_X = 23.7 - 0.10
CHAMFER_SUM = (25.6 + 22.0) - sqrt(2) * 0.10
SLIDE_TIP_Y = 21.95


def section_sketch(doc, parent, key, label, points, z, y):
    sketch = new(doc,parent,"Sketcher::SketchObject",key+"Sketch",label+" section",BLACK)
    vertices = [V(x,y,0) for x,y in points]
    sketch.addGeometry([Part.LineSegment(a,b) for a,b in zip(vertices,vertices[1:]+vertices[:1])],False)
    place(sketch,(0,y,z))
    return sketch


def profile(doc, parent, key, label, points, z, length, y=FRONT):
    sketch = section_sketch(doc, parent, key, label, points, z, y)
    feature = new(doc,parent,"Part::Extrusion",key,label,BLACK)
    feature.Base,feature.DirMode,feature.Solid = sketch,"Custom",True
    feature.Dir = V(0,0,1)
    feature.setExpression("LengthFwd",length)
    return feature


def symmetric(right):
    return right + [(-x,y) for x,y in reversed(right)]


def parameters(sheet):
    values = {
        "r4Face":("1.20 mm","Scan wall before the 0.25 mm symbol"),
        "r4Seat":("56.00 mm","Cover stop and cavity floor"),
        "r4Post":("4.00 mm","Front wall inner plane to PCB seat"),
        "r4PitchX":("25.20 mm","Rotated published pitch: horizontal offset from the upper-right boss"),
        "r4PitchZ":("27.80 mm","Rotated published pitch: vertical offset down from the upper-right boss"),
        "r4UpperXOffset":("13.75 mm","Physically approved upper-right boss offset toward negative station X"),
        "r4UpperZ":("101.40 mm","Physically approved upper-right boss station Z"),
        "r4Boss":("7.00 mm","PETG outside diameter"),
        "r4Pilot":("2.40 mm","Starting diameter for M3 self-tapping screws"),
        "r4Depth":("19.40 mm","Fits the 8.65 mm PCB/plug stack plus 0.70 mm and the unchanged T slide"),
        "r4TaperLength":("8.00 mm","Progressive fit at the trailing (upper) end of the cover"),
        "r4TaperTakeup":("0.12 mm","Per-side neck and normal chamfer growth at full seat"),
        "r4PilotDepth":("3.80 mm","Blind pilot. Leaves 0.20 mm standoff material before scan wall."),
    }
    for row,(name,(value,basis)) in enumerate(values.items(),300):
        assert not sheet.getContents(f"B{row}")
        sheet.set(f"A{row}",name)
        sheet.set(f"B{row}",value)
        sheet.setAlias(f"B{row}",name)
        sheet.set(f"C{row}",basis)


def cover_tongue(doc, tree):
    label = "T-neck and 45 degree captured tongue"
    y = f"{FRONT}+{REAR_SHIFT}"
    base_points = [(CHAMFER_SUM-SLIDE_TIP_Y,SLIDE_TIP_Y),
                   (NECK_X,CHAMFER_SUM-NECK_X),(NECK_X,27.12)]
    sections = [
        section_sketch(doc,tree,"Rev4Dovetail"+suffix,label,symmetric(base_points),z,y)
        for suffix,z in (("Base",SEAT),("TaperStart",f"{TOP}-Layout.r4TaperLength"),
                         ("TaperEnd",TOP))
    ]
    # Tie each outline vertex to its neighbor, then drive only the trailing
    # cross-section from the independent taper take-up parameter.
    top = sections[-1]
    points = symmetric(base_points)
    for i in range(len(points)):
        top.addConstraint(Sketcher.Constraint("Coincident",i,2,(i+1)%len(points),1))
    growth = "Layout.r4TaperTakeup"
    for i,(x,v) in enumerate(points):
        corner = min(i,len(points)-1-i)
        x_dim = top.addConstraint(Sketcher.Constraint("DistanceX",i,1,x))
        if corner != 0:
            x_expr = f"{x:.12f} mm+{growth}" if x>0 else f"{x:.12f} mm-{growth}"
            top.setExpression(f"Constraints[{x_dim}]",x_expr)
        v_dim = top.addConstraint(Sketcher.Constraint("DistanceY",i,1,v))
        if corner < 2:
            # Let the tip grow toward the rear to clear the straight deep wall.
            y_gain = sqrt(2) if corner == 0 else sqrt(2)-1
            top.setExpression(f"Constraints[{v_dim}]",f"{v:.12f} mm+{y_gain:.12f}*{growth}")
    tongue = new(doc,tree,"Part::Loft","Rev4Dovetail",label,BLACK)
    tongue.Sections,tongue.Solid,tongue.Ruled = sections,True,True
    return tongue


def assembly_view(doc):
    visible = {
        "ExteriorCase", "ExteriorCradle", "ExteriorServiceCover",
        "MeasuredGlass", "Rev4Housing", "Rev4Slide",
    }
    for obj in doc.Objects:
        if hasattr(obj, "Shape"):
            obj.Visibility = obj.Name in visible


def build():
    assert sha(BASE)==BASE_SHA
    doc=App.openDocument(str(BASE))
    try:
        doc.Label="Live Spool V2 | Phase 8 NFC Revision 4"
        parameters(doc.Layout)
        tree=group(doc,"Rev4Construction","Revision 4 | parametric sections and pilots")
        output=group(doc,"Rev4Parts","Revision 4 | full-size printable pair")
        references=group(doc,"Rev4Hardware","Revision 4 | measured PCB and provisional hardware envelopes")
        raw=box(doc,tree,"Rev4Blank","Solid-front housing stock",(-29,FRONT,52),(58,"Layout.r4Depth",f"{TOP}-52 mm"))
        shoe_clip=box(doc,tree,"Rev4ShoeClip","Retain existing rear deck seating lands",(-30,189.4,46),(60,14.2,6.2))
        shoe=new(doc,tree,"Part::Common","Rev4Shoe","Approved attachment base",BLACK)
        shoe.Base,shoe.Tool,shoe.Refine=doc.GravityHousing,shoe_clip,True
        main=box(doc,tree,"Rev4MainWell","Component and service cavity",
                 (-25.6,f"{FRONT}+{FACE}",SEAT),(51.2,f"22.45 mm+{REAR_SHIFT}",f"{TOP}-{SEAT}-2 mm"))
        # XY coordinates are relative to the front scan datum. The taper is 1:1.
        channels=profile(doc,tree,"Rev4Channel","Through-top concealed channel",
                         symmetric([(25.6,21.3),(25.6,22.0),(23.7,23.9),(23.7,27.1)]),
                         SEAT,f"{TOP}-{SEAT}+1 mm", f"{FRONT}+{REAR_SHIFT}")
        half_port = PORT_WIDTH / 2
        port = profile(doc, tree, "Rev4Port", "Single lower connector passage",
                       symmetric([(half_port, 0), (half_port, PORT_HEIGHT),
                                  (half_port - PORT_CHAMFER, PORT_HEIGHT + PORT_CHAMFER)]),
                       "44 mm", "17 mm", f"{FRONT}+{PORT_FRONT} mm")
        mark=[doc.NFCLogoDot,*[doc.getObject(f"NFCLogoWave{i}") for i in (1,2,3)]]
        shell=cut(doc,tree,"Rev4Hollow","Front-wall symbol and rear service cavity",
                  fusion(doc,tree,"Rev4Stock","Body with original mounting shoe",[raw,shoe]),
                  fusion(doc,tree,"Rev4CavityCuts","Well, guide, wire and NFC symbol",[main,channels,port,*mark]))
        mounts=[box(doc,tree,f"Rev4DeckBoss{i}","Existing M4 deck boss stock",
                    (x,191,52),(8,7.1,8.4)) for i,x in enumerate((-21,13),1)]
        pilots=[doc.NFCHousingPilot1,doc.NFCHousingPilot2]
        board_holes=[]
        centers = (
            ("UpperRight", "-Layout.r4UpperXOffset", "Layout.r4UpperZ"),
            ("LowerLeft", "-Layout.r4UpperXOffset+Layout.r4PitchX", "Layout.r4UpperZ-Layout.r4PitchZ"),
        )
        for suffix,x,z in centers:
            mounts.append(rod(doc,tree,"Rev4Post"+suffix,"4 mm PCB standoff",x,
                              f"{FRONT}+{FACE}-0.15 mm",z,"Layout.r4Boss","Layout.r4Post+0.15 mm"))
            pilots.append(rod(doc,tree,"Rev4Pilot"+suffix,"Blind self-tapping pilot",x,
                              f"{BOARD}-Layout.r4PilotDepth",z,"Layout.r4Pilot","Layout.r4PilotDepth+0.2 mm"))
            board_holes.append(rod(doc,tree,"Rev4PCBDrill"+suffix,"Measured 3.25 mm PCB hole",x,
                                   f"{BOARD}-0.2 mm",z,"3.25 mm","2.1 mm"))
        fixed=cut(doc,output,"Rev4Housing","Revision 4 | solid scan face and reversed rear guides",
                  fusion(doc,tree,"Rev4WithMounts","Housing and PCB seats",[shell,*mounts]),
                  fusion(doc,tree,"Rev4Pilots","M3 self-tap pilots and reused deck pilots",pilots))
        flange=box(doc,tree,"Rev4Flange","Full-width rear cover flange",(-29,f"{FRONT}+27.0 mm+{REAR_SHIFT}",SEAT),
                   (58,2,f"{TOP}-{SEAT}"))
        tongue=cover_tongue(doc,tree)
        notch=new(doc,tree,"Part::Cylinder","Rev4LiftNotch","Centered rear finger purchase",BLACK)
        place(notch,(-5,f"{FRONT}+29.15 mm+{REAR_SHIFT}",f"{TOP}+0.45 mm"),App.Rotation(V(0,1,0),90))
        notch.Radius,notch.Height=1.65,10
        slide=cut(doc,output,"Rev4Slide","Revision 4 | flush T-shaped gravity slide",
                  fusion(doc,tree,"Rev4SlideStock","2 mm flange and captured neck",[flange,tongue]),notch)
        pcb=box(doc,tree,"Rev4PCBBlank","Measured PN532 outline, antenna toward spool",
                (-21.35,BOARD,"Layout.tagZ-20.50 mm"),(42.7,BOARD_THICKNESS,41))
        cut(doc,references,"Rev4PCB","Reversed PN532 with observed hole orientation",pcb,
            fusion(doc,tree,"Rev4PCBDrills","Nominal board through holes",board_holes))
        box(doc,references,"Rev4RearComponents","Provisional rear component reservation",
            (-19,f"{BOARD}+1.6 mm","Layout.tagZ-18 mm"),(38,4,36))
        box(doc,references,"Rev4Connector","11 mm boot, thickness allowance to verify",
            (-5.5,f"{BOARD}+1.6 mm","Layout.tagZ-27 mm"),(11,BOOT_HEIGHT,12))
        doc.recompute()
        for part in (fixed,slide):
            shape=world(part)
            assert shape.isValid() and len(shape.Solids)==1,part.Name
        assembly_view(doc)
        doc.saveAs(str(ASSEMBLY))
    finally:
        App.closeDocument(doc.Name)


if __name__=="__main__":
    build()
