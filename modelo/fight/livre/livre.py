"""Cabeça animável da Fight Zero. Trabalha em coordenadas locais da cabeça."""

import os
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "zero"))
import acabamento
import frontal
import gerar as z
from gerar import G, smooth

raio = 7.09
formas = {
    "repouso": (29.73, -47.7, 5.86, 0.39, 0.18),
    "sorriso": (34.7, -47.51, 14.67, 10.61, 0.87),
    "susto": (20.96, -48.21, 1.21, 8.64, 0.09),
    "esforco": (29.91, -46.61, -4.71, 7.02, 0.12),
    "fala": (22.97, -47.31, 6.34, 13.3, 0.22),
    "piscar": (29.73, -47.7, 5.86, 0.39, 0.18),
}
expressao = "repouso"


def centro(side):
    return np.array([25.09 * side, -6.31, 58.04])


def olhar(side):
    return (4.81 - side * 1.39, -0.32)


def palpebra(t, side, sign):
    a = np.maximum(0, 1 - (t / (0.847 - 0.077 * smooth(0.24, 0.9, side * t))) ** 2)
    if expressao in ("repouso", "fala"):
        # A margem superior sobe em arco até pouco acima da íris.
        # Embaixo o contorno é raso, com os dois cantos na mesma altura.
        u = t / (0.721 - 0.008 * side * t)
        r = np.maximum(0.0, 1 - u * u)
        return -6.96 + (16.21 * r**0.342 if sign > 0 else -2.01 * r**0.68)
    h = {
        "sorriso": (6.61, -4.69),
        "esforco": (5.21, -4.56),
        "susto": (11.12, -7.76),
    }.get(expressao, (9.54, -6.57))
    if expressao == "piscar":
        return -1.16 - 2.58 * a**0.84 + 0.55 * side * t + sign * 0.071
    canto = 0.29 * G(side * t + 0.56, 0.19) - 0.14 * G(side * t - 0.54, 0.16)
    return (
        -0.68
        + side * 0.49 * t
        - 4.13 * smooth(0.39, 0.86, side * t)
        + h[sign < 0] * a ** (0.55 if sign > 0 else 0.31)
        + sign * canto * a
        + (0.21 * side * a if expressao in ("repouso", "piscar") else 0)
    )


def sobrancelha(t, side):
    inicio, altura, declive = {
        "sorriso": (15.6, 6, 3.8),
        "susto": (28, 7, -7),
        "esforco": (8.38, 4.19, 14.67),
    }.get(expressao, (18.51, 7.06, -1.54))
    return 11.4 + 34.1 * t, inicio + altura * np.sin(
        (t - 0.48 * t * (1 - t)) * np.pi
    ) ** 0.86 + declive * t


