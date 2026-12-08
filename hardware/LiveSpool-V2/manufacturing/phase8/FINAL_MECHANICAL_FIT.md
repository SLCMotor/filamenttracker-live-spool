# Phase 8 final mechanical fit

For the current build, follow the [complete production-fit package](PRODUCTION_FIT.md). This page records the earlier bezel-corner checkpoint.

Print only `00-print-first-bezel-retention-x2d.3mf` before reviewing the full-size files. The body corner and matching bezel corner are taken from the production solids. The full-size enclosure and structural plate remain on separate HOLD plates.

## Owner fit-test results at ce776ac

- The actual ELECROW factory post aligned exactly in the printed display corner. Preserve the post positions, seat depth and 35° screen angle. A thin isolated coupon wall broke away and made the bezel appear proud. The full enclosure has continuous support in that area.
- The NFC housing seated correctly on the printed rear shelf and both attachment holes aligned. The main body connector passage was too small. Use the approved NFC prints from checkpoint `63b8213` with the enlarged case opening.
- The owner approved the integrated fixed load-cell seat and M4 screws installed from below.
- The 250 g and 1 kg cradle seating profiles passed. The integrated gap-filled cradle geometry is reused.

## Refined interfaces

| Interface | Final mechanical candidate |
| --- | --- |
| Display and trim | Existing display stack, factory post axes and rear seat stay fixed. The **3.00 mm** bezel builds **1.80 mm** outward from the original seat. A 45° nominal fascia transition blends the new face into the body. The trim and rim share an outer plane. The **154.68 × 87.02 mm** viewing window and **0.35 mm** clearance above the glass are retained. |
| Retention | Four rounded ribs at V = ±40 mm, two on each side. Each has **0.85 mm radius**, **0.28 mm projection**, a **0.80 mm** rear lead-in and a **1.00 mm** straight land. The **0.20 mm** side reveal leaves **0.08 mm nominal local interference**. A shallow right-edge finger relief aids removal. The ribs bear against plastic. Thickness, rib radius, projection and lead-in are adjustable in the FreeCAD `Layout` sheet. |
| NFC | The case clears the **12.40 × 8.00 mm** rectangle aligned to the approved shoe. The two **2.00 mm, 45°** upper corners match the housing passage. The clearance sweep uses the established **11.00 × 7.05 mm** connector-envelope proxy. The actual connector fit in the enlarged body remains a bench check. Retain the existing downward path, two housing fasteners and 60 mm service lift. |
| Structural plate | **4.00 mm** skin. Retained fixed-seat supports and ribs carry the load through the plate to the four existing rubber-foot pockets. Solid case features now seat directly on the plate near the feet. The raised pads, closure towers, captive nuts and nut cages are retired. Vents and NAU7802 datums remain. A small 0.40 mm relief preserves the previous local 75 mm adapter allowance; the floor is 3.60 mm in that relief. |
| Body fastening | Start with four **M2.6 × 10 mm** self-tapping screws from the existing assortment. Each sits in a **Ø5.60 × 2.20 mm** head recess and passes through **Ø3.00 mm** clearance. The remaining **1.80 mm** plate grip gives **8.20 mm** nominal penetration into an **Ø2.05 × 8.80 mm** blind pilot, with **0.60 mm** tip reserve. Approximately **7.20 mm** of full-thread reach assumes a 1 mm point. Measure the actual head and point, check that the head is recessed, and verify thread bite without cracking the boss. |
| Load-cell fastening | Use two **M4 × 16 mm socket-head machine screws** from below. **Ø8.60 × 4.50 mm** head recesses and **Ø4.50 mm** clearance leave a **12.00 mm** grip and **4.00 mm** engagement in the bar. The nominal CAD bore is **5.00 mm** deep, leaving **1.00 mm** modeled end clearance. Check usable threaded depth, under-head length and head height on the real screws before tightening. The plate has straight clearance holes. |
| Overload receivers | Both existing axes, strike faces and top datum remain. Each hollow receiver becomes a solid tapered pedestal with a straight **Ø4.50 mm** passage and an open **Ø10.60 × 2.20 mm** underside nut seat. Existing M4 hardware is retained as the attachment standard. Start with **M4 × 25 mm**, an upper jam nut and a lower nut in the underside seat. Set both stops after measuring actual normal and permissible travel. Check lower thread engagement and desk clearance on compressed rubber feet throughout adjustment. |

## CAD results

FreeCAD verified 60 mm of display installation and removal, direct screwdriver access to all four factory mounts, and 0.235 mm of minimum clearance to the projected active area. The 12.40 × 8.00 mm passage and connector sweep clear the case and reader shoe. Modeled connector clearance is 0.45 mm at its tightest edge and case-to-reader bearing remains 605.12 mm². The rear cover clears its full 60 mm travel. Model spool clearance remains 1.50 mm for both sizes.

The structural plate has 1419.28 mm² of modeled direct case bearing. Fixed-cell bearing remains 221.99 mm². At rest, the cradle clears the case by 2.00 mm and the plate by 11.50 mm. The modeled 70 mm power adapter clears the plate by 3.81 mm. The separate 75 mm allowance retains 0.12 mm clearance after the local relief. CAD confirmed clear fastener and socket-driver paths, no overlapping hardware envelopes, valid printable solids and closed STL meshes. The localized bezel interference is intentional.

## Physical acceptance order

1. Print the two-piece retention plate. Seat the bezel without the display, check flushness and hand removal, and inspect around the ribs for whitening, gouging or permanent set. Check the real display with the corner as a second operation. Installation pressure is applied to the body and trim.
2. After the bezel test and owner review, print the main enclosure and structural plate from their separate projects. Try all four display screws on the actual hardware. Check clearance to the glass, USB/HDMI and GPIO wiring, panel access, and trim removal.
3. Feed the actual NFC connector through the enlarged body passage, fasten the existing housing from below with the plate off, and verify harness slack, cover lift and both spool sizes. Verify NFC reads and write/readback with representative tags.
4. Assemble the load cell and cradle unpowered. Check M4 engagement, bottoming reserve and recessed heads. With the rubber feet on a flat desk, inspect the load path, deflection, weighing isolation and the absence of cradle contact. Commission the stops using measured travel and verified limits. Test calibration, repeatability and accuracy after structural acceptance.
5. Confirm the NAU7802 fit, the 16 mm GPIO stacking header or ribbon fallback, and cooling and power strain relief in the installed assembly.

The coupons establish fit. Printed retention, screw pull-out, structural performance and weighing accuracy require physical results. Use the [test worksheet](TEST_RECORD.md) to record them.

## Local files

`prototypes/phase8/09-final-mechanical-fit/` contains the fit-test project and STLs, `90-HOLD-main-enclosure.3mf`, `91-HOLD-structural-bottom-plate.3mf`, `92-HOLD-cradle.3mf` and `93-HOLD-front-bezel.3mf`. The cradle files are copied from the approved integration package. Station-coordinate STEP exports are under `exports/STEP/Phase 8 Final Mechanical/`. The approved NFC files remain in `prototypes/phase8/03-nfc-full-rev4/`. Bambu Studio settings remain editable for owner setup, including local load-bearing reinforcement.

[Final FreeCAD assembly](../../cad/assemblies/Live%20Spool%20V2%20-%20Phase%208%20Final%20Mechanical.FCStd) · [Interface sections](../../cad/assemblies/phase8-final-mechanical-views/01%20Final%20mechanical%20interfaces.png) · [CAD and print-file verification](final-mechanical-validation.json)
