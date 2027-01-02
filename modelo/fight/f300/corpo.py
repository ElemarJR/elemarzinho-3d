"""Corpo da Fight F300: camiseta, braços, calça e tênis, em pixels da ficha e na pose Parado."""

import numpy as np
from cabeca import G, S, smin, unit
from scipy.interpolate import PchipInterpolator as Pc
from skimage.measure import marching_cubes

U = 0.00277  # metros por pixel da ficha


def mundo(p):
    return np.c_[p[:, 0] * U, 0.006 + (563 + p[:, 1]) * U, p[:, 2] * U]


def ficha(p):
    return np.c_[p[:, 0] / U, (p[:, 1] - 0.006) / U - 563, p[:, 2] / U]


def tabela(pts):
    p = np.array(pts, float)
    return Pc(p[:, 0], p[:, 1])


def secao(x, z, hx, z0, z1, n):
    """distância aproximada a uma seção em superelipse"""
    c, h = (z0 + z1) / 2, (z1 - z0) / 2
    a, b = np.abs(x) / hx, np.abs(z - c) / h
    q = np.maximum((a**n + b**n) ** (1 / n), 1e-6)
    r = np.hypot(x, z - c)
    return r * (1 - 1 / q)


# ---------------------------------------------------------------- camiseta
T_W = tabela([(262, 30), (274, 42), (282, 51), (290, 61.5), (300, 71), (315, 75.5), (340, 77), (365, 76), (390, 75.5), (410, 76.5), (425, 78), (440, 81.5), (452, 80.6), (466, 82.6), (480, 84.6), (492, 84.2), (520, 83)])
T_B = tabela([(262, -36), (274, -48), (282, -52), (290, -55), (300, -59), (330, -65.5), (360, -67), (400, -64), (425, -64), (440, -69), (452, -66), (470, -71.5), (482, -73), (492, -70.5), (520, -69)])
T_F = tabela([(262, 10), (274, 20), (282, 26), (290, 32), (300, 42), (310, 49), (320, 55), (330, 61), (340, 65.5), (350, 69), (370, 74.5), (390, 79), (410, 81.3), (430, 81.6), (450, 80.6), (470, 77), (482, 74), (492, 72), (520, 70)])
MA, MB_ = np.array([62.0, -171.0, -11.0]), np.array([101.5, -227.5, -16.0])
MD = unit((MB_ - MA)[None])[0]
BARRA = 494.5


def dobras(x, y, z):
    """duas ou três dobras largas perto da barra, como na ficha"""
    l = 150 - y
    th = np.arctan2(x, z)
    f = 0
    for l0, am, fa, w in ((446, 1.25, 0.4, 7.0), (461, 1.5, 1.7, 6.5), (434, 0.7, 2.6, 8.0)):
        t = l - l0 - 3.6 * np.sin(th * 2 + fa) - 1.8 * np.sin(th * 3 + fa * 2)
        f = f + am * G(t, w * 0.55) * (0.55 + 0.45 * np.sin(2 * th + fa * 3))
    return f


def gola_y(z):
    """altura da gola: mais alta atrás"""
    return 150 - (284.5 + 9.0 * np.clip((z + 9) / 44, -1.2, 1.2))


