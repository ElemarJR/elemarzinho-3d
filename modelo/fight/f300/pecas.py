"""Peças da cabeça F300: rosto com boca, pálpebras, olhos, orelhas, sobrancelhas, óculos e dentes."""

import numpy as np
from cabeca import F, G, GLOBO, O, OLHO, RG, S, boca_y, esfera, grad, prof, solver, unit
from scipy.interpolate import CubicSpline, PchipInterpolator

ESTADOS = ["sorriso", "susto", "esforco", "fala", "piscar"]
inclina = np.sin(np.radians(2.4))  # a câmera da ficha olha um pouco de cima


def faixas(ni, nj, ciclo=False, inverte=False):
    i = np.arange(ni * nj).reshape(ni, nj)
    if ciclo:
        i = np.c_[i, i[:, :1]]
    a, b, c, d = i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, 1:].ravel(), i[1:, :-1].ravel()
    t = np.r_[np.c_[a, b, c], np.c_[a, c, d]]
    return t[:, ::-1] if inverte else t


def normais(p, f):
    n = np.zeros_like(p)
    q = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]])
    for k in range(3):
        np.add.at(n, f[:, k], q)
    return unit(n)


# ------------------------------------------------------------------- rosto
NA, NR, NB = 288, 196, 11  # colunas, anéis de pele e anéis para dentro da boca
CANTO = 48.5


def expressao(e, u, cima, mu):
    """deslocamento da linha da boca. u: -1 canto direito, 1 canto esquerdo"""
    a = np.abs(u)
    arco = np.sqrt(np.maximum(0, 1 - a**2.3))
    x0 = CANTO * u
    y0 = boca_y(x0)
    if e == "sorriso":  # aberto, com os cantos para cima
        x1 = 52.5 * u
        y1 = -64.5 + 17.0 * a**2.1
        y1 = y1 + np.where(cima, 3.4, -12.5) * arco
    elif e == "susto":  # ô redondo
        x1 = 28.5 * u
        y1 = -72.0 + np.where(cima, 9.5, -15.5) * np.sqrt(np.maximum(0, 1 - a**2.05))
    elif e == "esforco":  # dentes cerrados, cantos para baixo
        x1 = 43.5 * u
        y1 = -66.0 - 7.5 * a**2.2 + np.where(cima, 7.0, -7.5) * np.maximum(0, 1 - a**4.0) ** 0.55
    elif e == "fala":
        x1 = 37.0 * u
        y1 = -66.5 + 6.0 * a**2 + np.where(cima, 4.5, -18.5) * arco
    else:
        return np.zeros_like(u), np.zeros_like(u), 0.0
    return x1 - x0, y1 - y0, {"sorriso": 5.0, "susto": 9.0, "esforco": 2.0, "fala": 10.0}[e]


