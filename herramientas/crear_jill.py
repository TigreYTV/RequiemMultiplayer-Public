# Saca a Jill de un .blend (Jill ya colocada sobre el esqueleto de Grace) y crea el ZIP para Fluffy. No guarda ni cambia el .blend.
# Uso: blender -b jill_en_grace.blend --python crear_jill.py      Necesita RE Mesh Editor 0.66.
# Este archivo no lleva nada de los juegos: el modelo sale de los archivos de cada jugador.
# shortcut: ojos lisos con la imagen de la cara, sin cornea ni lagrimal; pasar al material de ojos de Requiem si no convencen
import bpy, bmesh, faulthandler, importlib, numpy, os, shutil, struct, sys, tempfile, traceback, zipfile

faulthandler.enable()                                      # si Blender se cierra de golpe, dice en que linea

MALLA, MATERIAL, IMAGEN, PAK = ".mesh.250925211", ".mdf2.51", 250813143, "jill_texturas.pak"
TELA = "Set00_Boots_Metal_Mat"
# lo de Grace que no vale para Jill -> imagen neutra del juego
NEUTRO = {
    "DetailMap": "MaterialShader/Textures/NullGray_MSK4.tex",
    "WetMap": "VFX/Texture/MaterialTexture/Character/20_material_WetMask_000_00_MSK4.tex",
    "AlphaCavityOcclusionTranslucentMap": "systems/rendering/NullWhite.tex",
    "SSSCavityOcclusionTranslucentMap": "systems/rendering/NullWhite.tex",
    "DetailMask": "systems/rendering/NullWhite.tex",
    "DetailAlbedoMap": "systems/rendering/NullGray.tex",
    "FixBloodMask": "systems/rendering/NullBlack.tex",
    "SecondaryBaseColorMap_MaskMap": "systems/rendering/NullWhite.tex",
    "Specular_FlowMap": "MaterialShader/Textures/NullAnisoFlow.tex",
    "RimLight_FakeNormalMap": "systems/rendering/NullNormalRoughness.tex",
    "NormalRoughnessMap": "systems/rendering/NullNormalRoughness.tex",
}
# trozo de Jill (final del nombre) -> material nuevo, material de Grace que se copia. Sin trozo: no se usa.
CUERPO = {
    "pl2000_Body_Mat": ("Jill_Body_Mat", TELA),
    "Skin_Mat": ("Jill_Skin_Mat", "Set00_Palm_Mat"),
    "pl2000_Props_Mat": ("Jill_Props_Mat", TELA),
    "pl2000_Supporter_Mat": ("Jill_Supporter_Mat", TELA),
    "pl2000_Holsterparts_Mat": ("Jill_Holster_Mat", TELA),
    "pl2000_Button_Mat": ("Jill_Button_Mat", TELA),
    "pl2000_Bag_Mat": ("Jill_Bag_Mat", TELA),
    "pl2000_Badge_Mat": ("Jill_Badge_Mat", TELA),
    "pl2000_light_Mat": ("Jill_Light_Mat", TELA),
    "pl2000_Sling_Mat": ("Jill_Sling_Mat", TELA),
    "wp4500_Cover_Mat": ("Jill_Cover_Mat", TELA),
}
CABEZA = {
    "pl2001_Face_Mat": ("Jill_Face_Mat", "Face_Mat"),
    "pl2001_Eyes_In_Mat": ("Jill_Eye_Mat", TELA),
    "pl2001_Eyelash_Mat": ("Jill_Eyelash_Mat", "Eyelash_Mat"),
    "pl2005_Hair_Mat": ("Jill_Hair_Mat", "Set00_Hair_Mat"),
}
# material de Jill -> modelo de material de RE9 (carpeta Presets del complemento); el resto, Character
MODELO = {"Jill_Skin_Mat": "Skin", "Jill_Face_Mat": "Face", "Jill_Hair_Mat": "Hair", "Jill_Eyelash_Mat": "Hair"}
SECO = {"Wet_Rate_Control": 0, "Wet_Overall_Rate_Control": 0, "Wet_Color_Override_Control": 0}
PELO = {"UseSecondaryBaseColorMap": 0, "SecondaryBaseColorMap_Override": 0, "SecondaryBaseColorMap_UseMaskMap": 0, "SecondaryRoughness_Blend": 0,
        "Dirt_Enable": 0, "Dirt_Intensity": 0, "OcclusionToAlbedo": 0, "CutScene_Enable": 0, "CutScene_BaseColor": (1, 1, 1, 1),
        "Use_TertiaryUV": 0, "CavityMap_UseSecondaryUV": 0, "Enable_AlphaFade": 0, "SpecularIntensity": 0.25, "RimLight_Intensity": 0.2}
