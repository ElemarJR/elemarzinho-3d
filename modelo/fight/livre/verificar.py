"""Verifica a montagem da cabeça, dos óculos e as transições das expressões."""

import livre
import numpy as np
from livre import z
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree


def bvh(nome):
    o = z.allmesh[nome]
    m = o.evaluated_get(z.bpy.context.evaluated_depsgraph_get()).data
    return BVHTree.FromPolygons([v.co[:] for v in m.vertices], [p.vertices[:] for p in m.polygons])


def verificar_superficie(nome):
    # A borda da orelha retorna ao crânio sem atravessar o pavilhão.
    objeto = z.allmesh[nome].evaluated_get(z.bpy.context.evaluated_depsgraph_get())
    faces = objeto.data.polygons
    arvore = bvh(nome)
    for a, b in arvore.overlap(arvore):
        if a < b:
            assert not set(faces[a].vertices).isdisjoint(faces[b].vertices), (nome, a, b)


def cobertura(pele, arcadas):
    # Projeção frontal da arcada. Um fragmento lateral isolado é sinal
    # de que um canino se adiantou aos incisivos durante a transição.
    colunas = []
    for x in range(-27, 28):
        total = 0
        for y in range(-118, -72):
            inicio = (x * z.U, -110 * z.U, 0.5 * y * z.U)
            direcao = (0, 1, 0)
            limite = pele.ray_cast(inicio, direcao)[3]
            if limite and any(a.ray_cast(inicio, direcao, limite)[0] is not None for a in arcadas):
                total += 1
        colunas.append(total)
    return colunas


def verificar_arcadas(pele, estado, fator):
    arcadas = [bvh("Dentes1"), bvh("Dentes-1")]
    linha = np.array(cobertura(pele, arcadas))
    # Um raio tangente à borda de um dente não representa uma coluna
    # de esmalte. Verificar onde a faixa ocupa ao menos duas amostras.
    visiveis = np.flatnonzero(linha >= 2)
    if fator <= 0.51:
        assert not linha.any(), (estado, fator, linha)
    if len(visiveis):
        # As margens finas também unem duas partes visíveis do esmalte.
        assert np.all(linha[visiveis[0] : visiveis[-1] + 1] > 0), (estado, fator, linha)
        assert visiveis[0] <= 27 <= visiveis[-1], (estado, fator, linha)
    if fator == 1:
        assert len(visiveis) >= 22, (estado, linha)


