# Phase 8 NFC housing Revision 5

Open `prototypes/phase8/11-nfc-full-rev5/11-00-nfc-full-rev5-x2d.3mf` in Bambu Studio to print both full-size parts. The housing and slide are separate objects and can be assigned filament independently.

| File in local revision folder | Purpose |
| --- | --- |
| `Live Spool V2 - Phase 8 NFC Revision 5.FCStd` | Editable FreeCAD assembly. Expand **Revision 5** for the native boss, pocket and locator operations. |
| `11-01-nfc-full-rev5-housing.stl` | New housing, spool-facing front face down. |
| `03-02-nfc-full-rev4-slide.stl` | Approved Rev 4 slide, byte-for-byte, with the exterior rear face down. |
| `11-00-nfc-full-rev5-x2d.3mf` | One editable plate containing both parts. |

## Owner observations from the printed production enclosure

- The full-size enclosure printed in matte black PETG. All four display screws aligned and the complete display and PLA bezel fit.
- The 16 mm GPIO riser successfully supported the direct-mounted terminal board. Assembled electronics depth measured **60.30 mm**.
- Tree supports generally released reasonably well. Removal took more effort under mounting brackets. The upper crossbar had some extrusion sag where support coverage was incomplete. The owner accepted the printed enclosure in this condition.
- Both NFC mounting hole axes aligned on the printed case. Support-free main enclosure manufacturing is a future enhancement.

## Heat-set inserts and location

Both pockets remain at station **X ±17.00, Y194.40 mm** on the **Z52.00 mm** mating face. The inserts measure **Ø4.12 × 7.96 mm**. The **Ø3.77 × 8.50 mm** pockets have **0.40 mm × 45°** lead-ins and a **0.54 mm** nominal allowance under a flush insert. The **Ø8.00 mm** reinforcement retains at least **1.94 mm** radial plastic around the insert, **1.715 mm** around the lead-in mouth, and **1.80 mm** of plastic over the blind ends. The original pocket floor was only 7.55 mm above the mating face.

Use two **M3 × 10 mm machine screws** measured from under the head and **M3 flat washers approximately Ø7 × 0.50 mm**. Each washer bridges the existing Ø4.35 mm shelf hole. The CAD shelf grip is **3.20 mm**, giving **6.30 mm** nominal engagement with **1.66 mm** before the end of the insert and **2.20 mm** before the pocket floor. Verify washer fit, printed shelf grip and actual screw length before tightening. Install the inserts flush and inspect the bosses for movement or cracking after the first assembly.

The enclosure opening is **12.40 × 8.30 mm** in CAD and approximately **12.20 × 8.20 mm** as measured. Two opposing front tabs span **11.80 mm** across the opening, with **2.30 mm** of fore-aft stock, **1.50 mm** engagement and a **0.30 mm** entry chamfer. The actual opening is modeled at the nominal center, giving **0.20 mm** clearance at each side and in front. The tabs register on the sidewalls and against the front edge while the screws secure the housing. The rear stays open for the connector and harness. A full **7.80 mm**-deep perimeter lip would enter the offset connector path. At 11.80 mm outside width, an 11.00 mm nominal boot would leave just 0.40 mm wall on each side even with zero insertion clearance.

## Installation and physical checks

1. With the electronics disconnected and the bottom plate removed, install both brass inserts flush with the housing shoe. Confirm each fastener starts by hand and seats with its washer.
2. Feed the actual connector through the detached housing and then through the enclosure shelf. The modeled 11.00 × 7.05 mm connector envelope clears these two passages separately by **0.45 mm** and **0.30 mm**, respectively. The two passages are offset. Draw the flexible leads through as the housing is seated.
3. Guide the tabs into the printed opening, push the housing gently toward the front edge, start both screws from below and tighten evenly. Check for flush bearing, free lead movement and a clean, unstrained connector.
4. Fit the PN532 and cycle the approved slide through the full removal stroke. Verify screw and insert clearance, PCB seating, slide retention and removal by hand.
5. Check spool runout, the real gap and reliable NFC reads and write/readback with both spool sizes. CAD retains a **1.50 mm** nominal gap at Ø200 and Ø140 mm.

FreeCAD recomputation verified a single valid housing solid, zero enclosure overlap, both unchanged **180.803 mm²** clamp regions, and unchanged cover sweep. The revised solids do not intersect the PCB, modeled rear components, connector or wiring. The PCB still contacts its designed mounting face. The two STL files reopen as closed meshes. The station housing envelope remains **58.00 × 19.40 × 66.044 mm**.

## X2D process

Start with the X2D main 0.4 mm nozzle, 0.16 mm High Quality, Bambu PETG Matte, 245°C nozzle, and 60°C Cool Plate SuperTack for the physical BIQU Frostbite plate. Both parts use four walls, five top and bottom layers, 15% gyroid, a 7 mm outer brim with zero gap, and print by layer with the prime tower off. The housing uses Tree Auto, Default, 30°, with PETG support and interface. The slide has supports disabled. Check the boss entrances and locator chamfers after support removal.

Bambu Studio 02.09.02.65 sliced both objects in **1 h 43 min 37 s** with **38.60 g** total estimated filament. The toolpath check confirmed the main 0.4 mm nozzle, temperatures, by-layer sequence, enabled housing support, no prime tower and first-layer footprints within the usable plate.

[Editable FreeCAD assembly](../../cad/assemblies/Live%20Spool%20V2%20-%20Phase%208%20NFC%20Revision%205.FCStd) · [Digital checks and file fingerprints](nfc-full-rev5-validation.json) · [Physical worksheet](TEST_RECORD.md)
