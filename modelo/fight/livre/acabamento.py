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
        sombra = G(y - 3, 9.7) * G(a - 24, 21) + 0.418 * G(y + 27, 4.65) * G(a - 32, 17)
        col *= 1 - (sombra * frente)[..., None] * [0.44, 0.52, 0.48]
        col *= 1 - (G(y + 8, 12) * G(a - 12, 5.66) * frente)[..., None] * [0.36, 0.4, 0.36]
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
            arco = -52.32 + 7.65 * (np.abs(x[65]) / 31.6) ** 2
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
            tom = G(y - arco, 1.16) * zona
            # Linha dos lábios contínua até as comissuras.
            col += tom[..., None] * ([0.37, 0.075, 0.046] - col) * 0.78
            col *= 1 - tom[..., None] * [0.1, 0.22, 0.2]
            col += (
                G(y + 55.1, 2.31)[..., None]
                * G(x, 16)[..., None]
                * frente[..., None]
                * [0.163, 0.046, 0.026]
            )
            w += 0.66 * G(y + 54.4, 2.2) * G(x, 17) * frente
            col += (
                G(y + 46, 6.4)[..., None]
                * G(a - 31, 9)[..., None]
                * frente[..., None]
                * [0.081, 0.056, 0.043]
            )
            # A abertura termina na curva da bochecha e continua visível de lado.
            w -= 7.25 * smooth(10, 43, np.abs(x)) * G(y + 45, 25) * smooth(14, 52, w)
            w += 1.92 * G(x, 17) * G(y + 46, 12) * frente
            col += (
                G(a - 31, 7.6)[..., None]
                * G(y + 45, 6.22)[..., None]
                * frente[..., None]
                * [0.036, 0.021, 0.016]
            )
            # A prega acaba na comissura sem clarear a parte alta da bochecha.
            canto = G(np.abs(x) - 32.13, 7.6) * G(y + 45.5, 4.16) * smooth(36, 54, w)
            col *= 1 - canto[..., None] * [0.24, 0.324, 0.319]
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
        matizar(G(y + 76, 7.57) * G(x, 19), [0.21, 0.13, 0.11])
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
        w -= 6.36 * smooth(36.3, 40.33, a)
        col *= 0.76 - 0.29 * smooth(-5, 3, y)[..., None]
    if name.startswith("Pálpebra"):
        i, _ = np.indices(y.shape)
        w -= 1.48 * G(y + 14, 5) * smooth(9, 19, i)
        col *= 1 - (0.57 * G(i - 7, 4) * smooth(9, 21, a) * smooth(-15, 1, y))[..., None] * [
            0.84,
            1,
            1,
        ]
        # Diluir os dois cantos na órbita, sob a camada externa da pele.
        canto = smooth(36, 43, a) * smooth(1, 11, i)
        w -= 0.46 * G(a - 38, 5) * G(y + 4, 5) + 2.39 * canto
        w -= 1.59 * G(a - 39, 3.8) * G(y + 5, 5)
        w -= 3.62 * smooth(39.28, 41.91, a) * G(y + 5, 6)
        col += canto[..., None] * ([0.78, 0.31, 0.196] - col)
        w -= 6.4 * smooth(-10, -21, y) * smooth(27, 16, a) + 3.9 * smooth(-14, -22, y)
        w -= 1.96 * G(a - 39, 4) * G(y + 1, 6) * smooth(10, 23, i)
        col *= 1 - (G(y - 1, 8.67) * G(a - 24.3, 21))[..., None] * [0.35, 0.41, 0.37]
        if estado == "piscar" and name.startswith("Pálpebra1"):
            w += 0.81 * G(a - 25, 11) * G(i - 16, 8)
        col += G(y + 12.5, 2.47)[..., None] * [0.071, 0.032, 0.014]
        col += G(y + 13, 5)[..., None] * [0.029, 0.019, 0.013]
    if name.startswith("Sobrancelha"):
        col *= 1.22
        col += 0.025
        i, _ = np.indices(x.shape)
        col *= (
            1
            + (
                0.17
                * np.sin(3.72 * a + 2.76 * y + 0.76 * np.cos(i * 0.43) + 0.8 * np.sin(0.94 * a))
                * G(i - 10, 6)
            )[..., None]
        )
        x += lado * 1.54 * G(a - 40, 15)
        w -= 0.24


