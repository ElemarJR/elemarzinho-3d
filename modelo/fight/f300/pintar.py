"""Cor da F300. Lê a ficha nas quatro vistas, desconta a luz do estúdio e grava só o pigmento."""

import io
from pathlib import Path

import cv2
import numpy as np
from cabeca import G, S, boca_y, unit
from scipy import ndimage as nd
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import cg
from tela import VISTAS, giro, projetar, rast

FICHA = Path(__file__).resolve().parent.parent / "ficha.png"

# a mesma luz do estúdio (assets/versoes/personagem.js), já dividida por pi
LUZES = [((-3.2, 5.2, 6.4), 0.36), ((4.6, 1.6, 2.4), 0.20), ((0.6, 3.6, -6.0), 0.36)]
AMB, CEU = 0.62, 0.12


def luz(n):
    e = np.full(len(n), AMB) + CEU * (0.5 + 0.5 * n[:, 1])
    for d, k in LUZES:
        d = np.array(d) / np.linalg.norm(d)
        e += k * np.maximum(n @ d, 0)
    return e


def lin(c):
    c = np.asarray(c, float) / 255
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


GRUPO = {"Pele": 1, "pele_bracos": 2, "camiseta": 3, "jeans": 4, "tenis_couro": 5, "tenis_sola": 6}


class Ficha:
    def __init__(s, M, k=3):
        s.k = k
        s.im = cv2.cvtColor(cv2.imread(str(FICHA)), cv2.COLOR_BGR2RGB).astype(np.float32)
        H, W = s.im.shape[:2]
        V = np.concatenate([m["v"] for m in M])
        o = np.cumsum([0] + [len(m["v"]) for m in M])
        F = np.concatenate([m["f"] + a for m, a in zip(M, o)])
        g = np.concatenate([np.full(len(m["f"]), GRUPO.get(m["mat"], 9)) for m in M])
        r, b, l = s.im[..., 0], s.im[..., 2], s.im.mean(-1)
        fundo = nd.binary_dilation(s.im.min(-1) > 236, iterations=1)
        pele = (r - b > 32) & (r > 1.22 * b) & (l > 52)
        ok = {1: pele, 2: pele, 3: (np.abs(r - b) < 26) & (l > 13) & (l < 118), 4: (l < 105) & (r - b < 46), 5: (l < 150) & (np.abs(r - b) < 22), 6: l > 128}
        linha = np.arange(H)[:, None]
        ok[3] &= linha < 491
        ok[4] &= linha > 497
        s.ok = {q: nd.binary_erosion(m & ~fundo, iterations={1: 3, 2: 3, 3: 2, 4: 2}.get(q, 1)) for q, m in ok.items()}
        s.z, s.g = [], []
        for i in range(4):
            x0 = 543 * i
            p = projetar(V, i)
            p[:, 0] = (p[:, 0] - x0) * k
            p[:, 1] *= k
            z, t, _ = rast(p, F, 543 * k, H * k)
            gi = np.where(t >= 0, g[np.maximum(t, 0)], 0)
            s.z.append(z)
            # confiança cresce para dentro da peça: contorno não mancha
            amp = lambda m: np.repeat(np.repeat(m[:, x0 : x0 + 543], k, 0), k, 1)
            s.g.append({q: np.clip((nd.distance_transform_edt((gi == q) & amp(s.ok[q])) / k - {1: 1.6, 2: 1.0}.get(q, 0.8)) / {1: 6.0, 2: 5.0}.get(q, 4.0), 0, 1) for q in GRUPO.values()})

    def colher(s, p, n, grupo, espelho=0.0, foco=(3.0, 1.2, 1.0, 1.6)):
        """cor linear média das vistas que enxergam cada ponto, e o peso total"""
        R = []
        for m in (1, -1):
            C, W = np.zeros((len(p), 3)), np.zeros(len(p))
            q, nn = p * [m, 1, 1], n * [m, 1, 1]
            for i in range(4):
                t = projetar(q, i)
                x, y = t[:, 0], t[:, 1]
                f = np.maximum(nn @ giro(i)[2], 0)
                xi, yi = ((x - 543 * i) * s.k).astype(int), (y * s.k).astype(int)
                d = (xi >= 0) & (yi >= 0) & (xi < 543 * s.k) & (yi < s.im.shape[0] * s.k)
                xi, yi = np.where(d, xi, 0), np.where(d, yi, 0)
                v = d & (s.z[i][yi, xi] < t[:, 2] + 2.5)
                cf = s.g[i][grupo][yi, xi]
                w = np.where(v, cf * f**7 * (f > 0.25) * foco[i], 0)
                if grupo == 1 and i:  # o rosto é lido de frente, as outras vistas completam
                    w = w * np.where((q[:, 2] > 25) & (np.abs(q[:, 0]) < 78) & (q[:, 1] < 40), 0.004, 1)
                w = w + 1e-12
                mx = (x - 0.5).astype(np.float32)
                my = (y - 0.5).astype(np.float32)
                c = np.zeros((len(p), 3))
                for a in range(0, len(p), 30000):
                    c[a : a + 30000] = cv2.remap(s.im, mx[a : a + 30000, None], my[a : a + 30000, None], cv2.INTER_CUBIC)[:, 0]
                C += lin(np.clip(c, 0, 255)) * w[:, None]
                W += w
            R.append((C, W))
        # o lado espelhado só entra onde a própria vista não alcança
        (C, W), (D, X) = R
        X = X * (espelho + (1 - espelho) * np.clip(1 - W / 0.02, 0, 1))
        D = D * (X / np.maximum(R[1][1], 1e-12))[:, None]
        return (C + D) / (W + X)[:, None], W + X


