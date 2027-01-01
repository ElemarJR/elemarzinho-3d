"""Curvas da vista frontal da ficha Fight, no espaço local da cabeça."""

import numpy as np
from gerar import G, smooth, testa


def pelos(x, y, w, col, pele, estado):
    # Arco com mudança de inclinação no terço externo e cauda afilada.
    t = np.linspace(0, 1, w.shape[1])[None, :]
    v = np.linspace(0, np.pi, len(w))[:, None]
    lado = np.sign(x[0, 0])
    x[:] = lado * (11.6 + 36.4 * t)
    if estado in ("repouso", "piscar", "fala"):
        eixo = 19.45 + 10.81 * t - 2.33 * t**2 - 96 * np.maximum(t - 0.65, 0) ** 2
        eixo += 0.48 * lado
    else:
        eixo = y.mean(axis=0, keepdims=True)
    raio = (3.21 - 0.51 * t) * np.sin(t * np.pi) ** 0.125 * (1 - smooth(0.78, 1, t) * 0.55)
    y[:] = eixo + raio * np.cos(v) * (1 + 0.047 * np.sin(13 * t + lado) + 0.019 * np.sin(37 * t))
    margem = np.sin(v)
    base = testa(pele, x, y)
    # A raiz termina em diagonal seguindo o sentido do primeiro feixe.
    delta = 1.23 * np.cos(v) * smooth(0.19, 0, t) * smooth(0, 0.046, t)
    x += lado * delta
    w[:] = base + 0.53 * margem - 0.058 - 0.18 * delta
    # As fibras nascem quase verticais e deitam em direção à têmpora.
    # Cada feixe tem largura, início e curvatura próprios. Interpolar a
    # distância ao eixo dos fios evita faixas regulares no trecho central.
    rng = np.random.default_rng(17 + int(lado))
    feixes = np.linspace(0.014, 0.98, 32) + rng.uniform(-0.009, 0.009, 32)
    h = np.cos(v)
    cobertura = np.zeros_like(x)
    for inicio in feixes:
        inclinacao = 0.024 + 0.092 * inicio + rng.uniform(-0.019, 0.019)
        curvatura = rng.uniform(-0.016, 0.015)
        espessura = rng.uniform(0.007, 0.021)
        desvio = t - inicio - inclinacao * h - curvatura * h * h
        intensidade = rng.uniform(0.41, 0.89) * G(
            h - rng.uniform(-0.43, 0.33), rng.uniform(0.71, 1.63)
        )
        cobertura += intensidade * G(desvio, espessura)
    tinta = np.array([0.269, 0.097, 0.048]) * np.exp(-0.83 * cobertura[..., None])
    raiz = smooth(-0.016, 0.072, t - 0.026 * np.cos(v))
    opacidade = margem**0.6 * (0.20 + 0.80 * raiz) * (1 - 0.73 * smooth(0.91, 1, t))
    col[:] = [0.66, 0.236, 0.137] + opacidade[..., None] * (tinta - [0.66, 0.236, 0.137])