def verificar_proporcoes():
    # Coordenadas locais da cabeça em repouso, antes da montagem no corpo.
    def pontos(nome):
        return np.array([v.co[:] for v in z.allmesh[nome].data.vertices]) / z.U

    def largura(vertices, altura):
        corte = vertices[np.abs(vertices[:, 2] - altura) < 0.89, 0]
        return np.ptp(corte)

    rosto = pontos("Rosto")
    macas = largura(rosto, -25)
    mandibula = largura(rosto, -70)
    assert 0.71 < mandibula / macas < 0.77, (mandibula, macas)
    # Manter o mesmo tamanho aparente nas duas pupilas e a fonte de luz
    # no mesmo quadrante das duas íris, mesmo com a rotação dos globos.
    proporcoes = []
    for lado in ("1", "-1"):
        pupila = pontos("Pupila" + lado)
        iris = pontos("Íris castanha" + lado)
        brilho = pontos("Brilho" + lado)
        diametro = np.ptp(iris[:, 0])

        # Na linha da pupila a margem superior deixa um filete de esclera.
        # A de baixo tangencia a íris. Medir na borda externa do retorno
        # (fileira 6), seguindo a direção do olhar de cada olho.
        centro_pupila = pupila[:, 0].mean()
        cantos = pontos("Pálpebra1" + lado).reshape(-1, 91, 3)[6, [15, 75], 0]
        desvio = int(lado) * (cantos.mean() - centro_pupila) / diametro
        assert 0.08 < desvio < 0.21, (lado, "direção do olhar", desvio)

        def margem(prefixo, lado=lado, centro_x=centro_pupila):
            curva = pontos(prefixo + lado).reshape(-1, 91, 3)[6]
            return curva[np.argmin(abs(curva[:, 0] - centro_x)), 2]

        acima = margem("Pálpebra1") - iris[:, 2].max()
        abaixo = iris[:, 2].min() - margem("Pálpebra-1")
        assert 0.02 < acima / diametro < 0.16, (lado, acima)
        assert -0.04 < abaixo / diametro < 0.055, (lado, abaixo)

        proporcoes.append(np.ptp(pupila[:, 0]) / diametro)
        centro = (pupila.max(axis=0) + pupila.min(axis=0)) / 2
        reflexo = (brilho.max(axis=0) + brilho.min(axis=0)) / 2
        dx, _, dy = (reflexo - centro) / diametro
        assert 0.02 < dx < 0.22 and 0.09 < dy < 0.29, (lado, dx, dy)
    assert all(0.43 < p < 0.51 for p in proporcoes), proporcoes
    assert abs(proporcoes[0] - proporcoes[1]) < 0.02
    # A abertura frontal deve fechar os dois arcos nos mesmos cantos.
    # As colunas 15 e 75 são os extremos, e a fileira 6 é a borda externa.
    for lado in ("1", "-1"):
        cima, baixo = [
            pontos(nome + lado).reshape(-1, 91, 3)[6] for nome in ("Pálpebra1", "Pálpebra-1")
        ]
        for j in (15, 75):
            np.testing.assert_allclose(cima[j, [0, 2]], baixo[j, [0, 2]], atol=1e-4)
        assert np.all(cima[16:75, 2] > baixo[16:75, 2]), lado
        arco = pontos("Sobrancelha" + lado).reshape(41, -1, 3)[20]
        # Um gesto inclina e eleva o mesmo desenho. Validar todas as
        # fileiras, inclusive a espessura e as pontas junto à têmpora.
        nome = "Sobrancelha" + lado
        base = pontos(nome).reshape(41, -1, 3)
        chaves = z.allmesh[nome].data.shape_keys.key_blocks
        for estado in ("susto", "sorriso", "esforco"):
            alvo = np.array([v.co[:] for v in chaves[estado].data]).reshape(base.shape) / z.U
            np.testing.assert_allclose(alvo[:, :, 0], base[:, :, 0], atol=1e-4)
            dy = alvo[:, :, 2] - base[:, :, 2]
            linha = np.linspace(dy[20, 0], dy[20, -1], dy.shape[1])
            assert np.max(abs(dy - linha)) < 1e-4, (nome, estado)
        for parte in ("Globo", "Íris castanha", "Pupila", "Brilho"):
            formas = z.allmesh[parte + lado].data.shape_keys
            if formas:
                assert set(formas.key_blocks.keys()[1:]) <= {"piscar"}, parte + lado
        pico = np.argmax(arco[:, 2])
        assert 0.54 < pico / (len(arco) - 1) < 0.77
        assert arco[pico, 2] - arco[-1, 2] > 8
        assert arco[0, 2] > arco[-1, 2]

    direita = pontos("Orelha1")
    esquerda = pontos("Orelha-1")
    np.testing.assert_allclose(direita, esquerda * [-1, 1, 1], atol=1e-4)
    assert 1.23 < 2 * direita[:, 0].max() / macas < 1.33
    assert 0.27 < np.ptp(direita[:, 1]) / macas < 0.38
    assert 0.37 < np.ptp(direita[:, 2]) / macas < 0.42


