"""Cabeça animável da Fight Zero. Trabalha em coordenadas locais da cabeça."""

import os
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "zero"))
import acabamento
import gerar as z
from gerar import G, smooth

raio = 7.46
formas = {
    "repouso": (30.32, -47.7, 6.27, 0.49, 0.18),
    "sorriso": (34.7, -47.51, 14.67, 10.61, 0.87),
    "susto": (20.96, -48.21, 1.21, 8.64, 0.09),
    "esforco": (29.91, -46.61, -4.71, 7.02, 0.12),
    "fala": (22.97, -47.31, 6.34, 13.3, 0.22),
    "piscar": (30.32, -47.7, 6.27, 0.49, 0.18),
}
expressao = "repouso"


def centro(side):
    return np.array([25.26 * side, -4.51, 58.23])


def olhar(side):
    return (-side * 1.41, -1.74)


def palpebra(t, side, sign):
    a = np.maximum(0, 1 - (t / 0.69) ** 2)
    h = {
        "sorriso": (6.61, -3.62),
        "esforco": (5.21, -4.56),
        "susto": (11.52, -8.13),
        "piscar": (-2.81, -2.65),
    }.get(expressao, (9.04, -7.54))
    return -1 + side * 0.58 * t + h[sign < 0] * a**0.47


def sobrancelha(t, side):
    inicio, altura, declive = {
        "sorriso": (10, 5.5, 8),
        "susto": (28, 7, -7),
        "esforco": (8.38, 4.19, 14.67),
    }.get(expressao, (19.09, 7.39, -1.11))
    return 11.6 + 35 * t, inicio + altura * np.sin(t * np.pi) ** 0.84 + declive * t


