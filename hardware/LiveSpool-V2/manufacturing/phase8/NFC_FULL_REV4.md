# Phase 8 full-size NFC housing · Revision 4 mount and retention correction

Print the combined editable `03-00-nfc-full-rev4-x2d.3mf` in the local `prototypes/phase8/03-nfc-full-rev4/` folder. It contains the full-size solid-front housing and rear slide flat on one plate. The same folder holds `03-01-nfc-full-rev4-housing.stl` and `03-02-nfc-full-rev4-slide.stl`, already oriented for printing. Station-coordinate STEP files with the matching stems are in the local `exports/STEP/Phase 8 NFC Revision 4/` folder. [FreeCAD assembly](../../cad/assemblies/Live%20Spool%20V2%20-%20Phase%208%20NFC%20Revision%204.FCStd) · [Reduced depth and single lower port](../../cad/assemblies/phase8-nfc-rev4-views/02%20Reduced%20depth%20and%20lower%20port.png) · [Approved T-slide profile at the initial Revision 4 checkpoint](../../cad/assemblies/phase8-nfc-rev4-views/01%20Rear%20T%20slide%20section.png)

## Revision 3 full-size physical results

The owner approved the reinforced side and bottom rails, structural strength, smooth travel and gravity retention. Upright printing left rough supported surfaces and an uneven bottom. The connector did not pass through the wiring opening, the PCB holes were slightly misaligned, and the exposed rails faced the spool. PLA interface material gave too little benefit to retain. [Revision 3 print files and approval history](NFC_FULL_REV3.md)

## Owner validation of the previous refined Revision 4 print

The owner approved the housing dimensions, appearance, flat print orientations and surface finish, T-shaped cover and chamfered retainers, and structural strength. The single lower port passed the actual connector freely. The upper-right PCB standoff aligned. The lower-left standoff needed adjustment, and the cover felt too loose and heavy. The first fit correction tightened the removable profile, reduced its infill to 25%, and moved only the lower-left standoff.

The subsequent full-size pair was printed by the owner at 15% infill. They remained satisfied with the housing dimensions, appearance, structure, single port, flat orientation and chamfered slide. The lower-left PCB boss was still slightly misaligned. The tighter slide still fell out when inverted. The new plate uses 15% gyroid on both parts and adds a progressive fit at the top of the slide.

## Geometry and fit

| Feature | Revision 4 |
| --- | --- |
| Fixed housing, station X × Y × Z | 58.00 × 19.40 × 66.044 mm. Housing depth decreased from 26.80 mm and seated depth from 29.00 to 21.60 mm. The rear face is 7.40 mm behind the case rear datum. Width and height are unchanged. |
| Cover and guides | 58.00 mm full-width flange, 2.00 mm thick. A recessed finger grip opens at the top. Matching 45° faces capture the slide. Nominal clearance is 0.10 mm per side at the neck and 0.10 mm normal to the angled faces through the straight run, and 0.20 mm behind the flange. Side stock outside the widest channel is 3.40 mm per side. Both 45° faces are retained. The housing channel stays at its approved dimensions so the new cover can be trialed in the existing print. |
| Retention | The flush flange blocks inward travel and the dovetail blocks outward travel. A positive bottom seat at Z = 56.00 mm has 4.00 mm of backing height away from the port. FreeCAD verified clearance during 60 mm of upward removal and contact under downward, forward and rearward displacement. Allow at least 60 mm of service space above the installed slide. |
| Scan wall | The smooth spool-facing wall is 1.20 mm thick with 0.95 mm remaining at the recessed NFC mark. Both Ø200 and Ø140 mm modeled spools retain 1.50 mm nominal clearance. |
| Wiring port | The single lower opening starts 6.35 mm above the scan face when flat and has a 12.40 × 8.00 mm rectangular passage. Two 2.00 mm × 45° upper corners leave an 8.40 mm bridge and 3.05 mm of solid wall above it. CAD verified straight passage of the provisional 11.00 × 7.05 mm boot through the housing. The 7.05 mm is the 8.65 mm owner envelope less an assumed 1.60 mm PCB. The existing 9.00 × 8.30 mm case chute passes an 8.00 × 3.20 mm modeled wire corridor. The 11 mm boot cannot pass the case chute straight. Feed it through the detached housing and route the wires into the case before fastening the housing. Measure the actual boot and wire bend, and smooth printed port edges before routing. |

