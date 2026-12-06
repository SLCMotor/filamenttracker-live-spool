# Design requirements

| Interface | Requirement |
|---|---|
| Display | Retain the 1024 × 600 ELECROW display with Pi 5 8 GB, active cooler, Geekworm X1001 NVMe top hat and Patriot P310 240 GB M.2 2280 SSD behind it in the owner's V2. Remove the old trim for the new fit. Use the existing four posts, provide service removal and conceal fasteners. The front glass must carry no clamping load. |
| Cables and cooling | Retain HDMI and USB touchscreen connections, the 40-pin ribbon, the 90° USB-C adapter and existing Pi power supply. Provide natural bends, rear-facing cable exit and strain relief. Preserve fan inlet/exhaust area and airflow past SSD. Use bottom ventilation and the existing active cooler. |
| Bottom cover | Removable cover with recessed M4 heads and four independent pads for existing FurniMate rubber feet. Keep feet clear of service screws and allow access with the cover removed. |
| Scale | Reuse the 5 kg bar and M4 hardware. Isolate fixed and moving ends, protect wiring, leave flexure clear and provide a validation-dependent overload stop. Support 1 kg and 250 g spools on the weighing platform without enclosure contact. |
| NFC | Reuse the PN532 behind the spool with downward wiring, a removable mount, antenna clearance from metal, and read/write validation. Prioritize the Bambu tag datum. |
| Electronics | Reuse the NAU7802 and the GPIO screw-terminal breakout. Use removable mounts, accessible terminals and restrained wiring that clears the cooling fan and load cell flexure. Retain M2.5/M4 hardware where appropriate. |
| Printing | PETG, initial 3 mm walls with reinforcement as needed, separate printable bodies and limited support use. Prefer a single-piece main shell where build volume permits. Plan coupons and assembly/service tests before a full print. |
| Appearance | Matte black shell and hidden hardware with Bambu green cradle and NFC cover. Use consistent radii and seams, a nearly flush screen, concealed vents and a rear cable exit. Reserve an optional area for the owner's approved Live Spool logo. |

See [hardware evidence](HARDWARE_MEASUREMENTS.md) for sizing and the [approved decisions](DESIGN_DECISIONS.md) for provisional design values.
