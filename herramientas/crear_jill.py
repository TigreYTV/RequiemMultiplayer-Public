# Saca a Jill de un .blend (Jill ya colocada sobre el esqueleto de Grace) y crea el ZIP para Fluffy. No guarda ni cambia el .blend.
# Uso: blender -b jill_en_grace.blend --python crear_jill.py      Necesita RE Mesh Editor 0.66.
# Este archivo no lleva nada de los juegos: el modelo sale de los archivos de cada jugador.
# shortcut: texturas de Grace (se veran mal) y sin brillo de ojos ni lagrimal; cambiarlo cuando la forma se vea bien en Requiem
import bpy, bmesh, faulthandler, os, sys, tempfile, traceback, zipfile

faulthandler.enable()                                      # si Blender se cierra de golpe, dice en que linea

MALLA, MATERIAL = ".mesh.250925211", ".mdf2.51"
# trozo de Jill (final del nombre) -> material nuevo, material de Grace que se copia. Sin trozo: no se usa.
CUERPO = {
    "pl2000_Body_Mat": ("Jill_Body_Mat", "Set00_Boots_Metal_Mat"),
    "Skin_Mat": ("Jill_Skin_Mat", "Set00_Palm_Mat"),
    "pl2000_Props_Mat": ("Jill_Props_Mat", "Set00_Boots_Metal_Mat"),
    "pl2000_Supporter_Mat": ("Jill_Supporter_Mat", "Set00_Boots_Metal_Mat"),
    "pl2000_Holsterparts_Mat": ("Jill_Holster_Mat", "Set00_Boots_Metal_Mat"),
    "pl2000_Button_Mat": ("Jill_Button_Mat", "Set00_Boots_Metal_Mat"),
    "pl2000_Bag_Mat": ("Jill_Bag_Mat", "Set00_Boots_Metal_Mat"),
    "pl2000_Badge_Mat": ("Jill_Badge_Mat", "Set00_Boots_Metal_Mat"),
    "pl2000_light_Mat": ("Jill_Light_Mat", "Set00_Boots_Metal_Mat"),
    "pl2000_Sling_Mat": ("Jill_Sling_Mat", "Set00_Boots_Metal_Mat"),
    "wp4500_Cover_Mat": ("Jill_Cover_Mat", "Set00_Boots_Metal_Mat"),
}
CABEZA = {
    "pl2001_Face_Mat": ("Jill_Face_Mat", "Face_Mat"),
    "pl2001_Eyes_In_Mat": ("Jill_Eye_Mat", "Eyeball_L_Mat"),
    "pl2001_Eyelash_Mat": ("Jill_Eyelash_Mat", "Eyelash_Mat"),
    "pl2005_Hair_Mat": ("Jill_Hair_Mat", "Set00_Hair_Mat"),
}
lineas = []


def decir(*t):
    t = " ".join(str(x) for x in t)
    lineas.append(t)
    print("JILL: " + t, flush=True)


def parar(t):
    raise RuntimeError(t)


def trozo(o):
    return o.name.split("__", 1)[-1].split(".")[0]


def sin_ventanas():
    """Blender trabaja aqui sin ventana: si el complemento abre su consola o su aviso de errores, en Windows se cierra."""
    for a in bpy.context.preferences.addons:
        if hasattr(a.preferences, "showConsole"):
            a.preferences.showConsole = False
            decir("consola del complemento apagada")
    for nombre, m in list(sys.modules.items()):
        if nombre.endswith(".blender_re_mesh"):
            m.showREMeshErrorWindow = lambda _c, _a, errores: decir("el complemento no puede exportar:", "; ".join(
                "%s en %s" % (k, ", ".join(sorted(v["objectSet"] or []))) for k, v in sorted(errores.items())))


def quitar_sueltos(malla):
    """El complemento no exporta mallas con vertices que no son de ninguna cara."""
    con_cara = {v for p in malla.polygons for v in p.vertices}
    sobran = len(malla.vertices) - len(con_cara)
    if sobran:
        b = bmesh.new()
        b.from_mesh(malla)
        bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context="VERTS")
        b.to_mesh(malla)
        b.free()
    return sobran