def pavilhao(side):
    # Corte oval contínuo da hélice ao verso. A inclinação coloca o lóbulo
    # à frente da têmpora. A raiz medial entra no crânio.
    t, p = np.meshgrid(np.arange(128) * np.pi / 64, np.linspace(0.0001, np.pi - 0.0001, 97))
    r, h = np.sin(p), np.cos(p)
    u, v = r * np.cos(t), r * np.sin(t)
    # O eixo maior desce em direção à mandíbula. A hélice, a concha
    # e o trago compartilham uma só superfície com o verso do pavilhão.
    frente = smooth(-0.04, 0.44, h)
    y = -22.83 + 24.52 * v - 2.46 * u
    w = -26.9 + 25.91 * u - 6.06 * v
    x = 63.51 - 11.83 * u + 1.72 * v - 2.8 * smooth(0.41, 0.96, u)
    x -= 1.98 * G(v + 0.57, 0.32) * smooth(0.11, -0.77, u)
    w += 3.16 * G(v - 0.87, 0.34)
    w += 2.02 * G(v + 0.66, 0.36) * G(u + 0.71, 0.34)
    y -= 1.61 * G(u + 0.41, 0.37) * G(v + 0.69, 0.35)
    # Uma cavidade curva, interrompida à frente pelo trago.
    anel = np.hypot(
        (u - 0.217 - 0.21 * (v + 0.11) - 0.97 * (v + 0.173) ** 2) / 0.38, (v + 0.128) / 0.355
    )
    concha = smooth(1.17, 0.70, anel)
    trago = G(u - 0.524, 0.148) * G(v + 0.084, 0.188)
    lobulo = G(u - 0.192, 0.411) * G(v + 0.724, 0.354)
    superior = smooth(-0.65, -0.24, v) * smooth(0.96, 0.49, u)
    helice = G(r - 0.827, 0.146) * superior
    fossa = G(r - 0.607, 0.169) * smooth(-0.61, 0.24, v) * smooth(0.89, 0.28, u)
    anti = G(anel - 1.43, 0.353) * smooth(0.39, -0.13, u) * smooth(-0.77, -0.21, v)
    altura = 10.42 * h + frente * (
        4.51 * helice - 3.64 * fossa - 2.34 * concha + 1.72 * anti + 10.83 * trago + 2.92 * lobulo
    )
    x += 0.89 * altura
    w += 0.402 * altura
    x -= 4.52 * smooth(0.0, -0.64, h)
    # Arco superior da hélice e o contato da haste na têmpora.
    w += 3.31 * G(y + 9.86, 17.5) * G(u + 0.397, 0.874)
    w += 3.83 * G(u + 0.836, 0.354) * G(v - 0.086, 0.704)
    w += 2.39 * G(v - 0.738, 0.304) * G(u + 0.521, 0.481)
    x += 1.93 * G(v - 0.561, 0.297) * G(u + 0.691, 0.382)
    y += 1.16 * G(v - 0.763, 0.313) * G(u + 0.433, 0.361)
    # A concha abre para a frente. O trago fecha apenas o centro dela.
    w -= 6.91 * trago * frente
    x -= 2.01 * G(v + 0.267, 0.349) * G(u - 0.019, 0.356)
    w -= 2.06 * G(u - 0.275, 0.227) * G(v + 0.314, 0.204)
    x += 1.56 * G(u - 0.341, 0.273) * G(v + 0.237, 0.54)
    y -= 0.71 * G(u - 0.367, 0.335) * G(v + 0.218, 0.376)
    # Lóbulo arredondado abaixo da face, com o bordo inferior em curva.
    w -= 2.31 * G(u + 0.413, 0.419) * G(v + 0.352, 0.31)
    w += 1.26 * G(v + 0.669, 0.382) * G(u + 0.468, 0.368)
    w += 3.62 * G(u - 0.32, 0.373) * G(v + 0.689, 0.271)
    x += 4.85 * G(u - 0.39, 0.292) * G(v + 0.66, 0.31)
    x -= 2.38 * G(v + 0.614, 0.27) * G(u - 0.721, 0.203)
    y -= 2.14 * G(v + 0.849, 0.318) * G(u - 0.119, 0.406)
    y += 1.67 * G(v + 0.732, 0.231) * G(u - 0.532, 0.258)
    y -= 0.71 * G(u + 0.843, 0.327) * G(v + 0.214, 0.359)
    # Separação curta entre a raiz da orelha e o lóbulo.
    x += 1.41 * G(v + 0.76, 0.257) * G(u - 0.292, 0.31)
    y -= 1.69 * G(v + 0.695, 0.26) * G(u - 0.16, 0.29)
    w -= 1.83 * G(v + 0.39, 0.237) * G(u - 0.55, 0.25)
    w += 1.51 * G(u - 0.351, 0.299) * G(v + 0.715, 0.284)
    w -= 1.06 * G(u - 0.178, 0.285) * G(v + 0.321, 0.179)
    x -= 2.11 * G(v + 0.409, 0.181) * G(u - 0.493, 0.177)
    y += 1.33 * G(u - 0.414, 0.263) * G(v + 0.613, 0.271)
    w += 1.76 * G(u - 0.28, 0.48) * G(v + 0.6, 0.24)
    x += 1.46 * G(v - 0.19, 0.61) * G(u + 0.72, 0.378)

    col_lobulo = G(v + 0.72, 0.328) * G(u + 0.079, 0.422)
    cor = np.array(z.rgba("f19673")[:3])
    col = np.broadcast_to(cor, (*x.shape, 3)).copy()
    parede = G(anel - 0.91, 0.239) * smooth(0.53, 0.21, u) * smooth(-0.49, -0.181, v)
    sombra = (
        0.46 * fossa + 0.31 * concha + 0.277 * parede + 0.12 * G(r - 0.62, 0.21) * superior
    ) * frente
    col *= 1 - np.minimum(sombra, 0.77)[..., None] * [0.87, 1.09, 1.02]
    col += (frente * (0.94 * helice + 1.79 * trago + 0.47 * anti + 1.23 * lobulo))[..., None] * [
        0.205,
        0.091,
        0.054,
    ]
    col *= 1 - smooth(0.09, -0.89, h)[..., None] * [0.19, 0.24, 0.28]
    col *= 1 - (G(u - 0.487, 0.146) * G(v + 0.576, 0.349))[..., None] * [0.51, 0.64, 0.59]
    col += (G(v + 0.679, 0.251) * G(u - 0.14, 0.36) * frente)[..., None] * [0.147, 0.047, 0.025]
    col *= 1 - (G(anel - 0.948, 0.166) * G(v + 0.369, 0.162) * frente)[..., None] * [0.24, 0.35, 0.32]
    col *= 1 - col_lobulo[..., None] * [0.038, 0.15, 0.18]
    col *= 1 - (G(u - 0.319, 0.136) * G(v + 0.103, 0.28) * frente)[..., None] * [0.39, 0.48, 0.45]
    col += (G(u - 0.292, 0.291) * G(v + 0.733, 0.249) * frente)[..., None] * [0.143, 0.06, 0.047]
    col *= 1 - (frente * G(v, 0.82))[..., None] * [0.012, 0.129, 0.213]
    col += (frente * (0.48 * anti + 1.62 * trago + 0.52 * helice))[..., None] * [0.16, 0.051, 0.03]
    w += 2.21 * G(v - 0.7, 0.49) * G(u + 0.68, 0.41)
    x += 0.51 * G(v - 0.61, 0.46) * G(u + 0.54, 0.37)
    y += 0.77 * G(v - 0.61, 0.41)
    x -= 0.97 + 1.14 * G(v + 0.62, 0.22) * G(u + 0.7, 0.18)
    y += 1.02 * G(v + 0.83, 0.26)
    w -= 1.71 * G(v + 0.47, 0.261) * G(u - 0.37, 0.22)
    # Gradação de sombra no encaixe inferior da concha.
    w -= 1.87 * G(u - 0.4, 0.31) * G(v + 0.568, 0.207)
    w += 2.46 * G(u - 0.15, 0.332) * G(v + 0.79, 0.24)
    col *= 1 - (G(u - 0.451, 0.162) * G(v + 0.513, 0.24))[..., None] * [0.38, 0.54, 0.58]
    col *= 1 - (G(u - 0.327, 0.13) * G(v + 0.17, 0.24) * frente)[..., None] * [0.32, 0.38, 0.41]
    x += 0.75 * G(v + 0.39, 0.271) * G(u + 0.72, 0.239)
    y += 0.57 * G(v - 0.72, 0.33)
    w += 1.22 * G(u - 0.418, 0.296) * G(v + 0.363, 0.222)
    x += 0.41 * G(v - 0.65, 0.246) * G(u + 0.65, 0.371)
    col += (G(v + 0.42, 0.224) * G(u - 0.367, 0.215) * frente)[..., None] * [0.112, 0.03, 0.011]
    # Luz indireta quente na transição entre a concha e o lóbulo.
    concha_baixa = G(v + 0.421, 0.234) * G(u - 0.315, 0.243) * frente
    col += concha_baixa[..., None] * ([0.66, 0.177, 0.084] - col) * 0.71
    col += (G(v + 0.362, 0.181) * G(u - 0.21, 0.239) * frente)[..., None] * [0.119, 0.019, 0.004]
    col *= 1 - (G(v + 0.104, 0.264) * G(u - 0.257, 0.29) * frente)[..., None] * [0.045, 0.089, 0.091]
    x += 1.32 * G(u + 0.613, 0.226) * G(v + 0.524, 0.223)
    x += 1.61 * G(v + 0.673, 0.192) * G(u + 0.407, 0.259)
    w -= 1.37 * G(v + 0.534, 0.156) * G(u - 0.416, 0.21)
    col *= 1 - (G(v + 0.469, 0.251) * G(u + 0.665, 0.16) * frente)[..., None] * [0.082, 0.19, 0.181]
    # Costura do lóbulo em continuidade com a hélice.
    x += 1.18 * G(v + 0.51, 0.176) * G(u + 0.56, 0.25)
    w += 1.27 * G(v + 0.53, 0.159) * G(u - 0.059, 0.42)
    w -= 1.41 * G(v + 0.586, 0.254) * G(u - 0.362, 0.241)
    x -= 0.77 * G(v + 0.719, 0.193) * G(u + 0.033, 0.32)
    col *= 1 - (G(r - 0.686, 0.102) * G(v + 0.312, 0.349) * G(u + 0.63, 0.246) * frente)[
        ..., None
    ] * [0.149, 0.221, 0.28]
    col += (G(r - 0.792, 0.087) * G(v + 0.24, 0.454) * G(u + 0.75, 0.23) * frente)[..., None] * [
        0.145,
        0.052,
        0.021,
    ]
    w -= 1.37 * G(v + 0.443, 0.215) * G(u - 0.361, 0.187)
    col += (G(v + 0.203, 0.31) * G(u - 0.512, 0.143) * frente)[..., None] * [0.076, 0.047, 0.023]
    # Concha com término acima do lóbulo, sulco curvo sob o trago.
    base = G(v + 0.41, 0.21) * G(u - 0.38, 0.29) * frente
    w += 3.09 * base
    x += 2.7 * base
    y += 1.1 * base
    col += base[..., None] * ([0.97, 0.371, 0.206] - col) * 0.87
    fenda = G(v + 0.24 + 0.37 * (u - 0.29), 0.103) * G(u - 0.29, 0.16) * frente
    col *= 1 - fenda[..., None] * [0.5, 0.69, 0.7]
    x -= 1.53 * fenda
    arco = G(r - 0.77, 0.104) * frente * smooth(0.34, -0.52, u) * smooth(-0.82, -0.44, v)
    x += 1.6 * arco
    w -= 2.15 * arco
    col += arco[..., None] * [0.236, 0.114, 0.079]
    col *= 1 - (frente * fossa)[..., None] * [0.15, 0.286, 0.352]
    col += frente[..., None] * [0.067, 0.017, 0.001]
    y -= 2.13 * smooth(0.21, 0.94, v)
    w += 2.11 - 1.33 * G(u - 0.4, 0.41) * smooth(0, -0.71, v)
    w -= 1.72 * G(v - 0.65, 0.42) * G(u + 0.56, 0.44)
    x -= 2.57 * G(v + 0.123, 0.57) * G(u - 0.41, 0.35)
    x += 0.38 * G(v + 0.7, 0.27) * G(u - 0.13, 0.34)
    # Borda da concha até o trago e prolongamento do lóbulo.
    x -= 1.93 * G(v + 0.12, 0.85) * smooth(0.2, -0.73, u)
    w += 0.19 * G(v + 0.66, 0.31) * G(u - 0.28, 0.46)
    w -= 1.32 * G(v + 0.17, 0.31) * G(u - 0.33, 0.28)
    x += 2.11 * G(v + 0.04, 0.16) * G(u - 0.46, 0.135)
    col *= 1 - (frente * G(v + 0.14, 0.28) * G(u - 0.17, 0.27))[..., None] * [0.27, 0.38, 0.44]
    col += frente[..., None] * G(v + 0.75, 0.3)[..., None] * [0.066, 0.035, 0.031]
    x += 1.26 * G(v + 0.6, 0.31) * G(u + 0.42, 0.34) * frente
    x -= 3.25 * smooth(0.14, -0.83, h) * smooth(0.11, -0.79, v)
    y -= 1.46 * G(v + 0.71, 0.39) * G(u - 0.11, 0.31)
    col += frente[..., None] * G(v + 0.37, 0.39)[..., None] * [0.139, 0.028, 0.004]
    col *= 1 - (G(v + 0.23, 0.132) * G(u - 0.265, 0.174) * frente)[..., None] * [0.39, 0.54, 0.58]
    # A base da concha não acompanha a extremidade do lóbulo.
    w -= 2.18 * G(v + 0.49, 0.18) * G(u - 0.62, 0.23)
    x += 0.31 * G(v + 0.71, 0.22) * G(u - 0.25, 0.35)
    w += 1.33 * G(v + 0.8, 0.26) * G(u - 0.22, 0.31)
    y -= 1.37 * G(v + 0.71, 0.23) * G(u - 0.37, 0.32)
    x += 1.33 * G(v + 0.01, 0.27) * G(u - 0.53, 0.18)
    x -= 1.1 * G(v + 0.21, 0.13) * G(u - 0.28, 0.11)
    col += (G(v + 0.69, 0.36) * frente)[..., None] * ([0.957, 0.331, 0.184] - col) * 0.77
    # Recolher a raiz do trago, abrir a entrada e manter o lóbulo redondo.
    alto = G(v - 0.11, 0.56)
    ponta = G(u - 0.47, 0.27) * G(v + 0.06, 0.27) * frente
    w -= 2.9 * alto * frente + 2.6 * ponta
    x -= 1.36 * ponta
    y += 1.5 * ponta
    w -= 2.81 * G(u - 0.73, 0.26) * G(v + 0.54, 0.26)
    w += 1.61 * G(u - 0.18, 0.36) * G(v + 0.74, 0.23)
    sombra = G(u - 0.273, 0.183) * G(v + 0.213, 0.169) * frente
    col *= 1 - sombra[..., None] * [0.51, 0.63, 0.69]
    col *= 1 - (G(v + 0.45, 0.46) * frente)[..., None] * [0.123, 0.23, 0.29]
    col += (G(r - 0.824, 0.088) * frente)[..., None] * [0.154, 0.068, 0.048]
    # Apoio inferior arredondado, com um plano anterior distinto da concha.
    suporte = smooth(-23, -42, y) * smooth(49, 63, x)
    w -= suporte * (3.1 + 3.99 * G(y + 47, 6.91)) * smooth(-26, -5, w)
    x += suporte * (3.48 * G(y + 37, 5.67) * G(w + 9, 8.9) - 1.69 * G(y + 46, 4.1))
    x += 0.73 * G(y + 13, 12) * G(w + 37, 8) * frente
    w -= 1.47 * G(y + 15, 18) * G(w + 42, 10)
    col += suporte[..., None] * ([0.862, 0.306, 0.166] - col) * 0.64
    base_concha = frente * G(v + 0.237, 0.169) * G(u - 0.22, 0.21)
    col *= 1 - base_concha[..., None] * [0.27, 0.37, 0.35]
    x -= 1.13 * base_concha
    pts = np.stack((side * x, y, w), -1)
    for _ in range(30):
        pts[1:-1] += 0.173 * (
            pts[:-2] + pts[2:] + np.roll(pts[1:-1], 1, 1) + np.roll(pts[1:-1], -1, 1) - 4 * pts[1:-1]
        )
    # Regularizar a união inferior com a face em ambas as direções.
    peso = smooth(-26, -39, pts[..., 1]) * smooth(-27, -12, pts[..., 2])
    for _ in range(74):
        pts[1:-1] += (
            0.175
            * peso[1:-1, ..., None]
            * (
                pts[:-2]
                + pts[2:]
                + np.roll(pts[1:-1], 1, 1)
                + np.roll(pts[1:-1], -1, 1)
                - 4 * pts[1:-1]
            )
        )
    # Borda de retorno na junção com a bochecha.
    lobo = G(pts[..., 1] + 40, 6.86) * G(pts[..., 2] + 13, 8) * frente
    pts[..., 0] += side * 2.09 * lobo
    col += lobo[..., None] * [0.166, 0.066, 0.016]
    col *= 1 - (G(pts[..., 1] + 41, 3.42) * G(pts[..., 2] + 5, 4.21))[..., None] * [0.2, 0.29, 0.31]
    col += (G(v + 0.23, 0.49) * G(u + 0.42, 0.36) * frente)[..., None] * [0.085, 0.016, 0.005]
    col *= 1 - (G(anel - 0.92, 0.19) * G(v + 0.34, 0.15) * frente)[..., None] * [0.24, 0.33, 0.29]
    # Dobra assimétrica da anti-hélice e base curva do trago.
    xx, yy, ww = pts.transpose(2, 0, 1)
    rastro = G(anel - 1.23, 0.27) * smooth(0.51, 0.15, u) * smooth(-0.68, -0.29, v) * frente
    xx += side * 1.11 * rastro
    ww += 0.16 * rastro
    col += rastro[..., None] * [0.072, 0.034, 0.012]
    col *= 1 - (frente * G(anel - 0.84, 0.231) * G(v - 0.07, 0.28))[..., None] * [0.29, 0.42, 0.47]
    interno = frente * G(v + 0.08, 0.58) * G(u - 0.18, 0.38)
    col += interno[..., None] * ([0.61, 0.151, 0.065] - col) * 0.27
    xx += side * 0.41 * G(yy + 39, 5.15) * G(ww + 11, 6.82) * frente
    xx -= side * 1.17 * G(yy + 26, 8.37) * G(ww + 8, 5.4) * frente
    xx -= side * 3.81 * smooth(-0.07, -0.79, h) * smooth(-0.04, -0.71, v)
    # Bordo inferior convexo visto de frente e de três quartos.
    xx -= side * 1.55 * G(yy + 41, 5.83) * G(ww + 12, 6.81)
    xx += side * 1.09 * G(yy + 41, 7.13) * G(ww + 23, 6.82)
    yy -= 1.31 * G(yy + 44, 4.63) * G(ww + 17, 8.91)
    col *= 1 - (G(yy + 24, 4.2) * G(ww + 16, 4.1) * frente)[..., None] * [0.39, 0.55, 0.56]
    # Relevo da concha e recorte do lóbulo na união com o rosto.
    dobra = G(ww + 14 + 0.39 * (yy + 19), 2.17) * G(yy + 20, 8.75) * frente
    xx += side * 1.29 * dobra
    col += dobra[..., None] * [0.239, 0.079, 0.033]
    ww += 1.17 * frente * G(ww + 9, 4.57) * G(yy + 23, 4.41)
    col *= 1 - (G(ww + 11, 3.01) * G(yy + 24, 3.3) * frente)[..., None] * [0.37, 0.49, 0.52]
    xx -= side * 1.95 * G(yy + 37, 5.4) * G(ww + 7, 4.31)
    ww -= 1.49 * G(yy + 39, 5.18) * G(ww + 8, 7.21)
    yy -= 1.57 * G(yy + 42, 5.13) * G(ww + 18, 7.61)
    xx -= side * 1.84 * smooth(-0.06, -0.71, h) * smooth(0.29, -0.64, v)
    # O trago sobrepõe a concha. O lóbulo avança sob a incisura.
    apoio = smooth(53, 64, side * xx)
    trago = G(ww + 12.71, 4.78) * G(yy + 22.81, 5.14) * apoio
    recorte = G(ww + 17.5, 4.62) * G(yy + 27.81, 3.6) * apoio
    xx += side * (3.24 * trago - 0.87 * recorte)
    col += trago[..., None] * ([0.959, 0.328, 0.169] - col) * 0.98
    col *= 1 - recorte[..., None] * [0.48, 0.67, 0.65]
    curva = G(yy + 38.6, 8.03) * G(ww + 12, 8.1) * apoio
    xx += side * 0.85 * curva
    ww += 2.23 * curva
    yy += 1.39 * G(yy + 48, 4.7) * G(ww + 10, 5.2)
    col += curva[..., None] * [0.139, 0.045, 0.038]
    col *= 1 - (G(yy + 38, 7.23) * G(ww + 5, 3.47))[..., None] * [0.36, 0.48, 0.5]
    # Arco de retorno do lóbulo, incluindo a sombra de contato.
    arco = G(yy + 41.51, 8.53) * G(ww + 12.4, 9.34)
    xx += side * 4.22 * arco * apoio
    ww += 3.78 * arco * apoio
    yy += 2.56 * G(yy + 48, 6.11) * G(ww + 8, 5.93)
    col *= 1 - (G(yy + 44, 4.39) * G(ww + 8, 7.21))[..., None] * [0.29, 0.38, 0.41]
    for _ in range(87):
        pts[1:-1] += (
            0.161
            * smooth(-12, -36, yy[1:-1])[..., None]
            * (
                pts[2:]
                + pts[:-2]
                + np.roll(pts[1:-1], 1, 1)
                + np.roll(pts[1:-1], -1, 1)
                - 4 * pts[1:-1]
            )
        )
    # Distribuir a borda inferior em arco ao redor do centro do lóbulo.
    yy -= 2.67 * G(yy + 46, 8.2) * G(ww + 17, 11.32)
    xx -= side * 1.98 * G(yy + 40.5, 6.37) * G(ww + 14, 8.6)
    ww += 2.26 * G(yy + 39, 6.11) * G(ww + 13, 6.57)
    col += (G(yy + 38, 7.33) * G(ww + 16, 9.8))[..., None] * ([0.92, 0.349, 0.254] - col) * 0.63
    col += (G(yy + 26, 7.41) * G(ww + 19, 8.82))[..., None] * ([0.709, 0.217, 0.13] - col) * 0.51
    col *= 1 - (G(yy + 28.31 + 0.33 * (ww + 16), 1.79) * G(ww + 16, 5.33))[..., None] * [
        0.37,
        0.48,
        0.45,
    ]
    xx += side * 1.5 * G(ww + 13.4, 4.91) * G(yy + 23, 4.56) * apoio
    col += (G(ww + 13.4, 4.20) * G(yy + 23, 4.56) * apoio)[..., None] * [0.158, 0.061, 0.044]
    # Encaixe da cartilagem no rosto e retorno suave para a nuca.
    cauda = smooth(-23, -41, yy)
    xx -= side * cauda * (1.41 * G(ww + 32, 7.33) + 2.46 * smooth(-17, -5, ww))
    yy += cauda * 3.01 * smooth(-17, -5, ww)
    ww += 2.31 * G(yy + 40, 5.2) * G(ww + 13, 8.9) * apoio
    col *= 1 - (G(ww + 5.7, 3.17) * G(yy + 38, 8.8))[..., None] * [0.42, 0.53, 0.54]
    abertura = G(ww + 17.21, 4.13) * G(yy + 26.12, 5.38) * apoio
    col += abertura[..., None] * ([0.47, 0.102, 0.054] - col) * 0.84
    xx += side * 1.24 * G(ww + 15.83, 4.6) * G(yy + 23.45, 5.05) * apoio
    # Uma calota contínua para o lóbulo. Os pontos do dorso também
    # participam, para conservar o contorno durante o giro completo.
    dx, dy, dw = side * xx - 63.8, yy + 36.5, ww + 16.5
    dist = np.sqrt((dx / 11.76) ** 2 + (dy / 14.89) ** 2 + (dw / 14.89) ** 2)
    unir = smooth(-25, -41, yy) * smooth(-37, -24, ww) * smooth(40, 49, side * xx)
    fator = 1 + unir * (1.0 / np.maximum(0.67, dist) - 1.0) * 0.92
    xx[:] = side * (63.8 + dx * fator)
    yy[:] = -36.5 + dy * fator
    ww[:] = -16.5 + dw * fator
    col += unir[..., None] * ([0.891, 0.281, 0.169] - col) * 0.81
    for _ in range(98):
        pts[1:-1] += (
            0.177
            * unir[1:-1, ..., None]
            * (
                pts[:-2]
                + pts[2:]
                + np.roll(pts[1:-1], 1, 1)
                + np.roll(pts[1:-1], -1, 1)
                - 4 * pts[1:-1]
            )
        )
    # Sombra curta no limite inferior do trago e separação do lóbulo.
    sulco = G(ww + 14, 4.1) * G(yy + 29, 2.03) * apoio
    col *= 1 - sulco[..., None] * [0.54, 0.69, 0.65]
    xx += side * (0.71 * trago - 1.3 * sulco)
    xx -= side * 1.54 * G(yy + 24, 13.4) * G(ww + 24, 7.36)
    col += (G(yy + 39, 8.81) * G(ww + 12, 8.37))[..., None] * [0.119, 0.083, 0.063]
    yy += 1.21 * smooth(-31, -43, yy) * smooth(-12, -4, ww)
    # Bordo inferior com transição contínua para a cartilagem frontal.
    ww += 0.91 * G(yy + 43, 5.3) * G(ww + 12, 6.22)
    yy -= 1.89 * G(yy + 47, 6.71) * G(ww + 16, 10.5)
    for _ in range(150):
        pts[1:-1] += (
            0.18
            * smooth(-23, -33, yy[1:-1])[..., None]
            * (
                pts[:-2]
                + pts[2:]
                + np.roll(pts[1:-1], 1, 1)
                + np.roll(pts[1:-1], -1, 1)
                - 4 * pts[1:-1]
            )
        )
    xx += side * 1.48 * G(yy + 40, 6.21) * G(ww + 13, 6.66) * apoio
    col += (G(yy + 38, 7.91) * G(ww + 15, 9.3))[..., None] * [0.16, 0.069, 0.024]
    col *= 1 - (G(yy + 28.5, 3.87) * G(ww + 16, 3.6))[..., None] * [0.39, 0.51, 0.46]
    yy -= 3.87 * G(yy + 46, 9) * G(ww + 15, 16)
    xx += side * 1.21 * G(yy + 41, 6.8) * G(ww + 15, 8.3)
    # A base avança para a mandíbula, com contorno arredondado.
    ww += 3.21 * G(yy + 41.9, 9.81) * G(ww + 13.76, 11.92)
    xx -= side * 1.38 * G(yy + 38, 8.91) * G(ww + 17, 9.76) * apoio
    xx += side * 0.84 * G(yy + 33, 7.6) * G(ww + 27, 9.33) * apoio
    yy += 1.72 * G(yy + 43, 8.9) * smooth(-13, -4, ww)
    col += (G(yy + 27, 6.21) * G(ww + 18, 5.56))[..., None] * ([0.481, 0.105, 0.046] - col) * 0.77
    col += (G(yy + 22, 4.6) * G(ww + 12, 3.7))[..., None] * [0.189, 0.061, 0.031]
    xx += side * 1.43 * G(yy + 40, 8.72) * G(ww + 24, 7.67) * apoio
    for _ in range(33):
        pts[1:-1] += (
            0.17
            * smooth(-25, -37, yy[1:-1])[..., None]
            * (
                pts[:-2]
                + pts[2:]
                + np.roll(pts[1:-1], 1, 1)
                + np.roll(pts[1:-1], -1, 1)
                - 4 * pts[1:-1]
            )
        )
    # Separar a dobra interna do trago pelo sulco da concha.
    xx -= side * 1.08 * G(yy + 22, 4.33) * G(ww + 13, 4.26) * apoio
    xx -= side * 1.96 * G(yy + 42, 5.93) * G(ww + 5, 5.57)
    xx += side * 1.33 * G(yy + 40, 7.18) * G(ww + 16, 7.32) * apoio
    col *= 1 - (G(yy + 28, 2.39) * G(ww + 15, 4.16))[..., None] * [0.41, 0.54, 0.59]
    # Aparar o ponto de encontro do trago, com entrada arredondada.
    xx -= side * 1.93 * G(yy + 22, 3.96) * G(ww + 14, 3.7) * apoio
    xx += side * 0.74 * G(yy + 20, 6.33) * G(ww + 15, 5.71) * apoio
    xx += side * 1.13 * G(yy + 37, 8.39) * G(ww + 23, 8.26) * apoio
    yy += 3.32 * smooth(-31, -44, yy) * smooth(-16, -4, ww)
    xx -= side * 3.67 * smooth(-31, -42, yy) * smooth(-15, -4, ww)
    ww += 1.82 * G(ww + 13, 5.76) * G(yy + 37, 6.36)
    col += (G(yy + 26, 6.13) * G(ww + 18, 6.14))[..., None] * ([0.593, 0.135, 0.073] - col) * 0.8
    col *= 1 - (G(yy + 30, 2.26) * G(ww + 14, 3.53))[..., None] * [0.27, 0.41, 0.37]
    col += (G(yy + 21, 5.19) * G(ww + 11, 4.66))[..., None] * [0.179, 0.078, 0.051]
    yy -= 1.26 * G(yy + 44, 8.3) * G(ww + 17, 10)
    # Conservar a curvatura do bordo ao girar a cabeça.
    for _ in range(50):
        pts[1:-1] += (
            0.17
            * smooth(-24, -37, yy[1:-1])[..., None]
            * (
                pts[:-2]
                + pts[2:]
                + np.roll(pts[1:-1], 1, 1)
                + np.roll(pts[1:-1], -1, 1)
                - 4 * pts[1:-1]
            )
        )
    yy -= 1.91 * G(yy + 46, 8.6) * G(ww + 16, 10.5)
    ww += 1.67 * G(yy + 41, 7.11) * G(ww + 12, 9.14)
    xx += side * 0.81 * G(yy + 41, 7.6) * G(ww + 17, 8.84) * apoio
    col *= 1 - (G(yy + 45, 3.34) * G(ww + 9, 5.11))[..., None] * [0.17, 0.27, 0.26]
    # Reconstruir o interior da concha em coordenadas do perfil.
    # O limite segue a anti-hélice e o trago sobrepõe a entrada.
    U, V = ww + 17.61, yy + 24
    borda = np.sqrt(((U - 1.35 - 0.16 * V - 0.037 * V**2) / 8.41) ** 2 + (V / 10.49) ** 2)
    interior = smooth(1.04, 0.86, borda)
    cartilagem = G(borda - 1.29, 0.315) * smooth(1, -7, U)
    trago = G(U - 7.78, 4.56) * G(V - 1.1, 5.6)
    limite = smooth(1.87, 1.11, borda) * smooth(55, 65, side * xx) * frente
    plano = 68.34 - 0.51 * U - 0.013 * V + 1.14 * cartilagem - 3.31 * interior + 6.48 * trago
    xx += side * 0.73 * limite * (plano - side * xx)
    cor = np.array([0.872, 0.293, 0.159]) + cartilagem[..., None] * [0.076, 0.048, 0.032]
    cor = cor - interior[..., None] * [0.372, 0.169, 0.096] + trago[..., None] * [0.63, 0.293, 0.174]
    col += limite[..., None] * (cor - col) * 0.91
    col *= 1 - (G(yy + 44, 3.7) * G(ww + 9, 7.7))[..., None] * [0.29, 0.41, 0.42]
    # O canal continua abaixo do trago e termina antes do lóbulo.
    col *= 1 - (G(U - 3.1, 3.51) * G(V + 5.09, 2.67) * apoio)[..., None] * [0.38, 0.55, 0.51]
    xx += side * 1.51 * G(U + 5, 6.72) * G(V + 10, 5.2) * apoio
    yy += 1.11 * G(yy + 46.4, 4.9) * G(ww + 16, 6.76)
    for _ in range(57):
        pts[1:-1] += (
            0.169
            * smooth(-27, -37, yy[1:-1])[..., None]
            * (
                pts[:-2]
                + pts[2:]
                + np.roll(pts[1:-1], 1, 1)
                + np.roll(pts[1:-1], -1, 1)
                - 4 * pts[1:-1]
            )
        )
    yy -= 2.23 * G(yy + 45, 8.31) * G(ww + 15, 12.7)
    # Encaixe abaulado da extremidade do lóbulo.
    peso = smooth(-27, -38, yy) * smooth(-32, -19, ww) * smooth(52, 63, side * xx)
    xx += (
        side
        * peso
        * (75.64 - 0.067 * (ww + 15.3) ** 2 - 0.053 * (yy + 38.76) ** 2 - side * xx)
        * 0.39
    )
    yy += 3.71 * smooth(-32, -46, yy) * smooth(-16, -5, ww)
    ww += 3.55 * G(yy + 41, 7.4) * G(ww + 14, 6.72) * apoio
    col += peso[..., None] * ([0.908, 0.322, 0.197] - col) * 0.77
    col *= 1 - (G(yy + 44, 4.71) * G(ww + 5, 6.4))[..., None] * [0.38, 0.54, 0.47]
    col *= 1 - (G(yy + 29, 2.81) * G(ww + 12, 3.87))[..., None] * [0.31, 0.47, 0.43]
    # Acabamento da junção do lóbulo com a bochecha.
    volta = G(yy + 44, 6.3) * G(ww + 12, 9.35) * apoio
    xx += side * 2.81 * volta
    yy -= 1.7 * volta
    ww -= 1.3 * volta
    xx += side * 0.8 * G(yy + 29, 4.5) * G(ww + 22, 5.66) * apoio
    col += volta[..., None] * [0.114, 0.046, 0.037]
    for _ in range(47):
        pts[1:-1] += (
            0.17
            * smooth(-29, -38, yy[1:-1])[..., None]
            * (
                pts[:-2]
                + pts[2:]
                + np.roll(pts[1:-1], 1, 1)
                + np.roll(pts[1:-1], -1, 1)
                - 4 * pts[1:-1]
            )
        )
    # Unir o verso e a frente do lóbulo numa superfície convexa.
    dx, dy, dw = side * xx - 65.83, yy + 37.38, ww + 14.1
    d = np.sqrt((dx / 9.29) ** 2 + (dy / 13.15) ** 2 + (dw / 14.36) ** 2)
    t = smooth(-27, -42, yy) * smooth(39, 48, side * xx) * smooth(-34, -24, ww)
    f = 1 + t * (1 / np.maximum(0.64, d) - 1) * 0.87
    xx[:] = side * (65.83 + dx * f)
    yy[:] = -37.38 + dy * f
    ww[:] = -14.1 + dw * f
    col += t[..., None] * ([0.83, 0.281, 0.158] - col) * 0.73
    col *= 1 - (G(ww + 6.2, 3.93) * G(yy + 41, 6.53))[..., None] * [0.32, 0.42, 0.49]
    for _ in range(54):
        pts[1:-1] += (
            0.16
            * t[1:-1, ..., None]
            * (
                pts[:-2]
                + pts[2:]
                + np.roll(pts[1:-1], 1, 1)
                + np.roll(pts[1:-1], -1, 1)
                - 4 * pts[1:-1]
            )
        )
    yy += smooth(-31, -43, yy) * smooth(65, 49, side * xx) * 4.21
    xx += side * 1.57 * G(yy + 36, 8.31) * G(ww + 24, 7.76) * apoio
    col += t[..., None] * [0.057, 0.039, 0.017]
    yy -= 0.81 * G(ww + 9, 6.4) * G(yy + 41, 6.3)
    xx += side * 0.82 * G(ww + 26, 8.23) * G(yy + 34, 8.4) * apoio
    col *= 1 - (G(ww + 12.12, 3.51) * G(yy + 29.93, 2.88))[..., None] * [0.19, 0.34, 0.35]
    # Continuação da hélice para trás da concha.
    sulco = G(ww + 34 - 0.49 * (-yy - 24), 2.35) * G(yy + 29, 11.31) * apoio
    xx -= side * 1.71 * sulco
    col *= 1 - sulco[..., None] * [0.31, 0.44, 0.51]
    xx -= side * 1.36 * G(ww + 17, 8.51) * G(yy + 23, 11.3) * apoio
    ww -= 2.39 * G(yy + 34, 10.31) * G(ww + 30, 8.33)
    crista = G(ww + 28 + 0.64 * (yy + 32), 2.86) * G(yy + 31, 9.21) * smooth(63, 72, side * xx)
    xx += side * 1.03 * crista
    col += crista[..., None] * [0.149, 0.094, 0.062]
    col *= 1 - (G(ww + 24.4 + 0.64 * (yy + 32), 1.88) * G(yy + 31, 8.47) * smooth(63, 72, side * xx))[
        ..., None
    ] * [0.27, 0.37, 0.4]
    xx += side * 0.96 * G(ww + 26, 8.12) * G(yy + 36, 6.83) * apoio
    # A borda anterior se abre em leque para encontrar a têmpora e o trago.
    raiz = smooth(-23, -6, ww) * smooth(-46, -31, yy)
    ww += 3.6 * raiz * smooth(71, 53, side * xx)
    xx += side * raiz * (2.97 * G(yy + 21, 13) - 1.34 * G(yy + 12, 5))
    ww += raiz * (1.81 * G(yy + 12, 5) - 1.85 * G(yy + 25, 6))
    # Arredondar o lóbulo junto ao maxilar e prolongar a hélice posterior.
    base = smooth(-23, -43, yy)
    yy += base * (0.56 + 0.36 * G(ww + 15, 7))
    ww += base * (0.11 * (ww + 19) + 0.77)
    xx -= side * base * (1.08 + 2.51 * smooth(-23, -8, ww))
    ww += 0.76 * smooth(-22, -40, ww) * G(yy + 26, 15)
    xx -= side * 1.45 * G(ww + 34, 8) * G(yy + 11, 9)
    col += raiz[..., None] * 0.58 * ([0.73, 0.25, 0.153] - col)

    # Trago e recorte da cavidade anterior.
    fossa = G(ww + 18.78, 5.85) * G(yy + 24.58, 8.2) * smooth(56, 65, side * xx)
    xx -= side * 2.31 * fossa
    col *= 1 - fossa[..., None] * [0.24, 0.39, 0.36]
    xx += side * 0.87 * G(ww + 11.62, 5.68) * G(yy + 23.2, 5.2)
    xx -= side * 1.1 * G(ww + 9.72, 4.62) * G(yy + 14.8, 4.14)

    curva = G(ww + 16.1, 7.1) * G(yy + 29.1, 5.08) * smooth(57, 66, side * xx)
    xx -= side * 1.23 * curva
    col *= 1 - curva[..., None] * [0.29, 0.41, 0.43]
    xx -= side * 1.45 * G(yy + 18.9, 11) * G(ww + 5.67, 5.82)
    yy += 1.17 * G(ww + 28, 10) * G(yy + 3, 9)

    canal = G(ww + 16.71, 4.21) * G(yy + 28.32, 5.3) * smooth(53, 62, side * xx)
    col *= 1 - canal[..., None] * [0.46, 0.58, 0.55]
    col += G(ww + 11.61, 4.63)[..., None] * G(yy + 23.5, 6.14)[..., None] * [0.127, 0.06, 0.032]
    xx += side * 0.43 * G(ww + 10.63, 6.21) * G(yy + 23, 6.71)
    z.grid("Orelha" + str(side), pts, "Pele", True, col=col, flip=side < 0)


