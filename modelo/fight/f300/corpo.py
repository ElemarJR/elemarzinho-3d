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
MA, MB_ = np.array([62.0, -171.0, -11.0]), np.array([101.5, -227.5, -24.0])
MD = unit((MB_ - MA)[None])[0]


def dobras(x, y, z):
    """duas ou três dobras largas perto da barra, como na ficha"""
    l = 150 - y
    th = np.arctan2(x, z)
    f = 0
    for l0, am, fa, w in ((446, 1.25, 0.4, 7.0), (461, 1.5, 1.7, 6.5), (434, 0.7, 2.6, 8.0)):
        t = l - l0 - 3.6 * np.sin(th * 2 + fa) - 1.8 * np.sin(th * 3 + fa * 2)
        f = f + am * G(t, w * 0.55) * (0.55 + 0.45 * np.sin(2 * th + fa * 3))
    return f


_gola = tabela([(-70, 277.5), (-55, 278.5), (-30, 281.5), (-9, 285.5), (10, 290.5), (26, 297), (38, 302), (48, 304.5), (70, 306)])


def gola_y(z):
    """altura do meio da gola: desce de trás para a frente"""
    return 150 - _gola(np.clip(z, -70, 70))


def barra_l(z):
    """linha da barra: mais baixa na frente"""
    return 490.5 + 6.0 * S(-25, 70, z)


L_M = np.linalg.norm(MB_ - MA)
LAT = unit(np.cross(MD, [0, 0, 1.0])[None])[0]
GX, GZ, GC = 45.6, 44.5, -3.0


def manga(p):
    """coordenadas na manga: ao longo dela, para fora, para a frente e os dois raios"""
    q = np.c_[np.abs(p[:, 0]), p[:, 1:]] - MA
    s = q @ MD
    w = q - s[:, None] * MD
    k = np.clip(s / L_M, 0, 1)
    return s, w @ LAT, w[:, 2], 27.6 - 1.0 * k + 0.7 * S(0.82, 0.88, k), 33.0 + 0.7 * k + 0.7 * S(0.82, 0.88, k)


def gola(p):
    """distância da faixa da gola, raio até ela e altura sobre o meio dela"""
    x, y, z = p.T
    r = np.hypot(x / GX, (z - GC) / GZ)
    rr = np.hypot(x, z - GC) * (1 - 1 / np.maximum(r, 1e-6))
    dy = y - gola_y(z)
    u = rr + (0.38 + 0.50 * S(0, 38, z)) * dy
    return np.hypot(np.maximum(np.abs(u) - 0.9, 0), np.maximum(np.abs(dy) - 2.7, 0)) - 1.8, rr, dy


def camiseta(p, oco=True):
    x, y, z = p.T
    a = np.abs(x)
    l = 150 - y
    lc = np.clip(l, 262, 520)
    n = 2.35
    t = secao(x, z, T_W(lc), T_B(lc), T_F(lc), n)
    g, rr, dy = gola(p)
    # topo inclinado, rente à gola
    t = np.maximum(t, dy + 1.5)
    s, wx, wz, rx, rz = manga(p)
    L = L_M
    e = np.hypot(wx / rx, wz / rz)
    m = np.hypot(wx, wz) * (1 - 1 / np.maximum(e, 1e-6))
    topo = np.hypot(np.minimum(s, 0) * 1.25, np.maximum(m + 27, 0)) - 27
    m = np.where(s < 0, topo, m)
    m = np.maximum(m, s - 0.95 * L)  # a barra da manga é peça à parte
    f = smin(t, m, 9)
    f = f - dobras(x, y, z) * S(415, 435, l) * S(478, 470, l)
    # costura do ombro, barra da manga e barra de baixo
    f = f + 0.55 * G(s - 15 - 0.10 * wx, 1.1) * (m < 6) * S(4, 12, l - 292)
    f = f + 0.55 * G(s - L * 0.865, 0.9) * (m < 4) * (s > 0)
    ba = barra_l(z)
    f = f + 0.55 * G(l - ba + 12, 0.9) - 0.5 * S(-12.5, -10.5, l - ba)
    f = -smin(-f, -(l - ba), 2.4)
    if oco:
        # avesso: a peça é funda por baixo, nas mangas e no decote
        dt = secao(x, z, T_W(lc) - 3.4, T_B(lc) + 3.4, T_F(lc) - 3.4, n)
        f = np.maximum(f, -np.maximum(dt, (ba - 9) - l))
        mi = np.hypot(wx, wz) * (1 - 1 / np.maximum(np.hypot(wx / (rx - 3.2), wz / (rz - 3.2)), 1e-6))
        f = np.maximum(f, -np.maximum(mi, L * 0.72 - s))
        f = np.maximum(f, -np.maximum(rr + 1.0, -(dy + 20)))
    return f


