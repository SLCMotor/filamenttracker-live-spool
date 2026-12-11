# Phase 8 prototype test record

Copy this worksheet into the local prototype working folder and fill it in after printing. Record **Pass / Fail / Blocked**, the measurement or observation, and an evidence reference for each entry. Keep photos, raw captures and tag identifiers in the local working folder. Share selected evidence with the owner for review.

## Build and instrumentation

| Field | Record |
| --- | --- |
| Build ID, date, operator | |
| Phase 7 source checkpoint | 57f237e4dd03e63009f38730c597353c41132b9c |
| X2D nozzle and plate ID, Studio version | |
| Filaments, colors, lots and conditioning | |
| Per-plate 3MF stem, primary/auxiliary assignment, setting overrides and any reprint | |
| Caliper, depth gauge, dial indicator, torque tool and scale standards | |
| Unit, least count, tolerance and timebase | |
| Installed load cell model, orientation and verified maker limit source | |
| Display and SSD identifiers, ambient, intended shelf clearance | |
| Conditions needed for the next stage | |

## Production fit and manufacturing correction

| Check | Owner finding or remaining acceptance | Status |
| --- | --- | --- |
| 3 mm bezel coupon | Thickness, recessed position, appearance and factory mounting alignment approved. Matching recesses are added to the new body. | Coupon approved |
| Full display surround | Use the owner's Bambu Studio cut of the full-width surround. Check four screws, glass clearance, snap retention and intentional hand removal. | Pending |
| NFC rear shelf | Verified seating and hole alignment. Trial the actual plug through the original-depth widened shelf with the housing loose; check the continuous rear wall and 60 mm cover lift in the full assembly. | Mating approved, passage pending |
| Power inlet and tether | Check liner seating, cable fit, jacket retention and adapter clearance with the actual power lead. | Pending |
| Weighing, structure and electronics | Observe cradle isolation, set the overload stops from measured travel, verify structural fasteners, and record weighing, GPIO, thermal and NFC read/write results. | Pending |

See the [production-fit guide](PRODUCTION_FIT.md) for the complete print inventory and screw selection.

## Final mechanical fit

| Item | Owner result or next acceptance check | Status |
| --- | --- | --- |
| Direct display mounts | Actual factory hole lined up with the printed corner. The isolated coupon wall broke and made the bezel appear proud. Post positions, depth and screen angle stay fixed. | Alignment approved |
| NFC rear shelf | Existing shoe seats and both holes align. Trial the real connector through the enlarged case and confirm tool access, wire slack and cover service. | Shelf approved, passage retest pending |
| Load cell and cradle | Integrated mount with underside M4 screws approved in principle. Both spool sizes seated successfully. Verify load-cell screw reach and structural behavior in the full-size print. | Cradle approved, full-load tests pending |
| 3 mm bezel and friction ribs | Trial the small coupon for flush fit, gentle retention, removal, strip condition and glass clearance. | Pending |
| Body and plate | Inspect direct bearing at the feet, new M2.6 closure screws, foot support and recessed heads with the assembled case. | Pending |
| Load isolation and stops | Measure safe stop travel, verify jam-nut lock and desk clearance, then run repeatability and accuracy tests. | Pending |
| Electronics and cooling | Confirm actual ADC, GPIO and wired adapter fit, ventilation, NFC read and verified write. | Pending |

See the [final mechanical fit guide](FINAL_MECHANICAL_FIT.md) for the print order and fastener assumptions.

## Integrated Phase 8 fit candidate

| Check | Record actual result and evidence | Status |
| --- | --- | --- |
| Approved NFC pair at checkpoint 63b8213 | Both PN532 holes align, taper holds when inverted, connector freely passes, appearance and print quality accepted at 15% gyroid. | Approved mechanically |
| Integrated NFC shelf | Trial the approved housing on both M4 axes and the bearing shoe, route the harness, and check 60 mm upward service clearance in the assembly. | Pending |
| Direct display corner and trim | Check insertion along the display normal, one direct screw, post alignment, actual screw reach, trim flushness and clearance from glass. Repeat all four mounts in the full part. | Pending |
| Fixed load-cell bottom coupon | Check both 10 mm pitch M4 positions, seating, under-head stack, screwdriver access and screw reach. | Pending |
| Existing cradle seating | Both 250 g and 1 kg spool seating profiles passed the owner's test. Inspect the 1.50 mm guide gap fill on the next full print. | Approved profile, fill pending |
| Structural plate and load isolation | Verify feet, flatness, screw engagement, deflection, overload-stop settings and no moving contact. Low-strength fit prints did not establish load capacity or weighing accuracy. | Pending |
| NAU7802 and GPIO | Confirm Rev B-style ADC holes and underside solder. Verify the 16 mm header stack and both wiring paths without fan or cradle interference. | Pending |
| NFC read/write | Log representative tag reads and verified writes at the fitted clearance for each supported spool. | Pending |

