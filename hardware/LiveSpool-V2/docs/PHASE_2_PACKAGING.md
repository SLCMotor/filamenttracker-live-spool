# Phase 2 packaging study

The recommended preliminary stationary envelope is **197.00 wide × 203.60 deep × 113.60 high**, identical to the Phase 1 T-Scale body bounds at the stated precision. The floor datum excludes the four feet and the removable spool. The uncompressed feet extend 7.62 below it. The large spool reaches Z=240.50, and its outer diameter projects 1.50 beyond each side of the 197 mm footprint above the deck. Retain the **35° display angle**. Raise the glass lower edge to Z=35 and route the rear cable bends in separate regions. This is the smallest practical configuration evaluated at the selected screening allowances. It remains conditional on the actual adapter, fan and ribbon positions.

All dimensions below are in mm. Refer to [the visual review index](PHASE_2_VIEWS.md), [validation and exact measurements](../validation/packaging-results.json) and the [editable assembly](../cad/assemblies/Live%20Spool%20V2%20-%20Packaging%20Study.FCStd).

## Assembly datums and placement

X=0 is the centerline, +X is operator right as seen from the front, +Y runs front to rear and +Z is up. The origin is at the front center of the underside of the bottom cover. The glass-local axes map to operator left, up the inclined face and behind the glass. Thus the right-hand USB protrusion seen from the rear lies on operator left. The circuit boards are envelope models taken from the Phase 1 hardware references. The editable layout parameters position the groups in this document.

| Item | Proposed location and evidence |
|---|---|
| Display and Pi | Glass front lower center (0, 9, 35). Midpoint (0, 50.88, 64.32). Four post faces 13.25 behind glass, sampled on the provisional centered 155 × 92 pattern. Rigid stack rear limit 51 mm normal to the glass. Retain direct mount behind the display. |
| Load cell | X centered, Y=109.50 to 184.80 and Z=19.00 to 31.69. Fixed front pair center Y=119.50 on the stationary support. Moving rear pair center Y=174.80 supporting the saddle. Location and hole assignment assume the Phase 1 opposite-face drilling hypothesis. Confirm the load arrow and thread depth before designing mounts. |
| Moving cradle | Usable Y=112.90 to 187.90. Center tangent Z=40.50. The symmetrical analytical profile is R104 across ±62, close to the reference's sampled R≈103. Use the front and rear edges as axial stop reservations. The planned moving saddle occupies Y=163.50 to 183.50. |
| Spools | Axis parallel to Y. Ø200 × 68 runs Y=119.90 to 187.90 and Ø140 × 36.5 runs Y=151.40 to 187.90 when each is placed against the moving stop. Each sits at Z=40.50 bottom tangent. The small-spool row is a separate load case. |
| Fixed NFC reader | Cover front Y=189.40, reader substrate front Y=191.60, antenna alignment target (0, 187.90, 88.50) at the spool face. Antenna center is provisionally the PCB center projected across Y. Connector exits down to a wire corridor on the rear wall. |
| NAU7802 | Left bay, board bounds X=−84.00 to −58.70, Y=120.00 to 143.00, Z=8.00 to 12.50. Keep the short differential load-cell lead on this side and cross forward on the low-voltage signal path. |
| GPIO | Right bay, fixed board underside-facing, substrate bounds X=53.00 to 70.50, Y=118.00 to 181.00, Z=23.40 to 25.00. Down-facing screws are reachable after bottom-cover removal. The 70 × 35 × 35 reservation represents the measured assembly plus estimated wiring and tool margins. |
| Feet and floor | 3 mm planning plane, four 22 × 22 pads centered at X=±74 and Y=23/180. Provisional recessed-head approach axes at X=±82 and Y=47/156.60. Rear power exits near (84, 203.6, 11) through a strain-relief reservation. |

The local FreeCAD assembly includes all six original STL meshes. Shell and base use the Phase 1 matched holes with origin offsets (−147.50, −58.19939, 0) and (−561.00, −52.21939, +3.00). Base seating Z is provisional. The four loose items keep their source print transforms in a separate hidden group. Their assembled poses are unresolved. The [licensed-reference rules](REFERENCE_SOURCES.md) still apply. The original overlay file and comparison view stay in the ignored `cad/reference/` directory.

## Alternatives

The trials keep the same hardware, 35° angle, wall allowance and spool datum strategy. The cable bands are scenario geometry. A 2 mm fan-to-ribbon target was used for screening, with at least 1 mm for the modeled discharge corridor and tool-adjacent non-contact parts. The approved NFC air gap of 1–2 mm is independent of these cable targets.

