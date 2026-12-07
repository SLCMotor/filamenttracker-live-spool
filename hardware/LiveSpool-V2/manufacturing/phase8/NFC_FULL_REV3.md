# Phase 8 full-size NFC housing and slide

The owner approved Revision 3 after printing the structural coupons in PETG Matte Black on the Bambu Lab X2D. Both retaining rails and the bottom cross rail were significantly stronger. The 2.00 mm slide fit and traveled smoothly, gravity retention worked, and the upright housing orientation was approved. Minor lifting occurred on both sides. A PLA support interface gave insufficient benefit and supports were still difficult to remove. The dual-nozzle trial completed successfully with the prime tower disabled.

The owner subsequently evaluated the full-size print. The reinforced structure, smooth slide and gravity retention passed. The upright print produced rough supported surfaces and an uneven bottom. The wiring port was too small and the PCB mounts were slightly misaligned. The owner also requested a smooth spool-facing wall. [Current Revision 4 build](NFC_FULL_REV4.md)

## Full-size print files

The Windows checkout stores the editable `03-00-nfc-full-rev3-x2d.3mf` and the print-oriented `03-01-nfc-full-rev3-housing.stl` and `03-02-nfc-full-rev3-slide.stl` in `prototypes/phase8/03-nfc-full-rev3/`. The housing is upright and the slide is scan-face down. Use the combined 3MF to retain the per-object setup.

| Setting | Full-size plate |
| --- | --- |
| Printer and material | Bambu Lab X2D, main 0.4 mm nozzle, Bambu PETG Matte Black for both parts and all supports |
| Plate and temperatures | BIQU Frostbite with Cool Plate SuperTack, 60 °C bed and 245 °C main nozzle |
| Layer and brim | 0.16 mm, 0.20 mm initial layer, 7 mm outer brim at 0.00 mm gap |
| Process | By layer, four walls, five top and bottom layers, prime tower disabled |
| Supports | Tree Auto, Default, build plate only, 30° threshold. Supports on housing, off on slide. The single PETG slot supplies the support base and interface. |
| Original support separation | 0.16 mm top and bottom Z distances, 0.35 mm XY distance, 0.20 mm first-layer object gap, 0.50 mm top and bottom interface spacing, two interface layers at each side |

## Geometry and validation

The unchanged [Revision 3 FreeCAD assembly](../../cad/assemblies/Live%20Spool%20V2%20-%20Phase%208%20NFC%20Structural.FCStd) supplies both full-size parts. FreeCAD recomputed the assembly, confirmed both full-size bodies are valid solids and matched their derived coupon sections to the approved coupon bodies. Both print-oriented STLs reopened as closed meshes. The existing [Revision 3 clearance report](../../validation/phase8-nfc-structural-cad.json) covers the unchanged channels, stops, PN532 mounts, wiring and both spool sizes.

Bambu Studio 02.09.02.62 sliced both parts successfully. The combined estimate is **2 h 25 min 55 s** and **32.36 g PETG**, including supports. The slice uses a single material slot and the main 0.4 mm nozzle. [Saved settings, build bounds and toolpath verification](nfc-full-rev3-plate.json)

After the parts cool, remove the tree supports and check corner lift, full-length sliding, and seating. Confirm the real PN532 and connector clearances, wire routing and NFC read/write in the complete assembly.

To reproduce the files, run `scripts/prepare_nfc_full.py stage` using FreeCAD's bundled Python. Slice the staged project in Bambu Studio from `prototypes/phase8/.studio-work/nfc-full-rev3/`. Export the slice with the same basename and `.gcode.3mf` extension and save the editable project with `-desktop.3mf` appended to the basename. Run `scripts/prepare_nfc_full.py collect` to verify and publish the editable local file.
