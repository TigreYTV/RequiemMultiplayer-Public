# Devuelve a la cara de Jill sus huesos de RE3 (parpados, ojos, labios, mandibula) y saca sus gestos. Lo usa crear_jill.py, dentro de Blender.
# Todo sale de TU RE3; aqui no va nada de los juegos. Necesita sacar_animaciones.py y animar_jill.py al lado.
import json
import os
import re
import struct
import tempfile

import bpy
import numpy as np
from mathutils import Matrix

import animar_jill as A
import sacar_animaciones as saca

PL = "natives/stm/escape/character/player/pl2000/"
MALLA = [PL + "pl2001/mesh/pl2001.mesh." + v for v in ("2109108288", "1902042334")]
GESTOS = {"normal": "fin", "alerta": "cau", "peligro": "dng", "golpe": "dmg"}
CUELLO = {"head", "neck_0", "neck_1", "spine_2"}
QUIETOS = ("nose_upper", "nose_top", "nose_0")       # casi no se mueven: van con la cabeza, para no pasar de 256 huesos
CABEZA = "Jill_head"


def del_juego():
    viejo = dict(saca.JUEGOS)
    saca.JUEGOS["re3"] = (viejo["re3"][0], [MALLA] + [[PL + "animation/list/fce/cmn_fce_%s.motlist.%s" % (n, v) for v in ("524", "99")] for n in GESTOS.values()])
    try:
        return dict(saca.sacar("re3"))
    finally:
        saca.JUEGOS.update(viejo)


# El agarron: la agonia de Grace en Requiem. Cada hueso de Jill se mueve como los de Grace de SU zona
GRACE = ["natives/stm/character/ch/ch02/0200/10/00/ch0200_10_00.mesh.250925211", "natives/stm/animation/ch/ch02/ch0200/facial/motlist/ch0200_10_face_emotion.motlist.1047"]
CALMA, AGONIA, FUERZA = 0, 300, 1.3
ZONAS = [(r"eyelid_0", r"UprLdEdge|UprLdCorner"), (r"eyelid_upper", r"UprLd_0|EyeFold"), (r"eyelid_lower_U", r"LwrLdEdge|LwrLdCorner"),
         (r"eyelid_(lower_0|bottom)", r"LwrLd_0|EyeBag"), (r"EyeCorner", r"LdCornerOut|CrowFeet"), (r"eyebrow|eyeblow", r"Brow_0|BrowSack|NoseBridge$"),
         (r"forehead", r"Forehead|Temple|Brow_0"), (r"upperlip", r"UprLp_|UprLpSide|UprLpCorner|LipCorner_03"), (r"lowerlip", r"LwrLp_|LwrLpSide|LwrLpCorner|LipCorner_03"),
         (r"mouth_(lower|bottom)", r"LwrLpOut|LwrLp_03|LwrLpSide_03|Chin_01"), (r"mouth_0", r"UprLpOut|UprLp_03|NoseBase|MouthCornerOut"),
         (r"chin_(bottom|M)|jaw_middle", r"Chin|JawLine_03"), (r"jaw_back", r"UnderChin|NeckLine|JawLine"), (r"[Nn]asolabialfold", r"NasoFold|NasoBulge|MouthCornerOut|CheekIn|LpOut"),
         (r"cheek|chin_(middle|upper)", r"Cheek|NasoBulge|EyeBag|Masseter|ChinSide|JawLine_0[23]"), (r"nose", r"Nose|Nostril|CheekIn_02")]
