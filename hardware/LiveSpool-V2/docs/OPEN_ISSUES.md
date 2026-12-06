# Open issues

| Issue | Evidence needed before closing |
|---|---|
| Screen seat and post datum | Measure active area, bezel/outline offsets, corner radii and all four post coordinates from one glass corner. Verify thread and hole engagement with the existing screws. |
| Stack, cables and airflow | Measure the rear Pi/cooler/NVMe footprint, USB and HDMI positions, cable exits, adapter bend under natural routing, actual ribbon sweep and fan inlet/exhaust datums. The 79/85 mm depth allowances are provisional. |
| Base depth | Settle the tradeoff between raising/positioning the display, clearing the rear stack and retaining a low compact front. The original reference base obstructs an illustrative centered stack at one sampled ray. |
| Load path | Verify the load arrow, fixed/moving ends, actual hole pitch per face and safe thread depth, platform isolation and overload stop travel. |
| Amplifier | The physical ADC is NAU7802 at 0x2A. Verify Adafruit identity/revision, terminal fit and the axis/datum for each measured wiring extent. Rev B is the stronger candidate. |
| NFC reader | Measure the two hole centers from PCB edges, hole diameters, actual board/component height and connector direction. The measured 37 mm diagonal disagrees with a 25 × 25 mm pattern. Establish antenna-to-tag standoff and test with both full and empty spools. |
| GPIO breakout | Verify mounting hole datums, live ribbon/terminal clearance and driver reach in the proposed position. Confirm the updated 26.33 mm stack and 29.27 mm wired width in its installed orientation. |
| Cradle and feet | Check sitting height and no stationary contact for both spool sizes and under load. Measure compressed foot clearance and evaluate bottom vent access at the actual installed height. |
| Source license and branding | The supplied 7-inch file is identified as MakerWorld Exclusive. Obtain explicit permissions before redistributing mesh-derived files. Confirm page-specific licensing for the three secondary model listings before using their CAD assets. Obtain the owner's standalone approved logo if branding is desired. |
| Manufacturing | Confirm printer/build volume, hardware engagement, service sequence, PETG fit and heat/creep performance during later authorized phases. |

## Phase 2 disposition

- **Envelope.** The 197 × 203.60 × 113.60 mm package remains viable at a 35° display angle with a raised glass datum and localized bends. Confirm actual connector, bend and fan locations using the measurement worksheet before setting the screen opening and side clearances.
- **Power sensitivity.** The proposed localized upper/lateral route clears. A deep sweep at the low alternate adapter position reaches through the original floor plane. Record the fitted elbow's position and full attached cable sweep before choosing the final cover geometry.
- **GPIO and NFC tight fits.** The modeled GPIO-to-cradle gap is 1.00 mm and the NFC connector-to-rear-boundary gap is 0.35 mm. Measure bracket and board tolerances and bound movement before detailing these areas.
- **Service access.** Tool access for the lower display posts needs the removable cover off. Verify with the owner's drivers and the actual plug-disconnect sequence.
- **Physical follow-up.** Use the recorded load-cell faces and thread checks for Phase 4, and measure tag center, antenna offset, loaded spool gap and PN532 hole geometry for Phase 5. Later tests establish bar travel, overload stop gap, spool roll, tipping, compressed feet, airflow and NFC reliability.

See [Phase 2 packaging](PHASE_2_PACKAGING.md) and [view index](PHASE_2_VIEWS.md).

## Phase 3 disposition

- **Closed in the model.** The measured glass, pitches, leading edge offsets, post-face depth, Pi plan envelope and 70 mm cabled depth drive Phase 3 CAD. The old 79/85 mm reservations remain archived.
- **Physical screen fit.** Verify the glass recess and powered viewing area. Check M2.5 thread and engagement and the existing M4 screws, nuts and tool reach.
- **Routing and cooling.** Verify touch USB position, HDMI and GPIO connector reach, slack at the rear strain relief and the fan's actual inlet and exhaust.
- **Manufacturing.** The X2D left-nozzle plate and brim fit are verified, as are the X1 Carbon and P1S stock corner exclusions. Check the final slicer support, layer strength and PETG shrinkage through coupons and physical prints.
- **Next phase.** Verify load direction, mount depth, fastener engagement, cradle travel and overload limits before detailing the moving and stationary supports.

See [Phase 3 review](PHASE_3_ENCLOSURE.md).

## Phase 4 disposition

- **Cell identification and engagement.** Verify the directional mark, actual mounting-face and hole symmetry, M4 thread depth and the head/washer stack. Screen all existing proposed screws against the real blind depths before assembly.
- **Cradle prototype.** Check the maximum real flange diameter, width, closing tolerances, lug strength and seating of both spool sizes. Verify the large spool at the rear keeper, the small spool across the full pocket and both under misaligned placement.
- **Isolation and stop.** Set no operational gap until normal travel and a defensible safe deflection limit are physically established. First prove stop and apron contact order with a rigid dummy. Check the real ribbon fold before enabling motion. Log creep, zero return and corner loads.
- **Printing.** The X2D is the sole intended printer. Use matte black PETG for stationary parts and Bambu green PETG for the cradle. Verify supported surfaces, layer quality, nut fit and usable brim before physical trials.
- **Phase 5.** Confirm existing tag center, antenna stand-off and repeatable scanning with the new rear-aligned cradle. Detail the fixed reader housing after approval.

See [Phase 4 review](PHASE_4_WEIGHING.md).
