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
livre = None  # Parâmetros opcionais da cabeça livre, sem a perspectiva do vídeo.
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
s.world.color = (0.256, 0.208, 0.251)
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
    bs.inputs["Specular IOR Level"].default_value = (
        0.05 if name == "Osso" else 0.327 if name == "Pele" else 0.079 if name == "Armação" else 0.26
    )
    m.diffuse_color = rgba(color)
    if glow:
        bs.inputs["Emission Color"].default_value = rgba(color)
        bs.inputs["Emission Strength"].default_value = glow
    if paint:
        n = nd.new("ShaderNodeVertexColor")
        n.layer_name = "Cor"
        m.node_tree.links.new(n.outputs[0], bs.inputs["Base Color"])
    return m


mat("Pele", "ef9975", 0.462, paint=True)
mat("Pêssego", "f09a77")
mat("Osso", "fff8f4", 0.74, 0.092, paint=True)
mat("Pelos", "361907", 0.87, paint=True)
mat("Narinas", "7d3025")
mat("Armação", "030204", 0.51)
mat("Aço", "ded1c5", 0.26)
mat("Esclera", "f0e4e0", 0.5, 0.043, paint=True)
mat("Castanho", "ffffff", 0.37, paint=True)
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
    return np.broadcast_to(np.array(rgba("ffa080")[:3]), np.shape(x) + (3,)).copy()


def grid(name, pts, material, wrap=False, loop=False, col=None, flip=False):
    pts = np.array(pts, float)
    m, n = pts.shape[:2]
    if group == "MãoE" and q == 589:
        pts *= 1.116
    if q == 703:
        if group == "Tronco":
            pts[:, :, 0] *= 1 - 0.086 * G(pts[:, :, 1] - 24, 41) + 0.074 * G(pts[:, :, 1] - 83, 25)
            pts[:, :, 1] -= 4.97 * G(pts[:, :, 1] + 9, 24)
        if group in ("PéD", "PéE"):
            pts[:, :, 0] *= 0.977
            pts[:, :, 1] *= 1.14
            pts[:, :, 2] *= 1.17
        if group == "MãoE":
            pts *= 1.016
            if name.startswith(("Dedo", "Ponta")):
                pts[:, :, 1] += 0.089 * pts[:, :, 0]
        if group == "Marcador":
            pts[:, :, [0, 2]] *= 0.946
            if name == "Tampa fina":
                pts[:, :, 1] *= 1.102
        if name.startswith(("Manga", "Barra manga")):
            pts[:, :, 1] += 3.1 * smooth(-2, 21, pts[:, :, 1]) - 0.16 * pts[:, :, 0] * smooth(
                -2, 21, pts[:, :, 1]
            )
    if group == "Tronco" and q == 315:
        pts[:, :, 2] *= 1.14
        pts[:, :, 0] *= 1.056
        pts[:, :, 1] -= 8.41 * G(pts[:, :, 1] + 7, 32)
    if group == "Tronco" and q == 589:
        pts[:, :, 1] += 7.07 * G(pts[:, :, 1] + 11, 26)
        pts[:, :, 0] *= 0.91 + 0.076 * smooth(32, 87, pts[:, :, 1])
        pts[:, :, 2] *= 0.92
    if q in (181, 199):
        if group == "MãoE":
            pts *= 1.038
        if group == "Tronco":
            pts[:, :, 2] *= 1.055
        if group == "MãoE" and name.startswith(("Dedo", "Ponta")):
            pts[:, :, 2] -= (1.55 + 0.46 * pts[:, :, 0]) * smooth(1, 15, pts[:, :, 1])
        if group == "MãoD":
            pts *= 1.05
        if group == "PéD":
            pts[:, :, 1] *= 0.91
        if group == "Marcador":
            pts[:, :, [0, 2]] *= 0.948
    if q == 315:
        if group == "Marcador":
            pts[:, :, [0, 2]] *= 0.974
        if name.startswith(("MangaD", "Barra mangaD")):
            pts[:, :, 1] += 1.75 * smooth(-5, 25, pts[:, :, 1])
    if q == 589 and group == "PéE":
        pts[:, :, 0] *= 1.12
        pts[:, :, 1] *= 1.12
    if livre:
        pts, col = livre.ajustar(name, pts, col, material)
    assert np.isfinite(pts).all(), name
    v = (pts.reshape(-1, 3) @ C.T * U).astype("f")
    if name in allmesh:
        ob = allmesh[name]
        if not livre and q in (181, 589, 703, 315) and material in ("Pele", "Esclera", "Castanho", "Pelos"):
            # Os anéis mudam de latitude ao fechar a boca. Reamostrar a pigmentação,
            # para que a sombra do nariz não seja arrastada até a borda do lábio.
            tom = col if group == "Cabeca" else None
            camada = ob.data.color_attributes.new(name=poses[q], type="FLOAT_COLOR", domain="POINT")
            if tom is None:
                dados = np.empty(len(v) * 4, dtype="f")
                ob.data.color_attributes["Cor"].data.foreach_get("color", dados)
            else:
                dados = np.c_[np.clip(tom.reshape(-1, 3), 0, 1), np.ones(len(v))].astype("f").ravel()
            camada.data.foreach_set("color", dados)
            ob.data.color_attributes.active_color_index = 0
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
    col = None
    if material == "Esclera":
        # A borda e a porção superior ficam sob a sombra da pálpebra.
        luz = (
            0.94
            - 0.47 * smooth(0.01, 0.69, np.sin(b))
            - 0.34 * smooth(-0.14, -0.61, np.sin(b))
            - 0.4 * smooth(0.91, 0.05, np.cos(a) * np.cos(b))
        )
        if q == 199:
            luz *= (
                1
                - 0.58 * smooth(-0.17, 0.39, np.sin(b))
                - 0.37 * smooth(-0.18, 0.71, np.sin(a))
                - 0.16 * smooth(0.41, 0.81, abs(np.sin(a)))
            )
        if q in (181, 589):
            # Parte visível da esfera sob a pálpebra elevada, com transição nas bordas.
            luz = (
                1.12
                - 0.61 * smooth(0.04, 0.75, np.sin(b))
                - 0.28 * smooth(-0.32, -0.71, np.sin(b))
                - 0.54 * smooth(0.94, 0.38, np.cos(a) * np.cos(b))
            )
            luz *= 1 - 0.29 * smooth(0.04, 0.73, np.sin(a)) - 0.14 * smooth(-23, 23, p[0])
        if q == 181:
            luz *= (
                1.09
                - 0.48 * smooth(0.03, 0.69, np.sin(a))
                - 0.17 * smooth(-0.28, -0.63, np.sin(b))
                + 0.49 * smooth(0.15, 0.75, np.sin(a)) * (p[0] > 0)
                - 0.27 * smooth(0.35, 0.8, abs(np.sin(a)))
                - 0.31 * smooth(0.15, 0.51, np.sin(b))
            )
        if q == 181:
            # A transição entre a esclera e os cantos acompanha a pálpebra.
            luz = np.maximum(0.055, luz * (1 - 0.63 * smooth(0.38, 0.71, abs(np.sin(a)))))
            # O canto e a base recebem luz rebatida da pele.
            luz *= 1 - 0.26 * smooth(-0.19, -0.61, np.sin(b))
            luz *= 1 - 0.26 * smooth(0.04, 0.49, np.sin(b) + 0.35 * np.sin(a) ** 2)
        if q == 589:
            luz *= 1.26 if p[0] < 0 else 0.66
        col = np.array(rgba("fff0e6")[:3]) * luz[..., None]
        if q == 181:
            contato = np.maximum(smooth(-0.22, -0.56, np.sin(b)), smooth(0.38, 0.67, abs(np.sin(a))))
            col = col * (1 - 0.43 * contato[..., None]) + contato[..., None] * [0.29, 0.11, 0.082]
    return grid(name, pt + p, material, True, col=col)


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
    (-84, 7.51),
    (-81, 15.5),
    (-77, 21.88),
    (-73, 28.55),
    (-69, 34.87),
    (-63, 41.63),
    (-57, 47.21),
    (-48, 52.29),
    (-41, 55.38),
    (-32, 57.41),
    (-22, 59.24),
    (-4, 60.52),
    (14, 61.7),
    (27, 60.8),
    (42, 57.75),
    (58, 51.67),
    (70, 40.7),
    (80, 26),
    (85, 12),
    (86.3, 0.1),
]
front = [
    (-85, 43),
    (-83, 51.7),
    (-79, 57.6),
    (-72, 62.7),
    (-63, 65.69),
    (-53, 66.91),
    (-43, 68.3),
    (-30, 71),
    (-13, 71),
    (1, 72.45),
    (14, 77.6),
    (21, 78.81),
    (31, 78.61),
    (43, 74.56),
    (55, 64.2),
    (70, 50),
    (80, 30),
    (85, 13),
    (86.3, 0),
]
back = [
    (-85, 43),
    (-81, 18),
    (-76, 4),
    (-71, -11.64),
    (-62, -29.35),
    (-55, -41.5),
    (-45, -57.77),
    (-27, -74.92),
    (-8, -82.1),
    (5, -83),
    (15, -82.3),
    (25, -80.4),
    (38, -73.8),
    (55, -62.2),
    (70, -47),
    (80, -31),
    (85, -13),
    (86.3, 0),
]
# A expressão só altera os tecidos do rosto.
# meia largura da boca, altura central, elevação do canto, abertura, sorriso
gestos = {
    199: (34.34, -48.21, 19.89, 9.37, 1),
    181: (16.13, -50.14, -1.86, 3.99, 0),
    315: (42.74, -49.47, 5.61, 25.22, 0.74),
    589: (36.19, -41.36, 10.91, 15.26, 1),
    703: (29.63, -46.02, 10.41, 0.51, 0.46),
}


def labios(x):
    w, h, up, g, _sm = gestos[q]
    u = np.abs(x) / w
    f = np.clip(u, 0, 1)
    fall = smooth(1.65, 0.95, u)
    m = h + up * f**2.1 * fall
    gap = g * np.maximum(0, 1 - f**2.2) ** 0.86
    if q == 199:
        m += (-1.09 * x / w * f**1.12 + 0.56 * G(x + 12, 11) - 0.27 * G(x - 16, 9)) * fall
        m += (-0.54 * G(f - 0.78, 0.21) + 0.29 * G(x + 13, 8)) * fall
        m += (0.61 * G(x, 14.81) - 0.59 * G(f - 0.66, 0.174)) * fall
        gap += 0.44 * G(x, 21) * fall * (1 - f)
        m -= 1.17 * G(x + 15, 11.94) * fall + 0.38 * G(x - 3, 21) * fall
        # A curva inferior é menos acentuada entre os dois caninos.
        apoio = 1.39 * G(f - 0.55, 0.26) * fall
        m -= apoio * 0.5
        gap = gap * (1 + 0.26 * f**2 + 0.007 * x / w) + apoio * (1 - f**7)
    elif q == 589:
        m -= 6.71 * x / w * fall * f**0.54
        m += (2.21 * G(x + 21, 18.6) - 4.65 * G(x - 9, 18.1)) * fall
        # A comissura próxima se eleva, com o centro do lábio esticado.
        m += (
            -4.03 * G(x + 32, 9.35)
            - 1.49 * G(x + 19, 10.56)
            + 1.31 * G(x - 4, 12.81)
            + 0.91 * G(x - 27, 10.6)
        ) * fall
        gap *= 1.006 + 0.764 * f**2 + 0.086 * G(x - 8, 15.26) - 0.041 * G(x + 26, 8.22)
    elif q == 703 and not livre:
        m -= 3.27 * x / w * fall * f**1.26 + 0.52 * G(x + 9, 13) * fall
    elif q == 181:
        gap *= 1 - 0.289 * f**2
        m += (-0.19 * G(x - 6, 7) + 0.13 * G(x + 9, 7) - 0.61 * x / w * f) * fall
    if q == 315:
        gap = g * (0.413 + 1.384 * f * f) * np.maximum(0, 1 - f**6.03) ** 0.573
        m = h + (up * f**4 + 4.91 * G(f - 0.788, 0.463)) * fall
        m -= 1.92 * G(f - 0.973, 0.163) * fall
        # A compressão no impacto eleva o centro do lábio junto à base nasal.
        m += (0.42 * G(x, 17) + 0.23 * G(np.abs(x) - 16, 10)) * fall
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
        + 11.6 * G(a - 37.4, 7.6) * G(y, 13.7)
        + 3 * G(a - 25, 18) * G(y - 16, 7)
    )
    z += (
        7 * G(x, 8.4) * G(y + 10, 19)
        + 5.1 * G(x, 14.1) * G(y + 21, 10.9)
        + 6.75 * G(a - 11, 6.38) * G(y + 25, 7.5)
        + 2.85 * G(x, 12.8) * G(y + 26, 9.68)
    )
    z -= (2.5 if q == 315 else 3.76) * G(x, 13) * G(y + 33, 3.55)
    z -= 1.92 * G(a - 15.7, 2.57) * G(y + 26.2, 4.4)
    z += 1.2 * G(x, 11) * G(y + 20.4, 6.1)
    if q == 315:
        # No impacto os músculos projetam os lábios e o queixo avança.
        z += 5.16 * G(y + 52, 19) * G(a, 40) - 2.91 * G(y + 55.37, 5.75) * G(a, 16)
        z -= 2.18 * G(y + 41.78, 6.14) * G(a, 16.73)
        z += 4.59 * G(y + 26.57, 5.06) * G(a - 11.47, 5.16)
        z -= 1.64 * G(y + 32.7, 2.34) * G(a - 11, 6.85)

    z -= 1.32 * G(x, 14) * G(y + 60, 3.9)
    z += 4.55 * G(x, 13.19) * G(y + 25.87, 6.93) + 1.61 * G(x, 12.9) * G(y + 23.1, 8.5)
    z += (6.2 + sm * 7.1) * G(a - 39, 15) * G(y + 22 - sm * 5.01, 11.66)
    z -= (sm * 7.5 + (-4.85 if q == 315 else 0)) * G(a - w, 6.5) * G(y - h - up, 6.2)
    z += 2.3 * G(a, 16.5) * G(y + 70.6, 7.1) + 2.93 * G(a - 32, 15) * G(y + 37, 18)
    # Bochecha levantada, bolsa sob o olho e contração no canto da boca.
    contracao = {199: 1.27, 181: 0.11, 589: 1.12, 315: 0.48, 703: 0.64}[q]
    lado = np.tanh(x / 15)
    z += contracao * (3.46 * G(a - 34, 14.6) * G(y + 17, 9.6) + 4.58 * G(a - 41, 12) * G(y + 24.31, 9.1))
    z += contracao * 1.52 * G(a - 26, 14.5) * G(y + 10.6, 5.11)
    if q == 199:
        z += 1.94 * G(a - 28.1, 13.42) * G(y + 10.71, 5.11)
    z -= contracao * 0.34 * G(a - 29, 11.6) * G(y + 14.2, 3.09)
    z -= contracao * 1.81 * G(a - 37, 10.4) * G(y + 29 - 1.37 * lado, 4.09)
    z += contracao * 2.16 * G(a - 43, 8) * G(y + 36, 11)
    if q == 181:
        # O susto alonga a região entre o nariz e os lábios e solta o maxilar.
        z += 3.1 * G(x, 12.4) * G(y + 56.71, 5.16) + 1.38 * G(x, 16.1) * G(y + 42.51, 5.53)
        z -= 0.75 * G(x, 14.2) * G(y + 60, 4.29)
        z += 2.18 * G(x, 15.91) * G(y + 74.37, 7.42)
        z -= 0.18 * G(a - 20, 4.81) * G(y + 50, 5.52)
        z -= 0.53 * G(a - 36, 16.6) * G(y + 41, 18.65)
        vinco = a - 16.3 + 0.45 * (y + 30)
        z += (4.06 * G(vinco + 6.24, 7.82) - 1.24 * G(vinco, 5.73)) * G(y + 38.81, 10.41)
        z += 2.3 * G(a - 12, 4.28) * G(y + 26.65, 4.72)
        z -= 1.34 * G(a - 11, 6.8) * G(y + 31.04, 2.43)
    if q == 589:
        # A base nasal repousa perto do lábio superior no sorriso inclinado.
        z += 5.22 * G(a, 24.51) * G(y + 35, 6.83)
        z += 6.17 * G(x, 28) * G(y + 67, 17)
        z -= 1.33 * G(a - 35, 5) * G(y + 28, 7)
    if q in (199, 703):
        z += 1.36 * G(x, 14.51) * G(y + 56, 4.27)
    if q in (199, 589, 703):
        vinco = y - h - up - (a - w) * 0.55
        z -= (0.66 if q == 703 else 1.99) * G(vinco, 2.58) * G(a - w - 1.2, 5.81)
        z += (0.51 if q == 703 else 1.65) * G(a - w - 7, 6.41) * G(vinco + 4, 5.16)
    if q == 315:
        z += 3.04 * G(a - 41, 14.1) * G(y + 20, 13.1) - 2.1 * G(a - 41.65, 5.49) * G(y + 35.27, 5.66)
    # A maçã sustenta o globo e lança uma dobra curta logo sob a pálpebra.
    altura = {199: 8.6, 181: 12.5, 315: 12.7, 589: 14, 703: 10.5}[q]
    z += ({199: 5.34, 181: 3.11, 315: 4.73, 589: 4.18, 703: 3.1}[q]) * G(a - 23, 15) * G(y + altura, 8.21)
    z += 3.63 * G(a - 24, 16) * G(y - 12, 6.71)
    # A ponta e as asas emergem da ponte por uma união arredondada.
    # Atenuar a crista da ponte sob a ponta redonda, inclusive de perfil.
    z -= 3.96 * G(a, 7.13) * G(y + 22, 7.66)
    for cx, cy, cz, rx, ry, rz in [
        (0, -22.3, 80.55 if q == 315 else 79.98, 12.29, 10.69, 10.49),
        (10, -24.5, 77.82 if q == 315 else 75.42, 6.1, 5.84, 8.1),
    ]:
        rr = 1 - ((a - cx) / rx) ** 2 - ((y - cy) / ry) ** 2
        profundidade = cz + rz * np.where(
            rr > 0.1225, np.sqrt(np.maximum(0, rr)), 0.35 + (rr - 0.1225) / 0.7
        )
        z = np.maximum(z, profundidade) + np.maximum(0, 3.36 - np.abs(z - profundidade)) ** 2 / 13.44
    if q in (181, 199, 589):
        # Corte transversal do dorso. Cada asa se une à ponta pela tangente
        # para evitar uma superfície plana entre duas calotas sobrepostas.
        nariz = spline(
            y,
            [
                (-39, 69.52),
                (-34, 72.06),
                (-30, 78.84),
                (-24, 80.19),
                (-18, 80.43),
                (-11, 79.72),
                (-4, 78.41),
                (2, 76.74),
            ],
        )
        nariz -= 4.56 * smooth(1.1, 14, a)
        if q == 199:
            calotas = [(0, -25.76, 80.71, 11.38, 10.32, 11.47), (11.94, -25.37, 77.63, 5.42, 5.67, 7.42)]
        elif q == 589:
            calotas = [(0, -18.68, 83.89, 13.23, 11.98, 11.79), (10.74, -21.02, 78.24, 4.94, 5.01, 7.23)]
        else:
            calotas = [(0, -23.68, 78.83, 13.64, 11.25, 11.13), (10.83, -25.5, 76.91, 5.38, 5.61, 6.85)]
        for cx, cy, cz, ra, rb, rc in calotas:
            radial = 1 - ((a - cx) / ra) ** 2 - ((y - cy) / rb) ** 2
            casca = cz + rc * np.where(
                radial > 0.16, np.sqrt(np.maximum(0, radial)), 0.4 + (radial - 0.16) / 0.8
            )
            nariz = np.maximum(nariz, casca) + np.maximum(0, 4.39 - np.abs(nariz - casca)) ** 2 / 17.56
        if q == 199:
            peso = smooth(20.97, 12.85, a) * smooth(-36.84, -31.28, y) * smooth(-3, -15, y)
            nariz -= 0.69 * G(a - 9.61, 3.12) * G(y + 30.41, 2.97)
            nariz += 0.71 * G(a, 7.29) * G(y + 25.38, 6.48)
            nariz -= 0.41 * G(a - 10.74, 2.42) * G(y + 29.21, 1.95)
            nariz -= 0.25 * G(a - 9.51, 2.14) * G(y + 25.3, 4.9)
            nariz += 0.61 * G(a - 12.6, 3.28) * G(y + 26.12, 3.46)
            # O apoio da bochecha se curva para a base da asa.
            nariz += 1.36 * G(a - 14.13, 5.1) * G(y + 29.71, 4.37)
        elif q == 589:
            peso = smooth(21.4, 16.37, a) * smooth(-33.76, -27.01, y) * smooth(-3, -14, y)
            # O lado próximo da asa se liga à ponta sem escavar a bochecha.
            nariz += 1.46 * G(a - 10.87, 4.33) * G(y + 22.21, 4.81)
            nariz -= 0.41 * G(a - 8.53, 4.12) * G(y + 25.29, 1.93)
        else:
            peso = smooth(19.6, 13.72, a) * smooth(-38.1, -31.02, y) * smooth(-3, -15, y)
        z += peso * (nariz - z)
        if q == 199:
            z += 1.03 * G(a - 16.9, 6.8) * G(y + 29.21, 5.36)
        if q == 181:
            z += 1.27 * G(a - 10.63, 4.26) * G(y + 26.81, 4.04)
            z -= 1.49 * G(a - 9.72, 3.56) * G(y + 29.4, 2.26)
    return z