The front wall and PCB stayed at their approved stations. The depth budget is 1.20 mm scan wall + 4.00 mm standoffs + 8.65 mm PCB and connector envelope + 0.70 mm rear running space + 7.05 mm full T-slide depth = 21.60 mm seated, or 19.40 mm for the fixed housing. The modeled connector sets the depth. A Ø6.00 × 2.00 mm provisional screw head clears the slide by 5.75 mm.

The assembly recomputed without error. The case and cradle cleared both parts. The PCB, estimated rear component protrusions and provisional connector cleared the housing and slide, and the PCB cleared the rear extraction path with the cover removed. STEP round-trips remained valid single solids and both STLs reopened as closed meshes. Confirm actual solder height, harness bend and free travel after printing. Bottom-stop strength under handling remains a physical check. [Geometry and slice verification](nfc-full-rev4-validation.json)

### Progressive slide fit

The straight profile has 0.10 mm clearance on each neck side and 0.10 mm normal to each 45° face. Over the uppermost 8.00 mm of the slide, both profiles grow linearly by 0.12 mm per working face. Clearance is 0.04 mm halfway along the taper, then becomes 0.02 mm nominal interference at the final seated cross-section. The trailing upper end engages last, with rigid CAD contact beginning approximately 1.33 mm before seating. FreeCAD checks the location and small extent of the overlap. Printed friction depends on the resulting rail dimensions and finish. In the FreeCAD `Layout` sheet, `r4TaperLength` and `r4TaperTakeup` adjust taper length and take-up independently of the straight profile.

## PN532 placement and fasteners

The owner selected the published 27.80 × 25.20 mm pattern rotated 90° for this installation. This gives **25.20 mm left** and **27.80 mm down** from the confirmed upper-right boss when looking into the open rear cavity. The nominal diagonal is **37.52 mm**. Elechouse's public mechanical reference explicitly lists the pitches in the V3.5 manual. Its older V3 user guide provides the module outline. Check the actual installed board against the rotated pattern before tightening. [Local hardware index](../../docs/HARDWARE-INDEX.md) · [Elechouse mechanical reference, p. 13](https://www.elechouse.com/wp-content/uploads/2026/11/PV532_V3_5_User_Manual_v1_4.pdf#page=13) · [Elechouse V3 user guide, p. 2](https://www.elechouse.com/elechouse/images/product/PN532_module_V3/PN532_%20Manual_V3.pdf#page=2)

The upper-right center remains at station **X = −13.75, Y = 194.60, Z = 101.40 mm**. The lower-left center is **X = +11.45, Y = 194.60, Z = 73.60 mm**. The board face, 4.00 mm standoff height, antenna position and downward connector are unchanged.

Start with Mikniri M3 × 5 mm self-tapping screws in 4.00 mm-high, Ø7.00 mm PETG bosses with Ø2.40 × 3.80 mm blind pilots. Use the editable Rev4 aliases in the FreeCAD `Layout` spreadsheet. The boss has 2.30 mm radial stock around the pilot. With 5.00 mm measured under the screw head and a 1.60 mm assumed PCB, the screw reaches 3.40 mm into the boss including its point, leaving 0.40 mm before the end of the pilot and 0.60 mm before the inside of the scan wall. Measure the real PCB, screw and tapered tip, then trial the screw by hand. Aim for at least 0.30 mm before the scan wall and verify adequate full-thread bite, a seated board, and no boss splitting or wall distortion. Trial an available M3 × 4 mm if the longer screw lacks reserve and verify engagement before use.

Prefer self-tapping screws for lightweight electronics mounts and nonstructural printed attachments. Retain machine screws for the load cell, spool cradle, structural weighing assembly, factory-threaded hardware and frequently serviced structural joints where appropriate.

The estimated spool-flange-to-antenna copper stack is **7.00 mm plus actual tag recess** (1.50 mm clearance + 1.20 mm wall + 4.00 mm standoff + an assumed 0.30 mm copper offset). The Revision 3 estimate was **5.45 mm plus tag recess**. Measure the actual tag and use the owner worksheet to record read and write/readback results. [Revision 3 scanning stack](NFC_GRAVITY_REVISION.md) · [Physical test worksheet](TEST_RECORD.md)

## Bambu Studio setup and validation

