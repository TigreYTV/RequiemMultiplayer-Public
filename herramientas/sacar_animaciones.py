# Saca de TU RE3 y TU Requiem las animaciones para adaptar las de Jill. Solo lee los juegos; escribe C:\RE9\jill_anim_N.zip.
# Uso: blender.exe -b --python sacar_animaciones.py            (con "-- golpes" al final: patadas, motosierra, parry y mordiscos, en jill_golpes_N.zip)
# Formato .pak: gracias a REE.PAK.Tool (Ekey) y RE Asset Library (NSA Cloud).
import glob
import os
import re
import struct
import sys
import zipfile
import zlib

import numpy as np

SALIDA = os.environ.get("JILL_SALIDA", r"C:\RE9")
STEAM = os.environ.get("JILL_STEAM", r"C:\Program Files (x86)\Steam")
MAXIMO = 24 * 1024 * 1024     # por ZIP, para poder subirlos

G = "natives/stm/animation/ch/ch02/ch0200/"
J = "natives/stm/escape/character/player/pl2000/animation/"
JUEGOS = {
    "requiem": ("RESIDENT EVIL requiem BIOHAZARD requiem", [
        [G + "motbank/ch0200.motbank.4"], ["natives/stm/character/ch/ch02/ch02.refskel.8"],
        ["natives/stm/character/ch/ch02/0200/20/00/ch0200_20_00.fbxskel.8"]] + [
        [G + "motlist/ch0200_" + n + ".motlist.1047"] for n in (
            "generald", "generald_add", "generalh", "generalm", "generalm_add", "generalp", "generals",
            "handgun10h", "handgun10h_add", "handgun10hverb", "handgun10hverc", "handgun10hverd", "handgun10hverf", "handgun10hverg",
            "handgun10m", "handgun10m_add")]),
    # la version con trazado de rayos usa otros numeros: vale la que haya
    "re3": ("RE3", [
        ["natives/stm/escape/character/player/common/joint/female_joint.fbxskel." + v for v in "43"]] + [
        [J + "bank/" + n + ".motbank.3"] for n in ("barehand", "wp0000")] + [
        [J + "list/" + n + ".motlist." + v for v in ("524", "99")] for n in (
            "cmn/base_cmn_move", "cmn/cmn_move", "cmn/cmn_move_sttension", "cmn/cmn_move_stcombat", "cmn/cmn_move_cncaution",
            "cmn/cmn_move_cndanger", "cmn/base_cmn_hold", "cmn/cmn_hold", "cmn/cmn_ract", "hdg/base_hdg_move", "hdg/base_hdg_hold",
            "hdg/hdg_hold_01", "hdg/hdg_finger_01", "hdg/hdg_move_cnfine_stnormal_01", "hdg/hdg_move_cnfine_stcombat_01")]),
}

L = "natives/stm/animation/ch/ch01/ch0100/"
Z = "natives/stm/animation/ch/ch40/ch4000/grapple/ch4000g%s/motlist/ch4000g%s_pl.motlist.1047"
P = "natives/stm/gameassets/character/characterprefab/"
E = "natives/stm/escape/character/enemy/em0000/animation/list/pl/"
GOLPES = {
    "requiem": (JUEGOS["requiem"][0], [
        [L + "motbank/ch0100.motbank.4"], ["natives/stm/character/ch/ch01/ch01.refskel.8"]] + [
        [G + "motlist/ch0200_" + n + ".motlist.1047"] for n in ("attack", "damage", "damage_add", "other", "other_add", "knife00h")] + [
        [G + "facial/motlist/ch0200_10_face_" + n + ".motlist.1047"] for n in ("grapplecommon", "damage", "attack", "dead")] + [
        [L + "motlist/ch0100_" + n + ".motlist.1047"] for n in (
            "attack", "damage", "other", "otherchainsaw", "otherchainsaw_add", "chainsaw00h", "chainsaw00m", "chainsaw00m_add", "chainsaw00damage")] + [
        [P + "cp_a%s/cp_a%s00/userdata/cp_a%s00%s.user.3" % (q, q, q, n)] for q in "01" for n in ("attackconfiguration", "attackhit")] + [
        [Z % (n, n)] for n in ("0002", "0010", "0015", "0016", "0035", "0036", "0045", "0046", "0050", "0055", "0060")]),
    "re3": ("RE3", [[J + "list/" + n + ".motlist." + v for v in ("524", "99")] for n in (
        "cmn/base_cmn_damg", "cmn/cmn_damg", "cmn/base_cmn_ract", "mle/base_mle_hold", "mle/mle_hold_01")] + [
        [E + n + ".motlist." + v for v in ("524", "99")] for n in ("em0000_es_pl_bite", "em0000_pl_male", "em0000_es_pl20_facial", "em0000_pl20_facial")]),
}