AJUSTES = {
    "Character": {"ImperfectDetail_Enable": 0, "Wrinkle_Enable": 0, "DustDetail_Intensity": 0, "FadingDetail_Intensity": 0, "RimColor_Intensity": 0, "Velvet_Enable": 0,
                  "DetailMap_NormalBlend": 0, "DetailMap_RoughnessBlend": 0, "DetailMap_CavityBlend": 0, "DetailMap_ColorBlend": 0, "Cavity": 1, "Translucency": 0},
    "Skin": {}, "Face": {"DetailMap_NormalBlend": 0}, "Hair": PELO,
    "Jill_Eye_Mat": dict(SECO, Bloodstain_Enable=0),
    "Jill_Eyelash_Mat": dict(SECO, OcclusionMap_UseSecondaryUV=0, SpecularIntensity=0, RimLight_Intensity=0),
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
    if os.name == "nt":                                    # la parte de Windows que usa el compresor de imagenes
        import ctypes
        ctypes.windll.ole32.CoInitializeEx(None, 0)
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


def complemento(modulo):
    raiz = next(n[:-len(".modules.mesh.blender_re_mesh")] for n in sys.modules if n.endswith(".modules.mesh.blender_re_mesh"))
    return importlib.import_module(raiz + ".modules." + modulo)


def imagenes(material):
    """Tipo de imagen de RE3 -> imagen, segun los nodos que deja RE Mesh Editor."""
    nodos = material.node_tree.nodes if material and material.node_tree else []
    return {n.label or n.name: n.image for n in nodos if n.type == "TEX_IMAGE" and n.image}


def archivo(imagen, carpeta):
    """La imagen que se ve en Blender es la guardada dentro del .blend; la del disco es de la carpeta temporal del complemento y puede ser de otra Jill."""
    ruta = bpy.path.abspath(imagen.filepath)
    if imagen.packed_file:
        ruta = os.path.join(carpeta, "tmp", "dentro", bpy.path.clean_name(imagen.name) + os.path.splitext(ruta)[1])
        os.makedirs(os.path.dirname(ruta), exist_ok=True)
        with open(ruta, "wb") as f:
            f.write(imagen.packed_file.data)
    return ruta


def leer(imagen, carpeta):
    """Los cuatro canales tal como estan en el archivo, de 0 a 1."""
    ruta = archivo(imagen, carpeta)
    suelta = bpy.data.images.load(ruta) if os.path.isfile(ruta) else imagen
    if suelta != imagen:
        suelta.colorspace_settings.name, suelta.alpha_mode = "Non-Color", "CHANNEL_PACKED"
    ancho, alto = suelta.size
    p = numpy.empty(ancho * alto * 4, dtype=numpy.float32)
    suelta.pixels.foreach_get(p)
    if suelta != imagen:
        bpy.data.images.remove(suelta)
    return p.reshape(alto, ancho, 4)


def guardar(p, nombre, color, carpeta):
    """Pixeles -> DDS comprimido. BC3 porque BC7 sin tarjeta grafica tarda muchisimo.
    Las copias pequenas se hacen aqui: el compresor usa para eso una parte de Windows que Blender sin ventana no arranca."""
    dds = os.path.join(carpeta, "tmp", nombre + ".dds")
    os.makedirs(os.path.join(carpeta, "tmp", "hecho"), exist_ok=True)
    alto, ancho = p.shape[:2]
    niveles = [numpy.clip(p[::-1], 0, 1)]                  # Blender guarda de abajo arriba
    while max(niveles[-1].shape[:2]) > 1:
        a = niveles[-1]
        if a.shape[0] > 1:
            a = (a[0::2][:a.shape[0] // 2] + a[1::2][:a.shape[0] // 2]) / 2
        if a.shape[1] > 1:
            a = (a[:, 0::2][:, :a.shape[1] // 2] + a[:, 1::2][:, :a.shape[1] // 2]) / 2
        niveles.append(a)
    with open(dds, "wb") as f:
        f.write(b"DDS " + struct.pack("<7I", 124, 0x2100F, alto, ancho, ancho * 4, 1, len(niveles)) + bytes(44))
        f.write(struct.pack("<2I4s5I", 32, 4, b"DX10", 0, 0, 0, 0, 0) + struct.pack("<5I", 0x401008, 0, 0, 0, 0))
        f.write(struct.pack("<5I", 29 if color else 28, 3, 0, 1, 0))
        for a in niveles:
            f.write((a * 255 + 0.5).astype(numpy.uint8).tobytes())
    # directo: ImageListToDDS descarga el compresor con hilos aun en marcha y eso cierra Blender
    return complemento("ddsconv.directx.texconv").Texconv().convert_to_dds(dds, "BC3_UNORM_SRGB" if color else "BC3_UNORM", out=os.path.join(carpeta, "tmp", "hecho"), verbose=False)


hechas = {}


def textura(fuente, imagen, forma, sufijo, nombre, carpeta):
    """Convierte una imagen de Jill una sola vez y devuelve la ruta que se escribe en el material."""
    clave = (imagen.name, fuente, sufijo)
    if clave not in hechas:
        nombre = "%s_%s" % (nombre.replace("_Mat", ""), sufijo)
        dds = archivo(imagen, carpeta)
        if forma or not dds.lower().endswith(".dds") or not os.path.isfile(dds):
            p = leer(imagen, carpeta)
            dds = guardar(forma(p) if forma else p, nombre, sufijo in ("ALBD", "ALBS"), carpeta)
        d = os.path.join(carpeta, "natives/stm/character/ch/ch02/0290/textures")
        os.makedirs(d, exist_ok=True)
        tex = os.path.join(d, "%s.tex.%d" % (nombre.lower(), IMAGEN))
        complemento("tex.re_tex_utils").DDSToTex([dds], IMAGEN, tex)
        if not os.path.isfile(tex) or os.path.getsize(tex) < 64:
            parar("no se ha creado la imagen " + nombre)
        hecha, origen = complemento("tex.file_re_tex").RE_TexFile(), complemento("dds.file_dds").DDSFile()
        hecha.read(tex)
        origen.read(dds)
        if hecha.tex.GetTextureData(0) != origen.dds.data:
            parar("la imagen ha salido mal comprimida: " + nombre)
        if sufijo not in ("ALBD", "ALBS"):                 # el complemento marca como color (sRGB) imagenes que no lo son
            with open(tex, "r+b") as g:
                g.seek(16)
                formato = int.from_bytes(g.read(4), "little")
                if formato in (72, 75, 78, 99):
                    g.seek(16)
                    g.write((formato - 1).to_bytes(4, "little"))
        decir("imagen", nombre, os.path.getsize(tex), "bytes")
        hechas[clave] = "Character/ch/ch02/0290/Textures/%s.tex" % nombre
    return hechas[clave]


def canales(*orden):
    """Reordena canales: 0-3 es el canal de origen, None es blanco, -4 es el alfa al reves."""
    def f(p):
        r = numpy.ones_like(p)
        for i, k in enumerate(orden):
            if k is not None:
                r[:, :, i] = 1 - p[:, :, 3] if k == -4 else p[:, :, k]
        return r
    return f


def ojo_liso(p):
    """Superficie lisa y humeda: normal plana, rugosidad 0.15."""
    r = numpy.empty((16, 16, 4), dtype=numpy.float32)
    r[:] = (0.5, 0.5, 1, 0.15)
    return r


def pintar(m, nombre, suyas, carpeta):
    """Pone en el material copiado de Grace las imagenes de Jill, con los canales en el orden de Requiem."""
    color = next((k for k in ("BaseMetalMap", "BaseDielectricMap", "BaseShiftMap", "BaseAlphaMap", "BaseMap") if k in suyas), None)
    mascara = next((k for k in ("AlphaTranslucentOcclusionSSSMap", "AlphaTranslucentOcclusionCavityMap", "AlphaCavityOcclusionTranslucentMap") if k in suyas), None)
    if not color:
        decir("OJO:", nombre, "sin imagen de color conocida:", ", ".join(sorted(suyas)) or "ninguna")
    propias = {}
    if color:
        propias["BaseDielectricMap"] = (color, {"BaseMetalMap": canales(0, 1, 2, -4), "BaseDielectricMap": None}.get(color, canales(0, 1, 2, None)), "ALBD")
        propias["BaseShiftMap"] = (color, None if color == "BaseShiftMap" else canales(0, 1, 2, None), "ALBS")
        propias["SecondaryBaseColorMap"] = propias["BaseShiftMap"]
    relieve = next((k for k in ("NormalRoughnessMap", "NormalMap") if k in suyas), None)
    if relieve:
        propias["NormalRoughnessMap"] = (relieve, ojo_liso if nombre == "Jill_Eye_Mat" else None, "NRMR")
    for i in "123":                                        # las arrugas de Grace al gesticular: Jill lleva siempre su cara
        for hueco, de in (("WrinkleDiffuseMap", "BaseDielectricMap"), ("WrinkleNormalMap", "NormalRoughnessMap")):
            if de in propias:
                propias[hueco + i] = propias[de]
    if mascara:
        cavidad = 3 if mascara == "AlphaTranslucentOcclusionCavityMap" else None
        acot = None if mascara == "AlphaCavityOcclusionTranslucentMap" else canales(0, cavidad, 2, 1)
        propias["AlphaCavityOcclusionTranslucentMap"] = (mascara, acot, "ACOT")
        propias["SSSCavityOcclusionTranslucentMap"] = (mascara, canales(3, None, 2, 1), "SCOT")
    elif color == "BaseAlphaMap":
        def solo_alfa(p):
            r = numpy.ones_like(p)
            r[:, :, 0], r[:, :, 3] = p[:, :, 3], 0
            return r
        propias["AlphaCavityOcclusionTranslucentMap"] = (color, solo_alfa, "ACOT")
    tela = m.re_mdf_material.get("tela")
    for t in m.re_mdf_material.textureBindingList_items:
        if t.textureType in propias:
            fuente, forma, sufijo = propias[t.textureType]
            try:
                t.path = textura(fuente, suyas[fuente], forma, sufijo, nombre, carpeta)
            except Exception as e:                         # mejor Jill con un color mal que sin Jill
                decir("OJO:", nombre, sufijo, "no se pudo convertir:", str(e).strip())
        elif t.textureType in NEUTRO and ("/ch02/0200/" in t.path.lower() or tela and t.textureType == "DetailMap"):
            t.path = NEUTRO[t.textureType]
        elif "/ch02/0200/" in t.path.lower():
            decir("OJO:", nombre, "sigue con la imagen de Grace", t.textureType, t.path)
    for p in m.re_mdf_material.propertyList_items:
        if p.prop_name == "BaseColor":
            p.color_value = (1, 1, 1, 1)
        elif p.prop_name in ("Metallic", "Roughness"):
            p.float_value = 1


def contar(m):
    """Para ajustar los colores despues: como es el material de Grace que se copia."""
    r = m.re_mdf_material
    decir("GRACE", r.materialName, "|", r.mmtrPath, "|", r.shaderType)
    for t in r.textureBindingList_items:
        decir("GRACE", r.materialName, "| T |", t.textureType, "|", t.path)
    for p in r.propertyList_items:
        v = p.color_value[:] if p.data_type == "COLOR" else p.float_vector_value[:] if p.data_type == "VEC4" else p.bool_value if p.data_type == "BOOL" else p.float_value
        decir("GRACE", r.materialName, "| P |", p.prop_name, "|", v)


def empaquetar(carpeta):
    """Requiem no carga imagenes convertidas como archivos sueltos (visto): tienen que ir en un .pak. Como el «Patch Pak» de RE Asset Library."""
    raiz = os.path.join(carpeta, "natives/stm/character/ch/ch02/0290/textures")
    resumen = complemento("hashing.mmh3.pymmh3").hashUTF16
    cosas = []
    for x in sorted(os.listdir(raiz)):
        ruta = "natives/stm/character/ch/ch02/0290/textures/" + x
        with open(os.path.join(raiz, x), "rb") as f:
            cosas.append((resumen(ruta.lower()), resumen(ruta.upper()), f.read()))
    if not cosas:
        parar("no se ha creado ninguna imagen de Jill")
    cosas.sort(key=lambda c: c[1] << 32 | c[0])            # como los del juego
    donde = 16 + 48 * len(cosas)
    with open(os.path.join(carpeta, PAK), "wb") as f:
        f.write(struct.pack("<IBBHII", 0x414B504B, 4, 0, 0, len(cosas), 0))
        for baja, alta, datos in cosas:
            f.write(struct.pack("<IIQQQQQ", baja, alta, donde, len(datos), len(datos), 0, 0))
            donde += len(datos)
        for _, _, datos in cosas:
            f.write(datos)
    shutil.rmtree(raiz)
    decir("creado", PAK, donde, "bytes,", len(cosas), "imagenes")


def poner(m, valores):
    r = m.re_mdf_material
    faltan = set(valores) - {p.prop_name for p in r.propertyList_items}
    if faltan:
        decir("OJO:", r.materialName, "no tiene", ", ".join(sorted(faltan)))
    for p in r.propertyList_items:
        if p.prop_name in valores:
            v = valores[p.prop_name]
            if p.data_type == "BOOL":
                p.bool_value = bool(v)
            elif p.data_type == "COLOR":
                p.color_value = v
            elif p.data_type == "VEC4":
                p.float_vector_value = v
            else:
                p.float_value = v


def de_modelo(nuevo, coleccion, dos_uv):
    """Material limpio de Requiem, sin nada de Grace."""
    modelo = MODELO.get(nuevo, "Character")
    pr = complemento("mdf.re_mdf_presets")
    m = pr.readPresetJSON(os.path.join(pr.PRESET_DIR, "RE9", modelo + ".json"), coleccion)
    if not m:
        parar("no se pudo leer el modelo de material " + modelo)
    m.re_mdf_material.materialName = nuevo
    poner(m, AJUSTES[modelo])
    if modelo == "Hair":
        poner(m, {"OcclusionMap_UseSecondaryUV": dos_uv})
    if nuevo == "Jill_Hair_Mat":
        m.re_mdf_material.flags.ShadowCastDisable = False
    poner(m, AJUSTES.get(nuevo, {}))
    return m


contados = set()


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
    usados, puestos, fuentes, vertices, dos_uv = set(), {}, {}, 0, {}
    for i, o in enumerate(suyas):
        nuevo, de_grace = tabla[trozo(o)]
        if nuevo not in fuentes:
            fuentes[nuevo] = imagenes(o.material_slots[0].material if o.material_slots else None)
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
        dos_uv[nuevo] = len(n.data.uv_layers) > 1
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
    copias = {}
    for i, (nuevo, de_grace) in enumerate(sorted(puestos.items())):
        origen = next((o for o in bpy.data.objects if o.get("~TYPE") == "RE_MDF_MATERIAL" and o.re_mdf_material.materialName == de_grace), None)
        if not origen:
            parar("no encuentro el material de Grace " + de_grace)
        if de_grace not in contados:
            contados.add(de_grace)
            contar(origen)
        m = origen.copy()
        m.name = "Material %02d (%s)" % (i, nuevo)
        m.re_mdf_material.materialName = nuevo
        m.re_mdf_material["tela"] = de_grace == TELA
        mat.objects.link(m)
        copias[nuevo] = m

    dentro = "natives/stm/character/ch/ch02/0290/%s/00/" % pieza
    os.makedirs(os.path.join(carpeta, dentro), exist_ok=True)
    f = os.path.join(carpeta, dentro, codigo)
    decir("paso", pieza, "exportar")
    bpy.context.view_layer.update()
    bpy.ops.re_mesh.exportfile(filepath=f + MALLA, targetCollection=malla.name, selectedOnly=False, exportAllLODs=True, exportBlendShapes=False, rotate90=True,
                               autoSolveRepeatedUVs=True, preserveSharpEdges=True, useBlenderMaterialName=False, preserveBoneMatrices=False, exportBoundingBoxes=False)
    bpy.ops.re_mdf.exportfile(filepath=f + "_01" + MATERIAL, targetCollection=mat.name)      # con las imagenes de Grace: el mod la usa si las de Jill no cargan
    for m in copias.values():
        bpy.data.objects.remove(m)
    copias = {nuevo: de_modelo(nuevo, mat, dos_uv[nuevo]) for nuevo in sorted(puestos)}
    for nuevo, m in sorted(copias.items()):
        pintar(m, nuevo, fuentes[nuevo], carpeta)
    bpy.ops.re_mdf.exportfile(filepath=f + "_00" + MATERIAL, targetCollection=mat.name)
    for x in (f + MALLA, f + "_00" + MATERIAL, f + "_01" + MATERIAL):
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


def mirar_ojos(jill, carpeta):
    """El color de la imagen donde caen los ojos: si sale casi negro, la imagen no es la buena."""
    for o in jill.objects:
        if o.type == "MESH" and trozo(o) == "pl2001_Eyes_In_Mat" and o.data.uv_layers:
            suya = imagenes(o.material_slots[0].material).get("BaseMap") if o.material_slots else None
            if suya:
                p, uv = leer(suya, carpeta), o.data.uv_layers[0].data
                v = numpy.array([p[int(d.uv.y % 1 * (p.shape[0] - 1)), int(d.uv.x % 1 * (p.shape[1] - 1)), :3] for d in uv])
                decir("OJOS", suya.name, "| medio", v.mean(axis=0).round(2).tolist(), "| minimo", v.min(axis=0).round(2).tolist(), "| maximo", v.max(axis=0).round(2).tolist())
    decir("materiales de ojos en el .blend:", sorted({o.re_mdf_material.materialName for o in bpy.data.objects if o.get("~TYPE") == "RE_MDF_MATERIAL" and "eye" in o.re_mdf_material.materialName.lower()}))


def con_cara(jill):
    """Los huesos de la cara, de tu RE3. Si no se puede, Jill sale igual con la cara quieta."""
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import cara_jill
        return cara_jill, cara_jill.poner(jill, trozo, decir)
    except Exception as e:
        traceback.print_exc()
        decir("CARA: FALLO, se queda quieta:", e)


def con_cuerpo(jill):
    """Su esqueleto y su cuerpo de RE3. Si no se puede, Jill sale como hasta ahora, sobre el de Grace."""
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import cuerpo_jill
        cuerpo_jill.poner(jill, trozo, decir)
    except Exception as e:
        traceback.print_exc()
        decir("CUERPO: FALLO, sigue con la forma de Grace:", e)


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
        con_cuerpo(jill)
        crear("40", CUERPO, jill, carpeta)
        cara, gestos = con_cara(jill), None
        crear("10", CABEZA, jill, carpeta)
        if cara:
            try:
                malla = os.path.join(carpeta, "natives/stm/character/ch/ch02/0290/10/00/ch0290_10_00" + MALLA)
                gestos = cara[0].comprobar(malla, complemento("mesh.file_re_mesh").readREMesh, cara[0].gestos(cara[1], decir), decir)
            except Exception as e:
                traceback.print_exc()
                decir("CARA: FALLO, se queda quieta:", e)
        mirar_ojos(jill, carpeta)
        empaquetar(carpeta)
        os.makedirs(os.path.join(carpeta, "reframework/data"))
        with open(os.path.join(carpeta, "reframework/data/requiem_mp_jill.txt"), "w") as f:
            f.write("completa\n")                            # el mod la busca para saber que tienes a Jill
        with open(os.path.join(carpeta, "reframework/data/requiem_mp_jill_cara.json"), "w") as f:
            f.write(gestos or "{}")                          # vacio: tapa el de una Jill anterior
        with open(os.path.join(carpeta, "modinfo.ini"), "w") as f:
            f.write("name=Jill para Requiem Multiplayer\nversion=1\ndescription=Creada en este PC desde tu RE3. No la compartas.\nauthor=Requiem Multiplayer\n")
        with zipfile.ZipFile(destino + ".parte", "w", zipfile.ZIP_DEFLATED) as z:
            shutil.rmtree(os.path.join(carpeta, "tmp"), ignore_errors=True)
            for d, _, fs in os.walk(carpeta):
                for x in fs:
                    r = os.path.join(d, x)
                    z.write(r, "Jill/" + os.path.relpath(r, carpeta).replace(os.sep, "/"))
        os.replace(destino + ".parte", destino)
        shutil.copyfile(os.path.join(carpeta, PAK), os.path.join(base, PAK))      # por si Fluffy no instala el .pak que va dentro del ZIP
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