def pavilhao(side):
    # O lóbulo se une à mandíbula antes de se voltar para o pescoço.
    t, r = np.meshgrid(np.linspace(0, 2 * np.pi, 120, endpoint=False), np.linspace(0.0001, 1, 61))
    u, v = r * np.cos(t), r * np.sin(t)
    # Coordenadas no plano do perfil. A hélice inclina-se para trás no
    # topo e a metade inferior avança junto à mandíbula.
    w = -34.02 + 21.09 * u - 6.64 * v + 1.82 * G(v + 0.93, 0.31)
    y = -23.52 + 25.62 * v - 1.43 * u
    helice = G(r - 0.836, 0.158) * smooth(-0.94, -0.38, v) * smooth(0.92, 0.38, u)
    lobulo = G(v + 0.731, 0.39) * G(u + 0.11, 0.68)
    # O sulco da concha termina acima do lóbulo. A crista estende-se
    # da parte superior do trago à face interna da hélice.
    arco = u + 0.053 - 1.62 * (v + 0.25) ** 2
    concha = G(arco - 0.231, 0.368) * G(v + 0.108, 0.277)
    crista = G(arco + 0.08, 0.223) * G(v + 0.01, 0.38)
    trago = G(u - 0.623, 0.202) * G(v + 0.126, 0.201)
    x = 70.18 - 7.48 * u + 5.24 * v + 6.58 * helice - 5.7 * r**8
    x += 3.98 * crista - 5.7 * concha + 7.92 * trago + 5.3 * lobulo
    # Contorno arredondado abaixo do antítrago, junto ao rosto.
    f = smooth(-0.22, -0.74, v)
    x += f * (65.08 - 3.28 * u + 5.36 * G(r - 0.69, 0.41) - 5.43 * r**9 - x)
    w -= 3.32 * trago
    x -= 1.48 * G(v + 0.12, 0.41) * G(u + 0.8, 0.34)
    lobo = G(v + 0.675, 0.332) * G(u - 0.25, 0.59)
    x += 1.97 * lobo
    # Volume posterior da hélice e transição para a mandíbula.
    x += 2.25 * G(v + 0.354, 0.338) * G(u + 0.747, 0.317)
    w -= 2.38 * G(v + 0.241, 0.362) * G(u + 0.764, 0.36)
    y -= 1.49 * G(v + 0.428, 0.346) * G(u + 0.57, 0.359)
    # A margem anterior dobra para dentro logo abaixo do trago.
    raiz_trago = G(v + 0.12, 0.413) * smooth(0.49, 0.93, u)
    x -= 5.28 * raiz_trago
    w -= 1.7 * G(v + 0.152, 0.297) * G(u - 0.88, 0.242)
    w -= 2.01 * G(v + 0.25, 0.178) * G(u - 0.445, 0.262)
    # A base projeta-se além da raiz, seguindo um arco contínuo.
    w += 3.78 * G(v + 0.654, 0.349) * G(u - 0.405, 0.504)
    w -= 1.27 * G(v + 0.67, 0.31) * G(u + 0.154, 0.359)
    y -= 2.29 * G(v + 0.864, 0.351) * G(u - 0.135, 0.406)
    y += 1.36 * G(v + 0.533, 0.28) * G(u - 0.756, 0.31)
    x += 2.3 * G(v + 0.592, 0.31) * G(u - 0.257, 0.31)
    x += 0.75 * G(v + 0.59, 0.237) * G(u + 0.11, 0.35)
    x += 0.82 * G(v + 0.429, 0.34) * G(u + 0.71, 0.28)
    x -= 1.38 * G(v + 0.69, 0.31) * G(u + 0.45, 0.4)
    y += 0.62 * G(v + 0.751, 0.28) * G(u + 0.38, 0.249)
    # Retorno arredondado por trás da borda, até entrar na têmpora.
    pts = np.stack((side * x, y, w), -1)
    raiz = np.array([side * 38, -22, -30])
    ang = np.linspace(0, np.pi / 2, 21)[1:, None, None]
    costas = raiz + (pts[-1] - raiz) * np.cos(ang)
    costas[:, :, 0] = raiz[0] + (pts[-1, :, 0] - raiz[0]) * (1 - np.sin(ang[:, :, 0]))
    # Convexidade posterior da hélice. O retorno desce até a raiz do lóbulo.
    costas[:, :, 2] -= 2.46 * np.sin(2 * ang[:, :, 0]) * smooth(-22, -51, pts[-1, :, 2])
    cor = np.array(z.rgba("ed9979")[:3])
    col = np.broadcast_to(cor, pts.shape).copy()
    sulco = G(r - 0.625, 0.123) * smooth(-0.44, 0.4, v) * smooth(0.74, 0.31, u)
    col *= 1 - (0.51 * concha + 0.47 * sulco)[..., None] * [0.82, 1.14, 1.11]
    col += (0.87 * helice + trago + lobulo)[..., None] * [0.11, 0.051, 0.026]
    # Rebaixo em meia-lua e sombra de contato do trago.
    meia_lua = G(v - 0.069 - 0.46 * (u - 0.29), 0.1) * G(u - 0.24, 0.29)
    fossa = G(v + 0.311, 0.09) * G(u - 0.31, 0.203)
    sombra = 0.561 * meia_lua + 0.44 * fossa + 0.38 * G(u - 0.51, 0.147) * G(v + 0.13, 0.206)
    col *= 1 - sombra[..., None] * [0.94, 1.12, 1.06]
    col *= 1 - (G(r - 0.634, 0.102) * smooth(-0.36, 0.46, v))[..., None] * [0.23, 0.48, 0.44]
    col += crista[..., None] * [0.105, 0.024, 0.009]
    col += lobo[..., None] * [0.16, 0.066, 0.038]
    col *= 1 - (G(v + 0.62, 0.29) * G(u - 0.78, 0.17))[..., None] * [0.16, 0.213, 0.194]
    col *= 1 - (G(u - 0.816, 0.165) * G(v + 0.42, 0.47))[..., None] * [0.3, 0.45, 0.43]
    col += (G(v - 0.26, 0.24) * G(u + 0.13, 0.31))[..., None] * [0.14, 0.057, 0.041]
    col *= 1 - (G(v + 0.194, 0.219) * G(u - 0.236, 0.208))[..., None] * [0.19, 0.245, 0.234]
    col *= 1 - (G(v + 0.914, 0.145) * G(u - 0.27, 0.4))[..., None] * [0.13, 0.22, 0.19]
    col += (G(v + 0.456, 0.118) * G(u - 0.28, 0.365))[..., None] * [0.073, 0.036, 0.02]
    col += (G(v + 0.665, 0.213) * G(u - 0.406, 0.29))[..., None] * [0.15, 0.067, 0.036]
    malha = np.concatenate((pts, costas))
    # Relaxar a borda sem suavizar a dobra superior.
    faixa = smooth(-0.25, -0.65, v[-1]) * 0.15 + 0.036
    for _ in range(56):
        malha[1:-1] += faixa[None, :, None] * (
            malha[2:]
            + malha[:-2]
            + np.roll(malha[1:-1], 1, 1)
            + np.roll(malha[1:-1], -1, 1)
            - 4 * malha[1:-1]
        )
    z.grid(
        "Orelha" + str(side),
        malha,
        "Pele",
        True,
        col=np.concatenate((col, col[-1:] * (1 - 0.29 * np.sin(ang)))),
        flip=side < 0,
    )


