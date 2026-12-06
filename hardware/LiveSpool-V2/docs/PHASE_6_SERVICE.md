# Phase 6 electronics mounts and bottom service cover

The matte black PETG service cover comes away as a single piece with its four adhesive rubber feet. The GPIO terminal carrier, ADC cassette and rear power grip attach to dedicated stationary case seats. The display and weighing assemblies retain their approved mounts. The centered opening behind the touchscreen remains available for display service and airflow.

## Bottom cover and support path

The cover sits inside the existing R12 shell at Z0. The stationary envelope uses that datum, with the rubber feet extending below it. Its nominal **190.56 × 197.16 mm** outline has R8.78 corners and a **0.22 mm** perimeter gap. The plate is **3.60 mm** thick before its stiffening ribs, isolated screw towers and four underside foot recesses. The four closure locations use recessed M4 screws and side-loaded M4 nuts. The narrowed pocket entries are a PETG fit trial for captive retention. The left rear screw sits farther back to clear vertical removal of the ADC cassette.

The case transfers load from the frame landings into the side walls, four direct compression bridges, the cover's matching seat pads and the rubber feet. The cover has no intentional contact with the moving cradle or load-cell sensing span. Its rear grip and electronics mounts draw no support from the cover. The nominal 7.62 mm foot height sits 0.18 mm into the 22 mm square locating recess, leaving **7.44 mm** between the desk and the cover plane before foot compression. The four closure screws remain accessible with the feet installed.

## GPIO and ADC mounting

The current 63 × 17.50 mm GPIO screw-terminal breakout keeps its right-side, downward-facing location. Two 10 mm standoffs sit at the measured 58 mm pitch. The cross-board centerline is an inherited reference that should be checked on the physical board. Small recesses in the 4 mm carrier put 3 mm of nominal M2.5 × 6 screw length into each standoff. Two existing M4 screws attach this carrier to the stationary right wall. Prepare the standoffs and board on the bench, then attach the carrier from the underside. The screw terminals and carrier screws have independent access. The wired reference uses 26.33 mm overall thickness and 29.27 mm width. The 70 × 35 × 35 mm installation reservation remains in the model.

The current NAU7802 stays in the left electronics bay with its terminal facing down. Its carrier moved 9 mm rearward within that bay to accommodate the wire approach. A removable end latch allows the PCB to slide out of its two edge channels on a workbench. The mount leaves an open solder-side center and retains the bare laminate edges. The terminal face and side plugs are reachable after removing the bottom cover. The cassette drops out as a complete module after disconnecting the plugs and removing its two mounting screws. Measure the PCB, all component overhangs and the solder protrusions before ordering or printing a finalized mount. The [hardware reference status](HARDWARE_REFERENCE_STATUS.md) records why the vendor models remain candidates.

## Wiring, power and air

The model retains the measured 70 mm installed display package and the localized 75 mm reserve. The GPIO ribbon follows the approved local fold at the display. Its onward route passes behind the forward standoff, with a separate 51 mm provisional strip at the current header. Use the 40-pin ribbon's natural lay and reserve extra loop length at the header. The wire geometry includes the ADC logic link, the fixed-side load-cell sense loop, the existing PN532 path, the display HDMI/USB leads and the right-side power route. The ADC cassette and left side wall provide reusable tie eyes. Retain the Phase 5 PN532 tie and chute. Keep the left-bay load-cell pair separate from the right-wall power bundle and preserve a free loop at the fixed end of the cell. Dress each lead with enough slack for its connector to release without tension. Verify real cable cross-sections, bend radii and capture locations during the prototype dry fit.

Power uses the existing AGVEE adapter and a two-piece grip near the rear exit. Two underside-access M4 screws release both jaws. The compliant jacket model is Ø4.80 mm with a **Ø4.60 mm** trial grip. Measure the actual cable and back off compression if the jacket distorts. A flanged, rounded liner remains captured behind the existing aperture and protects the jacket from the rear edge. Remove the jaws and guide the replacement plug through the liner. The tested rigid envelope is **12 × 9 × 22 mm**. Confirm that the actual detachable plug, molding and cable bend fit before relying on that path.

Seven rounded **3.40 × 18 mm** slots in each bottom bank provide a forward inlet and a return path. The foot elevation gives both banks access to room air. The existing Pi cooler intake and transfer reservations stay clear of the new structural features, and the upper opening remains available to relieve warm air. The two banks' actual flow directions require thermal testing. Additional rear openings or fans were unnecessary for the retained airflow concept.

## Stationary plate evaluation

Two full-width trial plates were checked beneath the touchscreen. The low plate crossed the power corridor in the forward bay. The raised plate crossed the display/Pi envelope and the HDMI lead reservation. The approved side ledges and four removable bridges already support the display. The dedicated electronics seats and lower cover ribs provide mounting and local stiffness in the areas where they are needed. The final assembly uses those discrete features and retains the open center.

## Fasteners and maintenance

| Location | Existing hardware to try first | Nominal arrangement |
| --- | --- | --- |
| Bottom cover | Four M4 × 8 socket screws and four M4 hex nuts | Head diameter envelope Ø7 mm and height 4 mm. Seat depth 4.35 mm. The nut pocket is 7.25 mm across flats with 3.55 mm height and a narrowed 6.94 mm entry. Trial the nut insertion, fit and reused fasteners. |
| GPIO PCB and carrier | Two existing M2.5 × 6 standoff screws. Two M4 × 8 carrier screws. | The standoff screws enter 3 mm nominal. The M4 carrier screws enter the case pilots 4 mm nominal. |
| NAU7802 cassette | Two M4 × 8 carrier screws and one M4 × 6 end-latch screw. | Board edge channels carry the PCB. The end latch mechanically retains it without relying on the unknown hole pattern. |
| Rear power grip | Two M4 × 16 socket screws | Both jaws release from below. The jaw package is 9.30 mm deep before the case pilot. |

Disconnect power and remove the spool before opening the underside. Support the enclosure on a padded work surface with room for the cover and feet to drop clear. Unplug each module before releasing its screws. For display removal, release the four bridges and disconnect the leads; the display can then move 45 mm outward along the display normal. The closure leaves the scale frame, both overload adjustments and NFC attachment accessible from the open underside. Carry the Phase 4 commissioning procedure and the Phase 5 PN532 physical checks forward.

## Edit and print

Use the Phase 6 entries in **Layout dimensions and datums**. The [parameter register](../hardware/measurements/phase6-service-parameters.psv) records measured dimensions, candidate details and trial allowances. The eight printed parts remain separate editable solids. Print stationary parts in matte black PETG on the Bambu Lab X2D. The established green cradle and green NFC slider retain their approved material. The [validation report](PHASE_6_VALIDATION.md) and [review images](PHASE_6_VIEWS.md) list print directions, local exports and the remaining prototype measurements.
