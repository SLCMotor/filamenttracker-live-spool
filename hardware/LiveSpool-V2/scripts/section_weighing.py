"""Draw the six dimensioned, geometry-derived Phase 4 review figures."""
import json
from math import sin, cos, radians

import FreeCAD as App
import matplotlib
matplotlib.use("Agg")
from matplotlib.patches import Rectangle

from build_weighing import ASSEMBLY, ROOT
from section_packaging import layout, style, plane_section, dimension, note, save, INK, BLUE, AMBER, GREEN, VIOLET

OUT=ROOT/"cad/assemblies/phase4-views"
GRAY="#8196a0"
DARK="#1b3139"


def seating(doc,details):
    fig,(view,zoom)=layout("One seating profile for both spools",
          "Two 20° faces produce a positive gravity return. The Ø200 bottom and the NFC tag datum stay at their approved elevations.")
    parts=[("MaximumSpool",INK),("MinimumSpool",GRAY),("MovingCradle",GREEN)]
    for ax in (view,zoom):
        plane_section(doc,ax,1,171.11,parts)
    style(view,"A–A   Section through both rear-aligned spool cases","X   Width","Z   Height",
          ((-107,107),(22,250)))
    note(view,(-97,140),(-80,219),"Ø200")
    note(view,(69,109),(90,184),"Ø140",GRAY,"right")
    note(view,(33,46),(84,84),"Bambu green seating faces",GREEN,"right")
    style(zoom,"B   Tangent support and center relief","X   Width","Z   Height",((-77,77),(26,73)))
    a=sin(radians(20)); c=cos(radians(20))
    small=details["small_bottom_z"]
    for r,z,color in ((100,40.5,BLUE),(70,small,GRAY)):
        for sig in (-1,1):
            zoom.plot(sig*r*a,z+r*(1-c),"o",ms=5,color=color,zorder=8)
    note(zoom,(100*a,40.5+100*(1-c)),(42,68),"Ø200 tangent",BLUE)
    note(zoom,(-70*a,small+70*(1-c)),(-73,61),"Ø140 tangent",GRAY)
    note(zoom,(0,details["small_bottom_z"]),(13,28),"Large bottom Z40.50\nSmall bottom Z38.57",INK)
    dimension(zoom,(-62,55),(62,55),"124 ramp span",(0,58),GREEN)
    save(fig,"05 Cradle seating section.png",OUT)


def isolation(doc):
    fig,(ax,side)=layout("Non-contact weighing isolation",
        "The moving apron overlaps the stationary shadow ledge in plan. The load still passes only through the rear end of the bar.")
    plane_section(doc,ax,1,148.3,[("WeighingShell",INK),("MovingCradle",GREEN),("StationaryFrame",GRAY)])
    style(ax,"C–C   Right-hand section of the overlap","X   Width","Z   Height",((52,101),(28,63)))
    dimension(ax,(73.5,45),(73.5,48),"3.00 vertical", (69,42),GREEN)
    dimension(ax,(72.5,50),(74.5,50),"2.00 overlap",(74,54),BLUE)
    note(ax,(75,47),(83,58),"Moving green apron",GREEN)
    note(ax,(84,44),(90,37),"Fixed black ledge",INK)
    plane_section(doc,side,0,0.17,[("WeighingShell",INK),("MovingCradle",GREEN),("MeasuredBar",GRAY),
          ("StationaryFrame",BLUE),("NFCSkin",INK),("MaximumSpool",GRAY)])
    style(side,"D   Centerline, large spool case","Y   Front to rear","Z   Height",((101,201),(8,96)))
    dimension(side,(187.9,71),(189.4,71),"1.50 NFC air",(178,74),BLUE)
    note(side,(151,24),(123,72),"Free center span",BLUE)
    note(side,(112.9,37),(127,60),"Moving cradle never rests\non the shell",GREEN)
    save(fig,"10 Isolation sections.png",OUT)


def overload(doc):
    fig,(detail,side)=layout("Adjustable overload stop",
        "Backed-off CAD illustration only. Establish actual travel and prove stop order using a rigid dummy before applying load to the cell.")
    plane_section(doc,detail,0,19,[("StationaryFrame",INK),("StopHeadR",AMBER),("StopShaftR",AMBER),
          ("StopHexR1",GRAY),("StopHexR2",GRAY),("MovingCradle",GREEN),("Floor",INK)])
    style(detail,"E–E   Through right M4 adjustment axis","Y   Front to rear","Z   Height",((157,190),(0,47)))
    dimension(detail,(174.5,25.3),(174.5,27.5),"2.20 example gap",(166,25),AMBER)
    note(detail,(173,30),(160,41),"Moving strike face",GREEN)
    note(detail,(173,15.5),(160,52-13),"Upper nut",INK)
    note(detail,(174.5,6),(180,4.4),"Lower jam nut",INK)
    plane_section(doc,side,1,174.5,[("StationaryFrame",INK),("StopHeadL",AMBER),("StopHeadR",AMBER),
          ("StopShaftL",AMBER),("StopShaftR",AMBER),("MovingCradle",GREEN),("MeasuredBar",GRAY)])
    style(side,"F   Two symmetric contact stations","X   Width","Z   Height",((-35,35),(0,47)))
    dimension(side,(-19,11),(19,11),"38.00 between axes",(0,9))
    note(side,(-19,25.3),(-30,42),"Adjusters stay fixed",AMBER)
    note(side,(4,22),(14,16),"Aluminum bar",GRAY)
    save(fig,"11 Overload stop detail.png",OUT)


