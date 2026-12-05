# Phase 2 validation record

| Check | Result |
|---|---|
| Existing checkpoint | The starting branch was `mechanical/live-spool-v2` at approved commit `d9843025a27dd3128212bb5e00ccb9afc1046d88`. The Phase 1 hardware and local reference documents retained their original SHA-256 values. All seven inputs again matched the pre-copy records. |
| FreeCAD | Both packaging documents reopened in FreeCAD 1.1.3. Shape colors, transparency and visibility groups survived reopening. Editing the 1.50 mm rear air-gap parameter to 2.00 moved the model and produced a 2.00 mm BRep gap. The validation edit was reverted in memory. |
| Geometry | 73 study features had valid BRep solids. The named physical matrix checked 153 pairs. No solid interpenetrations were found in that matrix. Separate independent spool checks established the nominal contacts and gaps. No physical fit or thermal tests were performed. |
| Clearance | 68 pairwise checks captured gaps, intended contacts, floor/tool and provisional cable conflicts. Five package trials checked the original, shorter and contingency envelopes. Display and Pi removal sampled 20 positions over 38 mm of screen-normal travel. See [machine-readable results](../validation/packaging-results.json). |
| Local reference registration | Six meshes reopened with matching dimensions. Phase 1 screw-datum translations were checked for the normalized shell and base. Base Z seating remains provisional. The published assembly excludes the reference meshes, and the original comparison image is local. |
| Visual review | Six straight orthographic views, two isometrics, a transparent view, three dimensioned sections, wiring, an outline comparison, a clean presentation and a measurement image were inspected. |
| Source audit | Changes were confined to the mechanical project. The Phase 1 FCStd and sources were preserved. No private photos, credentials or restricted mesh copies were staged. |

## Re-run

Run in PowerShell from the mechanical project. The workstation copy of the six STL files is needed to regenerate the local CAD overlay and comparison image. The committed Phase 2 FCStd can be opened on its own, and the validation script runs against it without the local overlay.

```powershell
$freecadBin = 'C:\Program Files\FreeCAD 1.1\bin'
$phaseMacro = (Resolve-Path 'scripts/review_packaging.FCMacro').Path
$preferences = Join-Path (Resolve-Path 'validation').Path 'freecad-phase2.cfg'
$editor = Start-Process "$freecadBin\freecad.exe" -ArgumentList @(
    '--safe-mode', '-u', ('"' + $preferences + '"'), ('"' + $phaseMacro + '"')
) -PassThru
$editor.WaitForExit()
Get-Content validation/packaging-gui.local.txt
& "$freecadBin\python.exe" scripts/section_packaging.py
& "$freecadBin\python.exe" scripts/validate_packaging.py
& "$freecadBin\python.exe" scripts/validate_phase1.py --original-references '..\..\..\references'
```