| Option, W × D × H | Clearance and tradeoffs |
|---|---|
| Low glass, 197 × 203.60 × 113.60 | At Z=29, the rigid Pi envelope intersects the 3 mm cover by **571.15 mm³**. The modeled ribbon and power bends also intersect. The low fascia resembles the reference closely, but would require a pocket, opening or different placement. Cover service and inlet geometry would compete for the same vertical space. |
| Short plan, 197 × 197 × 113.60 | At Z=35, rigid stack-to-cover gap remains 3.49. Moving the cradle and rear assembly forward adds ribbon-fold and cradle overlap and lowers air separation. This yields a shorter body but packs the moving platform and screen cable path together and leaves less room for service and wall reinforcement. |
| Near-sized trim, 197 × 203 × 113.60 | At Z=35, the rigid stack clears and the ribbon clears the moving cradle, but the schematic fan gap drops to about 1.68 and the discharge corridor gap to about 0.89. The visual difference is minimal. Hold the extra 0.60 depth for margin. |
| **Recommended, 197 × 203.60 × 113.60** | At Z=35, the cover gap is 3.49, the local power bend gap is 2.59 and the localized ribbon and fan corridors clear in the tested arrangement. Maintains the original width, depth, height and slope. The taller front seat makes room for an independently removable floor and tool access without increasing the envelope. |
| Raised contingency, 197 × 210 × 119.60 | At Z=41, clears 9.49 under the rigid stack and 8.59 under the selected power sweep. Gives more room to tune an upper/lateral cable route and increases PETG part size. Store as a contingency if the as-built rear stack differs. A genuinely low 85 mm adapter sweep still requires relocation, reroute or a separately evaluated floor change. |

A width increase has no modeled benefit. The leftmost screen USB cable corridor reaches X=−92.20, leaving 3.30 inside a nominal 3 mm wall. The right power corridor reaches X=94.50, leaving 1.00 inside the opposite wall. These are margins to nominal side planes. Cable terminals, wall fillets, bosses and strain relief require detailed routing later.

## Critical clearance and interference

The assembly checks use exact FreeCAD BRep intersections and distances for the modeled envelopes. A measured component outline can still be placed provisionally. A clash in a provisional scenario establishes the geometric consequence of those assumptions.

| Check | Result in the recommended study |
|---|---|
| Rigid Pi stack → cover / load cell / cradle | **3.49 / 9.45 / 9.83** minimum. The Ø200 spool clears the glass by 26.21 and provisional rigid stack by 16.94. |
| Local fold → cover / cradle / load cell | **5.21 / 4.56 / 5.65** approximate model clearance. The bundle path with the relaxed fold remains the main item to verify on the real harness. |
| Upper/lateral adapter → floor / cradle | **2.59 / 6.56**. The low 85 mm sensitivity volume intersects the cover by **747.11 mm³**. This is a routing conflict only in that scenario. Actual adapter coordinates and freely bent lead control the choice. |
| Fan → ribbon / selected adapter | About **2.00 / 23.00** in the modeled corridors; the exact results table carries the CAD measurements. The fan inlet and outlet are provisional. |
| Mid plenum → ribbon / cradle | About **1.49 / 19.90**. Retain the floor intake and discharge near the Pi with separation to limit recirculation. |
| Large and small spool rear faces → NFC cover | **1.50** in both centered, rear-aligned virtual cases. Cover-to-board body standoff is 1.00. Cavity depth 10; connector reserve to rear boundary only **0.35** after allowing 1 mm behind the skin. No stationary contact in the static cases. |
| GPIO standoff/wired ceiling → moving cradle | **1.00** static at both checked standoffs. A 1 mm closure would consume that gap. Phase 4 must bound actual movement and provide a guarded clearance. |
| M4 recessed approach → foot pad | Pad-to-driver gap about **7.4–8.0**. The cover is removed with the feet attached during service. |
| Load cell / cradle interface | Fixed mount and moving saddle touch their assigned faces with zero volumetric overlap. Each spool touches only the cradle and moving rear-stop proxy in the inspected paths. The empty 3 mm flexure envelope has clearance to cable paths. Any overload stop must have travel calibrated against actual load-cell deflection. |

There were no solid interpenetrations in the recommended physical component matrix. Ribbon-to-connector, display USB/HDMI routing into their connector envelopes and the power transfer out of the local adapter reservation are intended joins between schematic route volumes. The two lower display driver volumes intersect the installed bottom cover. The tool path is available from below after the cover is removed. At 38 mm of outward normal motion, sampled every 2 mm, the display frame and Pi stack remained clear of the floor, load cell, cradle and NFC structure. This models translating independently after unplugging or freeing service loops. The opening, post bracket and real connector removal path still require later verification.

