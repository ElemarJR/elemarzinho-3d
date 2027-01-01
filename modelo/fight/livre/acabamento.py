"""Ajustes locais da Fight livre em coordenadas da cabeça."""

import numpy as np
from gerar import C, G, U, ball, grid, path3, smooth, spline, stage, tube


def rosto(name, x, y, w, col, material, estado):
    a = np.abs(x)
    lado = np.sign(x)
    if name == "Rosto":
        frente = smooth(38, 71, w)
        # Contorno largo sobre a bochecha e curva da testa.
        x += (
            lado
            * (
                2.32 * G(y + 63, 19)
                + 2.14 * G(y + 48, 14)
                - 1.5 * G(y - 42, 25)
                + 1.41 * G(y - 18, 16)
            )
            * smooth(25, 52, a)
        )
        y -= 2.96 * G(y + 75, 15) * G(a - 35, 17)
        y -= 1.52 * G(y + 85, 8) * G(x, 18)
        y += 5.17 * G(y + 79, 21) * G(w - 6, 29)
        # A ponta arredondada encontra a asa antes da transição para a bochecha.
        nariz = G(y + 25, 11) * smooth(67, 83, w)
        # Perfil arredondado do lóbulo nasal, com a base abaixo das asas.
        prof = spline(
            y,
            [
                (-41, 76),
                (-38, 77),
                (-36, 82),
                (-35, 88),
                (-33, 93),
                (-30, 96.7),
                (-26, 99.2),
                (-23, 99.12),
                (-20, 97.83),
                (-15, 90.84),
                (-9, 82),
                (-4, 78),
            ],
        )
        eixo = smooth(14, 4, a) * smooth(-41, -36, y) * smooth(-3, -11, y) * frente
        w += (prof - 0.054 * x * x - w) * eixo
        x += lado * 1.72 * nariz * G(a - 15, 5)
        w -= 6.88 * G(a - 11.3, 5.53) * G(y + 19.42, 5.21) * frente
        w += 1.89 * G(a - 13.4, 3.37) * G(y + 28, 4.51) * frente
        y -= 2.31 * nariz * G(a - 13, 4) + 3.26 * nariz * G(x, 9.88)
        w -= 1.82 * G(y + 30, 6) * G(a - 16.2, 1.97) * frente
        col *= 1 - (G(a - 17.22, 1.47) * G(y + 28, 5.21) * frente)[..., None] * [0.13, 0.21, 0.19]
        w += 2.21 * G(x, 8.2) * G(y + 36, 4) * frente
        y -= 0.88 * G(x, 7.66) * G(y + 37.6, 3.74) * frente
        # Dobras laterais do lóbulo. Elevar a face superior do dorso para
        # uma transição contínua no perfil.
        y += 1.93 * G(y + 30, 8) * G(x, 9) * frente
        w += 1.17 * G(y + 31, 7) * G(x, 9) * frente
        w -= 1.63 * G(a - 10, 3.37) * G(y + 33, 3.13) * frente
        w += 1.58 * G(a - 13, 3.74) * G(y + 30, 4.04) * frente
        # Oclusão difusa sob os aros e junto ao nariz.
        sombra = G(y - 3, 9.7) * G(a - 24, 21) + 0.102 * G(y + 27, 4.65) * G(a - 32, 17)
        col *= 1 - (sombra * frente)[..., None] * [0.39, 0.426, 0.39]
        col *= 1 - (G(y + 8, 12) * G(a - 12, 5.66) * frente)[..., None] * [0.256, 0.287, 0.248]
        if estado in ("repouso", "piscar"):
            boca = G(y + 47, 20) * smooth(44, 65, w)
            x -= lado * 2.86 * G(a - 32, 16) * boca
            w -= boca * (2.47 * G(a - 30, 25) - 1.07 * G(x, 15))
            y -= boca * (1.24 * G(x, 23) + 1.36 * G(a - 30, 9))
            col += (
                G(y + 54.4, 2.31)[..., None]
                * G(x, 18)[..., None]
                * frente[..., None]
                * [0.105, 0.024, 0.019]
            )
            arco = -54.21 + 8.23 * (np.abs(x[65]) / 31.83) ** 2.02
            meio = 0.5 * (y[65] + y[66])
            zona = smooth(38, 29, np.abs(x[65])) * smooth(34, 56, w[65])
            y += G(y - meio, 6.5) * (arco - meio) * zona
            w += (2.27 * G(x, 15) - 1.63 * G(a - 31, 18)) * G(y + 49, 14) * frente
            col += (
                G(y + 44.75, 6.6)[..., None]
                * G(a - 30, 6)[..., None]
                * frente[..., None]
                * [0.07, 0.025, 0.02]
            )
            col += (
                G(y + 44.7, 5.45)[..., None]
                * G(a - 30, 6.24)[..., None]
                * frente[..., None]
                * [0.063, 0.024, 0.015]
            )
            tom = G(y - arco, 1.28) * zona
            # Linha dos lábios contínua até as comissuras.
            col += tom[..., None] * ([0.256, 0.047, 0.028] - col) * 0.84
            col *= 1 - tom[..., None] * [0.1, 0.22, 0.2]
            col += (
                G(y + 55.1, 2.31)[..., None]
                * G(x, 16)[..., None]
                * frente[..., None]
                * [0.163, 0.046, 0.026]
            )
            w += 0.72 * G(y + 56.03, 2.64) * G(x, 17) * frente
            col += (
                G(y + 46, 6.4)[..., None]
                * G(a - 31, 9)[..., None]
                * frente[..., None]
                * [0.081, 0.056, 0.043]
            )
            # A abertura termina na curva da bochecha e continua visível de lado.
            w -= 2.78 * smooth(10, 43, np.abs(x)) * G(y + 45, 25) * smooth(14, 52, w)
            w += 0.93 * G(x, 17) * G(y + 46, 12) * frente
            col += (
                G(a - 31, 7.6)[..., None]
                * G(y + 45, 6.22)[..., None]
                * frente[..., None]
                * [0.036, 0.021, 0.016]
            )
            # A prega acaba na comissura sem clarear a parte alta da bochecha.
            canto = G(np.abs(x) - 32.13, 7.6) * G(y + 45.5, 4.16) * smooth(36, 54, w)
            col *= 1 - canto[..., None] * [0.094, 0.132, 0.119]
            col += (G(x, 17.12) * G(y + 54.91, 2.32) * frente)[..., None] * [0.143, 0.029, 0.021]
            col += (G(np.abs(x) - 32, 6.25) * G(y + 42.1, 2.82) * frente)[..., None] * [
                0.042,
                0.017,
                0.01,
            ]
            # Suavizar a dobra sem deslocar a fenda entre os lábios.
            curva = smooth(18, 29, np.abs(x)) * smooth(46, 36, np.abs(x)) * smooth(28, 51, w)
            w += curva * G(y + 44, 7.5) * 0.54
            y -= curva * G(y + 43, 5.5) * 0.32
            y += 0.29 * G(y + 50, 11) * smooth(39, 61, w)
        for _ in range(72):
            peso = 0.22 * smooth(26, 47, a) * smooth(5, -38, y) * smooth(63, 27, w)
            for dim in (x, y, w):
                dim[1:-1] += peso[1:-1] * (dim[:-2] + dim[2:] - 2 * dim[1:-1])
        col *= 1 + (frente * G(y + 30, 65))[..., None] * [0.13, 0.19, 0.23]

        col *= 1 - (0.155 * G(a - 47, 8) * G(y + 14, 22) * frente)[..., None] * [0.61, 0.95, 0.87]
        orbita = G(a - 26, 19) * G(y - 2, 14) * frente
        col *= 1 - orbita[..., None] * [0.27, 0.33, 0.34]
        w += 0.61 * G(a - 40, 6.23) * G(y + 5, 5.6) * smooth(42, 55, w)
        w -= 0.17 * G(y + 16, 6) * G(a - 24, 12) * smooth(40, 58, w)
        # Modelar o contato da armação e a variação de cor na testa e nas maçãs.
        col *= 1 - (G(a - 28, 19) * G(y + 27.2, 3.44) * frente)[..., None] * [0.046, 0.071, 0.062]
        col *= 1 - (G(a - 29, 17) * G(y + 31, 9) * frente)[..., None] * [0.047, 0.089, 0.092]
        col *= 1 - (G(y - 39, 28) * frente)[..., None] * [0.035, 0.062, 0.014]
        # A cor da ponta acompanha o eixo central. As sombras das
        # narinas descrevem dois arcos independentes sob as asas.
        ponta = G(x, 12.32) * G(y + 29.15, 8.04) * frente
        col += ponta[..., None] * ([0.88, 0.312, 0.207] - col) * 0.62
        col += (
            G(y + 24.74, 3.02)[..., None]
            * G(x, 5.73)[..., None]
            * frente[..., None]
            * [0.107, 0.095, 0.072]
        )
        col += (
            G(y + 32.25, 3.1)[..., None]
            * G(x, 10)[..., None]
            * frente[..., None]
            * [0.093, 0.027, 0.023]
        )
        narina = G(y + 33.17 + 0.104 * (a - 10.9) ** 2, 1.09) * G(a - 10.9, 3.66) * frente
        col *= 1 - narina[..., None] * [0.28, 0.39, 0.41]
        col *= 1 - (G(y + 30, 10) * G(a - 33, 14) * frente)[..., None] * [0.01, 0.07, 0.06]
        col *= 1 - (G(y + 37.44 - 0.033 * a * a, 1.88) * G(a, 9.71) * frente)[..., None] * [
            0.23,
            0.26,
            0.31,
        ]
        col *= 1 - (G(a - 16.8, 1.44) * G(y + 30, 4.9) * frente)[..., None] * [0.26, 0.32, 0.31]
        col += (
            G(a - 10.97, 5.94)[..., None]
            * G(y + 30.3, 4.24)[..., None]
            * frente[..., None]
            * [0.122, 0.052, 0.033]
        )
        col *= 1 - (G(y + 33.9 + 0.114 * (a - 11.49) ** 2, 0.94) * G(a - 11.49, 3.88) * frente)[
            ..., None
        ] * [0.46, 0.59, 0.53]
        ponta = G(x, 12.7) * G(y + 34.5, 5.6) * frente
        col += ponta[..., None] * [0.108, 0.035, 0.028]
        col += (
            G(y + 33.2, 4.7)[..., None]
            * G(x, 5.78)[..., None]
            * frente[..., None]
            * [0.061, 0.017, 0.012]
        )
        col *= 1 - (G(y + 38.31 - 0.036 * a * a, 1.45) * G(x, 8.33) * frente)[..., None] * [
            0.14,
            0.15,
            0.14,
        ]
        # Vincos horizontais da testa
        for altura, largura in [(36, 39), (44, 32)]:
            pli = y - altura - 2.74 * np.sin(0.057 * a) ** 2
            col *= 1 - (G(pli, 0.99) * G(x, largura) * frente)[..., None] * [0.058, 0.139, 0.115]
            col += (
                G(pli - 1.2, 1.42)[..., None]
                * G(x, largura)[..., None]
                * frente[..., None]
                * [0.045, 0.032, 0.027]
            )
        # Curva contínua da nuca até a linha inferior do maxilar.
        y += 1.36 * G(y + 51, 26) * G(w + 45, 32)
        y -= 2.34 * G(y + 77, 21) * G(w - 8, 32)
        w -= 1.28 * G(y + 36, 6.09) * G(x, 10) * frente
        for _ in range(35):
            fator = 0.19 * smooth(-38, -67, y) * smooth(44, -10, w)
            y += fator * (np.roll(y, 1, 1) + np.roll(y, -1, 1) - 2 * y)
        w -= 1.12 * G(y + 26, 8) * G(a - 52, 12) * frente
        col *= 1 - (G(y + 4, 10) * G(a - 38, 7) * frente)[..., None] * [0.08, 0.11, 0.08]

        # Variações de pigmentação sobre os volumes da Fight. Preservar a
        # saturação nas asas e o reflexo difuso no centro da ponta.
        def matizar(peso, rgb):
            col[:] *= 1 + (peso * frente)[..., None] * np.array(rgb)

        # O contato do lóbulo com a mandíbula delimita a sua borda inferior.
        contato = G(y + 44.1, 7.7) * G(w + 18.9, 10.7) + 0.65 * G(y + 35.61, 9.14) * G(w + 11.2, 6.27)
        col *= 1 - contato[..., None] * [0.24, 0.33, 0.31]
        matizar(G(y + 31, 5.2) * G(a - 17, 2.71), [0.12, 0.16, 0.15])
        matizar(G(y + 33.38, 2.27) * G(a - 12.02, 5.13), [0.177, 0.173, 0.159])
        matizar(G(y + 24.3, 4.9) * G(x, 6.76), [-0.23, -0.35, -0.31])
        matizar(G(y + 31, 4) * G(a - 11, 6.1), [0.47, 0.21, 0.145])
        matizar(G(y + 30, 7) * G(a - 17, 3.4), [0.28, 0.22, 0.18])
        matizar(G(y + 31.6, 4.8) * G(x, 6.2), [-0.14, -0.12, -0.12])
        matizar(G(y + 37, 2.4) * G(x, 7.5), [0.258, 0.141, 0.115])
        matizar(G(y + 41.39, 3.73) * G(x, 10.43), [-0.411, -0.48, -0.465])
        matizar(G(y + 54.45, 1.43) * G(x, 15.1), [0.19, 0.16, 0.18])
        matizar(G(y + 63, 4.7) * G(x, 18), [-0.13, -0.13, -0.13])
        matizar(G(y + 76, 7.57) * G(x, 19), [0.085, 0.041, 0.045])
        matizar(G(y - 40, 21), [-0.018, 0.054, 0.122])
        matizar(G(a - 36, 17) * G(y + 19, 7), [-0.02, 0.067, 0.074])
        matizar(G(a - 32, 6.25) * G(y + 43, 4), [0.107, 0.131, 0.11])
        matizar(G(a - 33, 6.81) * G(y + 37.17, 4.14), [-0.092, -0.14, -0.156])
        matizar(G(y + 34.6, 2.57) * G(x, 7.71), [0.21, 0.16, 0.098])
        matizar(G(y + 32.7, 2.13) * G(a - 11.6, 3.3), [0.23, 0.23, 0.2])
        matizar(G(y + 26, 4) * G(a - 10, 6.74), [-0.014, -0.081, -0.051])
        matizar(G(y + 43.3, 2.63) * G(x, 10), [-0.089, -0.125, -0.129])
        matizar(G(y + 48.26, 5.7) * G(a - 29, 9), [0.068, 0.042, 0.031])
        matizar(G(y + 44, 5.6) * G(a - 28, 7), [0.008, -0.052, -0.057])
        matizar(G(y + 55.1, 2.34) * G(x, 18), [0.108, 0.018, 0.016])
        matizar(G(y + 34, 3.1) * G(a - 8, 4), [0.056, 0.018, 0.011])
        matizar(G(y + 37.5, 2.51) * G(x, 9.76), [0.116, 0.074, 0.047])
        matizar(G(y + 30.2, 5.29) * G(a - 16.9, 1.62), [-0.121, -0.173, -0.199])
        matizar(G(y + 67, 11) * G(x, 21), [-0.062, -0.074, -0.03])
        # Os anéis da boca ocupam latitudes diferentes nas expressões.
        # Preservar a correspondência dos vértices do nariz com a sua cor
        # e distribuir a elevação do lábio através do filtro nasal.
        if estado not in ("repouso", "piscar"):
            bx, by, bw = (stage["Rosto"].astype(float) @ C / U).T.reshape(3, *x.shape)
            fi = np.arange(len(y))[:, None]
            # Usar o mesmo peso ao longo do anel inteiro evita dobrar
            # os vértices sobre si quando a boca se estreita no susto.
            mascara = smooth(50, 26, np.abs(bx)) * smooth(39, 67, bw) * smooth(2, -14, by)
            ancora = smooth(67, 101, fi) * mascara
            x += ancora * (bx - x)
            w += ancora * (bw - w)
            inicio = y[68].copy()
            fracao = np.clip((by - by[68]) / np.maximum(1.0, by[101] - by[68]), 0, 1)
            altura = by + (inicio - by[68]) * (1 - fracao)
            y += smooth(67, 71, fi) * mascara * (altura - y)
            for _ in range(68 if estado == "susto" else 23):
                peso = 0.198 * smooth(66, 76, fi) * smooth(109, 97, fi) * mascara
                for dim in (x, y, w):
                    dim[1:-1] += peso[1:-1] * (
                        dim[2:]
                        + dim[:-2]
                        + np.roll(dim[1:-1], 1, 1)
                        + np.roll(dim[1:-1], -1, 1)
                        - 4 * dim[1:-1]
                    )
            if estado == "susto":
                # Relaxar os vincos no alto da boca sem abrir a comissura.
                for _ in range(112):
                    peso = 0.214 * smooth(66, 78, fi) * smooth(103, 96, fi) * G(np.abs(x) - 18, 11)
                    w += peso * (np.roll(w, 1, 1) + np.roll(w, -1, 1) - 2 * w)
    if name.startswith("Globo"):
        w -= 5.48 * smooth(36.3, 40.33, a)
        col *= 0.84 - 0.42 * smooth(-7, 2, y)[..., None]
    if name.startswith("Pálpebra"):
        i, _ = np.indices(y.shape)
        w -= 2.15 * G(y + 14, 5) * smooth(9, 19, i)
        col *= 1 - (0.75 * G(i - 7, 4) * smooth(9, 21, a) * smooth(-15, 1, y))[..., None] * [
            0.84,
            1,
            1,
        ]
        # Diluir os dois cantos na órbita, sob a camada externa da pele.
        canto = smooth(36, 43, a) * smooth(1, 11, i)
        w -= 0.46 * G(a - 38, 5) * G(y + 4, 5) + 2.39 * canto
        w -= 1.59 * G(a - 39, 3.8) * G(y + 5, 5)
        w -= 2.81 * smooth(39.28, 41.91, a) * G(y + 5, 6)
        col += canto[..., None] * ([0.78, 0.31, 0.196] - col)
        w -= 6.4 * smooth(-10, -21, y) * smooth(27, 16, a) + 3.9 * smooth(-14, -22, y)
        w -= 1.96 * G(a - 39, 4) * G(y + 1, 6) * smooth(10, 23, i)
        col *= 1 - (G(y - 1, 8.67) * G(a - 24.3, 21))[..., None] * [0.35, 0.41, 0.37]
        if estado == "piscar" and name.startswith("Pálpebra1"):
            w += 0.81 * G(a - 25, 11) * G(i - 16, 8)
        col += G(y + 12.5, 2.47)[..., None] * [0.027, 0.011, 0.006]
        col += G(y + 13, 5)[..., None] * [0.018, 0.011, 0.006]
    if name.startswith("Sobrancelha"):
        col *= 1.33
        col += 0.033
        i, _ = np.indices(x.shape)
        col *= (
            1
            + (
                0.26
                * np.sin(2.27 * a + 1.81 * y + 0.83 * np.cos(i * 0.43) + 1.38 * np.sin(0.47 * a))
                * G(i - 10, 6)
            )[..., None]
        )
        x += lado * 1.54 * G(a - 40, 15)
        w -= 0.24


