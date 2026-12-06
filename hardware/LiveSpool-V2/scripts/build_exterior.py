"""Native Phase 7 exterior features on the approved Phase 6 checkpoint."""
import FreeCAD as App

from build_packaging import ROOT, V, group, new, world
from build_nfc import BLACK, GREEN
from build_service import ASSEMBLY as PHASE6

ASSEMBLY = ROOT / "cad/assemblies/Live Spool V2 - Phase 7 Exterior.FCStd"

# These are edge IDs on the immutable Phase 6 source shapes. The screen entry
# loop is matched back to its original curves after the disjoint crown cut.
CASE_CROWN = (509, 510, 511, 512, 513, 514, 517, 518, 520, 521, 524, 530, 532, 533,
              535, 536, 540, 541, 542, 543, 544, 545, 601, 727, 728)
CASE_SCREEN = (408, 411, 413, 414, 416, 418, 421, 422)
COVER_TOE = (98, 100, 101, 103, 105, 108, 109, 111)
CRADLE_EDGES = (3, 40, 110, 118, 256, 266, 316, 320)
NFC_CAP = (45, 47, 49)
NFC_LIPS = (30, 39, 41, 51, 52)

# Map inherited product roles to the Phase 7 manufactured outputs.
FINISHED = {
    "ServiceShell": "ExteriorCase",
    "MovingCradle": "ExteriorCradle",
    "NFCFixedHousing": "ExteriorNFCHousing",
    "NFCSlidingCover": "ExteriorNFCSlide",
    "BottomServiceCover": "ExteriorServiceCover",
}
TINTS = {
    "ExteriorCase": BLACK,
    "ExteriorCradle": GREEN,
    "ExteriorNFCHousing": BLACK,
    "ExteriorNFCSlide": GREEN,
    "ExteriorServiceCover": BLACK,
}


def assert_valid(obj):
    result = world(obj)
    if (result.isNull() or not result.isValid() or len(result.Solids) != 1
            or any(fault in obj.State for fault in ("Invalid", "Error"))):
        raise RuntimeError(f"Invalid manufacture feature {obj.Name}: {obj.getStatusString()}")
    return result


def equivalent_edges(reference, revised, numbers):
    matches = []
    for number in numbers:
        former = reference.Edges[number-1]
        indices = [
            i for i, edge in enumerate(revised.Edges, 1)
            if abs(edge.Length-former.Length) < .001
            and (edge.CenterOfMass-former.CenterOfMass).Length < .001
        ]
        if len(indices) != 1:
            raise RuntimeError(f"Cannot locate original screen edge {number}: {indices}")
        matches.append(indices[0])
    return matches


def trim(doc, parent, kind, base, indices, size, key, label, purpose, tint):
    obj = new(doc, parent, "Part::"+kind, key, label, tint)
    obj.Base = base
    obj.Edges = [(i,size,size) for i in indices]
    obj.addProperty("App::PropertyString", "FinishIntent", "Exterior").FinishIntent = purpose
    return obj


def show_finish(doc):
    for source, product in FINISHED.items():
        doc.getObject(source).Visibility = False
        obj = doc.getObject(product)
        obj.Visibility = True
        color = TINTS[product]
        obj.ViewObject.ShapeColor = color
        obj.ViewObject.DiffuseColor = [color]*len(obj.Shape.Faces)


def build():
    doc = App.openDocument(str(PHASE6))
    doc.Label = "Live Spool V2 | Phase 7 exterior refinement"
    doc.Comment = "Subtractive edge finishes on approved Phase 6 stationary and moving geometry."
    construction = group(doc, "ExteriorConstruction", "Phase 7 | edge preparation")
    printed = group(doc, "ExteriorFabrication", "Phase 7 | finished exterior parts")

    case = doc.ServiceShell
    shoulder = trim(doc, construction, "Chamfer", case, CASE_CROWN, .85,
                    "ExteriorShoulder", "0.85 mm exterior shoulder bevel",
                    "Continuous narrow highlight along the outer shoulders and across the fascia transitions.",
                    BLACK)
    doc.recompute(None, True)
    screen = equivalent_edges(world(case), assert_valid(shoulder), CASE_SCREEN)
    trim(doc, printed, "Chamfer", shoulder, screen, .40,
         "ExteriorCase", "Matte black enclosure | exterior shoulders and clean touchscreen surround",
         "0.40 mm screen entry bevel. The glass seat, aperture below the bevel and USB relief stay at their approved geometry.",
         BLACK)
    trim(doc, printed, "Fillet", doc.MovingCradle, CRADLE_EDGES, .70,
         "ExteriorCradle", "Bambu green cradle | rounded wing crests and apron edges",
         "Ease the hand-facing crests and outward longitudinal apron lips away from the spool seating track.",
         GREEN)
    trim(doc, printed, "Chamfer", doc.NFCFixedHousing, NFC_CAP, .55,
         "ExteriorNFCHousing", "Matte black NFC housing | top cap bevel",
         "Soften the outward upper edge of the cap while retaining the bottom deck attachments and board seat.",
         BLACK)
    trim(doc, printed, "Fillet", doc.NFCSlidingCover, NFC_LIPS, .28,
         "ExteriorNFCSlide", "Bambu green NFC slide | rounded face lips",
         "Ease only the forward outermost face edges. The central scan film, NFC mark, rails and detent remain in place.",
         GREEN)
    trim(doc, printed, "Chamfer", doc.BottomServiceCover, COVER_TOE, .44,
         "ExteriorServiceCover", "Matte black bottom cover | small underside edge break",
         "Relieve the first-layer toe while preserving the 0.22 mm mating reveal, feet, vents and screw seats.",
         BLACK)
    doc.recompute(None, True)
    for name in FINISHED.values():
        assert_valid(doc.getObject(name))
    if App.GuiUp:
        construction.Visibility = False
        show_finish(doc)
    return doc


if __name__ == "__main__":
    doc = build()
    for old, new_name in FINISHED.items():
        result = assert_valid(doc.getObject(new_name))
        print(new_name,result.BoundBox,round(world(doc.getObject(old)).Volume-result.Volume,3))
    doc.saveAs(str(ASSEMBLY))