def face():
    w, h, _up, _g, sm = gestos[q]
    # Entre os polos e a boca, a latitude é redistribuída em torno do sorriso.
    u = np.arange(256) * 2 * pi / 256
    a = np.sin(u)
    c = np.cos(u)
    # A mesma coluna da malha acompanha o canto da boca em cada expressão.
    ang = np.arctan2(a, c)
    alvo = np.arcsin(w / spline(h, width))
    control = 32 * 2 * pi / 256
    novo = np.sign(ang) * spline(
        np.abs(ang),
        [
            (0, 0.0),
            (control - 0.24, alvo * 0.82),
            (control - 0.105, alvo * 0.963),
            (control, alvo),
            (control + 0.105, alvo * 1.044),
            (1.49, 1.49),
            (np.pi, np.pi),
        ],
    )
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
    # Concentra anéis no polo superior para que a calota feche em curva.
    t = np.linspace(0, 1, 121)[:, None]
    u_topo = np.maximum((t - 0.78) / 0.22, 0)
    t += 0.22 * u_topo**3 * (1 - u_topo)
    yhi = 86.3 - (86.3 - upper) * np.cos(pi / 2 * t)
    y = np.vstack((ylo, yhi))
    # Anéis junto aos lábios partilham as mesmas abscissas.
    d = np.vstack((lower - ylo, yhi - upper))
    alpha = u + delta * (1 - smooth(17, 49, np.abs(y - h)))
    a = np.sin(alpha)
    c = np.cos(alpha)
    x = spline(y, width) * a
    fade = smooth(0, 0.5, c)
    x += (0.426 if q == 315 else 0.18) * (xf - x) * G(y - h, 24) * smooth(0.22, 0.75, c)
    f = spline(y, front)
    b = spline(y, back)
    z = (f + b) / 2 + (f - b) / 2 * c
    u = np.clip(x / spline(y, width), -1, 1)
    z += fade * (volume(x, y) - ((f + b) / 2 + (f - b) / 2 * np.sqrt(1 - u * u)))
    z += 0.5 * (f - b) * (np.sqrt(1 - u * u) - np.abs(c)) * smooth(0.25, 0.4, c)
    mask = smooth(w + 3, w - 3, np.abs(x)) * fade
    if q == 315:
        z -= (
            1.92 * G(np.abs(x) - 42.8, 6.92) * G(y + 41, 10.28) * fade
            + 1.99 * G(np.abs(x) - 41, 7.4) * G(y + 56, 6.75) * fade
        )
        z -= 3.8 * G(np.abs(x) - 39.2, 6.45) * G(y + 57, 6.8) * fade
    if q == 315:
        # A nuca recua abaixo da orelha e o ângulo da mandíbula aparece.
        z += 6.46 * G(z + 46, 29) * G(y + 39, 25)
        x *= 1 - 0.055 * G(z + 24, 29) * G(y + 46, 20)
        y -= 1.23 * G(z + 32, 17) * G(y + 52, 22)
        y += 3.36 * G(z + 42, 26) * G(y + 53, 18)
        z += G(np.abs(x) - 40.5, 7.42) * G(y + 61.8, 4.6) * 0.77 * fade
    z += mask * (
        (0.77 if q in (703, 181) else 0.43 if q == 315 else 1.01) * G(d - 2.8, 2.0)
        - (1.07 if q in (703, 181) else 1.12 if q == 315 else 2.5) * G(d, 1.56)
    )
    if q == 315:
        # O lábio inferior enrola para dentro antes da borda dos incisivos.
        z[:65] -= G(x[:65], 18.2) * fade[:65] * (2.42 * G(d[:65], 2.58) + 0.53 * G(d[:65] - 2.77, 2.91))
        z[65:] -= 0.41 * G(x[65:], 17.2) * fade[65:] * G(d[65:], 1.05)
    if q == 199:
        # Dissipar a dobra onde a asa encontra a bochecha.
        apoio = G(np.abs(x) - 17.04, 5.25) * G(y + 30.2, 6.92) * fade * smooth(1.0, 6.6, d)
        for _ in range(23):
            z += apoio * (
                0.16 * (np.roll(z, -1, 0) + np.roll(z, 1, 0) - 2 * z)
                + 0.073 * (np.roll(z, 1, 1) + np.roll(z, -1, 1) - 2 * z)
            )
        # A borda superior se acomoda contra os incisivos depois do sorriso.
        # A base forma um arco em direção à ponta, sem segunda ranhura no perfil.
        base = G(np.abs(x) - 6.8, 5.3) * G(y + 33.82, 3.68) * fade
        y += 1.42 * base
        z += 0.74 * base
        z[65:] -= 2.47 * G(d[65:], 4.18) * G(x[65:], 23.44) * mask[65:]
        # Adaptação do lábio aos incisivos sem ondular a linha de contato.
        z[65:] += 1.01 * G(d[65:], 1.72) * G(x[65:], 12.8) * mask[65:]
    # Osso temporal, ramo mandibular e ângulo sob a orelha.
    lado = smooth(14, 45, np.abs(x))
    ramo = smooth(-11, 7, z) * smooth(45, 22, z)
    altura = G(y + 45, 20)
    x *= 1 + lado * altura * ((0.011 if q == 315 else 0.032) * ramo - 0.141 * G(z + 10, 11))
    x *= 1 + lado * (0.02 * G(y + 30, 18)) * G(z - 31, 19)
    x *= 1 + 0.015 * G(y + 72, 7.43) * G(z - 39, 25)
    if q in (181, 703):
        # A parte baixa da bochecha repousa sobre a mandíbula.
        x *= 1 - 0.028 * G(y + 53, 15) * G(z - 17, 27) * lado
        y -= 1.86 * G(y + 56, 11) * G(z - 12, 26) * lado
    if q == 589:
        x *= 1 - 0.057 * G(y + 51, 15) * G(z - 14, 25) * lado
        y += 2.36 * G(y + 62, 17) * G(z - 9, 25) * lado
    x *= 1 + 0.028 * G(y + 26, 15) * G(z - 28, 24) * lado
    # Afunilar a lateral do maxilar abaixo das maçãs sem deslocar a comissura.
    if q in (199, 703):
        x *= 1 - 0.042 * G(y + 50, 18.1) * smooth(30, 48, np.abs(x)) * G(z - 18, 38)
    if q == 315:
        x *= 1 - 0.062 * G(y + 58, 13) * G(z - 14, 20) * lado
        x += np.sign(x) * lado * G(z - 32, 15) * (1.07 * G(y + 20, 15) - 0.27 * G(y + 37, 11))
    if q == 181:
        # A lateral da face desce quase reta após o lóbulo. O queixo forma um
        # volume próprio e há uma mudança de direção no ângulo da mandíbula.
        faceta = smooth(24, 46, np.abs(x)) * G(z - 15, 39)
        x -= np.sign(x) * faceta * (2.64 * G(y + 38, 15) + 0.56 * G(y + 51, 13))
        x += 1.01 * G(y + 50, 21) * faceta
        x *= 1 - 0.013 * G(y + 71, 10) * G(z - 36, 35)
        y += 1.59 * G(y + 71.62, 12) * G(np.abs(x) - 26, 12) * G(z - 37, 33)
        y -= 0.31 * G(y + 59, 10) * faceta
        y += 1.02 * G(y + 79, 7) * G(z - 31, 21)
        x += 1.21 * np.tanh(x / 7) * G(y + 23, 9.7) * G(x, 16) * fade
        z += 1.43 * G(y + 19, 7) * G(x, 12) * fade
        x -= 0.87 * G(y + 79, 13) * G(z - 34, 36)
        # O ângulo da mandíbula se dissolve antes da borda do queixo.
        x *= 1 + 0.097 * G(y + 79, 8.81) * G(z - 34, 36)
        x -= np.sign(x) * 1.06 * G(y + 54, 12.98) * faceta
        y += 1.38 * G(y + 56, 14.6) * faceta
        y -= 0.56 * G(y + 72, 9.61) * G(np.abs(x) - 26, 13) * G(z - 33, 27)
    if q == 199:
        x *= 1 + 0.077 * G(y + 77, 9.92) * G(z - 41, 36)
        y += 1.58 * G(y + 83, 9.14) * G(x, 22)
        z += 1.68 * G(np.abs(x) - 28, 13) * G(y + 14.1, 7.1) * fade
        y += 0.28 * G(y + 70, 13.9) * G(np.abs(x) - 27, 15)
        x += np.sign(x) * 0.75 * G(y + 66, 14) * G(z - 33, 39) * lado
        x -= np.sign(x) * 1.46 * G(y + 29, 15.26) * lado
    if q == 589:
        # Reposicionar a sínfise sem deslocar os lábios e a mordida.
        queixo = smooth(-51, -78, y) * smooth(-19, 22, z)
        x += 4.63 * queixo
        y += 2.94 * queixo
        x += 2.12 * G(y + 48, 20.4) * G(z - 8, 34) * lado
        x += 6.81 * G(y + 33, 28.8) * smooth(24, 51, x)
        z += 2.66 * G(y + 65, 15.1) * G(z - 23, 31) * lado
    if q == 703 and not livre:
        # A maçã se abre junto ao lóbulo, o centro do queixo permanece arredondado.
        x *= 1 + 0.046 * lado * G(y + 48, 21) * G(z - 23, 37) + 0.083 * G(y + 77, 11) * G(z - 35, 31)
        x += 2.41 * G(y + 35, 36) * smooth(26, 54, x)
        y += 2.91 * G(y + 83, 11) * G(x, 22)
        x += 3.26 * G(y + 69, 17)
        x += 2.26 * G(x + 48, 17) * G(y + 29, 21)
        x -= 1.12 * G(x + 21, 16) * G(y + 27, 12)
        x -= 0.68 * smooth(29, 54, x) * G(y + 29, 18)
        x += 2.58 * G(x + 53, 9) * G(y + 53, 16)
        y -= 1.27 * G(y + 47, 13) * G(x + 46, 15)
        # A têmpora distante fecha o espaço sob a lente quando o olhar baixa.
        x += (1.78 * G(y - 5, 55) + 2.49 * G(y + 8, 18)) * smooth(37, 60, x)
        x -= 2.43 * G(y + 39, 20) * G(x - 50, 15) * G(z - 18, 29)
        z += 1.52 * G(y + 22, 10) * G(np.abs(x) - 9, 7) * fade
        x += 1.97 * np.tanh(x / 6) * G(x, 19) * G(y + 22, 10) * fade
    # A borda inferior do queixo vira sob o corpo da mandíbula.
    y -= 1.23 * smooth(45, 86, y)
    # Sob o occipital, o osso da mandíbula se projeta sobre o pescoço.
    y += G(y + 76, 17) * G(z - 4, 27) * ((2.1 if q == 315 else 4.35) + 1.21 * lado)
    y += G(y + 85, 16) * G(z - 46, 26) * (5.64 if q == 315 else 0.16)
    y -= (9.34 if q == 315 else 1.56) * G(y + 55, 21) * G(z - 8, 22) * lado
    # Teto arredondado, sem facetas na convergência dos meridianos.
    topo = smooth(19, 53, y)
    raio = np.sqrt(np.maximum(0.000001, 1 - ((y - 16.65) / 68.42) ** 2))
    x = x * (1 - topo) + topo * (63.6 * raio * a)
    z = z * (1 - topo) + topo * (79.35 * raio * c - 1.46)
    if q == 589:
        y -= 5.28 * smooth(21, 79, y)
        x *= 1 + 0.075 * G(y + 74, 13) * G(z - 32, 31)
        x += 3.93 * G(y + 19.3, 14.46) * G(x, 20.25) * fade
        z += 1.18 * smooth(-52, -78, y) * smooth(-17, 39, z)
        z += 3.18 * G(y + 58, 9.31) * G(z - 61, 12) * G(x, 23)
        y -= 2.56 * G(y + 54.32, 19.86) * G(z - 13, 35) * lado
        y -= 2.2 * G(y + 68.81, 13.54) * G(z - 34, 29) * G(np.abs(x) - 32, 22)
        x -= np.sign(x) * 1.19 * G(y + 59, 13.86) * G(z - 12, 28) * lado
        x -= 2.32 * G(y + 39, 14.2) * G(x + 12, 36.3) * fade * smooth(-26, -33, y)
        y -= 2.26 * G(y + 53, 16) * G(x + 13, 21) * fade
        z -= 1.31 * G(x - 2, 15.4) * G(y + 17.73, 9.63) * fade
        # A rotação do maxilar desloca a boca e as arcadas em conjunto.
        x -= 6.26 * G(x + 4, 45) * G(y + 42, 19) * fade * smooth(-23, -35, y)
        x -= 5.27 * G(x - 36, 13.71) * G(y + 39, 15) * fade
        # A prega da bochecha sobe junto ao canto, abaixo da lente.
        y += 2.96 * G(x + 40, 9.61) * G(y + 29, 12.22) * fade
        z -= 1.7 * G(x + 31, 10.6) * G(y + 28.6, 9.23) * fade
        z += 1.56 * G(x + 3, 14) * G(y + 54, 11.2) * fade
        y[:65] -= 1.31 * G(x[:65] - 18, 12.42) * G(y[:65] + 49, 12.8) * fade[:65]
        # A comissura acompanha a linha oblíqua dos incisivos.
        # Pontos anatômicos do arco superior, de uma comissura à outra.
        guia = spline(
            x[65],
            [
                (-43, -24.22),
                (-37, -26.41),
                (-28, -29.94),
                (-19, -32.91),
                (-10, -34.79),
                (-1, -36.3),
                (11, -37.56),
                (22, -38.29),
                (34, -39.67),
            ],
        )
        # Preservar a continuidade entre os dois lados da comissura.
        y[65:] += (guia - y[65]) * G(d[65:], 10.53) * smooth(36.5, 24, np.abs(x[65])) * fade[65:]
        # Dissipar a mudança de curvatura acima da comissura mais próxima.
        canto = G(x + 34, 10.3) * G(y + 24, 10.3) * smooth(0.19, 2.7, d) * fade
        for _ in range(29):
            for p in (y, z):
                p += canto * (
                    0.16 * (np.roll(p, 1, 0) + np.roll(p, -1, 0) - 2 * p)
                    + 0.08 * (np.roll(p, 1, 1) + np.roll(p, -1, 1) - 2 * p)
                )
        y[:65] += (
            (1.44 * G(x[:65] + 1, 13.8) - 1.04 * G(x[:65] + 31, 10.3) * smooth(39, 30, np.abs(x[:65])))
            * G(d[:65], 8.4)
            * fade[:65]
        )
        # Estender a borda que envolve os incisivos do lado oposto.
        apoio = G(x[:65] - 16, 13.24) * G(y[:65] + 50, 11) * G(d[:65], 9.82) * fade[:65]
        x[:65] += 3.96 * apoio
        z[:65] += 1.98 * apoio
        y[:65] += 1.24 * apoio * G(x[:65] - 11, 10.8)
        curva = G(x[:65] - 21, 11.1) * G(d[:65], 5.2) * fade[:65]
        for _ in range(12):
            for p in (x[:65], y[:65], z[:65]):
                p += 0.25 * curva * (np.roll(p, -1, 1) + np.roll(p, 1, 1) - 2 * p)
    if q == 199:
        # A ponta acompanha a leve inclinação do sorriso.
        x -= 2.01 * G(y + 24.7, 16.3) * G(x, 22.13) * fade
    if q == 181:
        x += 1.12 * smooth(-72, -14, y) + 0.44 * smooth(8, 64, y)
        x -= 1.57 * G(y + 51, 12) * G(x, 26) * fade
    # A testa acompanha o esforço de cada expressão.
    ax = np.abs(x)
    arco = y - 35 + 1.11 * G(x, 15) - 2.19 * G(ax - 31, 15)
    cauda = smooth(48, 28, ax) * fade
    tensao = {199: 0.434, 181: 0.56, 315: 0.151, 589: 0.134, 703: 0.89}[q]
    linha = arco - {199: -4.28, 181: 0.87, 315: -1.0, 589: -3.0, 703: 2.46}[q]
    if q == 181:
        linha -= 0.97 * G(ax - 33, 10.62) + 0.87 * x / 34
        linha += 0.48 * G(x + 14, 12) - 0.72 * G(x - 11, 11)
        cauda *= 0.85 + 0.21 * smooth(-15, 27, x)
    z += (
        cauda
        * tensao
        * (
            0.338 * G(linha + 1.79, 1.96)
            - 1.45 * G(linha, 1.75)
            + 0.28 * G(linha - 4.24, 1.96)
            - 1.49 * G(linha - 6.44, 1.68)
        )
    )
    if q == 199:
        z += fade * (3.9 * G(ax - 13, 9) * G(y - 12, 6.4) - 2.8 * G(ax - 3.91, 1.49) * G(y - 16, 5.97))
    elif q == 315:
        z += fade * (3.3 * G(ax - 13, 11) * G(y - 9, 5.9) - 1.8 * G(ax - 3.5, 1.9) * G(y - 17, 5.21))
    else:
        z += fade * 2.81 * G(ax - 23, 18) * G(y - 23, 8.4)
        if q == 181:
            z += fade * (
                1.61 * G(ax - 23, 19.6) * G(y - 24.25, 7.42) - 1.37 * G(ax - 25, 19) * G(y - 13.92, 4.38)
            )
    # O arco das sobrancelhas projeta sombra sobre a órbita.
    z += fade * (2.2 * G(ax - 25, 14) * G(y - (14 if q == 199 else 22), 6.81))
    # Suavizar a curva da nuca sem alterar os lábios.
    peso = smooth(31, 3, z) * smooth(-6, -36, y) * smooth(-83, -70, y)
    for _ in range(15):
        for vert in (x, y, z):
            vert += peso * (
                0.151 * (np.roll(vert, 1, 0) + np.roll(vert, -1, 0) - 2 * vert)
                + 0.082 * (np.roll(vert, 1, 1) + np.roll(vert, -1, 1) - 2 * vert)
            )
    # A raiz da orelha se acomoda numa depressão contínua da têmpora.
    encaixe = G(y + 19, 18) * G(z + 18, 15)
    x *= 1 - 0.062 * encaixe
    earshade = G(np.abs(x) - 54, 9) * G(y + 18, 25) * smooth(28, -6, z)
    col = skin(y)
    col += (
        (0.09 * G(x + 13, 11) * G(y + 36.7, 7.16) + 0.057 * G(x - 13, 11) * G(y + 36.7, 7.16)) * fade
    )[..., None] * [1, 0.58, 0.34]
    # Tonalidade mais fria na calota, onde a luz de recorte encontra a testa.
    col *= 1 - (G(y - 57, 39) * smooth(-23, 27, z))[..., None] * [0, 0.064, 0.036]
    col *= 1 - (G(y + 50, 23) * G(ax - 48, 21) * smooth(1, 28, z))[..., None] * [0.119, 0.175, 0.178]
    col *= 1 - (0.208 * cauda * (G(linha, 1.49) + G(linha - 6.44, 1.51)))[..., None]
    # Sombra de contato sob o lóbulo e separação entre a mandíbula e a nuca.
    oc = lado * G(y + 46, 19) * G(z + 9, 13)
    col *= (
        1
        - (
            0.58 * oc
            + 0.54 * G(y + 63, 11) * smooth(15, -19, z)
            + 0.36 * G(y + 69, 7) * G(z - 21, 19) * lado
        )[..., None]
    )
    col += (0.016 * G(y + 22, 11) * G(z - 30, 19) * lado)[..., None] * [1, 0.57, 0.36]
    col += (0.119 * G(y + 68, 6.8) * G(x, 14) * fade)[..., None] * [1, 0.54, 0.34]
    # A luz sob a pele avermelha a ponta, as asas e as maçãs do rosto.
    col -= np.stack([0.063, 0.104, 0.048]) * (G(y + 25, 7.85) * G(x, 14.7) * fade)[..., None]
    col += (0.013 * G(y + 20.1, 8.9) * G(np.abs(x) - 40, 13) * fade)[..., None] * [1, 0.46, 0.28]
    col *= 1 - (0.063 * G(np.abs(x) - 4, 1.43) * G(y - 17, 3.8) * fade)[..., None]
    # Luz difusa nas asas e na base da ponta do nariz.
    col *= 1 - (G(y + 27.5, 5.51) * G(x, 15.07) * fade)[..., None] * [0.022, 0.133, 0.083]
    # Tons de contato dos lábios e volume das bochechas.
    col *= 1 - (0.28 * G(y + 36, 8.55) * G(np.abs(x) - 33, 11) * fade)[..., None]
    col *= 1 - (0.38 * G(y + 59.8, 5.42) * G(x, 15) * fade)[..., None]
    col += (0.077 * G(y + 70, 6) * G(x, 15) * fade)[..., None] * [1, 0.58, 0.33]
    col *= 1 - (0.078 * G(y + 34, 3.56) * G(x, 11.3) * fade)[..., None]
    col += (0.066 * G(y + 21, 5.34) * G(x, 9.25) * fade)[..., None] * [1, 0.51, 0.29]
    col *= 1 - (0.143 * G(y + 26.7, 4.8) * G(np.abs(x) - 15.6, 3.5) * fade)[..., None]
    col *= 1 - (0.157 * G(y + 28.6, 3.23) * G(np.abs(x) - 10.8, 5.23) * fade)[..., None]
    col *= (
        1 - ((0.46 if q == 181 else 0.688) * G(y - 14, 11.68) * G(np.abs(x) - 20, 21) * fade)[..., None]
    )
    col -= np.stack([0.024, 0.085, 0.053]) * (G(np.abs(x) - 38, 18) * G(y + 22, 12) * fade)[..., None]
    col *= (
        1
        - (
            0.275 * earshade
            + 0.25 * G(y + 1, 12) * G(np.abs(x) - 25, 18) * fade
            + 0.163 * G(y + 30.2, 3.7) * G(x, 16) * fade
        )[..., None]
    )
    col *= 1 - (G(d, 2.54) * mask)[..., None] * np.array([0.355, 0.652, 0.617])
    col[65:] *= 1 - (G(d[65:], 2.11) * mask[65:])[..., None] * 0.34
    col *= 1 - (0.27 * G(y - 5, 5.45) * G(z - 5, 36) * lado)[..., None]
    col *= (
        1
        - (
            (0.72 if q == 181 else 0.68)
            * G(np.abs(x) - w, 5.05)
            * G(d, 3.32)
            * fade
            * (1 if q == 181 else sm)
        )[..., None]
    )
    col *= 1 - (0.197 * G(y + 31.1, 4.34) * G(x, 15.25) * fade)[..., None]
    col += (0.081 * G(y + 22, 6.91) * G(x, 10.16) * fade)[..., None] * [0.7, 0.51, 0.32]
    col *= 1 - (0.032 * G(y + 25, 5.72) * G(np.abs(x) - 15, 4.2) * fade)[..., None]
    orb = G(np.abs(x) - 24, 19.4) * G(y, 16.8) * fade
    col *= (
        1
        - (0.162 * orb + 0.068 * G(np.abs(x) - 25, 20) * G(y + 15, 4.2) * fade + 0.36 * G(y + 82, 9.71))[
            ..., None
        ]
    )
    # Rubor da maçã e sombra sob a borda inferior da armação.
    col *= 1 - (0.108 * G(np.abs(x) - 36, 10.2) * G(y + 32, 8.5) * fade)[..., None]
    col *= 1 - (G(ax - 27, 18.4) * G(y + 11, 5.22) * fade)[..., None] * [0.243, 0.335, 0.361]
    col *= 1 - (G(ax - 35, 14.7) * G(y + 20.5, 10.22) * fade)[..., None] * [0.089, 0.118, 0.123]
    col *= 1 - (G(ax - 39, 12.9) * G(y + 28, 10.51) * fade)[..., None] * [0.064, 0.232, 0.21]
    col *= 1 - (G(ax - 13, 14.7) * G(y + 23, 9.66) * fade)[..., None] * [0.036, 0.126, 0.095]
    col *= 1 - (G(y + 78, 8.52) * G(z - 35, 19))[..., None] * [0.32, 0.47, 0.46]
    col *= 1 - (G(y + 65, 3) * G(x, 18) * fade)[..., None] * 0.11
    # Distribuir a sombra da base nasal pelos anéis que se esticam no susto.
    filtro = G(ax - 13, 9.4) * G(y + 31, 8.9) * fade
    for _ in range(7):
        col += filtro[..., None] * 0.22 * (np.roll(col, 1, 1) + np.roll(col, -1, 1) - 2 * col)
    if q == 181:
        # A pele do lábio fica mais corada e o canto perde a dobra do sorriso.
        col[:65] += (G(d[:65] - 3.83, 3.85) * G(x[:65], 14.28) * mask[:65])[..., None] * [
            0.261,
            0.063,
            0.095,
        ]
        col *= 1 - (0.29 * G(y + 33, 4.61) * G(x - 3, 11.18) * fade)[..., None]
        col += (
            (0.077 * G(x + 12, 10.67) * G(y + 41.31, 7.34) + 0.124 * G(x + 39, 18) * G(y + 33, 23)) * fade
        )[..., None] * [1, 0.51, 0.28]
        col *= 1 - (0.032 * G(x - 29, 23) * G(y + 36, 28) * fade)[..., None]
        col *= 1 + (0.94 * G(ax - 32, 16) * G(y + 35, 15) * fade)[..., None]
        col *= 1 - (0.095 * G(x - 14, 18) * G(y + 43, 17) * fade)[..., None]
        col *= 1 - (0.24 * G(x, 13.5) * G(y + 61, 3.5) * fade)[..., None]
        col *= 1 - (0.08 * G(y - 19, 7.61) * G(ax - 22, 17) * fade)[..., None]
        col *= 1 - (0.21 * G(y + 39, 6.9) * G(x - 2, 11.4) * fade)[..., None]
        col *= 1 - (0.148 * G(y - 46, 39) * fade)[..., None] * [0.67, 1.0, 0.72]
        col *= 1 - (0.51 * G(y - 26, 6.77) * G(ax - 23, 17.7) * fade)[..., None]
        col *= 1 - (0.42 * G(y + 79, 7.37) * G(z - 31, 36))[..., None]
        col *= 1 - (0.319 * cauda * (G(linha, 1.54) + G(linha - 6.44, 1.52)))[..., None]
        col *= 1 - (0.27 * G(y + 31.1, 2.75) * G(ax - 8, 6.52) * fade)[..., None]
        col *= 1 - (0.44 * G(y + 51, 18) * G(ax - 47, 14) * smooth(-17, 28, z))[..., None]
        col *= 1 - (0.32 * G(y - 2, 12) * G(ax - 42, 11) * fade)[..., None]
        col *= 1 - (0.14 * G(y + 32, 22) * G(x + 42, 16) * fade)[..., None]
        col *= 1 - (0.19 * G(y + 73, 12) * G(z - 12, 36))[..., None]
        col *= 1 + (0.041 * G(y + 24, 6.8) * G(x, 7.34) * fade)[..., None]
        col *= 1 + (0.21 * G(y + 29.13, 4.67) * G(x, 5.42) * fade)[..., None]
        col *= 1 + (0.61 * G(y + 4, 11.34) * G(x - 23, 16.1) * fade)[..., None]
        col *= 1 - (0.16 * G(y + 18, 4.76) * G(ax - 25, 16.1) * fade)[..., None]
        col *= 1 - (0.089 * G(y + 46, 15.76) * G(x + 16, 15.1) * fade)[..., None]
        col *= 1 + (0.29 * G(y + 16, 4.43) * G(ax - 25, 14) * fade)[..., None]
        col *= 1 - (0.03 * G(y + 35, 21) * G(x - 31, 18) * fade)[..., None]
        col *= 1 - (0.23 * G(y + 74, 8) * G(z - 33, 21))[..., None]
        col *= 1 + (0.21 * G(y + 69, 8) * G(x + 5, 18) * fade)[..., None]
        col *= 1 - (0.072 * G(y + 36, 15) * G(x - 16, 12) * fade)[..., None]
        # Variação de temperatura entre a têmpora iluminada e a metade em sombra.
        col *= 1 + (G(y - 49, 37) * G(x + 25, 28) * fade)[..., None] * [-0.079, 0.31, 0.35]
        col *= 1 - (G(y - 49, 41) * G(x - 26, 32) * fade)[..., None] * [0.17, 0.115, 0.11]
        col *= 1 + (G(y + 32, 18) * G(x + 34, 17) * fade)[..., None] * [0.16, 0.24, 0.16]
        col *= 1 - (G(y + 33, 18) * G(x - 39, 18) * fade)[..., None] * [0.018, 0.13, 0.21]
        col *= 1 + (G(y + 22, 11.3) * G(x, 12.7) * fade)[..., None] * [0.02, 0.33, 0.47]
        col *= 1 + (G(y + 15, 5.3) * G(x + 24, 15) * fade)[..., None] * [0.043, 0.26, 0.28]
        col *= 1 - (G(y + 68, 9) * G(x, 18) * fade)[..., None] * [0.14, 0.15, 0.083]
        col *= 1 + (0.36 * G(y + 80, 6) * G(z - 34, 23))[..., None]
    if q == 589:
        col *= 1 - (0.08 * G(y + 30, 4.18) * G(x, 15) * fade)[..., None]
        col += (0.29 * G(y + 18.34, 7.16) * G(x, 13.6) * fade)[..., None] * [1, 0.54, 0.31]
        col += (G(x + 9.88, 6.21) * G(y + 21.92, 4.13) * fade)[..., None] * [0.26, 0.091, 0.067]
        col += (G(x - 3.11, 10.52) * G(y + 25.1, 5.77) * fade)[..., None] * [0.32, 0.089, 0.053]
        col *= 1 - (0.14 * G(y + 25.6, 4.11) * G(x + 5, 11.6) * fade)[..., None]
        # A sombra começa sob a asa e segue a curva inferior da ponta.
        borda = y + 25.69 + 0.28 * (x + 8) + 0.026 * (x + 8) ** 2
        sombra = G(x + 7.08, 6.25) * G(borda, 1.71) * smooth(-12.1, -9.4, x) * fade
        col *= 1 - sombra[..., None] * [0.65, 0.86, 0.87]
        col += (G(x + 10.44, 5.56) * G(y + 22.91, 3.45) * fade)[..., None] * [0.11, 0.048, 0.037]
        col += (G(y + 31.93, 4.15) * G(x + 7, 15.74) * fade)[..., None] * [0.32, 0.096, 0.076]
        col += (G(y + 32.64, 4.48) * G(x - 3, 12.52) * fade)[..., None] * [0.17, 0.068, 0.056]
        col += (G(y + 29.44, 7.41) * G(x + 18.16, 9.71) * fade)[..., None] * [0.34, 0.16, 0.123]
        col *= 1 - (G(y + 27.36 + 0.16 * x, 2.74) * G(x + 1.7, 9.43) * fade)[..., None] * [
            0.152,
            0.19,
            0.194,
        ]
        col *= 1 - (G(y + 27.48, 3.44) * G(x, 11.78) * fade)[..., None] * [0.238, 0.455, 0.487]
        col *= 1 - (G(y + 26.95, 3.22) * G(ax - 4.88, 5.48) * fade)[..., None] * [0.088, 0.18, 0.21]
        col *= 1 + (0.21 * G(y + 42, 15.1) * G(x + 26, 11.6) * fade)[..., None]
        col *= 1 + (0.41 * G(y + 20, 14) * G(ax - 37, 17) * fade)[..., None]
        col *= 1 - (0.22 * G(y + 48, 14) * G(ax - 42, 16) * fade)[..., None]
        col *= 1 - (G(y + 26, 9.17) * G(x, 16.44) * fade)[..., None] * [0.03, 0.08, 0.081]
        col *= 1 - (0.33 * G(y + 8, 10.2) * G(x + 26, 16.1) * fade)[..., None]
        col *= 1 - (0.37 * G(y - 1.4, 9.95) * G(x - 29, 16.1) * fade)[..., None]
    if q == 199:
        nasal = np.abs(x + 1.71)
        # A luz do lado esquerdo atinge a ponta antes da base das asas.
        col += (G(y + 18.63, 6.22) * G(x + 1, 8.61) * fade)[..., None] * [0.19, 0.124, 0.135]
        col += (G(y + 24.88, 4.42) * G(nasal - 12.05, 4.21) * fade)[..., None] * [0.19, 0.079, 0.051]
        # A sombra para junto à face inferior da asa.
        base_asa = G(y + 30.12 + 0.31 * (ax - 10), 1.99) * G(ax - 11.43, 5.74) * G(z - 81.57, 3.94) * fade
        col *= 1 - base_asa[..., None] * [0.85, 0.92, 0.91]
        col *= 1 - (G(x + 10, 5.2) * G(y + 30.06 + 0.37 * (ax - 10), 2.17) * G(z - 81.46, 5.12) * fade)[
            ..., None
        ] * [0.49, 0.46, 0.52]
        col *= 1 - (G(y + 34.6 + 0.044 * x * x, 3.16) * G(x, 8.34) * fade)[..., None] * [0.59, 0.71, 0.78]
        col *= 1 + (0.55 * G(y + 31.63, 7.12) * G(x + 17.71, 11.34) * fade)[..., None]
        col += (G(y + 29.39, 4.93) * G(x + 2, 7.79) * fade)[..., None] * [0.54, 0.16, 0.088]
        col *= 1 - (G(nasal - 8.81, 2.22) * G(y + 30.74, 4.26) * fade)[..., None] * [0.17, 0.21, 0.23]
        col *= 1 - (G(nasal - 16.42, 1.82) * G(y + 25.44, 2.92) * fade)[..., None] * [0.24, 0.29, 0.31]
        col *= 1 - (0.14 * G(y + 20, 8.47) * G(x, 11) * fade)[..., None]
        col[:65] *= 1 - (0.36 * G(d[:65] - 0.63, 1.65) * mask[:65])[..., None]
        col[:65] += (G(d[:65] - 3.21, 2.87) * G(x[:65], 17.9) * mask[:65])[..., None] * [
            0.31,
            0.065,
            0.094,
        ]
        col[65:] *= 1 - (0.46 * G(d[65:] - 0.53, 1.39) * G(x[65:], 28.67) * mask[65:])[..., None]
        col *= 1 - (0.42 * G(y - 3, 12.48) * G(ax - 23, 19.38) * fade)[..., None]
        col *= 1 - (0.19 * G(y + 33, 3.86) * G(x, 8.47) * fade)[..., None]
        col *= 1 + (0.47 * G(y + 18, 6.42) * G(ax - 30, 18) * fade)[..., None]
        col *= 1 - (0.12 * G(y + 32, 5.18) * G(x, 16) * fade)[..., None]
        col *= 1 - (0.22 * G(y - 43, 17.4) * G(x - 17, 33) * fade)[..., None]
        col += (G(y + 27.08, 3.13) * G(nasal - 11.36, 4.3) * fade)[..., None] * [0.11, 0.033, 0.023]
        col *= 1 + (G(y + 38.16, 4.78) * G(x + 14.76, 9.88) * fade)[..., None] * [0.07, 0.13, 0.1]
        col += (G(y + 32.74, 4.36) * G(x + 14.29, 10.97) * fade)[..., None] * [0.215, 0.044, 0.031]
        col *= 1 - (G(y + 32.17, 4.46) * G(x + 15.4, 8.91) * fade)[..., None] * [0, 0.08, 0.05]
        col *= 1 - (G(y + 37.41, 3.82) * G(x - 7.97, 12.24) * fade)[..., None] * [0.32, 0.41, 0.46]
        col *= 1 + (G(y + 29.84, 3.39) * G(x - 7.13, 7.27) * fade)[..., None] * [0.32, 0.18, 0.16]
        col *= 1 + (G(y + 28.31, 4.43) * G(x + 16, 10.16) * fade)[..., None] * [0.12, 0.048, 0.084]
        col *= 1 - (G(y + 38.2, 3.46) * G(x + 15, 8.79) * fade)[..., None] * [0.15, 0.17, 0.14]
        col *= 1 - (G(y + 38.83, 2.39) * G(x + 10, 7.69) * fade)[..., None] * [0.12, 0.21, 0.13]
        col *= 1 - (G(y + 26.48, 4.31) * G(x + 13.49, 3.69) * fade)[..., None] * [0.07, 0.21, 0.22]
        col *= 1 + (G(y + 24.32, 5.42) * G(x + 8.71, 5.16) * fade)[..., None] * [0.14, 0.13, 0.13]
        col *= 1 - (G(y + 29.27, 2.23) * G(x + 11.07, 4.58) * G(z - 80, 4.14) * fade)[..., None] * [
            0.23,
            0.32,
            0.45,
        ]
        col *= 1 + (G(y + 27.78, 6.1) * G(x - 9.1, 5.41) * fade)[..., None] * [0.14, 0.053, 0.038]
        col *= 1 + (G(y + 33.24, 4.76) * G(x + 12.57, 6.92) * fade)[..., None] * [0.34, 0.12, 0.12]
        col *= 1 - (G(y + 22.2, 10.11) * G(x - 13.51, 5.87) * fade)[..., None] * [0.07, 0.14, 0.19]
        col *= 1 - (G(y + 27.88, 4.61) * G(x, 12.31) * fade)[..., None] * [0.14, 0.23, 0.26]
        col += (G(y + 30.24, 2.78) * G(x + 2.04, 6.82) * fade)[..., None] * [0.06, 0.014, 0.006]
        col *= 1 - (G(y + 27.4, 9.11) * G(x - 10.06, 7.11) * fade)[..., None] * [0.22, 0.34, 0.35]
        col += (G(ax - 15.6, 4.45) * G(y + 30.21, 3.31) * G(z - 74.51, 4.65) * fade)[..., None] * [
            0.25,
            0.04,
            0.029,
        ]
        col *= 1 + (G(y + 23.47, 8.21) * G(x + 8.74, 9.1) * fade)[..., None] * [0.03, 0.18, 0.22]
    if q == 181:
        col *= 1 - (G(y + 29.2, 3.1) * G(ax - 10.17, 4.75) * fade)[..., None] * [0.36, 0.49, 0.41]
        col *= 1 + (G(y + 22.3, 7.9) * G(x, 13.2) * fade)[..., None] * [0.09, 0.17, 0.21]
    if q == 181:
        col *= 1 - (G(y - 25, 4.76) * G(ax - 23, 16.24) * fade)[..., None] * [0.29, 0.47, 0.52]
        col *= 1 - (0.29 * G(x + 17, 12) * G(y + 41, 11) * fade)[..., None]
    if q == 181:
        col *= 1 - (0.15 * G(ax - 30, 18) * G(y + 23, 13) * fade)[..., None]
        col *= 1 + (0.24 * G(y - 18, 13) * G(x, 39) * fade)[..., None]
        col *= 1 + (0.23 * G(y + 26, 5.48) * G(x, 8.92) * fade)[..., None]
        col *= 1 + (0.29 * G(y + 28, 4.68) * G(ax - 11, 4.5) * fade)[..., None] * [1, 0.17, 0.03]
        col *= 1 - (0.16 * G(y + 21, 7.48) * G(x, 11) * fade)[..., None] * [0.16, 0.71, 0.65]
        col *= 1 + (0.13 * G(y + 32, 17) * G(x - 39, 14) * fade)[..., None] * [0.92, 0.09, 0.07]
        col *= 1 + (0.09 * G(y + 24, 5.72) * G(x, 11) * fade)[..., None]
    if q in (181, 199, 589):
        # Sombra da mandíbula, recorte sob a orelha e cor da têmpora.
        col *= 1 - (G(y - 53, 32) * fade)[..., None] * [0.012, 0.083, 0.014]
        col += (G(y - 63, 16.49) * G(x + 6, 14.43) * fade)[..., None] * [0.073, 0.048, 0.065]
        col *= 1 - (G(y + 74, 9.91) * G(x - 2, 21) * fade)[..., None] * [0.07, 0.16, 0.13]
        col *= 1 - (G(y + 36, 29) * G(x + 33, 14) * fade)[..., None] * [0.056, 0.091, 0.082]
        col *= 1 - (G(y + 57, 21) * G(z - 11, 31) * lado)[..., None] * [0.413, 0.53, 0.53]
        col *= 1 - (G(y + 76, 14.6) * G(z - 19, 28))[..., None] * [0.39, 0.53, 0.5]
    if q == 181:
        col *= 1 - (G(x + 8, 27) * G(y + 30, 22) * fade)[..., None] * [0.04, 0.129, 0.106]
        olheira = G(np.abs(x - 0.96) - 24.77, 13.2) * G(y + 11.91, 4.91) * fade
        col *= 1 - olheira[..., None] * [0.154, 0.345, 0.365]
        col += (
            G(y + 16.42, 4.06)[..., None]
            * G(x - 26, 10.11)[..., None]
            * fade[..., None]
            * [0.24, 0.071, 0.051]
        )
        col *= 1 - (G(x, 8.21) * G(y + 24, 9.7) * fade)[..., None] * [0.084, 0.149, 0.192]
        col += (G(x, 12.24) * G(y + 30.3, 4.08) * fade)[..., None] * [0.22, 0.061, 0.041]
        col *= 1 - (G(y + 23, 13) * G(x - 41, 10) * fade)[..., None] * [0.06, 0.23, 0.24]
        col *= 1 - (G(y + 59, 3.15) * G(x, 14) * fade)[..., None] * [0.13, 0.26, 0.27]
        col *= 1 - (G(y + 43, 7.27) * G(x - 3, 7.64) * fade)[..., None] * [0.082, 0.15, 0.16]
        col *= 1 - (G(y + 16, 3.73) * G(ax - 24, 13.6) * fade)[..., None] * [0.21, 0.29, 0.28]
        col *= 1 - (G(y + 39.61, 5.92) * G(x + 1, 8.36) * fade)[..., None] * [0.14, 0.245, 0.27]
        col += (G(y + 66.4, 10.65) * G(x + 6, 13.41) * fade)[..., None] * [0.083, 0.059, 0.038]
    if q == 199:
        col *= 1 - (G(y + 32.2, 4.36) * G(x + 10, 10.34) * fade)[..., None] * [0.085, 0.211, 0.209]
        col *= 1 - (G(y + 62.41, 3.7) * G(x, 15) * fade)[..., None] * [0.18, 0.22, 0.27]
        col += (G(y + 64.58, 9.27) * G(x + 11, 16.85) * fade)[..., None] * [0.19, 0.086, 0.065]
        col *= 1 - (G(y + 30.02, 3.51) * G(x + 11, 6.56) * fade)[..., None] * [0.25, 0.36, 0.32]
        col *= 1 - (G(y + 11.3, 5.84) * G(ax - 24, 14) * fade)[..., None] * [0.169, 0.27, 0.31]
        col *= 1 - (G(y + 30, 6.24) * G(x, 10.4) * fade)[..., None] * [0.02, 0.19, 0.23]
        col += (G(y + 28.26, 7.11) * G(x + 3.04, 9.06) * fade)[..., None] * [0.24, 0.053, 0.038]
    if q == 589:
        col *= 1 - (G(y + 53, 21) * G(x + 36, 16) * fade)[..., None] * [0.15, 0.24, 0.26]
        col *= 1 - (G(d, 1.98) * mask)[..., None] * [0.41, 0.62, 0.51]
        col *= 1 - (G(y + 31, 8.21) * G(x + 30, 10) * fade)[..., None] * [0.49, 0.58, 0.61]
        col *= 1 - (G(y + 31, 7.81) * G(x + 37, 5.46) * fade)[..., None] * [0.22, 0.34, 0.37]
        col *= 1 - (G(y + 64, 3.11) * G(x + 2, 15.13) * fade)[..., None] * [0.17, 0.28, 0.26]
        col *= 1 - (G(y + 20, 6.33) * G(x + 22, 14.67) * fade)[..., None] * [0.22, 0.34, 0.33]
        col += (G(y + 31.72, 4.54) * G(x + 15, 14.71) * fade)[..., None] * [0.18, 0.064, 0.043]
        col *= 1 - (G(y + 18, 12.6) * G(x, 14) * fade)[..., None] * [0.025, 0.137, 0.156]
        col *= 1 - (G(y + 48, 15) * G(x - 29, 13) * fade)[..., None] * [0.18, 0.39, 0.4]
        col[65:] *= 1 - (G(d[65:], 1.72) * G(x[65:] + 2, 29) * fade[65:])[..., None] * [0.56, 0.68, 0.7]
        col[:65] *= 1 - (G(d[:65], 2.16) * G(x[:65] - 22, 9) * fade[:65])[..., None] * [0.32, 0.55, 0.55]
    if q == 703 and not livre:
        col *= 1 - (G(y + 11, 18) * G(x + 49, 13) * fade)[..., None] * [0.14, 0.25, 0.32]
        col *= 1 - (G(y - 24, 7.5) * G(ax - 26, 18) * fade)[..., None] * [0.25, 0.44, 0.45]
        col += (G(y + 21.6, 7.6) * G(x - 3, 9.82) * fade)[..., None] * [0.157, 0.058, 0.056]
        col *= 1 - (G(y + 32, 6.41) * G(ax - 13, 6) * fade)[..., None] * [0.15, 0.25, 0.32]
        col *= 1 - (G(y + 33, 5.72) * G(ax - 27, 6.13) * fade)[..., None] * [0.17, 0.21, 0.29]
        col *= 1 - (G(y - 11, 5.48) * G(ax - 23, 15) * fade)[..., None] * [0.17, 0.29, 0.28]
        col *= 1 - (G(y + 12.7, 5.2) * G(ax - 24, 11) * fade)[..., None] * [0.19, 0.32, 0.34]
        col *= 1 - (G(y + 32, 4.2) * G(x, 13) * fade)[..., None] * [0.075, 0.16, 0.18]
        col *= 1 - (G(y + 53, 4.7) * G(x, 12) * fade)[..., None] * [0.27, 0.41, 0.41]
        col *= 1 - (G(y + 36, 5.7) * G(ax - 29, 6.6) * fade)[..., None] * [0.17, 0.33, 0.36]
        col *= 1 - (G(d, 1.57) * mask)[..., None] * [0.17, 0.32, 0.41]
        col *= 1 - (G(y + 28, 2.43) * G(ax - 9, 3.58) * fade)[..., None] * [0.41, 0.52, 0.55]
        col *= 1 - (G(y + 27, 6.6) * G(ax - 12, 2.57) * fade)[..., None] * [0.094, 0.24, 0.28]
        col *= 1 - (cauda * (G(linha, 1.27) + G(linha - 6.44, 1.39)))[..., None] * [0.26, 0.41, 0.45]
        col *= 1 - (G(y - 23, 8) * G(ax - 27, 16) * fade)[..., None] * [0.12, 0.27, 0.26]
        col *= 1 - (G(y + 12.7, 5.5) * G(ax - 24, 14) * fade)[..., None] * [0.14, 0.25, 0.26]
        col *= 1 - (G(y + 30, 5.5) * G(x, 14) * fade)[..., None] * [0.1, 0.21, 0.24]
        col += (G(y + 16.9, 7.33) * G(x + 4, 8) * fade)[..., None] * [0.169, 0.086, 0.053]
    # Corte real no interior da boca. A faixa liga os dois lábios por dentro.
    pts = np.stack([x, y, z], -1)
    # Regulariza o bordo inferior, preservando o ângulo e a abertura da boca.
    inferior = smooth(-55, -70, y) * smooth(-85, -79, y) * smooth(53, 28, z)
    for _ in range(6):
        pts += inferior[..., None] * (
            0.109 * (np.roll(pts, 1, 0) + np.roll(pts, -1, 0) - 2 * pts)
            + 0.121 * (np.roll(pts, 1, 1) + np.roll(pts, -1, 1) - 2 * pts)
        )
    # Distribui a curvatura do canto nos anéis vizinhos.
    dobra = G(np.abs(xf) - w, 7) * smooth(0, 0.4, np.cos(ang))
    for _ in range(1):
        pts += (0.126 * dobra[None, :, None] * G(d, 10)[..., None]) * (
            np.roll(pts, 1, 1) + np.roll(pts, -1, 1) - 2 * pts
        )
    roof = pts[65]
    floor = pts[64]
    deep = mask[64, :, None] * np.array([0, 0, 20])
    p0 = floor - deep
    p1 = roof - deep
    # Fora da abertura, os dois anéis de suporte acompanham a face.
    blend = mask[64, :, None] * smooth(0.03, 12 if q == 315 else 4.25, gap[:, None])
    p0 = (1 - blend) * (floor * 0.67 + roof * 0.33) + blend * p0
    p1 = (1 - blend) * (floor * 0.33 + roof * 0.67) + blend * p1
    pts = np.concatenate((pts[:65], [p0, p1], pts[65:]))
    # O interior usa pigmento escuro até a junção dos dois lábios.
    tinta = mask[64, :, None]
    co = col[64] * (1 - tinta) + np.array(rgba("34120e")[:3]) * tinta
    if q == 181:
        # A parede interna dobra logo na linha úmida dos lábios.
        col[64] *= 1 - 0.68 * tinta
        col[65] *= 1 - 0.77 * tinta
        co *= 1 - 0.73 * tinta
    col = np.concatenate((col[:65], [co, co], col[65:]))
    grid("Rosto", pts, "Pele", True, col=col)
    for side in [-1, 1]:
        x = side * (10.41 if q in (181, 199, 589) else 10.55)
        y = {181: -29.62, 589: -24.98, 199: -28.11}.get(q, -28.76)
        deslocamento = (
            3.93 * G(y + 19.3, 14.46) * G(x, 20.25)
            if q == 589
            else 1.12
            if q == 181
            else -2.01 * G(y + 24.7, 16.3) * G(x, 22.13)
            if q == 199
            else 0
        )
        ball(
            "Narina" + str(side),
            [
                x + deslocamento,
                y,
                volume(x, y)
                - (
                    9.28
                    if q == 589
                    else 1.69
                    if q == 703
                    else 5.46
                    if q == 199
                    else 0.35
                    if q == 181
                    else 0.38
                ),
            ],
            [3.36 if q in (181, 199, 589) else 2.05, 1.34 if q in (181, 199, 589) else 0.64, 0.52],
            "Narinas",
            rmat(0, 0, side * 12),
            20,
        )
    # Arcadas curvas com bordas arredondadas e leve separação dos incisivos.
    for sign in [-1, 1]:
        top = sign == 1
        # A coordenada de cada coroa é comum às poses. Os incisivos de baixo
        # são menores e o contato entre as duas fileiras fica desencontrado.
        limites = np.array(
            [-1, -0.855, -0.678, -0.507, -0.307, -0.008, 0.286, 0.491, 0.672, 0.843, 1]
            if top
            else [-1, -0.818, -0.62, -0.422, -0.221, 0.015, 0.212, 0.422, 0.631, 0.824, 1]
        )
        passos = 32
        segmentos = np.linspace(0, len(limites) - 1, passos * (len(limites) - 1) + 1)
        idx = np.minimum(segmentos.astype(int), len(limites) - 2)
        u = segmentos - idx
        largura = 39.33 if q == 315 else 36.28 if q == 589 else 30.58
        x = largura * (limites[idx] + u * (limites[idx + 1] - limites[idx]))
        a = np.abs(x)
        lado = 2 * u - 1
        seio = np.sin(pi * u)
        sep = G(np.minimum(u, 1 - u), 0.065)
        # Relevo discreto do esmalte e borda de contato arredondada.
        altura = np.array(
            [0.13, 0.05, -0.11, 0.19, -0.055, -0.116, 0.18, -0.15, 0.093, 0.07]
            if top
            else [0.06, -0.09, 0.14, -0.027, 0.056, -0.05, 0.097, -0.049, 0.05, 0.08]
        )[idx]
        edge = (-50.79 if q == 315 else -49.06 if q != 589 else -42.96) + (
            0.00775 if q == 315 else 0.00581 if q == 589 else 0.00722
        ) * x * x
        if q == 199:
            edge += 0.26 + 0.00336 * x * x + 0.126 * np.sin(0.34 * x + 0.1)
            # Os incisivos se encontram em uma curva contínua no sorriso.
            edge += sign * (-0.33 + 0.148 * abs(lado) ** 3.4 + 0.93 * seio * altura)
        else:
            edge += 0.086 * np.sin(x * 0.36 + 0.37) + sign * (
                -0.149 + 0.227 * abs(lado) ** 4.52 + 0.043 * sep + altura * 0.67 * seio
            )
        if q == 315:
            # A mordida acompanha a profundidade dos molares no perfil.
            edge += 0.133 * (np.sqrt(x * x + 14.44) - 3.8) - 0.00228 * x * x + 0.31 * np.sin(x * 0.32)
        if q == 589:
            edge += -1.45 - 6.28 * (x / 35.0) + 0.13 * np.sin(0.19 * x) - 0.00137 * x * x
            # Leve sobreposição no centro da mordida durante o mergulho.
            edge -= sign * (0.205 * G(x - 1, 17.44) + 0.26 * G(x - 19, 7.6))
        elif q == 199:
            # O centro dos incisivos fica ligeiramente abaixo das pontas laterais.
            edge -= 0.31 + 0.67 * (x / 31.0) ** 3 + 0.00402 * x * x
            edge += 0.25 * G(x + 11, 6.45) - 0.118 * G(x - 9, 4.47)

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
        y = edge + sign * section[:, 0:1] * (1.47 if q == 315 and top else 1.138 if q == 315 else 1.0)
        z = (
            (50 if q in (181, 703) else 67.09 if q == 315 else 65.14 if q == 589 else 61.27)
            - (0.01346 if q == 315 else 0.0113 if q == 589 else 0.0128) * x * x
            + section[:, 1:2]
            - 0.064 * sep
            + 0.118 * seio**1.47
            - (0 if top else (1.06 if q == 315 else 1.08))
        )
        # O sulco se estreita na direção da raiz. A cor acompanha a curvatura.
        profundidade = section[:, 0:1]
        z -= 0.087 * lado**4 * G(profundidade, 3.85)
        tooth = (
            np.array(rgba("faf4ec")[:3])
            * (
                1
                - 0.039 * sep
                - 0.217 * (a / 33) ** 3
                - 0.137 * G(profundidade, 0.92)
                - 0.152 * smooth(3, 13, profundidade)
            )[..., None]
        )
        tooth *= (0.989 + 0.011 * seio + 0.027 * np.sin(idx * 7.8) * seio)[None, :, None]
        if not top:
            tooth *= np.array([0.91, 0.91, 0.905])
        if q == 199:
            z += 3.83 * G(profundidade, 8.92) * (1 - 0.32 * smooth(18, 31, a))
            z += ((0.116 if top else 0.048) * seio + 0.013 * lado**4) * G(profundidade, 5.24)
            z += (0.121 if top else 0.073) * np.sin(idx * 3.93) * seio + 0.092 * np.sin(0.49 * x)
            if not top:
                z += 0.87
            # Recuo central para que o esmalte fique atrás dos lábios mesmo a 85°.
            z -= 0.551 * G(x - 4.1, 8.4) * G(profundidade, 4.61)
            tom_base = tooth.copy()
            tooth *= 1 - (0.032 * sep * G(profundidade, 3.72) + 0.015 * G(profundidade, 1.28))[..., None]
            tooth *= 1 + (0.099 * np.sin(idx * 11.13 + 0.4) * seio)[None, :, None]
            # Os molares viram para dentro e entram na sombra dos cantos.
            volta = smooth(0.715, 0.97, a / largura)
            z -= volta * (2.67 + 1.96 * G(profundidade, 1.94))
            tooth *= 1 - smooth(0.798, 0.972, (a + 0.52 * smooth(12, 24, x)) / largura)[None, :, None] * [
                0.97,
                0.992,
                0.996,
            ]
            tooth *= 1 + (0.299 * G(x + 15, 11.22) - 0.119 * G(x - 14, 14.1))[None, :, None]
            # As bordas se iluminam de forma contínua nos incisivos.
            tooth *= 1 + (0.19 * G(profundidade, 0.79) * G(x - 4, 19.74))[..., None]
            # O contato escurece sob a borda arredondada de cada coroa.
            contato = (
                G(profundidade, 1.06)
                * (1 - 0.54 * smooth(13, 28, a))
                * (0.61 + 0.21 * np.cos(x * 0.27) + 0.48 * G(x + 13, 9.4))
            )
            tooth *= 1 - contato[..., None] * [0.178, 0.128, 0.11]
            # Transição da face vestibular para a sombra sob o lábio.
            # A luz refletida pela bochecha alcança o canino sem clarear o canto.
            tooth *= 1 + (0.19 * G(x - 13, 10.25) * G(profundidade - 2.64, 3.19))[..., None] * [
                1.0,
                0.915,
                0.772,
            ]
            tooth *= 1 - (0.106 * smooth(-4, 23, x) + 0.18 * smooth(16, 27, a))[None, :, None]
            tooth *= 1 + 0.19 * G(x + 12, 10.4)[None, :, None]
            tooth *= 1 - (G(profundidade - 0.6, 1.75) * G(x - 5, 18))[..., None] * [0.19, 0.17, 0.14]
            tooth *= np.array([1.056, 0.995, 0.974])
            tooth *= 1 - (0.218 * G(x - 6, 15.2) * G(profundidade - 1.12, 2.26))[..., None]
            tooth *= 1 + (0.15 * G(x + 13, 10.44) * G(profundidade - 3.52, 2.12))[..., None]
            tooth *= 1 - (G(profundidade, 1.91) * G(x + 15, 8.5) * (0.34 + 0.66 * seio))[..., None] * [
                0.32,
                0.25,
                0.18,
            ]
            if not top:
                tooth *= 0.975 - (0.202 * G(x + 13, 8.35) - 0.093 * G(x - 12, 7.33))[None, :, None]
                tooth *= 1 + (0.083 * np.cos(idx * 4.81 + 0.51) * seio)[None, :, None]
            else:
                # Meia-sombra do lábio superior, mais fria perto dos incisivos.
                tooth *= 1 - (smooth(0.37, 4.61, profundidade) * G(x - 4, 22.5))[..., None] * [
                    0.414,
                    0.37,
                    0.306,
                ]
                tooth *= 1 - (0.173 * G(profundidade - 0.72, 1.31) * G(x + 11, 11.8))[..., None]
                tooth *= 1 - (0.194 * G(profundidade - 5.4, 2.1) * G(x - 7, 18.4))[..., None]
            # O plano de cada incisivo reage à luz de forma independente.
            tooth *= 1 - (0.123 * sep * G(profundidade, 3.7))[..., None]
            tooth *= 1 + (0.13 * np.cos(0.54 * x + 0.1) * G(profundidade - 1.92, 2.08))[..., None]
            if top:
                tooth *= 1 + (0.19 * G(x, 19.7) * G(profundidade - 2, 2.9))[..., None]
        # As extremidades recuam para dentro da cavidade e terminam em curva.
        lateral = smooth(0.89, 1, a / np.max(a))
        z -= lateral * (2.15 + 1.14 * G(section[:, 0:1], 0.94))
        y = edge + (y - edge) * (1 - 0.23 * lateral)
        z -= (2.21 if q == 315 else 0.4) * smooth(0.7, 1, a / a.max())
        fundo = 1 - 0.986 * smooth(0.847, 0.995, a / np.max(a))[None, :, None]
        tooth *= fundo
        if q == 199:
            tom_base *= fundo
        if q == 589:
            # A sombra sob o lábio superior cresce em direção à comissura distante.
            if top:
                tooth *= 1 - (0.53 * smooth(3.1, 9, profundidade) * G(x - 8, 31))[..., None] * [
                    1.0,
                    0.94,
                    0.87,
                ]
                tooth *= 1 - (0.31 * smooth(1, 26, x))[None, :, None]
            else:
                tooth *= 1 + (0.096 * G(x, 23))[None, :, None]
                tooth *= 1 - (0.79 * smooth(18.4, 28.2, x))[None, :, None]
            tooth *= (
                1 + (G(profundidade, 1.34) * (0.27 * G(x - 8, 18.3) + 0.35 * G(x - 19, 7.64)))[..., None]
            )
            # Os incisivos acompanham a inclinação do lábio.
            z += 0.098 * lado**4 * G(profundidade, 4.7) - 0.069 * seio * G(profundidade, 7.1)
            if not top:
                z += 0.94 * G(profundidade, 2.11) * G(x - 2.1, 18.1) + 0.36 * G(x - 19, 9.31) * G(
                    profundidade, 2.51
                )
                z -= 1.61 * G(x - 22, 11) * G(y + 49, 9.1)
            z -= 1.37 * G(x + 24, 9.41) * G(profundidade, 8.6)
            z += (1.49 if top else 1.85) * G(profundidade, 7.42) * G(x, 25.31)
            z += 1.09 * G(x - 19, 10.6) * G(profundidade, 6.31) - 1.21 * smooth(18, 32, x)
            z -= 0.69 * G(x - 25, 8.8) * G(profundidade, 5.81)
        if q == 589:
            tooth *= (
                1
                - (
                    0.018 * sep * G(profundidade, 5.4)
                    + 0.22 * smooth(1.8, 6, profundidade)
                    + 0.07 * G(profundidade, 1)
                )[..., None]
            )
            tooth *= 1 + (0.027 * np.cos(x * 0.6) * seio)[None, :, None]
        if q == 589 and not top:
            # O arco inferior afasta-se da bochecha sem recuar a aresta visível.
            z -= (2.05 + 2.74 * smooth(11, 28, a)) * smooth(-48, -55, y)
        if q == 315 and not top:
            # A raiz da arcada inferior recua para acompanhar a mandíbula.
            z -= 4.7 * smooth(-50, -64, y) + 0.94 * smooth(13, 30, a)
        # Fechamento curvo, sem borda plana atrás dos últimos molares.
        px = np.broadcast_to(x, y.shape).copy()
        px += (
            smooth(0, 11, profundidade)
            * (0.51 * np.sin(x * 0.235) - 0.034 * x)
            * smooth(0.94, 0.61, a / largura)
        )
        if q == 199:
            px *= 1 - (0.019 + 0.041 * smooth(12, 23, x)) * smooth(11, 29, a)
            px *= 1 - 0.054 * volta * G(profundidade, 2.4)
        if q == 589:
            px += 1.73 * smooth(5, 24, px) - 2.04 * G(y + 39, 20.7) * G(px + 12, 36.3)
            px -= 6.26 * G(px + 4, 45) * G(y + 42, 19) * smooth(-23, -35, y)
            px -= 3.1 * G(px - 36, 14) * G(y + 39, 15)
            px += 2.66 * smooth(-12, 18, px) * smooth(-32, -46, y)
            if not top:
                px += 2.14 * smooth(5, 21, px) * smooth(-41, -51, y)
                z += 0.49 * smooth(5, 21, px) * smooth(-41, -51, y)
        if q == 315:
            # A separação dos molares fica mais aparente de perfil.
            tooth *= 1 - (0.215 * sep * G(profundidade, 6.8) + 0.21 * G(profundidade, 1.02))[..., None]
            tooth *= 1 + (0.13 * seio * G(profundidade - 3.1, 2))[..., None]
            # Os molares no fundo da boca acompanham a comissura, sem um corte reto.
            px *= 1 - 0.045 * smooth(24, 39, np.abs(px)) * smooth(1, 12, np.abs(y + 46.9))
        if q == 315 and not top:
            px *= 1 - 0.174 * smooth(-45, -64, y) * smooth(14, 33, np.abs(px))
        for idx, dir in [(0, -1), (-1, 1)]:
            center = np.array([px[:, idx].mean(), y[:, idx].mean(), z[:, idx].mean()])
            center[0] += dir * 1.34
            for linha, cc in zip((px, y, z), center):
                linha[:, idx] = cc
            tooth[:, idx] *= 0.3
            if q == 199:
                tom_base[:, idx] *= 0.3
        obj = grid(
            "Dentes" + str(sign),
            np.stack([px, y, z], -1),
            "Osso",
            loop=True,
            flip=not top,
            col=tom_base if q == 199 else tooth,
        )
        if q in (199, 315, 589):
            # A cor do esmalte acompanha a exposição de cada arcada.
            cores = obj.data.color_attributes
            camada = cores.new(name=poses[q], type="FLOAT_COLOR", domain="POINT")
            rgb = np.clip(tooth.reshape(-1, 3), 0, 1)
            camada.data.foreach_set("color", np.c_[rgb, np.ones(len(rgb))].astype("f").ravel())
            cores.active_color_index = 0
    return pts, col


