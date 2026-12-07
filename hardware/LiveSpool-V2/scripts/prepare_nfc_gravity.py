"""Export the two revised coupons and validate three X2D plates offline."""
import argparse
import json
import re
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from build_nfc_gravity import ASSEMBLY, V, world
from prepare_phase8 import PLAN, ROOT, bed_extents, bounds, fmt, inherited, invoke, margins, process_overrides, sha, transform
from validate_nfc_gravity import REPORT

OUTPUT = ROOT / "prototypes/phase8/01-nfc-gravity"
STAGED = ROOT / "prototypes/phase8/.studio-work/nfc-gravity"
RESULT = ROOT / "manufacturing/phase8/nfc-gravity-plates.json"
PLATE = "Supertack Plate"
FILAMENT = {**PLAN["presets"]["black"],"color":"#000000"}
SETTINGS_PATH = "Metadata/project_settings.config"
PREFIX = "http://schemas.microsoft.com/3dmanufacturing/production/2015/06"
PARTS = {
    "01-01-nfc-gravity-housing-coupon": ("GravityCouponHousing",-90,25,"gyroid"),
    "01-02-nfc-gravity-slide-coupon": ("GravityCouponSlide",90,95,"cubic"),
}
COMBINED = "01-00-nfc-gravity-pair-x2d"


def meshes():
    import FreeCAD as App
    import Mesh
    import MeshPart

    doc = App.openDocument(str(ASSEMBLY))
    try:
        OUTPUT.mkdir(parents=True,exist_ok=True)
        geometry = {}
        for name, (key,angle,_,_) in PARTS.items():
            shape = world(doc.getObject(key))
            assert shape.isValid() and len(shape.Solids) == 1
            shape.rotate(V(),V(1,0,0),angle)
            bb = shape.BoundBox
            shape.translate(V(-bb.XMin,-bb.YMin,-bb.ZMin))
            path = OUTPUT / f"{name}.stl"
            MeshPart.meshFromShape(Shape=shape,LinearDeflection=.035,AngularDeflection=.095,
                                   Relative=False).write(str(path))
            mesh = Mesh.Mesh(str(path))
            assert mesh.isSolid() and abs(mesh.BoundBox.ZMin) < .01, path
            geometry[name] = {"stl_sha256":sha(path),"triangles":mesh.CountFacets,
                              "xyz_mm":fmt([bb.XLength,bb.YLength,bb.ZLength])}
        return geometry
    finally:
        App.closeDocument(doc.Name)


def metadata(node):
    return {item.get("key"):item.get("value") for item in node.findall("metadata")}


def matches_setting(actual, expected):
    if isinstance(actual,list):
        actual = actual[0]
    if re.fullmatch(r"\d+(\.\d+)?",expected):
        return float(actual) == float(expected)
    return actual == expected


def inspect(path, names, geometry, overrides, printable, sliced, parts=PARTS):
    with ZipFile(path) as archive:
        assert archive.testzip() is None
        cfg = json.loads(archive.read(SETTINGS_PATH))
        assert cfg["printer_settings_id"] == PLAN["printer"] and cfg["printer_variant"] == "0.4", path
        assert cfg["curr_bed_type"] == PLATE and cfg["filament_settings_id"] == [FILAMENT["profile"]], path
        assert cfg["filament_colour"] == [FILAMENT["color"]] and cfg["print_sequence"] == "by layer", path
        different = {k:(cfg[k],value) for k,value in overrides.items() if not matches_setting(cfg[k],value)}
        assert not different, (path,different)
        assert cfg["supertack_plate_temp"] == ["60"] and cfg["supertack_plate_temp_initial_layer"] == ["60"]
        assert cfg["nozzle_temperature"][0] == cfg["nozzle_temperature_initial_layer"][0] == "245"
        xml = ET.fromstring(archive.read("3D/3dmodel.model"))
        if sliced:
            return inspect_toolpath(archive,xml,names,printable,overrides["enable_support"]=="1")
        assert set(cfg["different_settings_to_system"][0].split(";")) == set(overrides), path
        build = xml.findall(".//{*}item")
        components = {item.get("id"):item.find(".//{*}component") for item in xml.findall(".//{*}object")}
        settings = ET.fromstring(archive.read("Metadata/model_settings.config"))
        objects = {node.get("id"):node for node in settings.findall("object")}
        assert len(build) == len(objects) == len(names), path
        boxes = {}
        for item in build:
            obj_id = item.get("objectid")
            node = objects[obj_id]
            obj = metadata(node)
            name = Path(metadata(node.find("part"))["source_file"]).stem
            assert name in names and obj["extruder"] == "1", obj
            _,_,density,pattern = parts[name]
            assert obj.get("sparse_infill_density",cfg["sparse_infill_density"]) == f"{density}%", obj
            assert obj.get("sparse_infill_pattern",cfg["sparse_infill_pattern"]) == pattern, obj
            component = components[obj_id]
            model = ET.fromstring(archive.read(component.get(f"{{{PREFIX}}}path").lstrip("/")))
            vertices = [tuple(float(point.get(axis)) for axis in "xyz") for point in model.findall(".//{*}vertex")]
            assert len(model.findall(".//{*}triangle")) == geometry[name]["triangles"], name
            box = bounds([transform(transform(point,component.get("transform")),item.get("transform"))
                          for point in vertices])
            assert abs(box[2]) < .02 and max(abs(box[i+3]-box[i]-geometry[name]["xyz_mm"][i])
                                              for i in range(3)) < .06, box
            assert min(margins(box,printable,float(overrides["brim_width"]))) > 0, box
            boxes[name] = fmt(box)
        if len(boxes) == 2:
            left,right = sorted(boxes.values(),key=lambda box:box[0])
            assert left[3]+2*float(overrides["brim_width"]) < right[0], boxes
        assert not any(member.endswith(".gcode") for member in archive.namelist()), path
        return {"model_boxes_mm":boxes}


