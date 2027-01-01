"""Ajustes locais da Fight livre em coordenadas da cabeça."""

import numpy as np
from gerar import C, G, U, ball, grid, path3, smooth, spline, stage, tube


def orelha(x, y, w, col):
    # A anti-hélice desce em arco, por trás do trago, até o início do lóbulo.
    lado = np.sign(x)
    # Lóbulo arredondado na base, sem uma quina solta no perfil.
    for _ in range(185):
        peso = 0.207 * smooth(-21, -36, y[1:-1])
        for dim in (x, y, w):
            dim[1:-1] += peso * (
                dim[2:]
                + dim[:-2]
                + np.roll(dim[1:-1], 1, 1)
                + np.roll(dim[1:-1], -1, 1)
                - 4 * dim[1:-1]
            )
    x += lado * (1.08 * G(y + 9, 11) + 0.42 * G(y + 42, 9))
    y -= 3.44 * G(y + 41, 12) * G(w + 20, 15)
    w += 1.92 * G(y + 31, 14)
    w += 3.06 * G(y + 37, 10) * G(w + 15, 10)
    curva = w + 29.37 - 0.072 * (y + 23.4) ** 2
    sulco = G(curva - 2.13, 3.01) * G(y + 22, 8.84)
    crista = G(curva + 2.7, 4.62) * G(y + 20, 10)
    trago = G(w + 14, 4.76) * G(y + 21, 5.61)
    base = G(w + 22, 6.44) * G(y + 28.48, 3.29)
    apoio = smooth(53, 64, np.abs(x))
    x += lado * apoio * (3.18 * crista - 1.69 * sulco + 3.28 * trago - 1.83 * base)
    w += 1.41 * G(y + 29, 4) * G(w + 17, 5) - 3.51 * trago
    y += 1.39 * G(y + 35, 9) * G(w + 37, 10)
    col += G(w + 21, 14)[..., None] * G(y + 23, 13)[..., None] * [0.19, 0.066, 0.04]
    col *= 1 - (0.48 * sulco + 0.37 * base)[..., None] * [0.86, 1.23, 1.14]
    col += crista[..., None] * [0.056, 0.024, 0.023]
    col += G(w + 22, 9)[..., None] * G(y + 23, 10)[..., None] * [0.064, 0.046, 0.031]
    x += lado * 1.46 * G(w + 24, 8) * G(y + 40, 8)
    w += 1.24 * G(w + 17, 7) * G(y + 30, 6)
    y -= 1.2 * G(y + 39, 8) * G(w + 20, 11)
    x += lado * 2.43 * G(y + 38, 7) * G(w + 24, 9)
    x += lado * (1.81 * G(y + 31, 7) * G(w + 36, 8) - 0.83 * G(y + 41, 5) * G(w + 27, 10))
    w -= 1.36 * G(y + 22, 5) * G(w + 15, 6)
    w += 2.32 * G(y + 33, 10) * G(w + 15, 11)
    x += lado * (2.07 * G(y + 30, 8) * G(w + 36, 10) - 0.31 * G(y + 38, 7) * G(w + 25, 7))
    col += (G(y + 24, 9) * G(w + 19, 7))[..., None] * [0.102, 0.034, 0.015]
    col += trago[..., None] * [0.133, 0.088, 0.054]
    col *= 1 - (G(y + 17, 5) * G(w + 19, 4))[..., None] * [0.36, 0.55, 0.44]
    # O sulco termina acima do lóbulo e se encaixa na dobra do trago.
    w -= 2.02 * G(y + 31, 6.82) * G(w + 17, 6.33)
    w += 2.41 * G(y + 38, 7.63) * G(w + 13, 11)
    y -= 1.74 * G(y + 38, 8) * G(w + 29, 11)
    x += lado * (1.14 * G(y + 32, 7) * G(w + 22, 7) + 0.84 * G(y + 24, 8) * G(w + 39, 9))
    col += G(y + 36, 7)[..., None] * G(w + 20, 11)[..., None] * [0.065, 0.029, 0.021]
    col *= 1 - (G(y + 28, 3.12) * G(w + 18.64, 4.15))[..., None] * [0.42, 0.72, 0.66]
    col *= 1 - (G(y + 15 - 0.47 * (w + 21), 2.53) * G(w + 23, 5.16))[..., None] * [0.33, 0.47, 0.43]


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
        sombra = G(y - 3, 9.7) * G(a - 24, 21) + 0.52 * G(y + 27, 4.65) * G(a - 32, 17)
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
                * [0.141, 0.078, 0.061]
            )
            col += (
                G(y + 44.7, 5.45)[..., None]
                * G(a - 30, 6.24)[..., None]
                * frente[..., None]
                * [0.152, 0.071, 0.034]
            )
            tom = G(y - arco, 1.05) * zona
            # Linha dos lábios contínua até as comissuras.
            col += tom[..., None] * ([0.35, 0.065, 0.041] - col) * 0.78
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
            w -= 1.98 * G(a - 32, 13) * G(y + 46, 14) * frente
            w += 0.95 * G(x, 14) * G(y + 48, 12) * frente
            col += (
                G(a - 31, 7.6)[..., None]
                * G(y + 45, 6.22)[..., None]
                * frente[..., None]
                * [0.036, 0.021, 0.016]
            )
        for _ in range(72):
            peso = 0.22 * smooth(26, 47, a) * smooth(5, -38, y) * smooth(63, 27, w)
            for dim in (x, y, w):
                dim[1:-1] += peso[1:-1] * (dim[:-2] + dim[2:] - 2 * dim[1:-1])
        col *= 1 + (frente * G(y + 30, 65))[..., None] * [0.13, 0.19, 0.23]

        col *= 1 - (0.34 * G(a - 47, 7) * G(y + 14, 22) * frente)[..., None] * [0.61, 0.95, 0.87]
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

        matizar(G(y + 24.3, 4.9) * G(x, 6.76), [-0.23, -0.35, -0.31])
        matizar(G(y + 31, 4) * G(a - 11, 6.1), [0.47, 0.21, 0.145])
        matizar(G(y + 30, 7) * G(a - 17, 3.4), [0.28, 0.22, 0.18])
        matizar(G(y + 31.6, 4.8) * G(x, 6.2), [-0.14, -0.12, -0.12])
        matizar(G(y + 37, 2.7) * G(x, 7.5), [0.16, 0.09, 0.08])
        matizar(G(y + 41.73, 3.61) * G(x, 12.53), [-0.32, -0.37, -0.36])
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