PARES = {"eyelid_00": "UprLdCornerIn_01", "eyelid_01": "UprLdEdge_01", "eyelid_02": "UprLdEdge_02", "eyelid_03": "UprLdEdge_03", "eyelid_04": "UprLdCornerOut",
         "eyelid_lower_U_02": "LwrLdEdge_02", "eyelid_lower_U_01": "LwrLdEdge_01", "eyebrow_bottom_00": "Brow_01", "eyebrow_bottom_01": "Brow_02", "eyebrow_bottom_02": "Brow_03",
         "eyebrow_bottom_03": "Brow_04", "upperlip_top_M": "C_UprLp_03", "lowerlip_bottom_M": "C_LwrLp_03", "upperlip_bottom": "LipCorner_03", "upperlip_top_01": "UprLp_03",
         "lowerlip_bottom_01": "LwrLp_03", "chin_M": "C_Chin_01", "mouth_bottom_M": "C_LwrLpOut", "mouth_00": "UprLpOut_01", "nose_lower_04": "Nostril_P", "jaw_middle_02": "JawLine_03",
         "jaw_back_00": "UnderChin", "forehead_middle_02": "Forehead_03", "cheek_upper_04": "CrowFeet_02", "cheek_lower_02": "CheekBone_P", "chin_middle_02": "Cheek_02",
         "jointEyeLeft": "L_Eye", "jointEyeRight": "R_Eye"}


def de_grace():
    """Su cabeza y sus gestos, de tu Requiem"""
    viejo = dict(saca.JUEGOS)
    saca.JUEGOS["requiem"] = (viejo["requiem"][0], [[r] for r in GRACE])
    try:
        d = list(saca.sacar("requiem"))
    finally:
        saca.JUEGOS.update(viejo)
    return [next(x for r, x in d if r.endswith(g)) for g in GRACE]


def huesos_malla(d):
    """{hueso: matriz} de un .mesh de Requiem. RE Mesh Editor no abre la cabeza de Grace"""
    q = struct.unpack_from("<17Q", d, 32)
    for i, s in enumerate(q[:14]):
        if 160 < s < len(d) - 64:
            n, _, cero, cab, loc, mun = struct.unpack_from("<IIQQQQ", d, s)
            if cero == 0 and 0 < n < 2000 and s < cab < loc < len(d) and mun - loc == 64 * n:
                break
    else:
        raise ValueError("no entiendo la cabeza de Grace")
    texto = lambda k: (lambda o: d[o:d.index(b"\0", o)].decode("ascii"))(struct.unpack_from("<Q", d, q[i + 4] + 8 * k)[0])
    W = np.frombuffer(d, "<f4", 16 * n, mun).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float)
    return {texto(k): W[j] for j, k in enumerate(struct.unpack_from("<%dH" % n, d, q[i + 2]))}


def lado(n):
    return "L" if n.startswith("L_") or n.endswith("_L") else "R" if n.startswith("R_") or n.endswith("_R") else "C"


def reparto(G, J):
    """De {hueso: sitio} de Grace y de Jill, {hueso de Jill: [(hueso de Grace, cuanto)]}"""
    P = [(a, b) if a in J else (a + "_" + l, l + "_" + b) for a, b in PARES.items() for l in ("L" if a in J else "LR")]
    a, b = np.array([G[y] for _, y in P]), np.array([J[x] for x, _ in P])
    H = np.concatenate([a, np.ones((len(a), 1))], 1)
    X = np.linalg.solve(np.block([[np.linalg.norm(a[:, None] - a[None], axis=-1) - np.eye(len(a)) * .002, H], [H.T, np.zeros((4, 4))]]), np.concatenate([b, np.zeros((4, 3))]))
    g = {n: np.concatenate([np.linalg.norm(p - a, axis=1), p, [1]]) @ X for n, p in G.items()}
    r = {}
    for j, p in J.items():
        z = next((y for x, y in ZONAS if re.match(x, j)), None)
        c = sorted((np.linalg.norm(g[n] - p), n) for n in g if z and re.search(z, n) and (lado(n) == lado(j) or "C" in (lado(n), lado(j))))[:4]
        w = [1 / (x + .0015) ** 2 for x, _ in c]
        r[j] = [(n, k / sum(w)) for k, (_, n) in zip(w, c)]
    return {j: c for j, c in r.items() if c}


