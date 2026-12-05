# Mechanical development instructions

- Work within `hardware/LiveSpool-V2/` on `mechanical/live-spool-v2` in the official `SLCMotor/filamenttracker-live-spool` repository. Preserve the existing software and repository settings. Leave the default branch unmerged until the owner approves.
- Work on Windows with FreeCAD. Leave Linux development and the Raspberry Pi outside the scope of mechanical changes.
- Preserve supplied reference files byte-for-byte. Keep third-party assets and derived mesh files, private hardware photos, raw measurements containing sensitive information, and local secrets outside Git. Review staged paths before committing.
- Maintain evidence classes for measured values, published specifications, calculations, estimates, design allowances and unverified geometry. Record discrepancies and measurement datums.
- Use editable FreeCAD geometry and distinguish keepouts from physical parts. Keep Phase 1 models limited to reference geometry. Advance only after owner approval of the phase review.