def teto(c, m=0.97):
    """limita o brilho sem mudar o matiz"""
    return c * np.minimum(1, m / np.maximum(c.max(1), 1e-6))[:, None]


def completar(c, w, f, n, forca=0.02, liso=0.0, roupa=False):
    """preenche onde nenhuma vista alcança, com a cor escorrendo pela malha"""
    e = np.r_[f[:, :2], f[:, 1:], f[:, [2, 0]]]
    e = np.unique(np.sort(e, 1), axis=0)
    A = coo_matrix((np.ones(len(e) * 2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (n, n)).tocsr()
    L = diags(np.asarray(A.sum(1)).ravel()) - A
    k = np.clip(w / 0.05, 0, 1) ** 1.5
    K = (diags(k + 1e-7) + (forca + liso) * L).tocsr()
    med, ce = np.median(c[k > 0.5], 0) if (k > 0.5).any() else c.mean(0), c[k > 0.3] if (k > 0.3).any() else c
    r = np.stack([cg(K, k * c[:, j] + 1e-7 * np.average(c[:, j], weights=k + 1e-9), x0=c[:, j] * (k > 0) + np.average(c[:, j], weights=k + 1e-9) * (k == 0), rtol=1e-6, maxiter=3000)[0] for j in range(3)], 1)
    # ponto sem nenhum vizinho visto não inventa cor
    a, b = np.percentile(ce, 0.5, 0), np.percentile(ce, 99.5, 0)
    ruim = roupa & ((r < a * 0.9) | (r > b * 1.1)).any(1) & (k < 0.05)
    r[ruim] = med
    return r


def ruido(p, esc):
    """grão ancorado na superfície"""
    q = np.floor(p * esc) * [0.1031, 0.1030, 0.0973]
    q = q - np.floor(q)
    q = q + (q * (q[:, [1, 0, 2]] + 33.33)).sum(1)[:, None]
    r = (q[:, 0] + q[:, 1]) * q[:, 2]
    return r - np.floor(r)


def cor_rosto(M, fi):
    """rosto, pálpebras e orelhas são uma pele só: as cores saem da mesma conta"""
    P = [m for m in M if m["mat"] == "Pele" and m["nome"] != "Pescoco"]
    for m in P:
        p, n = m["v"], m["n"]
        c, w = fi.colher(p, n, 1)
        if m["nome"] == "Rosto":
            nb = m["bolsa"]
            w[:nb] = 0
        c = c / luz(n)[:, None]
        m["_c"], m["_w"] = c, w
    rosto = P[0]
    nb = rosto["bolsa"]
    x, y, z = rosto["v"].T
    a = np.abs(x)
    # sobrancelha, olho e armação não deixam tinta na pele de baixo
    sob = (z > 40) & (a > 15) & (a < 80) & (y > 27) & (y < 54)
    olho = (z > 40) & (np.hypot((a - 42) / 31, (y + 1) / 23) < 1)
    rosto["_w"][sob | olho] = 0
    # em volta da orelha o desenho não coincide: a pele vem dos vizinhos
    rosto["_w"][(a > 76) & (y > -80) & (y < 20) & (z > -104) & (z < -8)] *= 0.0
    c = completar(rosto["_c"], rosto["_w"], rosto["f"], len(rosto["v"]), 0.12)
    # testa: tom liso, e as duas rugas desenhadas por cima
    from cabeca import ruga

    liso = completar(c, 0.05 * np.ones(len(c)) * (np.arange(len(c)) >= nb), rosto["f"], len(c), 4.0)
    t_ = np.maximum(S(50, 60, y), np.maximum(S(66, 84, a) * S(60, 30, z), S(10, -20, z)) * 0.9)[:, None]
    c = c * (1 - t_) + liso * t_
    t_ = (0.75 * S(56, 70, a) * S(-90, -70, y))[:, None]
    meio = completar(c, 0.05 * (np.arange(len(c)) >= nb), rosto["f"], len(c), 1.2)
    c = c * (1 - t_) + meio * t_
    for y0, k in ((73.2, 0.15), (62.0, 0.17)):
        r = y - ruga(a, y0)
        c = c * (1 - k * (G(r, 1.5) * S(84, 54, a) * S(20, 50, z))[:, None] * [0.55, 1.0, 1.05])
        c = c * (1 + 0.035 * (G(r + 3.4, 2.2) * S(84, 54, a) * S(20, 50, z))[:, None])
    rosto["_c"] = c
    from scipy.spatial import cKDTree

    arv = cKDTree(rosto["v"][nb:])
    for m in P[1:]:
        if m["nome"].startswith("Pálpebra"):
            d, i = arv.query(m["v"], 8)
            base = (c[nb:][i] * (1 / (d + 0.5))[..., None]).sum(1) / (1 / (d + 0.5)).sum(1)[:, None]
            m["_c"] = completar(base, 0.02 * np.ones(len(base)), m["f"], len(base), 1.0)
            l, topo = m["linha"], m["nome"].startswith("Pálpebra1")
            # cílio e sombra na margem de cima. Embaixo, margem rosada e a bolsa suave da ficha
            canto = 1 - np.abs(m["vao"]) ** 5
            b = (np.maximum(G(l + 2.0, 3.0), G(l - 1.0, 2.4)) * canto)[:, None] * (np.array([0.58, 0.74, 0.76]) if topo else np.array([0.10, 0.24, 0.24]))
            m["_c"] = m["_c"] * (1 - b) * np.where(l < -4, 0.8, 1)[:, None]
            if topo:
                m["_c"] = m["_c"] * (1 - 0.13 * G(l - 9, 6)[:, None] * [0.8, 1, 1])
            else:
                m["_c"] = m["_c"] * (1 - 0.13 * G(l - 15, 2.6)[:, None] * [0.7, 1, 1])
        else:
            # orelha: a frente copia o desenho do perfil, as costas ficam no tom da pele com rubor
            an = m["par"][:, 3]
            perto = c[nb:][(np.abs(y[nb:] + 30) < 22) & (np.abs(z[nb:] + 20) < 12)].mean(0)
            bor = perto * [1.03, 0.87, 0.83]
            if not hasattr(fi, "orelha"):
                r = fi.im[136:228, 1236:1316]
                ok = nd.binary_erosion((r[..., 0] - r[..., 2] > 40) & (r.mean(-1) > 92) & (r.min(-1) < 215), iterations=1)
                i_ = nd.distance_transform_edt(~ok, return_distances=False, return_indices=True)
                fi.orelha = lin(cv2.GaussianBlur(r[i_[0], i_[1]], (0, 0), 0.8))
            par = m["par"]
            ce = np.array([1275.5, 181.0])
            e_ = np.hypot(*(par[:, :2] - ce).T)
            px = ce + (par[:, :2] - ce) * (1 - 2.6 * S(0, 20, e_) / np.maximum(e_, 1))[:, None]
            pin = np.stack([nd.map_coordinates(fi.orelha[..., q], [px[:, 1] - 136.5, px[:, 0] - 1236.5], order=1, mode="nearest") for q in range(3)], 1)
            lado = np.array([np.sign(m["v"][0, 0]), 0, 0.0])
            pin = pin / (0.55 * luz(lado[None])[0] + 0.45 * luz(m["n"]))[:, None]
            k = S(15, 30, an)[:, None]
            m["_c"] = bor * 0.94 * (1 - k) + pin * k
            # a frente e o lóbulo se dissolvem na bochecha
            d, i = arv.query(m["v"], 12)
            viz = (c[nb:][i] * (1 / (d + 1.0))[..., None]).sum(1) / (1 / (d + 1.0)).sum(1)[:, None]
            k = (S(9.0, 1.5, 1303 - par[:, 0]) * 0.85)[:, None]
            m["_c"] = m["_c"] * (1 - k) + viz * k
    x, y, z = rosto["v"].T
    a = np.abs(x)
    # linha do sorriso e interior da boca
    anel = np.arange(len(x)) // 288 - 11
    k = (np.exp(-((np.maximum(anel, 0) / 1.5) ** 2)) * (anel >= 0))[:, None]
    c = c * (1 - k) + k * np.array([0.27, 0.055, 0.035])
    fundo = np.clip(-anel / 8, 0, 1)[:, None]
    c[:nb] = (np.array([0.30, 0.060, 0.045]) * (1 - fundo) + np.array([0.045, 0.006, 0.006]) * fundo)[:nb]
    # linha escura da pálpebra de cima
    t_ = np.hypot((a - 42.3) / 24.6, (y - 2) / 18.0)
    c = c * (1 - 0.42 * (G(t_ - 0.99, 0.075) * S(4, 12, y) * (z > 40))[:, None] * [0.8, 1, 1])
    # narinas
    na = np.exp(-(((a - 12.2) / 4.8) ** 2) - ((y + 48.2 - 0.10 * (a - 12)) / 2.3) ** 2) * (z > 96)
    c = c * (1 - 0.72 * na[:, None] * [0.9, 1.0, 1.0])
    rosto["_c"] = c
    for m in P:
        g = (ruido(m["v"], 1.9) - 0.5) * (m["v"][:, 2] > -60)
        m["cor"] = teto(m["_c"] * (1 + 0.03 * g[:, None] * [0.7, 1, 1.1]))
    for m in M:
        if m["nome"] == "Pescoco":
            m["cor"] = np.tile(c[nb:][rosto["v"][nb:, 1] < -128].mean(0), (len(m["v"]), 1))


def cor_olhos(M):
    for m in M:
        if m["mat"] == "Castanho":
            r, a = m["raio"], m["ang"]
            # castanho: aro escuro, meio quente e meia-lua clara embaixo
            base = np.array([0.115, 0.040, 0.011])
            claro = np.array([0.33, 0.128, 0.034])
            aro = np.array([0.022, 0.009, 0.005])
            k = S(0.25, 0.95, -np.sin(a)) * S(0.40, 0.72, r) * 0.95 + 0.16
            raios = 0.5 + 0.5 * np.sin(a * 23 + 2 * np.sin(a * 7))
            c = base + (claro - base) * np.clip(k * (0.78 + 0.32 * raios * S(0.42, 0.6, r)), 0, 1)[:, None]
            c = c * (1 - 0.5 * S(0.2, 0.9, np.sin(a)) * S(0.3, 0.8, r))[:, None]
            b = S(0.80, 0.95, r)[:, None]
            m["cor"] = c * (1 - b) + aro * b
        elif m["mat"] == "Esclera":
            y = m["v"][:, 1] - 2
            x = np.abs(m["v"][:, 0]) - 42
            s = 0.84 - 0.42 * S(3, 15, y) - 0.10 * S(11, 20, np.abs(x))
            m["cor"] = s[:, None] * np.array([0.93, 0.92, 0.92])
        elif m["mat"] == "Osso":
            v, q, u = m["par"].T
            s = (1 - 0.42 * v**1.5) * (1 - 0.35 * np.abs(u) ** 3) * np.where(q > 1.05, 0.35, 1)
            m["cor"] = s[:, None] * np.array([0.90, 0.86, 0.78])
        elif m["mat"] == "Pelos":
            s, v, t = m["par"].T
            claro, escuro = np.array([0.370, 0.150, 0.066]), np.array([0.170, 0.060, 0.026])
            k = np.clip(0.60 + 0.38 * t - 0.34 * S(0.45, 0.0, v) + 0.1 * S(0.5, 1, v), 0, 1)[:, None]
            m["cor"] = escuro + (claro - escuro) * k


def textura(m, tam, fi, grupo, extra=None, mais=None, emprestar=None):
    """pinta texel por texel. mais: a peça espelhada que divide o mesmo mapa"""
    f, uv = m["f"], m["uv"]
    _, t, b = rast(np.c_[uv * tam, np.zeros(len(uv))], f, tam, tam)
    ok = t >= 0
    tri, bb = f[t[ok]], b[ok]
    P = (m["v"][tri] * bb[..., None]).sum(1)
    if "banda" in m:
        m["_peca"] = m["banda"][m["orig"]][tri[:, 0]]
    N = unit((m["n"][tri] * bb[..., None]).sum(1))
    esp = 1.0 if mais else 0.12
    cv, wv = fi.colher(m["v"], m["n"], grupo, esp)
    if emprestar:
        wv = wv * (1 - emprestar(m["v"])[1])
    pv = cv / luz(m["n"])[:, None]
    cv = completar(pv, wv, f, len(cv), 0.05, 0, grupo in (3, 4))
    base = (cv[tri] * bb[..., None]).sum(1)
    c, w = fi.colher(P, N, grupo, esp)
    c = c / luz(N)[:, None]
    k = np.clip(w / 0.05, 0, 1)[:, None] ** 1.5
    if emprestar:
        # o pano que a ficha não mostra: o tom vem dos vizinhos, a trama e as dobras finas vêm do trecho visível ao lado
        from scipy.spatial import cKDTree

        liso = completar(pv, wv, f, len(cv), 0.5, 5.0, True)
        arv = cKDTree(m["v"])
        P2, forca = emprestar(P)
        k = k * (1 - forca[:, None])
        q = k[:, 0] < 0.999

        def trama(X):
            d, i = arv.query(X)
            a, b = fi.colher(X, m["n"][i], grupo, 1.0)
            t = a / luz(m["n"][i])[:, None] / np.maximum(liso[i], 1e-5)
            # na malha só a trama, sem sombra nem cor. No jeans, também o pesponto
            t = np.clip(np.repeat(t.mean(1)[:, None], 3, 1), 0.84, 1.18) if grupo == 3 else np.clip(t, 0.62, 1.7)
            return t, np.clip(b / 0.05, 0, 1)[:, None] ** 1.5

        t2, k2 = trama(P2[q])
        # se nem o vizinho aparece, vale o meio do peito ou da coxa
        X = P2[q] * ([0.45, 1, 1] if grupo == 3 else [1, 1, 1])
        X[:, 1] = np.clip(X[:, 1], *((-300, -185) if grupo == 3 else (-520, -400)))
        X[:, 2] = 60 if grupo == 3 else 40
        d, i3 = arv.query(X)
        X[:, 2] = m["v"][i3][:, 2]
        t3, k3 = trama(X)
        t3 = t3 * k3 + 1 - k3
        base[q] = base[q] * (t2 * k2 + t3 * (1 - k2))
    c = c * k + base * (1 - k)
    if extra:
        c = extra(P, N, c, k)
    im = np.zeros((tam, tam, 3))
    im[ok] = teto(np.maximum(c, 0))
    # sangria para fora das ilhas
    i = nd.distance_transform_edt(~ok, return_distances=False, return_indices=True)
    im = im[i[0], i[1]]
    im = (srgb(im) * 255 + 0.5).astype(np.uint8)
    return im


def jpg(im, q=92):
    return cv2.imencode(".jpg", im[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, q])[1].tobytes(), "image/jpeg"


def pintar(M, J, base):
    fi = Ficha(M)
    cor_rosto(M, fi)
    cor_olhos(M)
    por = {m["nome"]: m for m in M}
    rosto = por["Rosto"]
    tex = {}

    def malha(P, N, c, b):
        g = ruido(P, 1.35) - 0.5
        fio = np.sin(P[:, 1] * 5.2 + 0.6 * np.sin(P[:, 0] * 0.9)) * 0.5
        # costuras da gola, do ombro, da lateral, da barra e das mangas
        import corpo

        l = 150 - P[:, 1]
        g_, rr, dy = corpo.gola(P)
        s, wx, wz, rx, rz = corpo.manga(P)
        s = s / corpo.L_M
        ba = corpo.barra_l(P[:, 2])
        lc = np.clip(l, 262, 520)
        tr = corpo.secao(P[:, 0], P[:, 2], corpo.T_W(lc), corpo.T_B(lc), corpo.T_F(lc), 2.35)
        manga = (np.hypot(wx / rx, wz / rz) < 1.3) & (s > 0.1) & (tr > 0.8)
        corpo_ = ~manga & (g_ > 1.0)
        risco = lambda d, e: np.exp(-((d / e) ** 2))
        traco = 0.62 + 0.38 * np.sin((P[:, 0] + P[:, 2]) * 2.4)
        # faixa da gola: um vinco escuro embaixo e o pesponto claro logo depois
        peca = por["camiseta"]["_peca"]
        # a barra da manga tem um tom só, o da própria manga
        pu = peca == 2
        c[pu] = 0.2 * c[pu] + 0.8 * np.percentile(c[manga & (peca == 0) & (s > 0.35) & (s < 0.8)], 72, axis=0)
        faixa = peca == 1
        fora = np.where((dy < 0) & (peca == 0), np.maximum(g_, 0), 9)
        esc = 0.55 * S(1.6, 0.2, fora)
        cla = 0.16 * risco(fora - 2.6, 0.7)
        # pesponto fino no meio da faixa, e a borda de baixo dobrada
        esc = np.maximum(esc, 0.34 * S(-3.4, -4.8, dy) * faixa)
        c = c * np.where(faixa, 0.84, 1)[:, None]
        esc = np.maximum(esc, 0.30 * risco((s - 0.845) * corpo.L_M + 1.0, 0.8) * manga * (peca == 0))
        cla = np.maximum(cla, 0.26 * risco((s - 0.845) * corpo.L_M, 0.7) * manga * (peca == 0))
        esc = np.maximum(esc, 0.26 * risco(l - ba + 13.6, 0.8) * corpo_)
        cla = np.maximum(cla, 0.30 * risco(l - ba + 12.6, 0.7) * corpo_)
        meio = (corpo.T_B(lc) + corpo.T_F(lc)) / 2
        esc = np.maximum(esc, 0.24 * risco(P[:, 2] - meio - 3, 0.8) * corpo_ * (l > 345))
        # na ficha o braço faz sombra na lateral. Ela sai do pigmento, porque o braço se mexe
        an = np.abs(np.degrees(np.arctan2(P[:, 0], P[:, 2] - meio)))
        b_ = S(48, 66, an) * S(134, 116, an) * corpo_ * S(300, 330, l)
        cl = c.mean(1)
        c = c * (1 + b_ * (np.clip(np.median(cl[corpo_ & (an < 45) & (l > 340)]) / np.maximum(cl, 1e-5), 1, 1.6) - 1))[:, None]
        # a axila estica muito nos golpes: tom liso, sem costura
        ax = S(19, 6, np.hypot(np.abs(P[:, 0]) - 77, P[:, 1] + 213))[:, None]
        c = c * (1 - ax) + np.median(c[corpo_], 0) * 0.88 * ax
        esc, cla = esc * (1 - ax[:, 0]), cla * (1 - ax[:, 0])
        c = c * (1 - esc)[:, None] * (1 + cla * traco)[:, None]
        # o avesso fica na sombra
        oc = S(-1.6, -4.5, rr) * (l < 325) * (dy < 3) * (np.abs(P[:, 0]) < 48)
        c = c * (1 - 0.72 * oc * S(4, -6, dy))[:, None]
        return c * (1 + 0.10 * g + 0.035 * fio)[:, None]

    def pano(P):
        import corpo

        l = 150 - P[:, 1]
        g_, rr, dy = corpo.gola(P)
        s = corpo.manga(P)[0] / corpo.L_M
        lc = np.clip(l, 262, 520)
        tr = corpo.secao(P[:, 0], P[:, 2], corpo.T_W(lc), corpo.T_B(lc), corpo.T_F(lc), 2.35)
        # gola, barras e axila não coincidem com o desenho: vêm sempre do pano ao lado
        f = np.maximum(S(16, 11, g_) * (l < 334) * (P[:, 2] > -30), S(-3, 1, l - corpo.barra_l(P[:, 2]) + 13))
        f = np.maximum(f, S(0.80, 0.84, s) * (tr > 0.8))
        return corpo.emprestimo(P), f

    def brim(P):
        import corpo

        l = 150 - P[:, 1]
        return corpo.emprestimo_calca(P), np.maximum(S(503, 499, l), S(675, 678, l))

    def sarja(P, N, c, b):
        u = P[:, 0] * np.abs(N[:, 2]) + P[:, 2] * np.abs(N[:, 0])
        t = np.sin((u * 1.0 + P[:, 1] * 0.8) * 4.4)
        g = ruido(P, 1.6) - 0.5
        # bolsos da frente: boca curva com pesponto duplo, da costura lateral até debaixo da barra
        a, l = np.abs(P[:, 0]), 150 - P[:, 1]
        fr = S(0.05, 0.30, N[:, 2])
        boca = 499.5 - 9.0 * np.clip((84.5 - a) / 19.0, 0, 1.6) ** 1.7
        d = (l - boca) * 0.80
        zona_ = fr * (a > 58) * (a < 86) * (P[:, 2] > 5)
        c = c * (1 - 0.50 * zona_ * np.exp(-(((d + 1.3) / 0.8) ** 2)))[:, None]
        pont = S(-0.5, 0.4, np.sin(a * 2.9))
        k = np.maximum(np.exp(-(((d - 0.3) / 0.42) ** 2)), np.exp(-(((d - 2.4) / 0.42) ** 2))) * zona_ * pont * 0.62
        c = c * (1 - k[:, None]) + np.array([0.215, 0.118, 0.045]) * k[:, None]
        return c * (1 + 0.075 * t + 0.14 * g)[:, None]

    def mao(P, N, c, b):
        # a mão da ficha está em outra posição: pele lisa, com rubor nas juntas e unhas
        wr = J["Hand"]
        k = S(-304, -322, P[:, 1])[:, None]
        pele = np.median(c[(P[:, 1] > -310) & (P[:, 1] < -262)], 0)
        pele = teto(pele[None] * 1.07)[0]
        c = c * 0.45 + pele * 0.55
        ver = pele * [0.99, 0.86, 0.83]
        r = np.zeros(len(P))
        for d in ("Index", "Middle", "Ring", "Pinky"):
            for q, l in (("1", 7.5), ("2", 5.0), ("3", 5.5)):
                r = np.maximum(r, 0.5 * np.exp(-((np.linalg.norm(P - J[f"Hand{d}{q}"] - [5, 0, 0], axis=1) / l) ** 2)))
            u = unit((J[f"Hand{d}3"] - J[f"Hand{d}2"])[None])[0]
            r = np.maximum(r, 0.7 * np.exp(-((np.linalg.norm(P - J[f"Hand{d}3"] - u * 10, axis=1) / 7) ** 2)))
        u = unit((J["HandThumb3"] - J["HandThumb2"])[None])[0]
        r = np.maximum(r, 0.7 * np.exp(-((np.linalg.norm(P - J["HandThumb3"] - u * 11, axis=1) / 8) ** 2)))
        h = pele * (1 - r[:, None]) + ver * r[:, None]
        # sombra entre os dedos
        h = h * (1 - 0.10 * S(0.3, -0.7, N[:, 0]))[:, None]
        for d, lado, comp, larg in [("Index", [1, 0, 0.15], 7.2, 3.9), ("Middle", [1, 0, 0.05], 7.2, 4.0), ("Ring", [1, 0, -0.05], 7.2, 3.9), ("Pinky", [1, 0, -0.15], 6.4, 3.4), ("Thumb", [0.55, 0.05, 0.85], 8.0, 4.6)]:
            a3, a2 = J[f"Hand{d}3"], J[f"Hand{d}2"]
            u = unit((a3 - a2)[None])[0]
            o = np.array(lado, float)
            o = unit((o - u * (o @ u))[None])[0]
            t = np.cross(u, o)
            q = P - (a3 + u * (8.4 if d == "Thumb" else 7.2))
            cima = q @ o
            e = (np.abs(q @ u) / (comp / 2)) ** 2.6 + (np.abs(q @ t) / larg) ** 2.6
            n = S(1.10, 0.92, e) * (cima > 2)
            bor = np.exp(-(((e - 1.06) / 0.16) ** 2)) * (cima > 2)
            h = h * (1 - 0.20 * bor[:, None] * [0.35, 0.6, 0.6])
            h = h * (1 - n[:, None]) + n[:, None] * (pele * [1.02, 1.05, 1.06] * (1 + 0.10 * S(0.0, 2.6, q @ u))[:, None])
        c = c * (1 - k) + h * k
        # prega do punho
        q = (P - wr) @ unit((wr - (J["ForeArm"] + [0, 0, -8.0]))[None])[0]
        c = c * (1 - 0.12 * np.exp(-(((q + 0.5) / 1.3) ** 2)) * (P[:, 1] < -270))[:, None] ** np.array([0.7, 1.05, 1.1])
        # sombra de contato entre os dedos e na palma, medida no próprio volume
        from corpo import braco

        oc = np.zeros(len(P))
        baixo = P[:, 1] < -296
        for d, p_ in ((2.5, 0.5), (6.0, 0.5)):
            oc[baixo] += p_ * np.clip(1 - braco((P + N * d)[baixo], J) / d, 0, 1)
        c = c * (1 - 0.62 * np.clip(oc * 1.15 - 0.10, 0, 1)[:, None] * [0.75, 1.05, 1.1])
        return c * (1 + 0.035 * (ruido(P, 1.9) - 0.5))[:, None]

    tex["camiseta"] = jpg(textura(por["camiseta"], 2048, fi, 3, malha, None, pano))
    tex["jeans"] = jpg(textura(por["calca"], 2048, fi, 4, sarja, None, brim))
    tex["pele_bracos"] = jpg(textura(por["braco_E"], 1024, fi, 2, mao, True))

    from corpo import no_pe

    def couro(P, N, c, b):
        q = no_pe(P)
        h = np.maximum(696.5 - (150 - q[:, 1]), 0)
        k = np.tile([0.0125, 0.0125, 0.0135], (len(P), 1))
        # costuras: biqueira, gáspea e calcanhar
        g = np.exp(-(((q[:, 2] - 80 + 0.016 * (q[:, 0] + 1) ** 2) / 0.9) ** 2)) * (h > 2)
        l = np.abs(q[:, 0] + 0.5) - 9.5 - 0.16 * (80 - q[:, 2])
        g = np.maximum(g, np.exp(-((l / 0.7) ** 2)) * (q[:, 2] < 78) * S(20, 34, q[:, 2]) * S(5, 12, h))
        g = np.maximum(g, np.exp(-(((q[:, 2] + 14 + 0.35 * h) / 0.8) ** 2)) * (h > 2))
        k = k * (1 - 0.62 * g)[:, None]
        return k * (1 + 0.22 * (ruido(P, 1.7) - 0.5))[:, None]

    def borracha(P, N, c, b):
        l = 150 - P[:, 1]
        k = np.tile([0.76, 0.735, 0.735], (len(P), 1))
        k = k * (1 - 0.20 * np.exp(-(((l - 699.2) / 0.7) ** 2)) - 0.12 * S(702, 712, l))[:, None]
        return k * (1 + 0.03 * (ruido(P, 1.4) - 0.5))[:, None]

    tex["tenis_couro"] = jpg(textura(por["tenis_E"], 1024, fi, 5, couro, True))
    tex["tenis_sola"] = jpg(textura(por["sola_E"], 1024, fi, 6, borracha, True))
    return tex
