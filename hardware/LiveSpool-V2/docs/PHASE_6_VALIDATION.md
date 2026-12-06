# Phase 6 validation and prototype files

The Phase 6 document opens and recomputes in FreeCAD 1.1.3. The original Phase 5 file is retained at SHA-256 `6238eaeb8774a301f19c2b815fabfa911f0dc3096deb763b585186f571bf3a3f`. The [results manifest](../validation/service-results.json) records source-solid comparisons, test placements, distances, parameter edits and the exported build envelopes.

## Geometry and service checks

| Check | Result |
| --- | --- |
| Approved geometry | The native comparison covers the Phase 5 shell stock, display/rigid Pi hardware and 70/75 mm reservations, all four display bridges, stationary frame and moving cradle, both spool references, both stop heads and the NFC geometry. The housing retains 197 × 203.60 × 113.60 mm overall. Phase 6 shell additions are confined to the established R12 plan and are made where needed for seats and internal routing. |
| Manufactured geometry | One valid solid each for the case, cover, GPIO carrier, ADC cassette, ADC latch, both jaws and the wear liner. The interference screen covers 894 solid and cable pairs. |
| GPIO and ADC | The current GPIO PCB is 63 × 17.50 mm with a 58 mm pitch and retained 10 mm stand-offs. The installed position, carrier, rebate and downward access have separate tests. The ADC trial uses an edge-guided board with a removable end latch and permits board slide on a bench. The sampled PCB geometry and connector volumes carry the unresolved candidate sizes. |
| Service access | The cover and feet, right GPIO assembly, populated ADC cassette and both jaws clear on discrete vertical sweeps through 40 mm after fastener release and cable disconnection. The tested plug passes the liner and case after jaw removal. The 12 × 9 × 22 mm rigid model has 0.30 mm minimum clearance over the sampled insertion path. The screen lifts 45 mm along its 35° mounting normal with the four bridges released and cable connections removed. Individual tool checks cover the fasteners, both stop adjustments, fixed load-cell screws, display bridges, load frame, GPIO terminals, ADC and NFC attachment. |
| Scale isolation | The approved small and large spool geometries, rotated and translated spool cases, and moved cradle were checked against the new stationary solids and finished cable reservations. The backed-off 2.20 mm dummy travel reaches both inherited stops with 0.764 mm minimum clearance to the surveyed fixed geometry and cables. Weighing and overload performance still need the commissioning tests. |
| Thermal spaces | All 14 vertical vent probes passed through the cover and into the forward plenum. Each bank provides a nominal 411.03 mm² open area. The installed cooler and transfer corridors remain open. The lower full-width plate intersects the power reservation. The raised plate intersects the display/Pi volume and the HDMI lead. The finished model retains the established opening and side supports. |
| Feet and stability | Four nominal 64 mm² cover compression pads meet corresponding case seats. The desk plane is 7.44 mm below the rim before foot compression. Using foot centers as the support polygon, the illustrative stability model uses a 1.50 kg station centered at Y97, 1.20 kg large or 0.80 kg small spool and a 10 N horizontal touchscreen input at Z97. Estimated rear tipping thresholds are 14.64 N for the 200 mm spool and 12.47 N for the 140 mm spool in that static model. Check actual weight, center of gravity, grip, pad compression and uneven-surface stability on the assembled station. |
| Regeneration | A 13-input trial changed cover and seam geometry, vent slots, nut sizing and rear screw location, GPIO pitch/standoff, ADC size and rail play, ribbon width, foot recess and jacket grip. The source geometry regenerated and the baseline values were restored before exports. |

The only intentional cable interference is the **0.20 mm nominal diametral jacket squeeze** at the rear grip. Cable paths are geometric reservations with modeled endpoints. Check real free lengths, bends, connector clearances and shielding on the prototype. CAD analysis establishes geometry and service access for those inputs. Physical fit, cooler performance, scale accuracy, printed strength and fatigue require bench testing.

## X2D build and preliminary print setup