def orelha(side):
    # Pavilhão contínuo, com concha côncava e hélice enrolada na parte externa.
    t, r = np.meshgrid(np.arange(64) * 2 * pi / 64, np.linspace(0.002, 1, 31))
    v = r * np.sin(t)
    u = r * np.cos(t)
    # Hélice, anti-hélice, concha e trago. O lóbulo se prende à face pelo lado inferior.
    helix = G(r - 0.806, 0.171)
    rim = G(r - 0.43, 0.136) * smooth(-0.26, 0.047, v)
    concha = G(u - 0.171, 0.32) * G(v + 0.096, 0.201)
    trago = G(u - 0.587, 0.32) * G(v + 0.146, 0.247)
    lobulo = G(v + 0.638, 0.323) * G(u - 0.075, 0.615)
    x = (
        60.87
        - 6.51 * u
        + 6.01 * v
        + 5.33 * helix
        + 5.63 * rim
        - 4.3 * concha
        + 6.56 * trago
        + 3.45 * lobulo
        - 4.65 * r**6
    )
    y = (
        (-21.84 if q == 315 else -17.58)
        + 22.73 * v
        - 1.82 * G(u - 0.14, 0.53) * G(v + 0.87, 0.47)
        + 2.12 * G(v + 0.95, 0.154)
    )
    z = (-9.21 if q == 315 else -16.8) + 20.37 * u - 2.09 * v + 3.11 * lobulo + 3.04 * rim - 5.46 * trago
    cor = (
        1.0
        - 0.63 * G(r - 0.577, 0.149) * smooth(-0.61, -0.09, v)
        - 0.66 * concha
        + 0.076 * helix
        - 0.08 * rim
        - 0.31 * G(r, 0.48)
        + 0.042 * lobulo
        + 0.31 * trago
        + 0.35 * G(v + 0.39, 0.16) * G(u - 0.28, 0.32)
    )
    col = skin(x) * cor[..., None] * (1 - 0.42 * G(v + 0.7, 0.29) * G(u, 0.57))[..., None]
    col[..., 1:] *= (0.879 - 0.389 * G(r, 0.62))[..., None]
    if q in (181, 199):
        # A borda baixa junto ao lóbulo e se afasta da têmpora no topo.
        # A concha e a anti-hélice dividem o relevo interno.
        altura = spline(
            v,
            [
                (-1, 53),
                (-0.82, 57),
                (-0.56, 59.2),
                (-0.29, 61.1),
                (0, 63.6),
                (0.28, 65.38),
                (0.61, 66.04),
                (0.85, 65.4),
                (1, 63.1),
            ],
        )
        bordo = G(r - 0.805, 0.194)
        raiz = smooth(0.25, 0.95, u)
        # O plano da orelha roda para a frente para expor a concha. O lóbulo
        # se liga à têmpora por uma curva larga, abaixo do trago.
        x = altura + 4.4 * bordo - 4.37 * r**7 - 9.46 * u - 3.18 * raiz
        x += 3.16 * G(r - 0.443, 0.196) * smooth(-0.41, -0.06, v) - 4.26 * concha + 5.01 * trago
        x += 3.62 * lobulo - 2.17 * G(v + 0.32, 0.39) * G(u + 0.63, 0.55)
        x -= 1.89 * G(v - 0.5, 0.7) * G(u + 0.69, 0.49)
        x += 1.47 * G(v + 0.65, 0.27) * G(u + 0.24, 0.49)
        x -= 1.27 * G(v + 0.82, 0.17) * G(u + 0.48, 0.4)
        x -= 2.39 * G(v + 0.59, 0.37) * G(u + 0.65, 0.39) + 1.06 * G(v - 0.34, 0.58) * G(u + 0.72, 0.38)
        y = -16.65 + 22.76 * v + 3.26 * G(v - 0.65, 0.38) * G(u + 0.31, 0.52) - 0.22 * G(v + 0.88, 0.27)
        z = -13.51 + 18.13 * u - 1.47 * v + 2.84 * rim - 4.21 * trago + 2.95 * lobulo
        cor = (
            0.91
            - 0.48 * G(r - 0.606, 0.171) * smooth(-0.53, 0.14, v)
            - 0.65 * concha
            - 0.41 * G(u - 0.19, 0.24) * G(v - 0.12, 0.25)
        )
        cor += 0.08 * G(v + 0.49, 0.37) - 0.38 * G(v + 0.85, 0.26)
        cor *= (
            1
            - 0.32 * G(v + 0.64, 0.27) * G(u + 0.47, 0.42)
            - 0.38 * G(u - 0.09, 0.38) * G(v - 0.13, 0.36)
        )
        cor -= 0.21 * G(v + 0.63, 0.18) * G(u + 0.46, 0.27)
        cor += 0.21 * G(v - 0.4, 0.39) * G(u - 0.08, 0.47)
        cor *= 1 - 0.54 * G(v - 0.119, 0.34) * G(u - 0.19, 0.47)
        cor = np.maximum(cor, 0.103)
        col = skin(x) * cor[..., None]
        col[..., 1:] *= (0.91 - 0.27 * G(r, 0.59))[..., None]
        col *= 1 - (G(v + 0.67, 0.24) * G(u + 0.28, 0.61))[..., None] * [0.09, 0.31, 0.43]
        if side > 0:
            x -= (
                4.07 * G(v - 0.61, 0.6)
                + 1.71 * G(v + 0.38, 0.52)
                + 2.11 * G(v + 0.65, 0.2) * G(u + 0.35, 0.36)
            )
            # O contorno inferior retorna à têmpora gradualmente.
            x -= 4.68 * G(v + 0.71, 0.32) * G(u + 0.58, 0.55) + 2.46 * G(v + 0.67, 0.26) * G(
                u + 0.08, 0.33
            )
            x += 1.31 * G(v + 0.19, 0.35) * G(u + 0.57, 0.46)
            # A parede interna da concha acompanha a têmpora mesmo no fundo da cavidade.
            x += 3.51 * G(u - 0.176, 0.338) * G(v + 0.1, 0.25)
            y += 3.84
            z -= 2.06
        if side < 0:
            y += 1.76 * G(v - 0.56, 0.63)
            x += 1.84 * G(v - 0.53, 0.45) - 1.41 * G(v + 0.68, 0.3)
            col *= 1 - (G(u - 0.13, 0.32) * G(v - 0.21, 0.45))[..., None] * [0.24, 0.32, 0.34]
        x += 1.09 * G(u - 0.176, 0.338) * G(v + 0.1, 0.25)
        # Suavização circular na hélice, sem borrar a cavidade.
        for _ in range(8):
            for eixo in (x, y, z):
                eixo += (
                    0.184
                    * smooth(0.33, 0.69, r)
                    * (np.roll(eixo, 1, 1) + np.roll(eixo, -1, 1) - 2 * eixo)
                )
    if q == 589:
        y -= 1.66
        x += 3.94
        z += 1.54
        col *= 1 - (G(u - 0.37, 0.35) * G(v + 0.16, 0.36))[..., None] * [0.27, 0.39, 0.39]
    if q == 703:
        col *= 1 - (G(v - 0.15, 0.44) * G(u - 0.05, 0.54))[..., None] * [0.36, 0.47, 0.51]
        x -= 1.4 * G(v + 0.64, 0.33)
    if q == 315:
        z -= 2.33
        y += 1.94 * G(v - 0.47, 0.67)
        x += 2.18 * G(v + 0.47, 0.61)
        col *= 1 - (G(v - 0.14, 0.51) * G(u - 0.21, 0.47))[..., None] * [0.34, 0.49, 0.56]
    # Face interna do pavilhão fechada até a raiz.
    pt = np.stack([side * x, y, z], -1)
    base = pt[-1].copy()
    raiz = np.array([side * 49, -16.45, -17.5])
    curva = np.linspace(0, np.pi / 2, 11)[1:, None, None]
    pele = base[None] + (raiz - base[None]) * (1 - np.cos(curva))
    pele[:, :, 0] -= side * 2.31 * np.sin(2 * curva[:, :, 0])
    pele[:, :, 2] -= 2.4 * np.sin(2 * curva[:, :, 0])
    pt = np.concatenate([pt, pele])
    col = np.concatenate([col, np.repeat(col[-1:], len(curva), 0)])
    grid("Orelha" + str(side), pt, "Pele", True, col=col, flip=side < 0)


