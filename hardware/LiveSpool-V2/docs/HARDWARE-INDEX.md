# Live Spool V2 hardware reference index

The Windows workspace library is `LiveSpool-V2/references/`, next to the `filamenttracker-live-spool/` checkout. The 32 hardware references are filed by status below. Each filename is searchable as supplied. Source images and PDFs stay in the local library. [Local reference handling and existing design assets](REFERENCE_SOURCES.md)

**Current** identifies equipment in the owner's V2 build. **Alternative and optional** covers available configurations and comparison references. **General inventory** identifies stock with no confirmed use in the assembly. **Historical** identifies superseded hardware. A product image illustrates the item or family. Use the verified measurements of the installed hardware for fit, and record unresolved differences against the [measurement register](HARDWARE_MEASUREMENTS.md).

## Current

Local folder `Current/`.

| Component | Original filename | Reference type and specifications |
| --- | --- | --- |
| Raspberry Pi 5 8 GB | `Raspberry Pi 5.png` | Board photo for connector and header orientation. The installed 8 GB model and active cooler are identified by the project record. Installed display/Pi/cooler/NVMe stack measures 89 × 57.56 mm across the rigid rear assembly and 51 mm behind the glass. Cabled depth is 70 mm. The 75 mm allowance applies only at the ribbon and power zones. [Measured display stack](PHASE_3_DISPLAY.md#assembly-measurements-that-supersede-the-phase-2-draft) |
| ELECROW 7-inch capacitive touchscreen | `ELECROW 7 Inch Touchscreen Monitor for Raspberry Pi, 1024X600 IPS HD Capacitive Touch Screen Display.png` | Front and rear overview, 7-inch IPS, 1024 × 600. Use the numbered rear controls and connectors for identification, then verify the connector and cable on the fitted display. |
| ELECROW 7-inch capacitive touchscreen | `ELECROW 7 Inch Touchscreen Monitor - Specs.pdf` | Engineering drawing **LCM OUTLINE**, 2025-01-04. Front, rear and side views, connector key, mounting centers and ±0.20 mm general tolerance. Published outer size 164.90 × 102.00 mm, active area 154.21 × 85.92 mm, outer post pitch 154.90 × 92.00 mm and inner PCB-hole pitch 58.00 × 49.00 mm. Type-C is identified as power and HDMI as signal. Operating range −20 to +60 °C. [Drawing datums and installed measurements](PHASE_3_DISPLAY.md#dimensions-used-in-cad) |
| Geekworm X1001 top-mounted NVMe adapter | `Geekworm X1001 PCIe to M.2 HAT Key-M NVMe SSD PIP Board for Raspberry Pi 5.png` | Packing illustration. Geekworm X1001 supports M-key NVMe lengths 2230, 2242, 2260 and 2280. The reference kit illustrates a 30 mm PCIe FFC, M2.5 × 5 screws, M2.5 × 17 standoffs and an M2 × 4 SSD screw. Kit contents are reference evidence. Keep the X1001 and installed SSD supported in the owner's V2. [Geekworm X1001](https://wiki.geekworm.com/X1001) |
| Patriot P310 240 GB NVMe SSD | `Patriot P310 240GB SSD.png` | Product-family photo labeled PCIe Gen3 ×4, M.2 2280 (nominal 22 × 80 mm). Capacity comes from the installed hardware record. The pictured label uses placeholders for its part number. [Installed stack requirements](DESIGN_REQUIREMENTS.md) |
| Ultra-Small 40-pin screw-terminal GPIO breakout | `Ultra-Small RPi GPIO Terminal Block Breakout Board Module for Raspberry Pi.png` | Product photo of the compact dual green screw-terminal rows and labeled positions. The installed configuration routes the 40-pin ribbon to the remote breakout. |
| Ultra-Small 40-pin screw-terminal GPIO breakout | `Ultra-Small RPi GPIO Terminal Block Breakout Board Module for Raspberry Pi - Pin Layout.png` | Terminal map from physical header pins 1–40 to GPIO, power and ground. Check pin 1 and ribbon orientation on the installed carrier when servicing. |
| Ultra-Small 40-pin screw-terminal GPIO breakout | `Ultra-Small RPi GPIO Terminal Block Breakout Board Module for Raspberry Pi - Dimensions.png` | Vendor drawing. PCB 63.00 × 17.50 mm, 58.00 mm hole pitch, 51.80 mm terminal span, 10.00 mm standoffs and M2.5 × 6 mm screws. Installed measurements are approximately 26.33 mm assembled thickness and 29.27 mm wired width. Preserve the 70 × 35 × 35 mm installation reserve. [Phase 6 carrier](PHASE_6_SERVICE.md#gpio-and-adc-mounting) |
| UCTRONICS 40-pin ribbon cable | `UCTRONICS Male to Female GPIO Ribbon Cable 40pin 8inch Breadboard Jumper Wires for Connection Raspberry Pi.png` | Male-to-female 40-conductor cable, nominally 8 in (203.2 mm). Connector shells and natural fold affect installed clearance. |
| NAU7802 load-cell ADC | `Nau7802 24bit Module - Front.png` | Board front. Four terminal positions (E+, E−, A−, A+), four mounting holes, two side sockets and a separate pin header. Compare the installed terminal height, plugs and solder clearance against Phase 6. |
| NAU7802 load-cell ADC | `Nau7802 24bit Module - Back.png` | Rear silkscreen for a photographed board marked B. 24-bit ADC, I²C address 0x2A, 10–320 samples/s and gain ×1–×128 markings. The photo identifies its own revision and the installed board revision remains open. [ADC reference notes](HARDWARE_REFERENCE_STATUS.md) |
| Red PN532 NFC reader, V3 style | `HiLetgo PN532 NFC NXP RFID Module V3 Kit Near Field Communication Reader Module Kit I2C SPI HSU.png` | Product photo of the red loop-antenna board, switch and two mounting holes. I²C, SPI and HSU interfaces are advertised. The project measured approximately 41.00 × 42.70 mm, 8.65 mm with connector allowance and 15 mm for the wiring exit. [PN532 placement and fit](PHASE_5_NFC.md) |
| 5 kg aluminum bar load cell | `Digital Load Cell Weight Sensor - Dimensions.png` | Generic dimensioned illustration. 75 ±0.15 mm length, 12.7 × 12.7 mm section, four M4 callouts, nominal 10 mm end-pair pitch and 44 mm inner span. Installed bar was measured at 75.30 × 12.69 × 12.69 mm. [Installed load-cell measurements](PHASE_4_WEIGHING.md) |
| 5 kg aluminum bar load cell | `Digital Load Cell Weight Sensor - Specs.png` | Generic specification sheet. 5 kg rated capacity, 1.0 ±0.1 mV/V rated output and recommended 5 V excitation. The installed bar's exact SKU, permissible overload and displacement still need verification. [Phase 8 stop procedure](../manufacturing/phase8/PHYSICAL_VALIDATION.md#6-overload-stops) |
| AGVEE right-angle USB-C adapter | `AGVEE 90 Degree USB-C Male to USB-C Female Angled Adapter.png` | Vendor dimension image, nominal 0.9 × 0.8 × 0.2 in overall envelope (about 22.9 × 20.3 × 5.1 mm, rounded). The installed adapter and cable stack is covered by the measured 70 mm depth. [Installed routing](PHASE_6_SERVICE.md) |
| FurniMate rubber feet | `Rubber Feet for Electronics, Adhesive Rubber Feet.png` | Adhesive bumper dimension image. Nominal 0.81 × 0.81 × 0.30 in (20.57 × 20.57 × 7.62 mm before compression). Four installed feet have independent service-cover seats. |
| Existing display leads, power cable and assembly fasteners | No separate confirmed installed-part file in this intake | Preserve the verified cables and existing hardware. M4 service and load-frame hardware, M2.5 breakout hardware and measured blind display-post engagement are documented by joint. The HDMI cable photos below remain alternatives. [Assembly hardware and routing](../manufacturing/phase8/ASSEMBLY.md#existing-hardware-starting-points) |

## Alternative and optional

Local folder `Alternative and optional/`. The Live Spool software supports HX711 and NAU7802. This build uses NAU7802. A basic installation can use microSD storage. The owner's personal V2 retains the Geekworm X1001 and Patriot P310.

| Component or configuration | Original filename | Reference type and specifications |
| --- | --- | --- |
| Generic HX711 with a bar load cell | `Digital Load Cell Weight Sensor + HX711 ADC Module.png` | Product kit photo. Shows the bar, wire bundle, HX711 PCB and loose header. |
| Generic HX711 with a bar load cell | `Digital Load Cell Weight Sensor + HX711 ADC Module - Installation.png` | Arduino wiring and cantilever-mount example. Illustrates loading direction and clearance under the free end. Use the V2 measurement and mounting record for the actual bar. |
| Generic HX711 with a bridge sensor | `Digital Load Cell Weight Sensor + HX711 ADC Module - Misc.png` | HX711 circuit and bridge/pressure-sensor hookup example. Wiring belongs to the illustrated hardware. |
| Generic HX711 with a bar load cell | `Digital Load Cell Weight Sensor + HX711 ADC Module - Visual.png` | Photo of an example aluminum bar on a fixture and the legacy-style amplifier. |
| Generic HX711 amplifier | `HX711 ADC Module Weighing Sensor.png` | Front and rear board views and bridge wiring. Vendor illustration gives 33 × 20 mm for the pictured PCB. |
| Generic HX711 amplifier | `HX711 ADC Module Weighing Sensor - Specs.png` | IC pin-function table, including differential inputs, DOUT, PD_SCK and 10/80 samples/s rate select. Applies to the chip and illustrated circuit family. |
| SparkFun HX711 amplifier | `SparkFun Load Cell Amplifier - HX711 Read Load Cells to Measure Weight.png` | Front photo with ruler, four holes and labeled supply/data and load-cell connections. Scale image is approximate. |
| SparkFun HX711 amplifier | `SparkFun Load Cell Amplifier - HX711 Read Load Cells to Measure Weight - Backside.png` | Rear pin labels, B± inputs and RATE jumper. Silkscreen shows 2.7–5 V. Confirm any future board revision before using the drawing or wiring it. |
| Direct-mounted GPIO terminal block | `GPIO Direct to PI.png` | Illustration of the compact screw-terminal breakout directly on a Pi header. Future fit candidate for builds without the NVMe top hat. The current build routes the ribbon to the remote carrier. |
| DSLRKIT GPIO/PoE header extender | `DSLRKIT 8.5mm GPIO and PoE Pin Header Height Extender.png` | Kit photo shows the 8.5 mm variant and separate GPIO and PoE headers. Any future clearance depends on the fitted stack. |
| Duttek right-angle Micro HDMI adapter cable | `Duttek Right Angle HDMI to Micro HDMI Cable, Extreme Thin Micro HDMI to HDMI Adapter Cable for 1080P.png` | Vendor photo and 1080p listing. Compare the plug exit direction and shell fit on the intended ports. |
| Poyiccot Micro HDMI to HDMI cable | `Poyiccot Micro HDMI to HDMI Cable 1ft.png` | One-foot (304.8 mm nominal) cable illustration, right-angle Micro HDMI end. |
| Silkland right-angle USB-C adapter | `Silkland 40Gbps USB C 90 Degree Right Angle Adapter.png` | Product photo marked 40 Gb/s and 240 W. Electrical ratings are vendor claims. Physical equivalence to the installed AGVEE adapter is unverified. |
| MicroSD storage | No dedicated file in this intake | Basic Pi 5 storage configuration. See the [existing hardware guide](../../../docs/HARDWARE.md). |

## General inventory

Local folder `General inventory/`. Neither item has a confirmed installed joint in the current build.

| Item | Original filename | Reference type and specifications |
| --- | --- | --- |
| MCIGICM male pin headers | `MCIGICM 10pcs Male Header Pin 40 Pin Header Strip.png` | Assortment photo of single-row 40-pin strips. Installed stack height is unverified. |
| Mikniri self-tapping screw assortment | `Mikniri 750Pcs M1.7-M3 Small Self Tapping Screws.png` | Product chart for assorted M1.7, M2, M2.3, M2.6 and M3 self-tapping screws. Use the approved joint hardware for the display posts and other existing threads. |

## Historical

Local folder `Historical/`. Use superseded GPIO images for historical identification only.

| Component or view | Original filename | Reference type and status |
| --- | --- | --- |
| Large green FlashTree GPIO breakout | `whiteeeen Rpi GPIO Breakout Board for Raspberry pi.png` | The PCB is marked **FLASHTREE**. The supplied filename is preserved. This older board is superseded. |
| Previous installed GPIO configuration | Existing repository photos listed in the [reference status register](HARDWARE_REFERENCE_STATUS.md) | Any appearance of the large green FlashTree board is superseded. The current compact terminal block and the small green connector on the NAU7802 are separate components. |

## Measurement differences and open identifications

| Component | Difference and how to use the evidence |
| --- | --- |
| ELECROW display | Measured glass **165.10 × 102.25 mm** vs published **164.90 × 102.00 mm**, ±0.20 mm. Width is at the drawing's upper limit, and the reported height is 0.05 mm beyond it. Use measured **155 × 92 mm** post pitch, **1.62 mm** glass and **13.25 mm** glass-to-post-face depth. The drawing's **15.15 mm** depth is the full module profile at other locations. [Datums and tolerances](PHASE_3_DISPLAY.md#dimensions-used-in-cad) |
| Ultra-Small GPIO breakout | The side view calls out **21.60 mm** and **27.60 mm** across different features, with the longer callout including a 6 mm screw extension. For the installed assembly use **26.33 mm** assembled, **29.27 mm** wired and the existing 70 × 35 × 35 mm reserve. |
| 5 kg load cell | Measured **75.30 mm** vs the generic drawing's **75 ±0.15 mm**, a 0.15 mm excess above that drawing's upper limit. The generic **44 mm** inner span differs from **45.30 mm** inferred from the reported installed length, 5 mm offsets and 10 mm pitches. Confirm mounting faces, hole depth and travel on the installed bar. |
| Red PN532 | The vendor-family manual lists **42.70 × 40.40 × 4.00 mm**. The physical PCB is approximately **41.00 × 42.70 mm**, with a different connector-inclusive thickness datum. Reported 25 × 25 mm offsets imply a **35.36 mm** diagonal vs an approximate **37 mm** physical diagonal. Check both axes on the installed board. [PN532 source](REFERENCE_SOURCES.md) |
| NAU7802 | The intake photo shows a B marking and four positions. The local candidate STEP bounds are **25.40 × 22.86 × 4.53 mm** for Rev B and **25.40 × 22.86 × 12.00 mm** for Rev C. The early project envelope is **25.30 × 23.00 × 4.50 mm**. Verify the installed PCB revision, the terminal height and the axes of the existing 52.30 and 25.94 mm wired measurements. [Reference status](HARDWARE_REFERENCE_STATUS.md) |
| Patriot P310 and alternative plugs | The SSD product image carries a placeholder SKU. The installed record is the source for the 240 GB identification. The fitted HDMI lead model and clearance for substitute plugs remain unverified. |

## Duplicate and related files

- `7inch-D_Size.pdf` in the workspace library was the old name of `Current/ELECROW 7 Inch Touchscreen Monitor - Specs.pdf`. The two 473,657-byte files matched byte for byte. SHA-256 `919aaea964e2fcb347a7eb6e42b4a872c00c66fef54adca1b76de5d6fd631062`. The library uses the descriptive filename. The earlier local vendor-folder staging copy remains available to the Phase 3 validation script.
- The 31 PNGs have distinct file hashes and decoded pixel content. The front/back views, dimensions, pin layouts, product photos and wiring illustrations in the same component group provide different evidence.
- The earlier T-Scale 3MF and six STLs are maintained separately in their existing local locations. [T-Scale sources and usage terms](REFERENCE_SOURCES.md#local-review-files)


## Mechanical reference meshes used for Phase 8 integration

| Local reference | Actual extracted geometry and project use |
| --- | --- |
| Original 7-inch T-Scale and six corresponding original STLs | Body 197.00 × 203.60 × 113.60 mm, 35° receiver. The base has a 3 mm plate and an integrated 22 mm-high fixed support with two Ø5.20 mm passages at 15 mm pitch. Use its architecture. The V2 load cell keeps its own measured 10 mm M4 pitch. [Reference-geometry report](REFERENCE_GEOMETRY.md) |
| `LiveSpool-V1/LiveSpool_3mf.3mf` and `LiveSpool_stl.stl` | Owner's working geometry. The 3MF's native `display_holder` sections show four Ø2.50 mm bores at 154.90 × 92.00 mm through 5.00 mm nominal tab stock. The opening is 164.90 × 103.00 mm on a representative seat section. The bore midpoint is 0.50 mm below that opening center. The `display_cover` face aperture is 154.68 × 87.02 mm and its outer bounds are 174.68 × 112.02 mm in face axes. The V2 bezel adapts these dimensions to the V2 USB passage and fascia. |
| `LiveSpool-V1/assembly.png` and `print_plates.png` | Local assembly and plate views. These files were present as PNGs. The owner described the views as WebP. Original local filenames were retained. |
| `4538 NAU7802 Rev B.step` and `4538 NAU7802 Rev C.step` | Both local solid references show a 25.40 × 22.86 mm PCB with four Ø2.50 mm holes, each axis 2.54 mm in from the nearest edges. The resulting pitch is 20.32 × 17.78 mm. The physical terminal and wired envelope still require a dry fit. |

The supplied assets and extracted geometry remain local. Integration uses native FreeCAD features based on the verified datums. [Phase 8 integration notes](../manufacturing/phase8/INTEGRATED_FIT.md)
