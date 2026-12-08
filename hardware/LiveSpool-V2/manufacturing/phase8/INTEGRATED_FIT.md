# Phase 8 mechanical integration

For the current prototype, follow the [final mechanical fit package](FINAL_MECHANICAL_FIT.md). This page records the previous integrated checkpoint.

Use this package for dimensional and assembly fit tests. The production-intent enclosure and structural bottom plate are on separate projects marked **HOLD** pending owner acceptance. The assembly includes the approved NFC housing and cover from `63b8213`. Keep using the existing NFC print files. The integrated design retires eight printed pieces. These are the four display bridges, stationary frame, GPIO carrier, ADC cassette and its latch. The new cosmetic bezel adds one separate piece.

## What the owner physically established

- Both NFC PCB holes align. The progressive slide taper holds the cover when inverted. The connector passes freely. Housing dimensions, finish and 15% gyroid passed. NFC electrical read and verified write remain pending.
- The existing cradle seats 250 g and 1 kg spools. Its ramps and contact features are retained. The only change closes the 1.50 mm gaps between the neighboring stepped guides.
- The prior display coupon and bridge trial demonstrated that the multi-piece mounting arrangement was unnecessarily complicated.
- The previous stationary frame printed successfully. Its low-strength fit prints establish neither load capacity nor weighing accuracy.

## Assembly and assumptions

| Assembly | Integrated fit candidate | Physical check |
| --- | --- | --- |
| Display at 35° | Four direct machine screws from the rear replace four bridges and four clamp screws. Factory screw axes use the V1 mesh pitch of 154.90 × 92.00 mm, with their midpoint 0.50 mm below the glass-opening center. The measured glass to post-face stack is 13.25 mm. The assembly drops in normal to the 35° front plane with the trim removed. A local USB path is hidden under the trim. | Test the actual post pitch and available thread depth. Starting printed tab thickness is 4.00 mm. Use the factory thread, verify screw grip and leave measured reserve before the end of each blind post. Inspect glass, ribbon, USB and PCB separation. |
| Cosmetic bezel | V1 window dimensions 154.68 × 87.02 mm registered to the ELECROW active-area datum. The removable ring is 182.50 × 108.50 mm to mask the V2 recess and USB opening. Rounded pocket has a 0.20 mm side reveal. Glass was moved 1.00 mm inward to preserve 0.35 mm nominal trim-to-glass clearance. The bezel finishes flush with the existing sloped fascia. Try removable thin tape along the sides if needed. | Fit the short trim section with the display secured. Verify that the whole active area and glass are free, the trim sits flush and can be lifted by hand, and any side tape bears on the pocket walls. |
| Fixed load cell and overload | The structural bottom plate replaces the separate stationary frame. The 28 × 20 mm solid seat retains Z16.50 and the same 10.00 mm fixed-end M4 pitch. Two cross ribs and longitudinal ribs distribute load into the existing plate, feet and case compression pads. Keep the M4 moving saddle, strike positions and jam-nut stop arrangement. Both stop receivers have open sides for nut access. | Start with existing load-cell orientation and two M4 × 20 screws, giving 3.50 mm starting engagement through the 16.50 mm under-head stack. Measure actual captive thread depth, installed screw reach and head clearance above the desk. Verify stationary versus moving contacts. Commission the stops from actual travel and limits. |
| NAU7802 | Four Ø5.10 mm bosses at the verified candidate STEP hole pattern, 20.32 × 17.78 mm, entered 2.54 mm from each adjacent PCB edge. The board sits 4.40 mm above the floor. Try M2 × 4 self-tapping screws in the adjustable Ø1.65 mm × 3.35 mm pilots. The cassette and latch are retired. | Trial the actual PCB and plugs with the base detached. Check solder, header, screw head and tool clearance. The photographed Rev B board and candidate STEP files share the hole layout used here. Verify terminal height and wired bend on the actual part. |
| GPIO and wiring | The carrier and receivers are retired. The 68 mm direct stack is a provisional reservation. The side bay retains a ribbon and terminal-block fallback without dedicated posts. The power liner and both strain-relief jaws stay. Existing fan reservations and vents remain. | Await the physical 16 mm stacking-header fit and verify connector approach, wire exits and fastener clearance. If using the ribbon, secure the terminal block manually and keep the harness out of fan and weighing paths. |
| NFC and rear service | Use the unchanged, physically approved 58.00 mm-wide Revision 4 pair with 21.60 mm seated depth. The M4 pilot axes and shelf interface are retained. Fit the plug through the single 12.40 × 8.00 mm opening in the detached housing, route the wires through the existing case chute and attach the housing from below with the structural plate off. | Check both mounting faces, passage and slack with the interface coupon. In the full assembly check vertical removal space, seating and read/write on representative tags. |