def laco(c, r, e, esp, alt, n=18, quad=4.5):
    """faixa fechada de seção arredondada: centros, direção para fora e direção da altura"""
    import pecas

    t = np.arange(n) * 2 * np.pi / n
    co, si = np.cos(t), np.sin(t)
    k = (np.abs(co) ** quad + np.abs(si) ** quad) ** (-1 / quad)
    P = c[:, None] + r[:, None] * (esp * co * k)[:, None] + e[:, None] * (alt * si * k)[:, None]
    f = pecas.faixas(len(c) + 1, n, True) % (len(c) * n)
    P = P.reshape(-1, 3)
    fora = np.repeat(c, n, 0)
    g = np.cross(P[f[:, 1]] - P[f[:, 0]], P[f[:, 2]] - P[f[:, 0]])
    if np.median(np.einsum("ij,ij->i", g, (P - fora)[f[:, 0]])) < 0:
        f = f[:, ::-1]
    return P, f, pecas.normais(P, f)


def faixas_camiseta():
    """gola e barras das mangas, com contorno limpo"""
    a = np.arange(168) * 2 * np.pi / 168
    sn, cs = np.sin(a), np.cos(a)
    z = GC + GZ * cs
    c = np.c_[GX * sn, gola_y(z), z]
    r = unit(np.c_[sn / GX, 0 * a, cs / GZ])
    t = (0.38 + 0.50 * S(0, 38, z))[:, None]
    cima = np.array([0, 1.0, 0])
    L = [laco(c, unit(r + t * cima), unit(cima - t * r), 2.5, 4.8)]
    a = np.arange(120) * 2 * np.pi / 120
    sn, cs = np.sin(a), np.cos(a)
    fr = np.array([0, 0, 1.0])
    fr = fr - MD * (fr @ MD)
    rx, rz = 27.3, 34.4
    c = MA + 0.933 * L_M * MD + (rx - 1.4) * sn[:, None] * LAT + (rz - 1.4) * cs[:, None] * np.array([0, 0, 1.0])
    r = unit((sn / rx)[:, None] * LAT + (cs / rz)[:, None] * unit(fr[None])[0])
    v, f, n = laco(c, r, np.tile(MD, (120, 1)), 1.9, 5.2)
    e = np.array([-1, 1, 1])
    return L + [(v, f, n), (v * e, f[:, ::-1], n * e)]


def _volta(a):
    """ângulo que a ficha não mostra, trocado pelo vizinho espelhado que ela mostra"""
    b = np.abs(a)
    lim = np.radians(56)
    c = np.where(b < np.pi / 2, np.where(b > lim, 2 * lim - b, b), np.where(b < np.pi - lim, 2 * (np.pi - lim) - b, b))
    return c * np.sign(a)


def _raio(a, hx, hz, n):
    return 1 / ((np.abs(np.sin(a)) / hx) ** n + (np.abs(np.cos(a)) / hz) ** n) ** (1 / n)


def emprestimo(p):
    """de onde copiar o tecido quando a ficha não mostra o ponto: o mesmo pano, no trecho visível ao lado"""
    x, y, z = p.T
    l = 150 - y
    sx = np.where(x < 0, -1.0, 1.0)
    g, rr, dy = gola(p)
    s, wx, wz, rx, rz = manga(p)
    lc = np.clip(l, 262, 520)
    t = secao(x, z, T_W(lc), T_B(lc), T_F(lc), 2.35)
    na_manga = (np.hypot(wx / rx, wz / rz) < 1.25) & (s > 8) & (t > 1.0)
    # manga
    s2 = np.where(s > 0.80 * L_M, 1.60 * L_M - s, s)
    a = _volta(np.arctan2(wx / rx, wz / rz))
    q = MA + s2[:, None] * MD + (rx * np.sin(a))[:, None] * LAT + (rz * np.cos(a))[:, None] * np.array([0, 0, 1.0])
    M = np.c_[q[:, 0] * sx, q[:, 1:]]
    # tronco. A gola e a barra copiam o peito e a faixa logo acima
    l2 = np.where(l > 472, 944 - l, l)
    l2 = np.where((g < 17) & (l < 336), 322 + (l - 285) * 0.8, l2)
    l2 = np.clip(l2, 300, 480)
    b, fr = T_B(l2), T_F(l2)
    c, h = (b + fr) / 2, (fr - b) / 2
    a = _volta(np.arctan2(x, z - c))
    r = _raio(a, T_W(l2), h, 2.35)
    T = np.c_[r * np.sin(a), 150 - l2, c + r * np.cos(a)]
    return np.where(na_manga[:, None], M, T)