def agonia(W, padre, todos, s):
    """La de Grace, en los huesos de Jill: como los demas gestos, cada 4 fotogramas"""
    malla, lista = de_grace()
    E, L = huesos_malla(malla), A.Lista(lista)
    cabeza = np.linalg.inv(E["Head_0"])
    hijos = {b["n"]: b["h"] for b in L.huesos}
    usa = set(E) & set(hijos)
    G = {n: (cabeza @ E[n])[:3, 3] for n in usa if n.startswith(("L_", "R_", "C_")) and np.abs((cabeza @ E[n])[:3, 3]).max() < .14}
    J = {n: (W[n][:3, 3] - W["head"][:3, 3]) * s for n in todos}
    quien = reparto(G, J)
    falta = [m for m in (CALMA, AGONIA) if not L.mot(m)]
    if falta or len(quien) < 150:
        raise ValueError("no trae la agonia (%s, %d huesos)" % (falta, len(quien)))
    m = L.mot(AGONIA)
    T = np.arange(0, min(m["fr"], 1200) + .01, 4)
    cero = np.zeros((1, 3))
    mov = lambda m, n, T: A.muestrear(m["c"][hijos[n]]["t"], T, 0) if "t" in m["c"].get(hijos[n], {}) else cero
    # sus pistas dicen cuanto se aparta cada hueso, con los ejes de la cabeza; su calma es el cero
    quieta = {n: mov(L.mot(CALMA), n, np.arange(0, L.mot(CALMA)["fr"], 10.)).mean(0) for n in G}
    D = {}
    for j, c in quien.items():
        d = sum(k * (mov(m, n, T) - quieta[n]) for n, k in c) * FUERZA + np.zeros((len(T), 3))
        if j.startswith("eyelid"):                         # el parpado resbala sobre el ojo, no lo atraviesa
            o = J["jointEyeLeft" if j.endswith("_L") else "jointEyeRight"]
            p = J[j] + d - o
            d = o + p * np.maximum(1, np.linalg.norm(J[j] - o) / np.linalg.norm(p, axis=1, keepdims=True)) - J[j]
        D[j] = d / s
    x = np.zeros((len(T), len(todos), 7))
    for i in range(len(T)):
        V = dict(W)
        for j, d in D.items():
            V[j] = W[j].copy()
            V[j][:3, 3] += d[i]
        x[i] = local(V, padre, todos)
    return m, x


def es_cara(n):
    return n not in CUELLO and not n.startswith(("l_arm", "r_arm", "l_scap", "r_scap", "l_trap", "r_trap")) and not n.startswith(QUIETOS)


def encajar(P, Q):
    """Giro, tamano y sitio que llevan P a Q. Los puntos que no siguen al resto no cuentan."""
    vale = np.ones(len(P), bool)
    for _ in range(4):
        a, b = P[vale], Q[vale]
        ma, mb = a.mean(0), b.mean(0)
        u, d, vt = np.linalg.svd((b - mb).T @ (a - ma))
        g = np.diag([1, 1, np.sign(np.linalg.det(u @ vt))])
        R = u @ g @ vt
        s = float((d * np.diag(g)).sum() / ((a - ma) ** 2).sum())
        t = mb - s * R @ ma
        e = np.linalg.norm(P @ (s * R).T + t - Q, axis=1)
        vale = e <= max(np.median(e) * 3, 1e-4)
    return R, s, t, e