def testa(pele, x, y, atributo=None):
    # Interpolar a superfície final mantém os pelos sobre a curvatura do crânio.
    indices = np.arange(59) * (1 if x[0, 0] >= 0 else -1)
    frente = pele[67:][:, indices].copy()
    frente[:, :, 0] = np.abs(frente[:, :, 0])
    dados = frente[:, :, 2] if atributo is None else atributo[67:][:, indices]
    # A malha é simétrica. A primeira metade da frente tem X crescente.
    xs = np.abs(x[0])
    alturas = np.array([np.interp(xs, r[:, 0], r[:, 1]) for r in frente])
    profundidades = np.array([np.interp(xs, r[:, 0], f) for r, f in zip(frente, dados)])
    return np.column_stack(
        [np.interp(alvo, ys, zs) for alvo, ys, zs in zip(y.T, alturas.T, profundidades.T)]
    )


def olho(side, superficie):
    pele, pigmento = superficie
    name = str(side)
    center = np.array(
        [
            (20.47 if q == 315 else (26.85 if side > 0 else 26.66) if q == 589 else 24.77) * side
            + (0.96 if q == 181 else 0),
            (-3.12 if q == 703 else 1.06 if q == 199 else -0.29 if q == 589 else 0.68),
            64.06 if q == 315 else (61.51 if side > 0 else 65.49) if q == 589 else 54.32,
        ]
    )
    if livre:
        center = livre.centro(side)
    radius = 14.16
    ball("Globo" + name, center, [radius] * 3, "Esclera", n=52)
    az, el = {
        181: (4.04, -0.43),
        199: (6.3, -1.26),
        315: (-12.41, 11.15),
        589: ((17.29 if side == 1 else 12.01), 18.84),
        703: (1.41, 15.58),
    }[q]
    rot = rmat(
        az
        - side
        * (
            11.66
            if q == 703
            else 0.68
            if q == 199
            else -1.88
            if q == 589
            else 0.88
            if q == 315
            else 1.78
            if q == 181
            else 1.81
        ),
        el,
    )
    if livre:
        rot = rmat(*livre.olhar(side))
    # Íris de geometria independente, sobre uma calota do globo.
    a, r = np.meshgrid(np.arange(96) * 2 * pi / 96, np.linspace(0.001, 1, 15))
    t = r * (5.56 if q == 589 else 6.01 if q == 315 else 6.58 if q == 181 else 6.14)
    if livre:
        t = r * livre.raio
    iris = np.stack([np.cos(a) * t, np.sin(a) * t, np.sqrt((radius + 0.12) ** 2 - t * t)], -1) @ rot.T
    cor = (
        np.array(rgba("6c472f")[:3])
        * (0.93 + 0.15 * np.sin(45 * a + 0.8 * np.cos(8 * r)) - 0.24 * np.sin(a))[..., None]
    )
    cor *= 1 - 0.79 * smooth(0.8, 0.994, r)[..., None]
    if q == 181:
        # Fibras radiais e anel limbar castanho. A margem de baixo recebe luz refletida.
        fibras = 0.086 * np.sin(a * 62 + r * 2.2) + 0.083 * np.cos(a * 31 - r * 4)
        reflexo = G(r - 0.77, 0.21) * (0.8 - 0.67 * np.sin(a))
        cor = np.array(rgba("543725")[:3]) * (0.95 + fibras)[..., None] + reflexo[..., None] * [
            0.119,
            0.089,
            0.062,
        ]
        cor *= 1 - 0.63 * smooth(0.76, 1, r)[..., None]
        cor *= 1 - 0.45 * smooth(0.13, 0.96, np.sin(a) * r)[..., None]
        halo = G(t * np.cos(a) + 2.61 + 0.23 * side, 1.52) * G(t * np.sin(a) - 2.24 + 0.14 * side, 1.42)
        cor += halo[..., None] * [0.15, 0.141, 0.135]
        cor += ((0.066 + 0.016 * np.cos(24 * a)) * G(r - 0.73, 0.113) * G(np.sin(a) + 0.76, 0.52))[
            ..., None
        ] * [1.0, 0.84, 0.76]
    grid("Íris castanha" + name, center + iris, "Castanho", True, col=cor, flip=True)
    ball(
        "Pupila" + name,
        center + rot @ np.array([0, 0, 13.77]),
        [3.56 if q in (589, 315) else 3.74 if q == 181 else 3.92 if q == 199 else 4.03] * 2 + [0.86],
        "Pupila",
        rot,
        32,
    )
    # A reflexão da janela se desloca sobre as duas córneas.
    if q == 181:
        foco = [-2.61 - 0.23 * side, 2.24 - 0.14 * side, 13.99]
        raio = [0.88 - 0.11 * side, 0.77 + 0.034 * side, 0.56]
    else:
        foco = [-2.1, 2.85, 13.98]
        raio = [0.84, 0.84, 0.46]
    ball("Brilho" + name, center + rot @ np.array(foco), raio, "Luz", rot, 16)
    # A pálpebra fecha sobre a esfera e se funde à órbita.
    for sign in [-1, 1]:
        t, v = np.meshgrid(np.linspace(-1, 1, 91), np.linspace(0, 1, 32))
        u = 17.35 * t
        h = {
            181: (9.97, 7.98),
            199: (5.73 + side * 0.3, 8.35),
            315: (7.67, 9.39),
            589: (12.74, 11.79),
            703: (4.54 + side * 0.45, 8.03),
        }[q][sign < 0]
        # As pálpebras partilham os dois cantos, mesmo com o olhar enviesado.
        abertura = np.maximum(
            0,
            1
            - (
                t
                / (
                    0.788
                    if q == 315
                    else 0.768
                    if q == 589
                    else 0.641
                    if q == 199
                    else 0.612 - 0.016 * side
                    if q == 181
                    else 0.711
                )
            )
            ** 2,
        )
        limite = smooth(0.705, 0.387, abs(t))
        canto = side * t * ({199: 0.34, 315: 1.41, 589: 0.82, 181: 0.94, 703: 1.19}[q])
        edge = sign * h * abertura ** (0.613 if q == 315 else 0.505 if q == 199 else 0.649) + canto
        if q == 589:
            if sign < 0:
                edge += limite * (1.74 * G(t - 0.36, 0.41) if side > 0 else -0.98 * G(t + 0.26, 0.36))
            elif side > 0:
                edge -= 1.96 * limite
        if q == 181:
            # A comissura desce e a margem inferior apoia-se na maçã.
            # Canto lacrimal ligeiramente abaixo do canto externo.
            edge = -3.47 + 0.66 * side * t - 0.09 * side
            if sign < 0:
                # A margem inferior fica mais plana sob a íris que nos cantos.
                normalizado = np.clip(t / (0.612 - 0.016 * side), -1, 1)
                edge -= np.sqrt(1 - abs(normalizado) ** 2.58) * (
                    5.51 + 0.11 * G(t + 0.28, 0.31) - 0.32 * G(t + side * 0.48, 0.18)
                )
            else:
                edge += abertura**0.473 * (
                    10.24 + 0.22 * side - 0.21 * G(t - 0.39, 0.31) + 0.44 * side * t
                )
        if q == 199:
            # A maçã levanta a região central da margem inferior durante o sorriso.
            edge = -1.57 + 0.52 * side * t
            if sign < 0:
                edge += abertura**0.67 * (-3.63 + 1.18 * G(t - 0.08 * side, 0.38) - 0.41 * side * t)
            else:
                edge += abertura**0.51 * (7.49 + 0.17 * side + 2.14 * side * t)
        if q == 703:
            # O fecho dirige os olhos à caneta, com a pálpebra superior relaxada.
            edge = -1.26 + side * 0.63 * t
            if sign > 0:
                edge += abertura**0.57 * (3.68 + 0.52 * side + 0.53 * side * t)
            else:
                edge -= abertura**0.58 * (6.53 - 0.21 * side * t)
        if q == 315:
            if sign > 0:
                edge += limite * (side * t * 3.03 - 2.25 * G(t + 0.28 * side, 0.463))
            else:
                edge += limite * (1.41 * G(t - 0.086 * side, 0.516) - side * t * 1.33)
        if livre:
            edge = livre.palpebra(t, side, sign)
        y = edge + sign * (19.8 - np.abs(edge)) * v
        rr = (radius + 0.24) ** 2 - u * u - y * y
        globe = np.where(rr > 7.84, np.sqrt(np.maximum(rr, 0)), 2.8 + (rr - 7.84) / 5.6) + center[2]
        x = u + center[0]
        y += center[1]
        surf = testa(pele, x, y)
        # A borda segue o globo e se dissolve no plano orbital.
        dist = globe - surf + 0.37
        # A união da órbita com a pálpebra perde altura antes de terminar na pele.
        z = surf + 0.5 * (dist + np.sqrt(dist * dist + 21.3)) + 0.46 * G(v - 0.04, 0.19)
        if sign < 0:
            z += (
                ({199: 2.22, 181: 0.12, 589: 0.89, 315: 0.44, 703: 0.83}[q])
                * G(v - 0.19, 0.19)
                * G(t, 0.58)
            )
        # O contato com a face tem a mesma tangente e pigmentação da malha de base.
        borda = smooth(0.14, 0.58, v) + (1 - smooth(0.14, 0.58, v)) * smooth(0.53, 0.93, abs(t))
        z = surf + (z - surf) * (1 - borda) - 0.091 * borda
        z = np.maximum(z, globe + 0.23)
        z -= 0.38 * smooth(0.78, 0.99, v) + 0.32 * smooth(0.87, 1, abs(t))
        escuro = (
            (0.378 if sign > 0 else 0.318) * G(v, 0.127) + (0.571 if sign == 1 else 0.281) * G(v, 0.337)
        ) * smooth(0.88, 0.51, abs(t))
        col = skin(x) * (1 - escuro[..., None])
        col[..., 1:] *= 1 - (0.22 * G(v - 0.13, 0.36) * G(t, 0.7))[..., None]
        col *= 1 - (0.177 * G(np.abs(x) - 24, 18) * G(y, 18))[..., None]
        if sign < 0:
            col += (0.076 * G(v - 0.37, 0.196) * G(t, 0.73))[..., None] * [1, 0.52, 0.32]
        if sign < 0:
            # Dobra fina onde a pálpebra encontra a maçã do rosto.
            z -= (0.122 if q == 703 else 0.303 if q == 199 else 0.176) * G(v - 0.32, 0.099) * G(t, 0.51)
            col *= 1 - (G(v - 0.25, 0.147) * G(t, 0.69))[..., None] * [0.31, 0.44, 0.53]
        mistura = smooth(0.08, 0.59, v)
        mistura += smooth(0.42, 0.79, abs(t)) * (1 - mistura)
        amostra = np.stack([testa(pele, x, y, pigmento[:, :, j]) for j in range(3)], -1)
        col += mistura[..., None] * (amostra - col)
        if sign < 0:
            col *= 1 - (G(v - 0.16, 0.176) * G(t, 0.649))[..., None] * [0.211, 0.293, 0.316]
        if q == 703 and sign < 0:
            col += smooth(0.04, 0.53, v)[..., None] * (amostra - col)
            col *= 1 + (0.48 * G(v - 0.09, 0.21) * G(t, 0.64))[..., None]
        if q == 589 and sign < 0:
            col *= 1 + (0.76 * G(v - 0.19, 0.3) * G(t, 0.71))[..., None]
            z += 0.86 * G(v - 0.19, 0.23) * G(t, 0.58)
        if q == 199 and sign < 0:
            col += smooth(0.12, 0.49, v)[..., None] * (amostra - col)
            col *= 1 + (0.74 * G(v - 0.08, 0.18) * G(t, 0.7))[..., None]
        if q == 181 and sign > 0:
            # Sombra curta no contato com o globo, sem prolongar a linha da armação.
            col += G(v - 0.115, 0.165)[..., None] * G(t, 0.62)[..., None] * [0.068, 0.024, 0.017]
        if q == 181 and sign < 0:
            # Transição contínua da borda úmida para a pele da bochecha.
            z += 0.12 * G(v - 0.31, 0.187) * G(t, 0.7)
            peso = G(v, 0.186) * smooth(0.77, 0.47, abs(t))
            col = amostra * (1 - peso[..., None] * [0.17, 0.27, 0.29])
            col += G(v - 0.067, 0.134)[..., None] * G(t, 0.7)[..., None] * [0.175, 0.089, 0.067]
            col *= 1 - (G(v - 0.29, 0.22) * G(t, 0.71))[..., None] * [0.073, 0.12, 0.13]
            col += G(v - 0.036, 0.102)[..., None] * G(t, 0.56)[..., None] * [0.105, 0.076, 0.047]
        # As duas bordas terminam sob a pele na comissura.
        canto_externo = smooth(0.6, 0.795, np.abs(t))
        z -= canto_externo * (np.maximum(z - surf, 0) + 0.24)
        if q == 315 and sign < 0:
            # Evitar uma ponta saliente junto à íris no lado nasal da pálpebra.
            z -= 2.14 * G(t + side * 0.3, 0.41) * G(v, 0.216)
        # Concordância tangente entre o retorno da pálpebra e a esfera.
        z += 0.5 * ((globe + 0.21 - z) + np.sqrt((globe + 0.21 - z) ** 2 + 0.23))
        col += canto_externo[..., None] * (amostra - col)
        # A margem vira para dentro até encostar no globo, inclusive em perfil.
        # O retorno fica oculto na pele além das comissuras.
        arco = np.linspace(np.pi / 2, 0, 7)[:-1, None]
        margem = smooth(0.73, 0.491, np.abs(t[0]))
        if q == 315 and sign < 0:
            margem *= 1 - 0.82 * smooth(0.14, 0.44, -side * t[0])
        bordo = np.stack([x[0], y[0], z[0]], -1)
        retorno = np.broadcast_to(bordo, (len(arco), len(bordo), 3)).copy()
        beira = 0.345 if q == 181 and sign < 0 else 0.421
        retorno[:, :, 1] -= sign * (beira * np.sin(arco) * margem + 0.016 * (1 - margem))
        retorno[:, :, 2] -= (
            (1 - np.cos(arco)) * np.clip(z[0] - globe[0] + 0.59, 1.21, 2.84) * (0.09 + 0.91 * margem)
        )
        perda = 0.094 if q == 181 and sign < 0 else 0.42
        tinta = col[0] * (1 - perda * np.sin(arco)[:, :, None] * (1 - canto_externo[0, :, None]))
        m = np.concatenate([retorno, np.stack([x, y, z], -1)])
        grid("Pálpebra" + str(sign) + name, m, "Pele", col=np.concatenate([tinta, col]), flip=sign < 0)
    t, v = np.meshgrid(np.linspace(0, 1, 123), np.linspace(0, pi, 21))
    a = (5.12 if q == 199 else 10.78 if q == 181 else 8.44) + (
        34.48 if q == 315 else 32.17 if q == 181 else 34.75
    ) * t
    # Os arcos seguem pontos independentes na raiz, no corpo e na cauda.
    inicio, meio, cume, fim, ponta = {
        181: (22.54, 28.28, 29.76, 27.23, 14.82),
        199: (8.08, 11.64, 19.41, 22.88, 14.43),
        315: (6.2, 18.62, 36.37, 32.13, 11.72),
        589: (14.91, 27.94, 38.62, 35.56, 20.8),
        703: (23.58, 32.88, 32.58, 32.32, 17.83),
    }[q]
    # Mistura polinomial contínua, sem quinas entre os pontos.
    u = 1 - t
    y = inicio * u**4 + 4 * meio * t * u**3 + 6 * cume * t * t * u * u + 4 * fim * t**3 * u + ponta * t**4
    y += side * {181: 0.64, 199: 2.41, 315: 0.14, 589: -6.13, 703: -0.21}[q] * np.sin(t * pi) ** 1.24
    if q == 589:
        y += -1.63 * G(t - 0.27, 0.28)
        if side == 1:
            y -= 11.54 * (1 - t) + 6.14 * t
        else:
            a += 1.16 * smooth(0.21, 0.82, t)
            y -= 4.97 * G(t - 0.1, 0.24) + 6.81 - 1.23 * G(t - 0.59, 0.22)
    if q == 703:
        y += side * 0.51 * (1 - t) + 0.63 * G(t - 0.34, 0.29) - 0.36 * G(t - 0.86, 0.26)
        a -= 1.21 * (1 - t)
        y += 0.83 * side * t - 0.93 * G(t - 0.51, 0.27)
    if q == 181:
        # No susto a raiz descansa sobre a órbita e a cauda acompanha a têmpora.
        y += 0.17 * side * (1 - t) + 0.21 * side * t + 0.89 * G(t - 0.68, 0.28)
        y -= (1.86 if side > 0 else 0.59) * G(t - 0.18, 0.37)
    if livre:
        a, y = livre.sobrancelha(t, side)
    # Os pelos acompanham o arco e se rarefazem na cauda.
    haste = 1 + 0.017 * np.sin(38 * t + side) + 0.041 * np.cos(13 * t + 1.2 * side)
    y += (
        np.cos(v)
        * (
            (4.56 if q == 703 else 5.88 if q == 315 else 4.91 if q == 181 else 5.22 if q == 589 else 5.26)
            - 2.01 * t
        )
        * np.sin(pi * t) ** (0.187 if q == 703 else 0.13 if q == 181 else 0.243)
        * haste
    )
    x = side * a
    z = (
        testa(pele, x, y)
        - (0.062 + 0.48 * smooth(0.24, 0, t) if q == 181 else 0.017)
        + np.sin(v) ** 1.4 * (0.36 if q == 181 else 0.645)
    )
    fio = np.clip(
        (
            1.063
            + 0.037 * np.sin(127 * t + 4.8 * np.cos(v) + side + 2.74 * np.sin(23 * t))
            + 0.017 * np.sin(216 * t + v * 3)
        )
        * np.sin(v) ** 0.71
        * np.sin(t * pi) ** 0.171,
        0,
        1,
    )
    cor = (1 - fio[..., None]) * np.array(rgba("c37051")[:3]) + fio[..., None] * np.array(
        rgba("301309")[:3]
    )
    base = np.stack([testa(pele, x, y, pigmento[:, :, j]) for j in range(3)], -1)
    mistura = 1 - smooth(0, 0.6, np.sin(v)) * smooth(0, 0.388, np.sin(pi * t))
    cor += mistura[..., None] * (base - cor)
    if q == 703:
        cor += 0.044 * (base - cor)
        cor += smooth(0.18, 0, t)[..., None] * (base - cor)
        z -= 0.48 * smooth(0.17, 0.01, t) + 0.19 * smooth(0.88, 1, t)
    if q == 589:
        cor += 0.084 * (base - cor)
    if q == 181:
        cor *= 1 - (smooth(0, 0.67, np.sin(v)) * smooth(0, 0.15, t))[..., None] * [0.12, 0.44, 0.58]
        cor += 0.064 * (base - cor)
        cor += smooth(0.27, 0.043, t)[..., None] * (base - cor)
    grid("Sobrancelha" + name, np.stack([x, y, z], -1), "Pelos", flip=side > 0, col=cor)


