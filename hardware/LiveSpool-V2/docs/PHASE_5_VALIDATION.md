# Phase 5 CAD validation and prototype exports

FreeCAD 1.1.3 reopened and recomputed the Phase 5 assembly. The fixed housing, cover, updated shell, PCB, moving cradle, stationary frame and both coupons are valid single solids. The [machine-readable results](../validation/nfc-results.json) retain the measured distances, overlap tests, parameter changes and X2D geometry. All dimensions in the report are in millimeters unless otherwise stated.

## Geometry and service

| Check | Result |
| --- | --- |
| Approved geometry | The Phase 4 FCStd matched checkpoint SHA-256 `6ad22ca94671e9daee6e97b28758359598b0cde77033020594951209d68a1e64`. Boolean comparisons cover 26 stock features including all four bridges, cradle, load frame, stops, display/Pi, GPIO geometry, wiring reservations and both spool models. The only difference in the stationary case is 112.392 mm³ removed at the two rear bore/spotface locations. The stationary envelope remains 197 × 203.60 × 113.60 mm. |
| Board extraction and screws | The installed board rests on both standoffs. The lamination and component envelopes clear the housing during a sampled 45 mm forward extraction. Straight driver cylinders have 3.10 mm minimum clearance for both board screws with the cover removed. The two underside housing approaches clear their nearest modeled obstructions by 1.715 and 2.053 mm. Seated low-head PCB screws have 0.15 mm to the cover. The cover clears the modeled bare PCB by 1.346 mm at the nearest point. |
| Cover service and retention | Rigid-cover samples include intervals from the seat to 60 mm of upward travel. The cover clears its surroundings throughout, with intended abutment at the lower stop. The detent engages the running track by 0.40 mm and seats in the blind pocket. A 0.47 mm local inward allowance cleared the detent through the track in the sampled insertion and removal geometry. The sweep treats the detent displacement kinematically and sets no prediction for force, good fit or fatigue life. |
| Cable and connector | The local plug gap is 1.70 mm throughout the modeled 5 mm down-travel. The installed wiring envelopes clear the surrounding stationary and moving geometry by at least 1.10 mm. The inward under-deck bend keeps the left M4 driver corridor clear. The path is a swept cable reservation. Verify bend radius and tie slack with the actual harness. |
| Spool and cradle isolation | Both spools have 1.50 mm nominal to the housing assembly. With ±5 mm lateral offset, +0.30 mm rear shift and −0.40 mm vertical shift combined with up to ±0.35° pitch, the two surveyed minimum gaps were 0.665 mm. The cradle's nearest nominal gap to housing, cover or wiring is 5.033 mm. The combined cradle sensitivity produced 4.538 mm. Sampled vertical spool placement cleared the housing for both sizes. |
| Overload example | Both inherited stop gaps remain 2.20 mm in the backed-off CAD example. A rigid 2.20 mm downward cradle displacement reaches the stops with 4.049 mm minimum remaining at the NFC module or its wiring. Set actual overload travel with the Phase 4 sacrificial dummy procedure before loading the real cell. |
| NFC datum | Large tag and estimated antenna-band center project to X0, Z88.50. The stack is 4.65 mm before the unmeasured flange recess. The modeled low-head fasteners clear the estimated conductor band by at least 2.766 mm. That mechanical separation does not establish RF performance with metal screws. |
| Parameter changes | A 14-input trial varied board size, both hole pitches, midpoint, boss, trace offsets, face, outer air gap, rear plug gap, rail clearance and detent sizing. All output solids regenerated. The estimated antenna projection stayed fixed, the PCB shifted by the entered trace offset and the local rear gap followed the trial value. Baseline dimensions were restored before exporting. |

The motion checks use solid intersection and sampled transforms. The off-center settings are a design sensitivity envelope. Actual flange runout, load-cell motion, PETG warp and cable handling require physical correlation before release.

## Bambu Lab X2D fit