def rosto():
    al = np.arange(NA) * 2 * np.pi / NA
    # eixo que passa pela boca. Coordenadas: elipses confocais em ângulo
    m = unit(np.array([[0, -68.0, 116.0]]))[0]
    ey = unit(np.array([[0, m[2], -m[1]]]))[0]
    x = CANTO * np.cos(al)
    cima = np.sin(al) >= 0
    labio = np.c_[x, boca_y(x), prof(x, boca_y(x), True) - 1.0]
    # onde a linha dos lábios cai, em ângulo, vista do centro da cabeça
    dl = unit(labio - O)
    Rl = np.arccos(np.clip(dl @ m, -1, 1))
    ul, vl = dl[:, 0] * Rl / np.maximum(np.sin(Rl), 1e-9), (dl @ ey) * Rl / np.maximum(np.sin(Rl), 1e-9)
    fo = np.abs(ul).max()
    mumax = np.arccosh(np.pi / fo)
    # passo de anel quase constante na superfície, bem fino perto da boca
    rho = np.r_[0, np.cumsum(np.r_[np.linspace(0.0045, 0.0165, 34), np.full(95, 0.0158), np.linspace(0.016, 0.026, NR - 130)])]
    # anéis mais juntos onde passam as rugas da testa
    dens = lambda r: 1 + 1.25 * S(0.92, 1.0, r) * S(1.36, 1.26, r)
    g_ = np.linspace(0, rho[-1] * 1.4, 6000)
    c_ = np.r_[0, np.cumsum(dens(g_[:-1]) * np.diff(g_))]
    rho = np.interp(rho, c_, g_)
    rho = np.where(rho > 1.4, 1.4 + (rho - 1.4) * (np.pi * 0.9985 - 1.4) / (rho[-1] - 1.4), rho)
    mu = np.arcsinh(rho / fo)
    U, V = fo * np.cosh(mu)[:, None] * np.cos(al), fo * np.sinh(mu)[:, None] * np.sin(al)
    R0 = np.hypot(U, V)
    # longe da boca os anéis viram círculos para fechar no polo de trás
    w = S(0.9, 2.4, rho)[:, None]
    R = R0 * (1 - w) + rho[:, None] * w
    U, V = U * R / R0, V * R / R0
    # curva do sorriso, somada como ângulo e dissolvida nos anéis seguintes
    k = np.exp(-((rho[:, None] / 0.33) ** 2))
    U, V = U + (ul - U[0]) * k, V + (vl - V[0]) * k
    R = np.maximum(np.hypot(U, V), 1e-9)
    sn = np.sin(R) / R
    d = np.cos(R)[..., None] * m + (sn * U)[..., None] * np.array([1.0, 0, 0]) + (sn * V)[..., None] * ey
    p = solver(d.reshape(-1, 3)).reshape(NR, NA, 3)
    # primeiro anel exatamente na linha dos lábios
    p[0] = labio
    for i in range(1, 6):  # alisar a entrada do lábio
        p[i] = p[i] * (i / 6) + (p[0] * (6 - i) + p[6] * i) / 6 * (1 - i / 6)
    # abaixo da gola o pescoço afina, para não sair da camiseta quando a cabeça vira
    from corpo import gola_y

    borda = gola_y(p[..., 2]) - 1.0
    k = S(borda, borda - 12, p[..., 1])[..., None]
    p = np.where(k > 0, [0, 0, -9] * k + p * [1, 1, 1] * (1 - k) + k * ((p - [0, 0, -9]) * [0.68, 1, 0.68]), p)
    p[..., 1] = np.where(p[..., 1] < -159, -159 + 0.12 * (p[..., 1] + 159), p[..., 1])
    # afastar a pele de trás da pálpebra para o globo não encostar
    pele = p.reshape(-1, 3).copy()
    n0 = grad(pele)
    for s in (-1, 1):
        t = np.hypot((pele[:, 0] * s - OLHO[0] - 0.3) / 27.0, (pele[:, 1] - OLHO[1]) / 21.4)
        r2 = (pele[:, 0] * s - GLOBO[0]) ** 2 + (pele[:, 1] - GLOBO[1]) ** 2
        dentro = GLOBO[2] + np.sqrt(np.maximum(RG**2 - r2, 0)) - 6.5
        pele[:, 2] += (np.minimum(pele[:, 2], dentro) - pele[:, 2]) * S(0.995, 0.93, t) * (pele[:, 2] > 30)
    p = pele.reshape(NR, NA, 3)
    # bolsa da boca: lábio vira para dentro e abre a cavidade
    fundo = [(1.1, 0.2), (2.6, 0.7), (5, 1.2), (8, 1.6), (12, 1.8), (17, 1.6), (23, 1.2), (30, 0.7), (36, 0.3), (39, 0.1), (40, 0.0)][:NB]
    # perto dos cantos a boca entra também para o meio, porque ali o rosto já virou de lado
    bolsa = np.stack([p[0] - np.c_[np.sign(p[0][:, 0]) * min(dz, 14) * 1.05 * np.abs(p[0][:, 0] / CANTO) ** 4, 0 * p[0][:, 0], np.full(NA, dz)] for dz, _ in fundo])
    todos = np.concatenate([bolsa[::-1], p])
    f = faixas(NB + NR, NA, True, True)
    alvos = {}
    lin = np.r_[np.full(NB, 0.0), rho]
    ui = np.cos(al)
    for e in ESTADOS:
        q = todos.copy()
        if e != "piscar":
            dx, dy, jaw = expressao(e, ui, cima, 0)
            larg = {"sorriso": 0.30, "susto": 0.34, "esforco": 0.25, "fala": 0.31}[e]
            base = todos.copy()
            # a base do nariz fica parada
            livre = 1 - S(-63, -46, base[..., 1]) * S(64, 16, np.abs(base[..., 0]))
            wr = np.exp(-((lin / larg) ** 2))[:, None] * livre
            # longe dos lábios a abertura se espalha, sem marcar o canto
            freq = np.fft.rfftfreq(NA, 1 / NA)
            kk = np.exp(-0.5 * ((lin[:, None] / 0.30 * 0.42) * freq) ** 2)
            dx, dy = [np.fft.irfft(np.fft.rfft(q_)[None] * kk, NA, axis=1) for q_ in (dx, dy)]
            meia = np.fft.irfft(np.fft.rfft(np.where(cima, 0, 1.0))[None] * kk, NA, axis=1)
            # queixo desce como bloco, com transição na bochecha
            y, z, xa = base[..., 1], base[..., 2], np.abs(base[..., 0])
            wj = S(-62, -76, y) * S(14, 66, z) * S(-152, -96, y) * S(88, 30, xa)
            # o lábio de cima não desce com o queixo
            wj = wj * S(0.5, -7, y - boca_y(np.clip(base[..., 0], -62, 62)))
            wj[: NB + 1] = np.where(cima, 0, 1)
            # o que o lábio de baixo já desce não conta duas vezes
            desce = meia * jaw
            X = base[..., 0] + dx * wr
            Y = base[..., 1] + (dy + desce) * wr
            frente = z > 22
            zr = prof(base[..., 0], base[..., 1], False, False)
            zn = prof(X, Y, False, False)
            desl = np.where(frente, zn - zr, 0)
            desl[: NB + 1] = desl[NB]
            # a pele presa ao anel dos lábios acompanha, o resto escorrega
            q[..., 0] = X
            q[..., 1] = Y - jaw * np.maximum(wj, meia * wr)
            q[..., 2] = z + desl * S(0, 0.02, wr) - 0.22 * jaw * wj
            if e in ("susto", "fala", "esforco"):  # a covinha do sorriso some
                cov = F(base.reshape(-1, 3), False) - F(base.reshape(-1, 3), False, False)
                q[..., 2] += (cov.reshape(z.shape) * S(38, 48, np.abs(base[..., 0]))) * S(0, 0.10, wr)
            # cavidade abre atrás dos lábios
            for i, (dz, ab) in enumerate(fundo):
                lin_ = q[NB - 1 - i]
                lin_[:, 1] += np.where(cima, 1, -1) * ab * 4.2 * np.sqrt(np.maximum(0, 1 - ui**2))
                par = lin_[(-np.arange(NA)) % NA, 1]  # o mesmo x, do outro lábio
                lin_[:, 1] += (par - lin_[:, 1]) * 0.5 * S(34, 40, dz)
            x1, y1 = q[..., 0], q[..., 1]
            a1 = np.abs(x1)
            fr = S(20, 55, z)
            if e == "sorriso":  # maçãs sobem
                b = fr * np.exp(-(((a1 - 64) / 15) ** 2) - ((y1 + 42) / 13) ** 2)
                q[..., 2] += 1.4 * b
                q[..., 1] += 1.8 * b
                q[..., 2] -= 0.7 * fr * np.exp(-(((a1 - 61 - 0.25 * (y1 + 50)) / 3.6) ** 2) - ((y1 + 52) / 11) ** 2)
            if e == "esforco":
                q[..., 2] += 2.4 * fr * np.exp(-(((a1 - 44) / 13) ** 2) - ((y1 + 40) / 10) ** 2)
                q[..., 2] += 1.8 * fr * np.exp(-((a1 / 26) ** 2) - ((y1 + 92) / 7) ** 2)
        alvos[e] = q.reshape(-1, 3)
    return todos.reshape(-1, 3), f, alvos, NB * NA


