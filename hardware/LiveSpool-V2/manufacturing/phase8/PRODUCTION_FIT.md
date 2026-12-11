# Phase 8 production fit and manufacturing correction

Use the complete local `prototypes/phase8/10-production-intent/` folder for the next full-size fit work. The main enclosure and structural bottom plate are separate editable projects. The owner will use the full enclosure project to cut out the full-width display surround in Bambu Studio before printing the entire body. No new dedicated coupon is needed.

## Owner fit results and current changes

| Item | Result and correction |
| --- | --- |
| Rear NFC shelf | Both existing mounting holes aligned and the approved housing seated correctly in the printed shelf. The case opening now widens only across X to **12.40 mm**, with the verified **8.30 mm** front-to-back dimension at Y192.90–201.20. The rear exterior wall is restored. Both clamp-bearing regions remain unchanged. The housing and cover use the approved files from `63b8213`. |
| Power inlet protrusions | These were mounting ears and blind M4 pilots for the earlier two-piece strain-relief jaws. Both ears and jaws are retired. A short 45° side-wall ramp incorporates a **2.10 × 3.40 mm** tie opening. Retain the existing removable wear liner. Loop a suitable narrow cable tie through the anchor and around the insulated low-voltage cable jacket, and leave a service loop to the adapter. Keep the tie away from the connector and exposed wiring. |
| Rear ledges and right-hand steps | The long shelves were non-contact shadow masks beneath the cradle wing gap. They did not guide or bear the spool or cradle. Their webs and the obsolete adjacent GPIO-carrier cuts produced the stepped right-side section. The shadow ledges and corresponding inboard webs are retired. Existing staggered body screw stations and actual electronics clearance remain. |
| Support geometry | Both upper display tabs receive ~45° under-tab reinforcement with the original rear driver corridor cut through the added ribs. The verified display seat, hole axes and 35° angle stay fixed. An obsolete USB loom eye was removed. Printing orientation remains underside down. |
| Bezel | The owner approved the 3.00 mm corner thickness, recessed seating and exterior alignment. The prior ribs now register in four matching pockets. An entrance land retains **0.08 mm nominal interference** as each rib passes it, and the seated pocket unloads the interference. |
| Structural plate and cradle | Reuse the verified 4.00 mm nominal plate, its local power clearance, fixed M4×16 load-cell fastening, M2.6×10 body closure, both M4×25 stops, ADC mounts and feet. Cradle profile and gap fill are preserved. |

### NFC connector installation and screws

The connector can be fed through the case shelf and approved NFC housing separately before fastening. The slots are offset along Y. With the housing detached and the base removed, feed the plug through each opening in turn, connect the module and lower the housing onto its two screw axes while drawing the flexible wire slack through the shelf. CAD checked the nominal 11.00 × 7.05 mm plug envelope through the shelf with **0.30 mm** minimum clearance, and a separate 8.00 × 3.20 mm wire corridor through the assembled interface. Both verified screw-bearing regions remain geometrically identical at **180.80 mm²** each. Verify the actual boot depth and harness before applying force.

Both NFC attachment pilots are **Ø3.25 mm × 7.55 mm** from the housing bearing face with **0.85 mm** of modeled roof. The case holes are **Ø4.35 mm** through a **3.20 mm** shelf stack. The largest supplied self-tapper is M3, which is smaller than the existing pilot. The supplied sizes cannot provide thread bite in this hole. Preserve the housing. Where the existing pilots are already threaded M4, the existing **M4 × 8 mm** underside screws give **4.80 mm** nominal engagement and **2.75 mm** reserve to the blind end. For a bare pilot, confirm the thread method and compatible M4-size screw before installation. An M4-size plastic thread-forming screw would need the supplier's specified pilot compatibility and an actual under-head length of about 8 mm. Fit the NFC housing with the base removed so both heads remain accessible.

### Matching snap recesses

