"""Prepare print-oriented STLs and editable, offline-checked X2D projects."""
import argparse
import json
import subprocess
from hashlib import file_digest
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "manufacturing/phase8"
OUT = ROOT / "prototypes/phase8"
STOCK = Path("C:/Program Files/Bambu Studio/resources/profiles/BBL")
STUDIO = STOCK.parents[2] / "bambu-studio.exe"
PLAN = json.loads((RECORD / "print-plan.json").read_text(encoding="utf-8-sig"))
MESH_RESULTS = OUT / ".studio-work/mesh-geometry.json"
MANIFEST = RECORD / "verified-package.json"
TOL = .075


def sha(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def source_check():
    source = ROOT / "cad/assemblies" / PLAN["assembly_name"]
    if sha(source) != PLAN["assembly_sha256"]:
        raise RuntimeError("The approved Phase 7 CAD checksum does not match.")
    return source


def inherited(folder, name):
    """Flatten the installed presets for Bambu Studio's command-line API."""
    config, visited = {}, set()
    while name:
        if name in visited:
            raise ValueError(f"Preset inheritance cycle: {name}")
        visited.add(name)
        current = json.loads((STOCK / folder / f"{name}.json").read_text(encoding="utf-8-sig"))
        for key, value in current.items():
            if key != "inherits":
                config.setdefault(key, value)
        name = current.get("inherits")
    return config


def bounds(points):
    axes = list(zip(*points))
    return [*[min(v) for v in axes], *[max(v) for v in axes]]


def bed_extents(machine):
    areas = [bounds([tuple(float(k) for k in p.split("x")) for p in raw.split(",")])
             for raw in machine["extruder_printable_area"][:2]]
    if areas != [[0,0,256,256],[20.5,0,256,256]] or machine.get("bed_exclude_area"):
        raise ValueError(f"Review the installed X2D profile before packaging: {areas}")
    return areas


def fmt(values):
    return [round(x, 3) for x in values]


def phase_file(part, extension):
    return OUT / part["stage"] / (part["file"] + "." + extension)


def manufacture_meshes():
    import FreeCAD as App
    import Mesh
    import MeshPart
    import Part
    from build_packaging import world
    source = source_check()
    doc = App.openDocument(str(source))
    try:
        doc.recompute(None, True)
        results = {}
        for part in PLAN["parts"]:
            key = part["source"]
            obj = doc.getObject(key)
            assert obj and not any(s in obj.State for s in ("Invalid", "Error")), key
            shape = world(obj)
            if "clip" in part:
                x,y,z,w,l,h = part["clip"]
                shape = shape.common(Part.makeBox(w,l,h,App.Vector(x,y,z))).removeSplitter()
            assert shape.isValid() and len(shape.Solids) == 1, key
            if part["angle"]:
                shape.rotate(App.Vector(), App.Vector(1,0,0), part["angle"])
            bb = shape.BoundBox
            shape.translate(App.Vector(-bb.XMin,-bb.YMin,-bb.ZMin))
            target = phase_file(part,"stl")
            target.parent.mkdir(parents=True, exist_ok=True)
            MeshPart.meshFromShape(Shape=shape, LinearDeflection=.035, AngularDeflection=.095,
                                   Relative=False).write(str(target))
            check = Mesh.Mesh(str(target))
            assert check.isSolid() and check.CountFacets > 0, target.name
            xyz = (check.BoundBox.XLength, check.BoundBox.YLength, check.BoundBox.ZLength)
            exact = (bb.XLength,bb.YLength,bb.ZLength)
            assert max(abs(a-b) for a,b in zip(xyz,exact)) <= TOL, target.name
            assert abs(check.BoundBox.ZMin) <= .01, target.name
            results[part["file"]] = {"geometry_source":key,"assembled_clip_xyz_mm":part.get("clip"),
                "stl_filename":target.relative_to(OUT).as_posix(),"volume_mm3":round(shape.Volume,3),
                "xyz_mm":fmt(xyz),"triangles":check.CountFacets,"stl_sha256":sha(target)}
            print(f"PASS mesh {part['file']}", flush=True)
        MESH_RESULTS.parent.mkdir(parents=True, exist_ok=True)
        MESH_RESULTS.write_text(json.dumps(results,indent=2)+"\n",encoding="utf-8")
    finally:
        App.closeDocument(doc.Name)
    assert sha(source) == PLAN["assembly_sha256"]


def margins(bbox, plate, brim):
    return (bbox[0]-brim-plate[0],bbox[1]-brim-plate[1],
            plate[2]-bbox[3]-brim,plate[3]-bbox[4]-brim)


def transform(point, values):
    matrix = [float(x) for x in values.split()]
    return tuple(sum(point[j]*matrix[3*j+i] for j in range(3))+matrix[9+i] for i in range(3))


def check_project(path, part, mesh, sliced):
    with ZipFile(path) as package:
        assert package.testzip() is None, path
        config = json.loads(package.read("Metadata/project_settings.config"))
        assert config["printer_settings_id"] == PLAN["printer"], path
        assert config["printer_variant"] == "0.4" and config["curr_bed_type"] == PLAN["plate"], path
        assert config["filament_settings_id"] == [PLAN["presets"][part["material"]]["profile"]], path
        assert config["filament_colour"] == [PLAN["presets"][part["material"]]["color"]], (path,config["filament_colour"])
        assert abs(float(config["layer_height"])-part["layer"]) < .001, path
        assert int(config["wall_loops"]) == part["walls"], path
        assert int(config["sparse_infill_density"].rstrip("%")) == part["infill"], path
        assert int(config["brim_width"]) == part["brim"] and config["brim_type"] == "outer_only", path
        assert bool(int(config["enable_support"])) == part["auto_support"], path
        root = ET.fromstring(package.read("3D/3dmodel.model"))
        client = next(m.text for m in root.findall("{*}metadata") if m.get("name") == "Application")
        build, = root.findall(".//{*}item")
        component, = root.findall(".//{*}component")
        model_path = component.attrib["{http://schemas.microsoft.com/3dmanufacturing/production/2015/06}path"]
        model = ET.fromstring(package.read(model_path.lstrip("/")))
        vertices = [tuple(float(v.get(k)) for k in "xyz") for v in model.findall(".//{*}vertex")]
        assert len(model.findall(".//{*}triangle")) == mesh["triangles"], path
        aligned = [transform(transform(p, component.get("transform")), build.get("transform")) for p in vertices]
        bbox = bounds(aligned)
        actual = [bbox[i+3]-bbox[i] for i in range(3)]
        assert max(abs(a-b) for a,b in zip(sorted(actual[:2]),sorted(mesh["xyz_mm"][:2]))) < TOL, path
        assert abs(actual[2]-mesh["xyz_mm"][2]) < TOL and abs(bbox[2]) < .02, (path,bbox)
        settings = ET.fromstring(package.read("Metadata/model_settings.config"))
        assert settings.find("object/metadata[@key='extruder']").get("value") == "1", path
        gcodes = [n for n in package.namelist() if n.endswith(".gcode")]
        if not sliced:
            assert not gcodes, path
            process_keys, filament_keys, machine_keys = config["different_settings_to_system"]
            assert set(process_keys.split(";")) == set(process_overrides(part)), path
            assert filament_keys == "filament_colour" and machine_keys == "", path
            return {"build_box_xyz_mm":fmt(bbox),"studio_build":client}
        assert len(gcodes) == 1 and package.getinfo(gcodes[0]).file_size > 1000, path
        plate, = ET.fromstring(package.read("Metadata/slice_info.config")).findall("plate")
        fields = {node.get("key"):node.get("value") for node in plate.findall("metadata")}
        assert fields["outside"] == "false" and float(fields["prediction"]) > 0, path
        assert float(fields["weight"]) > 0, path
        nozzles = plate.findall("nozzle")
        assert nozzles and all(n.get("id")=="0" and n.get("nozzle_diameter")=="0.4" for n in nozzles), path
        assert all(o.get("skipped")=="false" for o in plate.findall("object")), path
        return {"build_box_xyz_mm":fmt(bbox),"studio_build":client,"estimated_seconds":int(fields["prediction"]),
                "estimated_grams":float(fields["weight"]),"support_used":fields["support_used"]=="true",
                "offline_toolpath_verified":True}


def process_overrides(part):
    layer = f"{part['layer']:.2f}"
    return {
        "layer_height":layer, "initial_layer_print_height":"0.20", "wall_loops":str(part["walls"]),
        "top_shell_layers":"5", "bottom_shell_layers":"5", "sparse_infill_density":str(part["infill"])+"%",
        "sparse_infill_pattern":"rectilinear" if part["infill"]>=90 else "gyroid",
        "brim_type":"outer_only", "brim_width":str(part["brim"]), "brim_object_gap":"0.10",
        "enable_support":"1" if part["auto_support"] else "0", "support_type":"tree(auto)",
        "support_threshold_angle":"30", "support_on_build_plate_only":"0",
        "support_filament":"0", "support_interface_filament":"0", "outer_wall_speed":"45",
        "seam_position":"back", "curr_bed_type":PLAN["plate"],
    }


def process_settings(part, machine, scratch):
    layer = f"{part['layer']:.2f}"
    grade = "High Quality" if part["layer"] < .20 else "Standard"
    process = inherited("process", f"{layer}mm {grade} @BBL X2D")
    process.update(process_overrides(part))
    preset = PLAN["presets"][part["material"]]
    filament = inherited("filament", preset["profile"])
    filament["filament_colour"] = [preset["color"]]
    configs = {}
    for key,data in (("machine",machine),("process",process),("filament",filament)):
        dest = scratch / f"{key}.json"
        dest.write_text(json.dumps(data),encoding="utf-8")
        configs[key] = dest
    return ["--debug","3","--arrange","1","--load-settings",f"{configs['machine']};{configs['process']}",
            "--load-filaments",str(configs["filament"]),"--curr-bed-type",PLAN["plate"],
            "--filament-colour="+preset["color"]]


def retain_project_overrides(path, part):
    # Studio uses these per-preset key lists to keep deviations when a project opens.
    settings = "Metadata/project_settings.config"
    updated = path.with_name("with-overrides.3mf")
    with ZipFile(path) as original, ZipFile(updated, "w") as output:
        config = json.loads(original.read(settings))
        config["different_settings_to_system"] = [
            ";".join(sorted(process_overrides(part))), "filament_colour", "",
        ]
        for member in original.infolist():
            data = json.dumps(config, indent=2).encode("utf-8") if member.filename == settings else original.read(member)
            output.writestr(member, data)
    updated.replace(path)


def invoke(args, cwd):
    resultfile = cwd / "result.json"
    resultfile.unlink(missing_ok=True)
    result = subprocess.run([str(STUDIO),*args],cwd=cwd,capture_output=True,text=True,encoding="utf-8",
                            errors="replace",timeout=180,creationflags=subprocess.CREATE_NO_WINDOW)
    info = json.loads(resultfile.read_text(encoding="utf-8")) if resultfile.exists() else {}
    if result.returncode != 0:
        raise RuntimeError(f"Studio {result.returncode}: {info.get('error_string',result.stderr)}")
    return info


def prepare_projects():
    source_check()
    assert STUDIO.is_file(), STUDIO
    geometries = json.loads(MESH_RESULTS.read_text(encoding="utf-8"))
    machine = inherited("machine",PLAN["printer"])
    primary, auxiliary = bed_extents(machine)
    for count,part in enumerate(PLAN["parts"],1):
        key = part["file"]
        mesh = geometries[key]
        stl, project = phase_file(part,"stl"),phase_file(part,"3mf")
        assert sha(stl) == mesh["stl_sha256"], stl.name
        with TemporaryDirectory(prefix="job-",dir=MESH_RESULTS.parent) as folder:
            scratch = Path(folder)
            options = process_settings(part,machine,scratch)
            fresh = scratch / "editable.3mf"
            invoke([*options,"--export-3mf",str(fresh),str(stl)],scratch)
            retain_project_overrides(fresh,part)
            metadata = check_project(fresh,part,mesh,False)
            cached = scratch / "offline-validation.3mf"
            # The same STL, preset stack and arrangement generate the editable project and test toolpath.
            info = invoke([*options,"--slice","0","--export-3mf",str(cached),str(stl)],scratch)
            assert info.get("return_code") == 0, info
            slice_data = check_project(cached,part,mesh,True)
            bb = metadata["build_box_xyz_mm"]
            assert max(abs(a-b) for a,b in zip(bb,slice_data.pop("build_box_xyz_mm"))) < .02, key
            left = min(margins(bb,primary,part["brim"]))
            common = min(margins(bb,auxiliary,part["brim"]))
            assert left>0 and bb[5]<260, key
            if part["source"] in ("ExteriorCase","ExteriorServiceCover") and not part.get("clip"):
                assert common>0 and bb[5]<256, key
            fresh.replace(project)
        mesh.update(metadata)
        mesh.update(slice_data)
        mesh.update({"project_filename":project.relative_to(OUT).as_posix(),
                     "project_sha256":sha(project),"nominal_brim_to_left_plate_edge_mm":round(left,3),
                     "nominal_brim_to_shared_plate_edge_mm":round(common,3)})
        print(f"PASS Studio {count}/{len(PLAN['parts'])} {key} ({mesh['estimated_grams']:g} g estimated)",flush=True)
    package = {"source_commit":PLAN["checkpoint"],"assembly_sha256":PLAN["assembly_sha256"],
               "printer":PLAN["printer"],"plate":PLAN["plate"],"single_part_plates":len(PLAN["parts"]),
               "physical_test_status":"pending owner bench results","parts":geometries}
    MANIFEST.write_text(json.dumps(package,indent=2)+"\n",encoding="utf-8")
    inventory(package)


def inventory(package):
    text = [
        "# Phase 8 plate inventory", "",
        "Each stem has one print-oriented STL and one editable Bambu Studio 3MF in the indicated local stage folder.",
        "Time and mass are offline Bambu Studio estimates for one plate with its baseline supports and brim. Use the supplied 3MF to start the plate.", "",
        "Black uses the stock **Bambu PETG Matte** profile. Green uses **Bambu PETG Basic**. Confirm the profile against each physical spool.", ""
    ]
    code = chr(96)
    for stage,label in PLAN["stages"].items():
        text+= [f"## {label}", "", f"Local folder {code}prototypes/phase8/{stage}/{code}", "",
                "| File stem · quantity 1 | Plate orientation | Layer / walls / infill | Brim | Baseline support and preview | Est. time / mass |",
                "| --- | --- | --- | ---: | --- | ---: |"]
        for part in (p for p in PLAN["parts"] if p["stage"]==stage):
            m=package["parts"][part["file"]]
            support=("Auto tree. " if part["auto_support"] else "Off. ")+part["support"]
            minute=round(m["estimated_seconds"]/60)
            text.append(f"| {code}{part['file']}{code} | {part['orientation']} | {part['layer']:.2f} mm / {part['walls']} / {part['infill']}% | {part['brim']} mm | {support} | {minute} min / {m['estimated_grams']:.2f} g |")
        text.append("")
    text+=["The passing operator-left lower bridge from stage 02 is the fourth production bridge. Label it LD away from its contacts.",
           "Use the full [settings and sequence guide](README.md) before opening the next stage.", ""]
    (RECORD/"PRINT_INVENTORY.md").write_text("\n".join(text),encoding="utf-8")


def verify():
    source_check()
    package=json.loads(MANIFEST.read_text(encoding="utf-8"))
    assert package["source_commit"] == PLAN["checkpoint"]
    assert package["single_part_plates"] == len(PLAN["parts"])
    expect=set()
    for part in PLAN["parts"]:
        row=package["parts"][part["file"]]
        assert row["offline_toolpath_verified"]
        for suffix, key in (("stl","stl_sha256"),("3mf","project_sha256")):
            out=phase_file(part,suffix)
            assert sha(out)==row[key],out
            expect.add(out)
        check_project(phase_file(part,"3mf"),part,row,False)
    actual={p for stage in PLAN["stages"] for p in (OUT/stage).iterdir() if p.suffix.lower() in {".3mf",".stl"}}
    assert actual==expect, actual^expect
    print(f"PASS: {len(expect)} files across {len(PLAN['parts'])} plates, including checksums, project presets and approved CAD identity.")


if __name__ == "__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("step",choices=("meshes","projects","verify"))
    args=cli.parse_args()
    {"meshes":manufacture_meshes,"projects":prepare_projects,"verify":verify}[args.step]()
