"""Phase 8 integrated structure on the approved NFC Revision 4 assembly."""
import FreeCAD as App

from build_enclosure import bore, corner_round, seat_bore, seat_box, shape_op
from build_nfc import BLACK, GREEN
from build_nfc_rev4 import ASSEMBLY as BASE
from build_packaging import ROOT, V, box, group, world
from build_weighing import cell_center, cross_section, cut, fusion
from prepare_phase8 import sha

ASSEMBLY = ROOT / "cad/assemblies/Live Spool V2 - Phase 8 Integrated.FCStd"
SOURCE_COMMIT = "63b82130fc58e326ceda80a36454e6561ae37b14"
SOURCE_SHA256 = "941599dc5775699e5ecb41014327a8c0a9ea27856550e44c2ac79d30d032286c"
PARAMS = (
    ("p8PostX", "154.90 mm", "V1 native holder bore pitch"),
    ("p8PostV", "92.00 mm", "V1 native holder bore pitch"),
    ("p8PostBias", "0.50 mm", "V1 bore midpoint below the opening midpoint"),
    ("p8GlassSetback", "1.00 mm", "Clearance behind the flush cosmetic front"),
    ("p8TabT", "4.00 mm", "Printed screw stack at factory post"),
    ("p8MaskW", "154.68 mm", "V1 front window width"),
    ("p8MaskH", "87.02 mm", "V1 front window height"),
    ("p8BezelW", "182.50 mm", "V2 width masks the USB service notch; V1 aperture retained"),
    ("p8BezelH", "108.50 mm", "Fits the V2 fascia boundaries"),
    ("p8BezelT", "1.20 mm", "Removable cosmetic trim stock"),
    ("p8BezelPlay", "0.20 mm", "Lateral reveal per side before removable tape"),
    ("p8ADCX", "72.00 mm", "Board left edge is negative station X"),
    ("p8ADCY", "132.00 mm", "Board front in ventilated stationary side bay"),
    ("p8ADCSeat", "8.00 mm", "Leaves 4.40 mm under board before solder"),
    ("p8ADCPilot", "1.65 mm", "M2 x 4 PETG self-tapping trial"),
)


def parameters(sheet):
    for row, (alias, value, source) in enumerate(PARAMS, 330):
        assert not sheet.getContents(f"B{row}")
        for col, entry in zip("ABC", (alias, value, source)):
            sheet.set(f"{col}{row}", entry)
        sheet.setAlias(f"B{row}", alias)


def common(doc, group, key, label, a, b):
    obj = shape_op(doc, group, "Part::Common", key, label, a, b)
    obj.Refine = True
    return obj


