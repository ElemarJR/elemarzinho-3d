"""Elemarzinho • Fight Zero. Gera a partir de curvas e medidas dos quadros do vídeo."""

import os
import sys
from math import cos, pi, radians, sin
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else sys.argv[1:]
dest = Path(args[0] if args else "saida").resolve()
dest.mkdir(parents=True, exist_ok=True)
samples = int(os.getenv("SAMPLES", "12"))
qs = [199, 315, 181, 589, 703]
poses = {181: "Susto", 199: "Sorriso", 315: "Impacto", 589: "Mergulho", 703: "Fecho"}
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
s.render.engine = "CYCLES"
s.cycles.samples = samples
s.cycles.use_denoising = True
s.render.film_transparent = True
s.render.resolution_percentage = 100
s.render.image_settings.file_format = "PNG"
s.view_settings.view_transform = "Standard"
s.view_settings.exposure = -0.185
s.world = bpy.data.worlds.new("Luz ambiente")
s.world.color = (0.258, 0.261, 0.305)
# Coordenadas de desenho. X horizontal, Y vertical e Z para a frente.
U = 1 / 250
C = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)


def xyz(p):
    return Vector(C @ np.array(p) * U)


def rmat(yaw=0, pitch=0, roll=0):
    a, b, c = map(radians, (yaw, pitch, roll))
    return (
        np.array([[cos(c), -sin(c), 0], [sin(c), cos(c), 0], [0, 0, 1]])
        @ np.array([[1, 0, 0], [0, cos(b), -sin(b)], [0, sin(b), cos(b)]])
        @ np.array([[cos(a), 0, sin(a)], [0, 1, 0], [-sin(a), 0, cos(a)]])
    )


def rgba(col):
    return [((int(col[i : i + 2], 16) / 255 + 0.055) / 1.055) ** 2.4 for i in (0, 2, 4)] + [1.0]


mats = {}


def mat(name, color, rough=0.57, glow=0, paint=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    mats[name] = m
    nd = m.node_tree.nodes
    bs = nd.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = rgba(color)
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Specular IOR Level"].default_value = 0.26
    m.diffuse_color = rgba(color)
    if glow:
        bs.inputs["Emission Color"].default_value = rgba(color)
        bs.inputs["Emission Strength"].default_value = glow
    if paint:
        n = nd.new("ShaderNodeVertexColor")
        n.layer_name = "Cor"
        m.node_tree.links.new(n.outputs[0], bs.inputs["Base Color"])
    return m


mat("Pele", "ef9975", 0.45, paint=True)
mat("Pêssego", "f09a77")
mat("Osso", "fff8f4", 0.4, 0.042, paint=True)
mat("Boca", "591d1b", 0.9)
mat("Sombra", "903f2f")
mat("Narinas", "7d3025")
mat("Armação", "090811", 0.325)
mat("Aço", "ded1c5", 0.26)
mat("Sobrancelha", "61331f", 0.73)
mat("Esclera", "f9f1ef", 0.42, 0.057)
mat("Verde", "ffffff", 0.37, paint=True)
mat("Pupila", "090c10", 0.24)
mat("Luz", "ffffff", 0.15, 0.8)
allmesh = {}
stage = {}
group = "Cabeca"


def normalize(x):
    return x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-9)


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def G(x, w):
    return np.exp(-((x / w) ** 2))


def spline(x, keys):
    # Interpolação cúbica com inclinações limitadas nas mudanças de direção.
    k = np.asarray(keys, float)
    t = k[:, 0]
    y = k[:, 1]
    i = np.clip(np.searchsorted(t, x) - 1, 0, len(t) - 2)
    h = t[i + 1] - t[i]
    d = np.diff(y) / np.diff(t)
    m = np.r_[d[0], np.where(d[1:] * d[:-1] > 0, 2 * d[1:] * d[:-1] / (d[1:] + d[:-1] + 1e-12), 0), d[-1]]
    u = np.clip((x - t[i]) / h, 0, 1)
    v = 1 - u
    return (
        y[i] * v * v * (1 + 2 * u)
        + y[i + 1] * u * u * (1 + 2 * v)
        + u * v * h * (v * m[i] - u * m[i + 1])
    )


def skin(x):
    return np.broadcast_to(np.array(rgba("fc9878")[:3]), np.shape(x) + (3,)).copy()


def grid(name, pts, material, wrap=False, loop=False, col=None, flip=False):
    pts = np.array(pts, float)
    m, n = pts.shape[:2]
    assert np.isfinite(pts).all(), name
    v = (pts.reshape(-1, 3) @ C.T * U).astype("f")
    if name in allmesh:
        ob = allmesh[name]
        if np.max(np.abs(stage[name] - v)) > 1e-7:
            if ob.data.shape_keys is None:
                ob.shape_key_add(name="Base")
            key = ob.shape_key_add(name=poses[q], from_mix=False)
            key.data.foreach_set("co", v.ravel())
        return ob
    i, j = np.indices((m - int(not loop), n - int(not wrap)))
    l = (i + 1) % m
    k = (j + 1) % n
    f = np.stack([i * n + j, i * n + k, l * n + k, l * n + j], -1).reshape(-1, 4)
    if flip:
        f = f[:, ::-1]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v.tolist(), [], f.tolist())
    me.update()
    me.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
    me.materials.append(mats[material])
    if col is not None:
        c = np.clip(np.asarray(col).reshape(-1, 3), 0, 1)
        assert len(c) == len(v), name
        me.color_attributes.new(name="Cor", type="FLOAT_COLOR", domain="POINT").data.foreach_set(
            "color", np.c_[c, np.ones(len(v))].astype("f").ravel()
        )
    ob = bpy.data.objects.new(name, me)
    s.collection.objects.link(ob)
    allmesh[name] = ob
    stage[name] = v
    ob["osso"] = group
    return ob


