# Phase 4 weighing system

The approved **197 × 203.60 × 113.60 mm** stationary envelope, R12 plan corners, **35°** display, four removable display bridges and rear power passage carry forward. The shell adds **internal** load-frame landings and two black shadow ledges under the cradle returns. The cradle is a separately removable Bambu green PETG part. The fixed frame and shell use matte black PETG. The X2D is the sole intended printer.

## Load cell and fixed frame

The existing bar remains aligned front to rear. The measured envelope is **75.30 × 12.69 × 12.69 mm**. Hole center positions are Y=5, 15, 60.30 and 70.30 from the fixed end, conditional on the approximate 5 mm offsets and symmetric pair pitch. The model uses nominal M4 bores and a 5 mm **depiction** of blind bore depth. Verify the load arrow, mounting faces, thread depth and whether both ends really share pitch and offset before tightening any screws. The fixed front bar remains at Y=109.50 and its underside moves from Z=19.00 to **Z=16.50**. That 2.50 mm internal drop makes room for recessed moving-side screw heads and preserves the spool, NFC and stationary-envelope heights.

A removable transverse frame clamps underneath **four internal case landings** on 179 mm lateral center spacing. A tapered crossweb deepens to 27 mm station Z over the shoulders and spreads the load from the central fixed seat. The frame carries the stationary overload arms. Its four M4 clamps and the two fixed bar screws are reachable with the cover off. The cover, foam and electronics play no role in the weighing load path. The stationary sensing span stays clear; a free loop near the fixed end keeps the cable away from the moving end.

The load path runs from the spool flanges through the two seating faces and the rear cradle saddle into the moving threaded pair. The free center of the bar responds to that load. The fixed threaded pair transfers the reaction through the central seat, the crossweb, the two sets of molded shell landings and the station supports. The separate overload path runs from two cradle strike faces through the stop heads into the same fixed frame only after engagement. The four stationary attachment faces provide positive bearing under the crossframe clamp load. The current foot/cover attachment is an interface reference for later development, so stiffness of the assembled station has not been established.

Check PETG warp, sustained preload loss, layer direction, localized bearing and fatigue of the mount and cantilevered rear arms. Compression-bearing seats and broad local webs reduce reliance on the 3 mm cosmetic walls. Keep clamps removable, use appropriate washers where the stack allows, and compare initial and settled readings during a known-load dwell. The elastic beam sensitivity in the validation results shows frame deflection can matter. It omits fastener slip, shell/foot compliance, torsion, print anisotropy and creep.

## Universal cradle and rear indexing

| Profile considered | Behavior | Decision |
|---|---|---|
| Single R104 arc | Retains an original-style curve and a shared Z40.50 center bottom. Near-conformal Ø200 spool has only about 0.8 mm center rise to the analyzed ±62 mm contact limit. | Useful comparative envelope. |
| Compound nested radii | Curvature can soften transitions, but different radii cannot both hold the same bottom elevation on separated symmetric contacts without one geometry passing into the other near center. Additional profiles introduce more flange-dependent seating behavior. | Keep compound end guides and one seating geometry. |
| Two 20° faces with center relief | Two symmetric contact lines for both nominal sizes, away from the exposed fastener region. The V raises either spool about 0.36 mm per mm of ideal lateral offset before a guide engages. Open top and no rollers. | Selected. The Ø200 bottom stays Z40.50. The Ø140 bottom settles to **Z38.57**. |

Circular faces remain forward and backward and axes run along Y. The rear keeper indexes either spool to **Y=187.90**, nominally **1.50 mm** ahead of the stationary NFC cover. The 200 mm spool still puts its assumed Bambu tag center at **Z=88.50**. The smaller spool's NFC scanning is optional. No fixed housing surface supports the spool.

The general seating length is **75 mm**, with outer moving bounds about **150 × 78 mm**. A low full-width-center pair of keepers bounds the seat in Y. Elevated, tapered guides at the outer front selectively retain the nominal Ø200 spool in the rear **69 mm** of the tray: 68 mm nominal spool width plus 1 mm forward travel. This avoids the approved shell shoulder at the front of the large spool case. The elevated guides sit outside the Ø140 flange contact region. Short moving outer guides control lateral drift of the large spool before its rim reaches the case. The small spool can sit against the rear keeper or move forward within the open seat. For NFC, place it against the rear keeper.

