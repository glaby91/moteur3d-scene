# MEC-ROTOR-001 — R8E

This is the corrected Blender source previously verified in Blender 4.3.2. The Git repository stores the `.blend` as gzip to keep the repository smaller; the `MEC-ROTOR-001-R8E` Actions artifact contains the decompressed `.blend` and the audit files.

To decompress the tracked source on Linux or macOS:

```sh
gunzip -k MEC-ROTOR-001_R8E.blend.gz
```

Recorded checks: 32,786/32,786 operations passed; 138,120 evaluated triangles scanned; no degenerate triangles; bounds 3.28 × 3.28 × 1.074 m. The compact verification log is `verification-32786.jsonl.gz`.

R8E is a visual/mechanical concept. These checks do not certify load capacity, tolerances, drive interface, kinematics or manufacturability.