def ajustar(name, pts, col, material):
    pts, col = modelar_peca(name, pts, col, material)
    x, y, w = pts.transpose(2, 0, 1)
    if not name.startswith(("Orelha", "Pescoco")):
        acabamento.perfil(name, x, y, w, col)
    return pts, col


def modelar_peca(name, pts, col, material):
    x, y, w = pts.transpose(2, 0, 1)
    if name.startswith("Dentes"):
        topo = name == "Dentes1"
        if expressao in ("sorriso", "esforco"):
            y += (-7.06 if topo else 8.94) + (0.0041 if expressao == "sorriso" else -0.0114) * x * x
            w += 19.75
        elif expressao == "fala":
            y += -3.6 if topo else 5.1
            w += 18.24
        if expressao == "esforco":
            y += 1.01
            w -= 0.49
        return pts, col
    if name.startswith("Orelha") or material in ("Armação", "Aço"):
        return pts, col
    else:
        # Largura da calota e apoio da mandíbula.
        a = np.abs(x)
        x *= 1 + (
            0.078 * G(y - 22, 55)
            + 0.073 * G(y + 34, 28)
            + 0.081 * G(y + 66, 15)
            + 0.137 * G(y + 76, 8)
        ) * smooth(20, 48, a)
        x += np.sign(x) * (
            0.78 * G(y + 47, 14) * smooth(26, 54, a) + 1.91 * G(y - 58, 17) * smooth(10, 48, a)
        )
        y -= 0.29 * G(y + 82, 13) * G(x, 21)
        y -= 1.38 * G(y + 70, 16) * G(a - 30, 17)
        w -= 3.92 * smooth(54, -69, w) * smooth(-68, -14, y)
        w += smooth(15, 61, w) * (9.6 * G(y + 69, 20) + 8.31 * G(y + 46, 16) + 3.12 * G(y + 39, 6))
        # Ponta nasal e contato com a boca.
        w += 1.1 * G(y + 26, 8) * smooth(67, 86, w)
        w -= 1.52 * G(y + 33, 2.96) * G(x, 13) * smooth(62, 78, w)
        w -= 4.32 * G(y - 6, 15) * G(x, 18) * smooth(56, 77, w)
        w += 1.27 * G(y + 68, 13) * G(x, 18) * smooth(42, 70, w)
        w -= 1.45 * G(y + 56, 7) * G(x, 22) * smooth(45, 75, w)
        w -= 2.52 * G(y + 38, 6) * G(x, 16) * smooth(51, 74, w)
        w += 2.71 * G(y + 31, 9) * G(a - 43, 16) * smooth(19, 52, w)
        w += 1.33 * G(y + 31, 8) * G(a - 50, 15) * smooth(12, 39, w)
        w -= 2.54 * G(y + 20, 11) * G(a - 41, 17) * smooth(13, 58, w)
        w += 3.9 * G(y + 47, 15) * G(a - 38, 18) * smooth(12, 47, w)
        w += 6 * G(y + 77, 12) * G(w - 60, 24)
        w -= 0.61 * G(y + 75, 15) * smooth(55, 78, w)
        w -= 1.94 * G(y + 45, 8) * smooth(52, 77, w)
        w += 2.33 * G(y - 2, 18) * G(a - 26, 16) * smooth(42, 70, w)
        if name == "Rosto":
            y -= 4.47 * G(w - 32, 39) * G(y + 66, 22) * G(x, 35)
            y += 1.22 * G(y + 85, 11) * G(w - 45, 24)
            y -= 1.36 * G(y + 87, 8) * G(x, 17)
            for _ in range(12):
                for dim in (y, w, x):
                    dim += (
                        0.152 * smooth(-51, -77, y)
                        + 0.097 * G(y + 31, 17) * G(a - 45, 19) * smooth(22, 42, w)
                    ) * (np.roll(dim, 1, 1) + np.roll(dim, -1, 1) - 2 * dim)
                for dim in (y, w):
                    dim[1:62] += (
                        0.23 * smooth(-49, -70, y[1:62]) * (dim[:61] + dim[2:63] - 2 * dim[1:62])
                    )
            # Ombros da ponta do nariz e sulco das asas.
            w += smooth(56, 78, w) * (
                1.94 * G(x, 9.78) * G(y + 23, 9.4)
                - 0.52 * G(y + 16, 6) * G(x, 10)
                - 2.19 * G(a - 15.9, 2.53) * G(y + 25, 4.42)
                + 1.65 * G(a - 11.8, 3.32) * G(y + 25, 4.11)
                + 1.52 * G(a - 7, 4.61) * G(y + 31, 2.69)
            )
            w += 2.01 * G(y + 63, 13) * smooth(50, 71, w) * G(x, 26)
            w += 1.12 * G(y + 48, 12) * smooth(56, 72, w) * G(a - 33, 15)
            w += 0.87 * G(y + 45, 8) * smooth(57, 74, w) * G(x, 22)
            w += 0.49 * G(y + 52, 7.4) * smooth(53, 73, w) * G(x, 28)
            y += 0.18 * G(y + 55, 8) * smooth(53, 73, w) * G(x, 28)
            w -= 0.52 * G(y + 50, 2.6) * G(x, 22) * smooth(66, 72, w)
            # Regularização da superfície do maxilar e das bochechas, sem passar pela boca.
            peso = (
                0.156
                * smooth(16, 32, a)
                * smooth(3, -16, y)
                * smooth(-83, -56, y)
                * smooth(-25, 21, w)
            )
            peso += 0.117 * G(y + 54, 14) * smooth(42, 20, a) * smooth(38, 67, w)
            peso *= 1 - smooth(30, 42, w) * smooth(39, 28, a) * G(y + 44, 6)
            # As 32 primeiras colunas de cada lado incluem a comissura.
            j = np.minimum(np.arange(x.shape[1]), x.shape[1] - np.arange(x.shape[1]))
            peso *= 1 - smooth(10, 2, np.abs(np.arange(len(y))[:, None] - 65.5)) * smooth(38, 30, j)
            for _ in range(53):
                for dim in (x, y, w):
                    dim[1:-1] += peso[1:-1] * (
                        dim[2:]
                        + dim[:-2]
                        + np.roll(dim[1:-1], 1, 1)
                        + np.roll(dim[1:-1], -1, 1)
                        - 4 * dim[1:-1]
                    )
            w -= 2.78 * G(y + 45, 13) * smooth(38, 66, w) * G(a - 38, 13)
            w += 1.45 * G(y + 13, 9) * G(a - 28, 14) * smooth(44, 66, w)
            w += 0.84 * G(y + 27, 6.05) * G(x, 9) * smooth(62, 80, w)
            w += 0.65 * G(y + 45, 9) * G(x, 24) * smooth(53, 74, w)
            w -= 1.71 * G(y + 52, 7) * G(x, 24) * smooth(53, 74, w)

        y -= 2.65 * G(y + 68, 15) * G(w - 23, 36)
        y += 0.31 * G(y + 84, 12) * G(x, 19)
        y -= 2.13 * G(y + 30, 25) * G(w + 65, 36)
        w += 0.21 * G(y + 1, 8) * G(a - 25, 9) * smooth(48, 68, w)
        w += 1.2 * G(a - 12, 5.5) * G(y + 26, 5) * smooth(58, 74, w)
        w -= 1.36 * G(y + 13, 7) * G(x, 12) * smooth(66, 79, w)
        w -= 2.2 * G(y + 24, 14) * G(a - 43, 17) * smooth(26, 51, w)
        y -= 0.67 * G(y + 25, 7) * smooth(62, 81, w) * G(x, 19)
        if name == "Rosto":
            w += 1.36 * G(y + 51, 6) * G(x, 17) * smooth(56, 77, w)
            w -= 1.6 * G(y + 44, 7) * G(x, 19) * smooth(56, 77, w)
            y += 0.32 * G(y + 75, 11) * smooth(46, 70, w)
            w += 2.83 * G(y + 77, 10) * G(x, 18) * smooth(40, 63, w)
            # A sombra nasce na junção da asa com a maçã.
            w += 1.94 * G(y + 24, 8.4) * G(x, 8) * smooth(58, 84, w)
            w -= 1.2 * G(y + 31, 3.0) * G(a - 9, 6.1) * smooth(54, 77, w)
            w += 2.1 * G(y + 22, 6.8) * G(a - 11, 4) * smooth(58, 76, w)
            w -= 0.65 * G(y + 14, 6.3) * G(x, 8) * smooth(62, 78, w)
            # Costurar o fim da comissura às duas metades da bochecha.
            for dim in (w, y, x):
                for _ in range(29):
                    dim[44:89] += (
                        0.221
                        * G(np.arange(44, 89)[:, None] - 65.5, 14)
                        * smooth(31, 36, j)[None, :]
                        * (dim[43:88] + dim[45:90] - 2 * dim[44:89])
                    )
            w -= 2.45 * G(a - 31, 5.63) * G(y + 41, 3.58) * smooth(35, 52, w)
            # A armação assenta no dorso, sem atravessar as asas.
            w -= 6.69 * G(a - 13, 5.53) * G(y + 20, 6.92) * smooth(69, 82, w)
            w += 1.19 * G(y + 28, 4.76) * G(x, 7) * smooth(76, 87, w)
            # A mesma seção do dorso em todas as expressões.
            altura = z.spline(
                y,
                [
                    (-41, 78),
                    (-36, 77),
                    (-33, 81),
                    (-31, 88),
                    (-28, 93),
                    (-24, 96.05),
                    (-21, 94.7),
                    (-16, 90),
                    (-10, 82),
                    (-5, 77),
                    (2, 74),
                    (15, 77),
                ],
            )
            w += (
                (altura - 0.064 * x * x - w)
                * smooth(50, 73, w)
                * smooth(13, 4, a)
                * smooth(-39, -34, y)
                * smooth(4, -7, y)
            )
            w -= 1.49 * G(y + 39, 4) * G(x, 14) * smooth(62, 77, w)
            w -= 1.16 * G(y + 59, 6) * G(x, 15) * smooth(61, 76, w)
            y -= 3.22 * G(y + 52, 17) * G(x, 31) * smooth(41, 69, w)
            w += -1.28 * G(y + 72, 10) * G(x, 18) * smooth(40, 66, w)
            y -= 2.4 * G(y + 77, 12) * G(w - 31, 23)
            x *= 1 + 0.02 * G(y + 50, 14) * smooth(32, 49, a)
            # Comissura de repouso. A mesma fileira de vértices conserva o
            # contato entre lábios durante a transição para a fala.
            if expressao in ("repouso", "piscar"):
                d = y + 50.74 - 6.82 * (a / 31.1) ** 2
                ponta = smooth(48, 66, w) * G(a - 29, 8.2)
                w -= 4.21 * ponta * G(d, 4.96)
                x += np.sign(x) * 3.67 * ponta * G(d, 6.64)
                w += 2.42 * G(x, 17) * G(y + 51.4, 3.87) * smooth(59, 73, w)
                w -= 1.35 * G(x, 22) * G(y + 42.4, 5.86) * smooth(61, 73, w)
                y += 0.41 * ponta * G(d, 4.46)
            if expressao == "esforco":
                w += 2.14 * G(y + 48, 14) * G(x, 14) * smooth(50, 65, w)
            w += 2.03 * G(a - 28, 17) * G(y + 10.3, 5.4) * smooth(41, 66, w)
            y -= 5.34 * G(y + 75, 14) * G(w - 16, 20) * G(x, 34)
            y += 1.87 * G(y + 80, 12) * G(w - 52, 17) * G(x, 26)
            y += 1.75 * G(y + 84, 12) * G(w - 48, 19)
        # Recolher o polo lateral do globo sob a dobra da pálpebra.
        if name.startswith("Globo"):
            x -= np.sign(x) * 2.69 * smooth(36.4, 43, a) * smooth(72, 63, w)
        # A têmpora cede ao canto externo, mostrando a lateral da esclera de perfil.
        if name == "Rosto":
            y -= 3.66 * G(y + 78, 17) * G(w - 18, 26)
            w += 3.92 * G(y + 24, 10) * G(x, 12) * smooth(68, 88, w)
            x *= 1 - 0.025 * G(y + 65, 19) * smooth(26, 44, a)
            y += 1.51 * G(y + 79, 15) * G(a - 33, 16)
            y -= 1.11 * G(y + 76, 14) * G(x, 25) * G(w - 57, 22)
            y += 2.49 * G(y + 79, 17) * G(w - 25, 25)
            # Regularizar a linha da mandíbula em direção ao pescoço.
            for _ in range(54):
                for dim in (x, y, w):
                    dim += (
                        0.19
                        * smooth(-55, -76, y)
                        * (np.roll(dim, 1, 1) + np.roll(dim, -1, 1) - 2 * dim)
                    )
            w += 2.71 * G(y - 40, 13) * G(w - 55, 15) * G(x, 28)
            w -= 3.14 * G(a - 39.6, 7.14) * G(y + 1, 8.82) * smooth(29, 53, w)
        if name.startswith("Pálpebra"):
            w += 0.28 * G(a - 39, 5) * G(y, 9) * smooth(71, 60, w)
            i, j = np.indices(w.shape)
            w -= (smooth(24, 37, i) + smooth(35, 45, abs(j - 45))) * 3.3
            w -= 0.13 * smooth(12, 24, i)
            # As extremidades internas desaparecem dentro da órbita, antes do nariz.
            w -= 6.75 * smooth(20, 10, a) * smooth(-4, -14, y)
            w -= 1.7 * smooth(29, 39, abs(j - 45)) * smooth(6, 19, i)
        if name.startswith("Sobrancelha"):
            w += 0.48
            # Fibras que acompanham a inclinação do arco.
            cor_fio = G(y - 23.7, 6) * smooth(11, 21, a) * smooth(46, 31, a)
            col *= (
                1
                + (
                    0.29
                    * cor_fio
                    * np.sin(
                        3.74 * a + 1.86 * y + 0.21 * np.sin(a * 5.36) + 0.18 * y * np.sin(a * 0.91)
                    )
                )[..., None]
            )
            col += 0.145 * (np.array(z.rgba("cf8c5f")[:3]) - col)
        if material == "Pele" and col is not None and name != "Pescoco":
            cor = np.array(z.rgba("f3ae8b")[:3])
            col = 0.47 * col + 0.53 * cor
            if name == "Rosto":
                # O pigmento da borda ocupa ambos os anéis para não serrilhar a linha labial.
                for linha in (60, 61, 62, 63, 64, 67, 68, 69, 70, 71, 72, 73):
                    escuro = (smooth(31.5, 27, a[linha]) * smooth(45, 62, w[linha]))[:, None]
                    peso = 0.63 * G(linha - 65.7, 6.25)
                    col[linha] += escuro * peso * (np.array([0.118, 0.025, 0.015]) - col[linha])

                cor_boca = smooth(35, 29, a[65:67]) * smooth(16, 41, w[65:67])
                col[65:67] += cor_boca[..., None] * (np.array([0.041, 0.007, 0.008]) - col[65:67])
                col *= 1 - (G(y + 30, 1.34) * G(a - 9.81, 3.09) * smooth(62, 80, w))[..., None] * [
                    0.82,
                    0.94,
                    0.93,
                ]
                col *= 1 - (G(y + 26, 4.1) * G(a - 16.56, 1.4) * smooth(61, 74, w))[..., None] * [
                    0.2,
                    0.34,
                    0.38,
                ]
                col += (G(y + 21.6, 5) * G(x, 8) * smooth(62, 77, w))[..., None] * [
                    0.15,
                    0.024,
                    0.041,
                ]
                col *= 1 - (G(y + 22, 5.4) * G(a - 16.2, 2.16) * smooth(65, 72, w))[..., None] * [
                    0.21,
                    0.35,
                    0.27,
                ]
                col += (
                    G(y + 23.5, 4.4)[..., None]
                    * G(x + 1.6, 6.23)[..., None]
                    * smooth(76, 85, w)[..., None]
                    * [0.15, 0.074, 0.071]
                )
                col *= 1 - (G(y + 26, 10) * G(x, 16) * smooth(67, 77, w))[..., None] * [
                    0.01,
                    0.244,
                    0.205,
                ]
                col *= 1 - (G(y + 30.46, 2.03) * G(a - 12.1, 4.41) * smooth(56, 72, w))[..., None] * [
                    0.21,
                    0.27,
                    0.32,
                ]
                col *= 1 - (G(y + 33.1, 2.53) * G(x, 12.8) * smooth(61, 76, w))[..., None] * [
                    0.38,
                    0.5,
                    0.52,
                ]
                col *= 1 - (G(y + 44.6, 2.22) * G(x, 21) * smooth(56, 70, w))[..., None] * [
                    0,
                    0.07,
                    0.06,
                ]
                col += (
                    G(y + 22.24, 2.42)[..., None]
                    * G(x + 1, 3.87)[..., None]
                    * smooth(78, 88, w)[..., None]
                    * [0.15, 0.21, 0.18]
                )
                col *= 1 - (G(y + 43, 8) * G(a - 29, 6) * smooth(34, 52, w))[..., None] * [
                    0.14,
                    0.24,
                    0.21,
                ]
                col *= 1 - (
                    G(y + 49.6 - 6.63 * (a / 31.3) ** 2, 1.5) * G(a - 29.7, 6.42) * smooth(32, 53, w)
                )[..., None] * [0.22, 0.28, 0.34]
                col *= 1 - (
                    G(y + 50.19 - 6.46 * (a / 30.32) ** 2.1, 0.74)
                    * smooth(10, 55, w)
                    * smooth(33, 29, a)
                )[..., None] * [0.33, 0.56, 0.59]
    # O arco das pálpebras percorre uma corda na interpolação linear.
    # Recolher a córnea junto com a íris evita que o reflexo atravesse a pele.
    if expressao == "piscar" and name.startswith(("Globo", "Brilho", "Pupila", "Íris")):
        w -= 4.08
    acabamento.rosto(name, x, y, w, col, material, expressao)
    return pts, col