The two stationary shadow ledges overlap the underside of the moving apron by **2.00 mm in plan**, with **3.00 mm** nominal vertical clearance. The ledges conceal some of the opening from above and leave the moving load path independent. There are no rubbing seals. Check real flange profiles, max widths, draft, layer texture, centering and keeper durability on printed parts. A wider-than-nominal flange needs a fit check against the 69 mm indexed span.

## Existing fasteners and service

| Joint | Starting option from existing stock | Thread and access check |
|---|---|---|
| Fixed front bar pair | **M4 × 12**, with a nominal 0.8 mm washer if actual stack allows | A 6 mm printed seat and 0.8 mm washer give about **5.2 mm** nominal insertion. Verify depth, require a conservative 0.5 mm remaining blind depth at least and target at least about 4 mm full usable engagement pending the cell's specification. A shorter option is warranted if actual available depth is insufficient. |
| Moving rear pair | **M4 × 8** through the 4 mm web | Nominal 4 mm engagement and socket cap top at Z37.19. Use a washer only if its measured thickness leaves acceptable engagement and small spool headroom. Confirm thread, head height and safe blind clearance before use. |
| Frame clamps | **M4 × 20** with existing M4 nuts and suitable washers | 7 mm frame seat, 6 mm shell landing and a nominal 3.2 mm nut leave washer and thread-projection allowance. Verify full nut engagement and real tool access under the cover. |
| Overload adjusters | **M4 × 16** and two existing nuts per axis in the example geometry | Verify full jam-nut engagement over the actual setting interval. Change to an available safe length only if the trial setting, floor gap and adjustment travel permit. Do not infer safe cell travel from screw length. |

Use a hex key with the bottom cover off for the front pair and four frame clamp screws. Pull the spool off, release the two rear screws from the top and lift the cradle before accessing the stop heads and upper nuts. Disconnect the load-cell lead and lower the cell or crossframe out through the service opening. The display mounts and outward release path carry over. The power and signal corridors change locally around the crossweb. Measured display depths **51/70 mm** and local **75 mm** allowances are retained; their cable X/Y paths and the fixed-end loop still require a physical fit check.

## Overload commissioning

Two fixed adjustable M4 heads at X=±19, Y=174.50 face moving cradle strike pads. The drawing shows a **backed-off 2.20 mm CAD example**. In a rigid dummy translation that gap closes before the apron or routed cables touch. This establishes modeled contact order and does not set the real gap or rate the overload device. The historical 3 mm free-space reservation is likewise a packaging dimension.

1. Unplug the station, inspect the gauge, verify the exact model if marked and obtain its rated, permitted overload and deflection information. If no suitable specifications or displacement limits can be established, leave the stop backed off and treat overload protection as unvalidated.
2. Check bar thread depth with a non-forcing gauge and verify screws cannot bottom. First prove both adjustable heads, jam nuts, tool access and non-contact travel on a **rigid dummy fixture**, without loading the real element.
3. Install the bar, isolate the wiring and measure cradle position with a dial indicator referenced to the fixed frame. Use known masses in small increments over the actual operating range, including tray tare and centered and offset loading. Verify free movement and repeatable zero and hold values after unloading. Stay inside the applicable permitted limits; stop on non-return, visible contact or unexpected reading changes.
4. Set and lock both stop heads only when a physically measured normal-travel window, tolerances and a defensible safe deflection limit leave a usable margin. Keep the verified stop point outside normal travel. Recheck both sides using the fixture and recheck normal loaded clearance and return to zero. Avoid overload or destructive tests of the actual load cell.

See [review images](PHASE_4_VIEWS.md) and [validation](PHASE_4_VALIDATION.md). Phase 5 owns the fixed NFC housing and may use the retained tag and clearance datums after owner approval.