def inspect_toolpath(archive,xml,names,printable,expect_support=False):
    plate, = ET.fromstring(archive.read("Metadata/slice_info.config")).findall("plate")
    metrics = metadata(plate)
    used, = plate.findall("nozzle")
    assert used.get("id") == "0" and used.get("nozzle_diameter") == "0.4"
    assert metrics["outside"] == "false" and (metrics["support_used"]=="true")==expect_support, metrics
    printed = plate.findall("object")
    assert {item.get("name").removesuffix("_1") for item in printed} == set(names)
    assert all(item.get("skipped") == "false" for item in printed)
    setup = json.loads(archive.read("Metadata/plate_1.json"))
    assert setup["bed_type"] == "supertack_plate" and setup["is_seq_print"] is False
    assert setup["first_extruder"] == 0 and setup["filament_colors"] == [FILAMENT["color"]]
    assert setup["filament_ids"] == [0] and abs(setup["nozzle_diameter"]-.4) < .001
    footprints = {obj["name"].removesuffix("_1"):fmt(obj["bbox"]) for obj in setup["bbox_objects"]}
    assert set(footprints) == set(names) and all(obj["area"]>0 for obj in setup["bbox_objects"])
    x0,y0,x1,y1 = setup["bbox_all"]
    assert printable[0] < x0 < x1 < printable[2] and printable[1] < y0 < y1 < printable[3]
    gcode = archive.read("Metadata/plate_1.gcode").decode("utf-8",errors="replace")
    assert re.search(r"(?m)^\s*M(?:140|190) S60\b",gcode)
    assert re.search(r"(?m)^\s*M(?:104|109) S245\b",gcode)
    assert int(metrics["prediction"]) > 0 and float(metrics["weight"]) > 0
    build_id = next(m.text for m in xml.findall("{*}metadata") if m.get("name")=="Application")
    return {"first_layer_footprints_with_brim_mm":footprints,"studio_build":build_id,
            "estimated_seconds":int(metrics["prediction"]),"estimated_grams":float(metrics["weight"]),
            "outside_plate":False,"nozzle":"left 0.4 mm","support_used":expect_support}


def register_overrides(path, overrides):
    edited = path.with_name("retained.3mf")
    with ZipFile(path) as source, ZipFile(edited,"w") as target:
        cfg = json.loads(source.read(SETTINGS_PATH))
        cfg["different_settings_to_system"] = [";".join(sorted(overrides)),"filament_colour",""]
        for item in source.infolist():
            data = json.dumps(cfg,indent=2).encode("utf-8") if item.filename == SETTINGS_PATH else source.read(item)
            target.writestr(item,data)
    edited.replace(path)


