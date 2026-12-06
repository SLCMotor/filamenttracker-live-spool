"""Create the dimensioned Phase 6 design and manufacturing review plates."""
import FreeCAD as App
import matplotlib
matplotlib.use("Agg")
from matplotlib.patches import Rectangle

from build_service import ASSEMBLY, ROOT, V, world
from section_packaging import AMBER, BLUE, GREEN, INK, VIOLET, dimension, layout, note, plane_section, save, style

OUT = ROOT/"cad/assemblies/phase6-views"
GRAY = "#7b9198"
DARK = "#162b33"
SHELL = ("ServiceShell", INK)
COVER = ("BottomServiceCover", INK)
COOL = [("InterboardAir",BLUE),("CoolerTransfer",BLUE)]
FEET = [(f"P6Foot{s}",GRAY) for s in ("FL","FR","RL","RR")]


def sheet(title,subtitle):
    fig,axes=layout(title,subtitle)
    fig.texts[-1].set_text("LIVE SPOOL V2   /   PHASE 6 SERVICE DESIGN   /   DIMENSIONS IN MM")
    return fig,axes


def airflow(doc):
    fig,(plan,side)=sheet("Bottom ventilation and cooler free space",
        "Two banks use the clear forward plenum. The existing opening behind the touchscreen provides an additional air path.")
    plane_section(doc,plan,2,1.3,[COVER,SHELL])
    style(plan,"A–A   Vent banks, plan", "X   Width", "Y   Front to rear",((-102,102),(-8,212)))
    for x,c in ((-50.1,BLUE),(15.9,VIOLET)):
        plan.add_patch(Rectangle((x,72),40.2,20,fc=c,ec=c,alpha=.19))
    note(plan,(-29,81),(-84,113),"Intake bank",BLUE)
    note(plan,(35,81),(88,112),"Return bank",VIOLET,"right")
    note(plan,(63,23),(92,47),"22 × 22 foot seats",GRAY,"right")
    plane_section(doc,side,0,-24,[COVER,SHELL,("P6IntakeAir",BLUE),("MeasuredPi",GRAY),*COOL])
    style(side,"B–B   Open front plenum under display", "Y   Front to rear", "Z   Height",((23,120),(-10,91)))
    side.axhline(-7.44,lw=1.2,color=GRAY)
    note(side,(82,2),(98,13),"Intake from below",BLUE,"right")
    note(side,(73,29),(98,48),"Clear cooler transfer zone",BLUE,"right")
    note(side,(94,73),(117,82),"Behind-display opening",INK,"right")
    dimension(side,(84,-7.44),(84,0),"7.44 nominal underbody",(99,-4))
    save(fig,"10 Bottom ventilation.png",OUT)


def details(doc):
    fig,(bolt,foot)=sheet("Recessed M4 closure and rubber feet",
        "A captive nut takes each closure screw. Separate compression seats land over the existing adhesive rubber feet.")
    plane_section(doc,bolt,0,80.9,[SHELL,COVER,("P6Nut2",AMBER),("P6CoverHead2",GRAY)])
    style(bolt,"C–C   Front-right cover screw", "Y   Front to rear","Z   Height",((45,67),(-3,16)))
    note(bolt,(56,2.3),(45.7,2),"M4 socket head",GRAY)
    note(bolt,(56,9.4),(61,13.4),"Side-loaded nut",AMBER)
    dimension(bolt,(61.7,0),(61.7,4.35),"4.35 seat depth",(62.5,5))
    note(bolt,(55.0,7.2),(46,12),"Cover bears against lug",INK)
    plane_section(doc,foot,1,17,[SHELL,COVER,("P6FootFR",GREEN)])
    style(foot,"D–D   Front-right foot and case seat","X   Width","Z   Height",((55,102),(-10,18)))
    foot.axhline(-7.44,color=GRAY,lw=1)
    dimension(foot,(63,1.7),(85,1.7),"22.00 pad",(72,3.2))
    dimension(foot,(60,-7.44),(60,0),"7.44 below rim",(66,-9))
    note(foot,(80,5.95),(86,12),"Compression seat",INK)
    save(fig,"12 Recessed fastener and foot.png",OUT)


