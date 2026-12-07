# Phase 8 full-size NFC housing · Revision 4

Print the combined editable `03-00-nfc-full-rev4-x2d.3mf` in the local `prototypes/phase8/03-nfc-full-rev4/` folder. It contains the full-size solid-front housing and rear slide flat on one plate. The same folder holds `03-01-nfc-full-rev4-housing.stl` and `03-02-nfc-full-rev4-slide.stl`, already oriented for printing. Station-coordinate STEP files with the matching stems are in the local `exports/STEP/Phase 8 NFC Revision 4/` folder. [FreeCAD assembly](../../cad/assemblies/Live%20Spool%20V2%20-%20Phase%208%20NFC%20Revision%204.FCStd) · [Rear slide cross-section](../../cad/assemblies/phase8-nfc-rev4-views/01%20Rear%20T%20slide%20section.png)

## Revision 3 full-size physical results

The owner approved the reinforced side and bottom rails, structural strength, smooth travel and gravity retention. Upright printing left rough supported surfaces and an uneven bottom. The connector did not pass through the wiring opening, the PCB holes were slightly misaligned, and the exposed rails faced the spool. PLA interface material gave too little benefit to retain. [Revision 3 print files and approval history](NFC_FULL_REV3.md)

## Geometry and fit

| Feature | Revision 4 |
| --- | --- |
| Fixed housing, station X × Y × Z | 58.00 × 26.80 × 66.044 mm, compared with 54.70 × 14.20 × 66.044 mm for Revision 3. The width grows 3.30 mm. All additional depth extends rearward. The installed pair is 29.00 mm deep, with its rear face 14.80 mm behind the nominal case rear datum. |
| Cover and guides | 58.00 mm full-width flange, 2.00 mm thick. A recessed finger grip opens at the top. Matching 45° faces capture the slide. Nominal clearance is 0.30 mm per side at the neck, approximately 0.34 mm normal to the angled faces, and 0.20 mm behind the flange. Side stock outside the widest channel is 3.40 mm per side. |
| Retention | The flush flange blocks inward travel and the dovetail blocks outward travel. A positive bottom seat at Z = 56.00 mm has 4.00 mm of backing height away from the port. FreeCAD verified clearance during 60 mm of upward removal and contact under downward, forward and rearward displacement. Allow at least 60 mm of service space above the installed slide. |
| Scan wall | The smooth spool-facing wall is 1.20 mm thick with 0.95 mm remaining at the recessed NFC mark. Both Ø200 and Ø140 mm modeled spools retain 1.50 mm nominal clearance. |
| Wiring port | The lower exit has a full 12.40 × 8.00 mm rectangular passage behind the case. The two 2.00 mm × 45° upper corner cuts leave an 8.40 mm horizontal bridge. The clearance check uses an 11.00 × 7.05 mm connector boot cross-section. The 7.05 mm is an assumption from the previous 8.65 mm assembled envelope less the assumed 1.60 mm PCB. Measure the actual boot and wire bend, and smooth the printed exit edges before routing. The unchanged enclosure opening remains a cable route. Verify that the installed harness can be connected and routed through the existing opening. |

The assembly recomputed without error. The case and cradle cleared both parts. The PCB, estimated rear component protrusions and provisional connector cleared the housing and slide, and the PCB cleared the rear extraction path with the cover removed. STEP round-trips remained valid single solids and both STLs reopened as closed meshes. Confirm actual solder height, harness bend and free travel after printing. Bottom-stop strength under handling remains a physical check. [Geometry and slice verification](nfc-full-rev4-validation.json)

## PN532 placement and fasteners