def verificar_armacao():
    # As expressões não podem criar chaves de forma na armação.
    for p in ("Aro", "Dobradiça", "Haste", "Rebite", "Rebite lateral"):
        lados = []
        for lado in ("1", "-1"):
            objeto = z.allmesh[p + lado]
            assert objeto.data.shape_keys is None, objeto.name
            pontos = np.array([v.co[:] for v in objeto.data.vertices])
            lados.append(pontos)
        # A seção transversal do lado espelhado pode ser percorrida ao contrário.

        kd = KDTree(len(lados[0]))
        for i, v in enumerate(lados[0]):
            kd.insert(v, i)
        kd.balance()
        desvio = max(kd.find(v)[2] for v in lados[1] * [-1, 1, 1])
        assert desvio < 1e-5, (p, desvio)
    assert z.allmesh["Ponte"].data.shape_keys is None
    # O encaixe nasal tem folga pequena e não penetra a face.
    pele = bvh("Rosto")
    distancia = min(pele.find_nearest(v.co)[3] for v in z.allmesh["Ponte"].data.vertices)
    assert 0 < distancia < 3.5 * z.U, distancia / z.U
    print("armação rígida e simétrica, folga da ponte", distancia / z.U)


for e in livre.formas:
    livre.modelar(e)
livre.preparar_repouso()
verificar_proporcoes()
verificar_armacao()
for i in ["1", "-1"]:
    verificar_superficie("Orelha" + i)
    # O limbo da íris deve ficar à frente da esclera em toda a volta.
    globo = bvh("Globo" + i)
    assert not globo.overlap(bvh("Íris castanha" + i)), ("esclera sobre a íris", i)
    for a, b in [
        ("Rebite", "Haste"),
        ("Rebite", "Dobradiça"),
        ("Rebite lateral", "Haste"),
        ("Dobradiça", "Aro"),
        ("Dobradiça", "Haste"),
        ("Haste", "Aro"),
        ("Haste", "Orelha"),
    ]:
        assert bvh(a + i).overlap(bvh(b + i)), (a, b, i)
    assert bvh("Ponte").overlap(bvh("Aro" + i)), i
pecas = ["Dobradiça1", "Dobradiça-1", "Aro1", "Aro-1", "Ponte", "Haste1", "Haste-1"]
armacao = {p: bvh(p) for p in pecas}
for e in livre.formas:
    etapas = [0] if e == "repouso" else [i / 12 for i in range(1, 13)]
    boca = e in ("sorriso", "esforco", "fala")
    if boca:
        # Incluir os pesos reais de Marcar, Chute, Rasteira e Mergulho
        # e os instantes em que o esmalte começa a aparecer.
        etapas = sorted(set(etapas + [0.51, 0.58, 0.61, 0.65, 0.67, 0.72, 0.74]))
    for fator in etapas:
        for o in z.allmesh.values():
            if o.data.shape_keys:
                for k in list(o.data.shape_keys.key_blocks)[1:]:
                    k.value = fator if k.name == e else 0
        z.bpy.context.view_layer.update()
        if e == "piscar":
            for lado in ("1", "-1"):
                nome_tampa = "Pálpebra1" + lado
                tampa = bvh(nome_tampa)
                # Só as seis fileiras na face interna da margem podem tocar o olho.
                # Cada fileira de 91 vértices contém 90 quadriláteros.
                for parte in ("Íris castanha", "Pupila", "Brilho"):
                    contatos = tampa.overlap(bvh(parte + lado))
                    assert all(i < 6 * 90 for i, _ in contatos), (e, fator, nome_tampa, parte)
        if fator in (0, 0.5, 1):
            verificar_superficie("Rosto")
        pele = bvh("Rosto")
        if boca and fator >= 0.5:
            verificar_arcadas(pele, e, fator)
        for nome, obj in armacao.items():
            assert not pele.overlap(obj), (nome, e, fator)
        if fator in (0, 0.5, 1):
            for lado in ("1", "-1"):
                for nome in ("Pálpebra1", "Pálpebra-1", "Globo", "Íris castanha", "Sobrancelha"):
                    parte = bvh(nome + lado)
                    for p in ("Aro" + lado, "Ponte", "Dobradiça" + lado):
                        assert not parte.overlap(armacao[p]), (p, nome + lado, e, fator)
        # No início do sorriso o branco dos dentes ainda está atrás da boca.
        if e in ("repouso", "piscar", "susto") or (e == "sorriso" and fator <= 0.5):
            for n in ("Dentes1", "Dentes-1"):
                assert not pele.overlap(bvh(n)), (n, e, fator)
    print(e, "ok")
