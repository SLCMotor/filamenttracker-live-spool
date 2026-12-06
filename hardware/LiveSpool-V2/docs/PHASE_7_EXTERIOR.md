# Phase 7 exterior refinement

Phase 7 keeps the approved appliance shape and uses small edge treatments to join the matte black case, green cradle and enclosed NFC reader visually. The 197.00 × 203.60 × 113.60 mm stationary envelope, R12 plan corners and 35° near-flush touchscreen carry forward. The existing opening behind the touchscreen remains open for airflow and service.

## Geometry changes

| Part | Finished geometry | Reason and preserved areas |
| --- | --- | --- |
| Main enclosure | **0.85 mm bevel** along the outer shoulders, around the front and rear, and across the main fascia transitions. **0.40 mm bevel** at the touchscreen opening. | The outer bevel gives the front and side profiles a continuous highlight with a softer corner transition. The screen entry bevel regularizes the visible reveal while preserving the glass seat and the aperture below that bevel. The small rear reveal passes behind the NFC housing and stays clear of the two case attachment pads. |
| Universal green cradle | **R0.70 mm** at the exposed wing crests and outside apron lips. | These are the edges most visible with the spool removed. The spool seating faces, moving rear keeper, load-cell attachment and stop strike faces retain their approved geometry. |
| Matte black NFC housing | **0.55 mm bevel** at the outside top cap. | The top edge reads as part of the same case finish. The PCB supports, rear cable cavity, cover rails and lower enclosure interface carry forward. |
| Green NFC slide | **R0.28 mm** at the outward face lips. | The radius removes the sharp feel at the service grip and exposed face edges. The recessed NFC mark, scan wall, sliding tongues and detent stay in their approved locations. |
| Bottom service cover | **0.44 mm bevel** at the underside perimeter toe. | This gives the first-layer edge room for print flare while retaining the 0.22 mm mating seam. The feet, vent slots, recessed M4 seats and compression pads retain their functional surfaces. |

The case bevels remove about 0.25% of the Phase 6 case volume. The change is concentrated on the exposed crown and screen entry. The interior mounting lands and the two NFC deck screw footprints were checked against the approved model.

The [editable assembly](../cad/assemblies/Live%20Spool%20V2%20-%20Phase%207%20Exterior.FCStd) carries the five replacement parts under **Phase 7 | finished exterior parts**. Edit each edge selection and size using its native FreeCAD chamfer or fillet feature. The original Phase 6 parts remain available as the base features and for direct comparison. The Pi and NVMe stack, GPIO screw-terminal carrier, NAU7802 cassette, adjustable stops, NFC wiring and rear power grip remain at their approved datums.

Use matte black PETG for the case, stationary pieces, service cover and fixed NFC housing. Use Bambu green PETG for the cradle and NFC slide. The recessed NFC symbol is the only molded mark. The owner can add personal branding in Bambu Studio.

## X2D print guidance

Use the Bambu Lab X2D left nozzle for the primary PETG and keep the **10 mm brim** on the main enclosure. The main shell remains a single piece, printed with the service opening down. Start the cover desk-side down and the cradle with its seating faces up. Place the NFC housing on its back and the green slide scan-face down, keeping the flexure and retaining tongue clear after support removal.

Keep the visible front and side faces clear of unnecessary supports. Inspect the display opening roof, bridge/fastener ledges, closure nut pockets, rear power aperture, cradle strike pads and NFC rail lips in layer preview. Use auxiliary-nozzle support interface only on locations that require it. Put the main shell's vertical seam on a rear return away from the screen surround and cable exit. Keep the cradle seam away from its seating faces and the slide seam away from its working tongues. Check the NFC symbol and scan wall thickness in the first layers of the green slide. Confirm the actual base toe and visible surface quality on the Phase 8 prototype.

See the [matched before-and-after views and exterior review](PHASE_7_VIEWS.md) and [validation and local exports](PHASE_7_VALIDATION.md).