def camiseta(p, oco=True):
    x, y, z = p.T
    a = np.abs(x)
    l = 150 - y
    lc = np.clip(l, 262, 520)
    n = 2.35
    t = secao(x, z, T_W(lc), T_B(lc), T_F(lc), n)
    # topo inclinado, rente à gola
    t = np.maximum(t, y - gola_y(z) - 1.0)
    q = np.c_[a, y, z] - MA
    s = q @ MD
    L = np.linalg.norm(MB_ - MA)
    w = q - s[:, None] * MD
    lat = unit(np.cross(MD, [0, 0, 1.0])[None])[0]
    wx, wz = w @ lat, w[:, 2]
    k = np.clip(s / L, 0, 1)
    rx, rz = 27.6 - 1.0 * k + 0.7 * S(0.82, 0.88, k), 32.5 - 0.5 * k + 0.7 * S(0.82, 0.88, k)
    e = np.hypot(wx / rx, wz / rz)
    m = np.hypot(wx, wz) * (1 - 1 / np.maximum(e, 1e-6))
    topo = np.hypot(np.minimum(s, 0) * 1.25, np.maximum(m + 27, 0)) - 27
    m = np.where(s < 0, topo, m)
    fim = s - L
    m = -smin(-m, -fim, 2.4)
    f = smin(t, m, 9)
    f = f - dobras(x, y, z) * S(70, 55, a * 0) * S(415, 435, l) * S(478, 470, l) * (a < 200)
    # costura do ombro, barra da manga e barra de baixo
    f = f + 0.55 * G(s - 15 - 0.10 * wx, 1.1) * (m < 6) * S(4, 12, l - 292)
    f = f + 0.55 * G(s - L * 0.865, 0.9) * (m < 4) * (s > 0)
    f = f + 0.55 * G(l - 482.5, 0.9) - 0.5 * S(482, 484, l)
    f = -smin(-f, -(l - BARRA), 2.4)
    if oco:
        # avesso: a peça é funda por baixo e nas mangas
        dt = secao(x, z, T_W(lc) - 3.4, T_B(lc) + 3.4, T_F(lc) - 3.4, n)
        f = np.maximum(f, -np.maximum(dt, (BARRA - 9) - l))
        mi = np.hypot(wx, wz) * (1 - 1 / np.maximum(np.hypot(wx / (rx - 3.2), wz / (rz - 3.2)), 1e-6))
        f = np.maximum(f, -np.maximum(mi, L * 0.72 - s))
    # gola: faixa arredondada
    gx, gz = 46.6, 41.5
    r = np.hypot(x / gx, (z + 9) / gz)
    rr = np.hypot(x, z + 9) * (1 - 1 / np.maximum(r, 1e-6))
    dy = y - gola_y(z) + 2.8
    g = np.hypot(np.maximum(np.abs(rr + 0.35 * dy) - 1.2, 0), np.maximum(np.abs(dy) - 3.0, 0)) - 1.9
    return np.minimum(smin(f, g, 1.2), 1e3)


# ------------------------------------------------------------------ calça
C_O = tabela([(470, 80), (494, 83.5), (510, 84.5), (540, 85), (560, 84.6), (580, 85), (600, 87.3), (612, 87.8), (622, 86.8), (640, 90), (652, 89.4), (662, 90.2), (676, 91), (700, 91)])
C_I = tabela([(470, 0), (520, 1), (533, 3.2), (540, 5), (560, 8.8), (580, 12), (600, 15.5), (612, 15.2), (622, 16.5), (640, 19.8), (652, 19.6), (662, 21), (676, 21.5), (700, 21.5)])
C_B = tabela([(470, -66), (490, -67), (502, -66), (515, -61), (530, -55.5), (560, -54), (580, -55), (600, -60), (612, -62), (624, -61), (642, -63.5), (655, -63), (676, -64.5), (700, -64)])
C_F = tabela([(470, 68), (490, 66), (502, 62), (515, 53), (530, 47), (560, 41), (580, 37.5), (600, 31), (612, 29.5), (624, 27.5), (642, 28.5), (655, 30), (676, 32), (700, 32)])
BAINHA = 678.5


def calca(p, oco=True):
    x, y, z = p.T
    a = np.abs(x)
    l = 150 - y
    lc = np.clip(l, 470, 700)
    o, i = C_O(lc), C_I(lc)
    b, fr = C_B(lc), C_F(lc)
    quad = secao(x, z, o, b, fr, 2.5)
    quad = -smin(-quad, -(l - 534), 16)
    th = np.arctan2(a - (o + i) / 2, z - (b + fr) / 2)
    ru = 0
    for l0, am, fa in ((604, 0.9, 0.3), (632, 1.15, 1.9), (650, 1.3, 3.0), (590, 0.7, 4.4), (556, 0.5, 2.2)):
        t = l - l0 - 2.8 * np.sin(th * 2 + fa) - 1.4 * np.sin(th * 3 + 2 * fa)
        ru = ru + am * G(t, 4.6) * (0.5 + 0.5 * np.sin(2 * th + fa * 2.3))
    perna = secao(a - (o + i) / 2, z, (o - i) / 2, b, fr, 2.45)
    perna = np.maximum(perna, 505 - l) - ru * S(540, 560, l)
    f = smin(quad, perna, 8)
    # costura lateral, barra pespontada e braguilha
    f = f - 0.5 * S(-11.2, -9.8, l - BAINHA + 7.5 * S(-45, 24, z)) + 0.5 * G(l - BAINHA + 7.5 * S(-45, 24, z) + 10.5, 0.9)
    f = -smin(-f, -(l - BAINHA + 7.5 * S(-45, 24, z)), 2.2)
    f = np.maximum(f, 478 - l)
    if oco:
        v = secao(a - (o + i) / 2, z, (o - i) / 2 - 3.4, b + 3.4, fr - 3.4, 2.45)
        f = np.maximum(f, -np.maximum(v, 660 - l))
    return f