def ajustar(name, pts, col, material):
    # O acetato e os pinos já estão na posição final. Nunca aplicar as projeções da face.
    if material in ("Armação", "Aço"):
        return pts, col
    # A pupila acompanha a rotação do globo. O reflexo da janela
    # incide no quadrante superior direito de ambas as córneas.
    if name.startswith("Pupila"):
        pivot = pts.mean(axis=(0, 1))
        pts = pivot + (pts - pivot) * [0.887, 0.89, 1]
    elif name.startswith("Brilho"):
        pivot = pts.mean(axis=(0, 1))
        pts = pivot + (pts - pivot) * [1.34, 1.26, 1] + [3.56, 0.08, 0.07]
    pts, col = modelar_peca(name, pts, col, material)
    x, y, w = pts.transpose(2, 0, 1)
    if not name.startswith(("Orelha", "Pescoco")):
        acabamento.perfil(name, x, y, w, col)
    if name == "Rosto":
        if expressao in ("sorriso", "esforco"):
            # Manter a órbita estável quando a boca abre. Os anéis do
            # sorriso mudam de latitude e movem o suporte da pálpebra.
            bx, by, bw = superficies["repouso"][0].transpose(2, 0, 1)
            orbita = (
                smooth(10, 20, abs(bx)) * smooth(51, 38, abs(bx)) * smooth(24, 53, bw) * G(by + 9, 17)
            )
            y += orbita * (by - y)
            x += orbita * (bx - x)
            w += orbita * (bw - w)
            malar = G(abs(x) - 25.3, 15.34) * G(y + 11.6, 8.3) * smooth(32, 54, w)
            w += 3.19 * malar
            maca = G(abs(x) - 37, 15) * G(y + 33, 17) * smooth(29, 55, w)
            if expressao == "sorriso":
                y += 2.67 * maca
                w += 1.24 * maca
        if expressao == "susto":
            # Relaxar as linhas do sorriso além da boca aberta.
            faixa = smooth(19.3, 28, abs(x)) * G(y + 47, 9.1) * smooth(12, 42, w)
            for _ in range(120):
                w += 0.19 * faixa * (np.roll(w, 1, 0) + np.roll(w, -1, 0) - 2 * w)
        if expressao in ("repouso", "piscar"):
            # O fundo da boca já está recolhido no repouso, para que a
            # abertura dos lábios revele os dentes desde o início do gesto.
            peso = smooth(27, 14, abs(x[65:67])) * smooth(47, 65, w[65:67])
            w[65:67] += peso * (66.6 - 0.015 * x[65:67] ** 2 - w[65:67])
            col[65:67] *= 1 - peso[..., None] * 0.63
            # Ambas as margens externas do lábio recebem o mesmo tom de contato.
            linha = (y[64] + y[67]) * 0.5
            zona = smooth(32, 24, abs(x)) * smooth(40, 67, w)
            orla = G(y - linha, 1.02) * zona
            col += orla[..., None] * ([0.294, 0.054, 0.028] - col) * 0.84
            col += (G(y - linha + 2.68, 1.87) * zona * G(x, 17))[..., None] * [0.045, 0.019, 0.014]
            # O relevo do lábio se distribui pelas duas fileiras externas.
            w += (
                (0.21 * G(y - linha + 3.61, 3.33) - 0.51 * G(y - linha + 1.27, 2.47))
                * zona
                * G(x, 18)
            )
            col += (
                (G(y - linha + 3.49, 3.01) * zona * G(x, 14))[..., None]
                * ([0.98, 0.314, 0.214] - col)
                * 0.8
            )
            col *= 1 - (G(y - linha, 1.53) * zona)[..., None] * [0.054, 0.095, 0.078]
            y -= 0.32 * G(y + 51, 9) * G(x, 18) * smooth(39, 62, w)
            col *= 1 - (G(y - linha + 1.8, 1.22) * zona * G(x, 20))[..., None] * [0.206, 0.314, 0.338]
            y -= 1.48 * G(x - 29, 10.79) * G(y + 48, 9) * smooth(39, 59, w)
            y += 0.34 * G(x + 28, 14.1) * G(y + 48, 9) * smooth(39, 59, w)
            # A comissura acompanha a curvatura da maçã.
            w += 1.71 * G(x - 28, 9.86) * G(y + 48, 7.93) * smooth(39, 59, w)
            x += 0.71 * G(x - 21, 8.56) * G(y + 46, 8.13) * smooth(39, 59, w)
        # Modelar a cor dos dois lábios sem a faixa clara da luz frontal.
        a = abs(x)
        frente = smooth(37, 65, w)
        col *= 1 - (G(y + 44.7, 5.33) * G(x, 18.6) * frente)[..., None] * [0.293, 0.342, 0.327]
        col *= 1 - (G(y + 56.61, 4.52) * G(x, 21.64) * frente)[..., None] * [0.131, 0.17, 0.169]
        col += (G(y + 56.33, 1.53) * G(x, 10.4) * frente)[..., None] * [0.029, 0.014, 0.01]
        col *= 1 - (G(y + 30.1, 4.03) * G(a - 33, 17.1) * frente)[..., None] * [0.121, 0.176, 0.167]
        col *= 1 - (G(y + 18.4, 5.39) * G(a - 27, 13.62) * frente)[..., None] * [0.065, 0.116, 0.134]
        col *= 1 - (G(y + 67.6, 7.23) * G(x, 17.1) * frente)[..., None] * [0.091, 0.108, 0.116]
        col *= 1 - (G(y + 42.3, 4.68) * G(a - 32, 6.5) * frente)[..., None] * [0.143, 0.19, 0.191]
        col *= 1 - (G(y + 22, 6.38) * G(a - 33, 16.31) * frente)[..., None] * [0.033, 0.062, 0.061]
        if expressao in ("repouso", "piscar"):
            comissura = G(a - 30.77, 4.86) * G(y + 45.96, 4.3) * frente
            col += comissura[..., None] * ([0.61, 0.231, 0.136] - col) * 0.57
            col += (G(x - 30, 5.4) * G(y + 48, 4.3) * frente)[..., None] * [0.068, 0.025, 0.015]
        superficies[expressao] = pts, col
    elif name.startswith("Globo"):
        nasal = G(abs(x) - 13, 6)
        col *= 1 - (G(y - 1.5, 6.32) + 0.69 * nasal)[..., None] * [0.37, 0.346, 0.31]
        col *= [0.935, 0.965, 0.983]
    elif name.startswith("Pálpebra"):
        # Dissolver a margem externa na superfície já transformada do rosto.
        pele, cor = superficies[expressao]
        i, j = np.indices(w.shape)
        borda = smooth(10, 27, i)
        borda += (1 - borda) * smooth(30, 42, abs(j - 45)) * smooth(1, 7, i)
        base = z.testa(pele, x, y)
        w += borda * np.maximum(0, base - 0.18 - w) * smooth(13, 20, np.abs(x))
        if name.startswith("Pálpebra-1"):
            w -= 0.27 * G(i - 15, 5) * G(j - 45, 24)
        w += (
            smooth(14, 19, np.abs(x)) * smooth(2, 8, i) * (1 - borda) * np.maximum(0, base + 0.19 - w)
        )
        w += G(i - 10, 5) * G(j - 45, 24) * 0.28
        w -= smooth(24, 36, i) * 0.36
        if name.startswith("Pálpebra-1"):
            w -= 0.87 * G(i - 14, 6.1) * smooth(16, 34, abs(j - 45))
            w += 0.19 * G(i - 9, 7.13) * G(j - 45, 31)
        pigmento = np.stack([z.testa(pele, x, y, cor[..., k]) for k in range(3)], -1)
        col += smooth(2, 10, i)[..., None] * (pigmento - col)
        if name.startswith("Pálpebra-1"):
            col *= 1 - (G(i - 11, 6.82) * G(j - 45, 29))[..., None] * [0.012, 0.037, 0.026]
            w += 0.12 * G(i - 13, 6.1) * G(j - 45, 29)
            w -= smooth(11, 22, i) * 0.38
            # A maçã sobe com o sorriso. Encurtar a dobra à medida que a
            # margem inferior avança, preservando o contato com a córnea.
            if expressao in ("sorriso", "esforco"):
                w -= 1.63 * G(j - 45, 34)
                w -= 2.56 * smooth(18, 32, abs(j - 45)) * smooth(1, 7, i)
                apoio = base + 3.54 * G(j - 45, 19.33) * G(i - 5, 9.1) - 0.36
                w += smooth(6, 16, i) * smooth(25, 19, i) * (apoio - w)
        if name.startswith("Pálpebra-1") and expressao == "susto":
            w += 0.09 * G(i - 12, 8.36) * G(j - 45, 31)
        if expressao == "susto" or (expressao == "piscar" and name.startswith("Pálpebra-1")):
            apoio = smooth(14, 27, i)
            w += 0.53 * apoio * (base - 0.22 - w)
        if name.startswith("Pálpebra1") and expressao == "piscar":
            w += 1.77 * G(i - 14, 8.3) * G(j - 45, 26)
        if name.startswith("Pálpebra1"):
            w += 0.21 * G(i - 10, 5) * G(abs(x) - 33, 7)
        col *= 1 - (G(np.abs(x) - 12.44, 2.92) * G(y + 7, 6.4))[..., None] * [0.39, 0.51, 0.48]
        # Transição tangente da dobra para a superfície orbital.
        transicao = smooth(10, 25, i) * smooth(36, 26, i) + smooth(21, 36, abs(j - 45)) * smooth(
            4, 12, i
        )
        if name.startswith("Pálpebra-1"):
            w -= 0.14 * smooth(13, 22, i) * np.minimum(1, transicao) * np.maximum(0, w - base)
        # Fazer o retorno da dobra tangenciar a órbita.
        faixa = smooth(13, 26, i) * smooth(15, 20, abs(x))
        if name.startswith("Pálpebra-1"):
            w += faixa * 0.81 * (base - 0.06 - w)
        else:
            w += faixa * 0.31 * (base - 0.06 - w)
        if name.startswith("Pálpebra-1"):
            # Estender a faixa de contato sob o globo até os dois cantos.
            w += 0.47 * G(i - 11, 5.39) * G(abs(j - 45) - 20, 10.21)
            if expressao == "susto":
                w += smooth(9, 17, i) * 0.76 * (base - 0.21 - w)
                w -= 0.26 * G(i - 10, 3.83)
        else:
            w -= 0.44 * G(i - 13, 5.66) * smooth(11, 27, abs(j - 45))
    # Manter a superfície de apoio local das pálpebras independente
    # da transformação final, compartilhada por todas as peças.
    pts = pts.copy()
    acabamento.projetar(name, *pts.transpose(2, 0, 1), col, expressao)
    if expressao in ("repouso", "fala"):
        x, y, w = pts.transpose(2, 0, 1)
        # Acompanhar a curva do globo até o contato com a pálpebra inferior.
        if name.startswith(("Globo", "Íris", "Pupila", "Brilho")):
            w += smooth(-7, -12, y) * G(abs(x) - 26, 10) * 0.08
            if name.startswith("Globo"):
                w += smooth(-6, -12, y) * smooth(30, 36, abs(x)) * G(abs(x) - 36, 3.9) * 0.71
        if name.startswith("Pálpebra-1"):
            i = np.indices(y.shape)[0]
            w -= G(i - 11, 6.54) * G(abs(x) - 26, 13) * 2.55
            y += G(i - 6, 5.71) * G(abs(x) - 26, 10) * 1.03
        if name.startswith("Pálpebra1"):
            i = np.indices(y.shape)[0]
            w -= smooth(16, 36, i) * 2.23
    x, y, w = pts.transpose(2, 0, 1)
    if name == "Rosto":
        frontal.face(x, y, w, col, expressao)
        # Transição do ramo da mandíbula para a base do queixo.
        angulo = G(w + 18, 32) * G(y + 59, 24)
        x *= 1 + 0.039 * angulo
        y -= 3.08 * angulo * smooth(12, 42, abs(x))
        y += 0.096 * (62 - w) * smooth(-73, -86, y) * smooth(-14, 26, w)
        w += 0.85 * G(y + 76, 9) * G(w - 66, 13)
        w -= 0.29 * G(y + 62, 8) * smooth(48, 68, w)
        w += 2.45 * G(y + 71, 12) * G(abs(x) - 20, 11) * smooth(34, 59, w)
        # Amortecer a mudança de inclinação abaixo do lóbulo.
        apoio = G(w + 33, 18) * G(y + 56, 15) * smooth(17, 40, abs(x))
        for _ in range(10):
            for eixo in (0, 1):
                vizinhos = np.roll(pts, 1, eixo) + np.roll(pts, -1, eixo)
                pts += 0.22 * apoio[..., None] * (vizinhos - 2 * pts)
        testa = smooth(42, 60, w) * G(y - 18.9, 9.1) * smooth(49, 35, abs(x))
        col += 0.79 * testa[..., None] * ([0.78, 0.298, 0.177] - col)
        if expressao in ("susto", "sorriso", "esforco", "fala"):
            frontal.atuar(name, pts, testas["repouso"], expressao)
        testas[expressao] = pts
    elif name.startswith("Orelha"):
        # Hélice, concha e trago em coordenadas locais do pavilhão.
        lado = np.sign(x)
        topo = G(y + 7, 15) * smooth(-16, -37, w)
        lobulo = smooth(-29, -46, y)
        trago = G(w + 11, 6.1) * G(y + 22, 6.9)
        concha = G(w + 21, 6) * G(y + 23, 8)
        arco = G(w + 29 - 0.061 * (y + 21) ** 2, 3.0) * G(y + 21, 10.4)
        x += lado * (-1.13 * topo - 2.33 * trago + 0.83 * arco + 1.07 * concha)
        x -= lado * 1.19 * lobulo
        w += 0.088 * (-17 - w) * lobulo
        y -= 1.44 * lobulo
        w -= 0.58 * lobulo - 1.12 * topo
        col *= 1 + (0.12 * concha - 0.052 * topo - 0.25 * trago)[..., None]
        # A sombra da concha contorna o trago e termina acima do lóbulo.
        sulco = G(w + 15 - 0.069 * (y + 22) ** 2, 1.72) * G(y + 22, 8.5)
        borda = G(w + 37 - 0.045 * (y + 15) ** 2, 2.21) * G(y + 15, 13)
        col *= 1 - (0.19 * sulco + 0.16 * borda)[..., None] * [1, 1.13, 1.09]
        col += (0.152 * lobulo + 0.106 * arco)[..., None] * [1, 0.385, 0.248]
        # Desenhar o retorno da cartilagem dentro da concha, inclusive
        # nos ângulos em que o relevo da dobra não recebe luz direta.
        altura = y + 22.6
        limite = -15.6 + 0.049 * altura**2
        abertura = smooth(-34, -29, y) * smooth(-8, -13, y)
        cavidade = smooth(-29, -23, w - 0.07 * (y + 25) ** 2) * smooth(limite + 1.8, limite - 1, w)
        cavidade *= abertura
        fossa = G(w - limite, 1.46) * abertura
        antelice = G(w + 26 - 0.07 * (y + 25) ** 2, 1.5) * abertura
        luz = G(w + 20, 6) * G(y + 26, 7)
        col += cavidade[..., None] * ([0.416, 0.096, 0.048] - col) * 0.91
        col += (0.062 * luz + 0.193 * trago)[..., None] * [1, 0.32, 0.19]
        col *= 1 - (0.58 * fossa + 0.42 * antelice)[..., None]
        w += 1.16 * trago
        x -= lado * 0.11 * fossa
        col *= [1.079, 0.974, 1.025]
        # Suavizar o encontro do trago com a raiz. A grade é periódica
        # apenas na direção angular. Não mover os polos nem a hélice.
        peso = 0.185 * G(w + 12, 7) * G(y + 22, 12) * smooth(58, 67, abs(x))
        peso[[0, -1]] = 0
        for _ in range(14):
            vizinhos = np.roll(pts, 1, 0) + np.roll(pts, -1, 0)
            vizinhos += np.roll(pts, 1, 1) + np.roll(pts, -1, 1)
            pts += peso[..., None] * (vizinhos - 4 * pts)
    elif name.startswith("Sobrancelha"):
        frontal.pelos(x, y, w, col, testas[expressao], expressao)
    elif name.startswith(("Globo", "Íris", "Pupila", "Brilho", "Pálpebra")):
        if expressao in ("susto", "sorriso", "esforco", "fala"):
            frontal.atuar(name, pts, olhos_neutros[name], expressao)
        else:
            frontal.olhos(name, x, y, w, col, expressao)
            if expressao == "repouso":
                olhos_neutros[name] = pts.copy()
    if name == "Rosto" or name.startswith("Dentes"):
        frontal.labio(pts, expressao)
        if expressao in ("sorriso", "esforco"):
            x, y, w = pts.transpose(2, 0, 1)
            a = abs(x)
            sorriso = expressao == "sorriso"
            linha = (-49.7 + 0.0092 * a**2) if sorriso else (-46.2 - 0.004 * a**2)
            # A mandíbula desce com a arcada inferior. Os dentes superiores
            # mantêm o apoio junto ao nariz durante a abertura.
            if name.startswith("Dentes") and not sorriso:
                y -= 1.07 + 2.19 * G(a, 18.6)
            abertura = smooth(44, 58, w) * smooth(38, 26, a) * smooth(-82, -60, y)
            abertura *= smooth(linha + 5, linha - 4, y)
            y -= abertura * (2.04 if sorriso else 3.65 + 1.86 * smooth(7, 23, a))
            if not sorriso:
                y -= 1.84 * G(a, 13) * G(y + 43.7, 7.1) * smooth(41, 63, w)
        if name == "Rosto" and expressao in ("sorriso", "esforco"):
            # Apertar os cantos, acompanhando o plano dos dentes.
            x, y, w = pts.transpose(2, 0, 1)
            canto = G(abs(x) - 26, 8) * smooth(35, 57, w)
            centro = -43.37 if expressao == "sorriso" else -49.05
            y -= 0.25 * (y - centro) * canto * G(y - centro, 9)
            w -= (1.51 + 2.03 * smooth(0, 18, x)) * canto * G(y - centro, 9)
        if name == "Rosto" and expressao in ("sorriso", "esforco", "fala"):
            # Recuar o fundo da boca primeiro junto aos incisivos. Na
            # interpolação, as laterais só abrem depois do centro.
            x, y, w = pts[65:67].transpose(2, 0, 1)
            centro, curva, largura, inferior, superior = {
                "esforco": (50.7, 0.0068, 22.6, 4.35, -2.47),
                "sorriso": (53.1, 0.0057, 23.3, 3.15, -3.71),
                "fala": (54.7, 0.0142, 15.5, 2.4, -4.8),
            }[expressao]
            zona = smooth(30, 46, w) * smooth(largura + 4.4, largura, abs(x))
            # O fundo recua primeiro junto ao lábio superior. A pequena
            # inclinação deixa o esmalte aparecer da raiz para a borda.
            rampa = np.array([[inferior], [superior]])
            fundo = centro + curva * x**2 + rampa * G(x, 21)
            if expressao == "esforco":
                fundo -= 0.82 * G(x, 2.1)
            w += zona * (fundo - w)
        if name.startswith("Dentes") and expressao in ("sorriso", "esforco"):
            # A arcada deve acompanhar a profundidade da boca dos incisivos
            # até os caninos, inclusive na vista oblíqua.
            x, y, w = pts.transpose(2, 0, 1)
            x += 0.18 + 0.71 * smooth(4, 23, abs(x))
            a = abs(x)
            if expressao == "sorriso":
                w += 1.52 + 8.87 * smooth(9, 27, a) - 2.27 * smooth(21, 27, a)
                y += 1.08 * smooth(9, 25, a)
            else:
                w += 2.32 + 3.55 * smooth(11, 24, a) + 0.53 * smooth(4, 19, x)
                w -= 4.88 * smooth(18, 25, a) + 1.15 * G(a - 23, 2.4)
    return pts, col