The owner measured the installed red board at approximately 42.70 × 41.00 mm, with Ø3.25 mm holes approximately 7.60 mm from the respective edges. The resulting 27.50 mm horizontal and 25.80 mm vertical pitches give a 37.71 mm diagonal, consistent with an approximate 37 mm hand measurement. The earlier provisional layout used 25 × 25 mm. Elechouse's published V3 outline is 42.70 × 40.40 mm. The 27.80 × 25.20 mm mounting pattern attributed to V3 is shown in Elechouse's identifiable V3.5 drawing. Revision 4 uses the owner-measured offsets. [Local hardware index](../../docs/HARDWARE-INDEX.md) · [Elechouse V3 manual, p. 2](https://www.elechouse.com/elechouse/images/product/PN532_module_V3/PN532_%20Manual_V3.pdf#page=2) · [Elechouse V3.5 mounting drawing, p. 13](https://www.elechouse.com/wp-content/uploads/2026/11/PV532_V3_5_User_Manual_v1_4.pdf#page=13)

Looking into the open rear with the port down, the upper-right hole is at station **X = −13.75, Z = 101.40 mm**, and the lower-left hole is at **X = +13.75, Z = 75.60 mm**. Both PCB seats are at **Y = 194.60 mm**. Fit the board with the antenna toward the spool and the connector at the bottom. The PCB seats 4.00 mm behind the scan wall. Its projected antenna center is X = 0 and Z = 88.50 mm, subject to the actual board and tag placement.

Start with Mikniri M3 × 5 mm self-tapping screws in 4.00 mm-high, Ø7.00 mm PETG bosses with Ø2.40 × 3.80 mm blind pilots. Use the editable Rev4 aliases in the FreeCAD `Layout` spreadsheet. The boss has 2.30 mm radial stock around the pilot. With 5.00 mm measured under the screw head and a 1.60 mm assumed PCB, the screw reaches 3.40 mm into the boss including its point, leaving 0.40 mm before the end of the pilot and 0.60 mm before the inside of the scan wall. Measure the real PCB, screw and tapered tip, then trial the screw by hand. Aim for at least 0.30 mm before the scan wall and verify adequate full-thread bite, a seated board, and no boss splitting or wall distortion. Trial an available M3 × 4 mm if the longer screw lacks reserve and verify engagement before use.

Prefer self-tapping screws for lightweight electronics mounts and nonstructural printed attachments. Retain machine screws for the load cell, spool cradle, structural weighing assembly, factory-threaded hardware and frequently serviced structural joints where appropriate.

The estimated spool-flange-to-antenna copper stack is **7.00 mm plus actual tag recess** (1.50 mm clearance + 1.20 mm wall + 4.00 mm standoff + an assumed 0.30 mm copper offset). The Revision 3 estimate was **5.45 mm plus tag recess**. Measure the actual tag and use the owner worksheet to record read and write/readback results. [Revision 3 scanning stack](NFC_GRAVITY_REVISION.md) · [Physical test worksheet](TEST_RECORD.md)

## Bambu Studio setup and validation

| Setting | Revision 4 combined plate |
| --- | --- |
| Orientation | Housing smooth scan face down, cavity up. Slide broad exterior face down, dovetail up. |
| Machine, material and plate | Bambu Lab X2D main 0.4 mm nozzle, one slot of Bambu PETG Matte Black for both parts and supports. Cool Plate SuperTack profile on the physical BIQU Frostbite plate, 60 °C bed and 245 °C nozzle. |
| Process | 0.16 mm High Quality, 0.20 mm initial layer, four walls, five top and bottom layers, housing 25% gyroid and slide 95% cubic. 45 mm/s outer wall, rear seam, by layer, prime tower off. |
| Brim | 7 mm outer only, 0.00 mm object gap. |
| Support | Housing Tree Auto, Default, 30°, build-plate-only unchecked. Base and interface use the same PETG. Slide support is off. Top/bottom Z gaps 0.16 mm, XY gap 0.35 mm, first-layer gap 0.20 mm, top/bottom interface spacing 0.50 mm and two interface layers each. |

Bambu Studio **02.09.02.62** sliced the full-size flat pair at **2 h 13 min 53 s and 57.28 g PETG**. The preview showed local tree support at the wiring opening, **0.23 g** base and **0.02 g** interface. No support was needed on the slide. The exported toolpath verified main-nozzle use, bed/nozzle temperatures, no prime tower and both brim footprints inside the bed. The owner's flat Revision 3 comparison was approximately **1 h 23 min and 28.58 g**, including **0.56 g** of support and interface. Revision 4 adds about 51 minutes and 28.70 g overall and uses about 0.31 g less support material. [Saved settings, toolpath checks and hashes](nfc-full-rev4-validation.json)

## Assembly and physical validation

1. Cool the plate before releasing the parts. Remove the local tree support and brim. Record corner lift, finish at the port and rail faces, and any debris. Smooth the port edges without enlarging the dovetail.
2. Dry-fit the rear slide. Verify flush seating and free upward removal by the finger grip. With light hand pressure check for binding, inward or outward release, rail flex, and downward movement beyond the stop.
3. Check the actual PCB, holes, solder height, harness and fastener dimensions. Trial-fit the board by hand, route the connector down through the larger port and inspect the bend, chafe points and slack through the existing case opening. Check that the cable and screws clear the seated slide and its travel.
4. Fasten the housing to the approved station mounts. With both spool sizes, check minimum clearance while rolling and shifting the spool through its working travel. Verify full rear cover removal at the intended installation location.
5. With the antenna facing the spool, record reads and verified write/readback results on a disposable tag at the actual operating gap and offsets. Record clearance, finish, rail and stop strength, and any failure in the [test worksheet](TEST_RECORD.md).

To reproduce the print package, use FreeCAD's bundled Python with `scripts/prepare_nfc_rev4.py stage` from the mechanical project directory. This uses the verified local Revision 3 editable plate as a process template. Slice the staged project in Bambu Studio from `prototypes/phase8/.studio-work/nfc-full-rev4/`, export the slice with the same basename and `.gcode.3mf` extension, and save the editable copy with the `-desktop.3mf` suffix. Run `scripts/prepare_nfc_rev4.py collect` to validate and publish the local editable file. Full-size Revision 4 physical validation and owner approval remain pending.
