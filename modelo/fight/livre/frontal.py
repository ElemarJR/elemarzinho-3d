"""Curvas da vista frontal da ficha Fight, no espaço local da cabeça."""

import numpy as np
from gerar import G, smooth, testa


def pelos(x, y, w, col, pele, estado):
    # Arco com mudança de inclinação no terço externo e cauda afilada.
    t = np.linspace(0, 1, w.shape[1])[None, :]
    v = np.linspace(0, np.pi, len(w))[:, None]
    lado = np.sign(x[0, 0])
    x[:] = lado * (11.8 + 35.65 * t)
    # Os gestos deslocam e inclinam o mesmo arco da F244. Evitar interpolar
    # entre dois desenhos, o que afundava os fios na testa a meio caminho.
    eixo = 19.35 + 10.58 * t - 26.1 * np.maximum(t - 0.37, 0) ** 2
    eixo -= 35.9 * np.maximum(t - 0.64, 0) ** 2
    eixo += 0.24 * lado + 0.36 * G(t - 0.53, 0.30)
    altura, inclinacao = {
        "susto": (4.47, -1.74),
        "sorriso": (0.98, 1.32),
        "esforco": (-2.84, 7.14),
    }.get(estado, (0, 0))
    eixo += altura + inclinacao * (t - 0.5)
    # A raiz é curta. O corpo engrossa antes de virar para a têmpora.
    h = np.cos(v)
    raio = (
        (3.58 + 0.26 * G(t - 0.59, 0.26))
        * np.sin(t * np.pi) ** 0.19
        * (1 - 0.43 * smooth(0.82, 1, t))
    )
    y[:] = eixo + raio * h * (
        1
        + 0.031 * np.sin(19 * t + lado)
        + 0.024 * np.sin(76 * t + h)
        + 0.017 * np.cos(122 * t - 2 * h)
    )
    base = testa(pele, x, y)
    delta = 0.78 * h * smooth(0.28, 0, t) * smooth(0, 0.071, t)
    x += lado * delta
    # Feixes com curvatura e comprimento próprios. Misturar fibras com
    # a pele nos intervalos e junto às duas margens do arco.
    rng = np.random.default_rng(116 + int(lado))
    cobertura = np.zeros_like(x)
    for inicio in np.linspace(0.008, 0.99, 65) + rng.uniform(-0.008, 0.008, 65):
        inclinacao = (0.016 + 0.078 * smooth(0.03, 0.47, inicio)) * rng.uniform(0.42, 1.28)
        inclinacao *= 1 - 0.89 * smooth(0.49, 0.93, inicio)
        desvio = t - inicio - inclinacao * h - rng.uniform(-0.012, 0.003) * h * h
        fio = G(desvio, rng.uniform(0.006, 0.016)) * G(
            h - rng.uniform(-0.5, 0.53), rng.uniform(0.43, 1.24)
        )
        cobertura += rng.uniform(0.42, 1.3) * fio
    # No corpo do arco há fios curtos em alturas diferentes e alguns
    # feixes que atravessam os dois terços. Evitar mechas paralelas
    # contínuas, de uma borda até a outra.
    fibras = np.zeros_like(x)
    for _ in range(160):
        inicio = rng.uniform(0.07, 0.89)
        centro = rng.uniform(-0.85, 0.85)
        altura = rng.uniform(0.12, 0.54)
        largura = rng.uniform(0.004, 0.017)
        curso = (h - centro) / altura
        abertura = rng.uniform(0.01, 0.054) * (1 - 0.75 * smooth(0.53, 0.90, inicio))
        curvatura = rng.uniform(-0.01, 0.003)
        desvio = t - inicio - curso * (abertura + curso * curvatura)
        fibras += rng.uniform(0.21, 1.06) * G(desvio, largura) * G(curso, 1)
    meio = smooth(0.095, 0.24, t) * smooth(0.89, 0.69, t)
    cobertura += meio * (0.66 + fibras - 0.79 * cobertura)
    margem = np.sin(v)
    w[:] = (
        base
        # A interpolação linear corta a superfície convexa da testa.
        # Compensar a profundidade nos gestos, sobretudo no susto parcial.
        + {"susto": 0.39, "sorriso": 0.06, "esforco": 0.19}.get(estado, 0) * margem
        + (0.235 + 0.009 * np.minimum(cobertura, 1.5)) * margem
        - 0.085
        - 0.12 * delta
        - 0.24 * smooth(0.044, 0, t)
    )
    tinta = np.array([0.347, 0.124, 0.060]) * np.exp(-0.22 * cobertura[..., None])
    raiz = smooth(-0.015, 0.161, t)
    opacidade = margem**0.39 * (0.923 * raiz + (1 - 0.923 * raiz) * np.minimum(1, 0.73 * cobertura))
    # Clareiras entre os primeiros feixes da raiz.
    opacidade *= 1 - 0.18 * G(t - 0.058 - 0.011 * h, 0.013) - 0.15 * G(t - 0.092 - 0.018 * h, 0.010)
    opacidade *= 1 - 0.55 * smooth(0.94, 1, t)
    pele_local = [0.915, 0.344, 0.226]
    col[:] = pele_local + opacidade[..., None] * (tinta - pele_local)


