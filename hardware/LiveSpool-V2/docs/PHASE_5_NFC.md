# Phase 5 enclosed NFC reader

The fixed reader sits on the rear deck of the stationary case. Its rounded matte black PETG housing encloses the red PN532 board, plug and wiring. A Bambu green PETG cover slides down on captive rails to a positive stop. The ramped right-hand detent cams in when the cover is installed or deliberately lifted. Two short lands at each lower guide reduce fore-and-aft play at the seated end. A recessed NFC symbol identifies the scan area. The cover carries no board load.

The Phase 5 assembly keeps the 197 × 203.60 × 113.60 mm stationary envelope, 35° near-flush display, R12 shell corners, four display bridges, Pi 5 and NVMe, fitted 90° AGVEE adapter and measured 70 mm cable envelope with the local 75 mm reserve. The area behind the display stays open. The 75 mm cradle, moving rear keeper, removable reinforced load frame and both existing M4 overload adjusters carry forward from Phase 4.

## CAD and datums

In the [editable FreeCAD assembly](../cad/assemblies/Live%20Spool%20V2%20-%20Phase%205%20NFC.FCStd), the fabrication group contains the stationary shell, fixed black housing and green cover as distinct editable solids. Separate branches contain the PN532 and tag, connector and cable, screw and tool reservations, coupons and the inherited moving cradle. Edit the Phase 5 entries in **Layout dimensions and datums** and recompute. The [parameter register](../hardware/measurements/phase5-nfc-parameters.psv) records the nominal inputs and evidence. Enter negative lengths in FreeCAD with an initial equals sign, for example `=-0.2 mm`.

| Item | Current input and evidence |
| --- | --- |
| PN532 | Approximate owner dimensions are 41.00 mm across and 42.70 mm high with the plug pointing down. The harness allowance extends another 15 mm, for 57.70 mm total. The measured stack reservation is 8.65 mm from the board face. The nominal 10 mm cavity has 9.45 mm from the board face to the main rear wall and 10.35 mm to the local relief. The 1.60 mm laminate thickness, plug footprint and discrete component envelope are provisional. |
| Board pattern | The module photo shows two diagonal mounts. With the connector pointing down and viewed from the spool bay in station coordinates, the upper screw is on the negative-X side. The 25 × 25 mm offset estimate yields 35.36 mm, compared with the independently reported roughly 37 mm diagonal. Adjust both pitches, both midpoint offsets and hole diameter from caliper readings in the installed orientation before printing. |
| Stationary attachment | 52.00 mm wide body, 14.20 mm front-to-back. The seat follows the Phase 4 deck and remains within the original envelope. Case modifications are two Ø4.35 mm through-holes at X ±17.00 mm and Y194.40 with Ø8 flat underside spotfaces. The central chute is reused. No shell reinforcements or new enclosure openings were added elsewhere. |
| Rails | 58.00 mm cover height and 60.00 mm service travel. Nominal side clearance is 0.30 mm at each tongue and 0.27 mm at each face shoulder. Front and rear tongue running gaps are 0.25 and 0.28 mm. Lower lands reduce axial clearance to 0.12 mm per side of each tongue. The detent protrudes 0.40 mm past the running guide edge and sits in a blind pocket. PETG fit, friction, retention and noise require a coupon and assembly test. |
| Tag alignment | Large spool bottom Z40.50 and six-o'clock tag datum 48.00 mm above it give Z88.50. The design projects the estimated antenna-band center onto X0 at the same height. The 140 mm spool passes mechanical checks. Its tag datum remains a physical measurement. |

The existing red-board component-face photograph shows a perimeter loop around the electronics. A manually registered front-on projection of the visible board outline and both opposing sides of the perimeter band places its geometric center within roughly a millimeter of the board midpoint at this image quality. The nominal X and Z offsets are rounded to zero and remain independently adjustable. The photograph does not resolve the copper depth or RF center. The vendor drawing corroborates the perimeter-antenna architecture and publishes a 42.70 × 40.40 × 4.00 mm module envelope. Use the owner's actual 8.65 mm stack allowance for the installed connector. [Elechouse PN532 V3 manual](https://www.elechouse.com/elechouse/images/product/PN532_module_V3/PN532_%20Manual_V3.pdf#page=2)

