# Reference sources and licensing

| Source | Evidence and handling |
|---|---|
| [7-inch T-Scale on MakerWorld, model 3429397](https://makerworld.com/en/models/3429397-7-spoolman-t-scale-waveshare-esp32-s3-touch-7) and [Waveshare-Spoolman-Scale upstream README](https://github.com/wolfrage76/Waveshare-Spoolman-Scale#license) | The supplied 3MF metadata lists Wofl and MakerWorld Exclusive License. Upstream distinguishes GPL-3.0-or-later repository contents from the enclosure under MakerWorld Standard Digital File License – Community Use. The model listing could not be independently opened. Treat the 3MF, supplied STLs, copied mesh geometry and corresponding rendered or sectioned views as local-only. |
| [Original SpoolmanScale, model 2713675](https://makerworld.com/en/models/2713675-spoolmanscale), [3.5-inch T-Scale, model 3302257](https://makerworld.com/en/models/3302257-3-5-spoolman-t-scale-wt32-sc01-plus) | Secondary links also appear in the supplied 3MF. Publisher pages could not be opened for model-specific licensing. No separate local files were supplied for these two listings beyond the parts bundled in the primary reference. |
| [SpoolBuddy Raspberry Pi 5, model 3696495](https://makerworld.com/en/models/3696495-spoolbuddy-for-raspberry-pi-5-and-touch-display-2) and [existing repository attribution](../../ATTRIBUTION.md) | Page-specific terms for model 3696495 could not be independently verified. The repo attributes its legacy hardware to a different listing, model 2296982, and documents CC BY 4.0 for the existing derivative geometries in `hardware/printable/`. That attribution does not establish licensing for model 3696495. |
| [Adafruit 4538 downloads and revisions](https://learn.adafruit.com/adafruit-nau7802-24-bit-adc-stemma-qt-qwiic/downloads), [official CAD](https://github.com/adafruit/Adafruit_CAD_Parts/tree/main/4538%20NAU7802), [MIT license](https://github.com/adafruit/Adafruit_CAD_Parts/blob/main/LICENSE) | Official Rev B and C STEP files and their MIT notice were downloaded into the ignored `hardware/vendor-models/` folder. Both open in FreeCAD. Adafruit documents a 4-to-6 position terminal change and the [existing repo photo](../../../docs/images/nau7802.jpg) shows a four-position terminal. The published-size envelope is used in shared CAD until the installed board identity and geometry are confirmed. |
| [Elechouse PN532 V3 manual](https://www.elechouse.com/elechouse/images/product/PN532_module_V3/PN532_%20Manual_V3.pdf) | Manufacturer gives 42.7 × 40.4 × 4 mm. It gives no dimensioned mounting drawing to resolve the measured diagonal. No vendor CAD is embedded. |
| [Live Spool official repository](https://github.com/SLCMotor/filamenttracker-live-spool) | The software documentation and legacy hardware attribution have independent scopes. No software or firmware was imported from the design-reference projects. |

See [hardware reference status](HARDWARE_REFERENCE_STATUS.md) for current photographs and superseded GPIO and HX711 images.

## Local review files

- `references/` contains the 3MF and six STLs with the [original and copied file hashes](../validation/reference-sha256.json).
- `cad/reference/T-Scale Original - LOCAL.FCStd` contains all six meshes. The tree opens with the shell and base visible in preliminary registration. Show the other parts individually in the tree for inspection in their source print positions.
- `cad/reference/T-Scale sections.png` and `T-Scale hardware interfaces.png` contain dimensioned section views. `T-Scale body.png` and `T-Scale base.png` are the FreeCAD screenshots. `mesh-results.json` records the parsed transforms, bounds and section calculations.
- `hardware/vendor-models/` contains the official Adafruit candidate models and the upstream license. `hardware/photos/` is reserved for private hardware measurements and photos.

Git carries only the original Live Spool V2 parametric model, screenshots of that model, the reports and supporting scripts. The local reference sources and reference views must be supplied separately from the checkout for local verification.
