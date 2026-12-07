# Phase 8 NFC retaining rim

The owner approved this coupon round. Use the [full-size Revision 3 print plate](NFC_FULL_REV3.md) for the next NFC print.

Open `prototypes/phase8/01-nfc-structural/01-00-nfc-structural-pair-x2d.3mf` for the next print. The plate contains the upright structural housing coupon and the original 2.00 mm slide coupon, scan face down. Both parts print by layer using the X2D main 0.4 mm nozzle and Bambu PETG Matte Black. Use the BIQU Frostbite plate with Studio's Cool Plate SuperTack profile, 60 °C bed, 245 °C nozzle, and 0.16 mm layers.

The owner approved the gravity slide's thickness, rigidity, fit, seating and positive stops. The earlier test found flexible side retaining lips, a thin bottom cross rail and loose strands on unsupported retaining surfaces. The [previous coupon round](NFC_GRAVITY_REVISION.md) remains available for comparison.

## Measurements and design

| Area | Previous CAD | Structural revision |
| --- | --- | --- |
| Solid roof over PN532 | **2.00 mm** in Z at X0 and Y195.20, 197.80 and 200.10, away from the finger recess | **2.00 mm**, used as the structural gauge |
| Side retaining lips | **0.60 mm** working tip in Y at X±22.80, Z82. The outboard root spans **0.718 mm** in X at Y189.55. | **2.00 mm** continuous structural legs in Y outside the groove, with **2.80 mm** of root width in X at the same section. The original 0.60 mm working tips and the flared entries retain their exact dimensions. |
| Bottom horizontal cross rail | **0.50 mm** deep in Y at X0, Z54.40 | **2.00 mm** deep across the rim at the same Z, with a **2.00 mm** high continuous backing web that ties both legs together below the stop plane |
| Slide and fit | 2.00 mm scan face, 1.75 mm at the recessed symbol, approved gravity fit | Identical slide solid and running channels. Both stops, the finger recess and the flush top remain at their established datums. |

The two straight working tips sit between the exact guide void and the spool-facing plane. Extending those 0.60 mm sections to 2.00 mm toward the spool would reduce rim-to-spool clearance to approximately 0.10 mm. Extending them into the opposite side would narrow the channel. The 2.00 mm rim therefore wraps the guides outside that working region and supports them through the bottom cross rail. Physical testing should check stiffness at the tips as well as at the reinforced roots.

The reinforced housing retains the 54.70 × 14.20 mm overall footprint. The modeled nominal gap to each Ø200 and Ø140 spool is 1.50 mm. The PN532 mounts, connector, antenna, route and enclosure remain at the approved datums. The new cross rail is below the PCB and forward of the downward wire passage. [CAD measurements, swept fit and clearances](../../validation/phase8-nfc-structural-cad.json)

## Print orientation and quality

The housing coupon stands on its lower cut, putting the bottom cross rail next to the build plate and making the straight side channel lips perimeters that build vertically. The slide keeps its approved scan-face-down orientation. The project uses four walls, a 0.20 mm first layer, five top and bottom layers, 7 mm outer brim, and 25% gyroid for the housing plus 95% cubic for the slide. Verify the rim and guide surfaces in the layer preview. Use the [bench worksheet](TEST_RECORD.md#nfc-structural-rim-retest) to compare any loose strands, roughness and deflection with the previous housing.

Bambu Studio identified a floating cantilever inside the upright housing on the first trial. The final slice uses build-plate-only tree supports inside the housing under the interior overhangs. The slide uses no supports. The toolpath audit found no bridge or floating-shell extrusion in the straight retaining lips or bottom cross rail. Remove the tree supports through the open face before trying the slide. Studio estimates 22.57 g and about 1 hour 43 minutes for the pair.

## Files and validation

- Editable CAD. [Phase 8 NFC Structural assembly](../../cad/assemblies/Live%20Spool%20V2%20-%20Phase%208%20NFC%20Structural.FCStd)
- Review images. [Continuous rim and coupon views](../../cad/assemblies/phase8-nfc-structural-views/01%20Continuous%20rim%20and%20coupon%20views.png) · [Dimensional sections](../../cad/assemblies/phase8-nfc-structural-views/02%20Roof%20gauge%20and%20retaining%20rim%20sections.png)
- The local coupon folder contains both oriented STLs and the combined editable 3MF. The mechanical checkout's ignored `exports/STEP/Phase 8 NFC Structural/` contains both coupons and full parts as STEP. Full-size reference STLs are in `exports/STL/Phase 8 NFC Structural/` in the station coordinate system.
- [Bambu Studio plate and toolpath record](nfc-structural-plate.json)

The structural coupon retest, full-length fit with real hardware and NFC read/write testing are pending. The full-size STEP and STL files are for review until the retest is approved.

## Rebuild on the Windows CAD workstation

Run from `hardware/LiveSpool-V2/` with FreeCAD's bundled Python:

~~~powershell
& 'C:/Program Files/FreeCAD 1.1/bin/python.exe' scripts/build_nfc_structural.py
& 'C:/Program Files/FreeCAD 1.1/bin/python.exe' scripts/validate_nfc_structural.py
& 'C:/Program Files/FreeCAD 1.1/bin/python.exe' scripts/section_nfc_structural.py
& 'C:/Program Files/FreeCAD 1.1/bin/python.exe' scripts/prepare_nfc_structural.py stage
~~~

Open the staged plate in `prototypes/phase8/.studio-work/nfc-structural/` and slice in Bambu Studio. Export the slice with the same basename and the `.gcode.3mf` extension. Save the editable project with `-desktop.3mf` appended to the basename in the same folder. Then run `scripts/prepare_nfc_structural.py collect` and `scripts/prepare_nfc_structural.py verify` with FreeCAD's bundled Python.