def oculos():
    for side in [-1, 1]:
        t = np.arange(92) * 2 * pi / 92
        shape = lambda v: np.sign(v) * abs(v) ** 0.637
        v = shape(np.sin(t))
        u = shape(np.cos(t))
        x = side * (26.47 + (22.07 if q == 181 else 21.71) * u * (1 + 0.147 * v))
        y = (
            (
                -5.47
                if q == 181
                else -4.08
                if q == 199
                else -4.38
                if q == 703
                else -6.21
                if q == 589
                else -3.55
            )
            + (15.76 if q in (199, 181, 589, 703) else 16.29) * v
            + (3.17 if q == 315 else 1.78) * u
            + ((2.88 - 0.044 * x) if q == 315 else 0)
        )
        z = 85.6 - 0.00376 * x * x + (1.38 * v if q == 315 else 0)
        if q == 199:
            y += 1.06 * smooth(0.62, -0.62, v) - 0.77 * v
            x -= 1.92 * smooth(43, 16, np.abs(x))
            z += 1.16 * G(abs(x) - 34, 14) * smooth(0.48, -0.76, v)
        if q == 181:
            y += (1.71 + 0.19 * side) * smooth(-0.36, 0.78, v) * G(u, 0.71)
            x += 0.91
            y += 0.73 * side * u + 1.02 * smooth(-0.5, 0.88, v)
        if q == 315:
            y += 0.37 * side + 0.67 * v
            x *= 0.987
        if q == 589:
            x *= 0.94
            x -= 0.97
            if side < 0:
                x -= 5.66 - 1.86 * u
                y += 2.14 - 0.71 * u - 1.33 * v
            x += 2.36 * smooth(21, 44, x)
            y += 3.47 + 1.17 * side + 1.67 * G(u - 0.3, 0.76) * G(v + 0.85, 0.49)
            y -= 2.4 * smooth(-1, -18, y) * smooth(-9, 8, x)
        if q == 703 and not livre:
            x += 1.12 * side - 0.46 - 0.74 * side * G(u - 0.6, 0.53)
            y += 0.76 * side - 1.24 * v + 1.37 + 1.48 * G(v + 0.92, 0.42) * G(u, 0.94)
        # Armação curva. A parte inferior do aro acompanha as asas sem
        # atravessar a ponta quando a cabeça se inclina para a frente.
        nasal = smooth(32, 9, np.abs(x))
        apoio = smooth(6, -18, y)
        x += side * (2.19 if q == 589 else 0.63 if q == 181 else 1.17) * nasal * apoio
        z += nasal * (3.54 + (14.8 if q == 589 else 0.93) * apoio)
        if q in (199, 589):
            z += (3.27 if q == 589 else 1.45) * apoio * G(np.abs(x) - 33.75, 12.76)
        tube(
            "Aro" + str(side),
            np.stack([x, y, z], -1),
            (1.84 if q == 181 else 1.92 if q == 703 else 2.17)
            + (1.09 if q == 181 else 1.63) * smooth(-0.2, 1, v),
            "Armação",
            loop=True,
            n=16,
            ratio=1.18,
        )
        ajuste = (
            3.5
            if q == 315 and side < 0
            else -3
            if q == 315
            else -3.39
            if q == 181
            else -1.62
            if q == 589
            else -1.71
        )
        path = path3(
            [
                [side * 44.15, 12.73 + ajuste, 77.93],
                [side * 51.91, 14.13 + ajuste * 0.87, 73.74],
                [side * 58, 12.44 + ajuste * 0.5, 52],
                [side * 62.25, 7.68 + ajuste * 0.23, 14],
                [side * 61.8, 1.83, -21],
                [side * 60.17, -3.3, -28],
            ]
        )
        if q == 589:
            path[:, 0] -= side * 3.61 * smooth(42, 73, path[:, 2])
            path[:, 1] += 1.04 + 1.11 * side + 1.04 * G(path[:, 2] - 49, 26)
            path[:, 2] += 2.83 * smooth(35, 71, path[:, 2])
            if side < 0:
                path[:, 0] -= 7.02 * smooth(47, 77, path[:, 2])
                path[:, 1] -= 1.28 * G(path[:, 2] - 42, 20.1) + 0.91 * G(path[:, 2] - 76, 7.3)
        if q == 181:
            # As duas hastes passam por cima da hélice e descem atrás dela.
            path = path3(
                [
                    [side * 44.15, 9.34, 77.93],
                    [side * 51.91, 11.18, 73.74],
                    [side * 58, 10.74, 52],
                    [side * 62.25, 8.16, 19],
                    [side * 63, 7.87, 2],
                    [side * 62, 7.45, -10],
                    [side * 60, 2.14, -19],
                    [side * 56.7, -5.4, -23.17],
                ]
            )
            path[:, 1] -= 3.21 * smooth(4, 72, path[:, 2])
            path[:, 0] += side * 1.25 * G(path[:, 2] - 32, 29)
            path[:, 0] += 0.97 * smooth(-15, 47, path[:, 2]) + side * 3.19 * G(path[:, 2] - 77.94, 3.92)
            path[:, 1] += (
                side * 1.08 * G(path[:, 2] + 10, 16)
                + side * 0.65 * smooth(18, 58, path[:, 2])
                + 1.49 * G(path[:, 2] - 78, 4.25)
            )
        if q == 703:
            path[:, 1] += 0.84 * G(path[:, 2] - 24, 32)
        perfil = np.linspace(4.61 if q == 181 else 5.17, 2.81, len(path))
        if q == 703:
            perfil *= 1 - 0.35 * smooth(75.8, 77.93, path[:, 2])
        tube("Haste" + str(side), path, perfil, "Armação", axis=(1, 0, 0), ratio=1.16)
        # A dobradiça mais próxima avança com a haste no mergulho.
        frente_rebite = (
            (85.29 if side < 0 else 84.28)
            if q == 589
            else 82.65
            if q == 181
            else 81.19
            if q == 199
            else 81.13
        )
        ball(
            "Rebite" + str(side),
            [
                side * (46.28 if q == 589 else 50.69 if q == 181 else 49.2)
                + (0.97 if q == 181 else -5.56 if q == 589 and side < 0 else 0),
                12.87
                + ajuste
                - (1.89 if q == 181 else 0)
                + (side * 0.65 if q == 181 else 1.04 + 1.11 * side if q == 589 else 0),
                frente_rebite,
            ],
            [1.16, 1.21, 1.29],
            "Aço",
            n=14,
        )
        ball(
            "Rebite lateral" + str(side),
            [side * 60, 7.36 + side * 0.65 if q == 181 else 13 + ajuste * 0.65, 50],
            [1, 1, 1],
            "Aço",
            n=12,
        )
    ponte = path3(
        [[-10.8, 10, 83.3], [-5, 8.6, 83.45], [0, 7.2, 83.5], [5, 8.6, 83.45], [10.8, 10, 83.3]]
    )
    ponte[:, 2] += 4.17
    tube(
        "Ponte", ponte, (3.87 if q == 181 else 4.21) - 2.18 * (np.abs(ponte[:, 0]) / 10.8) ** 2, "Armação"
    )