def color_de(material):
    """Color de vertices medio de la pieza de Grace que lleva ese material: el juego lo usa en sus materiales."""
    for o in bpy.data.objects:
        if o.type == "MESH" and trozo(o) == material and len(o.data.color_attributes):
            c = o.data.color_attributes[0].data
            paso = max(1, len(c) // 2000)
            v = [c[i].color[:] for i in range(0, len(c), paso)]
            return [sum(x[k] for x in v) / len(v) for k in range(4)]
    return [1.0, 1.0, 1.0, 1.0]


def crear(pieza, tabla, jill, carpeta):
    codigo = "ch0290_%s_00" % pieza
    malla = bpy.data.collections.new(codigo + ".mesh")
    mat = bpy.data.collections.new(codigo + "_00.mdf2")
    if malla.name != codigo + ".mesh" or mat.name != codigo + "_00.mdf2":
        parar("ya hay una coleccion llamada " + codigo)
    for c in (malla, mat):
        bpy.context.scene.collection.children.link(c)
    malla["~TYPE"], malla["LODGroupNameHash"], mat["~TYPE"] = "RE_MESH_COLLECTION", "0", "RE_MDF_COLLECTION"

    suyas = sorted((o for o in jill.objects if o.type == "MESH" and trozo(o) in tabla), key=lambda o: o.name)
    faltan = set(tabla) - {trozo(o) for o in suyas}
    if faltan:
        parar("faltan en el .blend: " + ", ".join(sorted(faltan)))
    esqueletos = {m.object for o in suyas for m in o.modifiers if m.type == "ARMATURE" and m.object}
    if len(esqueletos) != 1:
        parar("se esperaba un solo esqueleto y hay %d" % len(esqueletos))
    viejo = esqueletos.pop()

    decir("paso", pieza, "trozos")
    usados, puestos, vertices = set(), {}, 0
    for i, o in enumerate(suyas):
        nuevo, de_grace = tabla[trozo(o)]
        decir("paso", pieza, o.name, len(o.data.vertices), "vertices,", [(x.name, x.domain, x.data_type) for x in o.data.color_attributes], [m.type for m in o.modifiers], "formas" if o.data.shape_keys else "")
        n = o.copy()
        n.data = o.data.copy()
        n.name = "Group_0_Sub_%02d__%s" % (i, nuevo)
        n.modifiers.clear()                                # en reposo, aunque el esqueleto este movido
        n.parent = None
        n.matrix_world = o.matrix_world.copy()
        malla.objects.link(n)
        n.hide_set(False)
        while len(n.data.color_attributes):
            n.data.color_attributes.remove(n.data.color_attributes[0])
        a = n.data.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
        a.data.foreach_set("color", color_de(de_grace) * len(a.data))
        sobran = quitar_sueltos(n.data)
        if sobran:
            decir("paso", pieza, nuevo, "vertices sueltos quitados:", sobran)
        con_peso = {g.group for v in n.data.vertices for g in v.groups if g.weight > 0}
        nombres = {g.name for g in n.vertex_groups if g.index in con_peso}
        malos = sorted(x for x in nombres if x not in viejo.data.bones)
        if malos:
            parar("%s usa huesos que no tiene Grace: %s" % (o.name, ", ".join(malos[:8])))
        for g in [g for g in n.vertex_groups if g.name not in nombres]:
            n.vertex_groups.remove(g)                      # grupos vacios: el complemento falla con ellos
        usados |= nombres
        puestos[nuevo] = de_grace
        vertices += len(n.data.vertices)

    decir("paso", pieza, "esqueleto")
    # solo los huesos que mueven algo y los que los sujetan
    esq = viejo.copy()
    esq.data = viejo.data.copy()
    esq.name = codigo + " Armature"
    malla.objects.link(esq)
    esq.hide_set(False)
    quedan = set()
    for n in usados:
        b = esq.data.bones[n]
        while b:
            quedan.add(b.name)
            b = b.parent
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = esq
    bpy.ops.object.mode_set(mode="EDIT")
    for b in [b for b in esq.data.edit_bones if b.name not in quedan]:
        esq.data.edit_bones.remove(b)
    bpy.ops.object.mode_set(mode="OBJECT")

    decir("paso", pieza, "materiales")
    # un material propio por trozo, copiado de uno de Grace
    for i, (nuevo, de_grace) in enumerate(sorted(puestos.items())):
        origen = next((o for o in bpy.data.objects if o.get("~TYPE") == "RE_MDF_MATERIAL" and o.re_mdf_material.materialName == de_grace), None)
        if not origen:
            parar("no encuentro el material de Grace " + de_grace)
        m = origen.copy()
        m.name = "Material %02d (%s)" % (i, nuevo)
        m.re_mdf_material.materialName = nuevo
        mat.objects.link(m)

    dentro = "natives/stm/character/ch/ch02/0290/%s/00/" % pieza
    os.makedirs(os.path.join(carpeta, dentro), exist_ok=True)
    f = os.path.join(carpeta, dentro, codigo)
    decir("paso", pieza, "exportar")
    bpy.context.view_layer.update()
    bpy.ops.re_mesh.exportfile(filepath=f + MALLA, targetCollection=malla.name, selectedOnly=False, exportAllLODs=True, exportBlendShapes=False, rotate90=True,
                               autoSolveRepeatedUVs=True, preserveSharpEdges=True, useBlenderMaterialName=False, preserveBoneMatrices=False, exportBoundingBoxes=False)
    bpy.ops.re_mdf.exportfile(filepath=f + "_00" + MATERIAL, targetCollection=mat.name)
    for x in (f + MALLA, f + "_00" + MATERIAL):
        if not os.path.isfile(x) or os.path.getsize(x) < 1000:
            parar("no se ha creado " + os.path.basename(x) + " (mira los avisos ERROR de arriba)")
        decir("creado", os.path.basename(x), os.path.getsize(x), "bytes")
    decir("pieza %s: %d trozos, %d vertices, %d huesos que mueven, %d en total" % (pieza, len(suyas), vertices, len(usados), len(quedan)))


def texturas(jill):
    """Para el paso siguiente: que imagenes lleva cada material de Jill."""
    for o in sorted(jill.objects, key=lambda o: o.name):
        for s in o.material_slots if o.type == "MESH" else []:
            nodos = s.material.node_tree.nodes if s.material and s.material.node_tree else []
            for n in nodos:
                if n.type == "TEX_IMAGE" and n.image:
                    ruta = bpy.path.abspath(n.image.filepath)
                    decir("IMAGEN", trozo(o), "|", n.label or n.name, "|", ruta, "|", "existe" if os.path.isfile(ruta) else "NO EXISTE", "dentro del blend" if n.image.packed_file else "")


def principal():
    base = os.path.dirname(bpy.data.filepath)
    destino = os.path.join(base, "jill_personaje.zip")
    if not hasattr(bpy.types, "RE_MESH_OT_exportfile"):
        parar("RE Mesh Editor no esta activado en Blender")
    jill = bpy.data.collections.get("Jill_en_Grace") or parar("no encuentro la coleccion Jill_en_Grace")
    sin_ventanas()
    if bpy.context.object and bpy.context.object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    with tempfile.TemporaryDirectory() as carpeta:
        crear("40", CUERPO, jill, carpeta)
        crear("10", CABEZA, jill, carpeta)
        os.makedirs(os.path.join(carpeta, "reframework/data"))
        with open(os.path.join(carpeta, "reframework/data/requiem_mp_jill.txt"), "w") as f:
            f.write("completa\n")                            # el mod la busca para saber que tienes a Jill
        with open(os.path.join(carpeta, "modinfo.ini"), "w") as f:
            f.write("name=Jill para Requiem Multiplayer\nversion=1\ndescription=Creada en este PC desde tu RE3. No la compartas.\nauthor=Requiem Multiplayer\n")
        with zipfile.ZipFile(destino + ".parte", "w", zipfile.ZIP_DEFLATED) as z:
            for d, _, fs in os.walk(carpeta):
                for x in fs:
                    r = os.path.join(d, x)
                    z.write(r, "Jill/" + os.path.relpath(r, carpeta).replace(os.sep, "/"))
        os.replace(destino + ".parte", destino)
    decir("LISTO:", destino)
    texturas(jill)                                         # al final: si una imagen cierra Blender, Jill ya esta creada


try:
    principal()
except Exception as e:
    traceback.print_exc()
    decir("FALLO:", e)
if bpy.data.filepath:
    with open(os.path.join(os.path.dirname(bpy.data.filepath), "jill_resultado.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lineas) + "\n")