def emprestimo_calca(p):
    x, y, z = p.T
    l = np.clip(150 - y, 470, 700)
    sx = np.where(x < 0, -1.0, 1.0)
    l2 = np.where(l < 506, 1012 - l, np.where(l > 672, 1344 - l, l))
    o, i, b, fr = C_O(l2), C_I(l2), C_B(l2), C_F(l2)
    m, hx, c, h = (o + i) / 2, (o - i) / 2, (b + fr) / 2, (fr - b) / 2
    a = _volta(np.arctan2(np.abs(x) - m, z - c))
    r = _raio(a, hx, h, 2.45)
    return np.c_[(m + r * np.sin(a)) * sx, 150 - l2, c + r * np.cos(a)]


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
    perna = np.maximum(perna, 470 - l) - ru * S(540, 560, l)
    f = smin(quad, perna, 8) + 1.4 * S(545, 520, l)
    # por baixo da barra da camiseta o cós recua
    f = f + 4.2 * S(1.0, -4, l - barra_l(z)) + 4.5 * S(-3, -8, l - barra_l(z))
    # costura lateral, barra pespontada e braguilha
    f = f - 0.5 * S(-11.2, -9.8, l - BAINHA + 7.5 * S(-45, 24, z)) + 0.5 * G(l - BAINHA + 7.5 * S(-45, 24, z) + 10.5, 0.9)
    f = -smin(-f, -(l - BAINHA + 7.5 * S(-45, 24, z)), 2.2)
    f = np.maximum(f, 481 - l)
    if oco:
        v = secao(a - (o + i) / 2, z, (o - i) / 2 - 3.4, b + 3.4, fr - 3.4, 2.45)
        f = np.maximum(f, -np.maximum(v, 660 - l))
    return f


# ------------------------------------------------------------------- tênis
PE = np.array([53.5, 0, -25.5])
ABRE = np.radians(20.5)
Z0_, Z1_ = -39.5, 97.5
# meia largura, desvio do centro e altura do cabedal ao longo do pé
P_W = tabela([(-39.5, 1), (-38, 9), (-34, 15.5), (-26, 20), (-12, 22.3), (10, 23), (30, 24.8), (52, 28.6), (68, 29.8), (80, 27.8), (89, 22.6), (94.5, 14), (97.5, 1)])
P_C = tabela([(-40, 0), (0, 0.5), (40, -0.5), (70, -1.6), (98, -3.5)])
P_H = tabela([(-40, 30), (-34, 36), (-20, 44), (0, 49), (22, 47.5), (40, 43), (55, 38.5), (68, 34.0), (78, 30.0), (86, 24.2), (92, 18.0), (96, 10.5), (98, 6)])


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
    f = d + w * (1 - np.sqrt(np.maximum(1 - np.minimum(t, 1) ** 2.9, 0))) * 0.96
    f = np.where(t > 1, np.maximum(f, h - H), f)
    f = np.maximum(f, l - 699)
    # biqueira e reforço: sulcos finos
    f = f + 0.55 * G(z - 80 + 0.016 * (x + 1) ** 2, 0.9) * (h > 2)
    gasp = np.abs(x + 0.5) - 9.5 - 0.16 * (80 - z)
    f = f - 0.9 * S(0.6, -0.6, -gasp) * S(79, 77, z) * S(20, 34, z) * S(5, 12, h)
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
    for i, z in enumerate((71.5, 62.5, 53.5)):
        meia = 9.5 + 0.16 * (80 - z) + 1.8
        x = np.linspace(-meia, meia, 23) - 0.5
        zz = z + 1.6 * np.sin(np.linspace(0, np.pi, 23)) * (1 if i % 2 else -0.3)
        y = topo(x, zz) + 2.3
        c = do_pe(np.c_[x, y, zz])
        tg = unit(np.gradient(c, axis=0))
        up = unit(np.cross(tg, np.cross([0, 1.0, 0], tg)))
        lat = unit(np.cross(up, tg))
        cad.append(pecas.tubo(c, lat, up, np.full(23, 2.9), np.full(23, 1.6), n=10, quad=2.6))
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
            ring = w0 + nn * 0.9 + 2.25 * (np.cos(a)[:, None] * ex + np.sin(a)[:, None] * ey)
            rad = unit(ring - w0 - nn * 0.9)
            b = np.arange(8) * 2 * np.pi / 8
            P = ring[:, None] + 0.85 * (np.cos(b)[:, None] * rad[:, None] + np.sin(b)[:, None] * nn)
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

    rec = np.array([0, 0, -14.5])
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
    return f + 0.50 * G(q + 0.5, 1.6) - 0.35 * G(q - 5.0, 3.6) - 0.10 * G(q + 5.5, 3.2)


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