def load_path(doc):
    fig,(ax,front)=layout("Load path and attachment datums",
        "Cradle and spool load enter the moving end. A fixed end transfers load through the crossweb and both shell-side landings.")
    plane_section(doc,ax,0,0.132,[("StationaryFrame",INK),("MovingCradle",GREEN),("MeasuredBar",GRAY),
           ("MaximumSpool",GRAY),("Floor",INK)])
    style(ax,"G–G   Centerline load path","Y   Front to rear","Z   Height",((98,194),(0,118)))
    for start,end,message,pos,c in [
        ((153.9,110),(153.9,46),"Spool and cradle force",(160,98),GREEN),
        ((169.8,40),(169.8,27),"Rear moving pair",(165,56),GREEN),
        ((126,24),(116,24),"Fixed pair",(108,42),BLUE),
        ((115,19),(115,8),"Case-bound frame",(121,12),BLUE),
    ]:
        ax.annotate("",end,start,arrowprops={"arrowstyle":"-|>","lw":1.55,"color":c})
        ax.text(*pos,message,fontsize=8.5,color=c)
    plane_section(doc,front,1,112.21,[("StationaryFrame",INK),("WeighingShell",GRAY),("MeasuredBar",AMBER)])
    style(front,"H–H   Transverse frame and case supports","X   Width","Z   Height",((-104,104),(0,45)))
    dimension(front,(-89.5,7),(89.5,7),"179 mounting-axis span",(0,5))
    note(front,(-66,18),(-91,39),"Deep tapered web",INK)
    note(front,(90,23),(96,37),"Case side landing",BLUE,"right")
    note(front,(0,18),(16,40),"Fixed cell seat",AMBER)
    save(fig,"12 Load path.png",OUT)


def drawing(doc):
    fig,(top,end)=layout("Dimensioned cradle",
        "Usable axial depth is 75 mm. The large-spool keeper reserves the rear 68 mm plus 1 mm axial float. Dimensions in mm.")
    plane_section(doc,top,2,53.61,[("MovingCradle",GREEN)])
    style(top,"J–J   Plan section through seating faces","X   Width","Y   Front to rear",((-84,84),(100,199)))
    dimension(top,(-75,191),(75,191),"150 outer width",(0,194),GREEN)
    dimension(top,(79,112.9),(79,187.9),"75.00 usable",(68,152),GREEN)
    note(top,(72,117),(15,107),"Size-selective front guides",INK)
    note(top,(61,146),(21,157),"Moving side return",INK)
    plane_section(doc,end,0,0.141,[("MovingCradle",GREEN),("MeasuredBar",GRAY)])
    style(end,"K–K   Rear screw seats and axial keepers","Y   Front to rear","Z   Height",((104,194),(20,59)))
    dimension(end,(112.9,51),(187.9,51),"75 usable depth",(150,54),GREEN)
    dimension(end,(169.8,23),(179.8,23),"10 pitch",(175,26),BLUE)
    note(end,(169.8,35),(145,47),"Recessed rear M4 pair",INK)
    note(end,(188.7,40),(185,47),"Rear stop",INK,"right")
    save(fig,"13 Cradle dimensions.png",OUT)


def print_orientation(doc,exported):
    fig,axes=layout("X2D preliminary print orientation",
        "Print parts separately. Matte black PETG on the left nozzle for stationary parts and Bambu green PETG for the cradle.",3)
    fig.subplots_adjust(wspace=.38)
    for ax,key,title in zip(axes,("WeighingShell","StationaryFrame","MovingCradle"),
                           ("Shell, service side down","Frame, underside down","Cradle, seats up")):
        x,y,z=exported["MainEnclosure" if key=="WeighingShell" else key]["model_xyz_mm"]
        brim=(x+20,y+20)
        ax.add_patch(Rectangle((0,0),256,256,facecolor="#f1f4f5",edgecolor=INK,lw=1.5))
        ax.add_patch(Rectangle((128-brim[0]/2,128-brim[1]/2),*brim,facecolor="#cfecdb",edgecolor=GREEN,lw=1.2))
        ax.add_patch(Rectangle((128-x/2,128-y/2),x,y,facecolor=GREEN if key=="MovingCradle" else "#354951",alpha=.9))
        style(ax,title,"X   Left nozzle","Y   Plate axis",((-4,260),(-4,260)))
        ax.text(128,53,f"10 mm brim\n{brim[0]:.2f} × {brim[1]:.2f}",ha="center",va="center",fontsize=9,
                bbox={"facecolor":"white","alpha":.9,"edgecolor":"none"})
        foot={"WeighingShell":"Check ledges and screen bridge","StationaryFrame":"Check underside head wells",
              "MovingCradle":"Support wings and strike pads"}[key]
        ax.text(.5,-.19,foot,transform=ax.transAxes,fontsize=8.5,ha="center",color=INK)
    save(fig,"15 X2D print orientation.png",OUT)


if __name__=="__main__":
    data=json.loads((ROOT/"validation/phase4-results.json").read_text())
    OUT.mkdir(parents=True,exist_ok=True)
    doc=App.openDocument(str(ASSEMBLY))
    seating(doc,data["datums_mm"])
    for view in (isolation,overload,load_path,drawing):
        view(doc)
    print_orientation(doc,data["X2D_exports"])
    App.closeDocument(doc.Name)
