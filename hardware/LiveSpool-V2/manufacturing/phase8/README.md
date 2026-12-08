# Phase 8 prototype manufacturing package

Print the [integrated fit coupons](INTEGRATED_FIT.md) next. The owner approved the full-size Revision 4 NFC pair mechanically. Reuse the existing NFC prints for the mating-interface test.

[Print inventory](PRINT_INVENTORY.md) · [Assembly instructions](ASSEMBLY.md) · [Physical validation checklist](PHYSICAL_VALIDATION.md) · [Result worksheet](TEST_RECORD.md)

## Build order

| Order | Print or test | Before moving on |
| --- | --- | --- |
| 1 | Integrated display corner and matching short bezel. | Check direct rear screw engagement, glass clearance and flush trim. |
| 2 | Integrated fixed-cell seat coupon. | Dry-fit the load cell, M4 pair and driver from underneath. |
| 3 | Rear shelf coupon with the mechanically approved full-size NFC Revision 4 pair. | Verify the two mounts, bearing shoe and harness route. |
| 4 | Separately held enclosure and structural bottom plate, followed by final cradle and trim. | Wait for coupon approval and dry-fit the assembled electronics and both spool sizes. |
| 5 | Full assembly with structural plate, direct ADC bosses and existing strain relief. | Complete weighing isolation, cooling, electrical tests and owner review. |

## Common X2D setup

The [gravity coupon projects](NFC_GRAVITY_REVISION.md#repeat-the-print-setup) use the Frostbite plate setup. The guidance below documents the original Phase 8 preparation inventory.

- Select **Bambu Lab X2D 0.4 nozzle** and use the **left nozzle** for the primary PETG. The projects start with a **Textured PEI Plate**, **0.20 mm first layer**, **five top and bottom layers** where thickness permits, a **45 mm/s outer-wall starting setting**, rear seam placement and a **0.10 mm brim gap**. Confirm the actual plate, filament, nozzle condition and presets before slicing. Use the material maker’s drying, nozzle and bed temperature guidance for the spool on hand.
- Each file preserves its vertical print orientation. The case prints service opening down and the bottom cover desk-side down. The cradle seats upward. For the current NFC build, place the housing scan face and the slide exterior face against the plate using the [Revision 4 project](NFC_FULL_REV4.md). Keep seam starts and support marks clear of the visible fascia, spool contacts, scan wall and moving interfaces. Use the per-part [orientation, layer, wall, infill and support table](PRINT_INVENTORY.md).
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
