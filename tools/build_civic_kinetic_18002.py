#!/usr/bin/env python3
"""Build civic-main SCENE-18.002 from the official 18.001 release and the WARP sample."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import zipfile

SOURCE_SHA = "19097a161f4d92017071ca09d77682b08fbbfff6a50824b46b2404e4582cc716"
VERSION = "SCENE-18.002"
REVISION = VERSION

def read(path):
    return json.loads(path.read_text(encoding="utf-8"))

def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":"))+"\n", encoding="utf-8")

def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024*1024), b""):
            h.update(chunk)
    return h.hexdigest()

def resource(root, uri):
    path = (root / uri).resolve()
    if not path.is_relative_to(root.resolve()) or not path.is_file():
        raise ValueError(f"Invalid resource {uri}")
    return path

def build(source, sample, output):
    pack = read(source/"scene-resources.json")
    if (pack.get("sceneId"), pack.get("sceneVersion")) != ("civic-main", "SCENE-18.001"):
        raise ValueError("Expected official civic-main SCENE-18.001")
    spec = importlib.util.spec_from_file_location("warp_merge", sample/"source/merge_into_warp18.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.merge(source, sample/"warp18", output, allow_other_scene=True)
    pack = read(output/"scene-resources.json")
    scene = read(output/"scene.json")
    scene["revision"] = REVISION
    identity = [e for e in scene["extensions"] if e["id"] == "warp.scene-identity"]
    if len(identity) != 1:
        raise ValueError("Scene identity is missing or ambiguous")
    identity[0]["data"]["sceneVersion"] = VERSION
    bases = [i for i in scene["instances"] if i["id"] == "kinetic.02.base"]
    if len(bases) != 1 or abs(bases[0]["transform"]["translation"][1] - .047) > 1e-6:
        raise ValueError("Unexpected central sculpture placement")
    bases[0]["transform"]["translation"][1] = .045
    write(output/"scene.json", scene)
    pack["sceneId"] = "civic-main"
    pack["sceneVersion"] = VERSION
    pack["sceneRevision"] = REVISION
    pack["packId"] = "civic-main-"+VERSION
    pack["scene"]["sha256"] = digest(output/"scene.json")
    for name, rec in pack["documents"].items():
        path = resource(output, rec["uri"])
        document = read(path)
        document["sceneRevision"] = REVISION
        if name == "lighting":
            document["solarModel"] = "legacy-v17"
        if name == "cameras":
            # 18.001 already declares every camera axis. The opening view is vertical.
            for camera in document["cameras"]:
                camera.setdefault("fovAxis", "horizontal")
            document["openingView"].setdefault("fovAxis", "vertical")
        write(path, document)
        rec["sha256"] = digest(path)
    counts = pack["counts"]
    overlay = read(sample/"warp18/scene-resources.json")
    counts["assets"] = len(scene["assets"])
    counts["instances"] = len(scene["instances"])
    counts["materials"] = len(pack["resources"]["materials"])
    counts["textures"] = len(pack["resources"]["textures"])
    counts["uniqueMeshes"] = len(pack["resources"]["meshes"])
    for rec in overlay["resources"]["meshes"]:
        mesh = read(resource(sample/"warp18", rec["uri"]))
        counts["meshTriangles"] += len(mesh["indices"])//3
        counts["meshVertices"] += len(mesh["vertices"])
    counts["cameras"] = len(read(output/"cameras.json")["cameras"])
    counts["lights"] = len(read(output/"lighting.json")["lights"])
    write(output/"scene-resources.json", pack)
    write(output/"kinetic-overlay.json", {
        "schema":"warp.kinetic-overlay/1", "sceneId":"civic-main", "sceneVersion":VERSION,
        "sourceVersion":"SCENE-18.001", "sourceArchiveSha256":SOURCE_SHA,
        "positions":[[-19,.1555,43],[1,.045,53],[19,.1555,43]],
        "placementCheck":"Nine ground samples per base and conservative 2.5 m radius obstacle test",
        "sculptures":3, "rotationActors":60
    })
    validate(output)

def validate(root):
    pack, scene = read(root/"scene-resources.json"), read(root/"scene.json")
    if (pack["sceneId"],pack["sceneVersion"],pack["sceneRevision"]) != ("civic-main",VERSION,REVISION):
        raise ValueError("Invalid pack identity")
    if scene["revision"] != REVISION:
        raise ValueError("Invalid scene revision")
    identities = [e["data"] for e in scene["extensions"] if e["id"] == "warp.scene-identity"]
    if identities != [{"sceneId":"civic-main","sceneVersion":VERSION}]:
        raise ValueError("Invalid scene extension")
    for rec in [pack["scene"],*pack["documents"].values(),*(r for rows in pack["resources"].values() for r in rows)]:
        if digest(resource(root, rec["uri"])) != rec["sha256"]:
            raise ValueError(f"Hash mismatch: {rec['uri']}")
    for rec in pack["documents"].values():
        if read(resource(root, rec["uri"]))["sceneRevision"] != REVISION:
            raise ValueError("Document revision mismatch")
    assets = {a["id"]:a for a in scene["assets"]}
    instances = {i["id"]:i for i in scene["instances"]}
    if len(assets) != len(scene["assets"]) or len(instances) != len(scene["instances"]):
        raise ValueError("Duplicate scene identifiers")
    meshes = {r["id"] for r in pack["resources"]["meshes"]}
    materials = {r["id"] for r in pack["resources"]["materials"]}
    for asset in assets.values():
        for part in asset["parts"]:
            if part["mesh"] not in meshes or asset.get("materials", {}).get(part["materialSlot"]) not in materials:
                raise ValueError(f"Unresolved part in {asset['id']}")
    for instance in instances.values():
        if instance["asset"] not in assets or (instance.get("parent") and instance["parent"] not in instances):
            raise ValueError(f"Unresolved instance {instance['id']}")
    scripts = [e["data"] for e in scene["extensions"] if e["id"] == "warp.scene-script"]
    if len(scripts) != 1:
        raise ValueError("Invalid script registry")
    actors = scripts[0]["actors"]
    rotations = [a for a in actors if a["type"] == "rotation"]
    if len(rotations) != 60 or any(a["instance"] not in instances for a in actors):
        raise ValueError("Invalid physics registry")
    print(f"Validated {VERSION}, {len(instances)} instances, {len(actors)} physical actors")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, type=Path)
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--sample", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--zip", required=True, type=Path)
    args = parser.parse_args()
    if digest(args.archive) != SOURCE_SHA:
        raise ValueError("Official 18.001 archive SHA-256 mismatch")
    build(args.source,args.sample,args.output)
    args.zip.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(args.zip,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=3) as archive:
        for path in sorted(args.output.rglob("*")):
            if path.is_file():
                info = zipfile.ZipInfo(path.relative_to(args.output).as_posix(),(1980,1,1,0,0,0))
                info.compress_type = zipfile.ZIP_DEFLATED
                archive.writestr(info,path.read_bytes(),compresslevel=3)
    print(f"{digest(args.zip)}  {args.zip.name}")

if __name__ == "__main__":
    main()
