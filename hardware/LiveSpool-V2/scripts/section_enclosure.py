"""Render dimensioned Phase 3 sections from the saved assembly."""
from math import sin, cos, radians
from pathlib import Path

import FreeCAD as App
from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use("Agg")
from matplotlib.patches import Rectangle
import numpy as np

from build_enclosure import ASSEMBLY, ROOT
from section_packaging import layout, style, plane_section, dimension, note, save, INK, BLUE, AMBER, GREEN, CYAN

OUT = ROOT / "cad/assemblies/phase3-views"
DARK = "#1d252c"
S, C = sin(radians(35)), cos(radians(35))


def side(doc):
    fig,(section,detail)=layout("Display and Pi section",
        "Measured 51 mm rigid assembly and 70 mm fitted cable envelope. Allow 75 mm only at the connector and fold zones.")
    plane_section(doc,section,0,0.13,[("MainEnclosure",DARK),("MeasuredGlass",BLUE),("MeasuredFrame",BLUE),
        ("MeasuredPi",AMBER),("Floor",INK),("LoadCell",INK),("CradleSurface",GREEN),("MaximumSpool",INK),("NFCSkin",GREEN)])
    style(section,"A–A   Station centerline","Y   Front to rear","Z   Height",((-12,218),(-13,252)))
    dimension(section,(0,-6),(203.6,-6),"203.60 depth",(102,-6))
    note(section,(48,63),(5,111),"35° glass plane",BLUE)
    note(section,(91,83),(20,149),"51 mm rigid depth",AMBER)
    note(section,(188,89),(145,121),"Fixed rear NFC",GREEN)
    plane_section(doc,detail,0,-25.5,[("MainEnclosure",DARK),("MeasuredGlass",BLUE),("MeasuredFrame",BLUE),
        ("MeasuredPi",AMBER),("Ribbon70",BLUE),("AGVEE70",BLUE),("Local75",CYAN),("Floor",INK)])
    style(detail,"B   Section at X = −25.5","Y   Front to rear","Z   Height",((-8,133),(-4,111)))
    t = np.linspace(0,radians(35),32)
    detail.plot(7.5+22*np.cos(t),35+22*np.sin(t),color=BLUE,lw=1.15)
    detail.plot([7.5,33],[35,35],color=BLUE,linestyle="--",lw=1)
    detail.text(31,40,"35°",color=BLUE)
    dimension(detail,(7.5,0),(7.5,35),"35.00 lower edge",(24,20))
    note(detail,(64,12),(63,5),"8.97 rigid stack to cover",AMBER)
    note(detail,(107.5,43),(99,80),"75 local reserve",CYAN)
    save(fig,"11 Display and Pi section.png",OUT)


def mount(doc):
    fig,(front,side)=layout("Four-post display mounting",
        "Measured post datums drive the corner bridges. The outer frame clears the glass. Service access is from below.")
    style(front,"Glass-local rear view","U   From left glass edge","V   From lower glass edge",((-10,175),(-12,116)))
    front.add_patch(Rectangle((0,0),165.1,102.25,fill=False,edgecolor=DARK,lw=1.5))
    front.add_patch(Rectangle((7,10.5),154.21,85.92,fill=False,edgecolor=BLUE,linestyle="--",lw=1.25))
    for x in (5,160):
        for y in (5,97):
            front.plot(x,y,"o",ms=8,mfc="white",mec=AMBER,mew=1.8)
    dimension(front,(5,107),(160,107),"155.00 measured pitch",(82.5,107))
    dimension(front,(-5,5),(-5,97),"92.00",(-5,50))
    note(front,(5,5),(19,-4),"5.00 / 5.00 edge datum",AMBER)
    note(front,(130,96),(125,58),"154.21 × 85.92 AA",BLUE)
    keys=[("MainEnclosure",DARK),("BridgeLU",GREEN),("MeasuredPost4",AMBER),("MeasuredGlass",BLUE),
          ("MeasuredFrame",BLUE),("MeasuredPost3",AMBER),("BridgeLD",GREEN)]
    x=-(160-165.1/2)
    plane_section(doc,side,0,x,keys)
    style(side,"C–C   Through the operator-left post centers","Y   Front to rear","Z   Height",((-3,113),(5,108)))
    note(side,(96,81),(58,102),"Upper bridge",GREEN)
    note(side,(17,26),(45,19),"Lower bridge",GREEN)
    note(side,(18,35),(45,37),"Post face, 13.25\nnormal from glass",AMBER)
    note(side,(47,64),(6,92),"Glass recess 0.55\n0.50 per-edge slip",BLUE)
    save(fig,"12 Display mounting dimensions.png",OUT)


def overall(doc):
    fig,(ax,plan)=layout("Station dimensions",
        "197.00 × 203.60 × 113.60 mm stationary envelope. Top datum includes the fixed NFC allowance. Feet and spool are excluded.")
    plane_section(doc,ax,0,0.13,[("MainEnclosure",DARK),("MeasuredGlass",BLUE),("Floor",INK),("NFCSkin",GREEN),("NFCRear",GREEN)])
    style(ax,"Side elevation section","Y   Front to rear","Z   Height",((-13,221),(-17,134)))
    dimension(ax,(0,-10),(203.6,-10),"203.60 depth",(101.8,-10))
    dimension(ax,(214,0),(214,113.6),"113.60 stationary",(186,123))
    note(ax,(101,98),(124,87),"98.11 actual shell height",DARK)
    note(ax,(52,66),(19,103),"35° display",BLUE)
    plane_section(doc,plan,2,18.31,[("MainEnclosure",DARK)])
    style(plan,"Plan section and outer width","X   Width","Y   Front to rear",((-111,111),(-10,220)))
    dimension(plan,(-98.5,212),(98.5,212),"197.00 width",(0,212))
    note(plan,(98,11),(87,42),"R12 outer\nplan corners",DARK,"right")
    note(plan,(-96,87),(-69,79),"3.00 side wall",INK)
    save(fig,"17 Overall dimensions.png",OUT)


def compare():
    a,b=OUT/"16a Phase 2 appearance.local.png",OUT/"01 Front isometric.png"
    if not (a.exists() and b.exists()):
        return
    result=Image.new("RGB",(1800,1000),"white")
    draw=ImageDraw.Draw(result)
    font=Path("C:/Windows/Fonts")
    draw.text((54,17),"From Phase 2 massing to Phase 3 enclosure",fill="#172d38",
              font=ImageFont.truetype(str(font/"segoeuib.ttf"),45))
    draw.text((58,75),"Same 197 × 203.60 × 113.60 mm envelope and 35° display  •  identical viewpoint",
              fill="#4c616d",font=ImageFont.truetype(str(font/"segoeui.ttf"),24))
    for idx,path in enumerate((a,b)):
        img=Image.open(path).convert("RGB")
        img=img.crop((25,130,1775,1320))
        img.thumbnail((850,770))
        x=45+idx*885
        result.paste(img,(x,205))
        draw.text((x+25,155), "PHASE 2  /  MASSING" if idx==0 else "PHASE 3  /  ENCLOSURE",
                  fill="#334e59",font=ImageFont.truetype(str(font/"segoeuib.ttf"),24))
    result.save(OUT/"16 Phase 2 versus Phase 3.png",optimize=True)


if __name__=="__main__":
    OUT.mkdir(exist_ok=True,parents=True)
    doc=App.openDocument(str(ASSEMBLY))
    for view in (side,mount,overall):
        view(doc)
    App.closeDocument(doc.Name)
    compare()