def contorno(x, y, w):
    # O arco da mandíbula sustenta a bochecha abaixo da orelha.
    a = np.abs(x)
    lado = np.sign(x)
    # A calota é mais estreita acima das têmporas.
    x -= lado * 0.99 * G(y - 58, 18) * smooth(0, 30, a)
    y -= 0.78 * smooth(60, 85, y)
    y += 0.28 * G(y - 59, 21) * np.sin(0.074 * x)
    queixo = G(y + 68, 16.3) * smooth(8, 39, a)
    face = smooth(9, 32, w) * smooth(24, 49, a)
    malar = face * G(y + 36, 22.4)
    x += lado * (4.14 * queixo + 2.74 * malar * G(w - 39, 21))
    w += 6.64 * malar * G(w - 39, 24)
    w -= (7.68 * G(y + 54, 24) + 8.47 * G(y - 28, 26)) * G(w + 38, 27) * smooth(15, 47, a)
    y -= 2.09 * G(y + 78, 12) * smooth(0, 23, w)
    w -= 4.13 * G(y + 69, 13) * G(w - 19, 41)
    w -= 5.72 * G(y - 32, 47) * smooth(-17, -65, w)
    w -= 4.85 * G(y + 70, 16) * G(w + 32, 25)
    x -= lado * 2.29 * G(y + 26, 20) * G(w + 7, 16)
    y += 0.32 * G(y + 72, 13) * G(a - 33, 16) * G(w - 35, 26)
    y -= 1.25 * G(y + 80, 12) * G(x, 19) * G(w - 58, 24)
    y -= 1.73 * G(w + 20, 22) * G(y + 72, 13) * G(a - 24, 17)
    x += lado * 0.74 * G(y + 54, 17) * G(w + 17, 19)


def ponta_nasal(x, y, w, col):
    # Cortes do dorso e das asas em coordenadas locais. Cada linha liga
    # os dois lados do nariz através da ponta, respeitando o plano do aro.
    a = np.abs(x)
    mascara = smooth(-11, -23, y) * smooth(-44, -39, y) * smooth(22, 16, a) * smooth(35, 57, w)
    k = mascara > 0
    malha = np.array(
        [
            # y,   centro, asa a cada 4 unidades
            [-44, 81, 80, 79, 77, 76, 74, 72],
            [-40, 81, 80, 78, 76, 75, 74, 72],
            [-38, 85, 82, 79, 77, 75, 74, 72],
            [-36, 92, 90, 85, 82, 78, 74, 72],
            [-34, 97, 95, 90, 87, 83, 73, 71],
            [-32, 99, 98, 93, 91, 86, 72, 71],
            [-30, 100, 98, 94, 90, 85, 71, 70],
            [-28, 100, 98, 94, 86, 80, 70, 69],
            [-26, 99, 97, 92, 84, 77, 68, 67],
            [-24, 97, 95, 88, 80, 71, 66, 65],
            [-20, 94, 90, 81, 70, 65, 64, 63],
            [-16, 88, 84, 74, 66, 64, 64, 64],
            [-11, 84, 80, 72, 66, 63, 62, 62],
        ],
        float,
    )
    # Interpolação vertical monotônica e cúbica lateral com simetria no dorso.
    amostras = np.stack([spline(y[k], malha[:, [0, j]]) for j in range(1, 8)])
    t = a[k] / 4
    i = t.astype(int)
    cols = np.arange(i.size)
    p, q, m, n = (amostras[np.clip(abs(i + off), 0, 6), cols] for off in (-1, 0, 1, 2))
    u = t - i
    altura = q + 0.5 * u * (
        (m - p) + u * ((2 * p - 5 * q + 4 * m - n) + u * (-p + 3 * q - 3 * m + n))
    )
    w[k] += mascara[k] * (altura - w[k])
    frente = smooth(50, 72, w)
    furo = (
        G(y + 34.41 + 0.12 * (a - 11.61) + 0.06 * (a - 11.61) ** 2, 1.0) * G(a - 11.54, 3.26) * frente
    )
    base = G(y + 37.07 - 0.022 * x * x, 1.27) * G(x, 11.6) * frente
    sulco = G(a - 16.84, 1.6) * G(y + 31.16, 4.17) * frente
    w -= 1.48 * furo + 1.68 * sulco
    tom = np.array([0.935, 0.311, 0.221])
    col += mascara[..., None] * (tom - col) * 0.86
    col += (G(y + 27.33, 3.25) * G(x, 5.52) * frente)[..., None] * [0.067, 0.041, 0.025]
    col *= 1 - base[..., None] * [0.12, 0.21, 0.18]
    col *= 1 - furo[..., None] * [0.65, 0.83, 0.75]
    col *= 1 - sulco[..., None] * [0.134, 0.231, 0.21]
    col += (G(y + 31.48, 4.99) * G(x, 8.5) * frente)[..., None] * [0.198, 0.072, 0.05]
    col += (G(y + 27.5, 2.41) * G(x, 3.24) * frente)[..., None] * [0.172, 0.12, 0.082]
    y -= 1.46 * G(y + 33, 8.02) * G(x, 8.51) * frente


