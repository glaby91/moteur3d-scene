"""Second targeted aesthetic pass for HYDRA Atlas assets (visual only)."""

def apply_aesthetic_upgrade_r2(target, rec, M, box, cyl, ring, label, bpy, math):
    """Add restrained R2 identity and finish cues inside the catalog envelope."""
    raw_dims = rec["dimensionsMm"]
    if isinstance(raw_dims, dict):
        raw_parts = [raw_dims.get(axis, raw_dims.get(axis.upper())) for axis in ("x", "y", "z")]
    elif isinstance(raw_dims, str):
        raw_parts = raw_dims.lower().replace("×", "x").replace("mm", "").split("x")
    elif isinstance(raw_dims, (list, tuple)):
        # Some catalog entries store dimensions as [x, "x", y, "x", z].
        raw_parts = [part for part in raw_dims if str(part).strip().lower() != "x"]
    else:
        raise ValueError(f"Unsupported HYDRA dimension format for {target}: {raw_dims!r}")
    try:
        mm_values = [float(str(part).lower().replace("mm", "").strip().replace(",", ".")) for part in raw_parts]
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Invalid HYDRA envelope dimensions for {target}: {raw_dims!r}") from exc
    if len(mm_values) != 3:
        raise ValueError(f"Expected 3 numeric envelope dimensions for {target}, got {raw_dims!r}")
    dims = [v / 1000.0 for v in mm_values]
    dx, dy, dz = dims
    if not (dx > 0 and dy > 0 and dz > 0):
        raise ValueError(f"Invalid HYDRA envelope for {target}: {dims}")

    # Measure the actual front face at each detail position. A nominal global
    # front Y can put badges in open doorways or above sparse furniture frames.
    from mathutils import Vector
    bpy.context.view_layer.update()
    front_y_values = [
        (obj.matrix_world @ Vector(corner)).y
        for obj in bpy.context.scene.objects
        if obj.type == "MESH" and not obj.get("visual_only")
        for corner in obj.bound_box
    ]
    surface_front_y = min(front_y_values) if front_y_values else -dy / 2
    depsgraph = bpy.context.evaluated_depsgraph_get()
    ray_direction = Vector((0.0, 1.0, 0.0))
    ray_origin_y = surface_front_y - max(0.10, dy * 0.10)
    ray_distance = max(2.0, dy + 1.5)

    def front_surface_at(x, z):
        origin = Vector((x, ray_origin_y, z))
        hit, location, _normal, _face, obj, _matrix = bpy.context.scene.ray_cast(
            depsgraph, origin, ray_direction, distance=ray_distance
        )
        if not hit or obj is None or obj.type != "MESH" or obj.get("visual_only"):
            return None
        return float(location.y)

    def flat_detail_y(x, z, width, height=0.0, depth=0.006, tolerance=0.015):
        # Require mesh support across the full badge footprint before adding it.
        samples = []
        for ox in (-0.40, 0.0, 0.40):
            for oz in ((-0.35, 0.0, 0.35) if height > 0 else (0.0,)):
                y = front_surface_at(x + ox * width, z + oz * height)
                if y is None:
                    return None
                samples.append(y)
        if max(samples) - min(samples) > tolerance:
            return None
        return sorted(samples)[len(samples) // 2] + depth * 0.5 - 0.001

    enamel = bpy.data.materials.new("HYDRA R2 deep enamel")
    enamel.diffuse_color = (.018, .055, .068, 1)
    enamel.use_nodes = True
    p = enamel.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (.018, .055, .068, 1)
    p.inputs["Metallic"].default_value = .42
    p.inputs["Roughness"].default_value = .26
    M["HYDRA-R2-ENAMEL"] = enamel

    bio = bpy.data.materials.new("HYDRA R2 botanical green")
    bio.diffuse_color = (.12, .32, .12, 1)
    bio.use_nodes = True
    bp = bio.node_tree.nodes.get("Principled BSDF")
    bp.inputs["Base Color"].default_value = (.12, .32, .12, 1)
    bp.inputs["Metallic"].default_value = .18
    bp.inputs["Roughness"].default_value = .34
    M["HYDRA-R2-BIO"] = bio

    ion = bpy.data.materials.new("HYDRA R2 ion glass")
    ion.diffuse_color = (.012, .34, .46, 1)
    ion.use_nodes = True
    ip = ion.node_tree.nodes.get("Principled BSDF")
    ip.inputs["Base Color"].default_value = (.012, .34, .46, 1)
    ip.inputs["Metallic"].default_value = .22
    ip.inputs["Roughness"].default_value = .20
    ip.inputs["Emission Color"].default_value = (.01, .52, .76, 1)
    ip.inputs["Emission Strength"].default_value = 1.35
    M["HYDRA-R2-ION"] = ion

    def front_badge(x=0.0, z=None, front=None, width=None, height=None, caption=None, accent=None):
        """A low profile ID plate and two flush retaining fasteners."""
        if dz < .16:
            return False
        h = min(.080, max(.044, dz * .045)) if height is None else height
        w = min(.38, dx * .50) if width is None else width
        w = min(w, dx * .78)
        if w < .075 or h > dz * .40:
            return False
        t = min(.012, max(.004, dy * .025))
        zc = max(h / 2 + .006, dz * .13) if z is None else z
        zc = min(dz - h / 2 - .003, zc)
        if zc <= h / 2:
            return False
        yfront = flat_detail_y(x, zc, w, h, t) if front is None else front
        if yfront is None or yfront > -t / 2:
            return False
        box(f"R2 HYDRA enamel ID plate — {target}", (x, yfront + t / 2, zc), (w, t, h), "HYDRA-R2-ENAMEL", .006)
        box(f"R2 bronze index line — {target}", (x, yfront - .0001, zc + h * .31), (w * .72, .001, max(.003, h * .07)), "BRONZIUM", .001)
        short = caption or target.replace("-001", "").replace("-", " / ")
        label(f"R2 engraved ID — {target}", short, (x, yfront - .0002, zc - h * .12), min(.020, h * .30))
        for sx in (-1, 1):
            cyl(f"R2 flush plate fastener — {target}", (x + sx * w * .42, yfront + t / 2, zc - h * .28), min(.009, h * .12), t, "BRONZIUM", "Y", 16)
        light_x = x + w * .30
        cyl(f"R2 live-state indicator — {target}", (light_x, yfront + t / 2, zc + h * .05), min(.010, h * .14), t * .72, accent or "VITRION", "Y", 24)
        return True

    family = target.split("-")[0]
    accent = "VITRION" if family in ("PWR", "CTL", "VENT", "AET") else ("HYDRA-R2-BIO" if family == "BIO" else "BRONZIUM")
    notes = []

    if target == "ARC-FLOOR-001":
        r = min(dx, dy) * .095
        ring("R2 floor datum medallion", (0, 0, dz - .002), r, r * .88, .002, "BRONZIUM", "Z", 96)
        for x in (-.34, .34):
            for y in (-.34, .34):
                cyl("R2 flush illuminated floor waypoint", (x, y, dz - .003), .014, .002, "VITRION", "Z", 32)
        plaque = box("R2 floor module index", (0, 0, dz - .004), (.22, .095, .002), "HYDRA-R2-ENAMEL", .003)
        txt = label("R2 floor engraving", "HYDRA / FLR", (0, 0, dz - .002), .018)
        txt.rotation_euler = (0, 0, 0)
        notes.append("surface datum, inlaid index and wayfinding points")
    elif target == "AET-CORE-001":
        front_badge(z=.24, width=.48, height=.105, caption="LUMEN CORE", accent="VITRION")
        for z in (.72, 1.15, 4.85, 5.28):
            ring("R2 restrained optical crown tracer", (0, 0, z), .98, .967, .008, "VITRION", "Z", 128)
        notes.append("optical-concept identity and restrained crown tracers")
    elif target == "AET-CONV-001":
        for x, name in ((-.91, "ELECTRIC IN"), (.91, "LIGHT OUT")):
            box(f"R2 conversion path legend — {name}", (x, -.151, .78), (.34, .012, .15), "HYDRA-R2-ENAMEL", .008)
            path_text = label(f"R2 conversion path text — {name}", name, (x, -.158, .77), .032)
            path_text.data.materials.clear()
            path_text.data.materials.append(M["HYDRA-R2-ION"])
            for k in range(3):
                cyl(f"R2 conversion path state — {name}", (x + (k - 1) * .048, -.157, .695), .012, .006, "VITRION" if k == 1 else "BRONZIUM", "Y", 20)
        ring("R2 conversion output aperture", (0, 0, 2.40), .20, .174, .018, "VITRION", "Z", 96)
        notes.append("fictional electric-input/light-output path visibly labelled")
    elif target == "ARC-WALL-001":
        for i in range(1, 5):
            z = .375 + i * .75
            box(f"R2 art-deco enamel cassette {i + 1:02d}", (0, surface_front_y + .007, z), (.54, .014, .48), "HYDRA-R2-ENAMEL", .012)
            for x in (-.25, .25):
                box(f"R2 cassette bronze stile {i + 1:02d}", (x, surface_front_y + .001, z), (.009, .002, .40), "BRONZIUM", .002)
            box(f"R2 cassette cyan light guide {i + 1:02d}", (0, surface_front_y + .001, z), (.025, .002, .32), "HYDRA-R2-ION", .004)
            ring(f"R2 cassette bronze halo {i + 1:02d}", (0, surface_front_y + .003, z), .145, .132, .006, "BRONZIUM", "Y", 72)
            ring(f"R2 cassette ion-glass tracer {i + 1:02d}", (0, surface_front_y + .002, z), .108, .100, .004, "HYDRA-R2-ION", "Y", 72)
            cyl(f"R2 cassette luminous nucleus {i + 1:02d}", (0, surface_front_y + .004, z), .039, .008, "HYDRA-R2-ION", "Y", 48)
            for dz_local in (-.17, .17):
                cyl(f"R2 cassette flush bronze pin {i + 1:02d}", (0, surface_front_y + .001, z + dz_local), .012, .002, "BRONZIUM", "Y", 24)
            if i == 2:
                label("R2 cassette series marking", "H / 03", (0, surface_front_y - .0001, z + .12), .060)
        notes.append("four art-deco enamel cassettes with bronze halos and ion-glass details")
    else:
        badge_added = front_badge(accent=accent)
        notes.append("surface-attached identification plate with active-state cue" if badge_added else "identification plate omitted where the surface does not support it")

    # Add one family-specific visual cue. Its geometry remains within the nominal
    # envelope, and every energy label remains explicitly conceptual.
    if target.startswith("CLG-") and target != "CLG-001":
        if dz > .35 and dx > .20:
            zc = min(dz * .38, dz - .04)
            width = min(dx * .30, .30)
            y = surface_front_y
            box(f"R2 circuit flow index — {target}", (0, y + .003, zc), (width, .006, .018), "BRONZIUM", .004)
            cyl(f"R2 service-state cyan mark — {target}", (0, y + .003, zc + .035), .014, .006, "VITRION", "Y", 24)
            notes.append("thermal-circuit service cue")
    elif target.startswith("PWR-"):
        if target != "PWR-TRAY-001" and dz > .25:
            y = surface_front_y
            zc = min(dz * .25, dz - .04)
            for i, mat in enumerate(("VITRION", "BRONZIUM", "VITRION")):
                cyl(f"R2 electrical state pin — {target}", ((i - 1) * .034, y + .004, zc), .010, .007, mat, "Y", 20)
            notes.append("three-state electrical service indicator")
    elif target.startswith("CTL-"):
        y = surface_front_y
        zc = min(dz * .23, dz - .04)
        if dz > .22:
            for x, mat in ((-.035, "VITRION"), (.035, "BRONZIUM")):
                ring(f"R2 control-status bezel — {target}", (x, y + .003, zc), .021, .014, .006, "BRONZIUM", "Y", 32)
                cyl(f"R2 control-status lamp — {target}", (x, y + .003, zc), .013, .005, mat, "Y", 24)
            notes.append("paired operation and service indicators")
    elif target.startswith("BIO-"):
        if dz > .25:
            y = surface_front_y
            x = dx * .31
            zc = min(dz * .16, dz - .035)
            ring(f"R2 botanical seal — {target}", (x, y + .004, zc), .025, .017, .006, "BRONZIUM", "Y", 40)
            cyl(f"R2 botanical status point — {target}", (x, y + .004, zc), .014, .006, "HYDRA-R2-BIO", "Y", 24)
            notes.append("subtle botanical status mark")
    elif target.startswith("VENT-"):
        if dz > .20:
            y = surface_front_y
            zc = min(dz * .75, dz - .025)
            for x in (-dx * .24, 0, dx * .24):
                box(f"R2 airflow datum — {target}", (x, y + .003, zc), (min(.05, dx * .10), .006, .008), "VITRION", .002)
            notes.append("three airflow datum marks")
    elif target.startswith("ARC-") and target != "ARC-FLOOR-001":
        if dz > .25:
            y = surface_front_y
            zc = min(dz * .90, dz - .025)
            box(f"R2 architectural crown reveal — {target}", (0, y + .003, zc), (min(dx * .55, .50), .006, .009), "BRONZIUM", .002)
            notes.append("upper architectural reveal")
    elif target.startswith("SEC-"):
        if dz > .25:
            y = surface_front_y
            for zc, mat in ((dz * .60, "VITRION"), (dz * .56, "BRONZIUM")):
                cyl(f"R2 interlock state — {target}", (dx * .39, y + .004, zc), .018, .007, mat, "Y", 24)
            notes.append("door interlock state pair")
    elif target.startswith("DEC-"):
        if dx > .25 and dz > .25:
            y = surface_front_y
            for zc in (.22 * dz, .78 * dz):
                box(f"R2 mosaic edge glint — {target}", (0, y + .003, zc), (dx * .72, .006, .008), "BRONZIUM", .002)
            notes.append("paired mosaic frame glints")
    elif target.startswith("FUR-"):
        if dz > .35:
            y = surface_front_y
            zc = min(dz * .42, dz - .04)
            box(f"R2 furniture finish line — {target}", (0, y + .003, zc), (dx * .32, .006, .006), "BRONZIUM", .002)
            notes.append("continuous furniture finish line")

    return "R2: " + "; ".join(notes)