# --------------------------------------------------------------- pálpebras
ABERT = {  # topo, base, altura do canto de dentro, do canto de fora, caída do topo
    "repouso": (15.9, -11.3, -3.4, 0.4, 0.0),
    "sorriso": (14.4, -8.6, -3.0, 0.9, 0.0),
    "susto": (16.9, -12.9, -2.6, 0.6, 0.0),
    "esforco": (10.6, -8.8, -3.8, 0.2, -4.2),
    "piscar": (-5.6, -5.9, -4.4, -2.2, 0.0),
}
NT_, NV = 97, 30


def margem(e, t, cima):
    """altura da borda da abertura. t: -1 no nariz, 1 na têmpora"""
    topo, base, ci, cf, cai = ABERT[e]
    c = ci + (cf - ci) * (t + 1) / 2
    if cima:
        k = np.maximum(0, 1 - np.abs(t + 0.06 * (1 - t * t)) ** 2.5) ** 0.60
        return OLHO[1] + c + (topo - (ci + cf) / 2) * k + cai * (0.5 - t) * k
    k = np.maximum(0, 1 - np.abs(t - 0.05 * (1 - t * t)) ** 2.4) ** 0.72
    return OLHO[1] + c + (base - (ci + cf) / 2) * k


def palpebra(lado, cima):
    t = np.sin(np.linspace(-np.pi / 2, np.pi / 2, NT_))
    xb = OLHO[0] + 20.0 * t
    # borda externa da peça: elipse que já está na pele do rosto
    ang = np.linspace(np.pi, 0, NT_)
    xe = OLHO[0] + 0.3 + 28.2 * np.cos(ang)
    ye = OLHO[1] + (1 if cima else -1) * 22.4 * np.sin(ang)
    v = np.linspace(0, 1, NV) ** 1.25

    def forma(e):
        yb = margem(e, t, cima)
        P = []
        # retorno: espessura da pálpebra em direção ao globo
        # forro: fecha o vão entre a margem e o globo, nos cantos
        for dz, ab in ((15, 2.6), (7, 1.6)):
            y = yb + (ab if cima else -ab)
            h = np.maximum(RG**2 - (xb - GLOBO[0]) ** 2 - (y - GLOBO[1]) ** 2, 0)
            P.append(np.c_[xb + 1.5 * t, y, GLOBO[2] + np.sqrt(h) - dz])
        for r in (1.0, 0.72, 0.42, 0.16):
            y = yb + (0.55 if cima else -0.55) * r**2
            raio = RG + 1.75 - 1.9 * r
            h = np.maximum(raio**2 - (xb - GLOBO[0]) ** 2 - (y - GLOBO[1]) ** 2, 0)
            P.append(np.c_[xb, y, GLOBO[2] + np.sqrt(h)])
        for s in v:
            x = xb + (xe - xb) * s
            y = yb + (ye - yb) * s
            # a margem encosta no globo e sobe suave até a pele do rosto
            h = np.maximum(RG**2 - (x - GLOBO[0]) ** 2 - (y - GLOBO[1]) ** 2, 0)
            colada = GLOBO[2] + np.sqrt(h) + 1.75 - 0.5 * max(0, 1 - s / 0.1) ** 2
            k = S(0.0, 0.86, s)
            z = colada * (1 - k) + np.maximum(prof(x, y), colada - 0.4) * k
            q = np.c_[x, y, z]
            # fora do globo a peça corre rente à pele, um fio acima dela, e mergulha na borda
            q = q + grad(q) * ((0.5 * S(0.45, 0.8, s) * S(1.0, 0.90, s) - 0.45 * S(0.92, 1, s)))
            P.append(q)
        q = np.array(P)
        return q.reshape(-1, 3)

    b = forma("repouso")
    f = faixas(NV + 6, NT_, False, not cima)
    al = {e: forma(e) for e in ("sorriso", "susto", "esforco", "piscar")}
    if lado < 0:
        esp = np.array([-1, 1, 1])
        b, f, al = b * esp, f[:, ::-1], {k: a * esp for k, a in al.items()}
    return b, f, al