def olhos(nome, x, y, w, col, estado):
    a = abs(x)
    if nome.startswith("Brilho"):
        for c in (x, y):
            c[:] = c.mean() + 0.706 * (c - c.mean())
        x[:] = x.mean() + 1.24 * (x - x.mean())
        y -= 0.79
        w += 0.175
    if nome.startswith("Íris"):
        r = np.linspace(0, 1, len(x))[:, None]
        col += 0.32 * (col.mean(axis=1, keepdims=True) - col)
        luz = smooth(0.26, 0.51, r) * smooth(0.99, 0.79, r) * smooth(1.8, -10, y)
        col += luz[..., None] * [0.249, 0.124, 0.052]
        col *= 1 - 0.55 * smooth(0.81, 0.98, r)[..., None]
    if nome.startswith("Globo"):
        sombra = smooth(-1.26, 3.1, y) * 0.88 + 0.21 * smooth(8, 15, abs(a - 26))
        col[:] = 0.45 * col + 0.55 * np.maximum(0, 1 - sombra[..., None]) * [0.654, 0.64, 0.646]
        col *= 1 - (0.25 * G(a - 15.6, 3.38) + 0.16 * G(a - 37, 2.98))[..., None]
    if estado not in ("repouso", "fala"):
        return
    lado = np.sign(x)
    direito = lado > 0
    # A cabeça tem uma leve rotação na pose de descanso. Ajustar o eixo
    # de cada órbita e girar todas as camadas ópticas em torno do globo.
    centro_x = np.where(direito, 2.42, -0.38)
    y += 0.55 * lado + 0.17
    if estado == "fala" or not nome.startswith("Pálpebra"):
        angulo = np.where(direito, -0.248, 0.039)
        rx, rz = x - 26 * lado, w - 46.4
        x += centro_x + (np.cos(angulo) - 1) * rx + np.sin(angulo) * rz
        w += (np.cos(angulo) - 1) * rz - np.sin(angulo) * rx
        y += 0.21
        a = abs(x - centro_x)
    if nome.startswith("Íris"):
        # Regularizar os anéis da córnea após projetar as órbitas.
        fase = np.arange(x.shape[1]) * 2 * np.pi / x.shape[1]
        for eixo in (x, y):
            centro = eixo.mean(axis=1, keepdims=True)
            raio = (
                (np.ptp(eixo[-1]) / 2)
                * (0.959 if eixo is x and x[0, 0] > 0 else 1)
                * np.linspace(0.001, 1, len(x))[:, None]
            )
            alinhamento = np.arctan2(eixo[-1] @ np.sin(fase), eixo[-1] @ np.cos(fase))
            eixo[:] = centro[0] + raio * np.cos(fase - alinhamento)
        w += 0.16 * r
    if nome.startswith(("Íris", "Pupila", "Brilho")):
        x += 0.71 * direito - 0.75 * (~direito)
    if nome.startswith("Globo"):
        # Oclusão de contato junto ao menisco, no espaço do próprio olho.
        # O branco acompanha o verso do limbo também no lado temporal.
        w -= 0.52 * G(a - 20.8, 5.3) * G(y + 3.6, 7.5) * smooth(43, 54, w) * direito
        w -= 1.67 * G(a - 31.54, 4.1) * G(y + 4.9, 7.3) * smooth(45, 56, w) * direito
        u = (a - 26) / 13.19
        altura = y + 7.0 - 0.55 * lado - 0.28
        r = u * u + np.where(altura > 0, (altura / 11.24) ** 2, (altura / 5.67) ** 2)
        margem = smooth(0.54, 1.04, r) * smooth(43, 54, w)
        col *= 1 - margem[..., None] * [0.47, 0.63, 0.668]
        col *= 1 + (0.22 * u * G(altura, 9.0) * smooth(43, 55, w))[..., None]
        w -= smooth(38, 52, w) * (
            0.43 * smooth(10.9, 14.2, abs(a - 26))
            + 9.5 * smooth(0.92, 1.31, r) * smooth(6.8, 10.5, abs(a - 26))
            + 3.8 * smooth(3, 6.1, y)
        )
        col *= 1 - (smooth(0.62, 1.0, r) * smooth(-9, -5, y) * smooth(42, 53, w))[..., None] * [
            0.22,
            0.37,
            0.43,
        ]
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
        centro = -6.87 + 0.24 * q
        raio = -5.8 * altura**0.94 if inferior else 10.97 * altura**0.90 * (1 - 0.092 * q)
        ponta = smooth(34, 31, abs(j - 45))
        peso = smooth(19, 7, i) * ponta
        y += (centro + raio + 0.55 * lado + 0.28 - y[6]) * peso
        x += (np.sign(x) * (26 + 13.34 * q) + centro_x - x[6]) * peso
        z = 63.8 - 3.7 * q * q - 6.31 * np.maximum(q, 0) ** 3
        alvo = z if inferior else z - 1.89 * (1 - q * q)
        w += (alvo - w[6]) * peso
        if not inferior:
            w += 1.56 * G(i - 9, 4.3) * G(u, 8.61)
        w += (0.45 if inferior else 1.04) * G(abs(j - 45) - 29, 4.5) * G(i - 13, 5.7)
        if inferior:
            y += 0.55 * G(q - 0.61, 0.41) * altura * peso
            # Arredondar o canto temporal antes da junção com a bochecha.
            x -= np.sign(x) * 1.08 * q * altura**2.2 * peso
            w += 0.65 * G(abs(j - 45) - 26, 5.3) * smooth(7, 11, i)
        # Arredondar a junção dos dois arcos junto à têmpora.
        w -= 0.48 * G(q - 0.98, 0.09) * G(i - 12, 4.7)
        # A pálpebra cobre a esclera na volta para a têmpora.
        w += (0.21 * direito) * G(abs(j - 45) - 28, 6.4) * G(i - 10, 6.9)
        # Fechar o retorno sob o canto sem deixar a fileira colorida exposta.
        retorno = smooth(25, 31, abs(j - 45)) * smooth(19, 7, i)
        w += (0.37 if inferior else -0.21) * retorno
        w -= 10.0 * smooth(30, 33, abs(j - 45)) * smooth(19, 7, i)


