# 7-inch T-Scale reference geometry

Dimensions are millimeters. Bounds come from the binary STL vertices and were independently checked against the transformed 3MF vertices and facet counts. Bounding dimensions describe extrema of the supplied geometry.

## Component inventory

| Source filename | Source-oriented bounds, X × Y × Z | Triangles |
|---|---:|---:|
| `Spoolman T-Scale-7.3mf` | Millimeter package with six build items over three print plates | See component rows |
| `obj_1_Original Spoolman Scale Spool Tray.stl` | 107.81 × 121.19 × 83.80 print-oriented; **83.80 × 138.18 × 34.00** in native 3MF axes | 25,026 |
| `obj_2_Original Spoolman Scale NFC  Reader Cover.stl` | 40.15 × 42.16 × 66.45 print-axis bounds including an XY rotation | 1,544 |
| `obj_3_Waveshare ESP32-S3 Touch 7 Display Retainer Bar.stl` | **192.60 × 12.00 × 4.00** | 15,116 |
| `obj_4_Waveshare ESP32-S3 Touch 7 Display Retainer Bar.stl` | **192.60 × 12.00 × 4.00** | 15,116 |
| `obj_5_7inch T-Scale Body v1.stl` | **197.00 × 203.60 × 113.60** | 1,275,086 |
| `obj_6_7inch Spoolman T-Scale Base v1.stl` | **192.40 × 184.15 × 22.00** including mounting boss | 213,824 |

## Orientation and registration

The 3MF uses per-component, build item and Bambu arrangement transforms. The script applies them independently and compares the transformed build bounds against the STLs to within 0.001 mm. The tray rotates into its side-print orientation and the bars share a native mesh. The Bambu arrangement also places several items away from the body and gives the body and base individually zero minimum Z. Those positions overlap or separate unrelated features and cannot be added as an installed stack.

For local review, the mesh base was shifted −413.50 in X and +5.98 in Y relative to STL print positions, registering all nine matched counterbore centers to within section sampling precision. The reference FreeCAD view uses +3.00 in Z as a visualization assumption. The compatibility screen evaluates both zero and +3.00 in Z pending measurement of seating depth. No combined assembled outer envelope is claimed.

## Observed geometry

| Feature | Section or observation |
|---|---|
| Display inclination and pocket | **35.00° above horizontal**, measured from the area-weighted upward-facing planar receiver. Central cuts give **193 × 111** at the shallow pocket and **189 × 102** at the deeper throat that includes a center setback. Corners and multiple local receiver tabs reduce the opening. These are centerline spans, so a rectangular part needs its own corner and thickness check. |
| Retention | Two bars each have two Ø3.40 holes at **126.20** pitch. The body has interrupted tabs and a recessed seat. The bar pitch differs from the ELECROW 155 mm horizontal post pitch. |
| Lower cavity and walls | At the near-bottom reference cut, inner front side walls span **193.00** laterally between X ≈51 and 244. The rear side walls span **140.64** between X ≈77.18 and 217.82. The rear bay between the divider and rear wall spans **86.20** in Y on a representative upper cut. Walls are approximately **2.00** per side in the wide front and **4.00** per side at the narrowed rear. At the rear, outer and inner constant-Y planes imply about **2.75** locally. The base plate is predominantly **3.00** thick. Bosses, tabs and cable reliefs reduce clear volume. |
| Base fasteners and vent evidence | Nine body bosses sample at Ø2.20, with matching Ø5.50 recessed base counterbores. In body STL axes the centers are X=57.5 and 237.5 at Y=80.8 and 154.8, X=82.2 and 212.8 at Y=169.8 and 253.8, plus X=152.5/Y=254.3. Six Ø8 recesses at the underside disappear before the top plate and are not an airflow path. The visible body includes rear cutouts and an open reader mount. Dedicated bottom ventilation for V2 needs separate design. |
| Load cell | The raised base support reaches 22.00 above the print base plane. Its two Ø5.20 through features at **15.00** pitch open to Ø8.80 pockets below. This interface differs from the measured **10.00** M4 pattern. Smaller bosses elsewhere are available as reference for how the original retained electronics, with no match assumed to the Live Spool boards. |
| Cradle | Native X is the **83.80** spool-axis outer depth. The end lips are separated by about **79.80** based on 2 mm end sections. Native cross-cradle bounds are **138.18** wide × **34.00** high. A fit to the center section's two seating arcs gives approximate radius **103**. The center relief and underside geometry are visible in the section view. |
| NFC cover and tower | One rear-center tower, about **44.80** across in a representative horizontal cut. The loose cover has a rotated straight section roughly **47.9 × 12.2** externally, with roughly **45.1 × 10.3** internal section bounds near print Z=9.3. The shell includes a local step and wire relief. The 66.45 total height spans the cover and skirt and is not the usable PCB cavity. |
| Surface quality | FreeCAD reports all six meshes as solid without detected non-manifold edges. The raw STL triangles include 51 zero-area facets in the body and 243 in the base. Bounds and sampled sections remain usable for reference. No source mesh was repaired or overwritten. |

See [local review locations](REFERENCE_SOURCES.md#local-review-files) and [component compatibility](COMPATIBILITY.md).
