"""Render the proposed NFC parts and their relevant construction sections."""
import numpy as np
import FreeCAD as App

from build_nfc_gravity import ASSEMBLY, ROOT, V, world
from section_packaging import AMBER, BLUE, INK, dimension, layout, note, plane_section, save, style

OUT = ROOT / "cad/assemblies/phase8-nfc-gravity-views"
SLATE = "#508382"
HOUSING = ("GravityHousing",INK)
SLIDE = ("GravitySlide",SLATE)


def page(title, subtitle, columns):
    fig, axes = layout(title,subtitle,columns)
    fig.texts[-1].set_text("LIVE SPOOL V2   /   PHASE 8 NFC COUPON REVISION   /   DIMENSIONS IN MM")
    return fig,axes


def view(ax, parts, title):
    camera = np.array([.55,-1.0,.71])
    camera /= np.linalg.norm(camera)
    right = np.cross([0,0,1],camera)
    right /= np.linalg.norm(right)
    up = np.cross(camera,right)
    projection = np.array([right,up,camera])
    light = np.array([.35,-.55,.76])
    triangles = []
    for shape,tint in parts:
        vertices,faces = shape.tessellate(.09)
        vertices = np.array([[p.x,p.y,p.z] for p in vertices])
        points = vertices @ projection.T
        for face in faces:
            a,b,c = vertices[list(face)]
            normal = np.cross(b-a,c-a)
            amplitude = np.linalg.norm(normal)
            if amplitude < 1e-8 or np.dot(normal,camera) <= 0:
                continue
            shade = .65+.43*max(0,np.dot(normal/amplitude,light))
            triangles.append((points[list(face)],np.clip(np.array(tint)*shade,0,1)))
    boundary = np.concatenate([p for p,_ in triangles])
    minimum = boundary[:,:2].min(axis=0)
    span = boundary[:,:2].max(axis=0)-minimum
    scale = 720/max(span)
    width,height = (np.ceil(span*scale).astype(int)+16)
    frame = np.ones((height,width,3))
    depth = np.full((height,width),-np.inf)
    for vertices,tint in triangles:
        xy = (vertices[:,:2]-minimum)*scale+8
        x0,y0 = np.floor(xy.min(axis=0)).astype(int)
        x1,y1 = np.ceil(xy.max(axis=0)).astype(int)+1
        y,x = np.ogrid[y0:y1,x0:x1]
        a,b,c = xy
        div = (b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(div) < 1e-8:
            continue
        u = ((b[1]-c[1])*(x-c[0])+(c[0]-b[0])*(y-c[1]))/div
        v = ((c[1]-a[1])*(x-c[0])+(a[0]-c[0])*(y-c[1]))/div
        w = 1-u-v
        z = u*vertices[0,2]+v*vertices[1,2]+w*vertices[2,2]
        layer = depth[y0:y1,x0:x1]
        visible = (u >= -1e-8) & (v >= -1e-8) & (w >= -1e-8) & (z > layer)
        layer[visible] = z[visible]
        frame[y0:y1,x0:x1][visible] = tint
    ax.imshow(frame,origin="lower",interpolation="hanning")
    ax.set_title(title,fontweight="semibold",color=INK)
    ax.set_axis_off()


def views(doc):
    fixed,slide = (world(doc.getObject(key)) for key,_ in (HOUSING,SLIDE))
    fig,axes = page("Gravity-retained NFC slide",
                    "The coupon pair preserves the entry and seating ends. Slide color is selectable.",3)
    black,sage = (.24,.29,.33),(.36,.57,.56)
    view(axes[0],[(fixed,black),(slide,sage)],"Full pair · seated")
    view(axes[1],[(fixed,black),(slide.translated(V(0,0,22)),sage)],"Full pair · slide lifted")
    samples = [(world(doc.GravityCouponHousing),black),
               (world(doc.GravityCouponSlide).translated(V(33,-2,25)),sage)]
    view(axes[2],samples,"Test coupons · separated")
    save(fig,"01 Seated, lifted and coupon views.png",OUT)

    fig,(a,b,c) = page("Entry, stop and scan wall",
                       "The guide mouth opens over 3.25 mm. The face thickens inward and the spool-facing plane stays fixed.",3)
    for z, tint, label in ((107.5,INK,"Running channel"),(113.25,AMBER,"Entry")):
        plane_section(doc,a,2,z,[("GravityHousing",tint)])
        a.plot([],[],color=tint,label=label)
    plane_section(doc,a,2,107.5,[SLIDE])
    a.plot([],[],color=SLATE,label="Slide")
    style(a,"A · Right guide","X   Width","Y   Depth",((20.8,28.2),(188.6,197.6)))
    note(a,(25.14,190.8),(25.4,194.6),"Tapered mouth",AMBER)
    note(a,(26.8,191.35),(25.3,189.15),"2.80 wall",INK)
    a.legend(loc="upper left",fontsize=7.8)
    plane_section(doc,b,0,17.2,[HOUSING,SLIDE])
    style(b,"B · Lower seat","Y   Depth","Z   Height",((188.2,194.9),(52.6,60.5)))
    note(b,(190.1,55.6),(191.9,57.6),"Positive stop",INK)
    note(b,(191.4,58.5),(191.9,59.45),"2.00 face",SLATE)
    plane_section(doc,c,0,0,[HOUSING,SLIDE,("PN532PCB",BLUE)])
    style(c,"C · Flush cap and grip","Y   Depth","Z   Height",((188.2,203.8),(104.8,115.9)))
    note(c,(190.6,113.6),(188.65,115.0),"Flush top",SLATE)
    note(c,(192.9,112.8),(196.8,114.95),"10 wide grip",INK)
    note(c,(194.0,109.4),(196.0,107.3),"PN532",BLUE)
    save(fig,"02 Guide, stop and flush cap sections.png",OUT)


def clearance(doc):
    fig,(station,detail) = page("NFC scan clearance",
                              "Both spool envelopes share the rear flange datum. The antenna remains centered on the established tag height.",2)
    large = ("MaximumSpool","#9cabb0")
    small = ("MinimumSpool",AMBER)
    pcb = ("PN532PCB",BLUE)
    plane_section(doc,station,0,0,[large,small,HOUSING,SLIDE,pcb])
    style(station,"D · Spool and reader section","Y   Depth","Z   Height",((115,212),(38,247)))
    note(station,(129,200),(122,232),"Ø200 spool")
    note(station,(151.4,145),(120,161),"Ø140 spool",AMBER)
    note(station,(190.3,88.5),(127,84),"Scan center Z88.50",SLATE)
    plane_section(doc,detail,0,0,[large,small,HOUSING,SLIDE,pcb])
    style(detail,"E · Scan stack away from the symbol","Y   Depth","Z   Height",((186,204),(73,100)))
    dimension(detail,(187.9,99),(189.4,99),"1.50 air",(188.65,99.4),AMBER)
    dimension(detail,(189.4,92),(191.4,92),"2.00 PETG",(190.4,92.5),SLATE)
    dimension(detail,(191.4,83),(193.05,83),"1.65 to board",(192.225,83.5),BLUE)
    note(detail,(193.9,77),(196.35,78.7),"PN532 board",BLUE)
    save(fig,"03 Scan wall and spool clearance.png",OUT)


if __name__ == "__main__":
    OUT.mkdir(parents=True,exist_ok=True)
    doc = App.openDocument(str(ASSEMBLY))
    try:
        views(doc)
        clearance(doc)
    finally:
        App.closeDocument(doc.Name)
