#!/usr/bin/env python3
"""Build a script-only update for the official civic-main SCENE-18.002."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import zipfile

BASE_SHA = "dae02911ca38c508bba6c8861a51c9f040b96d646e8e4ec13478512ebd0819fc"
BASE, TARGET = "SCENE-18.002", "SCENE-18.003"
FILES = ("scene.json", "cameras.json", "lighting.json", "scene-resources.json")
LEAF = re.compile(r'\{"type":"rotation","instance":"(kinetic\.(\d{2})\.leaf\.(\d{2}))",[^{}]*\}')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def replace_once(text, old, new):
    if not old or text.count(old) != 1:
        raise ValueError(f"Expected exactly one occurrence of {old[:90]!r}")
    return text.replace(old, new, 1)


def build_patch(archive):
    if digest(Path(archive).read_bytes()) != BASE_SHA:
        raise ValueError("Unexpected base archive checksum")
    with zipfile.ZipFile(archive) as source:
        original = {name: source.read(name).decode("utf-8") for name in FILES}
    pack = json.loads(original["scene-resources.json"])
    if (pack["schema"] != "warp.resource-pack/1" or pack["sceneId"] != "civic-main" or
        pack["sceneVersion"] != BASE or pack["sceneRevision"] != BASE):
        raise ValueError("Unexpected base scene")
    records = {"scene.json": pack["scene"],
               "cameras.json": pack["documents"]["cameras"],
               "lighting.json": pack["documents"]["lighting"]}
    for name, record in records.items():
        if record["uri"] != name or digest(original[name].encode()) != record["sha256"]:
            raise ValueError(f"Invalid source record {name}")
    edits = {name: [] for name in FILES}
    current = dict(original)

    def edit(name, old, new):
        current[name] = replace_once(current[name], old, new)
        edits[name].append([old, new])

    found = list(LEAF.finditer(original["scene.json"]))
    if len(found) != 48 or len({m[1] for m in found}) != 48:
        raise ValueError("Expected 48 distinct petal tracks")
    for match in found:
        ident, sculpture, leaf = match[1], int(match[2]), int(match[3])
        if sculpture not in (1, 2, 3) or not 0 <= leaf < 16:
            raise ValueError(f"Unexpected track {ident}")
        before = match[0]
        actor = json.loads(before)
        if actor["axisLocal"] != [0, 0, -1] or actor["amplitudeDegrees"] != 4:
            raise ValueError(f"Unexpected original motion {ident}")
        # A phase of -90 degrees makes the existing rotation law start at
        # rest and move outward only, over 0..amplitude degrees.
        amplitude = (46, 50, 53, 56)[leaf // 4] + (leaf % 4 - 1)
        period = round(9 + ((leaf * 7 + sculpture * 5) % 17) * .45 + (leaf // 4) * .3, 2)
        after = before
        for key, value in (("amplitudeDegrees", amplitude), ("periodSeconds", period),
                           ("phaseDegrees", -90)):
            pattern = r'("' + key + r'":)[^,}]+'
            after, count = re.subn(pattern, lambda m: m[1] + str(value), after)
            if count != 1:
                raise ValueError(f"Invalid {key} in {ident}")
        edit("scene.json", before, after)
    edit("scene.json", f'"revision":"{BASE}"', f'"revision":"{TARGET}"')
    edit("scene.json", f'"sceneVersion":"{BASE}"', f'"sceneVersion":"{TARGET}"')
    for name in ("cameras.json", "lighting.json"):
        edit(name, f'"sceneRevision":"{BASE}"', f'"sceneRevision":"{TARGET}"')
    for key in ("sceneVersion", "sceneRevision"):
        edit("scene-resources.json", f'"{key}":"{BASE}"', f'"{key}":"{TARGET}"')
    for name, record in records.items():
        new_hash = digest(current[name].encode())
        edit("scene-resources.json", record["sha256"], new_hash)

    # Independently validate the resulting JSON, identities, and untouched
    # non-script data by undoing just the replacements.
    for name in FILES:
        json.loads(current[name])
        restored = current[name]
        for old, new in reversed(edits[name]):
            restored = replace_once(restored, new, old)
        if restored != original[name]:
            raise ValueError(f"Non-reversible edit {name}")
    result_pack = json.loads(current["scene-resources.json"])
    for record in [result_pack["scene"], *result_pack["documents"].values()]:
        if digest(current[record["uri"]].encode()) != record["sha256"]:
            raise ValueError("Updated record checksum mismatch")
    return {"schema": "warp.scene-script-patch/1", "sceneId": "civic-main",
            "baseVersion": BASE, "targetVersion": TARGET,
            "files": [{"path": name, "beforeSha256": digest(original[name].encode()),
                       "afterSha256": digest(current[name].encode()),
                       "replacements": edits[name]} for name in FILES]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, type=Path)
    parser.add_argument("--installer", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    patch = build_patch(args.archive)
    patch_name = "civic-main-SCENE-18.003-script.json"
    data = (json.dumps(patch, ensure_ascii=False, separators=(",", ":")) + "\n").encode()
    (args.output / patch_name).write_bytes(data)
    template = args.installer.read_text(encoding="utf-8")
    if template.count("__PATCH_SHA256__") != 1:
        raise ValueError("Installer checksum placeholder missing")
    installer = template.replace("__PATCH_SHA256__", digest(data))
    (args.output / "Install-Warp-SceneScript.ps1").write_text(installer, encoding="utf-8-sig")
    (args.output / "LISEZ-MOI.txt").write_text(
        "WARP — animation des sculptures, SCENE-18.003\n"
        "Fermez WARP. Extrayez ces fichiers dans le dossier contenant CSE_WARP.exe et scene/.\n"
        "Puis exécutez Install-Warp-SceneScript.ps1 avec PowerShell.\n"
        "Si la scène est ailleurs, utilisez -SceneDir \"chemin\\vers\\scene\".\n"
        "Seule l'animation et ses métadonnées de version sont modifiées.\n"
        "Une sauvegarde est conservée à côté du dossier scene.\n", encoding="utf-8-sig")
    bundle = args.output / "SCENE-18.003-civic-main-script.zip"
    with zipfile.ZipFile(bundle, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as output:
        for name in (patch_name, "Install-Warp-SceneScript.ps1", "LISEZ-MOI.txt"):
            output.write(args.output / name, name)
    (args.output / "SHA256SUMS.txt").write_text(
        f"{digest(bundle.read_bytes())}  {bundle.name}\n", encoding="ascii")
    print(f"Generated {bundle} ({bundle.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