# ------------------------------------------------------------------- olhos
def olhos(lado):
    """globo, íris, pupila e brilho. A íris fica um pouco para dentro, olhando a câmera"""
    c = GLOBO * [lado, 1, 1]
    a = np.arange(64) * 2 * np.pi / 64
    alvo = np.array([39.3 * lado, 2.0, 0.0])
    dx = (alvo[0] - c[0]) / RG
    eixo = unit(np.array([[dx, 0.0, np.sqrt(1 - dx * dx)]]))[0]
    ex = unit(np.cross([0, 1.0, 0], eixo)[None])[0]
    ey = np.cross(eixo, ex)

    def calota(th, r):
        return c + r * (np.cos(th)[:, None, None] * eixo + np.sin(th)[:, None, None] * (np.cos(a)[:, None] * ex + np.sin(a)[:, None] * ey))

    th = np.linspace(0.001, np.pi * 0.62, 40)
    g = calota(th, RG).reshape(-1, 3)
    fg = faixas(40, 64, True, True)
    ri = np.arcsin(11.75 / RG)
    ti = np.linspace(0.001, ri, 22)
    i = calota(ti, RG + 0.28).reshape(-1, 3)
    fi = faixas(22, 64, True, True)
    tp = np.linspace(0.001, np.arcsin(5.5 / RG), 8)
    pu = calota(tp, RG + 0.46).reshape(-1, 3)
    b0 = c + (RG + 0.75) * unit((eixo + 0.105 * ex * 1 + 0.215 * ey)[None])[0]
    nb = unit((b0 - c)[None])[0]
    bx = unit(np.cross([0, 1.0, 0], nb)[None])[0]
    by = np.cross(nb, bx)
    rb = np.linspace(0.02, 1.7, 5)
    br = (b0 + rb[:, None, None] * (np.cos(a)[:, None] * bx + np.sin(a)[:, None] * by * 0.96)).reshape(-1, 3)
    r = {}
    for nome, q, f in (("Globo", g, fg), ("Íris castanha", i, fi), ("Pupila", pu, faixas(8, 64, True, True)), ("Brilho", br, faixas(5, 64, True, True))):
        # na piscada o olho recua um pouco: a pálpebra passa sem encostar
        r[nome] = (q, f, {"piscar": q - np.array([0, 0, 3.6])}, np.repeat({"Globo": th, "Íris castanha": ti / ri}.get(nome, np.zeros(1)), 64) if nome in ("Globo", "Íris castanha") else None, np.tile(a, len(q) // 64))
    return r


# ------------------------------------------------------------------ orelha
BETA = np.radians(22)


def orelha(lado):
    # contorno lido no perfil da ficha, em volta do centro da orelha
    pts = np.array([(1301, 190), (1298, 168), (1291, 149.5), (1280, 145.3), (1268, 144.2), (1257, 148.2), (1249.5, 157), (1247, 169), (1248.7, 182), (1254, 194.5),
                    (1262, 204), (1274, 212), (1287, 217), (1297, 215.3), (1303, 208), (1303.5, 200)], float)
    c0 = np.array([1275.5, 181.0])
    d = (pts - c0) * [1, -1]
    ang = np.unwrap(np.arctan2(d[:, 1], d[:, 0]))
    rr = np.hypot(*d.T)
    o = np.argsort(ang)
    ang, rr = ang[o], rr[o]
    spl = CubicSpline(np.r_[ang, ang[0] + 2 * np.pi], np.r_[rr, rr[0]], bc_type="periodic")
    nt = 128
    t = np.arange(nt) * 2 * np.pi / nt
    R = spl(ang[0] + np.mod(t - ang[0], 2 * np.pi))
    # da base de trás, pela borda, até o centro da frente
    ro_b = np.linspace(0.0005, 0.93, 20)
    curva = np.linspace(-np.pi / 2, np.pi / 2, 15)
    ro_f = np.linspace(0.90, 0.0005, 44)
    P = []

    def relevo(x, y):
        """altura da frente da orelha, zero no topo da borda. x, y em coluna e linha da ficha"""
        q = np.hypot(x - c0[0], y - c0[1])
        th = np.arctan2(-(y - c0[1]), x - c0[0])
        rel = q / spl(ang[0] + np.mod(th - ang[0], 2 * np.pi))
        # canal entre a borda e a dobra interna: vai da frente alta até embaixo
        vale = S(0.83, 0.66, rel) * S(207, 196, y)
        h = -5.0 * vale
        # dobra interna (antélice) em arco suave
        arc = np.hypot((x - 1281) / 1.0, (y - 181) / 1.18)
        h += 3.9 * G(arc - 18.2, 5.0) * S(1292, 1276, x + 0.35 * (y - 181)) * S(160, 171, y)
        # concha: cavidade em forma de rim
        k = np.hypot((x - 1284.5 - 0.10 * (y - 183)) / 11.6, (y - 183) / 14.2)
        h -= 6.2 * S(1.10, 0.42, k)
        # fossa de cima, atrás da raiz da hélice
        h -= 2.6 * np.exp(-(((x - 1281) / 8) ** 2) - ((y - 161.5) / 4.6) ** 2)
        # trago e lóbulo
        h += 8.5 * np.exp(-(((x - 1296.5) / 5.0) ** 2) - ((y - 181.5) / 7.5) ** 2)
        h += 2.0 * np.exp(-(((x - 1288) / 10) ** 2) - ((y - 207) / 7) ** 2)
        return np.maximum(h, -10.5 + 0.12 * (h + 10.5))

    esp = 5.3  # meia espessura da borda
    for r in ro_b:
        x, y = c0[0] + r * R * np.cos(t), c0[1] - r * R * np.sin(t)
        P.append(np.c_[x, y, -2 * esp - 4.5 * (1 - r**2) + 0 * x])
    for u in curva:
        r = 0.90 + 0.10 * np.cos(u)
        x, y = c0[0] + r * R * np.cos(t), c0[1] - r * R * np.sin(t)
        P.append(np.c_[x, y, -esp + esp * np.sin(u) + (0 if u < 0 else 1) * relevo(x, y) * np.sin(max(u, 0)) ** 2])
    for r in ro_f[1:]:
        x, y = c0[0] + r * R * np.cos(t), c0[1] - r * R * np.sin(t)
        P.append(np.c_[x, y, relevo(x, y)])
    q = np.array(P)
    ni = len(P)
    # alisar ao longo dos meridianos
    for _ in range(3):
        q[1:-1] = 0.25 * q[:-2] + 0.5 * q[1:-1] + 0.25 * q[2:]
    q = q.reshape(-1, 3)
    pz = (1303 - q[:, 0]) * 0.92 / np.cos(BETA)
    w = np.array([np.cos(BETA), np.sin(BETA)])
    X0, Z0 = 104.8, 1309.5 - 1336.0
    # o lóbulo encosta na bochecha, a borda de cima abre
    y = 150 - (q[:, 1] - 181) * 1.03 - 183.5
    abre = 1.0 - 0.10 * S(-30, -66, y)
    h = q[:, 2]
    X = X0 - 2.2 * S(-35, -66, y) + pz * np.sin(BETA) * abre + h * w[0]
    Z = Z0 - pz * np.cos(BETA) + h * w[1]
    # a borda da frente e o lóbulo entram na cabeça: a orelha nasce da pele, sem beirada solta
    X = X - (13.5 + 4.5 * S(-32, -52, y)) * (1 - 0.72 * S(-50, -63, y)) * S(14, -1, pz)
    v = np.c_[X * lado, y, Z]
    f = faixas(ni, nt, True, lado > 0)
    return v, f, {}, np.c_[q, np.repeat(np.arange(ni), nt)]


# ------------------------------------------------------------ sobrancelhas
# lida na ficha de frente, meia direita da imagem: (x, topo, base)
SOBR = np.array([(20.0, 109.6, 118.9), (25, 107.2, 117.6), (32, 104.6, 115.2), (40, 102.0, 112.6), (48, 100.2, 110.2), (54.5, 99.6, 109.2), (60, 101.2, 109.6), (65, 105.0, 112.2), (70, 111.8, 116.8), (75, 121.2, 121.6)])


def sobrancelha(lado):
    nx, ny = 250, 29
    s = np.linspace(0, 1, nx)
    x = SOBR[0, 0] + (SOBR[-1, 0] - SOBR[0, 0]) * s
    top, bas = [PchipInterpolator(SOBR[:, 0], SOBR[:, k])(x) for k in (1, 2)]
    z = prof(x, 150 - (top + bas) / 2)
    top, bas = 150 - top + z * inclina * 1.0, 150 - bas + z * inclina * 1.0
    rng = np.random.default_rng(3)
    # pontas de fio irregulares nas duas margens
    ru = np.convolve(rng.normal(size=nx + 8), np.ones(3) / 3, "same")[4:-4]
    meio_ = (top + bas) / 2
    top, bas = [meio_ + (q - meio_) * (0.45 + 0.55 * np.sqrt(S(-0.03, 0.09, s))) for q in (top, bas)]
    top = top + 0.26 * ru * S(1, 0.9, s)
    bas = bas + 0.16 * ru[::-1]
    g_ = np.exp(-0.5 * (np.arange(-7, 8) / 2.3) ** 2)
    fio = np.convolve(rng.normal(size=nx * 3), g_ / np.sqrt((g_**2).sum()) * 0.62, "same")
    # o fio nasce quase em pé junto ao nariz e deita até seguir o arco na cauda
    deita = 16 + 62 * S(0.0, 0.55, s)

    def forma(e):
        dy = {"repouso": 0 * s, "sorriso": 1.6 + 0 * s, "susto": 9.0 - 2.0 * s, "esforco": -8.2 * (1 - s) ** 1.2 + 1.4 * s}[e]
        ddx = {"esforco": -3.2 * (1 - s), "susto": 0.6 * s}.get(e, 0 * s)
        P = []
        for j in range(ny):
            v = j / (ny - 1)
            y = bas + (top - bas) * v + dy
            # fios inclinados: quase em pé no começo, deitados na cauda
            fase = np.interp(np.arange(nx) - v * deita, np.arange(nx * 3) - nx, fio)
            alto = 1.9 * np.sin(np.pi * np.clip(v, 0.02, 0.98)) ** 0.6 * (S(-0.01, 0.12, s) * S(1.0, 0.78, s)) ** 0.7
            # o começo é inclinado: embaixo ele chega mais perto do nariz
            dx = ddx + 5.2 * v * S(0.20, 0.0, s)
            P.append(np.c_[x + dx, y, prof(x + dx, y) - 0.7 - 1.4 * (1 - S(0, 0.05, s) * S(1.0, 0.94, s)) + alto + 0.55 * fase * np.sin(np.pi * v)])
        return np.array(P).reshape(-1, 3)

    b = forma("repouso")
    f = faixas(ny, nx)
    al = {e: forma(e) for e in ("sorriso", "susto", "esforco")}
    # cor dos fios
    tom = np.array([np.interp(np.arange(nx) - j / (ny - 1) * deita, np.arange(nx * 3) - nx, np.roll(fio, 7)) for j in range(ny)]).ravel()
    if lado < 0:
        e_ = np.array([-1, 1, 1])
        b, f, al = b * e_, f[:, ::-1], {k: a * e_ for k, a in al.items()}
    return b, f, al, np.c_[np.tile(s, ny), np.repeat(np.linspace(0, 1, ny), nx), tom]


# ------------------------------------------------------------------ dentes
def dentes(fila):
    """fila 1: de cima. fila -1: de baixo. Peça curva única, com os vãos marcados"""
    nx, ny = 133, 12
    u = np.linspace(-1, 1, nx)
    v = np.linspace(0, 1, ny)
    # largura de cada dente, incisivos maiores
    lim = np.array([0, 0.235, 0.43, 0.60, 0.755, 0.885, 1.0]) if fila > 0 else np.array([0, 0.165, 0.335, 0.51, 0.68, 0.84, 1.0])
    a = np.abs(u)
    k = np.clip(np.searchsorted(lim, a, "right") - 1, 0, 5)
    fr = (a - lim[k]) / (lim[k + 1] - lim[k])
    vao = np.exp(-((np.minimum(fr, 1 - fr) * (lim[k + 1] - lim[k]) / 0.022) ** 2))

    def forma(e):
        # posição da boca em cada expressão
        cfg = {
            "repouso": (40, 0, None), "sorriso": (50.0, 1, None), "susto": (28, 1, None), "esforco": (41.5, 1, None), "fala": (35, 1, None),
        }[e]
        x = cfg[0] * u
        if e == "repouso":
            meio = boca_y(x)
            y0, y1 = (meio + 12, meio + 1.5) if fila > 0 else (meio - 12, meio - 1.5)
        else:
            dx, dyc, _ = expressao(e, np.clip(u * 0.97, -1, 1), np.ones_like(u, bool), 0)
            _, dyb, jw = expressao(e, np.clip(u * 0.97, -1, 1), np.zeros_like(u, bool), 0)
            b0 = boca_y(CANTO * np.clip(u * 0.97, -1, 1))
            c, b = b0 + dyc, b0 + dyb
            if e == "sorriso":
                corte = c + (b - c) * 0.80
                y0, y1 = (c + 5, corte) if fila > 0 else (b - 6, corte - 0.5)
            elif e == "esforco":
                corte = c + (b - c) * 0.54
                y0, y1 = (c + 5, corte + 0.25) if fila > 0 else (b - 5, corte - 0.25)
            elif e == "susto":
                y0, y1 = (c + 6, c - 2.6 * np.sqrt(np.maximum(0, 1 - a**2))) if fila > 0 else (b - 8, b - 1.5)
            else:
                y0, y1 = (c + 5, c - 5.2 * np.sqrt(np.maximum(0, 1 - a**2))) if fila > 0 else (b - 7, b + 2.0 * np.sqrt(np.maximum(0, 1 - a**2)))
        zl = prof(x, np.clip((y0 + y1) / 2, -84, -50), False, False)
        base = zl.copy()
        # arcada: curva suave, sem copiar o relevo do lábio
        from scipy.ndimage import gaussian_filter1d

        base = gaussian_filter1d(base, 7, mode="nearest") - (6.3 if fila > 0 else 7.6) - 2.5 * S(0.72, 1.0, np.abs(u))
        P = []
        for q in v:
            borda = 0.9 * vao * S(0.78, 1, q) * (1 if fila > 0 else 1)
            y = y0 + (y1 - y0) * q + (borda if fila > 0 else -borda)
            z = base - 1.15 * vao - 1.9 * S(0.84, 1.0, q) ** 2 + 0.8 * np.sin(np.pi * np.clip(fr, 0, 1)) * (1 - 0.4 * q)
            P.append(np.c_[x, y, z])
        for dz in (4.0, 7.0):
            P.append(np.c_[x, y1 + (0.6 if fila > 0 else -0.6), base - dz])
        return np.array(P).reshape(-1, 3)

    b = forma("repouso")
    f = faixas(ny + 2, nx, False, fila > 0)
    return b, f, {e: forma(e) for e in ("sorriso", "susto", "esforco", "fala")}, np.c_[np.tile(vao, ny + 2), np.repeat(np.r_[v, 1.3, 1.6], nx), np.tile(u, ny + 2)]


# ------------------------------------------------------------------- língua
def lingua():
    """dorso arredondado com sulco no meio. Em repouso fica recolhida atrás dos dentes"""
    nx, ny = 41, 30
    u = np.linspace(-1, 1, nx)
    v = np.linspace(0, 1, ny)
    # meia largura, altura do dorso, ponta e raiz em cada estado
    cfg = {"repouso": (20, -74.0, 84, 60), "sorriso": (22, -76.0, 84, 60), "susto": (17.5, -83.5, 92, 60), "esforco": (20, -76.0, 82, 60), "fala": (21, -79.5, 93, 60)}

    def forma(e):
        larg, y0, za, zb = cfg[e]
        P = []
        for q in v:
            # da ponta de baixo, pela frente, até a raiz. A ponta é fina e redonda, o dorso sobe devagar
            zz = za - 8 + 8 * np.sin(min(q * np.pi / 0.36, np.pi / 2)) - (za - zb) * S(0.14, 1.05, q)
            w = larg * (0.70 + 0.30 * S(0, 0.35, q))
            arco = np.sqrt(np.maximum(0, 1 - np.abs(u) ** 2.6))
            y = y0 - 9 + (4.0 * S(0, 0.24, q) + 5.5 * S(0.10, 0.75, q)) * arco - 1.1 * np.exp(-((u / 0.24) ** 2)) * S(0.15, 0.45, q) + 4.0 * S(0.45, 1, q)
            P.append(np.c_[w * u, y, zz - 9.0 * u**2 * S(0.6, 0.1, q)])
        return np.array(P).reshape(-1, 3)

    b = forma("repouso")
    f = faixas(ny, nx)
    n = normais(b, f)
    if np.median(n[:, 1]) < 0:
        f = f[:, ::-1]
    return b, f, {e: forma(e) for e in ("sorriso", "susto", "esforco", "fala")}, np.c_[np.tile(u, ny), np.repeat(v, nx)]


# ------------------------------------------------------------------ óculos
def fechar(pts, n=400):
    p = np.array(pts, float)
    t = np.r_[0, np.cumsum(np.hypot(*np.diff(np.r_[p, p[:1]], axis=0).T))]
    c = CubicSpline(t, np.r_[p, p[:1]], bc_type="periodic")
    return c(np.linspace(0, t[-1], n, endpoint=False))


def sd_poligono(P, poly):
    from matplotlib.path import Path

    a, b = poly, np.roll(poly, -1, 0)
    d = np.full(len(P), 1e9)
    for i in range(len(a)):
        e = b[i] - a[i]
        w = P - a[i]
        t = np.clip((w @ e) / (e @ e), 0, 1)
        d = np.minimum(d, ((w - t[:, None] * e) ** 2).sum(1))
    d = np.sqrt(d)
    return np.where(Path(poly).contains_points(P), -d, d)


# meia armação, x a partir do centro do rosto e linha da ficha de frente
LENTE = [(17.2, 151.3), (18.2, 145), (21.4, 138.7), (27.7, 134), (38.2, 131.6), (50.8, 131.1), (65.6, 132.5), (74, 134.7), (78.7, 138.9), (80.6, 146), (80.3, 157.6), (78, 170), (71.6, 177.7), (61.4, 180.8), (48.7, 182), (38.2, 180.2), (27.9, 176), (20.6, 166.8), (18.2, 158)]
# de cima da ponte, pela direita, até embaixo da ponte. 1: quina viva
FORA = [(0, 134.3, 0), (8, 134.3, 0), (12.2, 134.5, 1), (20.3, 129.8, 0), (28, 126.4, 0), (38, 124.4, 0), (49, 123.5, 0), (60, 123.4, 0), (75, 124.3, 0), (90.5, 126.2, 0), (96.3, 127.4, 1), (96.5, 135, 0), (96.3, 143.6, 1), (90.6, 145.6, 0), (88.2, 149.6, 0), (86.1, 157.6, 0), (84.4, 168.4, 0), (80.5, 177.5, 0), (72.8, 184.1, 0), (62.4, 187), (50.8, 188.3), (39.3, 187), (28, 183.3), (19.2, 175.5), (12.9, 165.8), (9, 156), (7.7, 151), (4.6, 147.6), (0, 146.6)]


def curva_frente(x):
    """profundidade do meio da armação: a frente abraça o rosto"""
    return 110.0 - 0.0031 * np.abs(x) ** 2.0


def armacao():
    from skimage.measure import marching_cubes

    lente = fechar(LENTE)
    # cada trecho entre quinas é uma curva só, sem ondular
    pts = np.array([q[:2] for q in FORA], float)
    viva = [0] + [i for i, q in enumerate(FORA) if len(q) > 2 and q[2]] + [len(FORA) - 1]
    fora = []
    from scipy.interpolate import splev, splprep

    for a, b in zip(viva[:-1], viva[1:]):
        q = pts[a : b + 1]
        pf = np.r_[100, np.ones(len(q) - 2), 100]
        tck, _ = splprep(q.T, w=pf, k=min(3, len(q) - 1), s=0.10 * len(q))
        n = max(8, int(np.hypot(*np.diff(q, axis=0).T).sum() / 0.8))
        fora.append(np.array(splev(np.linspace(0, 1, n), tck)).T[:-1])
    fora = np.r_[np.concatenate(fora), pts[-1:]]
    fora[[0, -1], 0] = 0
    poly = np.r_[fora, (fora[1:-1] * [-1, 1])[::-1]]
    h = 0.62
    xs, ys, zs = np.arange(0, 102, h), np.arange(118, 194, h), np.arange(-6.4, 6.5, h)
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    P = np.c_[X.ravel(), Y.ravel()]
    d2 = np.maximum(sd_poligono(P, poly), -sd_poligono(P, lente)).reshape(X.shape)
    # cantos vivos da união são arredondados no extrude com chanfro
    r = 1.7
    esp = 3.55
    vol = np.zeros((*X.shape, len(zs)))
    for k, z in enumerate(zs):
        q = np.stack([d2 + r, np.full_like(d2, abs(z) - esp + r)], -1)
        vol[..., k] = np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r
    v, f, _, _ = marching_cubes(np.concatenate([vol[:0:-1], vol]), 0)
    import fast_simplification

    v, f = fast_simplification.simplify(v.astype(np.float32), f.astype(np.int32), target_count=26000, agg=4)
    v, f = v.astype(float), np.asarray(f).astype(int)
    e = np.r_[f[:, :2], f[:, 1:], f[:, [2, 0]]]
    for peso in (0.5, -0.52) * 11:  # alisa sem encolher
        m, c = np.zeros_like(v), np.bincount(e[:, 0], minlength=len(v))[:, None]
        np.add.at(m, e[:, 0], v[e[:, 1]])
        v = v + peso * (m / np.maximum(c, 1) - v)
    v = v * h + [-(len(xs) - 1) * h, 118, -6.4]
    return v, f


INCL = 0.042


def dobrar_frente(v):
    """leva a armação plana para a curva do rosto"""
    x, y, n = v.T
    # a parte de baixo inclina para o rosto
    zc = curva_frente(x) - INCL * (y - 136)
    dz = -0.0060 * x
    nn = np.sqrt(1 + dz**2)
    X = x - n * dz / nn * 1.0
    Z = zc + n / nn
    Y = 150 - y + zc * inclina
    return np.c_[X, Y, Z]


def tubo(c, ax, ay, rx, ry, n=28, quad=3.2):
    """seção em superelipse ao longo de um caminho"""
    t = np.arange(n) * 2 * np.pi / n
    co, si = np.cos(t), np.sin(t)
    k = (np.abs(co) ** quad + np.abs(si) ** quad) ** (-1 / quad)
    P = c[:, None] + ax[:, None] * (rx[:, None] * co * k)[..., None] + ay[:, None] * (ry[:, None] * si * k)[..., None]
    m = len(c)
    f = faixas(m, n, True)
    a, b = m * n, m * n + 1
    i = np.arange(n)
    j = (i + 1) % n
    return np.r_[P.reshape(-1, 3), c[:1], c[-1:]], np.r_[f, np.c_[np.full(n, a), j, i], np.c_[np.full(n, b), (m - 1) * n + i, (m - 1) * n + j]]


def haste(lado):
    # (z, x, linha do meio, meia altura, meia espessura) do canto da frente até atrás da orelha
    k = np.array([(84.0, 90.6, 130.2, 7.0, 3.4), (77, 93.0, 130.4, 7.3, 3.5), (69, 96.2, 130.8, 7.6, 3.8), (60, 98.8, 131.5, 7.8, 4.0), (48, 101.4, 132.6, 7.9, 4.1), (30, 103.5, 134.5, 8.2, 4.1), (8, 105.0, 137.2, 8.5, 4.1), (-10, 105.7, 139.6, 8.5, 4.1),
                  (-20, 106.1, 140.3, 7.7, 4.1), (-35, 106.7, 141.3, 5.7, 4.0), (-50, 107.3, 142.4, 3.6, 3.8), (-60, 107.5, 145.0, 2.6, 3.5), (-68, 107.0, 149.8, 2.3, 3.3), (-74, 105.8, 155.4, 2.2, 3.1), (-78, 104.4, 160.6, 1.9, 2.7), (-79.6, 103.8, 163.0, 0.8, 1.2)])
    t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(k[:, :3], axis=0), axis=1))]
    u = np.linspace(0, t[-1], 90)
    z, x, y, a, e = PchipInterpolator(t, k)(u).T
    c = np.c_[x, 150 - y, z]
    tg = unit(np.gradient(c, axis=0))
    lat = np.tile([1.0, 0, 0], (len(c), 1))
    up = unit(np.cross(tg, lat))
    lat = unit(np.cross(up, tg))
    v, f = tubo(c, lat, up, e, a, quad=3.6)
    if lado < 0:
        v, f = v * [-1, 1, 1], f[:, ::-1]
    return v, f


def disco(c, n, r, alto):
    n = unit(np.array(n, float)[None])[0]
    ex = unit(np.cross([0, 1.0, 0], n)[None])[0]
    ey = np.cross(n, ex)
    a = np.arange(24) * 2 * np.pi / 24
    P = []
    for q in np.linspace(0, np.pi / 2, 6):
        P.append(np.array(c) + n * alto * np.sin(q) + max(np.cos(q), 0.001) * r * (np.cos(a)[:, None] * ex + np.sin(a)[:, None] * ey))
    return np.concatenate(P), faixas(6, 24, True)