## Support, NFC and stability

A circular cross section of R104 yields a centered tangent at Z=40.50 for both smooth spool envelopes. Using a ±62 support half-width, the analytical contact angle at the edge is 36.6°. The idealized spool center would rise about **0.79 mm** for Ø200 and **6.70 mm** for Ø140 as its tangent moved from center to the edge of the analysis arc. The shallower rise for the large spool is a reason to check flange widths, lateral rocking and end-stop engagement under real loading. The two axial stop reservations are attached to the moving tray. Nominal unused axial space is **7.00** for the large spool and **38.50** for the small spool when rear-aligned.

The moving screw pair midpoint is Y=174.80. The large and small rear-aligned envelopes have centerlines at Y=153.90 and 169.65, respectively. Their nominal axial moment arms to the moving pair midpoint are −20.90 and −5.15. With a 1 kg spool and 10 mm lateral eccentricity, the lateral moment is about 0.098 N·m before tray mass. Validate weighing for front, rear and side offsets and ensure the stop cannot transfer ordinary spool load to the stationary frame. The analytical support polygon runs X≈±74, Y≈23–180 at the foot centers. Both spool centers lie inside it. The narrow centered spool is about 10.35 forward of the rear foot-center line. Actual tipping depends on station mass and center of gravity, foot compression, friction and hand force. As a sensitivity example, a 1.1 kg station with an empty center at (0, 95) subject to a horizontal load 100 above the feet tips about the front foot line at approximately 7.8 N, absent sliding or a stabilizing downward component. Test firm screen touches and off-center placement on the assembled station.

The Bambu tag center is **40.50 + 48.00 = 88.50**, calculated from the contact geometry. At 1.50 air plus a 1.20 cover, the tag is **2.70** from the inside cover surface, plus the actual antenna and PCB stack offset. Keep fasteners clear of the perimeter antenna and protect the scale from rearward motion into the reader. For example, a 0.50 rearward shift leaves 1.00 before adding spool or assembly tolerance. The conflicting 25 × 25 and 37 diagonal measurements remain open. The small spool is mechanically rear-aligned, with NFC optional. Verify read and write with physical spools, especially where flange and tag locations vary.

## Cable routing, airflow and service

The screen USB and HDMI loops remain alongside the display. The scouted ribbon route folds over the lower-left packaging corridor and crosses forward of the fixed load support to the downward-facing GPIO connector. The selected power reserve transfers across the front of the GPIO bay into a right-side route and out a rear pass-through with strain relief. The closest modeled separation to the GPIO wiring reserve is 1.09. Keep the NAU7802 and differential lead left of the load path and away from the right-hand power channel. Preserve the original harness and measure bend radius and connector seating under no tension. The capsule corridors define reserved space and do not specify the cable's bend radius. The PN532 runs downward into the rear channel and the flexure remains unobstructed.

The floor has separate inlet and discharge reservations under the Pi and SSD. The nominal 7.62 foot height sets an upper limit on underside clearance before compression, floor flatness and tolerances. Thermal performance remains untested. A discreet rear exhaust may be warranted if temperature or recirculation tests fail with the bottom path. Report thermal evidence before adding visible vents as agreed.

Installation starts with the display stack at its posts, then the fixed load structure, reader and removable electronics. Route and test wiring with the floor off, secure the strain relief and close the cover using the recessed screws. Put the tray onto its moving pair and insert a spool last. For service, remove the spool, disconnect power and withdraw the floor with the feet attached. Reach screws and connectors from underneath, loosen the display posts, then extract the stack out and up along the screen normal after unplugging cabling. Avoid using the glass as a mount or pry surface. Preserve separate cradle and reader removal. Brackets, cable clips, vent openings and fastener engagement remain for later phases.

## Measurements and Phase 3

The layout can advance to owner review on current measurements. Before freezing the screen seat and bracket, capture the installed rear stack from the lower-left glass corner viewed from the rear. Record the stack's plan position, connector centers, the farthest point of the fitted power bend behind the glass and its height along the glass, the natural ribbon fold and the fan's inlet/outlet edges. Use the [annotated measurement sheet](../cad/assemblies/phase2-views/16%20Display%20datum%20measurements.png). Exact active area, corners and all four post offsets are needed when drawing the opening. Load-cell and NFC holes, deflection, foot compression, cradle tolerances and physical NFC tests remain tracked in [open issues](OPEN_ISSUES.md).

Once approved, Phase 3 should establish the four-post bracket, nearly flush bezel and removable base relationship at the 35° datum. Model the front floor and cable escape with the measured cable sweep and demonstrate the removal path before committing to exterior tooling surfaces. No changes to the ten approved decisions are proposed.