# ------------------------------------------------------------------- tênis
PE = np.array([53.5, 0, -25.5])
ABRE = np.radians(20.5)
Z0_, Z1_ = -39.5, 97.5
# meia largura, desvio do centro e altura do cabedal ao longo do pé
P_W = tabela([(-39.5, 1), (-38, 9), (-34, 15.5), (-26, 20), (-12, 22.3), (10, 23), (30, 24.8), (52, 28.6), (68, 29.4), (80, 26.6), (89, 20.4), (95, 11), (97.5, 1)])
P_C = tabela([(-40, 0), (0, 0.5), (40, -0.5), (70, -1.6), (98, -3.5)])
P_H = tabela([(-40, 30), (-34, 36), (-20, 44), (0, 49), (22, 47.5), (40, 43), (55, 37.5), (68, 31.5), (78, 25.8), (86, 20.4), (92, 14.5), (96, 8), (98, 4)])


def no_pe(p):
    q = np.c_[np.abs(p[:, 0]), p[:, 1:]] - PE
    c, s = np.cos(ABRE), np.sin(ABRE)
    return np.c_[q[:, 0] * c - q[:, 2] * s, p[:, 1], q[:, 0] * s + q[:, 2] * c]


def do_pe(q):
    c, s = np.cos(ABRE), np.sin(ABRE)
    return np.c_[q[:, 0] * c + q[:, 2] * s, q[:, 1], -q[:, 0] * s + q[:, 2] * c] + [PE[0], 0, PE[2]]


def planta(x, z, folga=0.0):
    """distância ao contorno da sola, visto de cima"""
    zz = np.linspace(Z0_, Z1_, 150)
    c = np.r_[np.c_[P_C(zz) + P_W(zz), zz], np.c_[P_C(zz) - P_W(zz), zz][::-1]]
    from pecas import sd_poligono

    return sd_poligono(np.c_[x, z], c) - folga


_pl = {}


def planta_r(x, z):
    from scipy.ndimage import map_coordinates

    if not _pl:
        gx, gz = np.arange(-45, 46, 1.0), np.arange(-60, 120, 1.0)
        X, Z = np.meshgrid(gx, gz, indexing="ij")
        _pl["d"] = planta(X.ravel(), Z.ravel()).reshape(X.shape)
    return map_coordinates(_pl["d"], [x + 45, z + 60], order=1, mode="nearest")


def sola(p):
    x, y, z = no_pe(p).T
    l = 150 - y
    d = planta_r(x, z) - 1.6
    d = d + 0.5 * G(l - 697.6, 0.8)
    meio, h = 703.0, 9.3
    bico = 1.8 * S(70, 97, z)  # ponta um pouco levantada
    q = np.c_[d + 2.6, np.abs(l - meio + bico * 0.5) - h + 2.6]
    return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - 2.6


def cabedal(p):
    x, y, z = no_pe(p).T
    l = 150 - y
    zc = np.clip(z, -39.5, 97.5)
    h = np.maximum(696.5 - l, 0)
    H = P_H(zc)
    d = planta_r(x, z) + 1.2
    # encolhe para cima como uma abóbada
    t = np.clip(h / H, 0, 1.6)
    w = np.maximum(P_W(zc), 6)
    f = d + w * (1 - np.sqrt(np.maximum(1 - np.minimum(t, 1) ** 2.3, 0))) * 0.96
    f = np.where(t > 1, np.maximum(f, h - H), f)
    f = np.maximum(f, l - 699)
    # biqueira e reforço: sulcos finos
    f = f + 0.55 * G(z - 80 + 0.016 * (x + 1) ** 2, 0.9) * (h > 2)
    gasp = np.abs(x + 0.5) - 9.5 - 0.16 * (80 - z)
    f = f - 0.9 * S(0.6, -0.6, -gasp) * S(79, 77, z) * (h > 8)
    return f


