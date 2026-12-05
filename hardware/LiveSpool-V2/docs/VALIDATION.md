# Phase 1 validation record

Validated on the Windows mechanical workstation with Git 2.56.0.windows.1 and FreeCAD 1.1.3 (build `145529fe`). FreeCAD's bundled Python 3.11 loaded App, Part, Mesh and Spreadsheet without additional packages. It also supplied NumPy, SciPy and Matplotlib for local section analysis. The FreeCAD editor macro sets view properties and captures review views.

| Check | Result |
|---|---|
| Source integrity | All seven supplied files match the [pre-copy SHA-256 record](../validation/reference-sha256.json) in both the original workspace and the clone's local mechanical folder. |
| T-Scale geometry | Six FreeCAD meshes imported and reopened with exact matching triangle counts. The STL bounds match the transformed 3MF build bounds to 0.001 mm. FreeCAD found no non-manifold edges. Raw zero-area facets are recorded in the geometry report. The display seat measures 35.00°. |
| Hardware GUI | The FCStd opened in the editor with its spreadsheet, grouped shapes and saved colors and translucency. The local reference FCStd opened with all six meshes. The hardware and local review screenshot sets were inspected. |
| Hardware regeneration | 45 modeled physical, clearance and verification solids each validated as one BRep solid. A temporary change to the display width moved the USB envelope and recalculated the total width. Reverting in memory restored the reported dimensions. |
| Measurement cross-check | Envelope dimensions, display posts, four load-cell holes, independent NAU7802 wire extents, PN532 pattern discrepancy, GPIO keepout, spool orientation and four feet were checked. Datums and cable routes with missing physical measurements are documented in the register. |
| Candidate manufacturer parts | Both official Adafruit STEP files were read as valid shapes. Bounds measured 25.40 × 22.86 × 4.53 for Rev B and 25.40 × 22.86 × 12.00 for Rev C. Both candidates and the accompanying MIT notice remain local. |
| Repository and licensing | Authenticated GitHub permissions were verified for SLCMotor on the official repository. The Phase 1 change set is confined to `hardware/LiveSpool-V2/`. Restricted references, derivative mesh views, private photos, local data and credentials are excluded. No software changes or deployments were made. |

Physical fit, thermal performance, cradle stability, accuracy and NFC reliability remain scheduled for later phases.

## Re-run

Run from the mechanical project directory in PowerShell.

```powershell
$freecadBin = 'C:\Program Files\FreeCAD 1.1\bin'
& "$freecadBin\python.exe" scripts/inspect_reference.py
$phaseMacro = (Resolve-Path 'scripts/review_in_freecad.FCMacro').Path
$phasePrefs = Join-Path (Resolve-Path 'validation').Path 'freecad-user.cfg'
$phaseGui = Start-Process "$freecadBin\freecad.exe" -ArgumentList @(
    '--safe-mode', '-u', ('"' + $phasePrefs + '"'), ('"' + $phaseMacro + '"')
) -PassThru
$phaseGui.WaitForExit()
Get-Content validation/freecad-gui.local.txt
& "$freecadBin\python.exe" scripts/validate_phase1.py --original-references '..\..\..\references'
```

Mesh analysis requires the seven reference inputs, and the editor macro saves updated review files. With a Git-only checkout, run `scripts/validate_phase1.py` without the optional argument to check the tracked hardware document. Full source validation also checks the two manufacturer STEP files.
