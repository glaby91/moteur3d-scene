"""Stage and validate a scene-bound WOS bundle before scene ZIP creation.

This tool performs file operations only. It does not compile WOS or the engine.
"""
import argparse
import hashlib
import json
import shutil
from pathlib import Path, PurePosixPath


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def inside(root, relative):
    rel = PurePosixPath(relative)
    if rel.is_absolute() or not rel.parts or any(part in ("", ".", "..") for part in rel.parts):
        raise ValueError(f"Unsafe bundle path: {relative}")
    result = (root / Path(*rel.parts)).resolve()
    result.relative_to(root.resolve())
    return result


def stage(manifest_path, source_root, stage_root, scene_version_path):
    manifest_path = manifest_path.resolve()
    source_root = source_root.resolve()
    stage_root = stage_root.resolve()
    scene_version = load(scene_version_path)
    manifest = load(manifest_path)
    if manifest.get("schema") != 1 or manifest.get("format") != "WOS":
        raise ValueError("Unsupported scene-script manifest")
    if manifest.get("sceneRevision") != scene_version.get("revision"):
        raise ValueError("Script manifest and SCENE_VERSION.json revisions differ")
    entries = manifest.get("files")
    if not isinstance(entries, list) or not entries:
        raise ValueError("WOS manifest must list at least one file")
    seen = set()
    target_root = stage_root / "benchmark-civic" / "scripts"
    for entry in entries:
        relative = entry.get("path", "")
        source = inside(source_root, relative)
        target = inside(target_root, relative)
        if relative in seen:
            raise ValueError(f"Duplicate bundle path: {relative}")
        seen.add(relative)
        if not source.is_file():
            raise FileNotFoundError(f"Missing scene script asset: {relative}")
        expected = entry.get("sha256", "")
        if len(expected) != 64 or digest(source) != expected.lower():
            raise ValueError(f"SHA-256 mismatch for scene script asset: {relative}")
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
    target_manifest = target_root / "manifest.json"
    shutil.copyfile(manifest_path, target_manifest)
    print(f"Staged {len(entries)} scene-script files at {target_root}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--source-root", required=True, type=Path)
    parser.add_argument("--stage-root", required=True, type=Path)
    parser.add_argument("--scene-version", required=True, type=Path)
    args = parser.parse_args()
    stage(args.manifest, args.source_root, args.stage_root, args.scene_version)


if __name__ == "__main__":
    main()