The flange plane to near copper estimate is **4.65 mm plus actual tag recess**. The stack is 1.50 mm outside air, 1.20 mm PETG, 1.65 mm inside air to the laminate and an estimated 0.30 mm to copper. The icon recess removes 0.25 mm at its grooves, leaving 0.95 mm PETG there. Keep any tag carrier thickness or label setback in the measured tag recess. Use ordinary nonconductive green PETG.

## Fasteners and service

| Location | Existing hardware to try first | Nominal fit to verify |
| --- | --- | --- |
| Two PN532 posts | Low-head M2.5 × 6 if the hardware on hand clears the real PCB holes. Prefer compatible nonconductive screws if already on hand. | Ø2.05 mm PETG pilots with about 4.4 mm insertion after the nominal 1.60 mm laminate. Head diameter ≤4.50 mm and height ≤1.50 mm. A 1.50 mm head leaves 0.15 mm to the cover. Seat both pads flat before snugging. Use minimal clamp force and avoid adding metal inserts or washers near the trace. Check RF performance with the chosen screws. |
| Two hidden case bosses | Existing M4 × 8 socket screws, with head diameter ≤7.0 mm. Use separate screws from those retaining the cradle. | A 3.20 mm stack from the underside bearing seat to the black housing gives approximately 4.80 mm engagement. The Ø3.25 pilot can take a tap after printing. M4 × 10 fits the CAD if already available and actual measured depth permits it, with 0.75 mm nominal bottoming margin. Check head seating, engagement, boss web and actual pilot depth before torque. |

Install the housing from the open underside. Feed the harness through the existing chute. Seat and fasten the PN532 to both posts, plug it in with the wire exit down, and secure slack through the integral tie eye. Guide the cover downward from above until the seating lands bottom out and the detent seats. Confirm a free spin of either spool.

For service, remove the spool and leave 60 mm overhead. Grip the cover at the top recess and pull upward until the detent releases. Disconnect the plug and loosen the tie as needed. The model permits a 5 mm downward unplugging move and a 45 mm straight PCB extraction toward the empty spool bay after the screws are removed. The wire remains behind the PCB during cover movement. The nominal clear region behind the plug is 1.70 mm. Dress the harness clear of the two case screw drivers, the moving rear keeper, the load cell and its stops. Verify the real boot footprint, insertion throw, bend radius and strain-relief slack before fixing the tie.

## Current GPIO reference

The current assembly is the 40-pin GPIO ribbon and screw-terminal breakout measured in Phase 1. Its PCB is 63 × 17.50 mm, hole pitch is 58 mm, and standoffs are 10 mm. Assembled thickness is approximately 26.33 mm and wired width approximately 29.27 mm. The inherited 70 × 35 × 35 mm envelope and independent tool access remain. Use current hardware and its matching evidence. The older green breakout-board photographs document a superseded configuration. The actual terminal-block mount is assigned to Phase 6.

## Prototype print setup

Use the X2D only. Put matte black and green PETG in the left nozzle on their respective plates. The print-oriented STL for the black housing has its rear wall down so the two PCB posts grow from that wall. The green cover's scan face is down, with the long rails and flexure length in the plate plane. Inspect the rail lips, tie eye bridge, pocket roof and green tongue toes in layer preview. Start with targeted supports or a support interface in the auxiliary nozzle where necessary. Keep support out of the flexure slit and avoid scarring the guide surfaces. Start with the paired 20.60 mm-high rail/detent coupons, then verify full-length straightness and the lower seating lands on the full-size prints.

The [review views](PHASE_5_VIEWS.md) include manufacturing orientation and clearances. The [validation report](PHASE_5_VALIDATION.md) lists the remaining physical checks.