def perfil(name, x, y, w, col):
    # Uma mesma superfície de profundidade para as órbitas, os aros,
    # as pálpebras e os olhos em todos os estados da animação.
    a = np.abs(x)
    frente = smooth(9, 62, w)
    orbita = G(y + 4, 26) * smooth(5, 31, a)
    recuo = 1.92 * G(y + 12, 35) + 11.13 * orbita
    recuo += (
        2.1 * smooth(31, 55, a) * G(y + 7, 33)
        + 7.72 * G(a - 11.54, 6.11) * G(y + 20.9, 6.41)
        + 3.86 * G(a - 7.33, 3.34) * G(y + 14.72, 6.28)
    )
    if name.startswith("Aro"):
        recuo = 0
    elif name.startswith(("Dobradiça", "Rebite", "Haste", "Ponte")):
        recuo = 1.73 + 15.21 * smooth(9, 54, a)
        if name.startswith(("Haste", "Rebite lateral")):
            frente = smooth(16, 72, w)
    w -= frente * recuo
    if name == "Rosto":
        # Suporte da bochecha. As asas formam uma curva visível de lado.
        w += 2.03 * G(y + 34, 8.1) * G(a - 24, 11) * frente
        w += 1.05 * G(y + 29, 3.31) * G(a - 14, 3.5) * frente
        w += 1.63 * G(y + 8, 6.7) * G(x, 3.13) * frente
        # Raiz entre as lentes e curva do dorso até a ponta.
        w += 6.75 * G(y - 1.4, 8.9) * G(x, 5.21) * frente
        w -= 2.74 * G(y + 36.2, 4.04) * G(x, 6.21) * frente
        w += 2.29 * G(y + 31.74, 3.21) * G(a - 12.54, 4.76) * frente
        w += 3.02 * G(y + 40, 4.92) * G(x, 10.17) * frente
        col *= 1 - (G(y + 31, 4.32) * G(a - 16.1, 2.25) * frente)[..., None] * [0.106, 0.17, 0.17]
        w -= 0.89 * G(y + 28, 8.3) * G(x, 8.2) * frente
        asa = G(y + 32.58 + 0.134 * (a - 10.41) ** 2, 1.29) * G(a - 10.41, 3.28) * smooth(70, 82, w)
        col *= 1 - asa[..., None] * [0.148, 0.214, 0.184]
        # O plano lateral da asa envolve a abertura da narina.
        dobra = (
            G(y + 31.69 + 0.092 * (w - 85.28) ** 2, 1.27) * G(w - 85.28, 3.81) * smooth(8, 12.6, a)
        )
        x -= np.sign(x) * 1.53 * dobra
        x += np.sign(x) * 1.44 * G(w - 80.97, 4.61) * G(y + 30.22, 3.12) * smooth(10, 14, a)
        encontro = G(w - 75.46, 2.11) * G(y + 30.94, 4.21) * G(a - 16.51, 4.11)
        x -= np.sign(x) * 1.08 * encontro
        col *= 1 - encontro[..., None] * [0.12, 0.19, 0.17]
        col *= 1 - dobra[..., None] * [0.69, 0.79, 0.74]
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
        y += 1.02 * G(y + 44, 9) * G(a - 31, 12) * frente
        y += 0.51 * G(y + 35, 8) * G(a, 17) * frente
        col *= 1 - (G(a - 31.7, 6.47) * G(y + 46.2, 3.27) * smooth(43, 54, w))[..., None] * [
            0.066,
            0.084,
            0.079,
        ]
        col += (G(y + 23, 11) * G(a - 29, 12) * frente)[..., None] * [0.14, 0.065, 0.044]
    if name.startswith("Sobrancelha"):
        w += 1.39 * G(a - 31, 17)
        y += 0.069 * (y - 22) * G(a - 27, 20)
    y += (0.022 - 0.017 * G(y + 43, 17)) * w * smooth(-28, 52, w)


