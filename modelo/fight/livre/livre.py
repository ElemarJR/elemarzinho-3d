"""Cabeça animável da Fight Zero. Trabalha em coordenadas locais da cabeça."""

import os
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "zero"))
import gerar as z
from gerar import G, smooth

raio = 7.94
formas = {
    "repouso": (30.32, -47.7, 6.27, 0.47, 0.18),
    "sorriso": (34.7, -47.51, 14.67, 10.61, 0.87),
    "susto": (15.6, -47.61, -0.44, 7.12, 0),
    "esforco": (29.91, -46.61, -4.71, 7.02, 0.12),
    "fala": (22.97, -47.31, 6.34, 13.3, 0.22),
    "piscar": (30.32, -47.7, 6.27, 0.47, 0.18),
}
expressao = "repouso"


def centro(side):
    return np.array([25.61 * side, -3.34, 59.46])


def olhar(side):
    return (-side * 1.81, -1.28)


def palpebra(t, side, sign):
    a = np.maximum(0, 1 - (t / 0.742) ** 2)
    h = {
        "sorriso": (6.61, -3.62),
        "esforco": (5.21, -4.56),
        "susto": (11.52, -8.13),
        "piscar": (-2.81, -2.65),
    }.get(expressao, (7.96, -7.61))
    return -1 + side * 0.58 * t + h[sign < 0] * a**0.61


def sobrancelha(t, side):
    inicio, altura, declive = {
        "sorriso": (10, 5.5, 8),
        "susto": (28, 7, -7),
        "esforco": (8.38, 4.19, 14.67),
    }.get(expressao, (19.12, 7.15, -2.75))
    return 11.6 + 35 * t, inicio + altura * np.sin(t * np.pi) ** 0.84 + declive * t