def poner(jill, trozo, decir):
    """Cambia en memoria (el .blend no se guarda) los pesos de la cabeza. Devuelve lo necesario para los gestos."""
    d = del_juego()
    ruta = next((r for r in d if ".mesh." in r), None)
    if not ruta:
        raise RuntimeError("no encuentro la cara de Jill en tu RE3")
    antes, colecciones = set(bpy.data.objects), set(bpy.data.collections)
    with tempfile.TemporaryDirectory() as c:
        f = os.path.join(c, ruta.rsplit("/", 1)[1])
        with open(f, "wb") as g:
            g.write(d[ruta])
        bpy.ops.re_mesh.importfile(filepath=f, directory=c, files=[{"name": os.path.basename(f)}], loadMaterials=False, loadMDFData=False, loadShellFur=False)
    nuevos = [o for o in bpy.data.objects if o not in antes]
    re3 = next(o for o in nuevos if o.type == "ARMATURE")
    suyas = {trozo(o): o for o in jill.objects if o.type == "MESH"}
    pares = [(o, suyas[trozo(o)]) for o in nuevos if o.type == "MESH" and trozo(o) in suyas]
    P, Q, pesos = [], [], []
    for o, s in pares:
        if len(o.data.vertices) != len(s.data.vertices):
            raise RuntimeError("%s no es la misma pieza que en RE3 (%d y %d vertices)" % (trozo(o), len(s.data.vertices), len(o.data.vertices)))
        for x, l in ((o, P), (s, Q)):
            v = np.empty(len(x.data.vertices) * 3, np.float32)
            x.data.vertices.foreach_get("co", v)
            m = np.array(x.matrix_world)
            l.append(v.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3])
        n = {g.index: g.name for g in o.vertex_groups}
        pesos.append([{n[g.group]: g.weight for g in v.groups if g.weight > 0} for v in o.data.vertices])
    todo_p, todo_q = np.concatenate(P), np.concatenate(Q)
    w = [x for l in pesos for x in l]
    alto = np.array([sum(p for n, p in x.items() if n == "head" or es_cara(n) or n.startswith(QUIETOS)) > .99 for x in w])
    R, s, t, e = encajar(todo_p[alto], todo_q[alto])
    decir("CARA: tamano x%.3f, error medio %.2f mm, maximo %.2f mm" % (s, np.median(e) * 1000, e.max() * 1000))
    if np.median(e) > .0015 or not .7 < s < 1.4:
        raise RuntimeError("la cara de tu Blender no encaja con la de RE3")

    # lo que se separa cada zona del encaje general se corrige hueso a hueso
    falta = todo_q - (todo_p @ (s * R).T + t)
    arreglo = {}
    for x, f in zip(w, falta):
        for n, p in x.items():
            a = arreglo.setdefault(n, [0, np.zeros(3)])
            a[0] += p
            a[1] += p * f
    esq = next(m.object for m in next(iter(suyas.values())).modifiers if m.type == "ARMATURE")
    for o, x in pares:
        if next(m.object for m in x.modifiers if m.type == "ARMATURE") != esq:
            raise RuntimeError("la cabeza de Jill usa otro esqueleto")
    if "Head_0" not in esq.data.bones or CABEZA in esq.data.bones:
        raise RuntimeError("el esqueleto no es el esperado")
    padre = {b.name: b.parent.name if b.parent else None for b in re3.data.bones}
    huesos = [b.name for b in re3.data.bones if es_cara(b.name)]
    usan = set(huesos)                                     # el juego admite 256 huesos con peso por pieza
    for x in suyas.values():
        if trozo(x).startswith(("pl2001_", "pl2005_")):
            n = {g.index: g.name for g in x.vertex_groups}
            usan |= {n[g.group] for v in x.data.vertices for g in v.groups if g.weight > 0}
    if len(usan) > 256:
        raise RuntimeError("la cabeza usaria %d huesos y el limite es 256" % len(usan))
    sitio = {}
    for n in ["head"] + huesos:
        m = np.array(re3.matrix_world @ re3.data.bones[n].matrix_local)
        k = np.eye(4)
        k[:3, :3] = R @ m[:3, :3]
        k[:3, 3] = s * R @ m[:3, 3] + t
        if n != "head" and arreglo.get(n, [0])[0] > 1:
            k[:3, 3] += arreglo[n][1] / arreglo[n][0]
        sitio[n] = Matrix(np.linalg.inv(np.array(esq.matrix_world)) @ k)
    oculto = esq.hide_get()
    esq.hide_set(False)
    esq.hide_viewport = False
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = esq
    bpy.ops.object.mode_set(mode="EDIT")
    eb = esq.data.edit_bones
    chocan = [n for n in huesos if n in eb]
    for n in [] if chocan else ["head"] + huesos:
        b = eb.new(CABEZA if n == "head" else n)
        b.length = .01
        b.matrix = sitio[n]
        b.parent = eb["Head_0"] if n == "head" else eb[CABEZA if padre[n] in CUELLO else padre[n]]
    bpy.ops.object.mode_set(mode="OBJECT")
    esq.hide_set(oculto)
    if chocan:
        raise RuntimeError("huesos repetidos: " + ", ".join(chocan[:5]))

    for (o, x), l in zip(pares, pesos):                    # lo que era de la cabeza pasa a los huesos de la cara; cuello y hombros, como estaban
        grupos = {}
        habia = {g.index: g.name for g in x.vertex_groups}
        for v, p in zip(x.data.vertices, l):
            cara = {n: k for n, k in p.items() if es_cara(n)}
            resto = max(0, 1 - sum(cara.values()))
            suma = sum(g.weight for g in v.groups) or 1
            for g in v.groups:
                n = habia[g.group]
                cara[n] = cara.get(n, 0) + resto * g.weight / suma
            mejores = sorted(((k, n) for n, k in cara.items() if k > .002), reverse=True)[:8]
            suma = sum(k for k, _ in mejores)
            for k, n in mejores:
                grupos.setdefault(n, []).append((v.index, k / suma))
        x.vertex_groups.clear()
        for n, vs in grupos.items():
            g = x.vertex_groups.new(name=n)
            for i, k in vs:
                g.add([i], k, "REPLACE")
    base = {b.name: np.array(b.matrix_local) for b in re3.data.bones}
    for o in nuevos:
        bpy.data.objects.remove(o)
    for c in [c for c in bpy.data.collections if c not in colecciones]:
        bpy.data.collections.remove(c)
    decir("CARA: %d huesos de RE3 puestos en %d piezas" % (len(huesos), len(pares)))
    return {"huesos": huesos, "padre": padre, "base": base, "tamano": s, "gestos": {k: next((d[r] for r in d if "cmn_fce_" + v in r), None) for k, v in GESTOS.items()}}


