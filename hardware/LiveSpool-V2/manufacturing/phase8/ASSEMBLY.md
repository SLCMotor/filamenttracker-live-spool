# Phase 8 assembly instructions

For the current prototype, follow the [integrated assembly and fit guide](INTEGRATED_FIT.md). The earlier assembly procedure below records the separate bridge, frame and carrier design.

Use the passing coupons, exact Phase 7 parts and existing hardware. Set the display on a padded fixture whenever the enclosure is open. Disconnect power before unplugging boards, moving the wiring or replacing mechanical components.

For the [full-size Revision 4 NFC pair](NFC_FULL_REV4.md), lower the rear slide squarely to the bottom seat. Lift it through the finger recess for service.

## Prepare the printed pieces

1. Confirm the labeled material, dimensions and print settings from the inventory. Remove brims and supports, then inspect glass seats, nut pockets, scan face, rails, screw bores and load-bearing faces. Record layer separation, elephant foot, warped faces, incomplete holes and support scars. Trial fit before removing reference surfaces or tapping pilots.
2. Keep LU, LD, RU and RD bridges identified from the normal operator position facing the screen. The stage 02 LD bridge is the production part if it passes the coupon trial. Keep the four 20.57 × 20.57 × 7.62 mm FurniMate feet separate from the bottom-cover screws.
3. Measure screw length from the underside of its bearing head unless the fastener uses another documented datum. Confirm the thread and usable depth independently at each blind post. Subtract the measured grip stack to obtain planned engagement and leave a positive non-bottoming margin that includes measured tolerance. Compare with the component maker’s engagement guidance or the verified original stack. Short screws can strip a boss and long screws can damage a post or board.

## Existing hardware starting points

| Joint | Starting hardware | Check before tightening |
| --- | --- | --- |
| Display | Four existing likely M2.5 post screws. Four M4 ledge clamps with the existing nuts and any verified washers. | Check the physical post threads and all four blind depths. Nominal 4 mm bridge and 6 mm case ledge. Secure on the post faces and side ledges while the glass floats in its aperture. |
| PN532 board | Two Mikniri M3 × 5 self-tapping screws as a starting point. | Measure the grip stack and tip, check the Ø2.40 × 3.80 mm blind pilots, and verify thread engagement and reserve before the scan wall. [Fastener selection](NFC_FULL_REV4.md#pn532-placement-and-fasteners) |
| NFC fixed housing | Two existing M4 × 8 socket screws. | Confirm the 3.20 mm nominal deck stack, actual printed thread engagement and head fit. |
| Fixed end of load cell | Two M4 × 12 with measured washers if the stack permits. | Phase 4 example uses a 6 mm seat plus a 0.8 mm washer for about 5.2 mm insertion. Check the verified bar’s limits and every blind bore. |
| Moving cradle end of load cell | Two M4 × 8 through the nominal 4 mm web. | Check actual threaded depth, head recess and both spool sizes above the heads. |
| Stationary frame to case | Four M4 × 20 with existing nuts and suitable verified washers. | Confirm usable projection and full nut engagement at each bearing seat. |
| Both overload stops | Two M4 × 16 and two jam nuts per axis in the existing hardware arrangement. | Confirm thread engagement and adjustability. Commission from measured travel and verified limits using the physical checklist. |
| GPIO carrier | Two existing M2.5 × 6 standoff screws and two M4 × 8 carrier screws. | Check the 58 mm pitch, standoff depth and underside driver access. |
| ADC mount | Two M4 × 8 cassette screws and one M4 × 6 end-latch screw. | Confirm the actual board revision, edge clearance, solder clearance and positive latch retention. |
| Rear power grip | Two M4 × 16 socket screws. | Trial the actual plug through the liner and adjust jaw clamping to grip the jacket without visible deformation. |
| Bottom service cover | Four M4 × 8 socket screws and four M4 hex nuts. | Confirm captive engagement, recessed heads and four independent adhesive foot seats. |

## Assemble through the open underside

1. Fit the display/Pi/active-cooler/NVMe/SSD stack at 35°. Offer up all four bridges loosely to their matching posts and case ledges. The seated stack should enter without squeezing the glass. Use the approved mount orientation and support the load at the posts as the screws are seated. Check the upper opening is free and trial display removal along the outward normal before installing the nearby leads. The CAD release path is 45 mm.
2. Fit the captured rear liner, pass the actual power cable and fit the two-piece grip. Install the existing AGVEE 90-degree adapter where measured. Dress the display USB and HDMI, 40-pin GPIO ribbon and USB-C lead using the Phase 6 paths. Verify the 70 mm installed envelope and local 75 mm service allowance using the actual connected arrangement.
3. Mount the current GPIO screw-terminal breakout on its existing standoffs and install the NAU7802 cassette with its end latch. Seat the insulated board edges square and keep solder joints clear. Verify terminal access from the bottom with the intended driver. Arrange fixed wiring so the covers and connectors can be serviced without straining a lead.
4. Install the black rear NFC housing with its two hidden case screws. Fit the PN532 to the 4 mm posts with the antenna toward the spool and connector down. Pass the connector through the detached housing's lower port and route the wires through the existing enclosure chute before fastening the housing. Keep the harness clear of the slide. Lower the cover to the seat and verify tool-free removal with room for 60 mm of upward travel. [Revision 4 assembly checks](NFC_FULL_REV4.md#assembly-and-physical-validation)
5. Fit the stationary frame under the four case landings. Install the existing load cell with its identified fixed end and loading direction, then fit the moving green cradle at the other end. Leave the center sensing span clear and route a slack loop from the fixed end. Use the approved frame bearing faces and use the physical checklist to trial the stops with a dummy before setting them against the installed system. Keep the illustrated 2.20 mm gap identified as a CAD example.
6. Dry-fit both spool sizes and run the open-cover isolation and routing checks. Once all underside connections are secure, trial the bottom service cover and its four captive nuts. Install the adhesive feet on their separate pads. Check that the cover sits fully on its compression seats, screw heads sit recessed above the desk, feet clear the tools, and all vents and the rear display opening remain clear. Check the enclosure on the intended desk and shelf.
7. Conduct the [physical validation](PHYSICAL_VALIDATION.md) with the assembly open and closed as indicated. For service, take the spool off, disconnect power and remove the four cover screws. Keep the feet attached to the cover and support the display safely before undoing the relevant bridge fasteners.