def display(doc, tree, prints, refs):
    setback = "Layout.p8GlassSetback"
    # Move the complete measured stack along the inward normal.
    for name in ("MeasuredDisplayTilt", "DrawingFeaturesTilt", "UpdatedDisplayWiringTilt", "UpdatedCoolingTilt"):
        root = doc.getObject(name)
        root.setExpression("Placement.Base.y", f"Layout.screenY+{setback}*sin(Layout.tilt)")
        root.setExpression("Placement.Base.z", f"Layout.screenZ-{setback}*cos(Layout.tilt)")
    seat = f"-Layout.postFace-{setback}"
    tabs, bores = [], []
    for i in range(4):
        left, high = divmod(i, 2)
        sign = -1 if left else 1
        v = f"{1 if high else -1}*Layout.p8PostV/2-Layout.p8PostBias"
        x = f"{sign}*Layout.p8PostX/2"
        x0 = "-97.6 mm" if left else "Layout.p8PostX/2-5 mm"
        doc.getObject(f"MeasuredPost{i+1}").setExpression("Placement.Base.x", f"-({x})")
        doc.getObject(f"MeasuredPost{i+1}").setExpression("Placement.Base.y", v)
        tabs.append(seat_box(doc,tree,f"DirectTab{i+1}","Factory-post screw tab",
                             x0,f"{v}-5.5 mm",f"{seat}-Layout.p8TabT",
                             ("102.6 mm-Layout.p8PostX/2",11,"Layout.p8TabT"),BLACK))
        # A lower wedge reaches the old side-wall web while leaving the driver axis free.
        root_edge = 96.5*sign
        inner_edge = 84*sign
        gusset = [(inner_edge,0,None,None),(root_edge,0,None,None)]
        # Seat geometry determines the world height and Y of the side reinforcement.
        bottom_n = f"{seat}-Layout.p8TabT"
        low = f"Layout.screenZ+({v}-5.5 mm)*sin(Layout.tilt)+({bottom_n})*cos(Layout.tilt)"
        aft = f"Layout.screenY+({v}+5.5 mm)*cos(Layout.tilt)-({bottom_n})*sin(Layout.tilt)"
        stations = [(root_edge,15,None,f"{low}-9 mm"),(root_edge,29,None,f"{low}+5 mm"),
                    (inner_edge,29,None,f"{low}+5 mm"),(inner_edge,27.5,None,f"{low}+3.5 mm")]
        if left:
            stations.reverse()
        tabs.append(cross_section(doc,tree,f"DirectGusset{i+1}",stations,f"{aft}-0.8 mm",
                                  "11 mm*cos(Layout.tilt)+Layout.p8TabT*sin(Layout.tilt)-1.6 mm"))
        bores.append(seat_bore(doc,tree,f"DirectPilot{i+1}","M2.5 machine-screw clearance",
                               x,v,f"{seat}-Layout.p8TabT-1 mm","3.30 mm","Layout.p8TabT+2 mm"))
        seat_bore(doc,refs,f"DirectDriver{i+1}","Rear screwdriver clearance",
                  x,v,f"{seat}-Layout.p8TabT-70 mm","6 mm","70 mm")
    old = fusion(doc,tree,"LegacyInternalStock","Retired mount stock",[
        doc.getObject(name) for name in (
            "AnchorLD","AnchorLU","AnchorRD","AnchorRU","LandingL","LandingR",
            "P6GPIOLand1","P6GPIOLand2","P6ADCLand1","P6ADCLand2")])
    extras = cut(doc,tree,"LegacyInternalOnly","Retired stock outside original shell wall",old,doc.PlugPocketShell)
    shell = cut(doc,tree,"CleanCase","Phase 7 shell without obsolete receivers",doc.ExteriorCase,extras)
    tab_stock = common(doc,tree,"DirectTabsWithinSkin","Tabs and gussets kept inside approved skin",
                       fusion(doc,tree,"DirectTabs","One-piece factory screw tabs",tabs),doc.OuterShellStock)
    shell = cut(doc,tree,"FactoryMountedCase","Direct display mount with four clearances",
                fusion(doc,tree,"DirectDisplayCase","Shell with integrated display tabs",[shell,tab_stock]),
                fusion(doc,tree,"DirectPassages","Display screw axis tools",bores))

    bezel_n = "Layout.bezelRecess-Layout.p8BezelT"
    bezel = seat_box(doc,tree,"BezelStock","Cosmetic trim blank", "-Layout.p8BezelW/2",
                     "-Layout.p8BezelH/2",bezel_n,("Layout.p8BezelW","Layout.p8BezelH","Layout.p8BezelT"),GREEN)
    rounded = corner_round(doc,tree,"BezelRound",bezel,2.8)
    window = seat_box(doc,tree,"BezelWindow","V1 clear window registered to V2 active area",
                      "Layout.glassWidth/2-Layout.activeRearLeft-(Layout.activeW+Layout.p8MaskW)/2",
                      "Layout.activeBottom-Layout.screenHeight/2-(Layout.p8MaskH-Layout.activeH)/2",
                      f"{bezel_n}-1 mm",("Layout.p8MaskW","Layout.p8MaskH","Layout.p8BezelT+2 mm"))
    product = cut(doc,prints,"IntegratedBezel","Removable flush cosmetic bezel; thin side tape optional",rounded,window)
    product.StudyColor = GREEN
    pocket = seat_box(doc,tree,"BezelPocketStock","Flush recess with tape-side fit allowance",
                      "-Layout.p8BezelW/2-Layout.p8BezelPlay","-Layout.p8BezelH/2-Layout.p8BezelPlay",
                      bezel_n,("Layout.p8BezelW+2*Layout.p8BezelPlay","Layout.p8BezelH+2*Layout.p8BezelPlay",
                               "Layout.p8BezelT+0.1 mm"))
    outer = corner_round(doc,tree,"BezelPocket",pocket,3.0)
    usb = seat_box(doc,tree,"IntegratedUSBRelief","USB release corridor concealed by removable trim",
                   "-90.35 mm","-9.50 mm","-17 mm",(8.45,19,19))
    case = cut(doc,prints,"IntegratedCase","Existing exterior with four direct display tabs",shell,
               fusion(doc,tree,"IntegratedFasciaTools","Flush trim seat and USB service window",[outer,usb]))
    return case