superficies = {}
testas = {}
olhos_neutros = {}


def modelar_peca(name, pts, col, material):
    x, y, w = pts.transpose(2, 0, 1)
    if name.startswith("Dentes"):
        topo = name == "Dentes1"
        if expressao in ("sorriso", "esforco"):
            y += (-7.06 if topo else 8.94) + (0.0041 if expressao == "sorriso" else -0.0114) * x * x
            w += 19.75
        elif expressao in ("repouso", "piscar"):
            # As arcadas permanecem próximas da face interna dos lábios.
            w += 11.55 + 0.86 * G(abs(x) - 14, 7.3)
            y += -9.74 if topo else 5.97
        elif expressao == "fala":
            # A borda dos incisivos superiores continua visível ao falar.
            y += -6.75 if topo else 2.02
            w += 19.76 if topo else 18.24
        # Alinhar os incisivos na transição entre arcadas. O peso das
        # chaves desloca a borda de contato junto com os cantos da boca.
        if expressao == "sorriso":
            y -= 2.91 * G(x, 18) + 0.84
            w -= smooth(18, 28, np.abs(x)) * 2.23
            w += 1.61 * G(abs(x) - 14, 6.7)
        if expressao == "esforco":
            y += 2.11 * G(x, 12) - 0.0012 * x * x
        if expressao in ("repouso", "piscar"):
            sulco = G(np.sin(x * 0.389), 0.147)
            col *= 1 - sulco[..., None] * [0.119, 0.128, 0.133]
            col *= np.array([0.894, 0.847, 0.794]) if topo else np.array([0.69, 0.625, 0.581])
        if expressao == "esforco":
            y += 1.01
            w -= 0.49
        return pts, col
    if name.startswith("Orelha"):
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
                for _ in range(16):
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
        if material == "Pele" and col is not None and name != "Pescoco":
            cor = np.array(z.rgba("f3ae8b")[:3])
            col = 0.47 * col + 0.53 * cor
            if name == "Rosto":
                # O pigmento da borda ocupa ambos os anéis para não serrilhar a linha labial.
                for linha in (60, 61, 62, 63, 64, 67, 68, 69, 70, 71, 72, 73):
                    escuro = (smooth(31.5, 27, a[linha]) * smooth(45, 62, w[linha]))[:, None]
                    peso = 0.52 * G(linha - 65.7, 5.54)
                    col[linha] += escuro * peso * (np.array([0.118, 0.025, 0.015]) - col[linha])

                cor_boca = smooth(32, 26, a[65:67]) * smooth(16, 41, w[65:67])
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
        w -= 6.17
    if expressao in ("sorriso", "esforco") and name.startswith(("Globo", "Brilho", "Pupila", "Íris")):
        w -= 2.83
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
    # Uma esfera mais fina elimina os segmentos visíveis no contato do
    # globo com a pálpebra. Só a cabeça de giro livre usa esta resolução.
    construir = z.ball

    def esfera(name, p, r, material, R=None, n=32):
        return construir(name, p, r, material, R, 112 if name.startswith("Globo") else n)

    grade_original = z.grid

    def grade(name, pts, material, *args, **kwargs):
        if name.startswith("Sobrancelha"):
            # Duas amostras por intervalo evitam serrilhado nas fibras finas.
            def adensar(a):
                for eixo in (0, 1):
                    a = np.moveaxis(a, eixo, 0)
                    b = np.empty((2 * len(a) - 1, *a.shape[1:]), dtype=a.dtype)
                    b[::2] = a
                    b[1::2] = (a[:-1] + a[1:]) * 0.5
                    a = np.moveaxis(b, 0, eixo)
                return a

            pts = adensar(pts)
            kwargs["col"] = adensar(kwargs["col"])
        return grade_original(name, pts, material, *args, **kwargs)

    z.grid = grade
    z.ball = esfera
    try:
        z.modelar()
    finally:
        z.ball = construir
        z.grid = grade_original