Print and test in the order given in the [integration guide](INTEGRATED_FIT.md).

## NFC full-size Revision 4

The owner approved the full-size Revision 3 structure, smooth slide and gravity retention. They reported rough upright supported surfaces, an uneven bottom, a restricted connector opening and slightly misaligned PCB mounts. The next print uses the [refined full-size Revision 4 plate](NFC_FULL_REV4.md) with a 19.40 mm housing and one lower wiring opening.

The owner approved the refined full-size print's dimensions, finish in the flat orientations, T-slide, chamfered rails, strength and single lower port. The actual connector passed freely and the upper-right PCB mount aligned. The slide was loose and heavier than desired. Verify friction with the 25% infill cover and recheck the corrected lower-left mount before marking those items complete.

The owner then tested the full-size 15% infill print. They retained approval for the housing, port and rail design. The lower-left hole still needed correction, and the tighter slide still fell out upside down. The updated plate combines the rotated mounting pattern and tapered slide with 15% gyroid on each part.

| Revision 4 check | Record actual result and evidence | Status |
| --- | --- | --- |
| Flat print and local support | Record plate and settings, corner lift, front finish, remaining support and port edge condition. | Pending |
| Slide and stop | Record flush seating and smooth travel, increasing resistance near the stop, seated retention when inverted over a padded surface, and deliberate hand removal. Repeat and inspect for rail spread or permanent set. | Pending |
| PN532 and screws | Confirm the previously aligned upper-right hole and trial the lower-left at 25.20 mm left and 27.80 mm down. Measure PCB, solder and screw thickness or length, pointed-tip reach and thread bite. Check boss and scan-wall condition. | Pending |
| Downward connector and wires | Measure boot width and thickness, pass the plug through the detached housing, and route the wires through the case before fastening the housing. Check strain, clearance and edge condition over the complete service travel. | Pending |
| Ø200 and Ø140 spools | Record minimum running gap, rubbing, flange runout and access with each spool installed. | Pending |
| NFC performance | Measure tag recess and operating gap with the installed board and fasteners. Record repeatable reads and verified writes for representative tagged spools in the NFC measurement grid. | Pending |

## NFC structural rim retest

**Revision 3 coupons approved.** The owner reported substantially stronger side and bottom rails, smooth 2.00 mm slide fit, effective gravity retention and approval of upright printing. Both sides showed minor corner lifting. PLA interface gave insufficient benefit and supports remained difficult to remove. The dual-nozzle trial completed with the prime tower disabled. The full-size plate changes the brim gap to 0.00 mm and uses PETG for support and interface. [Full-size Revision 3 build](NFC_FULL_REV3.md)

Owner-approved gravity coupon results on the X2D in PETG Matte Black. The 2.00 mm slide had the intended rigidity and fit. Gravity seating and the positive bottom stops worked. The outer retaining lips and bottom rail remained flexible, and the unsupported retaining surfaces showed loose strands and roughness.

| Structural coupon check | Record actual result and evidence | Status |
| --- | --- | --- |
| Combined plate and orientations | Main 0.4 mm nozzle, BIQU Frostbite, 60 °C bed, 245 °C nozzle, 0.16 mm layers, by layer. Housing upright, slide scan-face down. | Pending |
| Continuous cross rail and side roots | Inspect all corners for layer separation, missing extrusion, flex or cracks. Compare under the same light finger pressure as the prior housing. Measure across the bottom rim. | Pending |
| Side retaining tips and entry | Check both straight lips for loose strands, roughness, sag and excess flex. Inspect the flared mouths and compare insertion effort with the approved pair. | Pending |
| Approved slide, stop and grip | Check free travel with little play, seating on both pads, flushness and tool-free removal. Record any drag or change in feel. | Pending |
| Full hardware and both spool sizes after review | Fit the actual PCB, low-head mounting screws and downward harness. Check plug travel, wires under the PCB, full-length guide fit, spool and connector clearance. | Pending |
| NFC read/write with fitted hardware | Test the 2.00 mm face and final material with both spool sizes where tagged. Use the NFC grid below and confirm writes by reading back a disposable test tag. | Pending |

## NFC gravity coupon retest

Previous coupon results from the owner. Both printed in Bambu PETG Matte Black on the BIQU Frostbite plate with the X2D main 0.4 mm nozzle and 0.16 mm layers. The slide moved smoothly with suitable play after insertion. Snap engagement was hard to feel, the guide rails felt weak and the slide felt excessively flexible. The saved housing project used 60 °C at the bed and 245 °C at the main nozzle.