With the installed X2D 0.4 mm Bambu Studio profile, the main nozzle reaches 256 × 256 × 260 mm and the shared auxiliary region is 235.50 × 256.00 × 256.00 mm. The fit check centers each part independently. Include the support interface and purge tower when reviewing the combined plate preview. [Bambu Lab X2D nozzle reach](https://blog.bambulab.com/two-extruders-one-purpose-what-is-x2d-direct-drive-extrusion-and-auxiliary-extrusion/#additional-technical-specification)

| Part | Print setup | Supports and fit checks |
| --- | --- | --- |
| Stationary case | Service side down. 10 mm brim. 217 × 223.60 mm with brim. | Check side receiver overhangs, nut-pocket roofs, existing bridge ledges and rear aperture. Left nozzle minimum edge distance is 16.20 mm. |
| Bottom service cover | Desk side down. 10 mm brim. 210.56 × 217.16 mm with brim. | Inspect the shallow foot-pad recess roofs and the four socket counterbore bridges. Lowest left nozzle plate-edge distance is 19.42 mm. |
| GPIO carrier | Board contact face down. 5 mm brim. | PETG beam lies in the plate plane. Check the recessed M2.5 head seats and pilot fit coupon or scrap test. |
| ADC cassette and latch | Cassette edge-rail lips down, latch flat base down. 5 mm brim each. | Use targeted interface under the cassette backbone and latch hook if layer preview calls for it. Clean only the bearing faces and inspect the solder-side gap. |
| Power grip halves and liner | Jaws with grip openings upward, liner with the exterior mouth down. 5 mm brim. | Inspect pilot fit, the half-channel walls, liner flange, and bore continuity. Protect the grip surface during support removal. |

The print assessment checks oriented size, layer direction, support-sensitive features and local profiles. Final slicing parameters come after personal review of the X2D layer preview and prototype fit.

## Local exports

Use `exports/STEP/` for assembly-oriented STEP and `exports/STL/` for print-oriented STL. All are generated locally and reopen as valid single solids or closed triangulated solids. The native FCStd, scripts, visuals and test manifest are versioned.

| Export stems with the `Phase 6 - ` prefix |
| --- |
| `Stationary Case` and `Bottom Service Cover` |
| `GPIO Carrier` |
| `NAU7802 Carrier` and `NAU7802 Latch` |
| `Power Upper Jaw`, `Power Lower Jaw`, and `Power Port Liner` |

Run `scripts/review_service.FCMacro` in FreeCAD 1.1.3 to build and save the native document and render the CAD views. Run `scripts/validate_service.py` and `scripts/section_service.py` with FreeCAD's bundled Python from this project directory to repeat the analysis, exports and dimensioned review figures.

## Physical verification

1. Confirm the current GPIO standoff outside diameter, thread depth, screw head and screw-height seating. Measure the full ribbon width and the 40-pin header position, minimum natural bend, actual folded envelope, and terminal tool throw. Measure the ADC board outline, revision, relevant hole positions for reference, laminate, bare edge widths, solder pads, tallest populated parts and both installed cable extents. Fit the bare board to the carrier and unlatch it without pulling on any connector.
2. Measure the power cable jacket, detachable plug molding and the tested AGVEE installation route. Pass the actual plug through the printed liner. Secure the jaws lightly and pull-test the external lead while watching for jacket deformation or force at the Pi connector. Check both HDMI and USB service loops, connector release and no pinch along the cover seam.
3. Print and trial the captive-nut throat, cover seam and closure supports before hardware assembly. Check cover warp, counterbore depth, bolt protrusion, nut retention, preload, foot adhesion and foot compression. Check that the feet clear the tools and stay attached when the cover is removed. Confirm all four compression contacts, resistance to rocking and sliding, and touchscreen stability with both real spool sizes on the intended shelf.
4. With a rigid dummy weighing fixture, confirm stop order and release clearance at both adjusters. Verify that cables remain slack through cover service and scale motion, test for mechanical hysteresis with the case closed, and compare weight repeatability and drift with the cover fitted and removed, including under changing power and fan loads. Follow the [Phase 4 procedure](PHASE_4_WEIGHING.md#overload-commissioning).
5. Recheck the Phase 5 PN532 hole pattern, 0.15 mm modeled screw-head clearance, cover fit and retention, actual tag recess and antenna position, and repeated NFC read/write performance. Carry forward the [Phase 5 validation procedure](PHASE_5_VALIDATION.md#physical-review-before-release).
6. In Phase 8, measure case, Pi/SSD and ambient temperatures with the installed bottom cover, feet and active cooler, during steady load and worst-case shelf placement. Confirm flow direction and identify recirculation with a non-invasive airflow check. Record noise, temperature limits and any obstructed vents on the physical prototype.
