"""Cabeça da Fight F300, esculpida direto sobre as quatro vistas da ficha.

Unidade: pixel da ficha. X para a esquerda do personagem, Y para cima, Z para a frente.
Y = 150 - linha da ficha. Z = coluna do perfil - 1336.
"""

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import map_coordinates

O = np.array([0.0, 0.0, -10.0])  # centro de onde a superfície é vista inteira


def G(x, w):
    return np.exp(-((x / w) ** 2))


def S(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


# ---------------------------------------------------------------- contornos
# (linha, coluna) lidos da ficha. Perfil: testa até o pescoço, sem nariz nem lábios.
FRENTE = [(18, 1320), (19, 1338), (24, 1360), (30, 1378), (36, 1390), (42, 1399), (48, 1406), (54, 1412), (60, 1418), (66, 1422),
          (72, 1426), (84, 1432), (96, 1436.5), (108, 1439), (120, 1440.5), (134, 1441), (146, 1441), (160, 1441.5),
          (176, 1442), (192, 1443), (206, 1444), (218, 1444), (230, 1443), (240, 1442.5), (248, 1442.5), (256, 1442.5), (262, 1441), (267, 1437),
          (271, 1429), (273.5, 1415), (275, 1395), (277, 1378), (281, 1371), (288, 1367), (300, 1365), (330, 1364)]
TRAS = [(18, 1320), (19, 1300), (24, 1281), (30, 1265), (36, 1253), (42, 1244), (48, 1237), (60, 1226), (72, 1217), (84, 1210), (96, 1205),
        (108, 1201), (120, 1199), (132, 1198), (144, 1198), (156, 1200), (168, 1203), (180, 1208), (192, 1214), (204, 1223), (216, 1233),
        (228, 1247), (240, 1263), (252, 1278), (260, 1285.5), (268, 1289.5), (276, 1291), (290, 1291), (330, 1290)]
# meia largura, média entre frente e costas
LADO = [(18, 1), (19, 14), (24, 34), (30, 48), (36, 58), (42, 66), (48, 72.3), (54, 78), (60, 82.8), (66, 87), (72, 90.8), (78, 93.8), (84, 96.5), (90, 98.5),
        (96, 100.5), (102, 102), (108, 103), (114, 103.8), (120, 104.6), (132, 104.8), (146, 104.3), (160, 102.8), (175, 100.8), (190, 98.3),
        (205, 95), (216, 92), (222, 89.8), (228, 87.5), (234, 84.8), (240, 81), (246, 76.8), (252, 71.2), (258, 64.5), (264, 55.5), (269, 47.5), (274, 43.2), (282, 42), (295, 42), (330, 43)]


def polar(pts, sinal, lado=False):
    """raio por elevação, de baixo até o alto da cabeça"""
    p = np.array(pts, float)
    y = 150 - p[:, 0]
    r = p[:, 1] if lado else sinal * (p[:, 1] - 1336 - O[2])
    t = np.r_[0, np.cumsum(np.hypot(np.diff(y), np.diff(r)))]
    u = np.linspace(0, t[-1], 1200)
    y, r = PchipInterpolator(t, y)(u), PchipInterpolator(t, r)(u)
    e, R = np.arctan2(y, r), np.hypot(y, r)
    k = np.argsort(e)
    return np.interp(ELEV, e[k], R[k])


ELEV = np.linspace(-np.pi / 2, np.pi / 2, 1441)


def borrar(v, sg):
    m = int(3.2 * sg)
    k = np.exp(-0.5 * (np.arange(-m, m + 1) / sg) ** 2)
    return np.convolve(np.pad(v, m, mode="edge"), k / k.sum(), "valid")


def alisar(a, b):
    """alisa dois meridianos opostos como uma curva só, que passa pelo alto da cabeça"""
    alto = (a[-1] + b[-1]) / 2
    c = np.r_[a[:-1], alto, b[-2::-1]]
    g = np.r_[ELEV, ELEV[-2::-1]]
    # crânio bem liso. A curva fina do queixo e da nuca só recebe um alisamento leve
    w = S(-0.86, -0.45, g)
    c = borrar(c, 7) * (1 - w) + borrar(borrar(c, 50), 32) * w
    return c[: len(a)], c[len(a) - 1 :][::-1]


_f, _t = alisar(polar(FRENTE, 1), polar(TRAS, -1))
_l, _ = alisar(*[polar(LADO, 1, True)] * 2)
_l = _l + (_f[-1] - _l[-1]) * S(0.7, 1.5, ELEV)
mF, mB, mL = [lambda q, v=v: np.interp(q, ELEV, v) for v in (_f, _t, _l)]
OLHO = np.array([42.0, 2.0])  # centro da abertura
GLOBO = np.array([35.5, 2.0, 53.0])  # o olho olha um pouco para fora: o canto de dentro fica à frente
RG = 29.0
NARIZ = dict(tip=(0, -35.5, 114.0), r=16.6)


# quadratura do corte horizontal por elevação, ajustada no contorno de três quartos
NE = np.array([-1.0, -0.8, -0.6, -0.4, -0.2, 0.0, 0.3, 0.7, 1.2])
NF = np.array([2.3, 2.02, 2.31, 2.42, 2.24, 2.05, 1.9, 1.94, 2.0])
NT = np.array([1.75, 1.86, 2.2, 2.19, 2.22, 2.47, 2.45, 2.16, 2.0])

_nf, _nt = [borrar(PchipInterpolator(NE, q)(np.clip(ELEV, -1, 1.2)), 85) for q in (NF, NT)]


def raio(d):
    e = np.arcsin(np.clip(d[:, 1], -1, 1))
    h = np.maximum(np.hypot(d[:, 0], d[:, 2]), 1e-9)
    c, s = d[:, 2] / h, np.abs(d[:, 0]) / h
    Rz = np.where(c > 0, mF(e), mB(e))
    Rl = mL(e)
    k = S(-0.25, 0.25, c)
    nn = np.interp(e, ELEV, _nf) * k + np.interp(e, ELEV, _nt) * (1 - k)
    return ((np.abs(c) / Rz) ** nn + (s / Rl) ** nn) ** (-1 / nn)


def esfera(p, c, r, e=(1, 1, 1)):
    q = (p - np.array(c)) / np.array(e)
    return np.linalg.norm(q, axis=1) - r


def capsula(p, a, b, ra, rb):
    a, b = np.array(a, float), np.array(b, float)
    t = np.clip(((p - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)
    return np.linalg.norm(p - a - t[:, None] * (b - a), axis=1) - (ra + (rb - ra) * t)


def boca_y(x):
    """linha do sorriso em repouso"""
    return -69.6 + 13.6 * np.minimum(np.abs(x) / 48.5, 1.6) ** 2.0


def F(p, labio=True, boca=True):
    """negativo por dentro da pele"""
    q = p - O
    m = np.linalg.norm(q, axis=1)
    d = q / np.maximum(m, 1e-6)[:, None]
    R = raio(d)
    f = (m - R) * 0.97
    x, y, z = p.T
    a = np.abs(x)
    fr = S(20, 55, z)
    # órbita rasa, maçã do rosto cheia
    f += fr * 9.6 * np.exp(-(np.abs((a - 42) / 29) ** 2.7) - np.abs((y - 1.5) / 19) ** 2.7)
    f += fr * 3.6 * np.exp(-(((a - 22) / 8) ** 2) - ((y - 0.5) / 11) ** 2)
    f -= fr * 1.5 * np.exp(-(((a - 58) / 22) ** 2) - ((y + 42) / 13) ** 2)
    # o canto da boca acompanha a curva da bochecha para trás
    f += fr * 14.5 * np.exp(-(((a - 52) / 13) ** 2) - ((y + 57) / 12.5) ** 2)
    # a bochecha cede onde o aro dos óculos apoia
    f += fr * 3.6 * np.exp(-(((a - 47) / 19) ** 2) - ((y + 32) / 9) ** 2)
    # de perfil, o lábio de cima e o dorso do nariz passam um pouco à frente
    f -= fr * 3.8 * np.exp(-((a / 20) ** 2) - ((y + 58.5) / 7.0) ** 2)
    f -= fr * 3.2 * np.exp(-((a / 9) ** 2) - ((y + 20) / 10) ** 2)
    # vale ao lado do nariz: a asa aparece inteira de perfil
    f += fr * 4.2 * np.exp(-(((a - 33) / 8.5) ** 2) - ((y + 42) / 12) ** 2)
    f -= fr * 1.6 * np.exp(-((a / 60) ** 2) - ((y - 37) / 10) ** 2)
    f += fr * 2.2 * np.exp(-((a / 21) ** 2) - ((y - 6) / 17) ** 2)
    # pálpebra: casca um pouco maior que o globo
    pa = np.c_[a, y, z]
    f = smin(f, esfera(pa, GLOBO, RG + 1.7), 4.2)
    # nariz: ponte, bola e asas
    n = capsula(pa, (0, 0, 88.5), (0, -33, 109), 8.2, 12.0)
    n = smin(n, esfera(pa, NARIZ["tip"], NARIZ["r"], (1.09, 0.9, 1.06)), 7)
    n = smin(n, esfera(pa, (17.9, -40.4, 98.5), 10.5, (1.0, 0.88, 1.35)), 6.0)
    f = smin(f, n, 7.5 - 2.9 * S(-24, -34, y))
    # narinas
    f += 5.6 * np.exp(-(((a - 11.8) / 4.6) ** 2) - ((y + 49.6) / 3.2) ** 2 - ((z - 111) / 7.5) ** 2)
    if not boca:
        return f + rugas(a, y, fr)
    # só o cantinho da boca entra mais: de perfil ela termina onde a ficha mostra
    f += fr * 6.5 * np.exp(-(((a - 50.5) / 8.5) ** 2) - ((y + 56.5) / 6.5) ** 2)
    # filtro e lábios
    by = boca_y(x)
    dy = y - by
    lar = S(50, 36, a) * fr
    f -= lar * (2.3 * np.exp(-(((dy - 5.5) / 6.2) ** 2)) + 2.9 * np.exp(-(((dy + 6.0) / 4.8) ** 2)) * S(44, 20, a))
    f += fr * 0.35 * np.exp(-((a / 3.2) ** 2) - ((y + 58) / 6) ** 2)
    f += fr * 1.5 * np.exp(-((a / 24) ** 2) - ((y + 87) / 6) ** 2)
    # queixo redondo, à frente do vinco do lábio, como no perfil da ficha
    f -= fr * 3.4 * np.exp(-((a / 21) ** 2) - ((y + 101.5) / 9.5) ** 2)
    # covinha curta além do canto da boca
    cx = 54.2 + 0.055 * (y + 54) ** 2 * (y > -54) * -1 + 0.03 * (y + 54) ** 2 * (y <= -54) * -1
    f += fr * 0.35 * np.exp(-(((a - cx) / 3.2) ** 2) - ((y + 54.5) / 6.2) ** 2)
    f += rugas(a, y, fr)
    if labio:
        f += lar * 2.6 * np.exp(-np.abs(dy) / 1.3) * S(49.5, 44, a)
    return f


def rugas(a, y, fr):
    f = 0
    for y0, k in ((73.2, 0.46), (62.0, 0.52)):
        t = y - ruga(a, y0)
        f = f + fr * k * S(82, 56, a) * (G(t, 1.7) - 0.42 * G(t + 4.0, 2.8) - 0.26 * G(t - 4.0, 3.0))
    return f


def ruga(a, y0):
    return y0 + 3.4 * G(a - 37, 21) - 0.0052 * np.maximum(a - 42, 0) ** 2


def solver(d, labio=True, lo=35.0, hi=185.0):
    d = unit(d)
    a, b = np.full(len(d), lo), np.full(len(d), hi)
    # de fora para dentro, para pegar a primeira parede
    passos = np.linspace(hi, lo, 61)
    achou = np.zeros(len(d), bool)
    for i in range(1, 61):
        v = F(O + d * passos[i], labio) < 0
        novo = v & ~achou
        a[novo], b[novo] = passos[i], passos[i - 1]
        achou |= v
    for _ in range(18):
        m = (a + b) / 2
        v = F(O + d * m[:, None], labio) < 0
        a, b = np.where(v, m, a), np.where(v, b, m)
    return O + d * ((a + b) / 2)[:, None]


def grad(p, h=0.35, labio=True):
    g = np.stack([F(p + h * e, labio) - F(p - h * e, labio) for e in np.eye(3)], 1)
    return unit(g)


# ---------------------------------------------------- profundidade de frente
PX = np.arange(-100, 100.5, 1.0)
PY = np.arange(-125, 125.5, 1.0)
_prof = {}


def prof(x, y, labio=False, boca=True):
    """Z da pele visto de frente, para arrastar a pele sem sair da superfície"""
    if (labio, boca) not in _prof:
        X, Y = np.meshgrid(PX, PY)
        q = np.c_[X.ravel(), Y.ravel(), np.zeros(X.size)]
        z = np.full(X.size, 150.0)
        fora = np.ones(X.size, bool)
        zs = np.arange(150, -12, -1.5)
        lo, hi = np.full(X.size, -12.0), np.full(X.size, -10.0)
        for k in zs:
            q[:, 2] = k
            v = F(q, labio, boca) < 0
            n = v & fora
            lo[n], hi[n] = k, k + 1.5
            fora &= ~v
        for _ in range(12):
            m = (lo + hi) / 2
            q[:, 2] = m
            v = F(q, labio, boca) < 0
            lo, hi = np.where(v, m, lo), np.where(v, hi, m)
        z = ((lo + hi) / 2).reshape(X.shape)
        _prof[labio, boca] = z
    return map_coordinates(_prof[labio, boca], [np.asarray(y) - PY[0], np.asarray(x) - PX[0]], order=1, mode="nearest")
