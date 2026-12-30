# El cuerpo original de Jill (TU RE3) sobre su propio esqueleto, en lugar del deformado para caber en el de Grace. Lo usa crear_jill.py, dentro de Blender.
# Todo sale de TU RE3 y TU Requiem; aqui no va nada de los juegos. Necesita sacar_animaciones.py y animar_jill.py al lado.
import os
import tempfile

import bpy
import numpy as np
from mathutils import Vector, kdtree

import animar_jill as A
import sacar_animaciones as saca

PL = "natives/stm/escape/character/player/pl2000/"
MALLAS = [[PL + r + ".mesh." + v for v in ("2109108288", "1902042334")] for r in ("mesh/pl2000", "pl2001/mesh/pl2001", "pl2005/mesh/pl2005")]
BLENDER = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)      # del juego (y arriba) a Blender (z arriba)


def del_juego():
    viejo = dict(saca.JUEGOS)
    saca.JUEGOS["re3"] = (viejo["re3"][0], [viejo["re3"][1][0]] + MALLAS)
    saca.JUEGOS["requiem"] = (viejo["requiem"][0], [["natives/stm/character/ch/ch02/ch02.refskel.8"]])
    try:
        return dict(list(saca.sacar("re3")) + list(saca.sacar("requiem")))
    finally:
        saca.JUEGOS.update(viejo)


def giro(q):
    return np.array([A.rot(A.norm(np.asarray(q, float)), e) for e in np.eye(3)]).T


def esqueletos(d):
    de = lambda f: next(x for r, x in d.items() if f in r)
    E, bj = A.esqueleto(de("ch02.refskel")), A.de_jill(de("female_joint"))
    return A.base(E), A.base(A.con_medidas(E, A.medidas(E, A.base(E), bj))), bj


def traslados(bg, bn, bj):
    """{hueso de RE3: (giro, sitio en RE3, sitio nuevo)}: la misma equivalencia que usan los movimientos"""
    C, r = A.Adaptador(bn, bj).C, {}
    for g, j in A.PARES.items():
        if not g.endswith("_Leg_Foot"):
            r[j] = (giro(bn[g][1]) @ giro(A.inv(C[g])) @ giro(A.inv(bj[j][1])), bj[j][0], bn[g][0])
    medio = lambda b, i, d: (b[i][0] + b[d][0]) / 2        # la cadera se agarra por las piernas: su pivote no esta en el mismo sitio
    r["hips"] = (r["hips"][0], medio(bj, "l_leg_femur", "r_leg_femur"), medio(bn, "L_Leg_Upper", "R_Leg_Upper"))
    for g, j in A.LADOS:
        for d, (x, k) in A.DEDOS.items():                  # cada dedo, como la mano mas lo que lo tiene doblado Requiem en reposo
            for i in range(3):
                a, b, m, n = "%s_hand_%s_%d" % (j, x, k + i), "%s_hand_%s_%d" % (j, x, k + i + 1), "%s_Hand_%sF_%d" % (g, d, i + 1), "%s_Hand_%sF_%d" % (g, d, i + 2)
                if i < 2:
                    mano = r[j + "_arm_wrist"][0]
                    R = giro(A.arco(mano @ (bj[b][0] - bj[a][0]), bn[n][0] - bn[m][0])) @ mano
                r[a] = (R, bj[a][0], bn[m][0])
    return r


def puntos(o):
    v = np.empty(len(o.data.vertices) * 3, np.float32)
    o.data.vertices.foreach_get("co", v)
    m = np.array(o.matrix_world)
    return v.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]


def originales(d, trozo, bj):
    """{trozo: (puntos en RE3, pesos)} con todo en coordenadas del juego. Los objetos importados se borran"""
    r, padre = {}, {}
    for ruta in [x for x in d if ".mesh." in x]:
        antes = set(bpy.data.objects)
        with tempfile.TemporaryDirectory() as c:
            f = os.path.join(c, ruta.rsplit("/", 1)[1])
            with open(f, "wb") as g:
                g.write(d[ruta])
            bpy.ops.re_mesh.importfile(filepath=f, directory=c, files=[{"name": os.path.basename(f)}], loadMaterials=False, loadMDFData=False, loadShellFur=False)
        nuevos = [o for o in bpy.data.objects if o not in antes]
        esq = next(o for o in nuevos if o.type == "ARMATURE")
        for b in esq.data.bones:
            padre.setdefault(b.name, b.parent.name if b.parent else None)
            if b.name in ("hips", "spine_2", "l_arm_radius", "r_arm_wrist", "l_leg_tibia", "head"):
                lejos = np.linalg.norm(np.array(esq.matrix_world @ b.head_local) @ BLENDER - bj[b.name][0])
                if lejos > .003:
                    raise RuntimeError("%s: el hueso %s esta a %.1f cm de donde dice el esqueleto de RE3" % (os.path.basename(ruta), b.name, lejos * 100))
        for o in nuevos:
            if o.type == "MESH":
                n = {g.index: g.name for g in o.vertex_groups}
                r.setdefault(trozo(o), (puntos(o) @ BLENDER, [{n[g.group]: g.weight for g in v.groups if g.weight > 0} for v in o.data.vertices]))
        for o in nuevos:
            bpy.data.objects.remove(o)
    return r, padre