def preparar_repouso():
    # Blender pode manter a última chave criada com peso 1. A luz difusa
    # e os pesos iniciais do GLB precisam partir da malha neutra.
    for objeto in z.allmesh.values():
        if objeto.data.shape_keys:
            for chave in list(objeto.data.shape_keys.key_blocks)[1:]:
                chave.value = 0
    z.bpy.context.view_layer.update()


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
        (-104, 24.1, 3, 0.63),
        (-96, 25.3, 3.4, 0.58),
        (-92, 25.5, 3.8, 0.43),
        (-86, 25.35, 4.6, 0.31),
        (-80, 27.5, 3.94, 0.318),
        (-75, 29.16, 3.14, 0.362),
        (-70, 31.1, 3.04, 0.391),
        (-64, 31.71, 2, 0.32),
        (-53, 33, 2, 0.23),
    ]
    pts = np.array(
        [
            np.stack([r * np.sin(t), np.full_like(t, y), r * 1.224 * np.cos(t) + offset], -1)
            for y, r, offset, _ in rows
        ]
    )
    # Curva posterior tangente ao occipital. Interpolar a nuca até a gola
    # sem deslocar a borda anterior, já ajustada ao maxilar.
    nuca = smooth(0, -1, np.cos(t))[None, :]
    perfil = np.array([-15.2, -16.5, -19.2, -21.6, -25.24, -29.46, -33.71, -38.31, -43.18, -44.61])
    pts[..., 2] += nuca * (perfil - pts[:, 32, 2])[:, None]
    # A nuca se alarga gradualmente em direção ao apoio posterior do maxilar.
    raio_nuca = np.array([23.0, 24.1, 25.3, 25.5, 26.15, 27.61, 29.3, 31.67, 34.03, 35.65])
    pts[..., 0] += (
        smooth(14, -5, pts[..., 2])
        * smooth(-22, -7, pts[..., 2])
        * (raio_nuca - np.array([r for _, r, _, _ in rows]))[:, None]
        * np.sin(t)
    )
    pts[..., 2] += (
        2.11
        * G(pts[..., 1] + 69, 10.2)
        * smooth(-2, -19, pts[..., 2])
        * smooth(12, 26, abs(pts[..., 0]))
    )
    cor = np.broadcast_to(np.array(z.rgba("ce8668")[:3]), pts.shape).copy()
    cor *= np.array([tom for _, _, _, tom in rows])[:, None, None]
    dorso = np.array([0.19, 0.29, 0.33, 0.35, 0.37, 0.38, 0.41, 0.47, 0.58, 0.59])
    tom_nuca = dorso[:, None, None] * [1, 0.401, 0.232]
    cor += (smooth(13, -24, pts[..., 2]) * smooth(-99, -72, pts[..., 1]))[..., None] * (
        tom_nuca - cor
    )

    # Interpolar os anéis para manter o contorno contínuo durante o giro.
    def interpolar_aneis(v):
        p = np.pad(v, ((1, 1), (0, 0), (0, 0)), mode="edge")
        meio = (9 * (v[:-1] + v[1:]) - p[:-3] - p[3:]) / 16
        return np.concatenate([np.stack((v[:-1], meio), axis=1).reshape(-1, 64, 3), v[-1:]])

    for _ in range(2):
        pts, cor = interpolar_aneis(pts), interpolar_aneis(cor)
    z.grid("Pescoco", pts, "Pele", True, col=cor)
    difusa()
    integrar_nuca()
    integrar_encaixes()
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


