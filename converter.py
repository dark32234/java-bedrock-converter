
import zipfile, os, shutil, json, uuid
from pathlib import Path

def gen_uuid():
    return str(uuid.uuid4())

def safe_mkdir(p):
    Path(p).mkdir(parents=True, exist_ok=True)

def write_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def find_icon_candidate(namelist):
    candidates = [n for n in namelist if n.lower().endswith(('.png','.jpg','.jpeg')) and any(k in n.lower() for k in ('icon','logo','mod','mcmod','pack'))]
    if candidates:
        return candidates[0]
    for n in namelist:
        if n.startswith('assets/') and 'textures/' in n.lower() and n.lower().endswith(('.png','.jpg','.jpeg')):
            return n
    for n in namelist:
        if n.lower().endswith(('.png','.jpg','.jpeg')):
            return n
    return None

def convert_jar(jar_path: Path, out_root: Path, target_version="1.14.0", max_placeholders=60):
    report = {
        "original_jar": jar_path.name,
        "assets_copied": 0,
        "data_jsons_copied": 0,
        "placeholders_created": 0,
        "notes": []
    }

    base = jar_path.stem
    rp_dir = out_root / "resource_packs" / f"{base}_rp"
    bp_dir = out_root / "behavior_packs" / f"{base}_bp"

    safe_mkdir(rp_dir)
    safe_mkdir(bp_dir)

    with zipfile.ZipFile(jar_path, 'r') as jar:
        namelist = jar.namelist()

        icon_candidate = find_icon_candidate(namelist)
        if icon_candidate:
            try:
                with jar.open(icon_candidate) as f:
                    data = f.read()
                (rp_dir / "pack_icon.png").write_bytes(data)
                (bp_dir / "pack_icon.png").write_bytes(data)
                report["notes"].append(f"pack icon extracted: {icon_candidate}")
            except Exception as e:
                report["notes"].append(f"failed to extract icon {icon_candidate}: {e}")

        texture_candidates = []
        for name in namelist:
            ln = name.lower()
            if name.startswith("assets/") and ln.endswith(('.png','.jpg','.jpeg','.ogg','.mp3','.json','.lang')):
                rel = name.split("assets/",1)[1]
                target = rp_dir / rel
                safe_mkdir(target.parent)
                try:
                    with jar.open(name) as src, open(target, "wb") as dst:
                        shutil.copyfileobj(src, dst)
                    report["assets_copied"] += 1
                    if 'textures/' in name.lower() and name.lower().endswith(('.png','.jpg','.jpeg')):
                        texture_candidates.append(name)
                except Exception as e:
                    report["notes"].append(f"failed copy asset {name}: {e}")

        data_jsons = [n for n in namelist if n.startswith("data/") and n.lower().endswith(".json")]
        for name in data_jsons:
            target = bp_dir / "data" / name.split("data/",1)[1]
            safe_mkdir(target.parent)
            try:
                with jar.open(name) as src, open(target, "wb") as dst:
                    shutil.copyfileobj(src, dst)
                report["data_jsons_copied"] += 1
            except Exception as e:
                report["notes"].append(f"failed copy data json {name}: {e}")

        target_ver_array = [int(x) for x in target_version.split(".")]
        rp_manifest = {
            "format_version": 2,
            "header": {
                "name": f"{base} RP",
                "description": f"Resource pack converted from {jar_path.name}",
                "uuid": gen_uuid(),
                "version": [1,0,0],
                "min_engine_version": target_ver_array
            },
            "modules": [
                {"type":"resources","uuid":gen_uuid(),"version":[1,0,0]}
            ]
        }
        bp_manifest = {
            "format_version": 2,
            "header": {
                "name": f"{base} BP",
                "description": f"Behavior pack (placeholders) converted from {jar_path.name}",
                "uuid": gen_uuid(),
                "version":[1,0,0],
                "min_engine_version": target_ver_array
            },
            "modules":[{"type":"data","uuid":gen_uuid(),"version":[1,0,0]}]
        }
        write_json(rp_dir / "manifest.json", rp_manifest)
        write_json(bp_dir / "manifest.json", bp_manifest)

        placeholders = 0
        for t in texture_candidates[:max_placeholders]:
            rel = t.split('textures/',1)[1] if 'textures/' in t else t.split('assets/',1)[1]
            ident = rel.replace('/', '_').replace('.png','').replace('.jpg','').replace('.jpeg','').lower()
            ident = ''.join(c for c in ident if c.isalnum() or c=='_')
            ent = {
                "format_version":"1.10.0",
                "minecraft:entity":{
                    "description":{
                        "identifier": f"{base}:{ident}",
                        "is_spawnable": True,
                        "is_summonable": True
                    },
                    "components":{
                        "minecraft:type_family": {"family":[base]},
                        "minecraft:health": {"value": 6, "max": 6},
                        "minecraft:collision_box": {"width":0.6,"height":1.8}
                    }
                }
            }
            safe_mkdir(bp_dir / "entities")
            write_json(bp_dir / "entities" / f"{ident}.json", ent)
            item = {
                "format_version":"1.10.0",
                "minecraft:item":{
                    "description":{"identifier": f"{base}:{ident}_item", "category":"Misc"},
                    "components":{}
                }
            }
            safe_mkdir(bp_dir / "items")
            write_json(bp_dir / "items" / f"{ident}_item.json", item)
            placeholders += 1

        report["placeholders_created"] = placeholders
        write_json(bp_dir / "conversion_report.json", report)

    out_zip = out_root / f"{base}_converted_mcpack.zip"
    if out_zip.exists():
        out_zip.unlink()
    import zipfile as zf
    with zf.ZipFile(out_zip, 'w', zf.ZIP_DEFLATED) as z:
        for foldername, subfolders, filenames in os.walk(out_root):
            for filename in filenames:
                filepath = os.path.join(foldername, filename)
                rel = os.path.relpath(filepath, out_root)
                z.write(filepath, rel)
    return out_zip, report