def modelar(estado="repouso"):
    global expressao
    expressao = estado
    z.poses[703] = estado
    z.q = 703
    z.group = "Cabeca"
    z.livre = sys.modules[__name__]
    z.gestos[703] = formas[estado]
    z.modelar()


def exportar():
    for estado in formas:
        modelar(estado)
    for o in z.allmesh.values():
        for a in list(o.data.color_attributes):
            if a.name != "Cor":
                o.data.color_attributes.remove(a)
    # Pescoço até sob a gola.
    t = np.arange(64) * 2 * np.pi / 64
    # Variação gradual do apoio sob o maxilar, com a nuca em curva.
    rows = [
        (-127, 23, 1, 0.27),
        (-104, 25, 3, 0.71),
        (-94, 25, 4.1, 0.79),
        (-86, 25.4, 4.6, 0.68),
        (-80, 26.6, 4.69, 0.54),
        (-75, 27.57, 4.35, 0.47),
        (-70, 28.99, 3.42, 0.39),
        (-64, 31.71, 2, 0.32),
        (-53, 33, 2, 0.23),
    ]
    pts = np.array(
        [
            np.stack([r * np.sin(t), np.full_like(t, y), r * 1.224 * np.cos(t) + offset], -1)
            for y, r, offset, _ in rows
        ]
    )
    cor = np.broadcast_to(np.array(z.rgba("ce8668")[:3]), pts.shape).copy()
    cor *= np.array([tom for _, _, _, tom in rows])[:, None, None]
    z.grid("Pescoco", pts, "Pele", True, col=cor)
    difusa()
    z.bpy.ops.export_scene.gltf(
        filepath=str(z.dest / "cabeca.glb"),
        export_format="GLB",
        export_animations=False,
        export_morph=True,
        export_morph_normal=True,
        export_skins=False,
        export_cameras=False,
        export_lights=False,
        export_yup=True,
    )