def pavilhao(side):
    # O lóbulo se une à mandíbula antes de se voltar para o pescoço.
    t, r = np.meshgrid(np.linspace(0, 2 * np.pi, 120, endpoint=False), np.linspace(0.0001, 1, 61))
    u, v = r * np.cos(t), r * np.sin(t)
    w = (
        -25
        + 20.55 * u
        - 4.56 * v
        + 1.65 * G(v + 0.7, 0.34)
        - 2.78 * G(u - 0.86, 0.22) * G(v + 0.18, 0.26)
        - 0.51 * G(u - 0.58, 0.28) * G(v + 0.82, 0.33)
    )
    y = -21.48 + 24.25 * v + 1.52 * u - 1.28 * G(v + 0.87, 0.29) * G(u - 0.16, 0.45)
    # Relevo do pavilhão. A hélice se apaga na raiz do lóbulo.
    helice = G(r - 0.842, 0.161)
    arco = G(r - 0.45, 0.187) * smooth(-0.54, 0.04, v)
    dobra = G(u + 0.34, 0.22) * G(v + 0.18, 0.43)
    concha = G(u - 0.104, 0.239) * G(v + 0.164, 0.244)
    trago = G(u - 0.489, 0.218) * G(v + 0.15, 0.206)
    lobulo = G(v + 0.726, 0.28) * G(u + 0.07, 0.424)
    x = 68.53 - 7.55 * u + 5.67 * v
    x += (
        helice * (6.93 - 2.4 * smooth(-0.37, -0.72, v))
        + 3.15 * arco
        + 2.55 * dobra
        - 4.93 * concha
        + 5.41 * trago
        + 5.73 * lobulo
    )
    x -= 5.84 * r**7 + 4.15 * smooth(0.44, 0.96, u)
    x -= 1.33 * G(v + 0.77, 0.399)
    # Suavizar o perfil da hélice, sem polir os sulcos da concha.
    for _ in range(48):
        for dim in (x, y, w):
            dim += 0.23 * smooth(0.47, 0.76, r) * (np.roll(dim, 1, 1) + np.roll(dim, -1, 1) - 2 * dim)
    w -= 3.1 * G(u - 0.54, 0.22) * G(v + 0.084, 0.263)
    w -= 0.85 * G(v + 0.67, 0.28)
    # A margem externa gira para dentro do crânio junto ao lóbulo.
    x += G(u + 0.69, 0.45) * (1.61 * G(v - 0.33, 0.37) - 0.32 * G(v + 0.26, 0.34))
    x += 0.32 * G(v + 0.69, 0.29) * G(u + 0.11, 0.28)
    x -= 0.62 * smooth(-0.15, -0.72, v) * smooth(0.65, 0.97, r)
    w -= 3.66 * G(u + 0.74, 0.43) * G(v + 0.28, 0.61)
    w += 0.78 * G(v + 0.82, 0.249) * G(u - 0.38, 0.53)
    w += 0.91 * G(v + 0.19, 0.216) * G(u - 0.27, 0.257)
    y -= 0.72 * G(v + 0.68, 0.27)
    # Lóbulo com borda elíptica e retorno arredondado nas duas vistas.
    f = smooth(-0.32, -0.79, v)
    x += f * (66.51 - 5.66 * u + 4.94 * G(r - 0.66, 0.406) - x)
    w += f * (-18.77 + 21.11 * u - w)
    x -= 0.93 * smooth(-0.3, -0.66, v) * smooth(0.81, 1, r)
    w -= 0.52 * G(u - 0.8, 0.22) * G(v + 0.62, 0.24)
    x -= 1.35 * G(v + 0.47, 0.153) * G(u - 0.316, 0.32)
    x += 0.54 * G(u - 0.45, 0.28) * G(v + 0.158, 0.201)
    x -= 1.76 * G(u - 0.16, 0.167) * G(v + 0.231, 0.144)

    x -= 0.61 * G(u - 0.29, 0.12) * G(v + 0.34, 0.114)
    for _ in range(85):
        x += 0.20 * smooth(0.61, 0.81, r) * (np.roll(x, 1, 1) + np.roll(x, -1, 1) - 2 * x)
    # A dobra do lóbulo volta para o crânio sem uma ponta livre.
    x -= 3.36 * G(v + 0.85, 0.31) * smooth(0.56, 0.94, r)
    x += 1.76 * G(v + 0.68, 0.22) * G(u - 0.04, 0.36)
    w -= 2.49 * G(v + 0.62, 0.28) * G(u - 0.68, 0.27)
    w += 2.11 * G(v + 0.81, 0.19) * G(u - 0.32, 0.26)
    x += 0.94 * G(v + 0.64, 0.25) * G(u + 0.58, 0.35)
    for _ in range(33):
        for dim in (x, y, w):
            dim[1:-1] += (
                0.173
                * smooth(-0.36, -0.67, v[1:-1])
                * (
                    dim[2:]
                    + dim[:-2]
                    + np.roll(dim[1:-1], 1, 1)
                    + np.roll(dim[1:-1], -1, 1)
                    - 4 * dim[1:-1]
                )
            )
    # Retorno arredondado por trás da borda, até entrar na têmpora.
    pts = np.stack((side * x, y, w), -1)
    raiz = np.array([side * 47, -20, -17])
    ang = np.linspace(0, np.pi / 2, 21)[1:, None, None]
    costas = raiz + (pts[-1] - raiz) * np.cos(ang)
    costas[:, :, 0] -= side * 3.41 * np.sin(2 * ang[:, :, 0])
    cor = np.array(z.rgba("ed9979")[:3])
    col = np.broadcast_to(cor, pts.shape).copy()
    col *= 1 - (0.54 * concha + 0.39 * G(r - 0.641, 0.113) * smooth(-0.67, 0.34, v))[..., None] * [
        0.84,
        1.18,
        1.13,
    ]
    col += 0.052 * helice[..., None]
    col *= 1 - 0.32 * G(u - 0.25, 0.219)[..., None] * G(v + 0.436, 0.084)[..., None]
    col *= 1 - 0.42 * G(u - 0.24, 0.217)[..., None] * G(v - 0.09, 0.079)[..., None]
    col += 0.132 * G(u - 0.501, 0.16)[..., None] * G(v + 0.164, 0.18)[..., None]
    malha = np.concatenate((pts, costas))
    # Convergência tangente na raiz e sob o lóbulo.
    a, b, c = malha.transpose(2, 0, 1)
    fundo = smooth(-22, -39, b)
    a += side * fundo * 1.22
    c += 1.11 * fundo
    b -= fundo * 1.83
    for _ in range(113):
        malha[1:-1] += (0.187 * fundo[1:-1, :, None] + 0.026) * (
            malha[2:]
            + malha[:-2]
            + np.roll(malha[1:-1], 1, 1)
            + np.roll(malha[1:-1], -1, 1)
            - 4 * malha[1:-1]
        )
    a += side * 1.88 * G(b + 39, 6.61) * G(c + 18, 11)
    # Invaginação central e base macia do lóbulo.
    a += side * (2.48 * G(b + 23.6, 4.63) * G(c + 15, 4.0) - 1.91 * G(b + 28, 4.34) * G(c + 22, 5.1))
    b -= G(b + 41, 9) * G(c + 23, 10) * 2.11
    c += G(b + 42, 7) * G(c + 27, 15) * 1.9
    c -= 3.27 * G(b + 27, 5.2) * G(c + 9, 7)
    c += 2.69 * G(b + 18, 6.4) * G(c + 18, 6)
    # A curvatura da base continua para trás do pavilhão.
    for _ in range(57):
        for dim in (a, b, c):
            dim[1:-1] += (
                0.211
                * smooth(-27, -41, b[1:-1])
                * (
                    dim[2:]
                    + dim[:-2]
                    + np.roll(dim[1:-1], 1, 1)
                    + np.roll(dim[1:-1], -1, 1)
                    - 4 * dim[1:-1]
                )
            )
    # A base da orelha converge para a face. Mais larga no perfil que de frente.
    f = smooth(-19, -46, b)
    a -= side * (7.44 * f + 2.16 * G(b + 9, 14))
    c += f * (0.19 * (c + 22) + 2.12)
    b += 1.38 * f
    a += side * 1.59 * G(b + 28, 8) * G(c + 32, 12)
    a += side * 2.61 * G(b + 24, 4) * G(c + 15, 5)
    a -= side * 2.14 * G(b + 27, 5) * G(c + 23, 5)
    c -= 2.8 * G(b + 29, 5) * G(c + 14, 5)
    for _ in range(60):
        malha[1:-1] += (
            0.21
            * smooth(-24, -36, b[1:-1])[..., None]
            * (
                malha[2:]
                + malha[:-2]
                + np.roll(malha[1:-1], 1, 1)
                + np.roll(malha[1:-1], -1, 1)
                - 4 * malha[1:-1]
            )
        )
    # Volume duplo na raiz, lóbulo arredondado sob a concha.
    a += side * (2.26 * G(b + 35, 8.85) - 1.65 * G(b + 21, 7) * G(c + 38, 12))
    c += 1.34 * G(b + 28, 9) * G(c + 33, 8)
    c -= 3.5 * G(b + 38, 9) * G(c + 17, 10)
    c -= 1.5 * G(b + 17, 10)
    b += 0.215 * (b + 1.3) - 1.81 * G(b + 37, 9) * G(c + 25, 11)
    b += 1.15 * G(b + 42, 6) * G(c + 9, 6)
    a -= side * 0.96 * G(b + 26, 5) * G(c + 14, 8)
    # A inclinação acompanha a haste, com a concha aberta para a frente.
    a += side * (2.76 * G(b + 9, 11) - 1.12 * G(b + 42, 8))
    c += 0.18 * (c + 26) + 0.08 * (-23 - b)
    b += 0.088 * (-b - 3) - 1.51 * G(b + 23, 8) * G(c + 45, 9)
    c -= 1.96 * G(b + 30, 9) * G(c + 36, 10)
    a += side * 1.34 * G(b + 22, 4) * G(c + 14, 6)
    a -= side * 1.05 * G(b + 21, 6) * G(c + 25, 8)
    # Limite inferior da concha e continuidade da borda externa.
    a += side * (2.19 * G(b + 33, 6) * G(c + 21, 9) - 1.95 * G(b + 18, 7) * G(c + 19, 6))
    b -= 3.84 * G(b + 27, 13) * G(c + 43, 9)
    c += 1.72 * G(b + 33, 7) * G(c + 18, 10)
    c -= 1.76 * G(b + 28, 5) * G(c + 12, 7)
    b -= 3.56 * G(b + 31, 10) * G(c + 34, 9)
    a += side * 1.74 * G(b + 31, 5) * G(c + 25, 9)
    c += 1.81 * G(b + 24, 6) * G(c + 21, 5)
    b -= 2.64 * G(b + 33, 9) * G(c + 31, 10)
    c += 1.64 * G(b + 31, 8) * G(c + 24, 8)
    b += 1.18 * G(b + 42, 9) * G(c + 16, 7)
    a -= side * 1.69 * G(b + 25, 5) * G(c + 20, 6)
    c -= 2.75 * G(b + 39, 7) * G(c + 12, 10)
    b += 3.79 * G(b + 30, 11) * G(c + 39, 10)
    a -= side * 1.47 * G(b + 24, 6) * G(c + 22, 8)
    a += side * 1.78 * G(b + 17, 6) * G(c + 29, 6)
    c += 1.17 * G(b + 28, 5) * G(c + 18, 5)
    b -= 1.77 * G(b + 39, 7) * G(c + 24, 12)
    col *= 1 - (0.41 * G(c[:61] + 24, 7) * G(b[:61] + 24, 8))[..., None] * [0.95, 1.3, 1.23]
    z.grid(
        "Orelha" + str(side),
        malha,
        "Pele",
        True,
        col=np.concatenate((col, np.repeat(col[-1:], 20, 0))),
        flip=side < 0,
    )


