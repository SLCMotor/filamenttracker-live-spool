# Phase 8 plate inventory

Use the [full-size Revision 5 X2D plate](NFC_FULL_REV5.md) for the heat-set housing and unchanged slide. This inventory preserves the original Phase 8 plate and slice record.

Each stem has one print-oriented STL and one editable Bambu Studio 3MF in the indicated local stage folder.
Time and mass are offline Bambu Studio estimates for one plate with its baseline supports and brim. Use the supplied 3MF to start the plate.

Black uses the stock **Bambu PETG Matte** profile. Green uses **Bambu PETG Basic**. Confirm the profile against each physical spool.

## 1. NFC rail and detent fit

Local folder `prototypes/phase8/01-nfc-fit/`

| File stem · quantity 1 | Plate orientation | Layer / walls / infill | Brim | Baseline support and preview | Est. time / mass |
| --- | --- | --- | ---: | --- | ---: |
| `01-01-nfc-fixed-rail-coupon-black` | Flat rear face down | 0.16 mm / 4 / 25% | 5 mm | Off. Start with the rail channels empty. If the lip sags, try targeted removable support from below and record the change. | 25 min / 6.30 g |
| `01-02-nfc-sliding-detent-coupon-green` | Green scan face down | 0.16 mm / 4 / 95% | 5 mm | Off. Leave the flexure slit and detent unfilled. Check the tongue entry for droop. | 6 min / 1.66 g |

## 2. Touchscreen and fasteners

Local folder `prototypes/phase8/02-display-fit/`

| File stem · quantity 1 | Plate orientation | Layer / walls / infill | Brim | Baseline support and preview | Est. time / mass |
| --- | --- | --- | ---: | --- | ---: |
| `02-01-display-lower-left-case-coupon-black` | Original case bottom down, operator-left corner | 0.20 mm / 5 / 25% | 6 mm | Auto tree. Local ledge and shallow apertures. Check that supports detach without damaging the seat, pilot, or glass entry. | 55 min / 12.84 g |
| `02-02-display-bridge-LD-black` | Broad bridge face down | 0.16 mm / 4 / 50% | 4 mm | Off. None planned. Reuse the passing LD bridge for the final station. | 7 min / 1.13 g |

## 3. Complete NFC module

Local folder `prototypes/phase8/03-nfc-module/`

| File stem · quantity 1 | Plate orientation | Layer / walls / infill | Brim | Baseline support and preview | Est. time / mass |
| --- | --- | --- | ---: | --- | ---: |
| `03-01-fixed-nfc-housing-black` | Flat rear face down, cavity up | 0.16 mm / 4 / 25% | 5 mm | Off. Inspect the roof, rail lips, and harness recess. Add local interface only where the preview needs it. Keep the rails clean. | 52 min / 19.08 g |
| `03-02-nfc-sliding-cover-green` | Scan face down, detent in plate plane | 0.16 mm / 4 / 95% | 5 mm | Off. None planned. Keep support out of the symbol, scan wall, tongue and relief slit. | 12 min / 4.37 g |

## 4. Load-cell frame and cradle

Local folder `prototypes/phase8/04-weighing/`

| File stem · quantity 1 | Plate orientation | Layer / walls / infill | Brim | Baseline support and preview | Est. time / mass |
| --- | --- | --- | ---: | --- | ---: |
| `04-01-load-cell-stationary-frame-black` | Stationary frame underside down | 0.20 mm / 6 / 40% | 8 mm | Auto tree. Inspect horizontal clamp pockets and underside ledges. Clear adjuster nut flats, threads and the bar seat. | 159 min / 61.38 g |
| `04-02-universal-spool-cradle-green` | Cradle underside down, spool seating faces up | 0.20 mm / 5 / 30% | 6 mm | Auto tree. Inspect strike-pad undersides and side returns. Keep support scars off the V faces and contact datums. | 275 min / 78.34 g |

## 5. Main enclosure

Local folder `prototypes/phase8/05-main-enclosure/`

| File stem · quantity 1 | Plate orientation | Layer / walls / infill | Brim | Baseline support and preview | Est. time / mass |
| --- | --- | --- | ---: | --- | ---: |
| `05-01-main-enclosure-black` | Service opening down in the original station XY | 0.20 mm / 5 / 20% | 10 mm | Auto tree. Preview display-opening roof, bridge ledges, nut pockets and rear power aperture. Reduce auto supports to accessible internal locations and protect the visible fascia. | 622 min / 264.91 g |

## 6. Service cover and electronics

Local folder `prototypes/phase8/06-service-and-electronics/`

| File stem · quantity 1 | Plate orientation | Layer / walls / infill | Brim | Baseline support and preview | Est. time / mass |
| --- | --- | --- | ---: | --- | ---: |
| `06-01-bottom-service-cover-black` | Desk-side face down | 0.20 mm / 5 / 25% | 10 mm | Off. Inspect socket counterbores and foot-seat recesses. Add local support only where bridges require it, clear of vents and the mating seam. | 210 min / 127.93 g |
| `06-02-gpio-carrier-black` | Standoff contact face down | 0.16 mm / 4 / 40% | 5 mm | Off. Inspect end rebates. Keep the M2.5 and M4 holes clear. | 16 min / 3.84 g |
| `06-03-nau7802-cassette-black` | Edge rail lips down | 0.16 mm / 4 / 35% | 5 mm | Off. Only the backbone span if needed. Keep support out of the PCB tracks and solder clearance. | 13 min / 2.28 g |
| `06-04-nau7802-latch-black` | Flat latch base down | 0.16 mm / 4 / 95% | 4 mm | Off. Inspect hook toe. Keep the service screw bore and bearing face clear. | 3 min / 0.22 g |
| `06-05-power-upper-jaw-black` | Outer surface down, grip channel up | 0.16 mm / 4 / 50% | 4 mm | Off. None planned. Keep the curved grip and screw bores smooth. | 10 min / 0.99 g |
| `06-06-power-lower-jaw-black` | Lower flat face down, grip channel up | 0.16 mm / 4 / 50% | 4 mm | Off. None planned. Keep the curved grip and screw bores smooth. | 5 min / 0.53 g |
| `06-07-rear-power-port-liner-black` | Exterior mouth down | 0.16 mm / 4 / 95% | 4 mm | Off. Inspect the flange transition and liner wall. Preserve the rounded bore. | 7 min / 0.52 g |
| `06-08-display-bridge-LU-black` | Broad bridge face down | 0.16 mm / 4 / 50% | 4 mm | Off. None planned. Preserve the operator-left upper orientation. | 7 min / 1.13 g |
| `06-09-display-bridge-RD-black` | Broad bridge face down | 0.16 mm / 4 / 50% | 4 mm | Off. None planned. Preserve the operator-right lower orientation. | 7 min / 1.13 g |
| `06-10-display-bridge-RU-black` | Broad bridge face down | 0.16 mm / 4 / 50% | 4 mm | Off. None planned. Preserve the operator-right upper orientation. | 7 min / 1.13 g |

The passing operator-left lower bridge from stage 02 is the fourth production bridge. Label it LD away from its contacts.
Use the full [settings and sequence guide](README.md) before opening the next stage.