def murmur(texto):
    d = texto.encode("utf-16-le")
    h, T = 0xFFFFFFFF, 0xFFFFFFFF

    def mezcla(k):
        k = k * 0xCC9E2D51 & T
        return ((k << 15 | k >> 17) & T) * 0x1B873593 & T
    n = len(d) // 4 * 4
    for i in range(0, n, 4):
        h ^= mezcla(int.from_bytes(d[i:i + 4], "little"))
        h = ((h << 13 | h >> 19) & T) * 5 + 0xE6546B64 & T
    if len(d) > n:
        h ^= mezcla(int.from_bytes(d[n:], "little"))
    h ^= len(d)
    h = (h ^ h >> 16) * 0x85EBCA6B & T
    h = (h ^ h >> 13) * 0xC2B2AE35 & T
    return h ^ h >> 16


def clave(ruta):
    return murmur(ruta.lower()), murmur(ruta.upper())


PAK_N = 159698812988050218931858239943049262341923379380497049607963099060350749796841519254496552755248247329341478707377115125501762531718759783782383570809803402506531457975457952012594520782163709189669755418441371452643663587642874518466328131049057000622627886084167490189664122550047644173530214666260708854653
DATO_N = 1568686865054570187863272147082498742496103300192247296268169267816005687059
DATO_E = 509867534609654097950522059535285117929468839027994234503264598402576925376


def abrir_tabla(tabla, llave):
    k = np.frombuffer(pow(int.from_bytes(llave, "little"), 65537, PAK_N).to_bytes(128, "little"), np.uint8).astype(np.int64)
    i = np.arange(len(tabla), dtype=np.int64)
    return (np.frombuffer(tabla, np.uint8) ^ ((i + k[i % 32] * k[i % 29]) & 255).astype(np.uint8)).tobytes()