def ajustar(name, pts, col, material):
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
    if name.startswith("Orelha"):
        return pts, col
    elif material in ("Armação", "Aço"):
        x *= 1.038
        y[:] = 1.158 * y - 3.08
        w -= (
            18.78 * smooth(45, -24, w)
            + 5.27 * smooth(19, 72, w)
            + 5.84 * smooth(16, 48, np.abs(x)) * smooth(32, 73, w)
        )
        w += 1.79 * G(y + 4, 12) * smooth(22, 42, np.abs(x)) * smooth(44, 60, w)
        w += 4.7 * G(y + 13, 10) * G(x, 14)
        x += np.sign(x) * 1.38 * G(y + 16, 11) * G(x, 19)
        y += 5.23 * smooth(65, 7, w)
        # Curvatura de apoio nas duas asas do nariz e folga sobre as maçãs.
        if name.startswith("Aro"):
            a = np.abs(x)
            apoio = G(y + 22, 13) * smooth(26, 9, a)
            x += np.sign(x) * 1.66 * apoio
            y += 1.09 * apoio
            w += 1.28 * G(a - 13, 7) * G(y + 24, 7)
            w += (
                1.38 * G(a - 14, 6) * G(y + 25, 6)
                + 1.81 * apoio
                + 3.38 * G(a - 35, 9) * G(y - 11, 8)
                + 1.21 * G(a - 41, 9) * G(y + 22, 7)
            )
        if name.startswith("Haste"):
            x -= np.sign(x) * 0.18 * smooth(-33, -46, w)
            y -= 1.21 * smooth(-33, -46, w)
            x += np.sign(x) * (6.08 * G(w + 27, 22) + 4.26 * G(w - 8, 22))
            x += np.sign(x) * (2.02 * G(w + 12, 26) + 1.62 * G(w - 26, 17))
            y -= 13.26 * smooth(-10, -44, w)
            y += 1.98 * G(w + 27, 12)
            x -= np.sign(x) * 4.6 * smooth(-9, -34, w)
            w += 0.62 * smooth(-28, -44, w)
        # Menos curvatura nas laterais da armação libera a vista de perfil.
        w += 13.69 * smooth(23, 49, np.abs(x)) * smooth(16, 66, w)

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
        w -= 2.24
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
    rows = [(-127, 23), (-104, 25), (-94, 24), (-82, 24), (-71, 26), (-53, 29)]
    pts = np.array(
        [
            np.stack([r * np.sin(t), np.full_like(t, y), r * 1.215 * np.cos(t) + 1], -1)
            for y, r in rows
        ]
    )
    cor = np.broadcast_to(np.array(z.rgba("ce8668")[:3]), pts.shape).copy()
    cor *= np.array([0.24, 0.59, 0.46, 0.28, 0.25, 0.19])[:, None, None]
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