def perfil(name, x, y, w, col):
    # Uma mesma superfície de profundidade para as órbitas, os aros,
    # as pálpebras e os olhos em todos os estados da animação.
    a = np.abs(x)
    frente = smooth(9, 62, w)
    orbita = G(y + 4, 21) * smooth(6, 24, a)
    recuo = 1.92 * G(y + 12, 35) + 7.26 * orbita
    recuo += (
        2.1 * smooth(31, 55, a) * G(y + 7, 33)
        + 7.72 * G(a - 11.54, 6.11) * G(y + 20.9, 6.41)
        + 3.86 * G(a - 7.33, 3.34) * G(y + 14.72, 6.28)
    )
    if name.startswith("Narina"):
        # O tom da abertura é integrado à própria superfície da asa.
        w -= 6.4
    if name.startswith("Aro"):
        recuo = 0
    elif name.startswith(("Dobradiça", "Rebite", "Haste", "Ponte")):
        recuo = 1.73 + 7.15 * smooth(9, 54, a)
        if name.startswith(("Haste", "Rebite lateral")):
            frente = smooth(16, 72, w)
    w -= frente * recuo
    if name.startswith(("Pálpebra", "Globo", "Íris", "Pupila", "Brilho")):
        w += (1.82 - 0.114 * (a - 23)) * G(y + 5, 23) * smooth(5, 15, a)
    if name.startswith(("Aro", "Rebite", "Haste", "Dobradiça", "Ponte")):
        y -= 1.55 * smooth(30, 66, w)

    if name == "Rosto":
        # Suporte da bochecha. As asas formam uma curva visível de lado.
        w += 2.17 * G(y + 34, 7.33) * G(a - 24, 11) * frente
        w += 1.05 * G(y + 29, 3.31) * G(a - 14, 3.5) * frente
        w += 1.63 * G(y + 8, 6.7) * G(x, 3.13) * frente
        # Raiz entre as lentes e curva do dorso até a ponta.
        w += 6.75 * G(y - 1.4, 8.9) * G(x, 5.21) * frente
        w -= 2.74 * G(y + 36.2, 4.04) * G(x, 6.21) * frente
        w += 1.02 * G(y + 31.74, 3.21) * G(a - 12.54, 4.76) * frente
        w += 3.02 * G(y + 40, 4.92) * G(x, 10.17) * frente
        col *= 1 - (G(y + 31, 4.32) * G(a - 16.1, 2.25) * frente)[..., None] * [0.106, 0.17, 0.17]
        w -= 0.89 * G(y + 28, 8.3) * G(x, 8.2) * frente
        asa = G(y + 32.58 + 0.134 * (a - 10.41) ** 2, 1.29) * G(a - 10.41, 3.28) * smooth(70, 82, w)
        col *= 1 - asa[..., None] * [0.148, 0.214, 0.184]
        # O plano lateral da asa envolve a abertura da narina.
        dobra = (
            G(y + 31.69 + 0.092 * (w - 85.28) ** 2, 1.27) * G(w - 85.28, 3.81) * smooth(8, 12.6, a)
        )
        x -= np.sign(x) * 0.83 * dobra
        x += np.sign(x) * 0.82 * G(w - 80.97, 4.61) * G(y + 30.22, 3.12) * smooth(10, 14, a)
        encontro = G(w - 75.46, 2.11) * G(y + 30.94, 4.21) * G(a - 16.51, 4.11)
        x -= np.sign(x) * 0.38 * encontro
        col *= 1 - encontro[..., None] * [0.12, 0.19, 0.17]
        col *= 1 - dobra[..., None] * [0.39, 0.49, 0.44]
        col *= 1 - (G(y + 34.06, 2.41) * G(w - 81.6, 5.87) * smooth(10, 14, a))[..., None] * [
            0.14,
            0.19,
            0.18,
        ]
        # A curva atrás do maxilar encontra a nuca abaixo da orelha.
        y += 3.52 * G(w - 13, 25) * G(y + 76, 22)
        y -= (10.24 * G(w + 14, 25.9) + 3.15 * G(w + 43, 23)) * smooth(-31, -63, y) * G(a, 39)
        col *= 1 - (G(y + 68, 17) * G(w + 6, 34))[..., None] * [0.46, 0.53, 0.55]
        y -= 3.61 * G(w - 57, 20) * G(y + 79, 14)
        w += 3.29 * G(y + 67, 13) * G(a, 20) * frente
        w += 1.11 * G(y + 49, 8) * G(a, 12) * frente
        y += 0.11 * G(y + 44, 9) * G(a - 31, 12) * frente
        y += 0.16 * G(y + 35, 8) * G(a, 17) * frente
        col *= 1 - (G(a - 31.7, 6.47) * G(y + 46.2, 3.27) * smooth(43, 54, w))[..., None] * [
            0.066,
            0.084,
            0.079,
        ]
        col += (G(y + 23, 11) * G(a - 29, 12) * frente)[..., None] * [0.14, 0.065, 0.044]
        contorno(x, y, w)
        y += 0.49 * G(x - 29, 20.6) * G(y - 75, 18) * G(w - 7, 54)
        y -= 0.32 * G(x + 36, 17.2) * G(y - 69, 19) * G(w - 11, 46)
        # Dois sulcos finos com bordas suaves sobre a curvatura da testa.
        testa = smooth(19, 52, w) * smooth(53, 34, a)
        curva = (
            y - 36.52 + 2.35 * G(x, 15) - 2.38 * G(a - 31, 14) + 0.0048 * np.maximum(0, a - 29) ** 2
        )
        suavizar = testa * G(y - 41, 7)
        for _ in range(12):
            w += 0.196 * suavizar * (np.roll(w, -1, 0) + np.roll(w, 1, 0) - 2 * w)
        col += suavizar[..., None] * ([0.927, 0.429, 0.307] - col) * 0.76
        for sulco in (curva, curva - 8.16):
            w -= 0.29 * G(sulco, 0.778) * testa
            col *= 1 - (testa * G(sulco, 0.82))[..., None] * [0.142, 0.207, 0.219]
        col *= 1 - (smooth(-53, -82, y) * G(w - 23, 42))[..., None] * [0.21, 0.26, 0.26]
        col *= 1 - (G(y + 26, 7) * G(a - 29, 17) * frente)[..., None] * [0.071, 0.081, 0.066]
        w += 3.42 * G(a - 28, 13) * G(y + 45, 9) * smooth(32, 56, w)
        y -= 0.27 * G(a - 29, 7) * G(y + 44, 5) * smooth(32, 56, w)
        # Suavizar a transição da asa ao dorso sem alisar os lábios.
        faixa = (
            smooth(-21, -28, y) * smooth(-42, -33, y) * smooth(22, 12, np.abs(x)) * smooth(56, 74, w)
        )
        for _ in range(37):
            for dim in (w, x):
                dim[1:-1] += (
                    0.151
                    * faixa[1:-1]
                    * (
                        dim[2:]
                        + dim[:-2]
                        + np.roll(dim[1:-1], 1, 1)
                        + np.roll(dim[1:-1], -1, 1)
                        - 4 * dim[1:-1]
                    )
                )
        y -= 2.14 * G(y + 32, 7) * G(x, 11.02) * frente
        # Região abaixo do lábio arredondada até a mandíbula.
        col *= 1 - (G(y + 77, 9) * G(w - 31, 28))[..., None] * [0.18, 0.23, 0.22]
        col += (G(y + 68, 11) * G(x, 20) * smooth(35, 65, w))[..., None] * [0.038, 0.014, 0.008]
        w += 0.92 * G(y + 42, 9) * G(a - 21, 11) * frente
        ponta_nasal(x, y, w, col)
        col *= 1 - (G(y + 39.2, 10.42) * G(w + 7.6, 11.63))[..., None] * [0.42, 0.53, 0.47]
        col *= 1 - (G(y + 60, 21) * G(w - 33, 23) * smooth(22, 51, a))[..., None] * [
            0.118,
            0.14,
            0.13,
        ]
        col += (G(y + 42.71, 5.68) * G(x, 14) * frente)[..., None] * [0.068, 0.031, 0.019]
        col += (G(y + 45, 6.1) * G(a - 32, 7.4) * frente)[..., None] * [0.112, 0.055, 0.04]
        col += (G(y + 56.9, 2.69) * G(x, 19) * frente)[..., None] * [0.162, 0.002, 0.006]
        # A parte inferior do lábio tem tom próprio e um reflexo suave.
        labio = G(y + 56.66, 2.62) * G(x, 18) * frente
        col += labio[..., None] * ([1.01, 0.36, 0.242] - col) * 0.91
        col += (G(y + 57.4, 1.11) * G(x, 9.3) * frente)[..., None] * [0.088, 0.03, 0.014]
        # Separar o relevo do lábio inferior do volume central do queixo.
        w += (1.22 * G(y + 70, 9.36) - 0.42 * G(y + 62, 3.31)) * G(x, 17.3) * frente
        col *= 1 - (G(y + 63, 5.19) * G(x, 13.41) * frente)[..., None] * [0.088, 0.151, 0.139]
        col *= 1 - (G(y + 81, 6) * G(w - 43, 34))[..., None] * [0.17, 0.26, 0.22]
        # Vincos laterais difusos, sem alterar as fileiras que fecham a boca.
        relevo = G(a - 34, 9.4) * G(y + 44, 8.32) * smooth(43, 55, w)
        livre = smooth(1, 11, np.abs(np.arange(w.shape[0])[:, None] - 65.5))
        for _ in range(19):
            w += 0.16 * relevo * (np.roll(w, 1, 1) + np.roll(w, -1, 1) - 2 * w)
        col *= 1 - (G(y + 44.3, 5.35) * G(a - 32.1, 6.36) * frente)[..., None] * [0.116, 0.17, 0.161]
        y += 0.39 * G(y + 48, 9.4) * G(x - 29, 14) * frente
        # A curva da bochecha continua também depois da comissura.
        lateral = smooth(30, 39, a) * G(y + 46, 8) * smooth(34, 52, w)
        for _ in range(12):
            w += 0.15 * lateral * (np.roll(w, 1, 0) + np.roll(w, -1, 0) - 2 * w)
        bochecha = G(y + 38.6, 12) * G(a - 37, 13) * frente
        y += 0.64 * bochecha
        w += 0.55 * bochecha
        col += (relevo * (0.68 + 0.32 * livre))[..., None] * [0.038, 0.018, 0.009]
        # A borda inferior da mandíbula segue a linha horizontal da ficha de perfil.
        y += 1.38 * G(y + 82, 11) * G(w - 24, 22) * G(x, 24)
        w += (1.71 * G(y + 81, 8.22) - 0.68 * G(y + 69, 8.5)) * G(x, 24) * smooth(28, 61, w)
        w += 0.24 * G(y + 56, 9) * G(x, 18) * frente
        col *= 1 - (G(y + 80.3, 6.81) * G(w - 26, 31))[..., None] * [0.143, 0.192, 0.164]
        # O filtro desce da ponta em direção aos lábios, sem vinco horizontal.
        filtro = G(y + 42.27, 6.17) * G(x, 15) * frente
        col += filtro[..., None] * ([0.813, 0.342, 0.211] - col) * 0.97
        w -= 0.29 * G(x, 3.1) * filtro
        faixa = G(y + 42, 3.4) * G(x, 14) * frente
        for _ in range(28):
            w += 0.183 * faixa * (np.roll(w, 1, 0) + np.roll(w, -1, 0) - 2 * w)
        col += (G(y + 45.48, 4.17) * G(x, 11.3) * frente)[..., None] * [0.079, 0.046, 0.023]
        # Concentrar a meia sombra junto à columela e suavizar o filtro.
        col += (G(y + 41.5, 4.04) * G(x, 12) * frente)[..., None] * [0.091, 0.031, 0.026]
        col += (G(y + 37.6, 2.46) * G(x, 6.1) * frente)[..., None] * [0.178, 0.065, 0.038]
        col *= 1 - (G(y + 33, 2.41) * G(a - 11, 3.6) * frente)[..., None] * [0.18, 0.22, 0.25]
        # O perfil arredondado da ponta segue até a base central.
        ponta = smooth(73, 90, w) * G(x, 11)
        w += (2.19 * G(y + 26, 6.5) - 0.93 * G(y + 34, 3.42)) * ponta
        y -= 1.93 * G(y + 27, 8.34) * ponta
        col *= 1 - (G(y + 32.4, 4.71) * G(a - 15.6, 2.18) * frente)[..., None] * [0.142, 0.239, 0.221]
        col += (G(y + 34.14, 4.7) * G(x, 6.04) * frente)[..., None] * [0.22, 0.032, 0.021]
        # As asas sobem dos dois lados da columela.
        w += (
            1.83 * G(y + 29.3, 4.7) * G(a - 14.47, 3.73) - 0.86 * G(y + 33.8, 3.2) * G(a - 8.3, 2.5)
        ) * frente
        asa = G(a - 13.31, 4.33) * G(y + 32.6, 3.21) * frente
        col += asa[..., None] * ([0.82, 0.31, 0.17] - col) * 0.53
        col *= 1 - (G(a - 10.49, 3.7) * G(y + 35.39 + 0.399 * (a - 10.49), 0.89) * frente)[
            ..., None
        ] * [0.49, 0.59, 0.56]
        col *= 1 - (G(y + 38.81 - 0.041 * x * x, 1.38) * G(x, 7.86) * frente)[..., None] * [
            0.399,
            0.414,
            0.41,
        ]
        # Cor de pele contínua na ponta, com luz suave acima do centro.
        ponta = smooth(84, 96, w) * G(y + 29, 10.47) * G(x, 9.19)
        col += ponta[..., None] * ([1.16, 0.347, 0.231] - col) * 0.95
        col += (G(x + 1.23, 3.23) * G(y + 26.82, 2.97) * ponta)[..., None] * [0.065, 0.051, 0.079]
        col *= 1 - (G(y + 35.47, 1.89) * G(x, 6.39) * frente)[..., None] * [0.062, 0.14, 0.106]
        col += (G(y + 39.71, 3.38) * G(x, 15) * frente)[..., None] * [0.027, 0.016, 0.019]
        col += (G(x, 12) * G(y + 38.89, 3.22) * frente)[..., None] * [0.027, 0.012, 0.009]
        col += (G(a - 15.12, 3.71) * G(y + 33.69, 3.44) * frente)[..., None] * [0.248, 0.093, 0.064]
        col *= 1 - (G(y + 35.36 + 0.36 * (a - 10.53), 1.07) * G(a - 10.53, 3.61) * frente)[
            ..., None
        ] * [0.21, 0.35, 0.33]
        col += (G(y + 27.1, 2.88) * G(x + 1, 3.03) * frente)[..., None] * [0.093, 0.06, 0.06]
        # Modular a sombra da nuca suavemente até a base do maxilar.
        col *= 1 - (G(y + 77, 11.21) * G(w - 21, 58))[..., None] * [0.24, 0.281, 0.246]
        y += 1.14 * G(y + 83, 10) * G(w - 49, 19) * G(x, 18)
        w -= 0.13 * G(y + 65, 8.51) * G(x, 19) * smooth(39, 65, w)
        col *= 1 - (G(y + 32, 6.42) * G(a - 33, 13) * frente)[..., None] * [0.062, 0.205, 0.23]
        col *= 1 - (G(y + 69, 11.25) * G(x, 19) * frente)[..., None] * [0.102, 0.105, 0.12]
        col *= 1 - (G(y + 42.31, 6.74) * G(a - 32, 6.71) * frente)[..., None] * [0.123, 0.171, 0.149]
        # Arredondamento do sulco logo acima da ponta do queixo.
        w += 1.29 * G(y + 62, 5.74) * G(x, 15.6) * frente
        col += (G(y + 62, 4.71) * G(x, 14.8) * frente)[..., None] * [0.079, 0.027, 0.011]
        # Relevo das órbitas sob as lentes.
        w += 2.34 * G(y + 8, 14) * G(a - 39, 9) * smooth(29, 53, w)
        x += np.sign(x) * 0.94 * G(y + 8, 13) * G(a - 38, 13) * smooth(31, 56, w)
        col *= 1 - (G(y + 16, 3.21) * G(a - 26, 14) * frente)[..., None] * [0.062, 0.089, 0.077]
        col *= 1 - (G(y + 27.7, 3.4) * G(a - 32, 17) * frente)[..., None] * [0.069, 0.096, 0.088]
    if name.startswith("Sobrancelha"):
        w += 0.43 * G(a - 31, 17)
        y -= 0.99 * G(a - 33, 19)
        y += 0.069 * (y - 22) * G(a - 27, 20)
    y += (0.022 - 0.017 * G(y + 43, 17)) * w * smooth(-28, 52, w)