The installed 0.4 mm Bambu Studio profile gives 256 × 256 mm in XY for the left head, with the shared/right service region spanning X20.50–256.00 and Y0–256.00. Bambu Lab lists 260 mm height for the left head and 256 mm when the auxiliary head is used. The table uses centered individual parts and rectangular brim extents. For auxiliary printing, confirm the purge tower, support interface and combined placement in layer preview. [Bambu Lab X2D build ranges](https://blog.bambulab.com/two-extruders-one-purpose-what-is-x2d-direct-drive-extrusion-and-auxiliary-extrusion/)

| Part | Oriented X × Y × Z | Brim per side | Brim footprint | Smallest plate-edge margin, left / both |
| --- | --- | ---: | --- | --- |
| Stationary case | 197 × 203.60 × 98.114 | 10 | 217 × 223.60 | 16.20 / 9.25 |
| Fixed black housing | 52 × 66.044 × 14.20 | 5 | 62 × 76.044 | 89.98 / 86.75 |
| Green cover | 49.20 × 58 × 2.35 | 5 | 59.20 × 68 | 94.00 / 88.15 |
| Black rail coupon | 52 × 20.60 × 14.20 | 5 | 62 × 30.60 | 97.00 / 86.75 |
| Green slide coupon | 49.20 × 20.60 × 2.35 | 5 | 59.20 × 30.60 | 98.40 / 88.15 |

For the 1.00 mm local rear web and 0.95 mm minimum scan skin, check continuous toolpaths at the chosen line width and layer height. Start around 0.16–0.20 mm layers with the installed 0.4 mm nozzle. Review the flexure root and relief slit for bridging contamination. Use only enough removable support to protect the captive rails and lid tongue, and inspect the rear web, bosses, deck bearing seats and wire eye after support removal. The print check is a geometric fit and build-orientation assessment. Full production slicing and physical print results are pending.

## Local exports and reproduction

Each STEP reopens as one valid solid with the assembly datums. Each print-oriented STL reopens as a closed solid with the corresponding dimensions. Versioned sources are the editable FCStd, parameter register and scripts. The generated STEP and STL remain in the checkout's ignored `exports/STEP` and `exports/STL` folders.

| File stem | Content |
| --- | --- |
| `Phase 5 - Fixed PN532 Housing` | Matte black rear body. |
| `Phase 5 - Sliding NFC Cover` | Green cover with detent and recessed mark. |
| `Phase 5 - Stationary Case` | Case with two local rear attachment bores and spotfaces. |
| `Phase 5 - Rail Coupon` | Black guide, upper pocket and entry geometry. |
| `Phase 5 - Slide Coupon` | Green flexure piece for the same guide. |

Run `scripts/review_nfc.FCMacro` in FreeCAD 1.1.3 to build, save and reopen the native assembly and generate the nine CAD views. Use FreeCAD's bundled Python from this project directory for `scripts/validate_nfc.py` and `scripts/section_nfc.py` to repeat validation, regeneration of exports and section review images. The printer check reads the X2D profile from the installed Bambu Studio machine library.

## Physical review before release

1. Measure the actual PN532 in connector-down orientation. Record the exterior board dimensions, both individual hole centers and diameters, laminate thickness, solder and component protrusion toward each standoff, connector footprint, unplug stroke, real cable bend radius, and head height and diameter of the screws on hand. Resolve the 35.36 mm calculated versus about 37 mm reported diagonal. Confirm that both posts support bare PCB areas and that the low head clears the slide.
2. Inspect the winding and antenna on both faces. Determine the conductor-to-board-face distance as closely as the module permits. Measure the tagged spool flange runout and actual inboard tag depth, including any carrier. Measure each candidate spool's tag center from its installed bottom and map the actual RF sweet spot at X/Z before changing the CAD offsets. Compare 1.00, 1.50 and 2.00 mm air gaps on the bench with the final material and hardware.
3. Print the paired rail/detent coupon in the intended PETG orientations. Test insertion by hand, intentional removal, positive detent engagement, rail pinch, rebound, flutter and movement when shaken. Log insertion/removal force, free play and loss of retention over repeated cycles. Start with 50 cycles, then repeat after normal enclosure heat soak. Look for whitening, cracking or permanent set. Recheck full-cover straightness and lower-land drag, adjusting the rail and detent aliases for the actual printer and filament.
4. Fit the case attachment and test that it remains removable. Verify the M4 head seats, penetration and boss strength before tightening. Dry-fit the harness, demonstrate plug access, and verify that cover movement cannot pull or pinch the wires. With each real spool, check the full rotation and installation path. Repeat checks under realistic eccentric loads and verify no load transfer into the NFC module or fixed case. Use the existing Phase 4 dummy procedure for mechanical overload sequencing and physical scale calibration.
5. Use an authorized writable test tag of the same form and material for a bench read/write and read-back series. Test with the plain PETG cover fitted, actual screw material, hardware energized and station wiring in position. Map the six-o'clock tag near Z88.50 at multiple gaps and lateral/vertical offsets, then include normal spool indexing and repeated placements. Record success counts, retries and failure positions. The 140 mm spool requires an independently verified usable tag location. Use the physical data to finalize the dimensions and cover material before production.