def oculos():
    # Frente em coordenadas locais. Os dois aros têm um perfil
    # mais espesso no alto e se afinam junto às maçãs.
    t = np.linspace(0, 2 * np.pi, 144, endpoint=False)
    u = np.sign(np.cos(t)) * np.abs(np.cos(t)) ** 0.62
    v = np.sign(np.sin(t)) * np.abs(np.sin(t)) ** 0.62
    for side in (-1, 1):
        x = 31.48 + 24.19 * u * (1 + 0.149 * v) + 0.53 * v
        y = -7.59 + 18.62 * v + 0.55 * u
        w = 82.04 - 0.00048 * x * x + 1.58 * v
        w += (5.16 + 5.71 * G(y + 21, 9)) * G(x - 12, 11)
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
                    (53, 6.84, 80.27),
                    (56, 6.75, 78.27),
                    (61.14, 5.15, 63),
                    (65.6, 4.64, 38),
                    (69.86, 4.82, 11),
                    (70.47, 3.13, -12),
                    (69.52, 1.5, -29),
                    (68.14, -4.61, -42),
                    (65, -11, -47),
                ]
            ],
            72,
        )
        r = spline(
            np.linspace(0, 1, len(path)),
            [(0, 4.32), (0.19, 4.78), (0.53, 3.9), (0.82, 3), (0.96, 2.3), (1, 1)],
        )
        tube("Haste" + str(side), path, r, "Armação", axis=(1, 0, 0), n=20, ratio=0.72)
        # Dobradiça frontal de acetato. O pino prende a haste sob a aba.
        phi, teta = np.meshgrid(
            np.linspace(0, 2 * np.pi, 40, endpoint=False), np.linspace(-1.57, 1.57, 24)
        )

        def curva(t):
            return np.sign(t) * np.abs(t) ** 0.365

        uu, vv = curva(np.cos(phi)) * curva(np.cos(teta)), curva(np.sin(teta))
        frente = curva(np.sin(phi)) * curva(np.cos(teta))
        p = np.stack(
            (
                side * (57.72 + 5.91 * uu),
                6.62 + 5.65 * vv - 1.05 * uu,
                78.77 + 3.74 * frente - 1.34 * uu,
            ),
            -1,
        )
        grid("Dobradiça" + str(side), p, "Armação", True, flip=side > 0)
        ball("Rebite" + str(side), [side * 56.9, 6.64, 82.91], [1.41, 1.41, 1.37], "Aço", n=18)
        ball("Rebite lateral" + str(side), [side * 65.2, 6.21, 57], [1.12, 1, 1], "Aço", n=14)
    ponte = path3(
        [(-12, 7.81, 84.7), (-6, 4.55, 85), (0, 3.17, 85.66), (6, 4.55, 85), (12, 7.81, 84.7)]
    )
    tube("Ponte", ponte, 4.42 - 0.44 * (ponte[:, 0] / 12) ** 2, "Armação", n=18)