def structural_plate(doc, tree, prints, refs):
    seat = box(doc,tree,"IntegratedFixedSeat","Solid fixed-end load cell seat",
               (-14,"Layout.loadStart","Layout.p6CoverT-0.2 mm"),(28,20,"Layout.loadZ-Layout.p6CoverT+0.2 mm"))
    stock = [doc.ExteriorServiceCover, seat]
    drills = []
    for i in range(2):
        y = cell_center(i)
        drills.append(bore(doc,tree,f"IntegratedFixedM4_{i+1}","Straight M4 service through base",
                           (0,y,-.1),"Layout.barClear","Layout.loadZ+0.2 mm"))
        bore(doc,refs,f"IntegratedCellTool{i+1}","External socket driver", (0,y,-48),"8 mm","48 mm")
    for i,y in enumerate((113,129),1):
        stations=[(-77,3.4,None,None),(77,3.4,None,None),(77,7,None,None),(19,7,None,None),
                  (13,13,None,None),(-13,13,None,None),(-19,7,None,None),(-77,7,None,None)]
        stock.append(cross_section(doc,tree,f"FloorCrossRib{i}",stations,y,3.8))
    for side,sign in (("L",-1),("R",1)):
        stock.append(box(doc,tree,"FloorLongRib"+side,"Links mount ribs to rear foot region",
                         ((53 if sign>0 else -42)-2,105,3.45),(4,78,3.55)))
        # A raised receiver joined by two columns leaves a side wrench opening below.
        stock.append(doc.getObject("Receiver"+side))
        for i,dx in enumerate((-6,4),1):
            stock.append(box(doc,tree,f"StopRise{side}{i}","Solid receiver leg beside the lower nut",
                             (f"{sign}*Layout.stopX+({dx})*1 mm","Layout.stopY-7 mm",3.45),
                             (2,14,5.25)))
        drills.append(bore(doc,tree,"IntegratedStopClear"+side,"Straight adjustable M4 overload stop",
                           (f"{sign}*Layout.stopX","Layout.stopY",8.4),"Layout.barClear","7.8 mm"))
    adc_holes = [(2.54,2.54),(22.86,2.54),(2.54,20.32),(22.86,20.32)]
    for i,(x,y) in enumerate(adc_holes,1):
        px,py = f"-Layout.p8ADCX+{x} mm",f"Layout.p8ADCY+{y} mm"
        stock.append(bore(doc,tree,f"DirectADCPost{i}","PCB standoff with solder-side clearance",
                          (px,py,"Layout.p6CoverT-0.2 mm"),"5.10 mm","Layout.p8ADCSeat-Layout.p6CoverT+0.2 mm"))
        drills.append(bore(doc,tree,f"DirectADCPilot{i}","Parameterized M2 self-tap pilot",
                           (px,py,"Layout.p8ADCSeat-3.35 mm"),"Layout.p8ADCPilot","3.5 mm"))
        bore(doc,refs,f"DirectADCTool{i}","Screwdriver envelope with base on bench",
             (px,py,"Layout.p8ADCSeat+12 mm"),"6 mm","50 mm")
    box(doc,refs,"IntegratedADCPCB","Actual candidate Rev B/C outline and hole datum",
        ("-Layout.p8ADCX","Layout.p8ADCY","Layout.p8ADCSeat"),(25.4,22.86,1.57),GREEN)
    box(doc,refs,"IntegratedADCSolder","2 mm solder envelope between corner seats",
        ("-Layout.p8ADCX+5.25 mm","Layout.p8ADCY+0.6 mm","Layout.p8ADCSeat-2 mm"),(14.9,21.66,2))
    box(doc,refs,"IntegratedADCConnectors","Terminal height and installed lead allowance, provisional",
        ("-Layout.p8ADCX-0.27 mm","Layout.p8ADCY-10 mm","Layout.p8ADCSeat+1.57 mm"),(25.94,52.3,8.8))
    return cut(doc,prints,"IntegratedBottom","Structural bottom plate with fixed-end seat and ADC bosses",
               fusion(doc,tree,"StructuralPlateStock","Reinforced plate and integral mounts",stock),
               fusion(doc,tree,"StructuralPlateTools","M4 passages and ADC blind pilots",drills))