# ---- gestos: cada hueso, respecto a su padre, en reposo + partes que se suman
GIRO90 = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.]])      # Blender tiene Z hacia arriba; el juego, Y


def rx(g):
    c, s = np.cos(g), np.sin(g)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def ry(g):
    c, s = np.cos(g), np.sin(g)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def local(W, padre, huesos):
    r = np.zeros((len(huesos), 7))
    for i, n in enumerate(huesos):
        m = np.linalg.inv(W[padre[n]]) @ W[n]
        r[i, :3], r[i, 3:] = m[:3, 3], A.deM(m[:3, :3])
    return r


def numero(n):
    """El numero con el que RE Engine nombra un hueso en los movimientos (murmur3)"""
    d, x, M = n.encode("utf-16le"), 0xFFFFFFFF, 0xFFFFFFFF
    r = lambda v, k: ((v << k) | (v >> (32 - k))) & M
    for i in range(0, len(d) & ~3, 4):
        x ^= r(int.from_bytes(d[i:i + 4], "little") * 0xCC9E2D51 & M, 15) * 0x1B873593 & M
        x = (r(x, 13) * 5 + 0xE6546B64) & M
    if len(d) & 3:
        x ^= r(int.from_bytes(d[len(d) & ~3:], "little") * 0xCC9E2D51 & M, 15) * 0x1B873593 & M
    x ^= len(d)
    x = (x ^ x >> 16) * 0x85EBCA6B & M
    x = (x ^ x >> 13) * 0xC2B2AE35 & M
    return x ^ x >> 16


def iguala(x, x0):
    """El mismo giro se puede escribir con dos signos: el del reposo"""
    x = x.copy()
    x[..., 3:] *= np.where((x[..., 3:] * x0[..., 3:]).sum(-1, keepdims=True) < 0, -1, 1)
    return x