def acetato(nome, caminho, raio, eixo, espessura, fechado=False):
    """Seção de acetato abaulada nas arestas e plana no centro."""

    def unitario(v):
        return v / np.linalg.norm(v, axis=1, keepdims=True)

    tangente = np.roll(caminho, -1, 0) - np.roll(caminho, 1, 0)
    if not fechado:
        tangente[0] = caminho[1] - caminho[0]
        tangente[-1] = caminho[-1] - caminho[-2]
    lateral = unitario(np.cross(eixo, tangente))
    normal = unitario(np.cross(tangente, lateral))
    t = np.arange(32) * np.pi / 16

    def secao(a):
        return np.sign(a) * np.abs(a) ** 0.54

    perfil = lateral[:, None] * secao(np.cos(t))[None, :, None]
    perfil += normal[:, None] * secao(np.sin(t))[None, :, None] * espessura
    grid(nome, caminho[:, None] + perfil * raio[:, None, None], "Armação", True, fechado)


def oculos():
    # Frente em coordenadas locais. Os dois aros têm um perfil
    # mais espesso no alto e se afinam junto às maçãs.
    t = np.linspace(0, 2 * np.pi, 144, endpoint=False)
    u = np.sign(np.cos(t)) * np.abs(np.cos(t)) ** 0.63
    v = np.sign(np.sin(t)) * np.abs(np.sin(t)) ** 0.69
    for side in (-1, 1):
        x = 31.99 + 24.11 * u * (1 + 0.157 * v) + 0.53 * v
        y = -7.23 + 18.21 * v + 0.81 * u
        y -= 0.44 * smooth(-0.39, -1, v) * G(u, 0.57)
        x -= 0.76 * smooth(0.45, 1, u) * smooth(0.61, -0.27, v)
        # Plano curvo da armação. O canto externo está na linha da
        # dobradiça e a parte interna acompanha a lateral do nariz.
        w = 78.19 - 4.56 * u + 2.18 * v
        w += 2.46 * G(x - 14, 6) * G(y + 21, 5.7) + 1.11 * G(x - 9, 4) * G(y + 16, 4.6)
        r = (
            2.33
            + 1.34 * smooth(-0.46, 0.91, v)
            + 0.47 * G(x - 8, 7)
            + 0.58 * smooth(43, 58, x) * smooth(0.23, 0.8, v)
        )
        acetato("Aro" + str(side), np.stack((side * x, y, w), -1), r, (0, 0, 1), 1.06, True)
        path = path3(
            [
                (side * x, y, w)
                for x, y, w in [
                    (53, 7.53, 83.44),
                    (56.7, 7.87, 81.15),
                    (59.88, 9.37, 63),
                    (64.1, 7.36, 38),
                    (68.93, 4.6, 11),
                    (68.89, 2.74, -12),
                    (68.42, 1.12, -26),
                    (70.51, -2.23, -35.61),
                    (69.87, -13.03, -48.86),
                ]
            ],
            72,
        )
        r = spline(
            np.linspace(0, 1, len(path)),
            [(0, 4.28), (0.19, 3.42), (0.53, 4.58), (0.82, 2.98), (0.96, 2.56), (1, 1.49)],
        )
        acetato(
            "Haste" + str(side),
            path,
            r,
            (1, 0, 0),
            (0.5 + 0.91 * smooth(-20, -43, path[:, 2]))[:, None, None],
        )
        # Dobradiça frontal de acetato. O pino prende a haste sob a aba.
        phi, teta = np.meshgrid(
            np.linspace(0, 2 * np.pi, 40, endpoint=False), np.linspace(-1.57, 1.57, 24)
        )

        def curva(t):
            return np.sign(t) * np.abs(t) ** 0.48

        uu, vv = curva(np.cos(phi)) * curva(np.cos(teta)), curva(np.sin(teta))
        frente = curva(np.sin(phi)) * curva(np.cos(teta))
        p = np.stack(
            (
                side * (55.29 + 5.02 * uu),
                6.39 + 4.51 * vv - 0.68 * uu,
                80.45 + 5.33 * frente - 1.13 * uu,
            ),
            -1,
        )
        grid("Dobradiça" + str(side), p, "Armação", True, flip=side > 0)
        ball("Rebite" + str(side), [side * 54.51, 6.81, 87.28], [1.66, 1.56, 2.44], "Aço", n=18)
        ball(
            "Rebite lateral" + str(side), [side * 63.61, 9.08, 54.87], [1.1, 1.01, 1.18], "Aço", n=14
        )
    ponte = path3(
        [(-13, 7.96, 84.2), (-8, 5.68, 85.42), (0, 4.55, 86.1), (8, 5.68, 85.42), (13, 7.96, 84.2)]
    )
    tube("Ponte", ponte, 4.71 - 0.72 * (ponte[:, 0] / 12) ** 2, "Armação", n=18)