def olhos(nome, x, y, w, col, estado):
    a = abs(x)
    if nome.startswith("Brilho"):
        for c in (x, y):
            c[:] = c.mean() + 0.65 * (c - c.mean())
        y -= 0.62
    if nome.startswith("Íris"):
        r = np.linspace(0, 1, len(x))[:, None]
        col += 0.47 * (col.mean(axis=1, keepdims=True) - col)
        col *= 1 - 0.56 * smooth(0.81, 0.98, r)[..., None]
    if nome.startswith("Globo"):
        sombra = smooth(-0.64, 3.4, y) * 0.82 + 0.21 * smooth(8, 15, abs(a - 26))
        col[:] = 0.45 * col + 0.55 * np.maximum(0, 1 - sombra[..., None]) * [0.654, 0.64, 0.646]
        col *= 1 - (0.25 * G(a - 15.6, 3.38) + 0.16 * G(a - 37, 2.98))[..., None]
    if estado not in ("repouso", "fala"):
        return
    y += 0.25 * np.sign(x)
    if nome.startswith("Globo"):
        # Oclusão de contato junto ao menisco, no espaço do próprio olho.
        u = (a - 26) / 13.19
        altura = y + 7.11 - 0.27 * np.sign(x)
        r = u * u + np.where(altura > 0, (altura / 11.24) ** 2, (altura / 5.67) ** 2)
        margem = smooth(0.73, 1.1, r) * smooth(43, 54, w)
        col *= 1 - margem[..., None] * [0.47, 0.63, 0.668]
        w += 0.82 * G(abs(a - 26) - 12.2, 2.55) * G(y + 7.8, 4.6) * smooth(9.7, 11.3, abs(a - 26))
        w -= 2.94 * smooth(37.45, 39.62, a) * G(y + 6.14, 5.68)
        w += 0.8 * G(a - 37.6, 1.47) * G(y + 8.8, 2.11)
        w -= 1.18 * G(a - 13.0, 2.44) * G(y + 0.9, 3.91)
        w += 1.47 * G(a - 15.1, 2.17) * G(y + 9.5, 2.24) * smooth(17.3, 15.6, a)
    if nome.startswith("Pálpebra"):
        i, j = np.indices(x.shape)
        u = abs(x[6]) - 26
        # Distribuir mais amostras junto aos cantos e fechar as duas bordas
        # no mesmo arco. O retorno fica por baixo da margem de contato.
        fase = np.clip((j - 45) / 30.0, -1, 1) * np.pi / 2
        q = np.sign(x) * np.sin(fase)
        altura = np.maximum(0, np.cos(fase))
        inferior = nome.startswith("Pálpebra-1")
        centro = -7.11
        raio = -5.55 * altura**0.95 if inferior else 11.37 * altura**0.91
        ponta = smooth(34, 31, abs(j - 45))
        peso = smooth(19, 7, i) * ponta
        y += (centro + raio + 0.27 * np.sign(x) - y[6]) * peso
        x += (np.sign(x) * (26 + 13.34 * q) - x[6]) * peso
        z = 63.8 - 3.7 * q * q - 6.31 * np.maximum(q, 0) ** 3
        alvo = z if inferior else z - 1.89 * (1 - q * q)
        w += (alvo - w[6]) * peso
        if not inferior:
            w += 1.56 * G(i - 9, 4.3) * G(u, 8.61)
        w += (0.45 if inferior else 1.04) * G(abs(j - 45) - 29, 4.5) * G(i - 13, 5.7)
        if inferior:
            # Arredondar o canto temporal antes da junção com a bochecha.
            x -= np.sign(x) * 3.56 * q * altura**1.64 * peso
            w += 0.65 * G(abs(j - 45) - 26, 5.3) * smooth(7, 11, i)
        w -= 9.83 * smooth(29.9, 33, abs(j - 45)) * smooth(19, 7, i)


