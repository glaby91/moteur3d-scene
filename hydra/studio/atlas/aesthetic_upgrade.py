"""Targeted visual detailing for the HYDRA Atlas aesthetic upgrade campaign."""


def apply_aesthetic_upgrade(target, M, box, cyl, ring, flange, label, bpy, math):
    """Add restrained, attached details that make each asset easier to read.

    All details stay inside the nominal silhouette already built by the batch
    generator. This is a visual pass only; it does not certify function or fit.
    """
    if target == 'ARC-WALL-001':
        # Turn the repeated cladding into a deliberate, serviceable facade.
        for z in (.75, 1.50, 2.25, 3.00, 3.75):
            box('Shadow reveal between removable wall modules', (0, -.125, z), (1.10, .006, .012), 'INOX-D', .002)
        for x in (-.555, .555):
            for z in (.38, 1.12, 1.88, 2.62, 3.38, 4.12):
                cyl('Flush ceramic panel retainer', (x, -.133, z), .012, .006, 'BRONZIUM', 'Y', 16)
        box('Continuous upper facade cornice', (0, -.125, 4.43), (1.12, .012, .10), 'BRONZIUM', .004)

    elif target == 'ARC-FLOOR-001':
        # Fine recessed-looking joints divide the slab without changing its edge.
        joint = bpy.data.materials.new('Floor joint graphite')
        joint.diffuse_color = (.045, .065, .072, 1)
        for x in (-.20, .20):
            box('Flush linear floor joint', (x, 0, .0685), (.006, 1.12, .002), 'INOX-D', .0005).data.materials[0] = joint
        for y in (-.20, .20):
            box('Flush linear floor joint', (0, y, .0685), (1.12, .006, .002), 'INOX-D', .0005).data.materials[0] = joint
        for x in (-.54, .54):
            for y in (-.54, .54):
                cyl('Flush floor datum pin', (x, y, .069), .018, .002, 'BRONZIUM', segments=24)

    elif target == 'ARC-DOOR-001':
        # A visible threshold, synchronized leaves and a compact access reader.
        box('Door threshold inset', (0, -.105, .035), (1.38, .025, .045), 'BRONZIUM', .006)
        box('Central meeting stile', (0, -.048, 1.24), (.018, .018, 2.20), 'INOX-D', .004)
        box('Access reader housing', (.69, -.105, 1.20), (.075, .016, .22), 'INOX-D', .008)
        cyl('Access reader indicator', (.69, -.115, 1.25), .018, .004, 'VITRION', 'Y', 24)
        for x in (-.36, .36):
            for z in (.22, 2.24):
                box('Door leaf corner shoe', (x, -.041, z), (.48, .016, .025), 'BRONZIUM', .004)

    elif target == 'CLG-PUMP-001':
        # Separate the motor, coupling and service points with recognisable detail.
        box('Motor terminal box', (.39, 0, .812), (.22, .18, .10), 'INOX-D', .014)
        box('Terminal box cover seam', (.39, -.092, .812), (.18, .004, .064), 'BRONZIUM', .003)
        for x in (.33, .45):
            cyl('Terminal cover captive screw', (x, -.096, .812), .007, .004, 'INOX-D', 'Y', 12)
        ring('Coupling guard end lip', (-.035, 0, .58), .142, .132, .018, 'INOX-D', 'X')
        for x in (-.52, .28):
            for y in (-.24, .24):
                cyl('Pump base fixing bolt', (x, y, .137), .024, .012, 'BRONZIUM', segments=6)
        box('Pump identity plate', (-.40, -.369, .58), (.18, .006, .09), 'BRONZIUM', .003)
        label('Pump identity engraving', 'CLG / P-01', (-.40, -.373, .562), .022)

    elif target == 'CLG-VALVE-001':
        # Bonnet fasteners, a packing gland and a directional position pointer.
        for a in range(6):
            ang = math.tau * a / 6
            cyl('Bonnet retaining nut', (.135 * math.cos(ang), .135 * math.sin(ang), .515), .018, .024, 'BRONZIUM', segments=6)
        ring('Stem packing gland', (0, 0, .575), .060, .030, .045, 'INOX-D')
        box('Valve position index', (0, -.242, .832), (.095, .014, .014), 'INOX-D', .003)
        for x in (-.30, .30):
            for y in (-.19, .19):
                cyl('Valve flange bolt', (x, y, .25), .016, .018, 'BRONZIUM', 'X', 6)

    elif target == 'CLG-TANK-001':
        # Sight glass and calibrated level marks are attached to the front shell.
        box('Tank sight-glass backing', (0, -.885, 1.24), (.10, .010, .88), 'INOX-D', .025)
        sight = bpy.data.materials.new('Sight glass deep teal')
        sight.use_nodes = True
        sight_shader = sight.node_tree.nodes.get('Principled BSDF')
        sight_shader.inputs['Base Color'].default_value = (.025, .22, .28, 1)
        sight_shader.inputs['Metallic'].default_value = .12
        sight_shader.inputs['Roughness'].default_value = .24
        sight_shader.inputs['Emission Color'].default_value = (.01, .10, .13, 1)
        sight_shader.inputs['Emission Strength'].default_value = .12
        box('Tank sight-glass window', (0, -.892, 1.24), (.072, .004, .70), 'VITRION', .018).data.materials[0] = sight
        for j in range(5):
            z = .96 + j * .14
            box('Tank level graduation', (.105, -.892, z), (.035 if j % 2 == 0 else .022, .004, .006), 'BRONZIUM', .001)
        cyl('Tank level gauge top fitting', (0, -.892, 1.70), .025, .006, 'BRONZIUM', 'Y', 24)
        cyl('Tank level gauge bottom fitting', (0, -.892, .78), .025, .006, 'BRONZIUM', 'Y', 24)

    elif target == 'CLG-HX-001':
        # Finish the open plate pack with restrained operating and service cues.
        box('Exchanger serial plate', (0, -.188, 1.68), (.25, .008, .045), 'BRONZIUM', .003)
        label('Exchanger serial engraving', 'HX / PLATE PACK', (0, -.194, 1.665), .018)
        for x in (-.56, .56):
            for z in (.18, 1.68):
                cyl('Exchanger skid anchor', (x, .30, z), .026, .016, 'BRONZIUM', 'X', 6)
        for x in (-.31, .31):
            box('Inlet outlet identification stripe', (x, -.407, .93), (.025, .004, .72), 'BRONZIUM', .003)

    elif target == 'PWR-CAB-001':
        # Make the two service bays read as independent, monitored panels.
        for x in (-.39, .39):
            box('Cabinet bay ID plate', (x, -.296, 2.06), (.13, .004, .045), 'BRONZIUM', .002)
            label('Cabinet bay engraving', 'PWR' if x < 0 else 'AUX', (x, -.300, 2.044), .021)
            cyl('Cabinet bay status light', (x, -.295, 1.98), .018, .005, 'VITRION', 'Y', 24)
            for z in (.46, 1.78):
                cyl('Cabinet door latch', (x + (.19 if x < 0 else -.19), -.296, z), .012, .005, 'INOX-D', 'Y', 16)

    elif target == 'CTL-CONSOLE-001':
        # Refine the operator surface with attached edge lighting and a service badge.
        box('Console front light channel', (0, -.417, .666), (1.36, .008, .014), 'INOX-D', .004)
        strip = bpy.data.materials.new('Console cyan edge light')
        strip.diffuse_color = (.04, .56, .68, 1)
        box('Console edge light insert', (0, -.422, .666), (1.20, .003, .005), 'VITRION', .001).data.materials[0] = strip
        box('Console service emblem', (-.68, -.421, .71), (.14, .008, .038), 'BRONZIUM', .004)
        label('Console service engraving', 'HYDRA', (-.68, -.426, .697), .018)
        for x in (-.69, .69):
            cyl('Console anchor cap', (x, 0, .133), .032, .012, 'BRONZIUM', segments=6)

    elif target == 'BIO-PLANTER-001':
        # Small drainage details and varied stone accents finish the planting bed.
        for x in (-.48, -.16, .16, .48):
            ring('Planter side drain bezel', (x, -.296, .13), .028, .015, .006, 'BRONZIUM', 'Y', 32)
            cyl('Planter drain shadow', (x, -.296, .13), .014, .003, 'INOX-D', 'Y', 24)
        for x, y in ((-.52, .20), (-.18, -.20), (.18, .20), (.52, -.20)):
            cyl('Decorative river pebble', (x, y, .347), .027, .012, 'LITHON', segments=16)

    elif target == 'VENT-GRILLE-001':
        # Add a proper mounting interface and a visible damper control.
        for x in (-.36, .36):
            for z in (.04, .36):
                cyl('Grille fixing screw', (x, -.052, z), .014, .008, 'BRONZIUM', 'Y', 6)
        box('Grille damper pivot bar', (0, -.052, .20), (.035, .018, .36), 'INOX-D', .008)
        box('Grille adjustment tab', (.045, -.052, .20), (.055, .018, .06), 'BRONZIUM', .008)

    elif target == 'FUR-TABLE-001':
        # An elegant inlaid operator mat gives the sculptural top a clear purpose.
        padmat = bpy.data.materials.new('Table console graphite glass')
        padmat.use_nodes = True
        padshader = padmat.node_tree.nodes.get('Principled BSDF')
        padshader.inputs['Base Color'].default_value = (.012, .045, .055, 1)
        padshader.inputs['Metallic'].default_value = .28
        padshader.inputs['Roughness'].default_value = .24
        plate = box('Table raised control inset', (0, 0, .7615), (.54, .24, .008), 'INOX-D', .018)
        plate.data.materials[0] = padmat
        screen = box('Table instrument glass', (0, 0, .764), (.49, .19, .003), 'VITRION', .014)
        glow = bpy.data.materials.new('Table control phosphor')
        glow.use_nodes = True
        glowshader = glow.node_tree.nodes.get('Principled BSDF')
        glowshader.inputs['Base Color'].default_value = (.04, .40, .48, 1)
        glowshader.inputs['Emission Color'].default_value = (.02, .44, .54, 1)
        glowshader.inputs['Emission Strength'].default_value = .65
        screen.data.materials[0] = padmat
        for x in (-.20, -.10, 0, .10, .20):
            line = box('Table instrument luminous mark', (x, 0, .766), (.006, .12 if x == 0 else .07, .001), 'VITRION', .001)
            line.data.materials[0] = glow
        for x in (-.65, .65):
            ring('Table underside accent collar', (x, 0, .66), .12, .105, .012, 'BRONZIUM')

    elif target == 'ARC-STAIR-001':
        # Grip inlays follow the tread direction and stay flush with each nosing.
        for i in range(16):
            y = -1.8 + (i + .5) * .225
            z = (i + 1) * .15 - .004
            for x in (-.48, -.36, .36, .48):
                box('Tread anti-slip inlay', (x, y - .090, z), (.045, .018, .008), 'BRONZIUM', .002)
        for x in (-.69, .69):
            box('Stair handrail end cap', (x, -2.02, .86), (.055, .07, .045), 'INOX-D', .012)

    elif target == 'ARC-ARCH-001':
        # A shaped keystone and pier banding give the arch a visual hierarchy.
        box('Arch keystone face', (0, -.209, 3.77), (.24, .028, .27), 'BRONZIUM', .018)
        box('Arch keystone inset', (0, -.221, 3.77), (.12, .004, .15), 'CERAM-X', .012)
        for x in (-1.55, 1.55):
            for z in (.38, 1.15, 1.92):
                box('Pier horizontal reveal', (x, -.214, z), (.48, .010, .018), 'BRONZIUM', .004)
            for z in (.24, 2.16):
                box('Pier capital moulding', (x, -.215, z), (.48, .018, .06), 'CERAM-X', .012)

    elif target == 'ARC-LIFT-001':
        # Guide channels and a threshold make the panoramic sliding entrance legible.
        for x in (-.565, .565):
            box('Lift sliding door stile', (x, -1.178, 1.55), (.018, .012, 2.70), 'BRONZIUM', .004)
        box('Lift central door seam', (0, -1.178, 1.55), (.012, .012, 2.68), 'INOX-D', .003)
        box('Lift sill guide track', (0, -1.16, .17), (1.18, .028, .025), 'BRONZIUM', .006)
        for x in (-1.10, 1.10):
            box('Cabin vertical guide rail', (x, -.92, 1.55), (.025, .045, 2.68), 'INOX-D', .006)
        box('Lift floor orientation inlay', (0, -.55, .164), (.52, .012, .012), 'BRONZIUM', .003)

    elif target == 'ARC-RAIL-001':
        # Glass-edge clamps and compact base shoes make the guardrail mount readable.
        glass = bpy.data.materials.new('Railing pale safety glass')
        glass.use_nodes = True
        node = glass.node_tree.nodes.get('Principled BSDF')
        node.inputs['Base Color'].default_value = (.18, .43, .48, 1)
        node.inputs['Metallic'].default_value = .08
        node.inputs['Roughness'].default_value = .28
        node.inputs['Emission Color'].default_value = (.04, .13, .15, 1)
        node.inputs['Emission Strength'].default_value = .14
        for obj in bpy.context.scene.objects:
            if obj.name.startswith('Safety glazing'):
                obj.data.materials.clear()
                obj.data.materials.append(glass)
            elif obj.name.startswith('Railing post'):
                obj.data.materials.clear()
                obj.data.materials.append(M['BRONZIUM'])
        for x in (-.95, 0, .95):
            box('Railing post base shoe', (x, 0, .045), (.08, .10, .07), 'BRONZIUM', .012)
            for y in (-.045, .045):
                cyl('Railing base anchor', (x, y, .083), .014, .012, 'INOX-D', segments=6)
        for x in (-.475, .475):
            for z in (.25, .79):
                box('Glazing edge clamp', (x, -.02, z), (.04, .075, .10), 'BRONZIUM', .008)
        for x in (-1.0, 1.0):
            box('Handrail return cap', (x * .96, 0, 1.07), (.08, .12, .045), 'INOX-D', .012)

    elif target == 'CLG-TEE-001':
        # Shallow, flush weld/union bands identify the three branches without enlarging them.
        for x in (-.33, .33):
            ring('Main tee branch union band', (x, 0, .157), .1575, .148, .018, 'BRONZIUM', 'X', 96)
        ring('Tee branch union band', (0, .34, .157), .1575, .148, .018, 'BRONZIUM', 'Y', 96)

    elif target == 'CLG-RED-001':
        # Machined transition rings add a clear step between the two diameters.
        for x, radius in ((-.20, .155), (.20, .107)):
            ring('Reducer machined transition bead', (x, 0, .157), radius, radius - .006, .018, 'BRONZIUM', 'X', 96)
        for x in (-.225, .225):
            box('Reducer longitudinal index mark', (x, -.015, .157), (.018, .004, .012), 'INOX-D', .002)

    elif target == 'CLG-SUPPORT-001':
        # Show the removable split and its paired clamping bolts.
        for y in (-.175, .175):
            cyl('Support base anchor', (0, y, .072), .025, .012, 'BRONZIUM', segments=6)
        for x in (-.12, .12):
            cyl('Split clamp bolt', (x, 0, .36), .018, .028, 'BRONZIUM', 'X', 6)
        box('Support saddle crown', (0, 0, .537), (.30, .22, .026), 'INOX-D', .012)

    elif target == 'PWR-TRAY-001':
        # Four continuous, color-coded cable runs make the tray's purpose obvious.
        cable = bpy.data.materials.new('Tray cable deep blue')
        cable.diffuse_color = (.025, .09, .18, 1)
        for i, y in enumerate((-.115, -.045, .045, .115)):
            material = cable if i % 2 == 0 else M['ELASTRON']
            run = cyl('Continuous cable run', (0, y, .095), .018, 1.94, 'ELASTRON', 'X', 24)
            run.data.materials.clear()
            run.data.materials.append(material)
        for x in (-.78, 0, .78):
            for y in (-.17, .17):
                box('Tray suspension saddle', (x, y, .110), (.075, .045, .018), 'BRONZIUM', .004)

    elif target == 'PWR-ISO-001':
        # Add a high-contrast isolation scale and cable-side identification.
        plaque = bpy.data.materials.new('Isolator enamel navy')
        plaque.use_nodes = True
        plaque_shader = plaque.node_tree.nodes.get('Principled BSDF')
        plaque_shader.inputs['Base Color'].default_value = (.025, .095, .13, 1)
        plaque_shader.inputs['Metallic'].default_value = .18
        plaque_shader.inputs['Roughness'].default_value = .32
        plate = box('Isolator identity plaque', (0, -.094, .34), (.19, .008, .055), 'BRONZIUM', .004)
        plate.data.materials[0] = plaque
        legend = label('Isolator plaque engraving', 'ISOLATOR', (0, -.100, .323), .020)
        legend.data.materials.clear()
        legend.data.materials.append(M['CERAM-X'])
        for a in (0, math.pi / 2, math.pi, 3 * math.pi / 2):
            x = .085 * math.cos(a)
            z = .23 + .085 * math.sin(a)
            cyl('Selector position mark', (x, -.116, z), .009, .004, 'VITRION', 'Y', 16)
        box('Section OFF reference', (0, -.111, .14), (.055, .008, .018), 'BRONZIUM', .003)

    elif target == 'CTL-JBOX-001':
        # Populate the status area while preserving the earlier cover and glands.
        for x in (-.045, .045):
            cyl('Junction cover status indicator', (x, -.046, .205), .010, .004, 'VITRION', 'Y', 20)
        box('Junction cover lower reveal', (0, -.043, .055), (.20, .004, .008), 'BRONZIUM', .002)

    elif target == 'FUR-CHAIR-001':
        # Tailored seam piping and a foot ring sharpen the seat's crafted silhouette.
        ring('Chair pedestal foot ring', (0, 0, .285), .105, .091, .018, 'BRONZIUM', 'Z', 64)
        for x in (-.12, 0, .12):
            box('Seat cushion stitch line', (x, -.272, .474), (.004, .003, .026), 'BRONZIUM', .001)
        for z in (.63, .91):
            box('Backrest horizontal stitch', (0, .193, z), (.28, .003, .004), 'BRONZIUM', .001)

    elif target == 'VENT-DUCT-001':
        # Add panel joints, corner lock fasteners and ribs inside the duct envelope.
        for x in (-.52, 0, .52):
            box('Duct top stiffening bead', (x, 0, .4004), (.012, .40, .0008), 'INOX-D', .0002)
        for x in (-.78, .78):
            for y in (-.244, .244):
                for z in (.06, .34):
                    cyl('Duct flange corner fastener', (x, y, z), .014, .008, 'BRONZIUM', 'Y', 6)
        for x in (-.68, .68):
            box('Duct folded stiffener band', (x, 0, .375), (.024, .012, .05), 'INOX-D', .003)
        for y in (-.239, .239):
            box('Duct longitudinal seam', (0, y, .20), (1.50, .004, .006), 'BRONZIUM', .001)

    elif target == 'SEC-SAS-001':
        # A double-door interlock panel and floor thresholds explain the airlock sequence.
        box('Airlock interlock pedestal', (1.055, -.68, 1.45), (.045, .32, .62), 'INOX-D', .012)
        for z, mat in ((1.65, 'VITRION'), (1.48, 'BRONZIUM'), (1.31, 'CERAM-X')):
            cyl('Airlock interlock status lamp', (1.027, -.68, z), .035, .010, mat, 'X', 24)
        for y in (-1.05, 1.05):
            box('Airlock threshold track', (0, y, .115), (1.75, .045, .03), 'BRONZIUM', .006)
            box('Airlock door center seam', (0, y - math.copysign(.025, y), 1.45), (.012, .008, 2.56), 'INOX-D', .003)
        box('SAS zone divider floor line', (0, 0, .103), (1.90, .012, .006), 'BRONZIUM', .002)

    elif target == 'DEC-MOSAIC-001':
        # A restrained frame and a wider two-tone wave give the tessera field depth.
        for x in (-1.185, 1.185):
            box('Mosaic vertical bronze frame', (x, -.046, .80), (.03, .004, 1.58), 'BRONZIUM', .006)
        for z in (.018, 1.582):
            box('Mosaic horizontal bronze frame', (0, -.046, z), (2.37, .004, .036), 'BRONZIUM', .006)
        obj = bpy.data.objects.get('Modular ceramic mosaic relief')
        if obj:
            aqua = bpy.data.materials.new('Mosaic deep turquoise glaze')
            aqua.use_nodes = True
            aqua_shader = aqua.node_tree.nodes.get('Principled BSDF')
            aqua_shader.inputs['Base Color'].default_value = (.025, .31, .38, 1)
            aqua_shader.inputs['Metallic'].default_value = .08
            aqua_shader.inputs['Roughness'].default_value = .34
            gold = bpy.data.materials.new('Mosaic pale bronze glaze')
            gold.use_nodes = True
            gold_shader = gold.node_tree.nodes.get('Principled BSDF')
            gold_shader.inputs['Base Color'].default_value = (.60, .37, .16, 1)
            gold_shader.inputs['Metallic'].default_value = .10
            gold_shader.inputs['Roughness'].default_value = .38
            obj.data.materials.append(aqua)
            obj.data.materials.append(gold)
            for i, poly in enumerate(obj.data.polygons):
                col, row = divmod(i, 26)
                wave = 13.0 + 3.0 * math.sin(col * .18)
                if abs(row - wave) < 1.1:
                    poly.material_index = 3 if col % 5 else 4
                elif abs(row - wave) < 2.7:
                    poly.material_index = 4 if col % 7 == 0 else 0
                else:
                    poly.material_index = 2 if (col // 4 + row // 3) % 9 == 0 else 0

    elif target == 'BIO-FILTER-001':
        # Distinct internal media layers remain visible through the glass vessel.
        for z in (.27, .45, .63):
            ring('Visible filter media bed', (0, 0, z), .195, .128, .075, 'CERAM-X', 'Z', 96)
        for z in (.18, .72):
            ring('Cartridge retaining screen', (0, 0, z), .20, .125, .012, 'BRONZIUM', 'Z', 96)

    elif target == 'BIO-PLANT-001':
        # Add a quiet root collar and a shallow display well to ground the tree.
        ring('Ficus root collar stone lip', (0, 0, .035), .67, .61, .07, 'LITHON', 'Z', 96)
        ring('Ficus root collar bronze reveal', (0, 0, .073), .67, .65, .008, 'BRONZIUM', 'Z', 96)

    elif target == 'AET-CORE-001':
        # Move the focal point into the cage with a bright, layered optical heart.
        core = bpy.data.materials.new('Aeternium focal light')
        core.use_nodes = True
        shader = core.node_tree.nodes.get('Principled BSDF')
        shader.inputs['Base Color'].default_value = (.02, .45, .58, 1)
        shader.inputs['Emission Color'].default_value = (.02, .72, .95, 1)
        shader.inputs['Emission Strength'].default_value = 1.3
        shader.inputs['Roughness'].default_value = .18
        bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1, location=(0, 0, 3))
        heart = bpy.context.object
        heart.name = 'Focal luminous Aeternium heart'
        heart.scale = (.36, .36, 1.92)
        heart.data.materials.append(core)
        for z in (2.1, 3.0, 3.9):
            ring('Inner core luminous collar', (0, 0, z), .82, .78, .018, 'OPTICAL', 'Z', 96)
        for z in (.55, 5.45):
            ring('Crown illumination detail', (0, 0, z), 1.12, 1.06, .018, 'BRONZIUM', 'Z', 96)

    elif target == 'AET-CONV-001':
        # Intensify the central focal hierarchy and add legible energy-state cues.
        for z in (1.02, 1.66):
            ring('Secondary luminous conversion loop', (0, 0, z), .52, .505, .012, 'FIELD', 'Z', 96)
        for x in (-.91, .91):
            box('Converter tower identity plaque', (x, -.143, 1.62), (.12, .006, .075), 'BRONZIUM', .003)
            label('Converter tower engraving', 'AET', (x, -.148, 1.604), .018)
        for j in range(8):
            a = math.tau * j / 8
            cyl('Converter base status pin', (.98 * math.cos(a), .66 * math.sin(a), .203), .018, .008, 'VITRION', segments=20)

    else:
        raise ValueError(f'No HYDRA aesthetic upgrade defined for {target}')

    return 'Aesthetic upgrade campaign: function-specific detailing, material hierarchy, and attached service cues.'