## CAD checks

FreeCAD verified a continuous 60 mm normal insertion and removal sweep for the modeled glass, metal frame, four posts, Pi/NVMe stack and protruding USB envelope with the bezel removed. Each direct screw axis matches its post. The four rear driver envelopes clear the shell, with approximately 15.21 mm² of bearing face at each post. The active-area projection clears the bezel by 0.235 mm at its tightest modeled edge.

The bottom plate bears on 729.70 mm² of modeled case contact and supports the fixed bar on 221.99 mm². The cradle clears the case by 2.00 mm and the plate by 11.50 mm at rest. The NFC shoe has 605.12 mm² of modeled case contact, both M4 axes register, and the existing chute clears the modeled harness by 0.50 mm. Both modeled spools retain 1.50 mm clearance to the NFC housing. The rear cover clears the enclosure for its complete 60 mm service stroke. The direct GPIO, ribbon fallback and ADC connector reservations clear the installed solids in this CAD layout. The nominal 70 mm power connector envelope clears the structural plate by 4.21 mm. At the larger 75 mm local allowance, clearance narrows to 0.12 mm, so dry-fit the actual adapter and cable bend before final assembly.

## Fit test order

1. Print `00-print-first-integration-fit-tests.3mf`. Start with the direct display corner and matching short bezel. Insert the detached hardware along the screen normal, engage one accessible factory screw by hand and check trim fit and daylight over the glass. The full-size print still needs a four-screw dry fit and installed glass/PCB clearance check.
2. Trial the structural plate coupon with the fixed end of the actual load cell. Check both M4 centers, seat flatness, engagement, underside driver reach and desk clearance before printing the full plate.
3. Trial the rear shelf coupon with the **already approved NFC housing and cover**. Verify both screw axes and shoe fit, then pass and route the harness. Keep the structural plate off for access to the rear screws.
4. After acceptance, open the separate **HOLD** projects for the enclosure, bottom plate, revised cradle and front trim. Finish bench tests with the complete hardware, cover attached to the load plate and both spool sizes. Record results in the [physical test worksheet](TEST_RECORD.md).

Bambu Studio’s offline slicer estimated 1 h 40 min 37 s and 31.28 g for the combined fit plate. All four STLs are available individually.

The printable files are local under `prototypes/phase8/08-integrated-fit/`. Editable projects use the X2D main 0.4 mm preset. Use the supplied orientations and review support contact around the face and screw tabs before printing. The four separate production-intent projects are `90-HOLD-main-enclosure.3mf`, `91-HOLD-structural-bottom-plate.3mf`, `92-HOLD-cradle.3mf` and `93-HOLD-front-bezel.3mf`. Station-coordinate STEP exports are under `exports/STEP/Phase 8 Integrated/`.

[Integrated FreeCAD assembly](../../cad/assemblies/Live%20Spool%20V2%20-%20Phase%208%20Integrated.FCStd) · [Assembly and section sheet](../../cad/assemblies/phase8-integration-views/01%20Integrated%20interfaces.png) · [CAD and package checks](integrated-validation.json)


Reproduce the exports from the mechanical project directory with FreeCAD’s bundled Python. Run `scripts/build_integrated.py`, then `scripts/prepare_integrated.py meshes` and `scripts/prepare_integrated.py projects`. Keep the approved source assembly available at its original path.