def parpado(W, h):
    r = {}
    for s, o in (("L", "jointEyeLeft"), ("R", "jointEyeRight")):
        c = W[o][:3, 3]
        ang = lambda p: np.arctan2(p[1] - c[1], p[2] - c[2])
        for i in range(5):
            a, b = "eyelid_0%d_%s" % (i, s), "eyelid_lower_U_0%d_%s" % (i, s)
            g = ang(W[a][:3, 3]) - ang(W[b][:3, 3])
            r[a], r[b] = (rx(h * g * .88), c), (rx(-h * g * .12), c)
            if i < 4:
                r["eyelid_upper_0%d_%s" % (i, s)] = (rx(h * g * .55), c)
    return r


BOCA = (("jaw_middle", 1), ("chin_", 1), ("mouth_bottom", 1), ("lowerlip_", 1), ("tongue", 1), ("teeth", 1), ("mouth_lower", .85), ("jaw_back", .6),
        ("cheek_bottom", .45), ("upperlip_bottom", .45), ("mouth_0", .4), ("cheek_lower", .3), ("nasolabialfold_lower", .2))


def boca(W, grados):
    c = W["Teeth"][:3, 3]
    r = {}
    for n in W:
        k = next((k for p, k in BOCA if n.lower().startswith(p)), 0)
        if k:
            r[n] = (rx(np.radians(grados * k)), c)
    return r


def mirar(W, giro):
    return {o: (giro, W[o][:3, 3]) for o in ("jointEyeLeft", "jointEyeRight")}


def mover(W, D):
    r = dict(W)
    for n, (R, c) in D.items():
        m = W[n].copy()
        m[:3, :3], m[:3, 3] = R @ m[:3, :3], c + R @ (m[:3, 3] - c)
        r[n] = m
    return r


def elegir(L, golpe):
    """El movimiento que mejor vale de una lista: uno que se repita y dure"""
    r = []
    for i in dict.fromkeys(L.id):
        m = L.mot(i)
        if m and (golpe or m["fr"] >= 60):
            n = m["n"].lower()
            r.append((("loop" in n) + ("idle" in n), 0 if golpe else min(m["fr"], 1200), -i, m))
    return max(r, key=lambda x: x[:3])[3] if r else None