def oculos():
    # Frente em coordenadas locais. Os dois aros têm um perfil
    # mais espesso no alto e se afinam junto às maçãs.
    t = np.linspace(0, 2 * np.pi, 144, endpoint=False)
    u = np.sign(np.cos(t)) * np.abs(np.cos(t)) ** 0.62
    v = np.sign(np.sin(t)) * np.abs(np.sin(t)) ** 0.62
    for side in (-1, 1):
        x = 31.48 + 24.19 * u * (1 + 0.149 * v) + 0.53 * v
        y = -7.59 + 18.62 * v + 0.55 * u
        # Plano curvo da armação. O canto externo está na linha da
        # dobradiça e a parte interna acompanha a lateral do nariz.
        w = 83.24 - 18.44 * smooth(4, 55, x) + 2.21 * v
        w += (
            3.55 * G(y + 18, 8.7) * G(x - 10, 9.3)
            - 0.86 * G(y + 6, 9) * G(x - 9, 7)
            + 2.56 * G(y + 21, 9) * G(x - 45, 10)
        )
        w -= 1.68 * G(x - 28, 11) * G(y + 24, 7)
        w += 1.67 * G(x - 16, 6.7) * G(y + 24, 6.9)
        r = 2.21 + 0.67 * smooth(-0.46, 0.91, v) + 0.24 * G(x - 8, 7)
        tube(
            "Aro" + str(side),
            np.stack((side * x, y, w), -1),
            r,
            "Armação",
            loop=True,
            n=20,
            ratio=1.17,
        )
        path = path3(
            [
                (side * x, y, w)
                for x, y, w in [
                    (53, 7.53, 83.44),
                    (56.7, 7.83, 81.15),
                    (60.2, 8.27, 63),
                    (64.98, 6.16, 38),
                    (68.92, 3.72, 11),
                    (69.46, 2.41, -12),
                    (69.99, 1.51, -34),
                    (69.86, -0.83, -46.86),
                    (66.42, -10.34, -56.38),
                ]
            ],
            72,
        )
        r = spline(
            np.linspace(0, 1, len(path)),
            [(0, 4.32), (0.19, 3.72), (0.53, 4.62), (0.82, 3), (0.96, 2.3), (1, 1)],
        )
        tube("Haste" + str(side), path, r, "Armação", axis=(1, 0, 0), n=20, ratio=0.51)
        # Dobradiça frontal de acetato. O pino prende a haste sob a aba.
        phi, teta = np.meshgrid(
            np.linspace(0, 2 * np.pi, 40, endpoint=False), np.linspace(-1.57, 1.57, 24)
        )

        def curva(t):
            return np.sign(t) * np.abs(t) ** 0.371

        uu, vv = curva(np.cos(phi)) * curva(np.cos(teta)), curva(np.sin(teta))
        frente = curva(np.sin(phi)) * curva(np.cos(teta))
        p = np.stack(
            (
                side * (56.58 + 4.92 * uu),
                7.16 + 5.48 * vv - 0.73 * uu,
                80.11 + 5.01 * frente - 0.69 * uu,
            ),
            -1,
        )
        grid("Dobradiça" + str(side), p, "Armação", True, flip=side > 0)
        ball("Rebite" + str(side), [side * 56.24, 6.95, 85.39], [1.8, 1.77, 1.96], "Aço", n=18)
        ball(
            "Rebite lateral" + str(side), [side * 63.52, 7.85, 54.87], [0.77, 1.41, 1.42], "Aço", n=14
        )
    ponte = path3(
        [(-12, 7.81, 84.7), (-6, 4.55, 85), (0, 3.17, 85.66), (6, 4.55, 85), (12, 7.81, 84.7)]
    )
    tube("Ponte", ponte, 4.42 - 0.44 * (ponte[:, 0] / 12) ** 2, "Armação", n=18)
