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
        sombra = G(y - 3, 9.7) * G(a - 24, 21) + 0.306 * G(y + 27, 4.65) * G(a - 32, 17)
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
        col *= 1 - (G(a - 28, 19) * G(y + 27.2, 3.44) * frente)[..., None] * [0.14, 0.21, 0.19]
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
        matizar(G(y + 54.45, 1.98) * G(x, 15.1), [0.19, 0.16, 0.18])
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
        recuo = 1.73 + 12.57 * smooth(9, 54, a)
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
    v = np.sign(np.sin(t)) * np.abs(np.sin(t)) ** 0.686
    for side in (-1, 1):
        x = 31.99 + 24.11 * u * (1 + 0.157 * v) + 0.53 * v
        y = -7.59 + 18.52 * v + 1.04 * u
        y -= 0.29 * smooth(-0.39, -1, v) * G(u, 0.54)
        x -= 0.76 * smooth(0.45, 1, u) * smooth(0.61, -0.27, v)
        # Plano curvo da armação. O canto externo está na linha da
        # dobradiça e a parte interna acompanha a lateral do nariz.
        w = 83.24 - 15.81 * smooth(4, 55, x) + 2.21 * v
        w -= 1.84 * smooth(43, 56, x) * G(y + 6, 11.8)
        w += (
            3.55 * G(y + 18, 8.7) * G(x - 10, 9.3)
            - 0.86 * G(y + 6, 9) * G(x - 9, 7)
            + 2.56 * G(y + 21, 9) * G(x - 45, 10)
        )
        w += 1.16 * G(x - 28, 11) * G(y + 24, 7)
        w += 5.49 * G(x - 15, 8.2) * G(y + 24, 7.4)
        w -= 2.46 * G(x - 36, 17) * smooth(13, 24, x) * smooth(-27, -13, y)
        r = 2.24 + 1.09 * smooth(-0.46, 0.91, v) + 0.24 * G(x - 8, 7)
        acetato("Aro" + str(side), np.stack((side * x, y, w), -1), r, (0, 0, 1), 1.06, True)
        path = path3(
            [
                (side * x, y, w)
                for x, y, w in [
                    (53, 7.53, 83.44),
                    (56.7, 7.87, 81.15),
                    (60.2, 8.49, 63),
                    (64.98, 6.16, 38),
                    (68.79, 5.4, 11),
                    (68.87, 3.73, -12),
                    (68.49, 2.21, -26),
                    (68.38, -1.09, -36.29),
                    (65.64, -7.41, -45.68),
                ]
            ],
            72,
        )
        r = spline(
            np.linspace(0, 1, len(path)),
            [(0, 4.32), (0.19, 3.98), (0.53, 4.41), (0.82, 2.98), (0.96, 1.78), (1, 1)],
        )
        acetato("Haste" + str(side), path, r, (1, 0, 0), 0.5)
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
                side * (55.81 + 4.77 * uu),
                6.59 + 4.52 * vv - 0.68 * uu,
                80.45 + 5.33 * frente - 1.13 * uu,
            ),
            -1,
        )
        grid("Dobradiça" + str(side), p, "Armação", True, flip=side > 0)
        ball("Rebite" + str(side), [side * 55.78, 6.26, 85.79], [1.48, 1.38, 2.35], "Aço", n=18)
        ball(
            "Rebite lateral" + str(side), [side * 63.62, 7.85, 54.87], [0.49, 0.72, 0.74], "Aço", n=14
        )
    ponte = path3(
        [(-13, 7.96, 84.2), (-8, 5.68, 85.42), (0, 4.55, 86.1), (8, 5.68, 85.42), (13, 7.96, 84.2)]
    )
    tube("Ponte", ponte, 4.25 - 0.47 * (ponte[:, 0] / 12) ** 2, "Armação", n=18)