def llevar(P, pesos, padre, T):
    """Los puntos de RE3 en la postura de reposo de Requiem, con el largo de hueso de Jill"""
    cerca = {}

    def suyo(n):
        if n not in cerca:
            x = n
            while x and x not in T:
                x = padre.get(x)
            cerca[n] = x or "hips"
        return cerca[n]
    r, s = np.zeros_like(P, float), np.zeros(len(P))
    por = {}
    for i, w in enumerate(pesos):
        for n, p in w.items():
            por.setdefault(suyo(n), ([], []))
            por[suyo(n)][0].append(i)
            por[suyo(n)][1].append(p)
    for n, (i, p) in por.items():
        R, a, b = T[n]
        i, p = np.array(i), np.array(p)
        np.add.at(r, i, p[:, None] * ((P[i] - a) @ R.T + b))
        np.add.at(s, i, p)
    if (s < .5).any():
        raise RuntimeError("%d puntos de RE3 sin hueso" % (s < .5).sum())
    return r / s[:, None]


def mover_huesos(esq, bg, bn):
    """El esqueleto del .blend, a las medidas de Jill. Los auxiliares (musculos, giros) van con el hueso que los lleva"""
    m = np.array(esq.matrix_world)
    donde = lambda p: m[:3, :3] @ np.array(p) + m[:3, 3]
    for n in ("Hip", "Spine_2", "L_Arm_Upper", "L_Leg_Upper"):
        if n in esq.data.bones and np.linalg.norm(donde(esq.data.bones[n].head_local) @ BLENDER - bg[n][0]) > .01:
            raise RuntimeError("el hueso %s del .blend no esta donde el de Grace" % n)
    va = {}
    for b in esq.data.bones:                               # primero los padres
        va[b.name] = BLENDER @ (bn[b.name][0] - bg[b.name][0]) if b.name in bg else va[b.parent.name] if b.parent else np.zeros(3)
    I = np.linalg.inv(m[:3, :3])
    oculto = esq.hide_get()
    esq.hide_set(False)
    esq.hide_viewport = False
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = esq
    bpy.ops.object.mode_set(mode="EDIT")
    for b in esq.data.edit_bones:
        b.use_connect = False
    sitio = {b.name: (b.head.copy(), b.tail.copy()) for b in esq.data.edit_bones}
    for b in esq.data.edit_bones:
        x = Vector(I @ va[b.name])
        b.head, b.tail = sitio[b.name][0] + x, sitio[b.name][1] + x
    bpy.ops.object.mode_set(mode="OBJECT")
    esq.hide_set(oculto)


def poner(jill, trozo, decir):
    """Cambia en memoria (el .blend no se guarda) los puntos y el esqueleto de Jill. Si algo no cuadra, no toca nada"""
    d = del_juego()
    if not any("mesh/pl2000.mesh" in r for r in d):
        raise RuntimeError("no encuentro el cuerpo de Jill en tu RE3")
    bg, bn, bj = esqueletos(d)
    suyas = [o for o in jill.objects if o.type == "MESH"]
    esq = {m.object for o in suyas for m in o.modifiers if m.type == "ARMATURE" and m.object}
    if len(esq) != 1:
        raise RuntimeError("se esperaba un solo esqueleto y hay %d" % len(esq))
    re3, padre = originales(d, trozo, bj)
    T, nuevo, faltan, vistos = traslados(bg, bn, bj), {}, [], []
    for o in suyas:
        x = re3.get(trozo(o))
        if x and len(x[0]) == len(o.data.vertices):
            nuevo[o] = llevar(*x, padre, T) @ BLENDER.T
            vistos.append((puntos(o), nuevo[o]))
        else:
            faltan.append(o)
    total = sum(len(o.data.vertices) for o in suyas)
    if sum(len(v) for v in nuevo.values()) < total / 2 or not any("Body" in trozo(o) for o in nuevo):
        raise RuntimeError("solo %d de %d piezas son como en RE3; no coinciden: %s" % (len(nuevo), len(suyas), ", ".join("%s %d/%s" % (trozo(o), len(o.data.vertices), len(re3[trozo(o)][0]) if trozo(o) in re3 else "-") for o in faltan)))
    if faltan:                                             # lo que no este igual en RE3 acompana al punto del cuerpo que tiene mas cerca
        V, N = (np.concatenate(x) for x in zip(*vistos))
        k = kdtree.KDTree(len(V))
        for i, p in enumerate(V):
            k.insert(p, i)
        k.balance()
        for o in faltan:
            p = puntos(o)
            nuevo[o] = p + (N - V)[[k.find(x)[1] for x in p]]
    lejos = np.concatenate([np.linalg.norm(v - puntos(o), axis=1) for o, v in nuevo.items()])
    if np.median(lejos) > .12:
        raise RuntimeError("Jill quedaria a %.0f cm de donde esta" % (np.median(lejos) * 100))
    mover_huesos(esq.pop(), bg, bn)
    hechos = set()
    for o, v in nuevo.items():
        if o.data.name in hechos:
            continue
        hechos.add(o.data.name)
        m = np.linalg.inv(np.array(o.matrix_world))
        o.data.vertices.foreach_set("co", (v @ m[:3, :3].T + m[:3, 3]).astype(np.float32).ravel())
        o.data.update()
    decir("CUERPO: su esqueleto y su cuerpo de RE3, %d de %d piezas exactas%s; se mueve %.1f cm de media, %.1f como mucho" % (
        len(suyas) - len(faltan), len(suyas), " (acompanan: %s)" % ", ".join(trozo(o) for o in faltan) if faltan else "", lejos.mean() * 100, lejos.max() * 100))