def face(x, y, w, col, estado):
    a = abs(x)
    frente = smooth(35, 52, w)
    if estado in ("repouso", "fala"):
        w -= frente * G(y + 7.8, 4.1) * (1.97 * G(a - 15, 2.45) + 0.4 * G(a - 39.44, 1.92))
    # A ponta e as asas acompanham o mesmo deslocamento em cada expressão.
    nasal = smooth(54, 71, w) * smooth(22, 14, a) * smooth(-45, -35, y) * smooth(-13, -26, y)
    y -= 1.84 * nasal
    x *= 1 - 0.033 * nasal
    t = G(a - 11.8, 4.67) * G(y + 32, 5.9) * nasal
    w -= 0.86 * t
    w += 1.08 * G(a, 6.11) * G(y + 35, 4.73) * nasal
    ponta = G(y + 30.9, 10.6) * smooth(22, 13, a) * frente
    col += ponta[..., None] * ([0.849, 0.225, 0.139] - col) * 0.53
    col += (
        (G(a - 12, 5.2) * G(y + 32.7, 4.31) * nasal)[..., None]
        * ([0.686, 0.198, 0.106] - col)
        * 0.79
    )
    # Arredondar a dobra externa e interromper o sulco antes do aro.
    curva = 16.45 - 0.17 * (y + 30.3) ** 2
    asa = G(a - 16.54, 4.09) * G(y + 27.71, 4.91) * frente
    col += asa[..., None] * ([0.88, 0.323, 0.216] - col)
    w += 2.26 * asa
    w += 1.38 * G(a - 13, 2.8) * G(y + 30.15, 3.13) * frente
    col *= 1 - (G(a - curva, 1.25) * G(y + 32.5, 2.59) * frente)[..., None] * [0.31, 0.446, 0.463]
    luz = G(x - 1.1, 3.09) * G(y + 27.6, 2.43) * nasal
    col += luz[..., None] * [0.42, 0.18, 0.154]
    sulco = G(a - 9.3, 3.34) * G(y + 35.97 - 0.39 * (a - 9) + 0.082 * (a - 9) ** 2, 0.76) * nasal
    col *= 1 - sulco[..., None] * [0.58, 0.71, 0.745]
    if estado not in ("repouso", "piscar"):
        return
    # O anel central é o contato entre os lábios. Ancorar pigmento e relevo
    # na mesma linha para o centro não parecer uma boca entreaberta.
    boca = frente * smooth(40, 32, a) * smooth(-69, -58, y) * smooth(-31, -42, y)
    antiga = -52 + 0.014 * a * a - 0.000004 * a**4
    alvo = -52.78 + 0.00638 * a * a + 0.00000122 * a**4
    y += boca * (alvo - antiga)
    # Fundir os cantos do sorriso na pele da bochecha.
    w += 2.03 * G(a - 30.61, 4.1) * G(y + 46.65, 3.22) * frente
    # Amortecer a dobra no fim do contato, preservando a fenda central.
    canto = smooth(18, 29, a) * smooth(38, 33, a) * G(y + 46, 5.2) * frente
    for _ in range(23):
        w += 0.21 * canto * (np.roll(w, 1, 0) + np.roll(w, -1, 0) - 2 * w)
    # A bochecha retoma a curvatura além da comissura.
    for _ in range(13):
        w += 0.202 * canto * (np.roll(w, 1, 1) + np.roll(w, -1, 1) - 2 * w)
    contato = y - alvo
    pele = np.array([0.865, 0.309, 0.185])
    faixa = boca * G(contato, 7.7)
    col += 0.96 * faixa[..., None] * (pele - col)
    sombra = G(contato - 1.15, 1.84) * boca * G(a, 21.0)
    col *= 1 - sombra[..., None] * [0.138, 0.352, 0.322]
    linha = G(contato, 0.93) * smooth(31.56, 26.63, a) * boca
    col *= 1 - linha[..., None] * [0.65, 0.892, 0.912]
    col += (G(contato + 3.19, 1.68) * G(a, 10.34) * boca)[..., None] * [0.151, 0.061, 0.05]
    col *= 1 - (G(a - 30.52, 1.92) * G(contato + 0.09, 1.59) * boca)[..., None] * [0.48, 0.61, 0.66]

    # Atenuar a sombra residual do sulco oblíquo, acima do canto.
    fim = G(a - 32.86, 3.57) * G(contato - 1.39, 1.38) * frente
    col += 0.8 * fim[..., None] * ([0.843, 0.294, 0.161] - col)
    dobra = G(a - 33.57, 3.96) * G(y + 41.94 + 0.62 * (a - 34), 1.88) * frente
    col *= 1 - dobra[..., None] * [0.296, 0.36, 0.38]
    col += (G(contato + 3.76, 2.29) * G(a, 13) * boca)[..., None] * [0.067, 0.0, 0.0]