Each recess has **0.92 mm radius** at the land and extends **0.15 mm past the flat pocket side**. The **1.12 mm** straight length includes **0.06 mm allowance** on each end of the molded rib. The recess has a **0.16 mm** entry ramp and a **0.24 mm** seat-side ramp. The straight rib is unchanged at radius 0.85 mm and projection 0.28 mm. The screen location, 3.00 mm bezel, 1.80 mm fascia extension, existing finger relief and **0.35 mm** glass clearance remain fixed. FreeCAD found **0.07 mm** clearance from each seated rib to its pocket and no seated overlap. The entry land engages the rib during travel. The full ring establishes snap force, ease of hand removal and repeatability.

## CAD verification

FreeCAD verified continuous rear wall stock across the former slit, the 60 mm display installation sweep and four unobstructed rear driver paths. The body and structural plate still seat without overlap. Cradle-to-body clearance at rest remains **2.00 mm**, NFC-to-spool clearance remains **1.50 mm** for both spools, and the approved NFC slide retains its full **60 mm** removal travel. The power tether clears the modeled 12 × 9 mm plug approach. The revised enclosure is a valid solid and its STL reopens as a closed printable mesh.

## Classic comparison slice

Bambu Studio desktop **02.09.02.65** sliced the new case underside down on the **X2D main 0.4 mm nozzle**, with **0.20 mm Classic** walls, PETG Matte and the active **Cool Plate SuperTack** profile. The comparison uses the owner's supplied Classic estimate as the baseline. The process remains editable.

| Estimated measure | Owner Classic baseline | Corrected Classic slice |
| --- | ---: | ---: |
| Total time | 10 h 19 min | 9 h 49 min 37 s |
| Total filament | 262.27 g | 255.84 g |
| Support and interface | 37.28 g | 33.36 g |
| Gap fill | 27.80 g | 27.99 g |

Support and interface decreased by 3.92 g. The remaining supported regions still put the case above the optional 10 g target. The owner can choose the wall generator and final supports in Bambu Studio.

## Production print inventory

| Required printed part | Local editable project and mesh |
| --- | --- |
| Main enclosure | `90-main-enclosure.3mf` and `90-main-enclosure.stl` |
| Structural bottom plate | `91-structural-bottom-plate.3mf` and `91-structural-bottom-plate.stl` |
| Front bezel | `93-front-bezel.3mf` and `93-front-bezel.stl` |
| Spool cradle | `92-spool-cradle.3mf` and `92-spool-cradle.stl` |
| Approved NFC reader housing | `03-00-nfc-full-rev4-x2d.3mf` and `03-01-nfc-full-rev4-housing.stl` |
| Approved NFC slide | Same editable NFC plate and `03-02-nfc-full-rev4-slide.stl` |
| Rear inlet wear liner | `06-07-rear-power-port-liner-black.3mf` and matching STL |

All unchanged files were copied byte-for-byte from their verified local packages. The new case STEP is in `exports/STEP/Phase 8 Production Fit/`. The owner controls production slicer settings and reinforcement on the editable projects.

## Next acceptance checks

1. Cut the full display surround from the editable enclosure project. Fit the actual display and screws, then insert and remove the full bezel by hand. Inspect the corners, glass clearance and rib wear after repeated cycling.
2. On the full enclosure, check the real NFC connector, shelf seating and rear cover removal. Trial the power inlet liner, tie anchor, actual plug and adapter. Confirm strain is carried by the anchor and cable jacket.
3. Install the plate, load cell, cradle and electronics. Verify actual structural fastener bite, load isolation and stop settings from measured travel. Check the two spool sizes, weighing repeatability, wiring, GPIO and cooling.
4. Record real NFC reads and verified write/readback. Full-size fit, retention, load capacity and weighing performance remain physical acceptance items.

[FreeCAD assembly](../../cad/assemblies/Live%20Spool%20V2%20-%20Phase%208%20Production%20Fit.FCStd) · [Engineering checks and file fingerprints](production-fit-validation.json) · [Physical test worksheet](TEST_RECORD.md)

## Printed enclosure and NFC follow-up

The production enclosure has now passed the owner's display, PLA bezel, direct GPIO and NFC attachment alignment checks. See the [owner observations and next NFC print package](NFC_FULL_REV5.md). The Rev 5 housing fits the printed shelf in CAD. Support-free enclosure printing remains deferred.
