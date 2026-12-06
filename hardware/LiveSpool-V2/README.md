# Live Spool V2

Mechanical development for the Raspberry Pi 5 Live Spool weighing and NFC station. Phase 1 established the hardware reference and measurement baseline. Phase 2 arranged the hardware. Phase 3 develops the enclosure and removable display mount within the same 197 × 203.60 × 113.60 mm stationary envelope at 35°.

## Phase 8 prototype manufacturing

- Print the [revised NFC gravity-slide coupon plate](manufacturing/phase8/NFC_GRAVITY_REVISION.md) next. Use the [print sequence and X2D presets](manufacturing/phase8/README.md) and [original plate inventory](manufacturing/phase8/PRINT_INVENTORY.md).
- Follow the [assembly instructions](manufacturing/phase8/ASSEMBLY.md) and [physical validation checklist](manufacturing/phase8/PHYSICAL_VALIDATION.md). Use the [bench worksheet](manufacturing/phase8/TEST_RECORD.md) to record results. Prototype printing and physical validation are pending.

## Phase 7 review

- [Exterior refinements and print guidance](docs/PHASE_7_EXTERIOR.md) · [10 review figures](docs/PHASE_7_VIEWS.md) · [validation and local exports](docs/PHASE_7_VALIDATION.md).
- [Editable Phase 7 FreeCAD assembly](cad/assemblies/Live%20Spool%20V2%20-%20Phase%207%20Exterior.FCStd).

## Phase 6 review

- [Electronics and service cover design](docs/PHASE_6_SERVICE.md) · [16 review images](docs/PHASE_6_VIEWS.md) · [validation and local export index](docs/PHASE_6_VALIDATION.md).
- [Editable Phase 6 assembly](cad/assemblies/Live%20Spool%20V2%20-%20Phase%206%20Service.FCStd) · [current and superseded hardware references](docs/HARDWARE_REFERENCE_STATUS.md).

## Phase 5 review

- [Enclosed PN532 housing](docs/PHASE_5_NFC.md) · [18 visual review figures](docs/PHASE_5_VIEWS.md) · [validation and prototype exports](docs/PHASE_5_VALIDATION.md).
- [Editable NFC assembly](cad/assemblies/Live%20Spool%20V2%20-%20Phase%205%20NFC.FCStd) with the fixed black housing, green sliding cover, PN532 reference, cable path and rail coupons.

## Phase 4 review

- [Load-cell mount, cradle and overload study](docs/PHASE_4_WEIGHING.md) · [15 visual review figures](docs/PHASE_4_VIEWS.md) · [validation](docs/PHASE_4_VALIDATION.md).
- [Editable weighing assembly](cad/assemblies/Live%20Spool%20V2%20-%20Phase%204%20Weighing.FCStd). Use the inherited Layout spreadsheet for contact profile, frame datums and the backed-off stop example. Phase 4 uses the X2D only.

## Phase 3 review

- [Enclosure design](docs/PHASE_3_ENCLOSURE.md), [ELECROW drawing review](docs/PHASE_3_DISPLAY.md), [review views](docs/PHASE_3_VIEWS.md) and [validation](docs/PHASE_3_VALIDATION.md).
- [Editable enclosure assembly](cad/assemblies/Live%20Spool%20V2%20-%20Phase%203%20Enclosure.FCStd) and [updated hardware fit](cad/assemblies/Live%20Spool%20V2%20-%20Phase%203%20Hardware%20Fit.FCStd).

## Phase 2 review

- [Preliminary packaging and clearance study](docs/PHASE_2_PACKAGING.md), [review views](docs/PHASE_2_VIEWS.md) and [validation](docs/PHASE_2_VALIDATION.md).
- [Editable packaging assembly](cad/assemblies/Live%20Spool%20V2%20-%20Packaging%20Study.FCStd). Change the **Layout dimensions and datums** spreadsheet to study component positions. The Windows-only assembly with original T-Scale meshes remains in the ignored reference folder.

## Phase 1 reference and project documents

- [Hardware reference index](docs/HARDWARE-INDEX.md) lists the 32 local hardware files, their classifications and differences from installed measurements.
- [Hardware reference FreeCAD document](cad/hardware/Live%20Spool%20V2%20Hardware.FCStd), [hardware overview](cad/hardware/Hardware%20isometric.png) and [display and service volumes](cad/hardware/Display%20service%20volumes.png).
- [T-Scale geometry and component inventory](docs/REFERENCE_GEOMETRY.md), [preliminary compatibility](docs/COMPATIBILITY.md) and [validation record](docs/VALIDATION.md).
- [Measurement register](docs/HARDWARE_MEASUREMENTS.md) and [FreeCAD parameter source](hardware/measurements/parameters.psv).
- [Project scope](docs/PROJECT_SCOPE.md), [design requirements](docs/DESIGN_REQUIREMENTS.md), [approved decisions](docs/DESIGN_DECISIONS.md), [open issues](docs/OPEN_ISSUES.md) and [roadmap](docs/DEVELOPMENT_ROADMAP.md).

The Windows working copy is on branch `mechanical/live-spool-v2` in [SLCMotor/filamenttracker-live-spool](https://github.com/SLCMotor/filamenttracker-live-spool). Within that working copy the project is under `hardware/LiveSpool-V2/`. The parent workspace holds the local hardware library. The original T-Scale 3MF and six STLs also have checksum-verified copies in the ignored project references folder. [Reference sources and local file locations](docs/REFERENCE_SOURCES.md)

## Editing the hardware model

Open the FCStd in FreeCAD 1.1.3. Edit the **Value** column of the **Parameters and measurement evidence** spreadsheet and recompute. Keep the associated evidence class in view when changing dimensions. The model is built from native FreeCAD primitives and Boolean cuts. The schematic display is rear-side up, with +X to the right when viewed from the rear and +Z normal to the glass toward the Pi. The spool axes run along Y, corresponding to front-to-rear in the station. Light gray and board colors represent physical outlines, amber indicates unverified geometry, blue indicates wiring reservations, cyan indicates airflow, and violet indicates tool access or free flexure.

For a durable parameter change, update the source register as well as the document or rebuild the document from the register. See [validation commands](docs/VALIDATION.md) for the FreeCAD macro and local mesh inspection.