| Revised check | Actual result and evidence | Status |
| --- | --- | --- |
| Combined plate settings and coupon orientation | Record Frostbite plate, first and later layer temperatures, process and any per-object overrides. | Pending |
| Tapered entry and sliding play | Compare insertion feel with the original coupons. Check both tongues enter together and the cover travels freely under its own weight once aligned. | Pending |
| Reinforced guides and 2.00 mm face | Compare hand flex with the original parts. Record warping, rail spread, cracking, layer separation or symbol distortion. | Pending |
| Positive seats and flush alignment | Record top step at both ends, seating on both pads, and whether light hand pressure drives the slide farther. | Pending |
| Tool-free removal | Test the small finger recess and repeat insertion and removal. Record any binding or rail damage. | Pending |
| Full PN532 installation after owner review | Verify actual low-head screws, connector clearance, mount alignment and route, then check both spool sizes and full travel. | Pending |
| Full NFC read/write after owner review | Log repeated reads and verified writes at the production gap and nearby offsets with the final 2.00 mm face, material, fasteners and tag. Use the grid below. | Pending |

## Mechanical fit and service

| Test | Measurements and evidence | Status |
| --- | --- | --- |
| Gravity coupon, initial fit and seating | 2.00 mm slide, fit, gravity seating and stops approved. Use the structural rim retest for the new housing. | Approved |
| Complete NFC housing and slide | Use the NFC full-size Revision 4 checks above. | Pending |
| Screen coupon and four full mounts | Left and right reveals, full display removal, threaded depth, screw length, grip, penetration and bottoming reserve per joint | Pending |
| GPIO and NAU7802 | Pitch, actual board revision/outline, connector service and wiring | Pending |
| Port liner, adapter and strain relief | Plug cross section, jacket grip and connector movement under gentle pull | Pending |
| Load-cell fixings and free aisle | Fixed and moving depth, holder contact, wire slack, cover influence | Pending |
| 200 and 140 mm spool fit | Diameter, axial width, runout, lateral travel, minimum stationary gap, lift-out | Pending |
| Bottom closure and support | Foot heights, recess, vent clearance, no pinch, fit over service cycles | Pending |
| Touchscreen shelf behavior | Surface, spool case, force if measured, movement and zero return | Pending |

## NFC measurement grid

| Spool/tag type and position | Air gap, tag recess, X/Z offset | Read success / attempts | Write/readback success / attempts | Notes |
| --- | --- | --- | --- | --- |
| | | | | |
| | | | | |
| | | | | |

## Overload setup

Record both axes at the strike-face coordinate. The illustrated CAD gap is not a measurement.

| Stop | Highest safe normal travel observed | Approved maximum displacement at strike | Setting uncertainty and allowance | Verified locked engagement | Dummy contact order and outcome |
| --- | --- | --- | --- | --- | --- |
| Left | | | | | |
| Right | | | | | |

## Weight accuracy and endurance

Record predeclared prototype limits and mass standard uncertainty. Use at least five stabilized readings per condition and attach the raw sequence. Record residual zero after each cycle.

| Ref. mass | Spool position and cover condition | Mean | Error | Min / max / span | Residual zero and drift | Status |
| --- | --- | --- | --- | --- | --- | --- |
| | | | | | | |
| | | | | | | |
| | | | | | | |

## Thermal and powered behavior

| Time / workload | Ambient | SoC | SSD | Local PETG / case | Fan and flags | Airflow and observations |
| --- | --- | --- | --- | --- | --- | --- |
| | | | | | | |
| | | | | | | |
| | | | | | | |

Record the highest readings, stability of the plateau, applicable limits and post-soak mechanical/NFC retest outcome.

## Disposition

- Build currently on hold at:
- Failed or blocked checks and reproduction conditions:
- Fixes or print-setting changes needed:
- Selected files to share:
- Owner’s review and next-phase decision:

## Revision 5 heat-set housing physical acceptance

The owner reported a successful full-size matte black PETG enclosure print, alignment of all four display screws and both NFC attachment axes, and a successful full display and PLA bezel fit. The direct GPIO terminal configuration passed with the 16 mm riser. Assembled electronics depth measured 60.30 mm. Tree supports removed reasonably well overall and took more effort below the brackets. The owner accepted the minor upper-crossbar sag from incomplete support coverage.

| Rev 5 check | Record actual result and evidence | Status |
| --- | --- | --- |
| Inserts and screws | Check Ø4.12 × 7.96 mm inserts fit the printed pockets and finish flush. Record the shelf and washer stack, actual screw length and engagement, and inspect both bosses after tightening. | Pending |
| Tabs and seating | Check actual aperture size and corners, slip fit at both tabs, both screw starts and flush clamp bearing. | Pending |
| Connector and wiring | Feed the actual boot through the detached housing and then through the printed shelf. Check the installed lead for pinch, strain and abrasion. | Pending |
| PN532 and slide | Fit the PCB, clear the fasteners and wires, then verify hand removal and reseating of the approved slide. | Pending |
| Spools and NFC | Check running clearance with both Ø200 and Ø140 spools. Record successful reads and verified write/readback. | Pending |

See [Revision 5 installation and print files](NFC_FULL_REV5.md).