def abrir_dato(d):
    total = struct.unpack_from("<q", d)[0]
    r = bytearray()
    for i in range(8, 8 + (len(d) - 8) // 128 * 128, 128):
        k = pow(int.from_bytes(d[i:i + 64], "little"), DATO_E, DATO_N)
        r += (int.from_bytes(d[i + 64:i + 128], "little") // k).to_bytes(64, "little")[:8]
    return bytes(r[:total])


def indice(pak, buscadas):
    """{clave: (sitio, tamano, compresion, cifrado)} de lo buscado en un .pak"""
    with open(pak, "rb") as f:
        cab = f.read(16)
        if len(cab) < 16 or cab[:4] != b"KPKA" or cab[4] != 4:
            return {}
        rasgos, n = struct.unpack_from("<HI", cab, 6)
        tabla = f.read(48 * n)
        if rasgos >> 3 & 1:
            f.seek((4 if rasgos >> 4 & 1 else 0) + (9 if rasgos >> 2 & 1 else 0), 1)
            tabla = abrir_tabla(tabla, f.read(128))
    t = np.frombuffer(tabla, np.dtype([("h", "<u8"), ("sitio", "<u8"), ("hecho", "<u8"), ("suelto", "<u8"), ("at", "<u8"), ("suma", "<u8")]))
    quiero = {b << 32 | a: (a, b) for a, b in buscadas}
    r = {}
    for e in t[np.isin(t["h"], np.array(list(quiero), np.uint64))]:
        at = int(e["at"])
        if at >> 24 & 255:
            print("ANIM: AVISO, archivo a trozos en", os.path.basename(pak))
            continue
        r[quiero[int(e["h"])]] = (int(e["sitio"]), int(e["hecho"]), at & 15, at >> 16 & 255)
    return r


def leer(pak, sitio, tamano, compresion, cifrado):
    with open(pak, "rb") as f:
        f.seek(sitio)
        d = f.read(tamano)
    if cifrado:
        d = abrir_dato(d)
    if compresion == 1:
        return zlib.decompress(d, -15)
    if compresion == 2:
        import zstandard
        return zstandard.ZstdDecompressor().decompressobj().decompress(d)
    return d


def carpeta_juego(nombre):
    sitios = [STEAM]
    try:
        with open(os.path.join(STEAM, "steamapps", "libraryfolders.vdf"), encoding="utf-8", errors="replace") as f:
            sitios += [s.replace("\\\\", "\\") for s in re.findall(r'"path"\s+"([^"]+)"', f.read())]
    except OSError:
        pass
    for s in sitios:
        c = os.path.join(s, "steamapps", "common", nombre)
        if os.path.isfile(os.path.join(c, "re_chunk_000.pak")):
            return c


def sacar(juego):
    nombre, listas = JUEGOS[juego]
    c = carpeta_juego(nombre)
    if not c:
        print("ANIM: NO ENCUENTRO", nombre)
        return
    print("ANIM: leyendo", c, flush=True)
    paks = sorted(glob.glob(os.path.join(glob.escape(c), "*.pak")), key=lambda p: ("patch_" in os.path.basename(p), p))
    rutas = {clave(r): r for l in listas for r in l}
    donde = {}
    for p in paks:                                         # el parche mas nuevo manda
        try:
            donde.update({k: (p,) + v for k, v in indice(p, rutas).items()})
        except Exception as e:
            print("ANIM: AVISO, no se pudo leer", os.path.basename(p), e)
    for l in listas:
        r = next((x for x in l if clave(x) in donde), None)
        if not r:
            print("ANIM: FALTA", juego, l[0].rsplit("/", 1)[1])
            continue
        try:
            yield juego + "/" + r, leer(*donde[clave(r)])
        except Exception as e:
            print("ANIM: FALLO", r.rsplit("/", 1)[1], repr(e))


def main(juegos=JUEGOS, nombre="jill_anim"):
    global JUEGOS
    JUEGOS = juegos
    os.makedirs(SALIDA, exist_ok=True)
    for v in glob.glob(os.path.join(SALIDA, nombre + "_*.zip")):
        os.remove(v)
    z, n, bien = None, 0, 0
    for juego in JUEGOS:
        for ruta, d in sacar(juego):
            hueco = len(zlib.compress(d, 6))
            if z is None or lleno + hueco > MAXIMO:
                if z:
                    z.close()
                n, lleno = n + 1, 0
                z = zipfile.ZipFile(os.path.join(SALIDA, "%s_%d.zip" % (nombre, n)), "w", zipfile.ZIP_DEFLATED)
            z.writestr(ruta, d)
            lleno += hueco
            bien += 1
    if z:
        z.close()
    for i in range(1, n + 1):
        p = os.path.join(SALIDA, "%s_%d.zip" % (nombre, i))
        print("ANIM: creado %s (%.1f MB)" % (p, os.path.getsize(p) / 1048576))
    print("ANIM: %s, %d de %d archivos" % ("LISTO" if bien else "FALLO", bien, sum(len(l) for _, l in JUEGOS.values())))


if __name__ == "__main__":
    main(GOLPES, "jill_golpes") if "golpes" in sys.argv else main()
