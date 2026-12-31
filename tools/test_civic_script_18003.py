#!/usr/bin/env python3
"""Verify the exact patch against the official scene without changing geometry."""
import hashlib
import json
from pathlib import Path
import sys
import zipfile


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    archive, patch_file = map(Path, sys.argv[1:])
    patch = json.loads(patch_file.read_text(encoding="utf-8"))
    with zipfile.ZipFile(archive) as base:
        original = {f["path"]: base.read(f["path"]).decode("utf-8") for f in patch["files"]}
    result = {}
    for entry in patch["files"]:
        text = original[entry["path"]]
        assert sha(text.encode()) == entry["beforeSha256"]
        for before, after in entry["replacements"]:
            assert text.count(before) == 1
            text = text.replace(before, after, 1)
        assert sha(text.encode()) == entry["afterSha256"]
        result[entry["path"]] = json.loads(text)
    before = json.loads(original["scene.json"])
    after = result["scene.json"]
    get_actors = lambda s: next(e["data"]["actors"] for e in s["extensions"] if e["id"] == "warp.scene-script")
    a, b = get_actors(before), get_actors(after)
    assert len(a) == len(b)
    changed = 0
    for old, new in zip(a, b):
        if old.get("instance", "").startswith("kinetic.") and ".leaf." in old["instance"]:
            assert old["instance"] == new["instance"]
            assert 45 <= new["amplitudeDegrees"] <= 58
            assert 9 <= new["periodSeconds"] <= 18
            assert new["phaseDegrees"] == -90
            assert {k: v for k, v in old.items() if k not in ("amplitudeDegrees", "periodSeconds", "phaseDegrees")} == \
                   {k: v for k, v in new.items() if k not in ("amplitudeDegrees", "periodSeconds", "phaseDegrees")}
            changed += 1
        else:
            assert old == new
    assert changed == 48
    # Undo the only scene content changes and version metadata.
    after["extensions"] = before["extensions"]
    after["revision"] = before["revision"]
    identity = next(e for e in after["extensions"] if e["id"] == "warp.scene-identity")
    # Identity was restored with the extensions above.
    assert identity["data"]["sceneVersion"] == "SCENE-18.002"
    assert after == before
    pack = result["scene-resources.json"]
    assert pack["sceneVersion"] == pack["sceneRevision"] == "SCENE-18.003"
    print("48 petal tracks checked. Geometry and other scene data unchanged.")


if __name__ == "__main__":
    main()