def integrar_encaixes():
    """Usar o perfil real da têmpora como plano de implantação da cartilagem."""
    from mathutils.bvhtree import BVHTree

    rosto = z.allmesh["Rosto"].data
    arvore = BVHTree.FromPolygons(
        [v.co[:] for v in rosto.vertices], [p.vertices[:] for p in rosto.polygons]
    )
    pele = rosto.color_attributes["Cor"].data
    tons = np.empty((len(pele), 4), dtype="f")
    pele.foreach_get("color", tons.ravel())
    for lado in (1, -1):
        malha = z.allmesh["Orelha" + str(lado)].data
        normal = np.array([v.normal[:] for v in malha.vertices])
        tom = malha.color_attributes["Cor"].data
        cor = np.empty((len(tom), 4), dtype="f")
        tom.foreach_get("color", cor.ravel())
        for k, v in enumerate(malha.vertices):
            x, w, y = np.array(v.co[:]) / z.U
            w = -w
            if w < -29:
                continue
            ponto, n, indice, _ = arvore.ray_cast(
                (lado * 110 * z.U, -w * z.U, y * z.U), (-lado, 0, 0)
            )
            if ponto is None:
                continue
            altura = lado * (x - ponto.x / z.U)
            apoio = smooth(-17, -4, w) * smooth(-47, -36, y)
            f = apoio * smooth(8.4, 0, altura)
            normal[k] += f * (np.array(n) - normal[k])
            cor[k, :3] += f * (tons[list(rosto.polygons[indice].vertices), :3].mean(0) - cor[k, :3])
        tom.foreach_set("color", cor.ravel())
        malha.normals_split_custom_set_from_vertices(normal.tolist())

    # A parte de cima da pálpebra atravessa a órbita ao se fechar.
    # Igualar os tons na zona de contato para a luz atravessar a emenda.
    for lado in (1, -1):
        malha = z.allmesh["Pálpebra1" + str(lado)].data
        tom = malha.color_attributes["Cor"].data
        cor = np.empty((len(tom), 4), dtype="f")
        tom.foreach_get("color", cor.ravel())
        for k, v in enumerate(malha.vertices):
            if k // 91 < 11:
                continue
            ponto, n, indice, dist = arvore.find_nearest(v.co)
            if ponto is None:
                continue
            f = smooth(11, 20, k // 91) * smooth(6, 0, dist / z.U)
            cor[k, :3] += f * (tons[list(rosto.polygons[indice].vertices), :3].mean(0) - cor[k, :3])
        tom.foreach_set("color", cor.ravel())


def integrar_nuca():
    """Compartilhar a direção da luz e o tom na junção posterior do pescoço."""
    for nome in ("Pescoco", "Rosto"):
        malha = z.allmesh[nome].data
        x, w, y = np.array([v.co[:] for v in malha.vertices]).T / z.U
        w = -w
        raio = np.hypot(x, w)
        peso = (
            smooth(18, 28, raio)
            * smooth(69, 51, raio)
            * smooth(-42, -57, y)
            * smooth(-99, -87, y)
            * smooth(29, 6, w)
        )
        tinta = malha.color_attributes["Cor"].data
        rgba = np.empty(len(tinta) * 4, dtype="f")
        tinta.foreach_get("color", rgba)
        rgb = rgba.reshape(-1, 4)[:, :3]
        tom = (0.371 + 0.21 * smooth(-91, -59, y)) * (1 - 0.23 * smooth(-28, 8, w))
        rgb += peso[:, None] * (tom[:, None] * [1, 0.364, 0.214] - rgb)
        tinta.foreach_set("color", rgba)
        n = np.array([v.normal[:] for v in malha.vertices])
        inclinacao = 0.36 + 0.38 * smooth(-84, -58, y)
        alvo = np.column_stack([x, -w, -inclinacao * raio])
        alvo /= np.maximum(0.0001, np.linalg.norm(alvo, axis=1))[:, None]
        n += peso[:, None] * (alvo - n)
        malha.normals_split_custom_set_from_vertices(n.tolist())


def difusa():
    from iluminacao import calcular, suavizar

    s = z.s
    luz()
    preparar_repouso()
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
        f = 0.19 if o.name.startswith(("Pálpebra", "Sobrancelha")) else 0.38
        if o.name == "Rosto":
            x, y, w = superficies["repouso"][0].reshape(-1, 3).T
            livre = G(y + 13.6, 10.25) * G(abs(x) - 27, 19) * smooth(29, 57, w)
            f = (f * (1 - 0.94 * livre))[:, None]
        if o.name.startswith("Orelha"):
            f = 0.27
        if o.name.startswith("Pálpebra"):
            f = 0
            # A mesma cor acompanha a pele na abertura e no piscar.
            pigmento = a.reshape(-1, 91, 4)
            i, j = np.indices(pigmento.shape[:2])
            borda = smooth(1, 10, i) * smooth(36, 25, i)
            pigmento[..., :3] += (
                borda[..., None] * ([0.801, 0.294, 0.181] - pigmento[..., :3]) * 0.71
            )
            pigmento[..., :3] += smooth(29, 45, np.abs(j - 45))[..., None] * [0.079, 0.037, 0.022]
            pigmento[..., :3] *= 1 - (G(i - 2, 2.4) * G(j - 45, 35))[..., None] * [
                0.078,
                0.128,
                0.14,
            ]
            if o.name.startswith("Pálpebra1"):
                pigmento[..., :3] += (G(i - 10, 2.1) * G(j - 45, 27))[..., None] * [
                    0.31,
                    0.145,
                    0.086,
                ]
                pigmento[..., :3] *= 1 - (G(i - 6, 2.78) * smooth(30, 25, abs(j - 45)))[
                    ..., None
                ] * [
                    0.914,
                    0.977,
                    0.982,
                ]
            else:
                pigmento[..., :3] += G(i - 7, 1.74)[..., None] * [0.107, 0.063, 0.051]
                pigmento[..., :3] *= 1 - (G(i - 15, 2.61) * G(j - 45, 38))[..., None] * [
                    0.048,
                    0.104,
                    0.116,
                ]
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