def cradle(doc, tree, prints):
    filler = []
    for side in ("L","R"):
        ext = doc.addObject("Part::Extrusion","GuideBridgeStock"+side)
        tree.addObject(ext)
        ext.Base = doc.getObject(f"RollGuide{side}Sketch")
        ext.DirMode = "Normal"
        ext.LengthFwd = 10.6
        ext.Solid = True
        # Extend the lower original contour only between the two stepped guide ends.
        clip = box(doc,tree,"GuideBridgeClip"+side,"Confine new material to the 1.50 mm opening",
                   (-79 if side=="L" else 55,"Layout.spoolRear-Layout.bigAxial-1.012 mm",43),(24,1.524,40))
        filler.append(common(doc,tree,"GuideBridge"+side,"Closed guide gap",ext,clip))
    obj = fusion(doc,prints,"IntegratedCradle","Approved cradle with solid adjacent guide steps",
                 [doc.ExteriorCradle,*filler])
    obj.StudyColor = GREEN
    return obj


def build():
    assert sha(BASE) == SOURCE_SHA256, BASE
    doc = App.openDocument(str(BASE))
    try:
        doc.Label = "Live Spool V2 | Phase 8 integrated fit candidate"
        doc.Comment = f"Mechanically integrated candidate on {SOURCE_COMMIT}. Physical release pending."
        parameters(doc.Layout)
        tree = group(doc,"IntegrationConstruction","Integrated manufacturing features")
        prints = group(doc,"IntegrationPrints","Fit-test pending production solids")
        refs = group(doc,"IntegrationKeepouts","Hardware and tool allowances")
        case = display(doc,tree,prints,refs)
        bottom = structural_plate(doc,tree,prints,refs)
        tray = cradle(doc,tree,prints)
        # Keep the direct and fallback GPIO options as reservations only.
        seat_box(doc,refs,"DirectGPIO68","Proposed direct GPIO connector and terminals",
                 -58,4,"-68 mm",(63,18,18),BLACK,75)
        box(doc,refs,"FallbackGPIO","Place wired block in open right bay; mounting by owner",
            (37.5,118,8.67),(29.27,63,26.33),BLACK,75)
        seat_box(doc,refs,"FallbackRibbon79","Provisional ribbon depth envelope",
                 25,23,"-79 mm",(30,11,11),BLACK,80)
        seat_box(doc,refs,"LocalGPIO85","Small provisional reserve for the ribbon bend",
                 30,24,"-85 mm",(20,8,6),BLACK,80)
        doc.recompute(None,True)
        for o in (case,bottom,tray,doc.IntegratedBezel):
            shape = world(o)
            if not shape.isValid() or len(shape.Solids)!=1:
                raise RuntimeError(f"{o.Name} invalid or disconnected: {len(shape.Solids)} solids")
            print(o.Name,shape.BoundBox,round(shape.Volume,2),flush=True)
        visible = {o.Name for o in (case,bottom,tray,doc.IntegratedBezel,doc.Rev4Housing,doc.Rev4Slide,doc.MeasuredGlass)}
        for o in doc.Objects:
            if hasattr(o,"Shape"):
                o.Visibility = o.Name in visible
        doc.saveAs(str(ASSEMBLY))
        print(ASSEMBLY,sha(ASSEMBLY),flush=True)
    finally:
        App.closeDocument(doc.Name)


if __name__ == "__main__":
    build()
