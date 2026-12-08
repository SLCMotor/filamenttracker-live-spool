"""Review sections of the final bezel, rear passage and underside fasteners."""
import FreeCAD as App
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
import Part

from build_enclosure import TILT
from build_final_mechanical import ASSEMBLY, ROOT, V, world
from section_packaging import AMBER, BLUE, GREEN, INK, dimension, note, plane_section, save, style

OUTPUT = ROOT/"cad/assemblies/phase8-final-mechanical-views"


def display_section(doc, ax):
    """Draw a transverse section through a working bezel rib in screen axes."""
    datum=App.Placement(V(0,doc.Layout.screenY.Value,doc.Layout.screenZ.Value),TILT).inverse()
    face=Part.Face(Part.makePolygon([V(-110,-40,-20),V(0,-40,-20),
                                    V(0,-40,8),V(-110,-40,8),V(-110,-40,-20)]))
    for name,color in (("FinalCase",INK),("FinalBezel",GREEN),("MeasuredGlass",BLUE)):
        shape=world(doc.getObject(name))
        shape.Placement=datum.multiply(shape.Placement)
        paths=[[(v.x,v.z) for v in edge.discretize(Deflection=.03)]
               for edge in shape.section(face).Edges if edge.Length>.01]
        ax.add_collection(LineCollection(paths,colors=color,linewidths=1.5,zorder=3))
    style(ax,"3 mm flush bezel and rib","X across screen","N outward from old glass datum",
          ((-96,-78),(-3.4,4.3)))
    dimension(ax,(-79.8,-.65),(-79.8,2.35),"3.00",(-79.8,.85),GREEN)
    note(ax,(-91.47,0.9),(-94.8,4),"Rounded rib",GREEN)
    note(ax,(-81.7,-.84),(-87.2,-2.9),"0.35 to glass",BLUE)


def render(doc):
    fig,((bezel,nfc),(closure,load))=plt.subplots(2,2,figsize=(12,8.8),layout="constrained")
    fig.suptitle("Live Spool V2 · Final Phase 8 mechanical fit",fontsize=21,color=INK)
    display_section(doc,bezel)

    plane_section(doc,nfc,2,50,[("FinalCase",INK),("Rev4Housing",BLUE)])
    style(nfc,"NFC connector passage · Z = 50 mm","X width","Y depth",((-23,23),(188,207)))
    dimension(nfc,(-6.2,198),(6.2,198),"12.40 clear",(0,198),BLUE)
    note(nfc,(-17,194.4),(-22,205),"Existing M4 axis",AMBER)
    note(nfc,(2.7,202.6),(-7.5,205.5),"Passage aligned to shoe",BLUE)

    plane_section(doc,closure,1,56,[("FinalCase",INK),("FinalBottom",BLUE)])
    style(closure,"Body closure · underside self-tapper","X width","Z height",((69,101),(-5,25)))
    note(closure,(80.9,10),(70.5,19),"Blind pilot",AMBER)
    note(closure,(80.9,2.2),(70.3,-3),"Recessed head",BLUE)
    note(closure,(88.3,4),(93,1),"Direct bearing",INK,"right")

    plane_section(doc,load,0,0,[("FinalBottom",INK),("MeasuredBar",AMBER)])
    style(load,"Fixed load-cell mount","Y depth","Z height",((104,135),(-5,32)))
    note(load,(114.5,4.5),(105,-2.3),"Socket-head recess",BLUE)
    note(load,(118,16.5),(107,27),"Fixed face",AMBER)
    dimension(load,(114.5,20.5),(124.5,20.5),"10.00 pitch",(119.5,23.3),AMBER)
    OUTPUT.mkdir(parents=True,exist_ok=True)
    save(fig,"01 Final mechanical interfaces.png",OUTPUT)


if __name__=="__main__":
    doc=App.openDocument(str(ASSEMBLY))
    try:
        render(doc)
    finally:
        App.closeDocument(doc.Name)