| Setting | Revision 4 combined plate |
| --- | --- |
| Orientation | Housing smooth scan face down, cavity up. Slide broad exterior face down, dovetail up. |
| Machine, material and plate | Bambu Lab X2D main 0.4 mm nozzle, one slot of Bambu PETG Matte Black for both parts and supports. Cool Plate SuperTack profile on the physical BIQU Frostbite plate, 60 °C bed and 245 °C nozzle. |
| Process | 0.16 mm High Quality, 0.20 mm initial layer, four walls, five top and bottom layers, 15% gyroid for both parts. 45 mm/s outer wall, rear seam, by layer, prime tower off. |
| Brim | 7 mm outer only, 0.00 mm object gap. |
| Support | Housing Tree Auto, Default, 30°, build-plate-only unchecked. Base and interface use the same PETG. Slide support is off. Top/bottom Z gaps 0.16 mm, XY gap 0.35 mm, first-layer gap 0.20 mm, top/bottom interface spacing 0.50 mm and two interface layers each. |

Bambu Studio **02.09.02.62** sliced both full-size parts flat at 15% gyroid infill. Preview placed 0.14 g of support base and 0.01 g of interface at the housing port. The exported toolpath verified the main nozzle, bed and nozzle temperatures, the disabled prime tower, and both brim footprints inside the bed. [Saved settings, toolpath checks and hashes](nfc-full-rev4-validation.json)

| Slice estimate | Prior saved 25% plate | Corrected 15% gyroid plate |
| --- | ---: | ---: |
| Total print time | 1 h 40 min 22 s | 1 h 42 min 03 s |
| Total PETG | 40.01 g | 38.40 g |
| Support and interface | 0.15 g | 0.15 g |
| Housing alone | 23.18 g | 23.07 g |
| Cover alone | 15.84 g | 14.34 g |

Part-only masses come from the object-labeled extrusion paths and exclude brims and supports. The owner’s separate 15% physical print settings were not the comparison plate. FreeCAD checked 60 mm upward travel, positive inward and outward capture, and bottom seating. The intentional 0.145 mm³ seated contact is confined to the taper. The final housing changes are confined to the lower-left boss and its pilot.

## Assembly and physical validation

1. Cool the plate before releasing the parts. Remove the local tree support and brim. Record corner lift, finish at the port and rail faces, and any debris. Smooth the port edges without enlarging the dovetail.
2. Dry-fit the rear slide and feel for smooth travel and gradually increasing resistance near the stop. Hold the unpowered housing inverted over a padded surface and check whether the cover stays seated under its own weight. Repeat hand removal and seating via the finger grip, then inspect for binding, whitening, rail spread or permanent set. With light hand pressure check for binding, inward or outward release, rail flex, and downward movement beyond the stop.
3. Check the actual PCB, holes, solder height, harness and fastener dimensions. Trial-fit the board by hand, pass the connector through the detached housing's lower port and route the wires through the case chute before fastening the housing. Check the bend, chafe points and slack. Check that the cable and screws clear the seated slide and its travel.
4. Fasten the housing to the approved station mounts. With both spool sizes, check minimum clearance while rolling and shifting the spool through its working travel. Verify full rear cover removal at the intended installation location.
5. With the antenna facing the spool, record reads and verified write/readback results on a disposable tag at the actual operating gap and offsets. Record clearance, finish, rail and stop strength, and any failure in the [test worksheet](TEST_RECORD.md).

To reproduce the print package, use FreeCAD's bundled Python with `scripts/prepare_nfc_rev4.py stage` from the mechanical project directory. This uses the verified local Revision 3 editable plate as a process template. Slice the staged project in Bambu Studio from `prototypes/phase8/.studio-work/nfc-full-rev4-retention/`, export the slice with the same basename and `.gcode.3mf` extension, and save the editable copy with the `-desktop.3mf` suffix. Run `scripts/prepare_nfc_rev4.py collect` to validate and publish the local editable file. Full-size Revision 4 physical validation and owner approval remain pending.


## Pending integration work

For the later consolidated Phase 8 main-enclosure refinement, physically verify the final housing mates to the enclosure mounts, routes the wiring and leaves rear cover service space. Review internal brackets and cable retainers for simplification. Prefer integrated NAU7802 standoffs with self-tapping screws. Decide the GPIO arrangement after physical verification of the 16 mm stacking headers. Keep the main enclosure and bottom service panel on separate build plates. Prepare the master editable multi-plate 3MF in Phase 9 after all components have physical approval.