def projetar(nome, x, y, w, col, estado):
    # Plano facial da ficha, em unidades locais. A profundidade de
    # repouso e a das chaves usam o mesmo campo contínuo de deslocamento.
    a = np.abs(x)
    face = smooth(10, 68, w)
    boca = G(y + 49, 12) * G(a, 24)
    queixo = G(y + 69, 12) * G(a, 27)
    nariz = G(y + 29, 10) * G(a, 15)
    y += face * (0.73 + 2.46 * nariz + 0.84 * boca + 0.28 * queixo)
    w -= face * (5.86 + 1.34 * nariz - 2.31 * boca + 2.87 * queixo)
    if nome == "Rosto":
        y -= 3.6 * G(w - 39, 16) * G(y + 79, 13) * G(a, 29)
        y += 1.38 * G(w - 62, 19) * G(y + 86, 9) * G(a, 25)

        # Leitura lateral do lábio, do queixo e da nuca.
        w += (
            face * G(a, 18) * (2.6 * G(y + 45, 3.93) - 1.44 * G(y + 54, 4.83) + 3.11 * G(y + 39, 4.3))
        )
        w -= 5.1 * G(w + 59, 25) * G(y + 58, 21)
        y += 1.41 * G(y + 75, 21) * G(w - 58, 28)
        w += 0.43 * G(y + 73, 8.51) * G(a, 12) * face
        # Columela, narinas e transição para a bochecha.
        bulbo = G(a, 11) * G(y + 32, 6.5) * smooth(65, 86, w)
        y -= 2.19 * bulbo
        w += 0.31 * bulbo
        col += bulbo[..., None] * [0.11, 0.028, 0.013]
        col *= 1 - (G(a - 11.1, 3.89) * G(y + 33.74 - 0.26 * (a - 10), 1.34) * face)[..., None] * [
            0.48,
            0.71,
            0.72,
        ]
        col *= 1 - (G(a - 16.3, 1.82) * G(y + 29, 4.43) * face)[..., None] * [0.21, 0.35, 0.35]
        col += (G(x, 3.8) * G(y + 27, 2.63) * face)[..., None] * [0.13, 0.125, 0.112]
        col *= 1 - (G(y + 29, 3.69) * G(a - 32, 18) * face)[..., None] * [0.083, 0.128, 0.132]

        # Maçã do rosto até a comissura.
        maca = G(a - 34, 15) * G(y + 33, 13) * face
        w += 2.73 * maca
        col += maca[..., None] * [0.21, 0.066, 0.04]
        if estado in ("repouso", "piscar"):
            canto = G(a - 30, 7) * G(y + 43, 4) * face
            w -= 0.77 * canto
            y += 0.29 * canto - 0.36 * G(y + 48, 6) * G(x, 15) * face
            vinco = G(y + 41.4 - 0.72 * (a - 31), 1.38) * G(a - 31.2, 3.64) * face
            col *= 1 - vinco[..., None] * [0.16, 0.23, 0.22]
            col += (G(y + 53, 2.22) * G(x, 16) * face)[..., None] * [0.058, 0.011, 0.008]
            col *= 1 - (G(y + 57, 1.95) * G(x, 14) * face)[..., None] * [0.101, 0.17, 0.17]
        # Forma e luz do mento.
        x += np.sign(x) * smooth(11, 31, a) * 0.25 * G(y + 71, 8)
        col += (G(y + 68, 5) * G(x, 13) * face)[..., None] * [0.129, 0.045, 0.019]
        col *= 1 - (G(y + 81, 6) * G(x, 25) * face)[..., None] * [0.175, 0.211, 0.231]
    if nome.startswith(("Rosto", "Sobrancelha", "Pálpebra")):
        x += np.sign(x) * smooth(11, 31, a) * 0.91 * G(y - 32, 12)
    if nome.startswith(("Globo", "Íris", "Pupila", "Brilho", "Pálpebra", "Rosto", "Sobrancelha")):
        w += 2.38 * G(y + 5, 12) * G(a - 26, 16) * face
    if nome.startswith(("Aro", "Dobradiça", "Rebite", "Haste", "Ponte")):
        w += face * (1.6 * smooth(-11, 8, y) - 0.43 * smooth(-9, -25, y))
        y += 0.39 * face

    if nome == "Rosto":
        # Encurtar a transição ao lóbulo nasal e suavizar a base.
        eixo = face * smooth(12, 4, a) * smooth(-40, -35, y) * smooth(-14, -20, y)
        ponta = spline(
            y,
            [
                (-40, 80),
                (-38, 82),
                (-36, 85),
                (-33, 90.6),
                (-30, 93.4),
                (-26, 94.8),
                (-23, 94.3),
                (-20, 92.2),
                (-16, 86.5),
                (-10, 79),
            ],
        )
        w += (ponta - 0.063 * x * x - w) * eixo
        col *= 1 - (G(y + 37, 2.17) * G(x, 13) * face)[..., None] * [0.27, 0.43, 0.46]
        col += (G(y + 30, 5.6) * G(a - 13, 4) * face)[..., None] * [0.157, 0.073, 0.04]
        w -= 1.52 * G(y + 31, 3.1) * G(a - 17.8, 2.53) * face
        w += 1.1 * G(y + 37, 5.9) * G(a - 23, 6.5) * face

        # Retirar o degrau de luz entre a base da cabeça e a nuca.
        x -= np.sign(x) * G(a - 36, 12) * G(y + 69, 12) * smooth(4, -24, w) * 3.78
        col += (G(y + 65, 12) * G(w + 8, 28))[..., None] * [0.124, 0.049, 0.024]
        col += (G(y + 69, 10) * G(w - 31, 29))[..., None] * [0.07, 0.031, 0.021]

        # Sombra curta sob a asa e o filtro, acima da comissura.
        col *= 1 - (G(y + 38.6, 3.81) * G(a, 13) * face)[..., None] * [0.21, 0.32, 0.29]
        col += (G(y + 36.5, 3.6) * G(a - 14.3, 2.84) * face)[..., None] * [0.083, 0.043, 0.026]
        col *= 1 - (G(y + 29, 3.84) * G(a - 17.1, 1.79) * face)[..., None] * [0.19, 0.24, 0.21]
        w += 1.89 * G(y + 28, 4.1) * G(a - 13, 3.1) * face
        w -= 1.37 * G(y + 44, 5.5) * G(a - 29, 8.3) * face
        y -= 0.93 * G(y + 45, 6) * G(a - 29, 8.3) * face
        if estado in ("repouso", "piscar"):
            y -= 0.68 * G(y + 50, 6) * G(a, 23) * face
            col += (G(y + 43.8, 3.85) * G(a - 33, 6.66) * face)[..., None] * [0.175, 0.051, 0.022]
            col *= 1 - (G(y + 50.1 - 0.0065 * x * x, 1.3) * G(a, 29) * face)[..., None] * [
                0.17,
                0.39,
                0.34,
            ]
    if nome.startswith(("Globo", "Íris", "Brilho", "Pupila")) and estado == "susto":
        w -= 0.61 * smooth(-6, -13, y)

    if nome.startswith(("Dobradiça", "Rebite", "Haste")):
        w += 2.01 * smooth(23, 61, w)
        y += 0.84 * smooth(18, 57, w)
        x -= np.sign(x) * 2.14 * smooth(37, 60, w) * smooth(54, 63, a)
    if nome == "Rosto":
        w -= 5.32 * G(a - 14, 4.87) * G(y + 22.4, 5.18) * face
        # Apoio posterior sem degrau abaixo das orelhas.
        y += 1.14 * G(y + 86, 13) * G(w - 27, 22) * G(x, 26)
        y -= 3.08 * G(y + 82, 8) * G(w - 66, 13) * G(x, 18)
        w += 0.16 * G(y + 78, 6) * G(x, 9) * face
        w -= 3.18 * G(y + 49, 22) * G(w + 64, 22)
        # Curvatura da testa e junção malar.
        w -= 7.36 * G(y - 69, 17) * G(w - 14, 48)
        x -= np.sign(x) * 0.17 * G(y - 52, 11) * smooth(37, 61, a)
        x += np.sign(x) * 3.24 * G(y + 47, 17) * smooth(38, 53, a) * smooth(11, 51, w)
        # Filtro curto e contínuo até o lábio superior.
        w += 1.14 * G(y + 41, 3.13) * G(a, 13) * face
        col += (G(y + 44, 3.7) * G(x, 14) * face)[..., None] * [0.086, 0.046, 0.023]
        col *= 1 - (G(a - 33, 3.41) * G(y + 40.3 - 0.56 * (a - 32), 1.22) * face)[..., None] * [
            0.23,
            0.34,
            0.36,
        ]
        if estado in ("repouso", "piscar"):
            w -= 1.17 * G(y + 45, 4.61) * G(a - 31, 8) * face
            col += (G(y + 42, 7.1) * G(a - 31, 8) * face)[..., None] * [0.065, 0.038, 0.026]
            w -= 1.11 * G(y + 55, 3.4) * G(a, 14) * face

        col *= 1 - (G(y + 45.7 - 0.48 * (a - 28), 1.27) * G(a - 29, 4.71) * face)[..., None] * [
            0.21,
            0.34,
            0.33,
        ]
        # Separação suave entre nariz, malar e filtro.
        col += (G(y + 29, 5.81) * G(a - 11.4, 6.9) * face)[..., None] * [0.147, 0.035, 0.021]
        col *= 1 - (G(y + 32.73 - 0.29 * (a - 11), 1.02) * G(a - 11.02, 3.41) * face)[..., None] * [
            0.34,
            0.49,
            0.44,
        ]
        col += (G(y + 31, 3.42) * G(x, 6.5) * face)[..., None] * [0.111, 0.021, 0.007]
        # Luz no canto lateral, meia sombra progressiva no maxilar.
        col += (G(y + 18, 13) * G(a - 44, 11) * face)[..., None] * [0.149, 0.065, 0.038]
        col *= 1 - (G(y + 68, 15) * G(a - 28, 17) * face)[..., None] * [0.08, 0.125, 0.13]
    if nome.startswith("Íris"):
        col += 0.13 * (np.mean(col, axis=1, keepdims=True) - col)

    if nome == "Rosto":
        # Prolongar as bochechas até os cantos. O sulco fica estreito.
        w += 0.28 * G(a - 32, 7.3) * G(y + 43, 6) * face
        w += 1.72 * G(a - 19, 9.8) * G(y + 67, 12) * face
        w += 0.53 * G(y + 47, 3.41) * G(a, 10) * face
        col += (G(a - 30, 7.13) * G(y + 45, 4.96) * face)[..., None] * [0.108, 0.049, 0.023]
        y += 0.57 * G(a, 14) * G(y + 50, 5.2) * face
        col *= 1 - (G(a - 30, 2.66) * G(y + 44.41 - 0.55 * (a - 29), 1.34) * face)[..., None] * [
            0.268,
            0.351,
            0.332,
        ]

        # Ajustar a curva inferior do queixo.
        x += np.sign(x) * 1.43 * G(y + 69, 8) * smooth(17, 38, a)
        y -= 1.28 * G(y + 80, 10) * G(a - 19, 13) * smooth(29, 65, w)
        # A borda do acetato escurece o alto da bochecha.
        col *= 1 - (G(y + 28.61 - 0.015 * (a - 31) ** 2, 2.24) * G(a - 32, 17) * face)[..., None] * [
            0.24,
            0.29,
            0.27,
        ]
        col += (G(y + 28, 5.8) * G(a - 14, 4.93) * face)[..., None] * [0.134, 0.069, 0.045]
        col *= 1 - (G(y + 39, 3.19) * G(a, 9) * face)[..., None] * [0.134, 0.256, 0.271]

        # Robustez da asa e a transição para o plano lateral.
        x += np.sign(x) * 0.64 * G(a - 12, 6.3) * G(y + 32, 6.4) * smooth(64, 85, w)
        w += 0.93 * G(a - 11, 6.4) * G(y + 32.4, 5.1) * smooth(67, 78, w)
        w -= 1.38 * G(a - 30, 8.3) * G(y + 46, 7) * face
        col += (G(a - 29, 8) * G(y + 44, 4.61) * face)[..., None] * [0.047, 0.028, 0.009]
        col *= 1 - (G(y + 44.65 - 0.67 * (a - 30), 0.92) * G(a - 31, 4.22) * face)[..., None] * [
            0.32,
            0.49,
            0.48,
        ]
        w += 0.79 * G(a - 29, 12) * G(y + 22.3, 5.1) * face
        x += np.sign(x) * 3.31 * G(a - 55, 9) * G(y + 14, 16) * smooth(7, 42, w)

        w -= 0.7 * G(x, 9) * G(y + 53, 3.11) * face
        col += (G(y + 50, 2.42) * G(x, 21) * face)[..., None] * [0.068, 0.021, 0.008]
        col *= 1 - (G(y + 52.7, 1.73) * G(a, 18) * face)[..., None] * [0.13, 0.15, 0.19]
        col += (G(y + 54.7, 1.74) * G(a, 11.2) * face)[..., None] * [0.108, 0.063, 0.035]
        col *= 1 - (G(y + 29, 5) * G(a - 16.92, 1.59) * face)[..., None] * [0.27, 0.29, 0.27]
        col += (G(y + 34, 4.6) * G(a - 10, 6.3) * face)[..., None] * [0.096, 0.045, 0.029]
        col *= 1 - (G(y + 76.3, 5.73) * G(x, 20) * face)[..., None] * [0.071, 0.077, 0.096]

    # Avançar as margens da pálpebra de modo contínuo até a esclera.
    if nome.startswith(("Globo", "Pálpebra", "Íris", "Pupila", "Brilho", "Rosto", "Sobrancelha")):
        w += 2.28 * face * G(y + 7, 12) * G(a - 29, 16)
    if nome == "Rosto":
        col += (G(a - 28, 7.01) * G(y + 46, 3.84) * face)[..., None] * [0.069, 0.049, 0.025]
        col *= 1 - (G(y + 49.9 - 0.0056 * x * x, 0.91) * G(x, 23) * face)[..., None] * [
            0.18,
            0.28,
            0.23,
        ]
        w += 0.58 * G(y + 54, 2.7) * G(a, 14) * face
        w -= 0.48 * G(y + 57, 2.8) * G(a, 13) * face
        # Meia sombra na órbita, seguindo o aro.
        col *= 1 - (G(a - 18, 7.03) * G(y + 9, 12) * face)[..., None] * [0.061, 0.14, 0.18]

        if estado == "susto":
            vinco = G(y + 47, 6.5) * smooth(18, 25, a) * smooth(41, 31, a) * face
            for _ in range(90):
                w += 0.186 * vinco * (np.roll(w, -1, 0) + np.roll(w, 1, 0) - 2 * w)
            w += 1.15 * vinco
        if estado == "esforco":
            y += 2.06 * G(x, 14.4) * G(y + 55, 4.33) * face

        # O plano lateral sustenta o aro e recebe luz sob o olho distante.
        w += 3.41 * G(a - 48, 10) * G(y + 17, 22) * smooth(7, 37, w)
        x += np.sign(x) * 1.52 * G(a - 47, 9.4) * G(y + 20, 20) * smooth(19, 43, w)
        col += (G(a - 49, 14) * G(y + 9, 17) * face)[..., None] * [0.16, 0.083, 0.062]
        # Arredondar a ponta sem aumentar sua projeção.
        w += 1.01 * G(a - 8, 4.2) * G(y + 31, 4.3) * smooth(73, 84, w)
        y -= 0.65 * G(x, 8) * G(y + 34, 4.4) * face
        if estado in ("repouso", "piscar"):
            y -= 0.76 * G(x, 14) * G(y + 51, 5) * face
            w += 0.18 * G(a - 28, 9.72) * G(y + 45, 5) * face
            col += (G(y + 47, 4.91) * G(a - 22, 9) * face)[..., None] * [0.088, 0.04, 0.029]
        # Transição do queixo com o pescoço.
        y += 1.57 * G(y + 84, 8) * G(w - 38, 17) * G(a, 21)
        w -= 0.18 * G(y + 66, 9) * G(a, 17) * face

    if nome == "Rosto" and estado in ("repouso", "piscar"):
        # Uma linha única de contato entre os lábios.
        linha = (y[64] + y[67]) * 0.5
        faixa = smooth(39, 65, w) * smooth(36, 25, a)
        labio = G(y - linha, 3.4) * faixa
        col += (labio * 0.39)[..., None] * ([0.861, 0.344, 0.207] - col)
        col *= 1 - (faixa * G(y - linha, 0.88))[..., None] * [0.51, 0.76, 0.72]
        col += (G(y - linha + 2.4, 1.49) * faixa * G(a, 14))[..., None] * [0.071, 0.014, 0.013]
        y += 0.77 * G(y + 46, 5) * G(a - 31, 6.53) * faixa
        w -= 0.71 * G(y + 47, 5.72) * G(a - 26, 8.31) * faixa

        # Redistribuir o arco desde a linha média, em vez de dobrar só o canto.
        delta = G(y - linha, 8.16) * smooth(33, 56, w) * G(a - 30.4, 10.31)
        y += 1.83 * delta
        w -= 1.34 * delta
        w += 0.78 * G(y + 54, 2.24) * G(a, 17) * face
        col += (
            (delta * 0.56)[..., None]
            * ([0.764, 0.292, 0.182] - col)
            * smooth(1, 3, abs(y - linha - 1.83 * delta))[..., None]
        )
        col *= 1 - (G(y + 44.66 - 0.56 * (a - 31), 1.28) * G(a - 31.84, 3.85) * face)[..., None] * [
            0.28,
            0.41,
            0.39,
        ]

        # Evitar que a luz difusa apague a linha de contato.
        col += (G(y + 54.2, 2) * G(a, 16.3) * face)[..., None] * [0.089, 0.013, 0.015]
        col *= 1 - (G(y + 58.2, 2.38) * G(a, 13) * face)[..., None] * [0.063, 0.081, 0.097]
    if nome == "Rosto":
        col += (G(y + 29, 5) * G(a - 12.15, 3.16) * face)[..., None] * [0.157, 0.078, 0.064]
        col *= 1 - (G(y + 34.3, 1.21) * G(a - 10.44, 3.31) * face)[..., None] * [0.14, 0.17, 0.2]
        w -= 0.75 * G(y + 38, 3.1) * G(x, 10) * face
        col += (G(y + 42, 4.5) * G(a - 22, 7.18) * face)[..., None] * [0.128, 0.058, 0.036]
        col += (G(y + 72, 6.17) * G(a, 11.32) * face)[..., None] * [0.116, 0.056, 0.028]

        # Suavizar os volumes laterais entre o ramo da mandíbula e a nuca.
        faixa = G(y + 65, 15) * smooth(8, -21, w) * smooth(21, 33, a)
        for _ in range(66):
            for dim in (x, w, y):
                dim[1:-1] += (
                    0.146
                    * faixa[1:-1]
                    * (
                        dim[:-2]
                        + dim[2:]
                        + np.roll(dim[1:-1], 1, 1)
                        + np.roll(dim[1:-1], -1, 1)
                        - 4 * dim[1:-1]
                    )
                )
        x -= np.sign(x) * faixa * 2.6
        y += 1.36 * faixa
        x += np.sign(x) * 2.43 * G(a - 49, 9) * G(y + 12, 16) * smooth(13, 43, w)
        w += 2.49 * G(a - 50, 12) * G(y + 10, 19) * smooth(9, 42, w)
        w += 1.75 * G(y + 35, 5.23) * G(a - 23, 7.1) * face
        y -= 0.09 * G(y + 45, 4.46) * G(a - 29, 6) * face
        w += 0.85 * G(y + 45, 5.76) * G(a - 25, 6.7) * face

        # Conservar a depressão curta atrás da asa e a luz da ponta.
        w += 1.16 * G(a - 13.3, 3.47) * G(y + 29.1, 3.98) * face
        col += (G(a - 10.49, 5.03) * G(y + 31, 3.91) * face)[..., None] * [0.069, 0.029, 0.016]
        col *= 1 - (G(a - 17.18, 1.17) * G(y + 28.32, 3.76) * face)[..., None] * [0.22, 0.29, 0.32]
        if estado in ("repouso", "piscar"):
            w -= 1.62 * G(a - 17, 10) * G(y + 48, 6.4) * face
            col += (G(a - 24, 7.84) * G(y + 46, 4.16) * face)[..., None] * [0.111, 0.074, 0.039]
            col *= 1 - (G(y + 45.61 - 0.62 * (a - 30), 1.21) * G(a - 30, 4.4) * face)[..., None] * [
                0.25,
                0.37,
                0.36,
            ]

        # Plano malar, canto do sorriso e limite da mandíbula.
        w += 1.91 * G(a - 36, 12) * G(y + 32, 12) * face
        col *= 1 - (G(y + 30 - 0.011 * (a - 31) ** 2, 3.47) * G(a - 33, 17) * face)[..., None] * [
            0.21,
            0.28,
            0.29,
        ]
        w += 0.93 * G(y + 72, 5.11) * G(a, 10) * face
        y -= 1.71 * G(y + 82, 7.54) * G(w - 46, 14.32) * G(a, 19)
        if estado in ("repouso", "piscar"):
            w -= 2.05 * G(y + 47, 6.4) * G(a - 28, 8.3) * face
            y -= 0.82 * G(y + 46, 5.94) * G(a - 29, 7.81) * face
            w -= 0.87 * G(y + 48.4, 2.81) * G(a, 17) * face
            col += (G(y + 46, 4.34) * G(a - 32, 7.6) * face)[..., None] * [0.116, 0.079, 0.062]
            col *= 1 - (G(y + 46.52 - 0.41 * (a - 30), 1.17) * G(a - 31, 4.6) * face)[..., None] * [
                0.31,
                0.51,
                0.49,
            ]

        col *= 1 - (G(a - 58, 3.17) * G(y + 41, 4.33) * G(w + 6, 8.6))[..., None] * [0.13, 0.26, 0.24]
        # Reduzir o brilho e a largura das covinhas.
        regiao = G(a - 26, 11.1) * G(y + 44, 8.57) * face
        if estado in ("repouso", "piscar"):
            for _ in range(88):
                w += 0.18 * regiao * (np.roll(w, -1, 0) + np.roll(w, 1, 0) - 2 * w)
            col += regiao[..., None] * ([0.745, 0.272, 0.151] - col) * 0.47
            col *= 1 - (G(y + 46.7 - 0.38 * (a - 30), 0.93) * G(a - 30.66, 6.9) * face)[..., None] * [
                0.45,
                0.62,
                0.68,
            ]
            w += 0.98 * G(a - 27.1, 6) * G(y + 45, 4.7) * face

    if nome.startswith(("Globo", "Pálpebra", "Íris", "Pupila", "Brilho")):
        w -= 0.45 * G(a - 42, 6.69) * G(y - 1, 5.61)
        y -= 0.89 * G(a - 40, 6.15) * G(y - 1, 6.55)

    if nome == "Rosto":
        col += (
            (G(y + 44.42, 6.83) * G(a - 26, 9) * face)[..., None]
            * ([0.69, 0.257, 0.145] - col)
            * 0.29
        )
        col *= 1 - (G(y + 45.8 - 0.47 * (a - 30), 1.16) * G(a - 31, 4.72) * face)[..., None] * [
            0.38,
            0.55,
            0.48,
        ]
        w += 1.19 * G(y + 42, 5.21) * G(a - 25, 7.14) * face
        col *= 1 - (G(a - 55, 3.37) * G(y + 42, 5.34) * G(w + 7, 6.3))[..., None] * [0.3, 0.49, 0.53]

    if nome == "Rosto" and estado in ("repouso", "piscar"):
        # Manter a pequena covinha arredondada no canto.
        canto = G(a - 31, 5.17) * G(y + 45.61, 4.8) * face
        col *= 1 - canto[..., None] * [0.18, 0.26, 0.31]
        w -= 1.36 * canto
        w += 1.67 * G(a - 30, 6.94) * G(y + 42.34, 3.52) * face
        col += (G(y + 53.14, 2.91) * G(a, 18) * face)[..., None] * [0.089, 0.027, 0.022]

    if nome == "Rosto":
        # Modelar o plano de apoio da mandíbula e a pele ao redor da boca.
        x -= np.sign(x) * 0.71 * G(y + 70, 6.81) * smooth(24, 45, a)
        w -= 0.89 * G(x, 14) * G(y + 70, 7) * face
        if estado == "susto":
            apoio = G(y + 47, 6.8) * smooth(17, 24, a) * smooth(37, 29, a) * face
            col += apoio[..., None] * ([0.77, 0.292, 0.177] - col) * 0.83
            for _ in range(72):
                w += (
                    0.14
                    * apoio
                    * (
                        np.roll(w, -1, 1)
                        + np.roll(w, 1, 1)
                        + np.roll(w, -1, 0)
                        + np.roll(w, 1, 0)
                        - 4 * w
                    )
                )
        if estado in ("repouso", "piscar"):
            w -= 1.59 * G(a - 34, 5.77) * G(y + 45, 5.68) * face
            w += 0.91 * G(a, 10.7) * G(y + 51.74, 2.95) * face
            col *= 1 - (G(y + 49.79 - 0.00466 * a * a, 0.89) * G(a - 9, 19.11) * face)[..., None] * [
                0.22,
                0.31,
                0.31,
            ]

    if nome == "Rosto" and estado in ("repouso", "piscar"):
        y += 2.17 * G(y + 47, 5.81) * G(a - 31, 7.46) * face
        y += 0.89 * G(y + 49, 9.87) * G(a, 22.41) * face
        w -= 0.81 * G(y + 48, 5.13) * G(a - 31, 5.21) * face
        col += (G(y + 42, 6.13) * G(a - 17, 10.16) * face)[..., None] * [0.131, 0.052, 0.024]
    if nome == "Rosto":
        # O plano da têmpora retorna até a maçã.
        area = G(a - 47, 9.26) * G(y + 18, 13) * smooth(25, 40, w)
        w += 1.58 * area
        x += np.sign(x) * 1.91 * area
        col *= 1 - (G(y + 27, 3.21) * G(a - 30, 14.39) * face)[..., None] * [0.094, 0.12, 0.149]
        if estado in ("repouso", "piscar"):
            col += (
                (G(y + 53.79, 2.16) * G(a, 15) * face)[..., None]
                * ([0.972, 0.353, 0.199] - col)
                * 0.46
            )

    if nome == "Rosto" and estado in ("repouso", "piscar"):
        col *= 1 - (G(y + 49.51 - 0.00612 * a * a, 1.27) * G(a, 27) * face)[..., None] * [
            0.31,
            0.49,
            0.52,
        ]
        w += 0.71 * G(y + 53, 3.73) * G(a - 11, 12) * face
    if nome.startswith("Globo"):
        col *= 1 - (smooth(34, 46, a) * smooth(59, 69, w))[..., None] * [0.34, 0.36, 0.39]

    if nome == "Rosto":
        # Recuperar a curva até o canto e a borda curta do lábio.
        area = G(y + 44, 7.71) * G(a - 28, 9.32) * face
        if estado in ("repouso", "piscar"):
            col += (G(y + 43.36, 3.6) * G(a - 29, 8.9) * face)[..., None] * [0.184, 0.105, 0.068]
            col *= 1 - (G(y + 45.13 - 0.39 * (a - 30), 1.31) * G(a - 29.73, 5.19) * face)[
                ..., None
            ] * [0.43, 0.56, 0.51]
            w += 1.32 * area
            w -= 1.26 * G(y + 45, 4.16) * G(a - 32, 4.91) * face
    if nome.startswith(("Globo", "Pálpebra", "Íris", "Pupila", "Brilho")):
        w -= 0.93 * G(a - 35, 8.63) * G(y + 11, 7.52)

    if nome.startswith(("Aro", "Dobradiça", "Rebite", "Haste")):
        # Fechar o ângulo junto às têmporas sem inclinar a ponte.
        lateral = smooth(35, 55, a) * smooth(51, 72, w)
        x -= np.sign(x) * 1.28 * lateral
        w -= 2.01 * lateral
    if nome == "Rosto":
        col *= 1 - (G(a - 34, 8.3) * G(y + 43, 3.42) * face)[..., None] * [0.13, 0.19, 0.21]
        col += (G(y + 44, 4.68) * G(a - 24, 8.47) * face)[..., None] * [0.086, 0.039, 0.018]
        if estado in ("repouso", "piscar"):
            y += 0.91 * G(y + 45, 4.68) * G(a - 32, 6.78) * face
            w -= 0.51 * G(y + 45, 5.87) * G(a - 29, 7.38) * face
            w += 0.47 * G(y + 51, 3.14) * G(a - 17, 10.81) * face

    if nome == "Rosto":
        zona = G(y + 42.7, 6.28) * G(a - 27.8, 8.01) * face
        col += 0.59 * zona[..., None] * ([0.706, 0.261, 0.139] - col)
        if estado in ("repouso", "piscar"):
            col *= 1 - (G(y + 44.23 - 0.42 * (a - 31), 1.29) * G(a - 30, 5.9) * face)[..., None] * [
                0.38,
                0.63,
                0.56,
            ]
            w += 0.43 * G(y + 54, 3.16) * G(a, 14.18) * face
            y += 0.68 * G(y + 47, 4.33) * G(a - 27, 6.71) * face
        w -= 0.96 * G(y + 69, 8.9) * G(a, 11) * face
        w += 0.37 * G(y + 76, 5.03) * G(a, 14) * face
    if nome.startswith(("Globo", "Íris", "Pupila", "Brilho", "Pálpebra")):
        w -= 0.46 * G(a - 33, 6.38) * G(y + 10, 5.48)

    if nome == "Rosto":
        if estado == "susto":
            zona = G(y + 46, 6.39) * G(a - 22, 5.11) * face
            for _ in range(48):
                w += (
                    0.16
                    * zona
                    * (
                        np.roll(w, -1, 1)
                        + np.roll(w, 1, 1)
                        + np.roll(w, -1, 0)
                        + np.roll(w, 1, 0)
                        - 4 * w
                    )
                )
            w -= 0.77 * zona
        if estado in ("repouso", "piscar"):
            # Espessura aparente do lábio inferior e luz sobre a comissura.
            y -= 0.53 * G(y + 53.33, 3.45) * G(a, 16.8) * face
            col += (G(y + 53.24, 1.97) * G(a, 18.63) * face)[..., None] * [0.114, 0.038, 0.017]
            for _ in range(19):
                k = G(y + 44.78, 7.71) * G(a - 27.61, 10.21) * face
                w += (
                    0.16
                    * k
                    * (
                        np.roll(w, -1, 1)
                        + np.roll(w, 1, 1)
                        + np.roll(w, -1, 0)
                        + np.roll(w, 1, 0)
                        - 4 * w
                    )
                )
            col *= 1 - (G(y + 44.7 - 0.53 * (a - 30), 0.94) * G(a - 31.12, 5.31) * face)[
                ..., None
            ] * [0.41, 0.63, 0.61]

    if nome == "Rosto":
        # Passagem gradual entre a ponta do queixo e o maxilar.
        faixa = smooth(47, 25, a) * G(y + 74, 9.41) * face
        for _ in range(34):
            w += 0.19 * faixa * (np.roll(w, -1, 0) + np.roll(w, 1, 0) - 2 * w)
        if estado in ("repouso", "piscar"):
            col += (
                (G(y + 53, 3.71) * G(a, 17.39) * face)[..., None]
                * ([0.883, 0.277, 0.137] - col)
                * 0.4
            )
            w += 0.54 * G(y + 50, 3.76) * G(a - 14, 9.13) * face

    if nome == "Rosto":
        # Repouso do músculo ao lado da boca e suavização do filtro.
        bochecha = smooth(13, 24, a) * G(a - 28, 13) * G(y + 44, 9.13) * face
        if estado in ("repouso", "piscar"):
            for _ in range(96):
                w += 0.19 * bochecha * (np.roll(w, -1, 1) + np.roll(w, 1, 1) - 2 * w)
            w -= 1.05 * G(y + 44, 3.13) * G(a - 31.52, 5.2) * face
            col += bochecha[..., None] * ([0.738, 0.254, 0.138] - col) * 0.66
            col *= 1 - (G(y + 44.51 - 0.57 * (a - 30), 1.16) * G(a - 30.51, 5.87) * face)[
                ..., None
            ] * [0.47, 0.59, 0.61]
            w -= 1.08 * G(a, 10.6) * G(y + 42.91, 5.28) * face
        if estado == "susto":
            cobertura = smooth(16, 23, a) * smooth(36, 27, a) * G(y + 47, 8.71) * face
            for _ in range(106):
                w += 0.21 * cobertura * (np.roll(w, -1, 0) + np.roll(w, 1, 0) - 2 * w)
    if nome.startswith(("Pálpebra", "Globo", "Íris", "Pupila", "Brilho")):
        w -= 0.36 * G(a - 29, 6.91) * G(y + 11, 6.55)
        x += np.sign(x) * 0.86 * G(a - 26, 8.33) * G(y + 6, 11.31)

    if nome == "Rosto":
        if estado in ("repouso", "piscar"):
            # Recuperar a extensão do sorriso em perfil.
            w -= 1.04 * G(y + 44, 6.07) * G(a - 31, 5.96) * face
            y += 0.41 * G(y + 50, 7.54) * G(a, 21.3) * face
        w += 0.47 * G(y + 35, 3.89) * G(a - 24, 11.2) * face if estado in ("repouso", "piscar") else 0
    if nome.startswith(("Globo", "Pálpebra", "Íris", "Pupila", "Brilho")):
        x += np.sign(x) * 0.31 * G(a - 24, 9.38) * G(y + 4, 11.65)

    if nome == "Rosto":
        if estado in ("repouso", "piscar"):
            # Diminuir o vinco que parte da asa do nariz.
            faixa = G(a - 22, 8.2) * G(y + 43, 6.72) * face
            for _ in range(48):
                w += 0.21 * faixa * (np.roll(w, -1, 0) + np.roll(w, 1, 0) - 2 * w)
            y += 0.68 * G(y + 47, 6.33) * G(a - 16, 8.53) * face
            col *= 1 - (G(y + 49.88 - 0.0053 * a * a, 1.1) * G(a, 21) * face)[..., None] * [
                0.28,
                0.43,
                0.44,
            ]
            w += 0.61 * G(y + 50, 3.39) * G(a, 19) * face
        if estado == "susto":
            # Afastar as comissuras do traço do sorriso fechado.
            x += np.sign(x) * smooth(10, 21, a) * smooth(38, 22, a) * G(y + 46, 6.67) * face * 1.48
            w += 0.82 * G(a - 23, 5.17) * G(y + 46, 7.55) * face

    if nome == "Rosto":
        # Folga da maçã quando o sorriso sobe até a borda inferior do aro.
        w -= 0.86 * G(y + 27, 5.3) * G(a - 32, 9.6) * face
        if estado in ("repouso", "piscar"):
            w -= 0.68 * G(y + 42, 5.73) * G(a, 12.4) * face
            y += 0.22 * G(y + 49, 6.57) * G(a, 18.2) * face
            w += 0.77 * G(y + 51, 4.7) * G(a - 14, 8.7) * face
            w += 1.02 * G(y + 46, 5.73) * G(a - 25, 5.16) * face
        if estado == "susto":
            col += (
                0.82
                * (G(y + 48, 6.4) * G(a - 23, 5.3) * face)[..., None]
                * ([0.707, 0.262, 0.155] - col)
            )
    if nome.startswith(("Globo", "Pálpebra", "Íris", "Pupila", "Brilho")):
        # Abrir a margem inferior externa sem mover a pupila.
        y -= 0.58 * G(a - 39, 7.1) * G(y + 10, 4.3)
        w -= 0.67 * G(a - 39, 6.1) * G(y + 12, 6.3)

    if nome == "Rosto" and estado in ("repouso", "piscar"):
        w += 0.66 * G(y + 47.34, 4.96) * G(a - 20.24, 8.64) * face
        w -= 0.39 * G(y + 48, 6.31) * G(a, 12.16) * face
        y += 0.54 * G(y + 43.41, 4.3) * G(a - 29.15, 5.44) * face
        col += (G(y + 42.52, 3.71) * G(a - 25.66, 9.71) * face)[..., None] * [0.085, 0.042, 0.027]
        col *= 1 - (G(y + 43.79 - 0.47 * (a - 31), 1.13) * G(a - 31.61, 4.32) * face)[..., None] * [
            0.37,
            0.49,
            0.46,
        ]

    if nome == "Rosto":
        # Transição entre o pescoço e os cantos da mandíbula vistos por trás.
        peso = smooth(7, -27, w) * G(y + 68, 13.67) * smooth(14, 31, a)
        for _ in range(83):
            for p in (y, x, w):
                p[1:-1] += (
                    0.175
                    * peso[1:-1]
                    * (
                        p[2:]
                        + p[:-2]
                        + np.roll(p[1:-1], 1, 1)
                        + np.roll(p[1:-1], -1, 1)
                        - 4 * p[1:-1]
                    )
                )
        if estado in ("repouso", "piscar"):
            for _ in range(24):
                w += (
                    0.21
                    * G(y + 43, 7.11)
                    * G(a - 18, 15)
                    * face
                    * (np.roll(w, -1, 1) + np.roll(w, 1, 1) - 2 * w)
                )
            w -= 1.78 * G(a - 20, 9.63) * G(y + 46, 6.62) * face

    if nome.startswith("Haste"):
        # A ponta recua gradualmente sobre o pavilhão.
        x -= np.sign(x) * 1.21 * smooth(14, -19, w) * smooth(-49, -37, w)
        y += 0.93 * G(w + 24, 12)
    if nome == "Rosto":
        x -= np.sign(x) * 3.11 * G(y + 66, 12.39) * smooth(13, -23, w) * smooth(22, 37, a)
        t = smooth(-4, -15, y) * smooth(-35, -22, y) * G(a - 53, 9.83) * smooth(23, 48, w)
        x += np.sign(x) * 1.52 * t
        w += 1.22 * t
        if estado in ("repouso", "piscar"):
            t = G(y + 44, 8.21) * G(a - 32, 6.38) * face
            col += 0.68 * t[..., None] * ([0.709, 0.252, 0.152] - col)
            col *= 1 - (G(y + 43.2 - 0.39 * (a - 31), 1.16) * G(a - 31, 4.43) * face)[..., None] * [
                0.56,
                0.72,
                0.69,
            ]
            y -= 0.69 * G(y + 44, 6.3) * G(a - 30, 5.42) * face
            w += 0.89 * G(y + 44, 6.3) * G(a - 30, 5.42) * face
        if estado == "susto":
            # Apoio contínuo da mucosa nos dois cantos.
            plano = 73.51 - 0.41 * (a - 18) - 0.012 * (a - 18) ** 2
            peso = smooth(13.25, 18.9, a) * smooth(32, 23, a) * G(y + 48, 6.74) * face
            w += 0.96 * peso * (plano - w)
    if nome.startswith(("Globo", "Pálpebra", "Íris", "Pupila", "Brilho")):
        w -= 1.58 * G(a - 37, 4.91) * G(y + 12, 5.39)
        x += np.sign(x) * 0.54 * G(a - 24, 11) * G(y + 7, 9.94)

    if nome == "Rosto":
        x -= np.sign(x) * 1.8 * G(y - 5, 8.21) * G(w + 8, 14.21) * smooth(51, 64, a)
        if estado == "susto":
            zona = G(a - 21, 5) * G(y + 49, 5.31) * face
            w += 0.79 * zona
    if nome.startswith(("Globo", "Íris", "Brilho", "Pupila", "Pálpebra")) and estado == "susto":
        w -= 2.31 * smooth(-11, -19, y)
    if nome.startswith("Globo") and estado == "susto":
        w -= 6.58 * smooth(-12, -16.8, y)

    if nome.startswith("Haste"):
        y += 2.11 * G(w - 49, 17.34)
        y += 0.12 * (10 - y) * G(w - 54, 17.55)

    if nome.startswith("Aro"):
        x -= np.sign(x) * 1.08 * G(a - 54, 5.21) * G(y + 12, 11.31)

    if nome.startswith("Haste"):
        y += 0.08 * (9.81 - y) * G(w - 48, 13.3)

    if nome == "Rosto":
        w -= 1.42 * G(a - 38, 7.8) * G(y + 11, 8.73) * face
        if estado in ("repouso", "fala"):
            # Dar espaço ao canto externo e à margem inferior.
            w -= (
                face
                * G(y + 9.77, 7.2)
                * (3.36 * G(a - 38, 6.6) + 1.71 * G(a - 15, 4.32) + 1.79 * G(a - 25, 10.26))
            )

        if estado in ("repouso", "piscar"):
            # Limitar o sulco aos dois cantos.
            t = G(a - 32, 6.46) * G(y + 42, 6.66) * face
            col += 0.52 * t[..., None] * ([0.71, 0.251, 0.145] - col)
            w += 1.61 * t
        if estado == "susto":
            t = G(a - 20, 5.25) * G(y + 48, 6.14) * face
            col += 0.83 * t[..., None] * ([0.734, 0.245, 0.139] - col)
            w += 1.51 * t
        zona = G(y + 9, 11.5) * G(a - 53, 9.22) * smooth(32, 48, w)
        w += 3.26 * zona
        x += np.sign(x) * 1.61 * zona
        x -= np.sign(x) * 2.63 * G(y + 70, 9.31) * G(w + 5, 16.83) * smooth(21, 41, a)
        # Recuo conjunto do globo, margens e órbita sob a armação.
        t = (
            smooth(5.4, 16, a)
            * smooth(49, 34, a)
            * smooth(-24, -11, y)
            * smooth(14, 3, y)
            * smooth(28, 45, w)
        )
        w -= 2.86 * t
        w -= 0.78 * G(a - 34, 4.81) * G(y + 5, 6.66) * t
        w += 0.63 * G(a - 51, 7.46) * G(y + 9, 9.31) * smooth(24, 39, w)
        if estado in ("repouso", "piscar"):
            t = G(a - 26, 8.31) * G(y + 43, 5.46) * face
            x += np.sign(x) * 1.51 * t
            y += 0.71 * t
            col *= 1 - (G(y + 42.17 - 0.46 * (a - 31), 1.62) * G(a - 31.41, 2.19) * face)[
                ..., None
            ] * [0.37, 0.52, 0.61]
        w -= 1.83 * G(y + 70, 9.43) * G(a - 41, 9.71) * smooth(-9, -28, w)
        luz = G(a - 32, 18) * G(y + 29, 6.21) * face
        col += 0.33 * luz[..., None] * ([0.743, 0.273, 0.164] - col)
        if estado in ("repouso", "piscar"):
            y += 0.83 * G(a - 22, 7.4) * G(y + 43, 5.8) * face
            col *= 1 - (G(y + 49.11 - 0.0056 * a * a, 1.18) * G(a, 24) * face)[..., None] * [
                0.23,
                0.37,
                0.43,
            ]
        if estado in ("repouso", "piscar"):
            # Sorriso fechado, com uma única linha sobre o lábio.
            faixa = G(y + 48.8 - 0.004 * a * a, 3.87) * G(a, 25) * face
            for _ in range(14):
                w += 0.17 * faixa * (np.roll(w, -1, 0) + np.roll(w, 1, 0) - 2 * w)
            col *= 1 - (G(y + 49.11 - 0.005 * a * a, 1.01) * G(a, 25) * face)[..., None] * [
                0.09,
                0.13,
                0.14,
            ]
        # Volume da asa em três quartos.
        x += np.sign(x) * 1.41 * G(a - 11, 6.23) * G(y + 29, 5.81) * smooth(66, 76, w)
        if estado in ("repouso", "piscar"):
            t = G(a - 32, 6.31) * G(y + 42, 5.22) * face
            col += 0.71 * t[..., None] * ([0.716, 0.253, 0.16] - col)
            col *= 1 - (G(a - 31, 2.57) * G(y + 42 - 0.45 * (a - 30), 1.47) * face)[..., None] * [
                0.42,
                0.54,
                0.55,
            ]
            y += 0.86 * G(a - 17, 8.21) * G(y + 47, 4.91) * face
        # Suavizar a transição posterior da mandíbula para a nuca.
        area = G(y + 58, 16.46) * smooth(-1, -29, w)
        for _ in range(96):
            x += 0.227 * area * (np.roll(x, 1, 0) + np.roll(x, -1, 0) - 2 * x)
        if estado in ("repouso", "piscar"):
            t = G(a - 33, 7.23) * G(y + 41, 5.81) * face
            for _ in range(31):
                w += 0.192 * t * (np.roll(w, -1, 1) + np.roll(w, 1, 1) - 2 * w)
            col += 0.59 * t[..., None] * ([0.736, 0.251, 0.147] - col)
            col *= 1 - (G(a - 31, 2.54) * G(y + 41.46 - 0.57 * (a - 31), 1.31) * face)[..., None] * [
                0.49,
                0.65,
                0.67,
            ]

        if estado in ("repouso", "piscar"):
            col += (G(a - 34, 6.02) * G(y + 40, 4.71) * face)[..., None] * [0.086, 0.048, 0.029]

        if estado in ("repouso", "fala"):
            w -= 2.45 * G(a - 40, 6.67) * G(y + 10.11, 4.91) * smooth(22, 47, w)

    if nome.startswith(("Globo", "Pálpebra", "Íris", "Pupila", "Brilho")):
        ajustar_olhos(nome, x, y, w, a, col, estado)

    if estado in ("repouso", "fala") and nome.startswith(
        ("Globo", "Íris", "Pupila", "Brilho", "Pálpebra", "Rosto")
    ):
        # Arredondar o contato lateral da córnea. A mesma transformação
        # na pele, na dobra e no globo preserva a oclusão de frente.
        u = np.abs(x)
        lateral = smooth(32, 39, u) * smooth(51, 42, u) * smooth(14, 38, w)
        w -= 5.78 * lateral * G(y + 10.62, 4.19)
        w += 1.17 * G(u - 33, 3.7) * G(y + 8.24, 4.31) * smooth(26, 46, w)
        w -= 0.71 * G(u - 36, 3.4) * G(y + 2.31, 4.55) * smooth(26, 46, w)