def modelar():
    pele = face()
    for side in [-1, 1]:
        if livre:
            livre.pavilhao(side)
        else:
            orelha(side)
        olho(side, pele)
    if livre:
        livre.acabamento.oculos()
    else:
        oculos()


centros = {
    181: (213, 179, 4.66, 3.86, 1.91, 1),
    199: (213, 178, 5.45, 3.55, 2.85, 1),
    315: (291.5, 175.4, 56.72, 1.71, -6.71, 0.923),
    589: (259, 99, 30.19, -5.32, -15.97, 0.635),
    703: (257, 145, 16.35, 8.72, -6.63, 0.818),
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


luz("Preenchimento", [-140, 10, 700], 47, 3.1, (1, 0.925, 0.89))
luz("Janela", [-197, 564, 607], 114, 2.16, (1, 0.89, 0.84))
luz("Reflexo", [540, 185, 365], 26, 2.4, (1, 0.89, 0.85))
luz("Topo", [474, 687, -24], 131, 1.63, (1, 0.81, 0.58))
luz("Teto", [-96, 690, 334], 28, 1.71, (1, 0.937, 0.965))
luz("Retorno", [615, -47, -211], 37, 3.28, (0.97, 0.89, 0.9))
luz("Contorno", [-560, 300, -480], 79, 2.65, (0.68, 0.75, 1))
# No susto a chave vem da esquerda e o recorte dourado da direita.
luz("Principal susto", [-516, 166, 584], 0, 2.26, (1, 0.874, 0.76))
luz("Brilho susto", [-24, 710, -117], 0, 1.11, (1, 0.95, 0.93))
luz("Recorte susto", [572, 586, -246], 0, 1.04, (1, 0.793, 0.34))
luz("Janela alta", [-26, 639, -15], 0, 0.67, (1, 0.91, 0.91))
luz("Recorte lateral", [539, 512, -278], 0, 0.78, (1, 0.819, 0.32))
luz("Janela fecho", [-164, 552, -317], 0, 1.21, (0.84, 0.84, 1))
luz_pose = {
    703: {
        "Janela fecho": 62,
        "Contorno": 132,
        "Janela": 91,
        "Reflexo": 12,
        "Topo": 12,
        "Preenchimento": 41,
        "Janela alta": 18,
        "Principal susto": 27,
        "Retorno": 25,
    },
    199: {
        "Contorno": 43,
        "Janela": 94,
        "Reflexo": 12,
        "Topo": 103,
        "Preenchimento": 61,
        "Janela alta": 19,
        "Recorte lateral": 65,
    },
    589: {
        "Contorno": 61,
        "Janela": 84,
        "Reflexo": 36,
        "Topo": 88,
        "Preenchimento": 69,
        "Janela alta": 13,
    },
}
for nome, valor in [
    ("Janela alta", 23),
    ("Recorte lateral", 0),
    ("Principal susto", 64),
    ("Brilho susto", 24),
    ("Recorte susto", 153),
    ("Preenchimento", 34),
    ("Janela", 57),
    ("Reflexo", 13),
    ("Topo", 0),
    ("Retorno", 24),
    ("Teto", 17),
    ("Contorno", 42),
]:
    fonte = bpy.data.lights[nome]
    original = fonte.energy
    for quadro, num in enumerate(qs, 1):
        fonte.energy = valor if num == 181 else luz_pose.get(num, {}).get(nome, original)
        fonte.keyframe_insert("energy", frame=quadro)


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
mat("Camiseta", "282634", 0.77)
mat("Costura", "403e4c", 0.92)
mat("Jeans", "12152b", 0.78)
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
            ((169, 250, -17), (141, 298, 21), (187, 323, 72)),
            ((259, 244, -26), (286, 282, 7), (254, 315, 59)),
        ],
        [
            ((187, 339, -52), (161, 389, 9), (148, 356, -85), 73, -84),
            ((241, 334, -64), (262, 332, 41), (255, 398, -32), 47, 0),
        ],
        ((152, 347, 74), (257, 295, 47)),
    ),
    315: (
        (234, 363, -36),
        (278, 251, -14),
        72,
        [
            ((275, 270, 48), (356, 234, 79), (410, 164, 97)),
            ((258, 262, -49), (202, 278, -81), (190, 315, -42)),
        ],
        [
            ((223, 367, -8), (168, 419, -17), (102, 478, -41), 84, -67),
            ((258, 372, -63), (305, 408, -70), (294, 494, -55), 70, 0),
        ],
        ((442, 200, 96), (373, 114, 103)),
    ),
    589: (
        (234, 203, -43),
        (249, 141, -15),
        14,
        [
            ((220, 145, -9), (189, 131, 9), (165, 84, 44)),
            ((269, 159, -27), (309, 169, -34), (342, 152, 1)),
        ],
        [
            ((218, 206, -33), (217, 241, -90), (193, 254, -172), -69, -33),
            ((240, 206, -53), (234, 242, -123), (221, 265, -178), 46, -65),
        ],
        ((188, 58, 23), (134, 104, 54)),
    ),
    703: (
        (251, 303, -3),
        (255, 214, -5),
        11,
        [
            ((217, 227, 5), (195, 256, 56), (249, 240, 94)),
            ((294, 231, -13), (317, 260, 36), (303, 273, 80)),
        ],
        [
            ((234, 302, 1), (222, 354, 1), (211, 412, 6), -7, 0),
            ((271, 302, -10), (282, 353, -11), (282, 409, -17), 58, 0),
        ],
        ((309, 279, 77), (226, 215, 98)),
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
    pontos = np.stack(
        [rx * np.sin(a) * wave + cx, np.broadcast_to(y, (len(t), n)), cz + rz * np.cos(a) * wave * depth],
        -1,
    )
    if q == 315 and name == "MangaD":
        pontos[:, :, 1] -= 0.31 * pontos[:, :, 0] * smooth(0, 35, y)
    if name == "Camiseta":
        pontos[:, :, 1] += (np.sin(a * 2 + 1.3) * 1.86 + np.sin(a * 3 + 0.35) * 0.82) * G(y + 6, 21)
        pontos[:, :, 2] += np.sin(a * 2 + 1.3) * G(y + 6, 24) * 1.58
        # Pregas oblíquas na base do tronco.
        vinco = G(y - 13 - 10 * np.sin(a), 5.4) - 0.69 * G(y - 20 - 10 * np.sin(a), 4.8)
        if q == 315:
            vinco += (
                1.71 * G(y - 19 - 12 * np.sin(a + 0.83), 4.8)
                - 1.01 * G(y - 27 - 12 * np.sin(a + 0.83), 5.8)
                + 1.26 * G(y - 48 + 13 * np.cos(a), 5.3)
            )
        if q == 703:
            vinco += 0.72 * G(y - 34 - 11 * np.cos(a), 5.1) - 0.68 * G(y - 42 - 8 * np.cos(a), 4.3)
        pontos[:, :, 2] += vinco * np.cos(a) * 1.9
        pontos[:, :, 0] += vinco * np.sin(a) * 1.2
    if name == "Pescoço":
        cor = skin(pontos[:, :, 1]) * (0.53 + 0.36 * smooth(1, 16, pontos[:, :, 1]))[..., None]
        grid(name, pontos, "Pele", True, col=cor)
    else:
        grid(name, pontos, material, True)
    return pontos


def forma_rot(name, rows, material, depth=1, rug=0, n=36):
    return anel(name, [(h, w, w * depth, 0, 0) for h, w in rows], material, n, rug)


def anel_fino(name, y, a, b, material, sz=1):
    t = np.arange(48) * 2 * pi / 48
    tube(
        name,
        np.stack(
            [
                a * np.sin(t),
                y + (-0.31 * a * np.sin(t) if q == 315 and name == "Barra mangaD" else np.zeros_like(t)),
                b * np.cos(t),
            ],
            -1,
        ),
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
            if q == 315 and n == "D":
                width *= 1.027
            if q in (181, 199):
                width *= (
                    0.915 + 0.064 * smooth(0.24, 0.89, 1 - frac)
                    if not it
                    else 0.915 + 0.052 * smooth(0.25, 0.91, frac)
                )
            if q == 703:
                width *= 1.032 if not it else 1.06
            R = normalize(np.cross(normal, slope))
            world = center + width * (np.cos(theta[:, None]) * R + np.sin(theta[:, None]) * normal)
            rings.append((world - anchor) @ rotation)
        if it:
            ponta = rings[-1].copy()
            if n == "D" and q in (315, 703):
                ponta[:, [0, 2]] *= 0.681
            rings.extend([ponta + [0, 9, 0], 0.5 * ponta + [0, np.linalg.norm(W - E) / 2 + 13, 0]])
        else:
            grid(osso + n, rings, "Pêssego", True, flip=True)
            parte("Antebraço" + n, "Braço" + n, E, eixo(W - E))
            continue
        grid(osso + n, rings, "Pêssego", True, flip=True)


def mao(n, grip):
    if q == 703 and n == "D":
        # O pulso se apoia sob o marcador e os dedos passam pela frente da haste.
        ball("PalmaD", [-14.4, -11.2, 9.17], [16.2, 13.31, 11.15], "Pêssego", n=32)
        for j in range(4):
            a = [3.6, -4.22, -11.45, -17.94][j]
            b = [10.53, 5.69, 4.21, 1.26][j]
            caminho = [
                [-17, a - 2.4, 7.8],
                [-14, a - 0.17, 13.82],
                [-6, a + 1.7, 16.5],
                [b - 4, a - 1.64, 14],
                [b, a - (6.72 if not j else 3.42), [9.06, 7.27, 4.2, 2.73][j]],
            ]
            path = path3(caminho, 20)
            rr = np.interp(
                np.linspace(0, 1, 20), [0, 0.32, 0.51, 0.69, 0.9, 1], [6.21, 5.44, 4.6, 3.78, 3.56, 3.23]
            ) * (0.912 if j == 3 else 1)
            tube("DedoD" + str(j), path, rr, "Pêssego", axis=(0, 1, 0), n=14)
            ball("PontaD" + str(j), path[-1], [rr[-1]] * 3, "Pêssego", n=14)
        path = path3([[-19, -11, -1], [-16, -2, -8], [-12, 7, -12], [-6, 10, -9], [1, 8, -6]], 19)
        tube("PolegarD", path, np.linspace(6.71, 4.41, 19), "Pêssego", axis=(0, 0, 1), n=16)
        ball("PolpaD", path[-1], [4.52] * 3, "Pêssego", n=16)
        return
    if q == 315 and n == "D":
        # No impacto, o eixo local acompanha o marcador. Os dedos fecham pela frente.
        ball("PalmaD", [-11.85, -0.35, 8.72], [14.76, 16.3, 10.82], "Pêssego", n=32)
        for j in range(4):
            a = (1.5 - j) * 7.8
            b = [9.61, 10.78, 10.17, 8.88][j]
            caminho = [
                [-14, a * 0.65, 11.2],
                [-9, a * 0.91, 13.72],
                [-4, a + 0.32, 14.53],
                [3, a + 0.29, 12.81],
                [b - 1, a - 0.71, 8.35],
                [b, a - 1.91, 3.69],
            ]
            path = path3(caminho, 20)
            rr = np.interp(
                np.linspace(0, 1, 20),
                [0, 0.22, 0.43, 0.68, 0.86, 1],
                [5.73, 5.31, 4.61, 4.14, 3.93, 3.65],
            ) * (0.935 if j == 3 else 1)
            tube("DedoD" + str(j), path, rr, "Pêssego", axis=(0, 1, 0), n=14)
            ball("PontaD" + str(j), path[-1], [rr[-1]] * 3, "Pêssego", n=14)
        path = path3([[-18, 3, 3], [-15, 9, -4], [-10, 13, -10], [-3, 13, -13], [5, 11.8, -11]], 19)
        tube("PolegarD", path, np.linspace(6.41, 4.03, 19), "Pêssego", axis=(0, 1, 0), n=16)
        ball("PolpaD", path[-1], [4.12] * 3, "Pêssego", n=16)
        return
    # O eixo Y da mão segue o marcador. Cada dedo abraça a empunhadura
    # com raio, alcance e afastamento distintos.
    if n == "E" and not grip and q in (315, 589):
        # Punho fechado. A polpa de cada dedo retorna sobre a palma e o polegar
        # cruza a segunda falange. A mão e o pulso usam o mesmo eixo de flexão.
        ball("Palma" + n, [0, 4.25, -2.55], [15.6, 11.88, 10.74], "Pêssego", n=32)
        for j in range(4):
            u = (j - 1.5) * 7.48
            enc = [0.3, 0.0, 1.18, 3.46][j]
            path = path3(
                [
                    [u * 0.73, 7, -5],
                    [u, 1, -7],
                    [u, -8 + enc, -6],
                    [u, -12 + enc, -2],
                    [u, -12 + enc, 3.25],
                    [u * 0.95, -8 + enc, 7.8],
                    [u * 0.9, -3.76 + enc, 7.04],
                ],
                20,
            )
            if q == 589:
                path[:, 1] -= (2.67 + 1.65 * j) * smooth(0.21, 0.78, np.linspace(0, 1, 20))
                path[:, 2] -= 3.71 * smooth(0.45, 0.94, np.linspace(0, 1, 20))
            rr = np.interp(
                np.linspace(0, 1, 20), [0, 0.32, 0.52, 0.78, 1], [4.53, 4.02, 3.94, 3.65, 3.56]
            ) * (0.923 if j == 3 else 1)
            tube("Dedo" + n + str(j), path, rr, "Pêssego", axis=(1, 0, 0), n=14)
            ball("Ponta" + n + str(j), path[-1], [rr[-1]] * 3, "Pêssego", n=14)
        trajeto = [[-8, 8, 0], [-13, 3, 4], [-11, -1.8, 9.8], [-6, -2.24, 11.95], [0.88, -1.9, 11.3]]
        if q == 589:
            trajeto = [
                [-8, 8, 0],
                [-15, 5, 5],
                [-16.4, -1.7, 8.2],
                [-12.26, -7.18, 10],
                [-6.3, -9.41, 11.43],
            ]
        path = path3(trajeto, 19)
        tube("PolegarE", path, np.linspace(6.4, 4.21, 19), "Pêssego", axis=(0, 1, 0), n=16)
        ball("PolpaE", path[-1], [4.26] * 3, "Pêssego", n=16)
        return
    if q in (181, 199) and n == "E":
        ball("Palma" + n, [0, 0, 0], [15.2, 12, 10.5], "Pêssego", n=32)
        for j in range(4):
            u = (j - 1.5) * 7.0
            path = path3(
                [
                    [u * 0.88, 0, 1],
                    [u, 6, 4],
                    [u + 0.47, 12, 5],
                    [u + 1.41, 18 - abs(u) * 0.24, 3],
                    [u + 2.12, 22 - abs(u) * 0.35 - [0.7, 0, 0.43, 2.03][j], -0.53],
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
        if n == "D" and q in (181, 199, 315):
            rad -= [1.16, 1.27, 1.13, 0.53][j]
        if q == 703:
            y += [0.18, -0.11, -0.24, 0.39][j] * np.cos(ang)
            ang += [0.17, 0.08, -0.08, -0.24][j] * smooth(-1.0, 1.0, ang)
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
    camiseta = anel(
        "Camiseta",
        [
            (-17, 0.2, 0.2, 0, 0),
            (-16, 48, 38, 0, 3),
            (-13, 53, 42.4, 0, 3),
            (-7, 53.38, 43.1, 0, 4),
            (-3, 53.46, 43.1, 0, 4),
            (5, 54, 42.48, 0, 4),
            (13, 53, 41, 0, 4),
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
        0.034,
    )
    # A costura acompanha a ondulação real da barra.
    tube("Barra da camiseta", camiseta[10], 0.237, "Costura", (0, 1, 0), True, 9)
    anel_fino("Gola", h + 2, 26, 23, "Barra", 3.2)
    parte("Pescoço", "Tronco", neck, eixo(-neck + np.array([0, 0, 10]), frente))
    forma_rot(
        "Pescoço",
        [(-7, 21), (0, 21.4), (9, 20.4), (18, 20.35), (26, 21.64), (36, 22.2), (49, 26.2), (58, 22)],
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
            M = P((258, 313, 60))
        if grasp:
            M = p0 + np.dot(M - p0, vector) * vector
        j = E - M
        W = M + normalize(j) * 9
        if q == 703 and not i:
            W = M + np.array([-25, -11.7, 7.5])
        if q == 315 and not i:
            W = M + eixo(vector) @ np.array([-20.4, -2, 6.85])
        A = np.linalg.norm(E - O) * (1.239 if q == 315 and not i else 1)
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
            palm = rmat(-6, 3, 145)
        if q == 315 and not i:
            palm = eixo(vector, (0, 0, 1))
        if q == 703:
            palm = eixo(hand_axis, (0, 0, 1)) @ rmat(-61) if i else rmat()
        if i and q == 315:
            palm = rmat(-7, 23, 11)
        if i and q == 589:
            palm = rmat(37, -26, 127)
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
            (-5 * extra, 0.2 * extra),
            (-4 * extra, 10.4 * extra),
            (1, 10.65 * extra),
            (29, 10.74 * extra),
            (35, 10.67 * extra),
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
        [(L - 32, 9.7), (L - 31.2, 10.6), (L - 3, 10.8), (L, 10.1), (L + 1, 7), (L + 1.2, 0.1)],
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


def pigmento_expressao(material, quadro):
    # O GLB usa o segundo conjunto de atributos gerado em sombras.py.
    arvore = mats[material].node_tree
    base = arvore.nodes.get("Principled BSDF").inputs["Base Color"]
    cor = base.links[0].from_socket
    tom = arvore.nodes.new("ShaderNodeVertexColor")
    tom.layer_name = poses[quadro]
    mix = arvore.nodes.new("ShaderNodeMixRGB")
    arvore.links.new(cor, mix.inputs[1])
    arvore.links.new(tom.outputs[0], mix.inputs[2])
    arvore.links.new(mix.outputs[0], base)
    for f, num in enumerate(qs, 1):
        mix.inputs[0].default_value = float(num == quadro)
        mix.inputs[0].keyframe_insert("default_value", frame=f)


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
    # A armação e a margem da pálpebra sombreiam o brilho no susto.
    brilho = mats["Luz"].node_tree.nodes.get("Principled BSDF")
    for f, num in enumerate(qs, 1):
        brilho.inputs["Emission Strength"].default_value = 0.23 if num == 181 else 0.8
        brilho.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
        brilho.inputs["Base Color"].default_value = rgba("c1c8ce" if num == 181 else "ffffff")
        brilho.inputs["Base Color"].keyframe_insert("default_value", frame=f)
    for quadro in (199, 315, 589):
        pigmento_expressao("Osso", quadro)
    # A luz de preenchimento no esmalte segue o tom de cada coroa.
    arvore = mats["Osso"].node_tree
    bsdf = arvore.nodes.get("Principled BSDF")
    esmalte = arvore.nodes.new("ShaderNodeMixRGB")
    for f, num in enumerate(qs, 1):
        esmalte.inputs[0].default_value = float(num in (199, 589))
        esmalte.inputs[0].keyframe_insert("default_value", frame=f)
    esmalte.inputs[1].default_value = rgba("fff8f4")
    arvore.links.new(bsdf.inputs["Base Color"].links[0].from_socket, esmalte.inputs[2])
    arvore.links.new(esmalte.outputs[0], bsdf.inputs["Emission Color"])
    for material in ("Pele", "Esclera", "Castanho", "Pelos"):
        for quadro in (181, 589, 703, 315):
            pigmento_expressao(material, quadro)
    s.frame_set(1)
    if os.getenv("SAVE", "1") != "0":
        bpy.ops.wm.save_as_mainfile(filepath=str(dest / "Elemarzinho-Zero.blend"), compress=True)
    for k, q in enumerate(qs, 1):
        s.frame_set(k)
        for typ in ["corpo", "rosto"]:
            view.location = xyz((0, -119 if typ == "corpo" else 0, 1000))
            view.data.ortho_scale = (452 if typ == "corpo" else 206) * U
            s.render.filepath = str(dest / ((str(q) if typ == "rosto" else "corpo" + str(q)) + ".png"))
            bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    studio()
    if os.getenv("SAVE", "1") != "0":
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from clips import separar

        separar(dest / "Elemarzinho-Zero.glb", qs)
        from sombras import processar

        processar(dest / "Elemarzinho-Zero.glb", qs)