def plate(doc):
    fig,(lo,hi)=sheet("Full-width plate assessment",
        "Both plate trials occupy existing functional space. The production geometry retains the open center and four removable bridges.")
    for ax,z,key in ((lo,10,"P6FullPlateLow"),(hi,52,"P6FullPlateRaised")):
        plane_section(doc,ax,1,94,[SHELL,("MeasuredPi",GRAY),("P6PowerRoute",BLUE),("HDMIRoute",VIOLET),(key,AMBER)])
        style(ax,"E   Low plate trial" if ax is lo else "F   Raised plate trial","X   Width","Z   Height",((-104,104),(0,93)))
        ax.add_patch(Rectangle((-94,z),188,3.2,ec=AMBER,fc=AMBER,alpha=.22))
    note(lo,(10,12),(-56,30),"Power corridor crosses proposed plate",BLUE)
    note(hi,(4,53),(-54,72),"Raised plate crosses display/Pi volume",VIOLET)
    note(hi,(80,38),(98,27),"Service opening retained",INK,"right")
    save(fig,"14 Stationary plate assessment.png",OUT)


def dimensions(doc):
    fig,(plan,section)=sheet("Dimensioned bottom service cover",
        "Plan dimensions use the station centerline and front edge. Four separate foot seats and two rounded vent banks are built into the cover.")
    plane_section(doc,plan,2,.12,[COVER])
    style(plan,"G–G   Underside plan","X   Width","Y   Front to rear",((-116,116),(-18,218)))
    dimension(plan,(-95.28,-7),(95.28,-7),"190.56 cover width",(0,-9))
    dimension(plan,(102,3.22),(102,200.38),"197.16 cover length",(91,110))
    note(plan,(91,196),(55,204),"R8.78 cover corner",INK,"right")
    note(plan,(-74,180),(-47,186),"22 × 22 foot pad",GREEN)
    note(plan,(-25,82),(-87,102),"7 × 3.4 slots per bank",BLUE)
    note(plan,(-80.9,163.1),(10,158),"Left rear M4 shifted for ADC",AMBER)
    plane_section(doc,section,1,56,[SHELL,COVER,("P6CoverHead2",AMBER)])
    style(section,"H–H   Service seam and seat","X   Width","Z   Height",((68,102),(-3,18)))
    dimension(section,(95.28,1.5),(95.5,1.5),"0.22 seam",(94,4.2))
    dimension(section,(70,0),(70,3.6),"3.60 plate",(73,5.5))
    dimension(section,(78,0),(78,7.2),"7.20 tower",(82,12.5))
    note(section,(80.9,2),(91,15),"Recessed socket head",AMBER,"right")
    save(fig,"15 Dimensioned bottom cover.png",OUT)


def orientation(doc):
    fig,(bed,detail)=sheet("Bambu Lab X2D print orientation",
        "The case and cover print service side down with 10 mm brims. Print the carriers and jaw parts separately.")
    style(bed,"I   Centered X2D left-nozzle build plate","X   Plate","Y   Plate",((-8,263),(-8,263)))
    bed.add_patch(Rectangle((0,0),256,256,fc="#f1f5f6",ec=INK,lw=1.3))
    bed.add_patch(Rectangle((19.5,16.2),217,223.6,fc="#d6ebe1",ec=GREEN,alpha=.8))
    bed.add_patch(Rectangle((29.5,26.2),197,203.6,fc="none",ec=GRAY,lw=1.1,ls="--"))
    bed.add_patch(Rectangle((32.72,29.42),190.56,197.16,fc="#8a9d9f",ec=INK,alpha=.9))
    bed.text(128,153,"190.56 × 197.16\nservice cover",ha="center",color="white",weight="bold")
    bed.text(128,22.5,"CASE + 10 MM BRIM",ha="center",va="center",color=GREEN,fontsize=8)
    style(detail,"J   Verify support-sensitive local features","Y   Front to rear","Z   Height",((45,88),(-4,18)))
    plane_section(doc,detail,0,80.9,[COVER,SHELL])
    detail.plot((45,88),(0,0),lw=2.7,color=BLUE)
    note(detail,(56,4.35),(46,9),"Check the cap-pocket bridge",AMBER)
    note(detail,(58,11.4),(70,15),"Use targeted interface\nunder shelf if needed",AMBER)
    note(detail,(77,0),(83,-2.4),"Build plate",BLUE,"right")
    save(fig,"16 X2D print orientation.png",OUT)


def run():
    OUT.mkdir(parents=True,exist_ok=True)
    doc=App.openDocument(str(ASSEMBLY))
    for render in (airflow,details,plate,dimensions,orientation):
        render(doc)
    App.closeDocument(doc.Name)


if __name__ == "__main__":
    run()