def ajustar_olhos(nome, x, y, w, a, col, estado):
    """Acabamento orbital. A distância ao eixo é medida antes da projeção."""
    if nome.startswith("Pálpebra"):
        i, u = np.indices(y.shape)
    y -= 0.54
    if nome.startswith("Pálpebra") and estado in ("repouso", "fala"):
        # A dobra inferior tem a mesma extensão da base do olho.
        centro = G(a - 26, 15.9)
        if nome.startswith("Pálpebra-1"):
            w += 1.18 * G(i - 11, 5.21) * centro
            w -= 0.61 * G(i - 17, 3.94) * centro
        else:
            w -= 0.66 * G(i - 16, 6.73) * centro
    if nome.startswith("Globo"):
        col += 0.23 * ([0.977, 0.947, 0.951] - col)
    w += 4.52 * G(a - 38, 7.18) * G(y + 10, 7.9)
    x -= np.sign(x) * 0.69 * G(a - 26, 10.4)
    if nome.startswith("Globo"):
        col *= 1 - (smooth(-6.5, 4.2, y) * 0.66 + smooth(7, 16, np.abs(a - 26)) * 0.36)[..., None] * [
            0.86,
            0.91,
            0.96,
        ]
    if nome.startswith(("Íris", "Pupila", "Brilho")):
        y += (y + 4.31) * 0.056
    # Rolar a superfície da esclera sob os dois cantos.
    w += 2.66 * G(a - 35, 6.91) * G(y + 13, 4.78)
    w += 0.81 * G(a - 15, 6.33) * G(y + 10, 5.75)
    x += np.sign(x) * smooth(27, 39, a) * 1.66
    if nome.startswith("Pálpebra") and estado in ("repouso", "fala"):
        if nome.startswith("Pálpebra-1"):
            y += smooth(6, 19, i) * G(i - 17, 9.9) * (a - 26) ** 2 * 0.011
            w += 2.29 * G(i - 12, 6.42) * G(a - 35, 7.61)
            w += 0.81 * G(i - 12, 6.42) * G(a - 15, 6.28)
        else:
            w += 0.91 * G(i - 7, 3.7) * G(a - 26, 16.1)
    if nome.startswith("Globo"):
        w -= 3.72 * G(a - 12.01, 3.96) * G(y + 5.29, 7.11)
    if nome.startswith("Pálpebra") and estado in ("repouso", "fala"):
        if nome.startswith("Pálpebra-1"):
            y -= 1.28 * G(i - 15, 6.11) * G(a - 26, 10.02)
            w += 0.93 * G(i - 14, 5.33) * G(a - 26, 11.36)
            w -= 1.19 * smooth(14, 19, i) * smooth(32, 40, abs(u - 45))
        else:
            w += 1.31 * G(a - 13, 4.63) * G(i - 11, 7.61)
            w += 0.46 * G(a - 36, 6.39) * G(i - 18, 6.61)
    if nome.startswith("Globo"):
        # Recolher a parte oculta sob a margem orbital.
        w -= 3.01 * smooth(2.81, 6.47, y)
        col *= 1 - (G(a - 35, 6.74) * G(y + 1.11, 5.31))[..., None] * [0.21, 0.22, 0.19]
    # Fazer a abertura acompanhar a curva externa do globo em perfil.
    w -= 3.39 * smooth(29, 39, a) * G(y + 8, 7.39)
    if nome.startswith("Pálpebra-1") and estado in ("repouso", "fala"):
        w += 0.69 * G(i - 6, 6.6) * G(a - 37, 5.81)
        y += (1.15 + 0.015 * (a - 26) ** 2 + 1.99 * smooth(8, 14, abs(a - 26))) * G(i - 6, 6.48)
    if nome.startswith("Globo"):
        col *= 1 - (smooth(-3, 5.32, y) * 0.61 + smooth(7, 15, abs(a - 26)) * 0.36)[..., None]
    if estado in ("repouso", "fala"):
        w += 1.96 * G(a - 37, 4.44) * G(y + 7.4, 3.41) + 0.93 * G(a - 15, 3.11) * G(y + 7.11, 3.46)
    if nome.startswith("Globo"):
        col *= 1 - 0.54 * smooth(8.4, 13, np.abs(a - 26))[..., None]
        col *= 1 - 0.35 * smooth(-0.9, 3.41, y)[..., None]
    w += 1.78 * G(a - 25, 10.31) * G(y + 5.31, 9.31)
    w -= 1.23 * G(a - 38, 4.32) * G(y + 1.51, 4.92)
    # Recuo conjunto do globo, margens e órbita sob a armação.
    t = (
        smooth(5.4, 16, a)
        * smooth(49, 34, a)
        * smooth(-24, -11, y)
        * smooth(14, 3, y)
        * smooth(28, 45, w)
    )
    w -= 2.86 * t
    w -= 0.78 * G(a - 34, 4.81) * G(y + 5, 6.66) * t
    if estado in ("repouso", "fala"):
        x += np.sign(x) * 0.16 * G(a - 39, 3.79) * G(y + 7.21, 4.17)
        x -= np.sign(x) * 0.42 * G(a - 14, 3.79) * G(y + 7.31, 4.41)
    if nome.startswith("Globo"):
        col *= 1 - 0.36 * smooth(10.0, 13.4, abs(a - 26))[..., None]
        col *= 1 - 0.49 * smooth(9.4, 13.1, abs(a - 26))[..., None]
    if estado in ("repouso", "fala"):
        w += 1.89 * G(a - 38, 4.71) * G(y + 6.23, 5.18)
    if nome.startswith("Pálpebra-1") and estado == "susto":
        w -= 4.14 * smooth(6, 12, np.indices(w.shape)[0])
    if estado in ("repouso", "fala"):
        # Projeção da margem no giro para três quartos.
        t = G(a - 38, 4.41) * G(y + 6.22, 6.53)
        x -= np.sign(x) * 0.64 * t
        w -= 1.49 * G(a - 35, 4.75) * G(y + 9.51, 3.53)
        x += np.sign(x) * 0.62 * G(a - 38, 4.31) * G(y + 6.93, 3.88)
        t = G(a - 37, 6.42) * G(y + 8.53, 6.2)
        x -= np.sign(x) * 0.57 * t
        w -= 1.62 * t

    if estado in ("repouso", "fala") and nome.startswith("Pálpebra-1"):
        # Curva contínua do menisco inferior entre os cantos.
        r = abs(x[6]) - 26
        alvo = -12.73 + 0.0225 * r * r + 0.000021 * r**4
        y += (alvo - y[6]) * G(i - 6, 5.9) * smooth(17, 12, abs(r))
        w -= 3.67 * G(a - 36.7, 4.83) * G(i - 8, 6.17)
    if estado in ("repouso", "fala"):
        t = G(a - 37, 4.92) * G(y + 6.71, 3.22)
        x += np.sign(x) * 0.77 * t
        w -= 1.31 * G(a - 37, 5.38) * G(y + 9.6, 3.19)

    if estado in ("repouso", "fala") and nome.startswith(("Íris", "Pupila", "Brilho")):
        w += 0.15 * smooth(28, 34, a)

    if estado in ("repouso", "fala") and nome.startswith("Pálpebra-1"):
        # O canto se fecha acompanhando o último trecho da parábola.
        x -= np.sign(x) * 0.68 * G(a - 39, 4.61) * G(i - 6, 5.11)
        r = abs(x[6]) - 26
        y += (0.23 * smooth(10.6, 14.3, abs(r))) * G(i - 6, 4.5)

    if estado in ("repouso", "fala") and nome.startswith(("Globo", "Íris", "Pupila", "Brilho")):
        x -= np.sign(x) * 0.59 * G(a - 35, 3.79) * G(y + 5.8, 3.79)

    if estado in ("repouso", "fala"):
        # Canto lacrimal arredondado e tangência no encontro das margens.
        x += np.sign(x) * G(a - 13.4, 3.76) * (0.59 * G(y + 9.51, 2.22) - 0.33 * G(y + 5.87, 2.29))
        x -= np.sign(x) * G(a - 38.7, 3.13) * (0.32 * G(y + 8.33, 2.52) - 0.17 * G(y + 5.73, 2.55))
