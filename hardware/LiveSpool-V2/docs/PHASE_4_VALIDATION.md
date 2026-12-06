# Phase 4 validation

## CAD and sources

The mechanical branch started at approved Phase 3 commit `7665fd1fb8fef66356dbed3f144a0882ee7a017c`. The Phase 4 document was saved, reopened and recomputed in FreeCAD 1.1.3. The Phase 3 document retained its original SHA-256 hash. The validated Phase 4 shell kept the Phase 3 bounds and contained the entire Phase 3 solid. The housing additions are internal load landings and apron shadow ledges. Seven prior source assets were checked in each original location. No third-party mesh data is embedded in the new FCStd.

| Check | Result |
|---|---|
| Manufactured geometry | Three independent valid single solids for the integrated shell, removable stationary frame and moving cradle. |
| Physical interference | **1,127** physical pairs screened. The Ø200 and Ø140 alternatives were tested independently. Intended bar, flange, keeper and side-frame contacts have zero volume. |
| Clearance and service | **74** recorded clearance pairs. The front bar and frame drivers reach the mounting areas with the bottom cover off. The revised rectangular ADC access is clear at the board. The frame leaves the case and measured display geometry intact. The display's **45 mm** extraction was sampled with cables disconnected. |
| Spools and guides | **14** seating/interception positions. Tested lateral offsets to ±2 mm and forward offset to 1 mm for the large spool, and ±5 mm and 38.50 mm of forward seating travel for the small spool, plus large-spool keeper interception cases. Nominal large bottom is Z40.50 and nominal small bottom is Z38.57. Only one spool is installed at once. |
| Motion and stop | **14** reported tilt and dummy-drop cases. The nominal fixed-to-moving apron gap is **3.00 mm** with **2.00 mm** plan overlap. At the **2.20 mm illustrated** dummy drop, the stops touch with **0.80 mm** shell clearance and about **0.58 mm** to the modeled ribbon fold. The example establishes contact order, while safe gauge travel remains unverified. |
| Circuit routing | Measured 51/70 mm display and installed harness depths plus the local 75 mm allowance remain modeled. The provisional outgoing paths were rerouted around the frame. The tested logic corridor passes at least **1.29 mm** from the power corridor and **2.99 mm** from the ribbon corridor. |
| Spreadsheet changes | A single trial changed seat slope, cradle depth, bar pitch, stop example gap and stationary mask height. The native FreeCAD model rebuilt as valid solids and the modeled stop gap followed the edit. Changes were reverted in memory. |

## Structural sensitivity and physical test gates

The central keel and aft flange reduced the simplified transverse beam's estimated 49 N displacement from **1.60 to about 0.61 mm** at an assumed effective modulus of 1.6 GPa. This is a comparative linear calculation using idealized side supports and section moments extracted from CAD. Trial moduli from 1.0–2.2 GPa give approximately **0.44–0.97 mm** at 49 N. The assumption is not a PETG material certificate or a working load rating. Frame torsion, time and temperature dependence, housing/foot deflection, layer adhesion and contact stiffness are outside the calculation.

The frame has **1.10 mm** nominal static clearance to the cover proxy. Verify flex, cover clearance, preload retention, weighing stability and overload contact order on the assembled station. Begin with a printed fit coupon and an unloaded rigid dummy. Follow the [non-destructive commissioning sequence](PHASE_4_WEIGHING.md#overload-commissioning) before setting any stop against a real gauge. Physical spool diameters and flange shapes, screw engagement, friction, repeatability, PETG creep and actual maximum travel remain open.

## X2D and exports

| Part | Model X × Y × Z | With 10 mm brim | Minimum main-nozzle plate-edge gap |
|---|---:|---:|---:|
| Main enclosure | 197.00 × 203.60 × 98.11 mm | 217.00 × 223.60 mm | 16.20 mm |
| Stationary frame | 189.50 × 81.50 × 22.90 mm | 209.50 × 101.50 mm | 23.25 mm |
| Moving cradle | 150.00 × 78.00 × 50.50 mm | 170.00 × 98.00 mm | 43.00 mm |

The three STEP exports reopened as valid single solids with matched volume. The three corresponding STL files reopened as closed meshes with matched bounds. The scope is the installed stock **Bambu Lab X2D** 0.4 mm profile. Auxiliary/dual nozzle reach also contains all three brim footprints at the checked placement before any prime tower or extra support footprint. Use the [orientation view](../cad/assemblies/phase4-views/15%20X2D%20print%20orientation.png) as a starting point. The shell prints service side down, the frame underside down and the cradle seating faces up. Check top bridges in the fixed counterbores, undercuts near the shell ledges, and support beneath green strike pads and side returns. An auxiliary support interface may help at those downward-facing areas. Final slicing and printing are separate from the geometric plate fit.

The outputs are local in `exports/STEP/` and `exports/STL/`. [Numeric results](../validation/phase4-results.json) contain the validated distances, bounds, motion cases and beam sensitivity. The [visual review](PHASE_4_VIEWS.md) contains 15 inspected figures.

## Re-run

Start FreeCAD 1.1.3 with `scripts/review_weighing.FCMacro` and workspace-local preferences under `validation/`. The macro saves the nominal FCStd and its editor views, records the reopen result in `validation/weighing-gui.local.txt` and closes the editor instance. Run `scripts/validate_weighing.py` in FreeCAD's bundled Python for geometry, data and neutral exports. Then run `scripts/section_weighing.py` for the six dimensioned and technical figures.