def linguas():
    """cadarços e ilhoses, apoiados no peito do pé"""
    def topo(x, z):
        lo, hi = np.full(len(x), 640.0), np.full(len(x), 699.0)
        for _ in range(26):
            m = (lo + hi) / 2
            dentro = cabedal(do_pe(np.c_[x, 150 - m, z])) < 0
            hi, lo = np.where(dentro, m, hi), np.where(dentro, lo, m)
        return 150 - (lo + hi) / 2

    import pecas

    cad, ilh = [], []
    for i, z in enumerate((73.0, 66.0, 59.0, 52.0)):
        meia = 9.5 + 0.16 * (80 - z) + 1.8
        x = np.linspace(-meia, meia, 23) - 0.5
        zz = z + 1.6 * np.sin(np.linspace(0, np.pi, 23)) * (1 if i % 2 else -0.3)
        y = topo(x, zz) + 2.3
        c = do_pe(np.c_[x, y, zz])
        tg = unit(np.gradient(c, axis=0))
        up = unit(np.cross(tg, np.cross([0, 1.0, 0], tg)))
        lat = unit(np.cross(up, tg))
        cad.append(pecas.tubo(c, lat, up, np.full(23, 2.15), np.full(23, 1.3), n=10, quad=2.6))
        for s in (-1, 1):
            xe = np.array([s * (meia + 2.0) - 0.5])
            ze = np.array([z + 0.3])
            h = 0.6
            pe = lambda dx, dz: np.c_[xe + dx, topo(xe + dx, ze + dz), ze + dz]
            n = np.cross(pe(0, h) - pe(0, -h), pe(h, 0) - pe(-h, 0))
            o = pe(0, 0)
            n = unit(n)[0]
            w0, w1, w2 = do_pe(o)[0], do_pe(o + n)[0], None
            nn = unit((w1 - w0)[None])[0]
            ex = unit(np.cross([0, 0, 1.0], nn)[None])[0]
            ey = np.cross(nn, ex)
            a = np.arange(20) * 2 * np.pi / 20
            ring = w0 + nn * 0.9 + 1.75 * (np.cos(a)[:, None] * ex + np.sin(a)[:, None] * ey)
            rad = unit(ring - w0 - nn * 0.9)
            b = np.arange(8) * 2 * np.pi / 8
            P = ring[:, None] + 0.72 * (np.cos(b)[:, None] * rad[:, None] + np.sin(b)[:, None] * nn)
            ilh.append((P.reshape(-1, 3), pecas.faixas(21, 8, True)[:] % 160))
    return cad, ilh