def luz():
    s = z.s
    s.frame_set(5)
    for o in s.objects:
        if o.type == "LIGHT":
            o.data.animation_data_clear()
            o.data.energy = {
                "Janela": 89,
                "Topo": 10,
                "Preenchimento": 46,
                "Retorno": 31,
                "Reflexo": 32,
                "Teto": 34,
                "Contorno": 53,
            }.get(o.name, 0)
            o.data.color = (1, 0.97, 0.97)
    s.world.color = (0.371, 0.347, 0.398)


def difusa():
    from iluminacao import calcular, suavizar

    s = z.s
    luz()
    s.cycles.samples = int(os.getenv("LUZ", "28"))
    s.cycles.use_adaptive_sampling = False
    s.cycles.use_denoising = False
    objetos = [
        o
        for o in z.allmesh.values()
        if "Cor" in o.data.color_attributes and not o.name.startswith(("Globo", "Dentes"))
    ]
    valores = calcular(objetos)
    for o in objetos:
        c = o.data.color_attributes["Cor"]
        a = np.empty(len(c.data) * 4, dtype="f")
        c.data.foreach_get("color", a)
        v = suavizar(o.data, valores[o.name])
        v = suavizar(o.data, v)
        f = (
            0.19
            if o.name.startswith(("Pálpebra", "Sobrancelha"))
            else 0.34
            if o.name.startswith("Orelha")
            else 0.39
        )
        a.reshape((-1, 4))[:, :3] *= np.clip(1 - f + v * f, 0.26, 1.42)
        c.data.foreach_set("color", a)


if __name__ == "__main__":
    if os.getenv("EXPORTAR"):
        exportar()
        sys.exit()
    modelar()
    luz()
    s = z.s
    cam = z.camera(703)
    s.render.resolution_x = s.render.resolution_y = int(os.getenv("SIZE", "412"))
    for a in map(int, os.getenv("GIRO", "0,35,90").split(",")):
        ang = z.radians(-a)
        cam.location = z.xyz((1000 * z.sin(ang), 0, 1000 * z.cos(ang)))
        cam.rotation_euler = (z.pi / 2, 0, ang)
        s.render.filepath = str(z.dest / f"{a}.png")
        z.bpy.ops.render.render(write_still=True)