def covinha(a, y, frente, sorriso):
    lateral = a - (38.4 if sorriso else 35.43)
    nivel = y + (36.21 if sorriso else 44.37)
    vinco = lateral + 0.24 * nivel + 0.137 * nivel**2
    distancia = vinco / np.sqrt(1 + (0.24 + 0.274 * nivel) ** 2)
    dobra = G(distancia, 1.21) * G(nivel - 2.28, 4.13) * frente
    volume = G(distancia + 2.78, 1.83) * G(nivel - 0.33, 3.27) * frente
    return dobra, volume


def face(x, y, w, col, estado):
    a = abs(x)
    frente = smooth(35, 52, w)
    if estado in ("repouso", "fala"):
        w -= frente * G(y + 7.8, 4.1) * (1.97 * G(a - 15, 2.45) + 0.4 * G(a - 39.44, 1.92))
    # A ponta e as asas acompanham o mesmo deslocamento em cada expressão.
    nasal = smooth(54, 71, w) * smooth(22, 14, a) * smooth(-45, -35, y) * smooth(-13, -26, y)
    y -= 1.84 * nasal
    x *= 1 - 0.033 * nasal
    # Separar o lóbulo central das asas. A transição lateral da ponta fica
    # mais alta do que o centro e produz uma concavidade curta sob cada asa.
    a = abs(x)
    y += 0.79 * G(a - 10.5, 5.1) * G(y + 35.5, 5.3) * nasal
    ponta = G(a, 8.05) * G(y + 31.3, 6.6) * nasal
    ombro = G(a - 9.4, 2.05) * G(y + 29.8, 4.5) * nasal
    asa = G(a - 13.6, 3.58) * G(y + 31.32, 3.45) * frente
    w += 1.22 * ponta - 0.84 * ombro + 0.83 * asa
    w += 0.41 * G(a - 16.14, 3.83) * G(y + 29.84, 4.91) * frente
    # A borda externa volta sob a asa antes de encontrar a narina.
    curva = 16.73 - 0.122 * (y + 30.12) ** 2
    volta = G(a - curva, 1.18) * G(y + 32.52, 2.89) * frente
    narina = y + 34.85 - 0.275 * (a - 9.17) + 0.064 * (a - 9.17) ** 2
    w -= 0.75 * volta + 1.08 * G(narina, 1.27) * G(a - 9.4, 3.2) * nasal
    tinta = smooth(20, 14, a) * G(y + 31.83, 9.55) * frente
    col += tinta[..., None] * ([0.907, 0.279, 0.178] - col) * 0.88
    col += (asa + 0.44 * ponta)[..., None] * [0.034, -0.012, -0.012]
    col *= 1 - (volta * 0.64 + ombro * 0.42)[..., None] * [0.34, 0.54, 0.56]
    luz = G(x - 1.65, 2.58) * G(y + 26.94, 1.89) * nasal
    col += luz[..., None] * [0.19, 0.083, 0.069]
    sulco = G(a - 9.47, 2.93) * G(narina, 0.77) * nasal
    col *= 1 - sulco[..., None] * [0.65, 0.79, 0.82]
    # Curva de retorno da asa e sombra curta do lóbulo central.
    base_asa = G(y + 34.6 - 0.123 * (a - 13.4) ** 2, 1.19) * G(a - 13.4, 3.24) * frente
    col *= 1 - base_asa[..., None] * [0.34, 0.44, 0.48]
    proxima = G(a, 7.77) * G(y + 40.63, 2.94) * frente
    col *= 1 - proxima[..., None] * [0.32, 0.45, 0.48]
    if estado == "sorriso":
        # A parede interna recua a partir dos incisivos centrais. Os anéis
        # laterais acompanham o arco da dentição até o canto da boca.
        for fileira, fundo, ajuste in ((65, 56.32, -0.36), (66, 53.43, -0.36)):
            pos = a[fileira]
            alvo = fundo + ajuste * G(pos - 11.6, 5.4) - 0.0075 * np.maximum(0, pos - 14) ** 2
            peso = smooth(26, 19, pos) * frente[fileira]
            w[fileira] += peso * (alvo - w[fileira])
    if estado not in ("repouso", "piscar"):
        if estado in ("sorriso", "fala"):
            dobra, volume = covinha(a, y, frente, estado == "sorriso")
            w += 0.19 * volume - 0.34 * dobra
        return
    # O anel central é o contato entre os lábios. Ancorar pigmento e relevo
    # na mesma linha para o centro não parecer uma boca entreaberta.
    boca = frente * smooth(40, 32, a) * smooth(-69, -58, y) * smooth(-31, -42, y)
    antiga = -52 + 0.014 * a * a - 0.000004 * a**4
    alvo = -52.78 + 0.00714 * a * a + 0.0000011 * a**4
    y += boca * (alvo - antiga)
    # A covinha é independente do comprimento dos lábios. Calcular a
    # distância à curva na pele já deslocada para não dobrar a ponta do arco.
    dobra, volume = covinha(a, y, frente, False)
    # Fundir os cantos do sorriso na pele da bochecha.
    w += 2.03 * G(a - 30.61, 4.1) * G(y + 46.65, 3.22) * frente
    # Amortecer a dobra no fim do contato, preservando a fenda central.
    canto = smooth(18, 29, a) * smooth(38, 33, a) * G(y + 46, 5.2) * frente
    for _ in range(23):
        w += 0.21 * canto * (np.roll(w, 1, 0) + np.roll(w, -1, 0) - 2 * w)
    # A bochecha retoma a curvatura além da comissura.
    for _ in range(13):
        w += 0.202 * canto * (np.roll(w, 1, 1) + np.roll(w, -1, 1) - 2 * w)
    # Dissolver a continuação da fenda dos lábios no plano malar antes
    # de esculpir o arco. Os anéis centrais da boca mantêm a profundidade.
    apoio = 60.21 - 0.93 * (a - 34) + 0.91 * (y + 43)
    regiao = smooth(28.6, 31.7, a) * smooth(42, 36, a) * G(y + 43.9, 5.25) * frente
    w += regiao * (apoio - w) + 0.053 * volume - 0.095 * dobra
    w -= 1.45 * G(a - 29, 9) * G(y + 46, 9) * frente
    # Curva contínua do centro do lábio ao canto visível de lado.
    w += 2.97 * G(a - 15, 8.3) * G(y + 51, 9) * frente
    w -= 1.35 * G(a, 8) * G(y + 52, 7) * frente
    # Na comissura, a linha do lábio segue a curva da arcada.
    transicao = G(y - alvo, 5.4) * smooth(47, 69, w) * smooth(33, 22, a)
    w += 0.76 * transicao * (78.32 - 0.016 * a * a - w)
    maca = G(y + 31, 10) * G(a - 36, 13) * frente
    w += 1.05 * maca
    y += 1.15 * maca
    contato = y - alvo
    pele = np.array([0.865, 0.309, 0.185])
    faixa = boca * G(contato, 7.7)
    col += 0.96 * faixa[..., None] * (pele - col)
    sombra = G(contato - 1.15, 1.84) * boca * G(a, 21.0)
    col *= 1 - sombra[..., None] * [0.138, 0.352, 0.322]
    linha = G(contato, 0.86) * smooth(31.18, 27.82, a) * boca
    col *= 1 - linha[..., None] * [0.65, 0.892, 0.912]
    col += (G(contato + 3.19, 1.68) * G(a, 10.34) * boca)[..., None] * [0.151, 0.061, 0.05]
    col *= 1 - (G(a - 29.41, 1.44) * G(contato + 0.09, 1.59) * boca)[..., None] * [0.35, 0.52, 0.56]

    # Manter uma faixa clara entre o fim da boca e a depressão da bochecha.
    intervalo = smooth(29.8, 32.3, a) * smooth(43, 36, a) * G(y + 43.82, 5.82) * frente
    col += intervalo[..., None] * ([0.866, 0.296, 0.169] - col)
    col *= 1 - dobra[..., None] * [0.127, 0.195, 0.211]
    col += volume[..., None] * [0.14, 0.069, 0.046]
    col += (G(contato + 3.76, 2.29) * G(a, 13) * boca)[..., None] * [0.067, 0.0, 0.0]