# ---------------------------------------------------------- braços e mãos
def braco(p, J):
    """J: juntas do lado esquerdo em pixels da ficha"""
    def cone(a, b, ra, rb, ez=1.0):
        q = p - a
        d = b - a
        t = np.clip((q @ d) / (d @ d), 0, 1)
        w = q - t[:, None] * d
        w = w / [1, 1, ez]
        return np.linalg.norm(w, axis=1) - (ra + (rb - ra) * t)

    def varre(pts, ez=1.0, n=None):
        """tubo de raio variável ao longo de uma curva suave"""
        k = np.array(pts, float)
        t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(k[:, :3], axis=0), axis=1))]
        c = Pc(t, k)(np.linspace(0, t[-1], n or int(t[-1] / 2.2) + 2))
        d = np.full(len(p), 1e9)
        for a, b in zip(c[:-1], c[1:]):
            d = np.minimum(d, cone(a[:3], b[:3], a[3], b[3], ez))
        return d

    rec = np.array([0, 0, -10.0])
    sh, el, wr = J["Arm"] + rec, J["ForeArm"] + rec, J["Hand"] + rec * 0.4
    L = lambda a, b, t: a + (b - a) * t
    k = {n: J["Hand" + n + "1"] for n in ("Index", "Middle", "Ring", "Pinky")}
    c = np.mean(list(k.values()), 0)
    f = varre([(*L(MA, MB_, 1.02), 19.0), (*L(MA, MB_, 1.09), 21.4), (*(L(sh, el, 0.95) + [1, 0, 0]), 21.8), (*(L(el, wr, 0.35) + [2.2, 0, 0]), 20.8), (*(L(el, wr, 0.75) + [1.6, 0, 0]), 16.6), (*(wr + [1.0, 1, 0]), 14.0), (*(L(wr, c, 0.3) + [1, 0, 0]), 13.4)], 1.2)
    pal = varre([(*(wr + [0.8, 2, 0]), 12.5), (*(L(wr, c, 0.5) + [1.0, 0, 0]), 13.6), (*(c + [0.6, 5, 0]), 11.4)], 1.5)
    f = smin(f, pal, 6)
    r = {"Index": 7.2, "Middle": 7.4, "Ring": 7.1, "Pinky": 6.4}
    ded = None
    for n, ra in r.items():
        a, b, d = J[f"Hand{n}1"], J[f"Hand{n}2"], J[f"Hand{n}3"]
        u = unit((d - b)[None])[0]
        ini = c + (a - c) * 0.9 + [0.4, 9, 0]
        g = varre([(*ini, ra + 0.9), (*a, ra + 0.35), (*b, ra), (*d, ra - 0.4), (*(d + u * 7.4 + [-0.8, 0, 0]), ra - 1.0)])
        ded = g if ded is None else smin(ded, g, 0.9)
    f = smin(f, ded, 3.2)
    a, b, d = J["HandThumb1"], J["HandThumb2"], J["HandThumb3"]
    u = unit((d - b)[None])[0]
    t = varre([(*(a + [-0.5, 2, 0]), 10.6), (*L(a, b, 0.6), 9.3), (*b, 8.3), (*d, 7.5), (*(d + u * 8.6), 6.3)])
    f = smin(f, t, 5)
    # prega curta do punho
    q = (p - wr) @ unit((wr - el)[None])[0]
    return f + 0.26 * G(q - 1.0, 1.9) * S(20, 8, np.abs(q))


def taubin(p, f, n):
    """alisa a malha sem encolher"""
    e = np.r_[f[:, :2], f[:, 1:], f[:, [2, 0]]]
    c = np.maximum(np.bincount(e[:, 0], minlength=len(p)), 1)[:, None]
    for w in (0.5, -0.52) * n:
        m = np.zeros_like(p)
        np.add.at(m, e[:, 0], p[e[:, 1]])
        p = p + w * (m / c - p)
    return p


def malha(fn, lo, hi, h, alvo=None, bloco=400000):
    """marching cubes com refino da posição e normal tirada do campo"""
    ax = [np.arange(a, b + h, h) for a, b in zip(lo, hi)]
    g = np.stack(np.meshgrid(*ax, indexing="ij"), -1).reshape(-1, 3)
    v = np.concatenate([fn(g[i : i + bloco]) for i in range(0, len(g), bloco)]).reshape([len(a) for a in ax])
    p, f, _, _ = marching_cubes(v.astype(np.float32), 0)
    p = p * h + np.array([a[0] for a in ax])
    f = f[:, ::-1].copy()
    p = taubin(p, f, 4)
    if alvo and len(f) > alvo:
        import fast_simplification

        p, f = fast_simplification.simplify(p.astype(np.float32), f.astype(np.int32), target_count=alvo, agg=6)
        p, f = p.astype(float), np.asarray(f).astype(int)
        p = taubin(p, f, 1)
    n, _ = gradiente(fn, p)
    # garantir faces para fora
    c = np.einsum("ij,ij->i", np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]]), n[f[:, 0]])
    if np.median(c) < 0:
        f = f[:, ::-1]
    return p, f, n


def gradiente(fn, p, h=0.5):
    g = np.stack([fn(p + h * e) - fn(p - h * e) for e in np.eye(3)], 1)
    m = np.maximum(np.linalg.norm(g, axis=1), 1e-9)
    return g / m[:, None], fn(p) / np.maximum(m / (2 * h), 0.3)
