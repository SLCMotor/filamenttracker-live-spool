"""One review sheet of the integrated assembly and service interfaces."""
import FreeCAD as App
import matplotlib.pyplot as plt

from build_integrated import ASSEMBLY, ROOT, world
from section_nfc_gravity import view
from section_packaging import AMBER, BLUE, GREEN, INK, note, plane_section, save, style

DEST = ROOT/"cad/assemblies/phase8-integration-views"


def render(doc):
    fig, axes = plt.subplots(2,2,figsize=(13,9),layout="constrained")
    fig.suptitle("Live Spool V2 · Integrated Phase 8 fit candidate",fontsize=21,color=INK)
    ax=axes[0,0]
    parts=[("IntegratedCase",(.23,.28,.32)),("IntegratedBezel",(.37,.55,.34)),
           ("IntegratedCradle",(.34,.59,.34)),("MeasuredGlass",(.30,.46,.62)),
           ("Rev4Housing",(.28,.33,.36)),("Rev4Slide",(.38,.43,.46))]
    view(ax,[(world(doc.getObject(k)),color) for k,color in parts],"Assembled exterior")
    ax=axes[0,1]
    keys=[("IntegratedCase",INK),("IntegratedBezel",GREEN),("MeasuredGlass",BLUE),
          ("MeasuredPost3",AMBER),("DirectPilot3",AMBER)]
    plane_section(doc,ax,0,-77.45,keys)
    style(ax,"Direct rear screw and flush trim","Y   Station depth","Z   Height",((4,58),(13,54)))
    note(ax,(23,23),(30,19),"Rear driver access",AMBER)
    note(ax,(10,34),(19,44),"Flush bezel",GREEN)
    ax=axes[1,0]
    keys=[("IntegratedBottom",INK),("IntegratedADCPCB",GREEN),("IntegratedADCSolder",AMBER)]
    plane_section(doc,ax,1,152.32,keys)
    style(ax,"Structural bottom plate and electronics bay","X   Width","Z   Height",((-84,-40),(-1,25)))
    note(ax,(-69.46,8),(-82,16),"NAU7802 on integrated posts",GREEN)
    near=ax.inset_axes([.62,.57,.35,.36])
    plane_section(doc,near,1,114.5,[("IntegratedBottom",INK),("MeasuredBar",AMBER)])
    style(near,"Fixed cell seat","","",((-19,19),(1,31)))
    ax=axes[1,1]
    keys=[("IntegratedCase",INK),("Rev4Housing",BLUE),("Rev4Slide",GREEN)]
    plane_section(doc,ax,0,17,keys)
    style(ax,"Approved NFC shoe and service slide","Y   Rear shelf","Z   Height",((181,218),(34,119)))
    note(ax,(194.4,52),(184,40),"M4 axis",AMBER)
    note(ax,(208,74),(215,84),"Rear slide",GREEN,"right")
    DEST.mkdir(parents=True,exist_ok=True)
    save(fig,"01 Integrated interfaces.png",DEST)


if __name__=="__main__":
    d=App.openDocument(str(ASSEMBLY))
    try:
        render(d)
    finally:
        App.closeDocument(d.Name)
