# Elemarzinho Fight

[Explorar o modelo animado](https://elemarjr.github.io/elemarzinho-3d/?modelo=fight&vista=rosto#dupla) · [Ficha Fight](ficha.png) · [Poses e vídeo](zero/README.md)

A versão atual é a **F300**. O estúdio tem dois modos.

- **Animar** usa a [malha articulada](livre/Elemarzinho-Fight.glb), também em [Blender](livre/Elemarzinho-Fight.blend), com 54 ossos, cinco expressões e 22 movimentos.
- **Poses** congela a mesma malha em cinco instantes. O estúdio e o [comparador de vídeo](zero/) usam a câmera, a luz e os materiais de [personagem.js](../../assets/versoes/personagem.js).

## Revisão F300

O personagem foi esculpido de novo a partir das quatro vistas da [ficha](ficha.png): frente, três quartos, perfil e costas. A [issue 15](https://github.com/ElemarJR/elemarzinho-3d/issues/15) tem a lista do que não batia na F266. A [issue 16](https://github.com/ElemarJR/elemarzinho-3d/issues/16) cuidou do que aparece de perto, de lado e em movimento. A [issue 17](https://github.com/ElemarJR/elemarzinho-3d/issues/17) acertou a armação, o olho e a boca de perfil.

![Ficha em cima e F300 no navegador embaixo](../../comparar/ficha-f300/corpo.webp)

[Rosto](../../comparar/ficha-f300/rosto.webp) · [Camiseta e braços](../../comparar/ficha-f300/tronco.webp) · [Calça e tênis](../../comparar/ficha-f300/pernas.webp) · [Expressões](../../comparar/expressoes300.webp) · [Giro](../../comparar/giro300.webp)

| Sobreposição da silhueta com a ficha | Frente | Três quartos | Perfil | Costas |
| --- | ---: | ---: | ---: | ---: |
| F266 | 0,912 | 0,900 | 0,924 | 0,907 |
| F300, primeiro ciclo | 0,947 | 0,923 | 0,971 | 0,942 |
| F300 | 0,951 | 0,932 | 0,970 | 0,945 |

O perfil da ficha não é um perfil exato: a cabeça está girada uns 6 graus e o corpo uns 9. O número da tabela usa a câmera que favorece cada versão. Com a câmera na posição certa do corpo, o primeiro ciclo cai para 0,952 e a versão atual fica em 0,970.

As íris continuam castanhas, por escolha do autor. Na ficha são azuis.

### Como foi feita

| Arquivo | O que faz |
| --- | --- |
| [`cabeca.py`](f300/cabeca.py) | O volume da cabeça, tirado dos contornos da ficha |
| [`pecas.py`](f300/pecas.py) | Rosto com boca, pálpebras, olhos, orelhas, sobrancelhas, óculos, dentes e as cinco expressões |
| [`corpo.py`](f300/corpo.py) | Camiseta, braços, mãos, calça e tênis |
| [`pintar.py`](f300/pintar.py) | Lê a cor da ficha nas quatro vistas, desconta a luz do estúdio e grava só o pigmento |
| [`montar.py`](f300/montar.py) | Junta tudo no esqueleto e grava o GLB |
| [`leve-fight.mjs`](../montagem/leve-fight.mjs) | Comprime o GLB para a página, de 24,7 MB para 5,2 MB, sem tirar nenhum triângulo |
| [`base.glb`](f300/base.glb) | Esqueleto, movimentos e pesos herdados da F266 |
| [`fotos.py`](f300/fotos.py) | Fotografa o modelo para o site |

Para montar de novo, use Python 3.13 e um compilador C:

```sh
pip install bpy==5.3.1 numpy scipy scikit-image opencv-python-headless matplotlib xatlas fast-simplification
cd modelo/fight/f300
python3 montar.py base.glb ../livre/Elemarzinho-Fight.glb
node ../../montagem/leve-fight.mjs ../livre/Elemarzinho-Fight.glb ../livre/Elemarzinho-Fight-web.glb
python3 ../livre/blender.py
npm --prefix ../../montagem ci
npm --prefix ../../montagem test
```

As seções abaixo são o histórico das revisões anteriores. Os programas em `livre/` e `../montagem/livre.mjs` montam a F266.

## Revisão F266

Em [Saltar](https://elemarjr.github.io/elemarzinho-3d/?modelo=fight&movimento=Saltar&instante=0.38&angulo=-90#dupla) e [Voadora](https://elemarjr.github.io/elemarzinho-3d/?modelo=fight&movimento=Voadora&instante=0.38&angulo=-90#dupla), a mão esquerda abre os dedos durante o salto e volta a fechá-los na aterrissagem. O mínimo e o anelar têm curvas próprias nas três articulações. Os links abrem os movimentos pausados no ângulo inverso.

[Antes e depois](../../comparar/F266-inverso.png) · [Giro da mão](../../comparar/F266-giro.png) · [Sequência dos saltos](../../comparar/F266-movimento.png)

## Revisão F265

A cabeça em repouso conserva a geometria da F244. As expressões preservam os arcos das sobrancelhas e o centro dos olhos. A abertura das pálpebras e o contato dos dentes acompanham a expressão. A mão direita envolve o marcador nos 18 movimentos de luta. A esquerda tem flexão própria.

- [Expressões de frente](../../comparar/expressoes266.png)
- [Susto](zero/#181), [sorriso](zero/#199), [impacto](zero/#315), [mergulho](zero/#589) e [fecho](zero/#703)
- [GLB](livre/Elemarzinho-Fight.glb) e [Blender](livre/Elemarzinho-Fight.blend)

## Revisão F244 da Fight livre

A [issue 14](https://github.com/ElemarJR/elemarzinho-3d/issues/14) reúne os 59 ajustes e verificações. No [comparador](../../comparar/), escolha entre a ficha Fight e a F230 para conferir a F244 de frente, em três quartos e de perfil.

- [Testes de tonalidade](../../comparar/tom244.png) com a geometria da F230. Cada linha mantém a câmera fixa para separar a iluminação da pigmentação.
- [Rosto em repouso](../../comparar/giro-rosto244.png) e [olhar](../../comparar/expressao244.png) com íris castanhas, luz na região inferior e reflexo no alto. A pálpebra inferior acompanha o volume das maçãs.
- [Orelhas e hastes](../../comparar/orelhas244.png), [mandíbula e pescoço](../../comparar/mandibula244.png), [piscada](../../comparar/piscar244.png) e [giro completo](../../comparar/giro244.png).
- O material do navegador usa as cores da malha e luzes do estúdio. A visualização em outro leitor de GLB pode variar.

## Revisão F230 da Fight livre

A [issue 13](https://github.com/ElemarJR/elemarzinho-3d/issues/13) reúne 62 ajustes e verificações da [vista frontal em repouso](../../comparar/rosto230.png). No [comparador](../../comparar/), escolha a ficha Fight ou a F212 para conferir a F230 em três ângulos.

- [Olhos e sobrancelhas](../../comparar/detalhes230.png) — a abertura de cada olho e a orientação das íris castanhas são ajustadas separadamente. Os fios seguem a curva da testa.
- [Nariz e covinhas](../../comparar/boca230.png) — o volume das asas acompanha a ponta. As dobras das bochechas têm controles próprios de posição e relevo.
- [Teste de luz lateral e início do sorriso](../../comparar/relevo230.png), [piscada](../../comparar/piscar230.png) e [giro](../../comparar/giro230.png) no navegador.

## Revisão F212 da Fight livre

O módulo `livre/frontal.py` ajusta as superfícies depois da projeção da cabeça. A [issue 12](https://github.com/ElemarJR/elemarzinho-3d/issues/12) acompanha 48 itens da [frontal em repouso](../../comparar/rosto212.png). O [comparador](../../comparar/) abre com a ficha Fight à esquerda e a F212 à direita. Selecione F191 para comparar com a versão anterior.

- [Olhos e sobrancelhas](../../comparar/olhar212.png) — os arcos das pálpebras compartilham os cantos e as sobrancelhas acompanham a superfície da testa. As íris permanecem castanhas.
- [Nariz e sorriso](../../comparar/sorriso212.png) — a sombra das narinas acompanha as asas. A cor do sorriso segue o ponto de contato dos lábios no repouso e na piscada.
- [Giro livre](../../comparar/giro212.png) e [expressões](../../comparar/expressoes212.png) — capturas do GLB no navegador.

## Revisão F191 da Fight livre

A [issue 11](https://github.com/ElemarJR/elemarzinho-3d/issues/11) reúne 60 ajustes da F177. No [comparador](https://elemarjr.github.io/elemarzinho-3d/comparar/?v=f191), escolha a ficha ou a F177 e mova a divisória. Para conferir o encaixe em movimento, abra o modelo livre e selecione Acenar ou Andar.

| Região | Comparação | Como foi construída |
| --- | --- | --- |
| Armação | [Original e novas curvas](../../comparar/original191.png) · [Peças isoladas](../../comparar/oculos191.png) | Aros espelhados com a base arredondada inspirada no Original. Ponte, hastes e pinos acompanham a cabeça sem deformação facial. |
| Orelhas | [Raiz e cavidade](../../comparar/orelhas191.png) | A implantação usa a superfície da têmpora para combinar normais e pigmentação. |
| Pele | [Testes de luz](../../comparar/luz191.png) | A luz de preenchimento, a cor local e a reflexão da mandíbula foram ajustadas no estúdio do navegador. As imagens com luz branca ou sem efeito de pele servem para diagnóstico. |
| Braços | [Quatro ângulos](../../comparar/bracos191.png) · [Movimento](../../comparar/movimento191.png) | A influência dos ossos do braço identifica a manga também na axila. A rotação se distribui entre a clavícula e o braço. |

## Revisão F177 da Fight livre

A [issue 10](https://github.com/ElemarJR/elemarzinho-3d/issues/10) acompanha os 182 itens identificados na F95. O [comparador](https://elemarjr.github.io/elemarzinho-3d/comparar/?v=f177) permite deslizar a divisória sobre a ficha ou uma captura anterior. As imagens abaixo abrem diretamente no navegador.

| Região | Como conferir |
| --- | --- |
| Pálpebras e iluminação | [Olhos ampliados](../../comparar/olhos177.png), [evolução do repouso](../../comparar/palpebras177.png) e [comparação de luz com câmera fixa](../../comparar/luz177.png) |
| Crânio, olhos, armação e boca | [Frente e três quartos](../../comparar/rosto177.png) e [perfil](../../comparar/perfil177.png) |
| Cartilagem e posição das hastes | [Orelhas ampliadas](../../comparar/orelhas177.png) e [giro em 12 ângulos](../../comparar/giro177.png) |
| Mandíbula, nuca e postura em repouso | [Frente e três quartos](../../comparar/postura177.png) e [perfil e costas](../../comparar/costas177.png) |
| Dedos, gola, mangas, jeans e tênis | [Mãos e pés](../../comparar/maos177.png) e [roupa e solas](../../comparar/roupa177.png) |
| Movimento do rosto | [Sorriso em cinco etapas](../../comparar/sorriso177.png), [expressões](../../comparar/expressoes177.png) e [piscada](../../comparar/piscar177.png) |

A câmera livre mantém a projeção ortográfica. Nos testes de perspectiva, a distância focal alterava a proporção entre nariz e orelhas durante o giro. A correção da profundidade foi aplicada à malha e às chaves de expressão, com o mesmo enquadramento nas vistas a 0°, 35° e 90°.

O módulo `../montagem/corpo-livre.mjs` aplica as mudanças corporais durante a montagem. A gola, os cadarços e os ilhoses acompanham o esqueleto por meio dos pesos dos vértices vizinhos. O teste de montagem verifica as rotações, a soma dos pesos, as juntas, os índices e os materiais dessas peças.

## Revisão F95 do rosto livre

A [issue 9](https://github.com/ElemarJR/elemarzinho-3d/issues/9) registra os 224 pontos de comparação com a [ficha Fight](ficha.png). As colunas das imagens desta seção mostram a ficha e as revisões F66 e F95.

| Itens | O que foi conferido | Evidência |
| --- | --- | --- |
| 1–32 | Contorno do crânio, relevo das duas rugas, implantação e direção dos pelos | [Frente e três quartos](../../comparar/rosto95.png) |
| 33–66 | Pupilas, reflexos, abertura dos olhos e contato das pálpebras com as bochechas | [Rosto ampliado](../../comparar/repouso95.png) |
| 67–87 | Curvatura e espessura dos aros, ponte, encaixe das hastes e rebites | [Três vistas](../../comparar/vistas95.png) |
| 88–115 | Curva do nariz, asas e sombra acima dos lábios | [Antes e depois](../../comparar/rosto95.png) |
| 116–147 | Linha dos lábios, cantos do sorriso e movimento das maçãs do rosto | [Transição em cinco etapas](../../comparar/sorriso95.png) |
| 148–173 | Hélice, concha, trago e lóbulo | [Detalhes das orelhas](../../comparar/orelhas95.png) |
| 174–195 | Mandíbula, queixo, continuidade da nuca, gola e ombros | [Giro](../../comparar/giro95.png) e [corpo](../../comparar/corpo95.png) |
| 196–224 | Luz com as expressões zeradas, textura da pele, olhar e assimetria do sorriso | [Expressões](../../comparar/expressoes95.png) |

As larguras abaixo são distâncias entre as bordas aparentes em recortes frontais de 480 × 480 px. A linha é medida em pixels a partir do topo. Pequenas variações de borda dependem da suavização da imagem.

| Linha | Região | Ficha | F66 | F95 |
| --- | --- | ---: | ---: | ---: |
| 120 | Testa | 271 | 275 | 270 |
| 270 | Orelhas | 381 | 380 | 381 |
| 400 | Mandíbula | 207 | 205 | 205 |
| 450 | Ombros | 182 | 228 | 177 |

A revisão visual comparou a F95 com a ficha e a F66. Na F95, restavam diferenças no relevo interno da orelha, na projeção do nariz e na parte da haste visível através da abertura do aro distante. A dobra inferior dos olhos ficava mais marcada no susto.

## Gerar a F266

Na raiz do repositório, use Node com npm e um ambiente Python com NumPy e bpy. Os comandos substituem o GLB e o BLEND da pasta livre. O diretório temporário recebe a cabeça intermediária.

```sh
npm --prefix modelo/montagem ci
destino=$(mktemp -d)
EXPORTAR=1 LUZ=44 python3 modelo/fight/livre/livre.py "$destino"
node modelo/montagem/livre.mjs "$destino/cabeca.glb"
python3 modelo/fight/livre/blender.py
python3 modelo/fight/livre/verificar.py "$destino"
npm --prefix modelo/montagem test
shasum -a 256 -c modelo/fight/original.sha256
```

O módulo `livre/acabamento.py` define a curva do sorriso, a dobra interna das orelhas, as pálpebras e a armação da cabeça livre. Durante a montagem, os anéis que formam a boca se movem sem deslocar a base do nariz. O estúdio simula o reflexo da janela sobre o acetato ao girar a cabeça.

O verificador do Blender testa o encaixe das hastes, rebites e dobradiças, as folgas da armação e a posição dos dentes em repouso, susto e piscada. Durante a piscada, a íris, a pupila e o reflexo só podem tocar a superfície interna da pálpebra superior. O verificador também mede a proporção entre pupila e íris, o quadrante dos reflexos e os cruzamentos da superfície do rosto no início, no meio e no fim de cada expressão. O teste de montagem verifica o vínculo da cabeça, as íris e os canais de animação.
