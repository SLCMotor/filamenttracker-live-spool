# Phase 3 validation

| Check | Result |
|---|---|
| Earlier work | Both earlier CAD checkpoints and the seven protected mesh source files passed integrity checks. The local vendor-folder staging copy matches the owner-supplied drawing, now filed as `references/Current/ELECROW 7 Inch Touchscreen Monitor - Specs.pdf` in the Windows workspace. [Drawing and checksum](PHASE_3_DISPLAY.md) |
| FreeCAD | Both Phase 3 FCStd files reopened and recomputed in FreeCAD 1.1.3. The display datums, active area, rigid and cabled depth, outlines and switchable visibility survived reopening. |
| Parameter edit | Width 197.8, depth 204.4, height 114.0, wall 3.2, tilt 34.5° and bezel slip 0.65 recomputed the shell and all four bridges as valid single solids. The nominal values were restored in memory. |
| Solid fit | 47 shell pairs and 405 physical component pairs passed with zero volumetric penetrations. The alternate spools were evaluated independently. The 31 recorded detailed pairs include intended joins where the cable corridors extend into the ribbon and AGVEE source zones. |
| Tool and removal | Both driver axes at each corner clear the case. A 45 mm display release was sampled every 3 mm after simulated cable disconnect and with the cover off. Check installed tool reach and existing M2.5/M4 engagement before fastening hardware. |
| Critical dimensions | Pi-to-cover 8.97 mm, Pi-to-cradle 2.22 mm, local 75 mm reservation-to-cover 6.27 mm, power-to-ribbon 2.31 mm, and both spools-to-shell 2.00 mm. The critical aperture corner clears about 0.38 mm in the model. |
| Scale and NFC | A ±0.50 mm Y and −0.50 mm Z feasibility check kept the cradle, rear stop and each spool clear of the shell. This trial does not define overload travel. The NFC cover remains 1.50 mm behind the spool face. Connector-to-rear-boundary clearance is 1.70 mm. |
| Wall and footprint | Four geometry probes measured 3 mm wall thickness at straight side locations. The exported shell and 10 mm brim fit the selected X2D left-nozzle profile with **16.20 mm** minimum plate-edge gap. Both alternatives clear their stock corner exclusions by **4.50 mm**. [Build area check](PHASE_3_ENCLOSURE.md#printer-fit). Final slicing and physical fit checks remain open. |
| Review exports | The main enclosure and four bridge STEP files all opened as valid solids with matched volume. The corresponding five STL files opened as closed solids with matching bounds. They are in local `exports/STEP/` and `exports/STL/`. |
| Source and review | The candidate CAD and 18 review views were checked. The source PDF and its render, third-party mesh files and derived comparison files, private photos and credentials remain local. |

[Machine-readable results](../validation/phase3-results.json). Physical fit, thread engagement, deflection under touch, NFC and thermals require physical checks.

## Re-run

Run from the mechanical project folder with FreeCAD 1.1.3. Launch `scripts/review_enclosure.FCMacro` in the editor with a local preferences file under `validation/`. The macro rebuilds the two FCStd files and the editor views and records the result in `validation/enclosure-gui.local.txt`. Then run `scripts/section_enclosure.py` and `scripts/validate_enclosure.py` using FreeCAD's bundled Python. The validation script recreates the neutral review exports. Run `scripts/verify_printer_fit.py` against the installed Bambu Studio profiles to recreate the build area evidence.