def stage():
    cad_report = json.loads(REPORT.read_text(encoding="utf-8"))
    assert sha(ASSEMBLY) == cad_report["revision_sha256"], "Run the CAD validation first."
    geometry = meshes()
    machine = inherited("machine",PLAN["printer"])
    printable,_ = bed_extents(machine)
    overrides = process_overrides({"layer":.16,"walls":4,"infill":25,"brim":5,"auto_support":False})
    overrides.update(curr_bed_type=PLATE,print_sequence="by layer")
    process = inherited("process","0.16mm High Quality @BBL X2D")
    process.update(overrides)
    filament = inherited("filament",FILAMENT["profile"])
    filament["filament_colour"] = [FILAMENT["color"]]
    STAGED.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(prefix="nfc-slice-",dir=STAGED) as scratch:
        temp = Path(scratch)
        for title,cfg in (("machine",machine),("process",process),("filament",filament)):
            (temp/f"{title}.json").write_text(json.dumps(cfg),encoding="utf-8")
        options = ["--debug","3","--arrange","0","--load-settings",f"{temp/'machine.json'};{temp/'process.json'}",
                   "--load-filaments",str(temp/"filament.json"),"--curr-bed-type",PLATE,
                   "--filament-colour="+FILAMENT["color"]]
        for plate_name,names in ((COMBINED,tuple(PARTS)), *((key,(key,)) for key in PARTS)):
            obj_list = []
            for x,name in zip((65,148) if len(names)==2 else (103,),names):
                _,_,density,pattern = PARTS[name]
                obj_list.append({"path":str(OUTPUT/f"{name}.stl"),"count":1,"filaments":[1],
                                 "pos_x":[x],"pos_y":[105],"pos_z":[0],
                                 "print_params":{"sparse_infill_density":f"{density}%","sparse_infill_pattern":pattern}})
            assemble = temp/"plate.json"
            plate = {"plate_name":plate_name,"need_arrange":False,"objects":obj_list}
            assemble.write_text(json.dumps({"plates":[plate]}),encoding="utf-8")
            args = [*options,"--load-assemble-list",str(assemble)]
            editable = temp/"editable.3mf"
            invoke([*args,"--export-3mf",str(editable)],temp)
            register_overrides(editable,overrides)
            inspect(editable,names,geometry,overrides,printable,False)
            editable.replace(STAGED/f"{plate_name}.3mf")
            print(f"STAGED {plate_name}",flush=True)
    manifest = {"cad_sha256":sha(ASSEMBLY),"printer":PLAN["printer"],"slicer_plate":PLATE,
                "physical_plate":"BIQU Frostbite","bed_initial_and_run_C":[60,60],
                "nozzle_initial_and_run_C":[245,245],"common_process":overrides,
                "meshes":geometry}
    (STAGED/"geometry.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")


def collect():
    manifest = json.loads((STAGED/"geometry.json").read_text(encoding="utf-8"))
    assert sha(ASSEMBLY) == manifest["cad_sha256"]
    printable,_ = bed_extents(inherited("machine",PLAN["printer"]))
    geometry,overrides = manifest["meshes"],manifest["common_process"]
    results = {}
    for name,names in ((COMBINED,tuple(PARTS)), *((key,(key,)) for key in PARTS)):
        draft = STAGED/f"{name}.3mf"
        draft_check = inspect(draft,names,geometry,overrides,printable,False)
        sliced = STAGED/f"{name}.gcode.3mf"
        proof = inspect(sliced,names,geometry,overrides,printable,True)
        for part in names:
            x0,y0,_,x1,y1,_ = draft_check["model_boxes_mm"][part]
            footprint = proof["first_layer_footprints_with_brim_mm"][part]
            assert max(abs(a-b) for a,b in zip(footprint,[x0,y0,x1,y1])) < 5.4, (part,footprint)
        results[name] = {**draft_check,**proof,"project_sha256":sha(draft),"test_slice_sha256":sha(sliced),"parts":names}
        print(f"PASS {name} · {proof['estimated_grams']} g",flush=True)
    for name in results:
        (OUTPUT/f"{name}.3mf").write_bytes((STAGED/f"{name}.3mf").read_bytes())
    manifest["plates"] = results
    RESULT.write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")


def verify():
    manifest = json.loads(RESULT.read_text(encoding="utf-8"))
    assert sha(ASSEMBLY) == manifest["cad_sha256"]
    printable,_ = bed_extents(inherited("machine",PLAN["printer"]))
    for name, row in manifest["meshes"].items():
        assert sha(OUTPUT/f"{name}.stl") == row["stl_sha256"]
    for name,row in manifest["plates"].items():
        path = OUTPUT/f"{name}.3mf"
        assert sha(path) == row["project_sha256"]
        result = inspect(path,row["parts"],manifest["meshes"],manifest["common_process"],printable,False)
        assert result["model_boxes_mm"] == row["model_boxes_mm"]
    print("PASS two oriented STLs and three validated X2D projects")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step",choices=("stage","collect","verify"))
    {"stage":stage,"collect":collect,"verify":verify}[parser.parse_args().step]()
