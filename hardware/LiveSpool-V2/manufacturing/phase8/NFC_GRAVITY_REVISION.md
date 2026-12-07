# Phase 8 NFC gravity-slide coupons

This page records the gravity-coupon round. The owner approved the slide and reported flexible retaining lips and loose strands in the housing. Use the [structural rim plate](NFC_STRUCTURAL_REVISION.md) for the next print.

| Local file in `prototypes/phase8/01-nfc-gravity/` | Contents |
| --- | --- |
| `01-00-nfc-gravity-pair-x2d.3mf` | Both coupons on the same X2D plate |
| `01-01-nfc-gravity-housing-coupon.3mf` and `.stl` | Reinforced housing, guide mouths and bottom stops. Rear face down. |
| `01-02-nfc-gravity-slide-coupon.3mf` and `.stl` | Gravity slide with thickened scan face, NFC symbol and flush top. Scan face down. |

The earlier coupon pair printed successfully on the X2D with the main 0.4 mm nozzle, 0.16 mm layers, BIQU Frostbite plate and Bambu PETG Matte Black for both parts. It slid smoothly with suitable play. The owner felt little snap engagement and found the rails and slide somewhat flexible. The four previous local coupon files are archived byte for byte in `prototypes/phase8/archive/nfc-detent-original/`. This includes the housing project as saved after its Frostbite setup.

## Repeat the print setup

- Use the **X2D main 0.4 mm nozzle**, **Bambu PETG Matte Black** for both objects and the same physical **BIQU Frostbite** plate. The saved previous housing project specifies Studio **Cool Plate SuperTack** (`Supertack Plate` in the project), **60 °C bed** and **245 °C nozzle** on the main nozzle for the first and remaining layers. The three revised projects use those values. [BIQU plate guidance](https://btt.dev.biquwiki.com/en/docs/accessories-docs/build-plate/cyrogrippro/)
- The baseline process is **0.16 mm layers**, **0.20 mm first layer**, **four walls**, five top and bottom layers, **5 mm outer brim** with a 0.10 mm gap, and support off. The housing uses **25% gyroid** and the slide uses **95% cubic** through its object override, matching the effective values in the archived projects. The final cover color is the owner's choice. Test the final material and color with the fitted reader.

## Proposed geometry

| Feature | Revision |
| --- | --- |
| Rail fit | Keep the measured-on-coupon running feel by retaining the original CAD clearances. Each tongue has 0.30 mm lateral clearance, the face shoulder has 0.27 mm, the front/rear gaps are 0.25/0.28 mm, and the lower lands retain 0.12 mm per side. |
| Structure and entry | Reinforce both guide walls outward from 1.45 to 2.80 mm at the main rail section. The local housing is now 54.70 mm wide. Both entrances flare outward over their top 3.25 mm, with approximately 0.66 mm side relief plus front and back relief. The slide keeps its existing tapered lower noses. |
| Seating and service | Gravity seats the cover on the lower shelf and two positive pads. The slide has continuous tongues and a continuous face at the former slit. The top is nominally flush, with a 0.28 mm ordinary cap seam and a centered 10 mm radiused finger recess for tool-free lifting. No snap or flexible latch is needed. Remove the spool before servicing and keep 60 mm overhead for the full slide. |
| NFC and board | The ordinary face is 2.00 mm thick, with 1.75 mm remaining at the recessed symbol. The spool-facing plane stays fixed at 1.50 mm nominal clearance for both spools. PN532 holes, antenna center and alignment keep their established X/Z positions. The board, screw seats and connector move 0.80 mm rearward for the thickened face. This preserves the 1.65 mm board-face air gap and 0.15 mm nominal screw-head clearance. The concealed cable passage stays fixed and the connector has 0.90 mm modeled rear clearance. |

The [editable FreeCAD assembly](../../cad/assemblies/Live%20Spool%20V2%20-%20Phase%208%20NFC%20Gravity.FCStd) is a separate file based on the approved Phase 7 assembly. The selected cut sections carry the actual upper entry, recessed icon and lower seating features at reduced length. Use the pair to check entry feel, local stiffness, gravity seating, flushness and tool-free lift. Full-length straightness, the real connector, mount alignment and NFC range require the full assembly after coupon review.

## Review and validation

- [Seated, lifted and coupon views](../../cad/assemblies/phase8-nfc-gravity-views/01%20Seated%2C%20lifted%20and%20coupon%20views.png)
- [Guide, stop and flush cap sections](../../cad/assemblies/phase8-nfc-gravity-views/02%20Guide%2C%20stop%20and%20flush%20cap%20sections.png)
- [Scan wall and spool clearance](../../cad/assemblies/phase8-nfc-gravity-views/03%20Scan%20wall%20and%20spool%20clearance.png)
- [CAD motion, spool and clearances](../../validation/phase8-nfc-gravity-cad.json) and [slicing and file verification](nfc-gravity-plates.json)
- [Bench worksheet](TEST_RECORD.md#nfc-gravity-coupon-retest) and [physical checks](PHYSICAL_VALIDATION.md#1-gravity-coupons-and-seating)

The nominal flange-to-copper stack is approximately **5.45 mm plus actual tag recess**. Check read and write performance with the actual reader, fasteners, PETG and tags. Use the coupon results to decide whether to release full-size revised NFC prints. The plate report records the Bambu Studio desktop toolpaths, including temperature commands, main-nozzle assignment, by-layer mode and first-layer footprints. The supplied 3MFs retain editable projects for slicing on the owner's station.

## Rebuild on the Windows CAD workstation

From `hardware/LiveSpool-V2/`, run these commands using FreeCAD's bundled Python:

~~~powershell
& 'C:/Program Files/FreeCAD 1.1/bin/python.exe' scripts/build_nfc_gravity.py
& 'C:/Program Files/FreeCAD 1.1/bin/python.exe' scripts/validate_nfc_gravity.py
& 'C:/Program Files/FreeCAD 1.1/bin/python.exe' scripts/prepare_nfc_gravity.py stage
& 'C:/Program Files/FreeCAD 1.1/bin/python.exe' scripts/section_nfc_gravity.py
~~~

Open each staged project in `prototypes/phase8/.studio-work/nfc-gravity/`, slice it in Bambu Studio, check for printing warnings and export the plate's sliced file into that directory using the matching stem and `.gcode.3mf` extension. The collection step validates those slices and saves the editable projects to `prototypes/phase8/01-nfc-gravity/`.

~~~powershell
& 'C:/Program Files/FreeCAD 1.1/bin/python.exe' scripts/prepare_nfc_gravity.py collect
& 'C:/Program Files/FreeCAD 1.1/bin/python.exe' scripts/prepare_nfc_gravity.py verify
~~~
