# Phase 7 CAD validation and print exports

The Phase 7 assembly was saved, reopened and recomputed in FreeCAD 1.1.3. The [validation results](../validation/exterior-results.json) retain the geometry comparisons, tool and removal sweeps, NFC checks, and print and export measurements.

## Geometry and functional checks

| Check | CAD result |
| --- | --- |
| Checkpoint and scope | The Phase 6 FCStd matched SHA-256 `f343122527dc3f918674d3b526c81db192f20c85e7e2f6ae03c21b950359de39`. Exact Boolean comparisons confirmed that the five finishes remove material only and preserve each original bounding box. The source-solid comparison includes the display/Pi and cable envelopes, bridge mounts, load frame, both overload stops, electronics carriers, rear grip and NFC board, tag and antenna references. |
| Modified parts | All five remodeled parts are valid single solids. The original R12 plan, 197.00 × 203.60 × 113.60 mm stationary envelope, 35° display angle and 0.22 mm cover mating seam were retained. The edge treatments are confined to exposed exterior lips and the screen entry. |
| Interference, motion and service | Installed physical and cable-envelope pairs passed the geometric interference screen. Both spool sizes retained their seating faces and cleared the finished stationary case and reader through the sampled positioning cases. The 2.20 mm dummy travel still meets both inherited stops. The display releases along its approved 45 mm normal path with the bridges and leads released. Cover, ADC, GPIO and power-grip service sweeps and driver approaches passed. |
| Airflow and wiring | All 14 bottom vent probes remain open. The existing cooler and transfer reservations clear the finished parts. The measured local 70 mm cable envelope and 75 mm reserve remain at the approved display datums. Power grip, cable passage and connector geometry carry forward. |
| NFC and slide | Both nominal spool flanges retain 1.50 mm air to the housing/cover. The centerline scan wall, recessed symbol, rails and detent profile remain at their approved geometry. Cover removal still clears the housing along the 60 mm path. The estimated antenna remains aligned at Z88.50 and the stack estimate remains 4.65 mm before the actual tag recess. |
| Native editing and release | Three finish-size trials changed the cradle radius, slide radius and cover edge break. Each retained a valid single body and regenerated to the baseline size before export. Updated STEP reopened as one solid per part. Oriented STL reopened as closed meshes at the expected bounds. |

Full-size physical fit, spool contact behavior and weighing accuracy, joint strength, thermal performance, and NFC read/write remain bench checks. Carry forward the actual PN532 mounting pattern, 0.15 mm modeled screw-head clearance, physical slide/retention checks and tag offset from Phase 5, plus the GPIO/ADC, cable, bottom-seam, foot and airflow checks from Phase 6. [Phase 5 physical checks](PHASE_5_VALIDATION.md#physical-review-before-release) · [Phase 6 physical checks](PHASE_6_VALIDATION.md#physical-verification)

## Bambu Lab X2D fit

Fit uses the installed X2D 0.4 mm Bambu Studio profile with primary PETG on the left nozzle. The case with its **10 mm brim** remains **217.00 × 223.60 mm**, leaving **16.20 mm** minimum edge distance when centered on the left-nozzle area. The cover with its 10 mm brim remains **210.56 × 217.16 mm**, leaving **19.42 mm** minimum edge distance. Both also fit the shared auxiliary area before any support or purge-tower footprint. Inspect the combined plate in layer preview before selecting a support interface. [Bambu Lab X2D build ranges](https://blog.bambulab.com/two-extruders-one-purpose-what-is-x2d-direct-drive-extrusion-and-auxiliary-extrusion/)

The other finished parts use a 5 mm planning brim in the report. Primary orientations carry forward from the approved prototypes. The cradle sits underside down, the fixed NFC housing prints rear wall down and the green slide prints scan face down. The [design report](PHASE_7_EXTERIOR.md#x2d-print-guidance) records support-sensitive surfaces and seam locations for the next print review.

## Exports and reproduction

Use assembly-oriented STEP in `exports/STEP/` and print-oriented STL in `exports/STL/`. The native model, review views, documentation and results are versioned. Generated manufacturing files are available in the local checkout.

| Export stem after `Phase 7 - ` | Part |
| --- | --- |
| `Main Enclosure` | Single-piece matte black shell and touchscreen surround. |
| `Universal Cradle` | Green cradle with rounded exterior edges. |
| `Fixed NFC Housing` | Matte black reader housing with a softened cap. |
| `NFC Slide` | Green cover with radiused face lips. |
| `Bottom Service Cover` | Matte black cover with underside edge relief. |

Run `scripts/review_exterior.FCMacro` in FreeCAD 1.1.3 to save the editable assembly and capture all ten views. Run `scripts/validate_exterior.py` from this project with FreeCAD's bundled Python to repeat the exact geometry checks and exports.
