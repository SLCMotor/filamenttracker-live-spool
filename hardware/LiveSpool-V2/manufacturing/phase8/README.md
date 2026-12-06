# Phase 8 prototype manufacturing package

Print the two NFC fit plates first, one at a time on the X2D left nozzle with the 0.4 mm hotend. Use the editable **3MF** for each plate. The same file stem ending in **.stl** is the fallback if you prefer to set up the plate yourself.

1. **Black fixed rail** — `prototypes/phase8/01-nfc-fit/01-01-nfc-fixed-rail-coupon-black.3mf`
2. **Green sliding detent** — `prototypes/phase8/01-nfc-fit/01-02-nfc-sliding-detent-coupon-green.3mf`

These are the upper 20.60 mm of the approved Phase 7 parts. They retain the rail, lead-in and complete detent/flexure geometry. Use them to check feel, retention and print recovery. Full-length sliding, bottom stop seating and NFC read/write require the complete assembly.

[Print inventory](PRINT_INVENTORY.md) · [Assembly instructions](ASSEMBLY.md) · [Physical validation checklist](PHYSICAL_VALIDATION.md) · [Result worksheet](TEST_RECORD.md)

## Build order

| Stage | Print or test | Before moving on |
| --- | --- | --- |
| 01 · NFC fit | Black fixed rail and green sliding detent coupons. | The slide seats, retains, and releases by hand. Inspect rails and flexure after repeated cycling. |
| 02 · Display fit | Operator-left lower case-corner coupon and actual LD bridge. | Verify the glass edge, bezel reveal, post alignment, ledge seating, driver access and safe screw engagement on the physical hardware. The passing LD bridge is the fourth production bridge. |
| 03 · NFC module | Complete fixed housing and sliding cover. | Verify the real PN532 hole pattern, screw-head clearance, harness exit, full-length slide and bottom stop. Bench-check the NFC air-gap stack before closing the case. |
| 04 · Weighing | Stationary load-cell frame and universal cradle. | Dry-fit the load-cell fastener stack and check both spool profiles on the unpowered cradle. Use a sacrificial dummy for stop seating before touching the real load cell. |
| 05 · Main enclosure | One-piece Phase 7 case with a 10 mm outer brim. | Check the fitted display, load-frame, reader and rear power interfaces while the underside is still open. |
| 06 · Service and electronics | Bottom cover, GPIO carrier, ADC cassette and latch, two grip jaws, port liner and LU/RD/RU display bridges. | Confirm cable slack, clearance to the moving assembly, tool access and ventilation. Recover the passing LD bridge from stage 02. |
| 07 · Assembly and tests | Assemble and follow the physical checklist. | Record results and available evidence for owner review before Phase 9. |

## Common X2D setup

- Select **Bambu Lab X2D 0.4 nozzle** and use the **left nozzle** for the primary PETG. The projects start with a **Textured PEI Plate**, **0.20 mm first layer**, **five top and bottom layers** where thickness permits, a **45 mm/s outer-wall starting setting**, rear seam placement and a **0.10 mm brim gap**. Confirm the actual plate, filament, nozzle condition and presets before slicing. Use the material maker’s drying, nozzle and bed temperature guidance for the spool on hand.
- Each file preserves its vertical print orientation. The case prints service opening down and the bottom cover desk-side down. The cradle seats upward. For NFC, print the fixed housing on its outer rear face and the slider scan-face down. Keep seam starts and support marks clear of the visible fascia, spool contacts, scan wall and moving interfaces. Use the per-part [orientation, layer, wall, infill and support table](PRINT_INVENTORY.md).
- The four support-enabled starting plates use automatic tree support at a 30° threshold; verify the generated locations in Preview and paint or block regions as indicated in the inventory. The remaining plates start with support off. Preview the narrow bridges, internal ledges, underside of the moving strike pads and all first-layer islands. Check the vent holes, counterbores, rails and detent for obstructing strings or support contact. Preview changes made locally should be sliced again.
- Optional dedicated support interface uses the X2D auxiliary nozzle with a compatible manufacturer profile. Assign it to **Support/raft interface** and leave the support base and structural PETG on the left primary nozzle. Start from the manufacturer’s interface settings and inspect the changed plate, nozzle reach, purge or prime tower, contact gaps and tool assignments. The supplied projects use left-nozzle PETG for both model and any baseline supports. The auxiliary configuration needs its own Preview and slice. [Bambu Lab X2D nozzle areas and support-interface guidance](https://blog.bambulab.com/two-extruders-one-purpose-what-is-x2d-direct-drive-extrusion-and-auxiliary-extrusion/)
- The X2D 0.4 mm profile provides a **256 × 256 mm** left-nozzle area. Its shared area starts at X = 20.5 mm. The case plus 10 mm brim occupies **217.00 × 223.60 mm** before supports and leaves a nominal **5.95 mm** to the nearest plate edge in the saved arrangement. The service cover plus 10 mm brim occupies **210.56 × 217.16 mm** and leaves **12.47 mm**. The [machine-readable sheet](verified-package.json) records the arrangement and margins. Additional supports, a purge tower and owner branding placed in Bambu Studio need a fresh slice and a bed-clearance check.

## What was verified

The nineteen printable objects come directly from the checksum-verified, approved Phase 7 FreeCAD assembly. Three small coupons use exact intersections of approved parts. The remaining objects are full approved bodies. Each STL reopened as a closed mesh. Each editable Bambu Studio project was checked for the X2D 0.4 mm preset, PETG slot, print orientation, settings, plate placement and checksums.

Bambu Studio **02.09.02.62** generated an offline toolpath for each part from its STL and print recipe. The two NFC coupon 3MFs and the main enclosure 3MF were also opened and sliced successfully in the desktop app. Preview showed the coupons assigned to the main nozzle and accepted the enclosure with its 10 mm outer brim and baseline tree support. The package contains editable projects and STLs. Test toolpaths were temporary. Print quality, fit, strength, cooling and NFC behavior still need physical tests.

The Windows checkout holds the manufacturing binaries under the ignored `prototypes/phase8/` directory. The repository carries the geometry source, setup recipe, bench documents and package verification results. To build the print files in a clean Windows checkout, close the Bambu Studio desktop app and run the following from `hardware/LiveSpool-V2/` using FreeCAD’s bundled Python:

~~~powershell
& 'C:/Program Files/FreeCAD 1.1/bin/python.exe' scripts/prepare_phase8.py meshes
& 'C:/Program Files/FreeCAD 1.1/bin/python.exe' scripts/prepare_phase8.py projects
& 'C:/Program Files/FreeCAD 1.1/bin/python.exe' scripts/prepare_phase8.py verify
~~~

Rebuilding updates the inventory and verification sheet for that run. Bambu Studio project UUIDs and archive timestamps can differ between generations. The verified source geometry remains pinned to Phase 7.