def atuar(nome, pontos, neutro, estado):
    """Preservar a anatomia da F244 ao mudar a expressão."""
    if nome == "Rosto":
        x, y, w = neutro.transpose(2, 0, 1)
        # A latitude dos anéis muda quando os lábios se abrem. Manter a
        # calota e a órbita estáveis, deixando a bochecha e a boca livres.
        # A parte móvel acompanha os anéis originais dos lábios. Fazer a
        # transição na região larga da bochecha, além do fim da fenda.
        boca = smooth(66, 35, abs(x)) * smooth(-15, -34, y)
        boca *= smooth(4, 42, w)
        nariz = smooth(-43, -32, y) * smooth(24, 12, abs(x)) * smooth(54, 71, w)
        pontos[:] = neutro + (boca * (1 - nariz))[..., None] * (pontos - neutro)
        # Distribuir por toda a bochecha o deslocamento das maçãs.
        canto = smooth(25, 36, abs(x)) * smooth(69, 45, abs(x))
        canto *= smooth(-76, -56, y) * smooth(-10, -31, y) * smooth(5, 34, w)
        if estado == "sorriso":
            # Distribuir a elevação sem alargar a linha da mandíbula.
            lateral = smooth(31, 56, abs(x)) * smooth(-27, -51, y)
            pontos[..., 0] += lateral * (x - pontos[..., 0])
            pontos[..., 2] -= 1.8 * G(abs(x) - 35, 12) * G(y + 42, 13) * boca
        for _ in range(68):
            vizinhos = np.roll(pontos, 1, 1) + np.roll(pontos, -1, 1)
            vizinhos += np.roll(pontos, 1, 0) + np.roll(pontos, -1, 0)
            pontos += 0.166 * canto[..., None] * (vizinhos - 4 * pontos)
        return
    # O centro e a projeção do globo, da íris e do reflexo são os mesmos
    # do repouso. Somente as margens das pálpebras percorrem a córnea.
    pontos[:] = neutro
    if estado == "fala" or not nome.startswith("Pálpebra"):
        return
    cima = nome.startswith("Pálpebra1")
    i, j = np.indices(pontos.shape[:2])
    u = np.clip((j - 45) / 30, -1, 1)
    amplitude = np.maximum(0, np.cos(u * np.pi / 2)) * smooth(22, 7, i)
    superior, inferior = {
        "sorriso": (-1.13, 1.49),
        "susto": (1.78, -1.75),
        "esforco": (-3.12, 1.22),
    }[estado]
    dy = superior if cima else inferior
    if estado == "esforco" and cima:
        dy += 2.27 * u * np.sign(pontos[..., 0])
    pontos[..., 1] += dy * amplitude
    pontos[..., 2] += (-0.47 if cima else 0.31) * dy * amplitude


def labio(pontos, estado):
    # Mover lábios, fundo da boca e arcadas no mesmo espaço.
    x, y, w = pontos.transpose(2, 0, 1)
    area = smooth(54, 32, abs(x)) * smooth(29, 53, w)
    area *= smooth(-73, -57, y) * smooth(-26, -41, y)
    if estado == "sorriso":
        y -= 0.23 * (y + 50) * area
        y -= 4.25 * G(abs(x) - 33, 13) * G(y + 36, 15) * smooth(31, 55, w)
        y -= 0.45 * (y + 43) * smooth(17, 31, abs(x)) * area
        x *= 1 - 0.057 * area
    elif estado == "esforco":
        y -= 0.24 * (y + 49) * area * smooth(9, 27, abs(x))
        y += 0.41 * G(x, 10) * area
    elif estado == "susto":
        w += 3.6 * G(abs(x) - 16, 5.7) * G(y + 48, 8) * smooth(40, 68, w)
        y -= (y + 48) * (0.49 * smooth(8, 23, abs(x)) - 0.14) * area