def gestos(cara, decir):
    """El texto que lee el mod"""
    padre, todos = cara["padre"], cara["huesos"]
    W = {n: GIRO90 @ m for n, m in cara["base"].items()}
    x0 = local(W, padre, todos)
    s = cara["tamano"]

    def parte(D):
        r = iguala(local(mover(W, D), padre, todos), x0) - x0
        r[:, :3] *= s
        return r
    p1 = parte(parpado(W, 1))
    partes = {"parpado": p1, "parpado_medio": parte(parpado(W, .5)) - p1 / 2, "boca": parte(boca(W, 7)),
              "mirar_x": parte(mirar(W, ry(np.radians(10)))), "mirar_y": parte(mirar(W, rx(np.radians(8))))}
    tiras = {}
    for nombre, d in list(cara["gestos"].items()) + [("agarre", None)]:
        if not d and nombre != "agarre":
            decir("CARA: tu RE3 no tiene el gesto", nombre)
            continue
        try:
            if nombre == "agarre":
                m, x = agonia(W, padre, todos, s)
            else:
                L = A.Lista(d)
                decir("CARA:", nombre, "|", ", ".join("%s %d" % (m["n"], m["fr"]) for m in (L.mot(i) for i in dict.fromkeys(L.id)) if m))
                m = elegir(L, nombre == "golpe")
                H = {n: numero(n) for n in todos}
                if not m or sum(h in m["c"] for h in H.values()) < 20:
                    raise ValueError("no trae los huesos de la cara")
                T = np.arange(0, min(m["fr"], 1200) + .01, 4)
                x = np.repeat(x0[None], len(T), 0)
                for i, n in enumerate(todos):
                    e = m["c"].get(H[n], {})
                    if "t" in e:
                        x[:, i, :3] = A.muestrear(e["t"], T, 0)
                    if "r" in e:
                        x[:, i, 3:] = A.muestrear(e["r"], T, 1)
            x = iguala(x, x0) - x0
            x[..., :3] *= s
            if np.abs(x[..., :3]).max() > .03:
                raise ValueError("se mueve %.0f mm, no es un gesto" % (np.abs(x[..., :3]).max() * 1000))
            if np.median(np.abs(x[..., 3:].mean(0)).max(-1)) > .03:
                raise ValueError("gira toda la cara, no es un gesto")
            if nombre != "golpe" and len(x) > 20:          # el final se funde con el principio
                k = 8
                f = (np.arange(1, k + 1) / (k + 1))[:, None, None]
                x[-k:] = x[-k:] * (1 - f) + x[0] * f
            tiras[nombre] = x
            decir("CARA: gesto %s = %s, %.1f s" % (nombre, m["n"], m["fr"] / 60))
        except Exception as e:
            decir("CARA: OJO, gesto", nombre, "sin usar:", e)
    # parpadeos que ya traen los gestos
    a, b = todos.index("eyelid_02_L"), todos.index("eyelid_lower_U_02_L")
    abierto = x0[a, 1] - x0[b, 1]
    veces = {k: int(np.diff((x[:, a, 1] - x[:, b, 1]) / s + abierto < abierto * .4, prepend=False).sum() + 1) // 2 for k, x in tiras.items()}
    decir("CARA: parpadeos de RE3", veces)
    coefs = {}
    if tiras:                                              # pocas formas sumadas en vez de cada hueso en cada momento
        X = np.concatenate(list(tiras.values())).reshape(-1, len(todos) * 7)
        peso = np.tile([1000] * 3 + [30] * 4, len(todos))
        _, d, V = np.linalg.svd(X * peso, full_matrices=False)
        k = min(24, int((np.cumsum(d ** 2) < .9995 * (d ** 2).sum()).sum()) + 1)
        for i in range(k):
            partes["f%d" % (i + 1)] = (V[i] / peso).reshape(-1, 7)
        for n, x in tiras.items():
            c = (x.reshape(len(x), -1) * peso) @ V[:k].T
            coefs[n] = {"parpadea": veces[n] > 0, "c": np.round(c, 3).tolist()}
        decir("CARA: %d formas, error %.2f mm" % (k, max(np.abs((x.reshape(len(x), -1) * peso) @ (np.eye(len(peso)) - V[:k].T @ V[:k])).max() for x in tiras.values())))
    vivos = [i for i in range(len(todos)) if any(np.abs(p[i, :3]).max() > 2e-5 or np.abs(p[i, 3:]).max() > 5e-4 for p in partes.values())]
    x0[:, :3] *= s
    r = {"version": 1, "por_segundo": 15, "huesos": [todos[i] for i in vivos], "reposo": np.round(x0[vivos], 6).tolist(), "gestos": coefs, "partes": {}}
    for n, p in partes.items():
        r["partes"][n] = [[j + 1] + np.round(p[i], 6).tolist() for j, i in enumerate(vivos) if np.abs(p[i, :3]).max() > 1e-5 or np.abs(p[i, 3:]).max() > 2e-4]
    decir("CARA: %d huesos se mueven" % len(vivos))
    return r


def comprobar(malla, leer_malla, r, decir):
    """El reposo de verdad es el del archivo que lee el juego"""
    S = leer_malla(malla)
    nombres = [S.rawNameList[i] for i in S.boneNameRemapList]
    W = {n: np.array(m.matrix, float).reshape(4, 4).T for n, m in zip(nombres, S.skeletonHeader.worldMatList)}
    padre = {n: nombres[b.boneParent] if b.boneParent >= 0 else None for n, b in zip(nombres, S.skeletonHeader.boneInfoList)}
    x = local(W, padre, r["huesos"])
    v = np.array(r["reposo"])
    x = iguala(x, v)
    decir("CARA: en el archivo del juego los huesos se separan %.2f mm y giran %.4f" % (np.abs(x - v)[:, :3].max() * 1000, np.abs(x - v)[:, 3:].max()))
    if np.abs(x - v)[:, 3:].max() > .02:
        raise RuntimeError("los huesos de la cara han salido girados")
    r["reposo"] = np.round(x, 6).tolist()
    return json.dumps(r, separators=(",", ":"))