def ball(name, p, r, material, R=None, n=32):
    a, b = np.meshgrid(
        np.arange(n) * 2 * pi / n, np.linspace(-pi / 2 + 0.0001, pi / 2 - 0.0001, n // 2 + 1)
    )
    pt = np.stack([np.sin(a) * np.cos(b), np.sin(b), np.cos(a) * np.cos(b)], -1) * r
    if R is not None:
        pt = pt @ R.T
    return grid(name, pt + p, material, True)


def tube(name, path, r, material, axis=(0, 0, 1), loop=False, n=12, ratio=1):
    path = np.array(path)
    t = normalize(np.roll(path, -1, 0) - np.roll(path, 1, 0))
    if not loop:
        t[0] = normalize(path[1] - path[0])
        t[-1] = normalize(path[-1] - path[-2])
    u = normalize(np.cross(axis, t))
    v = normalize(np.cross(t, u))
    a = np.arange(n) * 2 * pi / n
    rings = u[:, None] * np.cos(a)[None, :, None] + v[:, None] * np.sin(a)[None, :, None] * ratio
    return grid(
        name,
        path[:, None] + rings * np.broadcast_to(r, (len(path),))[:, None, None],
        material,
        True,
        loop,
    )


def path3(points, n=36):
    t = np.linspace(0, len(points) - 1, n)
    return np.stack([spline(t, list(enumerate(col))) for col in zip(*points)], -1)


# Medidas em uma escala comum à vista frontal. As curvas da mandíbula, da testa
# e da nuca são independentes. A abertura da boca segue dois anéis labiais.
width = [
    (-85, 0.1),
    (-84, 9.3),
    (-81, 18.4),
    (-77, 25.9),
    (-71, 32.9),
    (-65, 40.1),
    (-53, 49.02),
    (-38, 55.3),
    (-22, 59.1),
    (-4, 61),
    (14, 62.8),
    (27, 62.4),
    (42, 59),
    (58, 52),
    (70, 42),
    (80, 27),
    (85, 13),
    (86, 6.1),
    (86.3, 0.1),
]
front = [
    (-85, 33),
    (-83, 44),
    (-79, 49),
    (-72, 55.7),
    (-63, 62.1),
    (-53, 66.1),
    (-43, 68.6),
    (-30, 71),
    (-13, 71),
    (1, 67),
    (14, 68.4),
    (28, 68),
    (44, 63),
    (58, 55),
    (70, 45),
    (80, 29),
    (85, 14),
    (86, 7),
    (86.3, 1),
]
back = [
    (-85, 33),
    (-81, 7),
    (-71, -19),
    (-58, -36),
    (-44, -47.1),
    (-27, -57.8),
    (-8, -66),
    (9, -71),
    (23, -72),
    (38, -69),
    (55, -61),
    (70, -48),
    (80, -30),
    (85, -12),
    (86.3, 1),
]
# A expressão só altera os tecidos do rosto.
# meia largura da boca, altura central, elevação do canto, abertura, sorriso
gestos = {
    199: (36.4, -46, 15.7, 11.5, 1),
    181: (18.9, -49.5, -2.36, 4.04, 0),
    315: (41.8, -45.7, 3.7, 27.2, 0.58),
    589: (38, -43, 17, 16.4, 1),
    703: (24.4, -48, 8.55, 1.58, 0.23),
}


def labios(x):
    w, h, up, g, _sm = gestos[q]
    u = np.abs(x) / w
    f = np.clip(u, 0, 1)
    fall = smooth(1.65, 0.95, u)
    m = h + up * f**2.1 * fall
    gap = g * np.maximum(0, 1 - f**2.2) ** 0.86
    if q == 315:
        gap = g * (0.72 + 0.51 * f * f) * np.maximum(0, 1 - f**6) ** 0.36
        m = h + (up * f**1.88 + 2.16 * G(f - 0.75, 0.34)) * fall
    return m, gap


def volume(x, y):
    w, h, up, _g, sm = gestos[q]
    a = np.abs(x)
    u = np.clip(x / np.maximum(0.01, spline(y, width)), -1, 1)
    f = spline(y, front)
    b = spline(y, back)
    z = (f + b) / 2 + (f - b) / 2 * np.sqrt(np.maximum(0, 1 - u * u))
    # Órbitas, ponte nasal, asas e ponta integradas na face.
    e = ((a - 25) / 17) ** 2 + ((y - 1) / 13) ** 2
    z += (
        -9.3 * np.exp(-e)
        - 4.8 * G(a - 18.6, 10.8) * G(y, 10)
        + 11.2 * G(a - 37.4, 7.6) * G(y, 13.7)
        + 3 * G(a - 25, 18) * G(y - 16, 7)
    )
    z += (
        7 * G(x, 8.4) * G(y + 10, 19)
        + 9.25 * G(x, 15.8) * G(y + 23, 12.1)
        + 6.3 * G(a - 11, 5.81) * G(y + 25, 7.5)
        + 2.85 * G(x, 12.8) * G(y + 26, 9.68)
    )
    z -= 3.4 * G(x, 13) * G(y + 33, 3.55)
    z += 2.35 * G(x, 13.2) * G(y + 26.8, 6.6) + 1.61 * G(x, 12.9) * G(y + 23.1, 8.5)
    z += (6.2 + sm * 5.9) * G(a - 39, 15) * G(y + 23 - sm * 3, 12.3)
    z -= (sm * 6.6 + (4.05 if q == 315 else 0)) * G(a - w, 6.5) * G(y - h - up, 6.2)
    z += 1.42 * G(a, 17) * G(y + 66, 8) + 2.93 * G(a - 32, 15) * G(y + 37, 18)
    return z


def face():
    w, h, _up, _g, sm = gestos[q]
    # Entre os polos e a boca, a latitude é redistribuída em torno do sorriso.
    u = np.arange(208) * 2 * pi / 208
    a = np.sin(u)
    c = np.cos(u)
    # A mesma coluna da malha acompanha o canto da boca em cada expressão.
    ang = np.arctan2(a, c)
    alvo = 0.826 if q == 315 else np.arcsin(w / spline(h, width))
    control = 0.774
    novo = np.sign(ang) * spline(np.abs(ang), [(0, 0.0), (control, alvo), (1.49, 1.49), (np.pi, np.pi)])
    delta = novo - ang
    xf = np.sin(novo) * spline(h, width)
    mid, gap = labios(xf)
    fade = smooth(0, 0.5, c)
    mid = h + (mid - h) * fade
    gap = gap * fade + 0.047 + 1.14 * (1 - smooth(w + 10, w + 4, np.abs(xf)) * fade)
    lower = mid - gap * 0.5
    upper = mid + gap * 0.5
    v = np.linspace(0, 1, 65)[:, None]
    ylo = -85 + (lower + 85) * np.sin(pi / 2 * v)
    yhi = 86.3 - (86.3 - upper) * np.cos(pi / 2 * np.linspace(0, 1, 121)[:, None])
    y = np.vstack((ylo, yhi))
    # Anéis junto aos lábios partilham as mesmas abscissas.
    d = np.vstack((lower - ylo, yhi - upper))
    alpha = u + delta * G(d, 23)
    a = np.sin(alpha)
    c = np.cos(alpha)
    x = spline(y, width) * a
    fade = smooth(0, 0.5, c)
    x += 0.22 * (xf - x) * G(d, 18) * smooth(0.22, 0.75, c)
    f = spline(y, front)
    b = spline(y, back)
    z = (f + b) / 2 + (f - b) / 2 * c
    u = np.clip(x / spline(y, width), -1, 1)
    z += fade * (volume(x, y) - ((f + b) / 2 + (f - b) / 2 * np.sqrt(1 - u * u)))
    z += 0.5 * (f - b) * (np.sqrt(1 - u * u) - np.abs(c)) * smooth(0.25, 0.4, c)
    mask = smooth(w + 3, w - 3, np.abs(x)) * fade
    z += mask * (
        (0.34 if q in (703, 181) else 1.01) * G(d - 2.8, 2.0)
        - (0.76 if q in (703, 181) else 2.5) * G(d, 1.56)
    )
    earshade = G(np.abs(x) - 56, 8) * G(y + 18, 23) * smooth(28, -6, z)
    col = skin(y)
    col -= np.stack([0.024, 0.085, 0.053]) * (G(np.abs(x) - 38, 18) * G(y + 22, 12) * fade)[..., None]
    arco = y - 30 + 3.2 * G(x, 16) - 2.8 * G(np.abs(x) - 33, 13)
    col *= (
        1
        - (
            (
                0.323 * G(arco, 1.43)
                + 0.256 * G(arco - 6, 1.5)
                - 0.085 * G(arco + 1.46, 1.17)
                - 0.07 * G(arco - 7.4, 1.11)
            )
            * fade
            * smooth(48, 32, np.abs(x))
        )[..., None]
    )
    col *= (
        1
        - (
            0.245 * earshade
            + 0.48 * G(y + 1, 14) * G(np.abs(x) - 25, 18) * fade
            + 0.257 * G(y + 30.2, 3.7) * G(x, 16) * fade
        )[..., None]
    )
    col *= 1 - (G(d, 2.75) * mask)[..., None] * np.array([0.25, 0.49, 0.43])
    col *= 1 - (0.035 * G(np.abs(x) - w, 4.8) * G(d, 2.62) * fade * sm)[..., None]
    col *= 1 - (0.188 * G(y + 31.1, 3.95) * G(x, 15.25) * fade)[..., None]
    col += (0.167 * G(y + 22, 5.7) * G(x, 7.2) * fade)[..., None] * [0.7, 0.51, 0.32]
    col *= 1 - (0.19 * G(y + 25, 5.72) * G(np.abs(x) - 15, 2.9) * fade)[..., None]
    orb = G(np.abs(x) - 24, 19.4) * G(y, 16.8) * fade
    col *= (
        1
        - (0.205 * orb + 0.235 * G(np.abs(x) - 25, 20) * G(y + 19, 4.6) * fade + 0.226 * G(y + 82, 11))[
            ..., None
        ]
    )
    col *= 1 - (0.094 * G(np.abs(x) - 34, 12) * G(y + 33, 8) * fade)[..., None]
    col *= 1 - (G(y + 65, 3) * G(x, 18) * fade)[..., None] * 0.11
    # Corte real no interior da boca. A faixa liga os dois lábios por dentro.
    pts = np.stack([x, y, z], -1)
    roof = pts[65]
    floor = pts[64]
    deep = mask[64, :, None] * np.array([0, 0, 17])
    p0 = floor - deep
    p1 = roof - deep
    # Fora da abertura, os dois anéis de suporte acompanham a face.
    blend = mask[64, :, None]
    p0 = (1 - blend) * (floor * 0.67 + roof * 0.33) + blend * p0
    p1 = (1 - blend) * (floor * 0.33 + roof * 0.67) + blend * p1
    pts = np.concatenate((pts[:65], [p0, p1], pts[65:]))
    co = col[64] * (1 - mask[64, :, None]) + np.array(rgba("441411")[:3]) * mask[64, :, None]
    col = np.concatenate((col[:65], [co, co], col[65:]))
    grid("Rosto", pts, "Pele", True, col=col)
    for side in [-1, 1]:
        x = side * 8.51
        y = -29.19
        ball(
            "Narina" + str(side),
            [x, y, volume(x, y) - 0.38],
            [2.2, 0.78, 0.86],
            "Narinas",
            rmat(0, 0, side * 12),
            20,
        )
    # Arcadas curvas com bordas arredondadas e leve separação dos incisivos.
    for sign in [-1, 1]:
        x = np.linspace(-38 if q == 315 else -29, 38 if q == 315 else 29, 145)
        a = np.abs(x)
        sep = G(np.sin(pi * x / 8.6), 0.195)
        top = sign == 1
        edge = (-50.6 if q == 315 else -48 if q != 589 else -46) + (
            0.0087 if q == 315 else 0.00755
        ) * x * x
        edge += sign * (0.29 + sep * 0.37) + 0.11 * np.sin(x * 0.39)
        edge += sign * (8 if q in (181, 703) else 0)
        section = np.array(
            [
                [14, -4],
                [13, -1],
                [11, -0.28],
                [6, 0],
                [1.1, -0.14],
                [0.37, -0.41],
                [0, -1.05],
                [0.3, -3],
                [1, -4.2],
                [13, -5],
            ]
        )
        y = edge + sign * section[:, 0:1]
        z = (
            (50 if q in (181, 703) else 60.1)
            - (0.0142 if q == 315 else 0.0124) * x * x
            + section[:, 1:2]
            - 0.48 * sep
            - (0 if top else 1.13)
        )
        tooth = (
            np.array(rgba("faf4ec")[:3])
            * (
                1
                - 0.117 * sep
                - 0.352 * (a / 33) ** 3
                - 0.106 * G(section[:, 0:1], 0.92)
                - 0.198 * smooth(2, 12, section[:, 0:1])
            )[..., None]
        )
        grid(
            "Dentes" + str(sign),
            np.stack([np.broadcast_to(x, y.shape), y, z], -1),
            "Osso",
            loop=True,
            flip=not top,
            col=tooth,
        )


def orelha(side):
    # Pavilhão contínuo, com concha côncava e hélice enrolada na parte externa.
    t, r = np.meshgrid(np.arange(64) * 2 * pi / 64, np.linspace(0.002, 1, 31))
    v = r * np.sin(t)
    u = r * np.cos(t)
    x = 63.4 + 6.1 * G(r - 0.79, 0.215) - 2.7 * G(r, 0.47) + 3.53 * G(v + 0.67, 0.32) - 2.6 * r**3
    x += 7.25 * G(r - 0.449, 0.16) * smooth(-0.4, 0.024, v) - 3 * G(u - 0.11, 0.386) * G(v + 0.14, 0.26)
    x += 7.75 * G(u - 0.69, 0.32) * G(v + 0.235, 0.265)
    y = -12.4 + 20.5 * v - 2.58 * G(u + 0.15, 0.68) * G(v + 0.9, 0.57)
    z = (
        -10.5
        + 16.8 * u
        - 4.1 * v
        + 1.71 * G(v + 0.67, 0.37)
        + 2.74 * G(r - 0.436, 0.126) * smooth(-0.78, 0.01, v)
    )
    x += 4.62 * v - 8.88 * u - 4.15 + 1.4 * G(r - 0.49, 0.13) * smooth(-0.64, 0.19, v)
    col = skin(x) * (1 - 0.58 * G(r, 0.49)[..., None])
    col[..., 1:] *= (0.89 - 0.42 * G(r, 0.62))[..., None]
    # Face interna do pavilhão fechada até a raiz.
    pt = np.stack([side * x, y, z], -1)
    base = pt[-1].copy()
    raiz = np.array([side * 49, -13, -13.5])
    curva = np.linspace(0, np.pi / 2, 11)[1:, None, None]
    pele = base[None] + (raiz - base[None]) * (1 - np.cos(curva))
    pele[:, :, 0] -= side * 6.6 * np.sin(2 * curva[:, :, 0])
    pele[:, :, 2] -= 2.4 * np.sin(2 * curva[:, :, 0])
    pt = np.concatenate([pt, pele])
    col = np.concatenate([col, np.repeat(col[-1:], len(curva), 0)])
    grid("Orelha" + str(side), pt, "Pele", True, col=col, flip=side < 0)


def olho(side):
    name = str(side)
    center = np.array([24.52 * side, 1.02, 54.3 if q == 315 else 51.08])
    radius = 14.16
    ball("Globo" + name, center, [radius] * 3, "Esclera", n=52)
    az, el = {181: (1, -5), 199: (1, -1), 315: (-10, 16), 589: (18, 21), 703: (-7, 11)}[q]
    rot = rmat(az - side * (6 if q == 703 else 2), el)
    # Íris de geometria independente, sobre uma calota do globo.
    a, r = np.meshgrid(np.arange(96) * 2 * pi / 96, np.linspace(0.001, 1, 15))
    t = r * 6.52
    iris = np.stack([np.cos(a) * t, np.sin(a) * t, np.sqrt((radius + 0.12) ** 2 - t * t)], -1) @ rot.T
    cor = (
        np.array(rgba("427449")[:3])
        * (0.93 + 0.15 * np.sin(45 * a + 0.8 * np.cos(8 * r)) - 0.24 * np.sin(a))[..., None]
    )
    cor *= 1 - 0.79 * smooth(0.8, 0.994, r)[..., None]
    grid("Íris verde" + name, center + iris, "Verde", True, col=cor, flip=True)
    ball("Pupila" + name, center + rot @ np.array([0, 0, 13.77]), [4.13, 4.13, 0.8], "Pupila", rot, 32)
    ball("Brilho" + name, center + rot @ np.array([-2.1, 2.85, 13.98]), [1.1, 1.1, 0.52], "Luz", rot, 16)
    # A pálpebra fecha sobre a esfera e se funde à órbita.
    for sign in [-1, 1]:
        t, v = np.meshgrid(np.linspace(-1, 1, 61), np.linspace(0, 1, 14))
        u = 17.26 * t
        h = {181: (10.16, 8.43), 199: (7.51, 6.61), 315: (10.2, 9.74), 589: (11.65, 10.6), 703: (6.5, 6)}[
            q
        ][sign < 0]
        edge = sign * h * np.maximum(0, 1 - t * t) ** 0.56 + side * t * (2.46 if q == 199 else 0.76)
        y = edge + sign * (19.8 - np.abs(edge)) * v
        globe = np.sqrt(np.maximum(0, (radius + 0.34) ** 2 - u * u - y * y)) + center[2]
        x = u + center[0]
        y += center[1]
        surf = volume(x, y)
        z = surf - 0.75 + ((globe - surf + 1.7) + np.sqrt((globe - surf + 1.7) ** 2 + 6)) * 0.5
        z += 0.79 * G(v - 0.145, 0.24) - 1.25 * smooth(0.65, 0.99, v)
        z -= 2.64 * smooth(0.82, 1, abs(t)) + 2.2 * smooth(0.73, 0.98, v)
        col = skin(x) * (1 - (0.26 * G(v, 0.125) + 0.223 * G(v, 0.53))[..., None])
        grid("Pálpebra" + str(sign) + name, np.stack([x, y, z], -1), "Pele", col=col, flip=sign < 0)
    t, v = np.meshgrid(np.linspace(0, 1, 53), np.linspace(0, pi, 10))
    a = 9 + 35 * t
    height = {
        181: (22.1, 19.7, 8.4),
        199: (6, 16, 6.15),
        315: (10, 13, 11.7),
        589: (16, 20, 11.8),
        703: (24, 23, 9),
    }[q]
    y = height[0] * (1 - t) + height[1] * t + height[2] * np.sin(pi * t)
    if q == 199:
        y += side * 1.8 * np.sin(pi * t) - 1.7 * (1 - t)
    y += np.cos(v) * (4.02 - 1.75 * t) * np.sin(pi * t) ** 0.29
    x = side * a
    z = volume(x, y) + 0.25 + np.sin(v) * 0.88
    grid("Sobrancelha" + name, np.stack([x, y, z], -1), "Sobrancelha", flip=side > 0)


def oculos():
    for side in [-1, 1]:
        t = np.arange(92) * 2 * pi / 92
        shape = lambda v: np.sign(v) * abs(v) ** 0.64
        v = shape(np.sin(t))
        u = shape(np.cos(t))
        x = side * (25.35 + 21.9 * u * (1 + 0.087 * v))
        y = -3.3 + 16.52 * v + 1.4 * u
        z = 79.8 - 0.00653 * x * x
        tube(
            "Aro" + str(side),
            np.stack([x, y, z], -1),
            2.71 + 1.4 * smooth(-0.2, 1, v),
            "Armação",
            loop=True,
            n=16,
            ratio=1.18,
        )
        path = path3(
            [
                [side * 44, 12, 66],
                [side * 52, 13, 62],
                [side * 58, 13, 50],
                [side * 62, 12.4, 14],
                [side * 62, 11, -17],
                [side * 62, 6, -24],
            ]
        )
        tube(
            "Haste" + str(side),
            path,
            np.linspace(4.3, 2.2, len(path)),
            "Armação",
            axis=(1, 0, 0),
            ratio=0.76,
        )
        ball("Rebite" + str(side), [side * 48, 12, 66.9], [1.15, 1.2, 1.25], "Aço", n=14)
        ball("Rebite lateral" + str(side), [side * 60, 13, 50], [1, 1, 1], "Aço", n=12)
    tube(
        "Ponte", path3([[-11, 11, 77], [-5, 8, 78], [0, 7, 78], [5, 8, 78], [11, 11, 77]]), 4.2, "Armação"
    )


def modelar():
    face()
    for side in [-1, 1]:
        orelha(side)
        olho(side)
    oculos()


centros = {
    181: (212, 179, 1, 2.8, 0, 1),
    199: (212, 179, 1.5, 2.6, 2.7, 1),
    315: (291, 173, 60.4, 5, -2.4, 0.936),
    589: (260, 102, 36, -7.4, -22.6, 0.644),
    703: (258, 145, 19.7, 6.9, -6.1, 0.819),
}


def luz(name, xyz0, energy, size, color):
    d = bpy.data.lights.new(name, "AREA")
    d.energy = energy
    d.shape = "DISK"
    d.size = size
    d.color = color
    l = bpy.data.objects.new(name, d)
    s.collection.objects.link(l)
    l.location = xyz(xyz0)
    l.rotation_euler = (-l.location).to_track_quat("-Z", "Y").to_euler()


luz("Preenchimento", [-45, -20, 700], 39, 4.2, (1, 0.925, 0.89))
luz("Janela", [-350, 570, 660], 146, 2.05, (1, 0.89, 0.84))
luz("Reflexo", [540, 180, 365], 54, 3, (1, 0.89, 0.85))
luz("Topo", [430, 650, -460], 194, 2.42, (1, 0.79, 0.54))
luz("Contorno", [-500, 250, -600], 75, 2.6, (0.68, 0.75, 1))


def camera(q):
    data = bpy.data.cameras.new(poses[q])
    o = bpy.data.objects.new(poses[q], data)
    s.collection.objects.link(o)
    data.type = "ORTHO"
    data.ortho_scale = 206 * U
    o.location = xyz((0, 0, 1000))
    o.rotation_euler = (pi / 2, 0, 0)
    s.camera = o
    return o


# Novo corpo. Pontos de articulação medidos nas vistas, com profundidade estimada.
# As posições são convertidas em metros antes da criação do esqueleto.
mat("Camiseta", "33313e", 0.89)
mat("Costura", "403e4c", 0.92)
mat("Jeans", "171a2b", 0.88)
mat("Pesponto", "775c4e", 0.8)
mat("Tênis", "201d25", 0.58)
mat("Cadarço", "333039", 0.63)
mat("Borracha", "eee8e2", 0.72)
mat("Marcador", "221c29", 0.34)
mat("Ouro", "ef9c27", 0.28)
mat("Detalhe", "ffbc41", 0.33)
mat("Barra", "262330", 0.79)
# Bacia, base da nuca, giro do tronco, braços, pernas, marcador.
# Cada braço parte do ombro e passa pelo cotovelo até o centro da mão.
plans = {
    199: (
        (212, 333, -63),
        (213, 242, -20),
        5,
        [
            ((169, 249, -17), (144, 298, 21), (186, 322, 72)),
            ((259, 244, -26), (284, 274, 7), (254, 315, 59)),
        ],
        [
            ((187, 339, -52), (161, 389, 9), (153, 357, -85), 44, -84),
            ((241, 334, -64), (262, 332, 41), (257, 398, -32), 55, 0),
        ],
        ((152, 347, 74), (256, 296, 47)),
    ),
    315: (
        (239, 367, -36),
        (283, 252, -7),
        72,
        [
            ((287, 266, 49), (356, 222, 79), (414, 162, 97)),
            ((258, 262, -49), (200, 278, -81), (189, 315, -35)),
        ],
        [
            ((223, 367, -8), (168, 419, -17), (102, 478, -41), 84, -67),
            ((258, 372, -63), (305, 408, -70), (294, 494, -55), 70, 0),
        ],
        ((442, 200, 96), (373, 114, 103)),
    ),
    589: (
        (235, 215, -43),
        (249, 144, -15),
        8,
        [
            ((221, 152, -9), (187, 134, 9), (159, 89, 44)),
            ((269, 162, -27), (309, 171, -34), (339, 159, 1)),
        ],
        [
            ((219, 216, -33), (215, 250, -90), (203, 257, -172), -71, -23),
            ((246, 219, -53), (234, 245, -123), (222, 271, -178), -78, -43),
        ],
        ((179, 57, 23), (135, 105, 54)),
    ),
    703: (
        (252, 306, -3),
        (257, 217, -5),
        13,
        [
            ((216, 232, 5), (197, 262, 54), (244, 245, 88)),
            ((293, 232, -13), (316, 263, 27), (294, 275, 72)),
        ],
        [
            ((234, 302, 1), (223, 354, 1), (209, 411, 6), -8, 0),
            ((271, 302, -10), (282, 353, -11), (288, 411, -17), 59, 0),
        ],
        ((313, 293, 77), (224, 217, 98)),
    ),
}
plans[181] = plans[199]


def eixo(y, front=(0, 0, 1)):
    y = normalize(y)
    x = normalize(np.cross(y, front))
    z = normalize(np.cross(x, y))
    return np.array([x, y, z]).T


def anel(name, values, material, n=42, rug=0, depth=1):
    # eixo, raio lateral, raio em profundidade, deslocamento da seção.
    v = np.array(values)
    t = np.linspace(0, len(values) - 1, 3 * len(values) - 2)
    y, rx, rz, cx, cz = [spline(t, list(enumerate(w)))[:, None] for w in v.T]
    a = np.arange(n)[None, :] * 2 * pi / n
    wave = 1 + rug * (
        0.79 * np.sin(2 * t[:, None] + 2.4 * np.cos(a) + 1.1 * np.sin(3 * a))
        + 0.45 * np.sin(t[:, None] * 3.7 + 3.9 * np.sin(a + 0.6))
    )
    return grid(
        name,
        np.stack(
            [
                rx * np.sin(a) * wave + cx,
                np.broadcast_to(y, (len(t), n)),
                cz + rz * np.cos(a) * wave * depth,
            ],
            -1,
        ),
        material,
        True,
    )


def forma_rot(name, rows, material, depth=1, rug=0, n=36):
    return anel(name, [(h, w, w * depth, 0, 0) for h, w in rows], material, n, rug)


def anel_fino(name, y, a, b, material, sz=1):
    t = np.arange(48) * 2 * pi / 48
    tube(
        name,
        np.stack([a * np.sin(t), y + np.zeros_like(t), b * np.cos(t)], -1),
        sz,
        material,
        (0, 1, 0),
        True,
        9,
    )


bones = {}
transforms = {}


def parte(name, parent, pos, orient):
    global group
    group = name
    bones[name] = parent
    transforms[q][name] = (np.array(pos, float), orient)


def cotovelo(n, O, E, W):
    # O contorno do cotovelo é comum aos dois segmentos, inclusive na dobra.
    a = normalize(E - O)
    b = normalize(W - E)
    tangent = normalize(a + b)
    normal = normalize(np.cross(a, b))
    if np.dot(normal, [0, 0, 1]) < 0:
        normal = -normal
    # A ordem dos anéis é a mesma dos dois lados da articulação.
    t = np.linspace(0, 1, 21)
    theta = np.arange(40) * 2 * pi / 40
    for it, (p0, p1, raios, osso) in enumerate(
        [
            (O, E, [16, 17.2, 16.9, 16.1, 16.44], "Braço"),
            (E, W, [16.44, 17.26, 15.1, 12.8, 11.8], "Antebraço"),
        ]
    ):
        anchor, rotation = transforms[q][osso + n]
        rings = []
        for frac in t:
            if it:
                slope = normalize(b + (tangent - b) * smooth(0.35, 0, frac))
                center = (
                    p0
                    + frac * (p1 - p0)
                    + (b - a) * G(frac, 0.335) * (2.65 - frac * np.linalg.norm(p1 - p0) * 0.48)
                )
            else:
                slope = normalize(a + (tangent - a) * smooth(0.65, 1, frac))
                center = (
                    p0
                    + frac * (p1 - p0)
                    + (b - a) * G(1 - frac, 0.335) * (2.65 - (1 - frac) * np.linalg.norm(p1 - p0) * 0.48)
                )
            width = spline(frac * 4, list(enumerate(raios)))
            R = normalize(np.cross(normal, slope))
            world = center + width * (np.cos(theta[:, None]) * R + np.sin(theta[:, None]) * normal)
            rings.append((world - anchor) @ rotation)
        if it:
            rings.extend(
                [rings[-1] + [0, 9, 0], 0.5 * rings[-1] + [0, np.linalg.norm(W - E) / 2 + 13, 0]]
            )
        else:
            grid(osso + n, rings, "Pêssego", True, flip=True)
            parte("Antebraço" + n, "Braço" + n, E, eixo(W - E))
            continue
        grid(osso + n, rings, "Pêssego", True, flip=True)


def mao(n, grip):
    # O eixo Y da mão segue o marcador. Cada dedo abraça a empunhadura
    # com raio, alcance e afastamento distintos.
    if q in (181, 199) and n == "E":
        ball("Palma" + n, [0, 0, 0], [15.2, 12, 10.5], "Pêssego", n=32)
        for j in range(4):
            u = (j - 1.5) * 7.0
            path = path3(
                [
                    [u, 0, 1],
                    [u, 6, 4],
                    [u, 12, 5],
                    [u, 18 - abs(u) * 0.24, 4],
                    [u, 22 - abs(u) * 0.35, 1],
                ],
                20,
            )
            tube("Dedo" + n + str(j), path, np.linspace(4.41, 3.33, len(path)), "Pêssego", n=14)
            ball("Ponta" + n + str(j), path[-1], [3.33] * 3, "Pêssego", n=14)
        tube(
            "PolegarE", path3([[9, -5, 1], [14, 1, 5], [17, 9, 5], [18, 13, 2]], 19), 4.5, "Pêssego", n=16
        )
        ball("PolpaE", [18, 13, 2], [4.25] * 3, "Pêssego", n=16)
        return
    ball("Palma" + n, [0, 0, -8], [16, 15, 8.8], "Pêssego", n=32)
    for j in range(4):
        y = (j - 1.5) * (7.45 if grip else 7.84)
        ang = np.linspace(
            -1.91, 1.58 - ((0.36 if j == 0 else 0.115) if grip else [0.99, 0.65, 0.43, 0.22][j]), 20
        )
        rad = (12.5 if grip else 10.65) + [0.3, 0.7, 0.5, -0.38][j]
        x = rad * np.cos(ang)
        z = rad * np.sin(ang)
        p = np.stack([x, y + 0.55 * np.sin(ang), z], -1)
        rr = np.interp(
            np.linspace(0, 1, len(ang)), [0, 0.22, 0.63, 0.88, 1], [4.79, 4.19, 3.72, 3.54, 3.34]
        ) * (0.91 if j == 0 else 1)
        tube("Dedo" + n + str(j), p, rr, "Pêssego", axis=(0, 1, 0), n=14)
        ball("Ponta" + n + str(j), p[-1], [rr[-1]] * 3, "Pêssego", n=14)
    path = path3([[-10, 5, -8], [-12, 12, -4], [-11, 15, 3], [-7, 13, 8], [-3, 11, 11]], 19)
    tube("Polegar" + n, path, np.linspace(6.65, 4.15, len(path)), "Pêssego", axis=(1, -1, 0), n=16)
    ball("Polpa" + n, path[-1], [4.25] * 3, "Pêssego", n=16)


def sapato(n):
    anel(
        "Solado" + n,
        [
            (-16, 0.4, 1, 0, 8),
            (-15, 21, 37, 0, 12),
            (-12, 22, 39, 0, 12),
            (-7, 22, 39, 0, 12),
            (-6.5, 20, 38, 0, 12),
        ],
        "Borracha",
        48,
    )
    anel(
        "Cabedal" + n,
        [
            (-7, 21.5, 38, 0, 12),
            (-2, 21.3, 37, 0, 12),
            (4, 20, 34, 0, 10),
            (10, 19, 25, 0, 3),
            (16, 18, 21, 0, -2),
            (20, 17, 19, 0, -2),
        ],
        "Tênis",
        48,
    )
    for j in range(5):
        y = 4 + j * 2.63
        z = 43 - j * 4.75
        tube(
            "Cadarço" + n + str(j),
            path3([[-11, y - 1, z - 3.1], [-4, y, z], [5, y + 0.7, z + 0.4], [11, y + 1, z - 3]], 14),
            1.24,
            "Cadarço",
            axis=(0, 1, 0),
            n=8,
        )


def corpo():
    cx, cy, _, _, _, k = centros[q]

    def P(a):
        return np.array([(a[0] - cx) / k, (cy - a[1]) / k, a[2]])

    hip, neck, turn, arms, legs, pen = plans[q]
    hip, neck = P(hip), P(neck)
    frente = rmat(turn)[:, 2]
    parte("Raiz", None, hip, rmat())
    parte("Tronco", "Raiz", hip, eixo(neck - hip, frente))
    h = np.linalg.norm(neck - hip)
    anel(
        "Camiseta",
        [
            (-17, 0.2, 0.2, 0, 0),
            (-16, 48, 38, 0, 3),
            (-12, 56, 46, 0, 3),
            (-4, 56, 46, 0, 4),
            (-2, 54, 43, 0, 4),
            (5, 55, 44, 0, 4),
            (13, 53, 40, 0, 4),
            (0.26 * h, 53, 40, 0, 2),
            (0.41 * h, 50, 39, 0, 1),
            (0.62 * h, 51, 38, 0, 0),
            (0.78 * h, 53, 36, 0, 0),
            (0.87 * h, 52, 30, 0, 0),
            (0.95 * h, 43, 26, 0, 0),
            (h + 2, 26, 23, 0, 0),
            (h + 5, 19, 18, 0, 0),
        ],
        "Camiseta",
        64,
        0.049,
    )
    anel_fino("Barra da camiseta", -7, 55.82, 44.2, "Costura", 0.77)
    anel_fino("Gola", h + 2, 26, 23, "Barra", 3.2)
    parte("Pescoço", "Tronco", neck, eixo(-neck + np.array([0, 0, -13]), frente))
    forma_rot(
        "Pescoço",
        [(-7, 21), (0, 20.5), (9, 20.9), (18, 24.3), (26, 27.2), (36, 30.8), (49, 27), (58, 22)],
        "Pêssego",
        0.99,
    )
    parte("Bacia", "Raiz", hip, rmat(turn * 0.89))
    ball("Quadril", [0, -2, 0], [48, 27, 32], "Jeans", n=40)
    p0, p1 = map(P, pen)
    vector = normalize(p1 - p0)
    for i, (o, e, m) in enumerate(arms):
        n = "D" if not i else "E"
        O, E, M = map(P, (o, e, m))
        grasp = not (i and q in (315, 589))
        if i and q in (181, 199):
            grasp = False
            M = P((258, 308, 62))
        if grasp:
            M = p0 + np.dot(M - p0, vector) * vector
        j = E - M
        W = M + normalize(j) * 9
        A = np.linalg.norm(E - O) * (1.24 if q == 315 and not i else 1)
        parte("Braço" + n, "Tronco", O, eixo(E - O))
        forma_rot(
            "Manga" + n,
            [
                (-17, 0.1),
                (-12, 14),
                (-3, 22),
                (6, 23),
                (A * 0.39, 22.4),
                (A * 0.5, 22),
                (A * 0.5 + 3, 22.65),
                (A * 0.5 + 5, 21),
                (A * 0.5 + 5.3, 16),
            ],
            "Camiseta",
            0.99,
            0.025,
        )
        anel_fino("Barra manga" + n, A * 0.5 + 2, 22.55, 22.55, "Costura", 0.6)
        cotovelo(n, O, E, W)
        hand_axis = vector if grasp else normalize(np.array([1.0, -0.1, 0.2]))
        if (not i and q in (199, 181)) or (i and q == 703):
            hand_axis = -hand_axis
        palm = eixo(hand_axis, (0, 0, 1)) @ rmat((-105 if q in (315, 703) else -97) if grasp else -102)
        if i and q in (181, 199):
            palm = rmat(-1, 14, 141)
        if i and q == 315:
            palm = rmat(-52, 24, 134)
        if i and q == 589:
            palm = rmat(-43, 122, -54)
        parte("Mão" + n, "Antebraço" + n, M, palm)
        mao(n, grasp)
    for i, (p, j, a, ang, tip) in enumerate(legs):
        n = "D" if not i else "E"
        P0, J, A = map(P, (p, j, a))
        R = rmat(ang) @ rmat(0, -tip)
        for label, par, u, v, start, end in [
            ("Coxa", "Bacia", P0, J, 25, 20.3),
            ("Canela", "Coxa" + n, J, A, 20.7, 19.5),
        ]:
            L = np.linalg.norm(v - u)
            parte(label + n, par, u, eixo(v - u, R[:, 2]))
            c = label == "Canela"
            rr = [
                (-18, 0.3),
                (-12, start * 0.77),
                (-3, start),
                (L * 0.18, start * 1.016),
                (L * 0.36, start * 0.95),
                (L * 0.57, end * 1.02),
                (L * 0.74, end),
                (L * 0.85, end * 1.048),
                (L * 0.95, end * 0.966),
                (L, end),
                (L + (2 if c else 10), end * (0.56 if c else 0.79)),
                (L + (3 if c else 16), 0.4),
            ]
            forma_rot(label + n, rr, "Jeans", 1.075, 0.042)
            y = np.linspace(1, L, 28)
            tube(
                "Pesponto" + label + n,
                np.stack(
                    [(1 if not i else -1) * np.interp(y, [0, L], [start, end]), y, np.ones_like(y) * 3],
                    -1,
                ),
                0.47,
                "Pesponto",
                n=7,
            )
            if c:
                anel_fino("Punho da calça" + n, L - 3, end, end * 1.07, "Barra", 1.39)
        parte("Pé" + n, "Canela" + n, A, R)
        sapato(n)
    parte("Marcador", "MãoD", p0, eixo(vector))
    L = np.linalg.norm(p1 - p0)
    extra = 1 if q == 703 else 0.01
    forma_rot(
        "Tampa fina",
        [
            (-3 * extra, 1 * extra),
            (-2 * extra, 9.9 * extra),
            (1, 10.3 * extra),
            (23, 10.2 * extra),
            (29, 9.89 * extra),
        ],
        "Ouro",
    )
    forma_rot(
        "Caneta",
        [(0, 2), (4, 3), (11, 7), (17, 8), (L - 20, 9.4), (L - 17, 9.5), (L, 9), (L + 0.2, 0.2)],
        "Marcador",
    )
    forma_rot(
        "Tampa",
        [(L - 33, 9.7), (L - 32, 10.6), (L - 3, 10.8), (L, 10.1), (L + 1, 7), (L + 1.2, 0.1)],
        "Ouro",
    )
    forma_rot("Bico", [(3, 3), (10, 6.1), (13, 7.8), (20, 8.5), (25, 8.35)], "Ouro")
    anel_fino("Anel", L - 31, 10.42, 10.42, "Detalhe", 0.8)


# Rig independente, com uma articulação para cada segmento e corretivos locais.
def make(q0):
    global q
    q = q0
    transforms[q] = {}
    parte("Cabeca", "Pescoço", np.zeros(3), rmat(*centros[q][2:5]))
    modelar()
    corpo()


def transformar(loc, R):
    return Matrix.Translation(xyz(loc)) @ Matrix(C @ R @ C.T).to_4x4()


def skeleton():
    global rig
    arm = bpy.data.armatures.new("Esqueleto Zero")
    rig = bpy.data.objects.new("Elemarzinho Zero", arm)
    s.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    for name in bones:
        bone = arm.edit_bones.new(name)
        bone.head = xyz(transforms[qs[0]][name][0])
        bone.tail = bone.head + Vector((0, 0.06, 0))
    for name, parent in bones.items():
        if parent:
            arm.edit_bones[name].parent = arm.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT")
    for ob in allmesh.values():
        name = ob["osso"]
        ob.parent = rig
        ob.location = arm.bones[name].head_local
        vg = ob.vertex_groups.new(name=name)
        vg.add(list(range(len(ob.data.vertices))), 1, "REPLACE")
        mod = ob.modifiers.new("Rig", "ARMATURE")
        mod.object = rig
    rig.show_in_front = True
    arm.display_type = "STICK"
    s.frame_start = 1
    s.frame_end = len(qs)
    s.render.fps = 1
    for k, num in enumerate(qs, 1):
        s.frame_set(k)
        maps = {name: transformar(*t) for name, t in transforms[num].items()}
        for name, parent in bones.items():
            bone = rig.pose.bones[name]
            basis = bone.bone.matrix_local.inverted()
            if parent:
                basis = basis @ bone.parent.bone.matrix_local @ maps[parent].inverted()
            bone.matrix_basis = basis @ maps[name]
            for channel in ["location", "rotation_quaternion"]:
                bone.keyframe_insert(data_path=channel, frame=k)
        for ob in allmesh.values():
            if ob.data.shape_keys:
                for key in list(ob.data.shape_keys.key_blocks)[1:]:
                    key.value = float(key.name == poses[num])
                    key.keyframe_insert(data_path="value", frame=k)
        s.timeline_markers.new(str(num) + " " + poses[num], frame=k)
    for act in bpy.data.actions:
        for la in act.layers:
            for st in la.strips:
                for bag in st.channelbags:
                    for fc in bag.fcurves:
                        for k in fc.keyframe_points:
                            k.interpolation = "CONSTANT"


def studio():
    global q
    for q in qs:
        make(q)
    skeleton()
    s.frame_set(1)
    view = camera(qs[0])
    s.camera = view
    view.location = xyz((0, -119, 1000))
    view.data.ortho_scale = 452 * U
    s.render.resolution_x = s.render.resolution_y = int(os.getenv("SIZE", "960"))
    if os.getenv("SAVE", "1") != "0":
        s.frame_set(1)
        for area in bpy.context.screen.areas:
            if area.type == "VIEW_3D":
                area.spaces.active.region_3d.view_perspective = "CAMERA"
                area.spaces.active.shading.color_type = "MATERIAL"
                area.spaces.active.overlay.show_overlays = False
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=str(dest / "Elemarzinho-Zero.blend"), compress=True)
        bpy.ops.export_scene.gltf(
            filepath=str(dest / "Elemarzinho-Zero.glb"),
            export_format="GLB",
            export_animations=True,
            export_animation_mode="SCENE",
            export_frame_range=True,
            export_force_sampling=True,
            export_morph=True,
            export_skins=True,
            export_cameras=False,
            export_lights=False,
        )
    for k, q in enumerate(qs, 1):
        s.frame_set(k)
        for typ in ["corpo", "rosto"]:
            view.location = xyz((0, -119 if typ == "corpo" else 0, 1000))
            view.data.ortho_scale = (452 if typ == "corpo" else 206) * U
            s.render.filepath = str(dest / ((str(q) if typ == "rosto" else "corpo" + str(q)) + ".png"))
            bpy.ops.render.render(write_still=True)


studio()
if os.getenv("SAVE", "1") != "0":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from clips import separar

    separar(dest / "Elemarzinho-Zero.glb", qs)
