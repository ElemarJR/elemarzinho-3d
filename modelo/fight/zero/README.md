# Elemarzinho Fight Zero

Modelo independente com cinco poses reconstruídas a partir dos quadros do vídeo. O gerador abre uma cena vazia e constrói cabeça, corpo, esqueleto, roupas, óculos e marcador. As duas íris são castanhas nas cinco poses.

[Comparação dos rostos](rostos.png) · [Corpo inteiro](poses.png) · [Giro no navegador](giro.png) · [Cena do Blender](Elemarzinho-Zero.blend) · [Modelo 3D](Elemarzinho-Zero.glb)

## Susto no quadro 181

[Vídeo, Blender e navegador](quadro181.png) · [Olhar no vídeo e nas duas malhas](olhar.png) · [Iluminação no Blender e nas duas versões do visor](luznova.png)

A pálpebra superior acompanha a curvatura do globo. A inferior fica mais plana sob a íris e se curva nos cantos. O branco dos olhos recebe uma tonalidade quente perto da pele. A posição das pupilas e o tamanho dos reflexos foram ajustados para o olhar elevado do susto.

## Olhar e mordida

[Vídeo e duas revisões do rosto em detalhe](faces.png) · [Vídeo, Blender e navegador em detalhe](tela.png)

As três linhas usam os mesmos recortes dos quadros de referência. No 181, compare a margem inferior da pálpebra e a luz nas duas íris castanhas. No 199, observe como o esmalte escurece sob o lábio e na direção dos cantos. No 589, siga a diagonal da boca até a extremidade arredondada da arcada inferior.

O Blender e o visor variam a intensidade do reflexo nos olhos durante o susto. As arcadas do sorriso e do mergulho têm cores próprias. A malha do corpo foi preservada nas cinco poses.

## Expressão e contorno do rosto

[Vídeo e duas revisões do Blender](ampla.png) · [Mergulho em quatro ângulos](perfis589.png)

A comparação mantém o enquadramento de cada quadro. No susto, observe a abertura da boca e a transição da mandíbula para o queixo. No sorriso, acompanhe as pálpebras inferiores e as bochechas. No mergulho, veja a forma da lente próxima e o encaixe do queixo quando a cabeça gira. As quatro vistas de inspeção usam a mesma pose do modelo. O vídeo mostra apenas o ângulo da primeira prancha.

## Nariz e dentes no sorriso e no mergulho

[Vídeo, Blender e navegador](visao.png) · [Curvas dos sorrisos](arcadas.png) · [Incisivos de perfil](incisivos.png) · [Perfis no Blender e no navegador](perfis199.png)

No quadro 199, a altura dos incisivos varia ao longo da arcada. O recuo no centro mantém a borda dos dentes dentro da abertura dos lábios. As vistas a 80° e 85° dos dois lados mostram essa relação. Para comparar a iluminação, a cabeça gira com a câmera fixa nos dois renderizadores. No quadro 589, o canto próximo à câmera sobe com a bochecha e a fileira inferior fica menos exposta.

[Detalhes dos quadros 199 e 589](alvos.png) · [Sorriso de frente e dos dois lados](lados.png)

A primeira prancha mostra o vídeo à esquerda, a revisão `ebfa8a3` no centro e a atual à direita. Na segunda, as duas linhas mostram a mesma rotação, cada uma sob a iluminação da respectiva revisão. Compare onde termina a dobra junto à narina, a distância dos incisivos ao lábio e a altura do encontro das duas arcadas. Os ângulos de −57° e +54° são vistas de inspeção da malha.

No mergulho, a sombra começa sob a asa e acompanha a base arredondada da ponta. A baixa resolução do vídeo limita a leitura das bordas de cada dente e da narina.

## Olhar, sorriso e nariz nos quadros 181, 199 e 589

[Vídeo, revisão anterior e Blender](trio.png) · [Detalhes dos olhos, das sobrancelhas e do nariz](detalhe.png)

[Recortes dos três quadros](foco.png) · [Vídeo, Blender e navegador na mesma escala](versoes.png) · [Nariz e arcadas do 199](sorriso.png) · [Sorriso em cinco ângulos](sorriso-angulos.png)

No quadro 181, observe a posição das íris entre as pálpebras e quanto do branco dos olhos aparece junto à armação. No 589, acompanhe a curva da ponta do nariz até a sombra da asa mais próxima da câmera. Os recortes ampliados usam os quadros originais do vídeo.

No quadro 199, compare a base do nariz com o lábio superior. As asas acompanham o sorriso e a ponta desce no centro. A posição das duas arcadas, a curvatura da linha de contato e a sombra nas laterais acompanham a abertura da boca. O giro mostra a geometria da pose em torno do eixo vertical da cabeça. Só a primeira coluna dos recortes usa o vídeo.

As três expressões compartilham a forma arredondada da ponta e das asas do nariz. O sorriso eleva as bochechas e muda a curvatura da pálpebra inferior. A direção do olhar acompanha a posição das íris sobre os globos. No mergulho, a inclinação da cabeça deixa a projeção do nariz e o olho mais distante junto à borda interna do aro. O comparador mantém o enquadramento anterior para que o tamanho dos olhos e o contorno da orelha possam ser conferidos na mesma escala.

## Susto no quadro 181

[Vídeo e dois renders na mesma escala](susto.png) · [Cinco ângulos da cabeça](angulos.png) · [Comparativo do visor com o Blender](luz.png)

No Blender, selecione o quadro 3. A boca fica entreaberta e os dentes permanecem atrás dos lábios. A maçã do rosto, a transição da mandíbula para o queixo e a curva do nariz foram revistas com a câmera do quadro 181. Gire a cabeça para conferir como as hastes passam por cima das orelhas. O vídeo mostra apenas o ângulo original. Os outros ângulos servem para inspecionar a malha.

As camadas de cor de Susto e Mergulho acompanham o movimento da pele, das sobrancelhas, da esclera e das íris. Isso mantém as sombras junto às pálpebras e à base nasal quando a malha muda de forma. O Blender e o visor têm iluminação específica para susto, sorriso e mergulho.

O módulo `iluminacao.py` usa o Cycles para calcular a luz difusa direta e indireta nas cinco poses. Uma segunda passagem sem as sobrancelhas e as pálpebras permite suavizar a sombra na junção dessas superfícies com a pele, mantendo a sombra dos óculos. O GLB guarda a luz por vértice nos atributos `_DIF199`, `_DIF315`, `_DIF181`, `_DIF589` e `_DIF703`. Os três canais normalizados guardam a raiz quadrada da energia dividida por quatro. O visor recupera a luz linear com `4 * rgb * rgb`.

Ao orbitar a câmera, a parte difusa permanece ligada à pose e os reflexos acompanham a vista. Se o próprio modelo gira em relação às luzes, o visor passa gradualmente à iluminação dinâmica. Esmalte, branco dos olhos, pontos de luz e rebites usam iluminação dinâmica em todas as vistas.

O script `sombras.py` mede a visibilidade da luz com raios sobre a cabeça em cada pose. No GLB, `_LUZ0` guarda os quatro primeiros valores por vértice. `_LUZ1` guarda o quinto valor de visibilidade. Seus três outros canais guardam o tom do esmalte no sorriso para os dentes e a cor no susto para a pele, os olhos e as sobrancelhas. A camada `_TOM589` guarda a cor no mergulho, inclusive nas duas arcadas. O visor combina esses atributos com sombras dinâmicas e um mapa de ambiente de luzes de estúdio. Visualizadores externos que ignoram atributos personalizados mostram a cor de base com a iluminação local.

## Expressões

[Antes e depois com a cabeça de frente](frente.png) · [Vídeo, versão anterior e nova versão](expressoes.png)

A vista frontal mantém a mesma câmera e a mesma luz nas cinco poses. No sorriso, uma bochecha sobe mais que a outra e a pálpebra inferior acompanha o canto da boca. No impacto, os olhos se contraem e os dentes se apertam. No susto, a testa acompanha a elevação das sobrancelhas. No mergulho, o olhar se dirige para baixo. No fecho, as pálpebras baixam e as sobrancelhas relaxam.

As bordas das pálpebras se curvam até a superfície dos olhos. Para conferir o encaixe, isole a cabeça e gire o sorriso e o impacto até ver a íris de perfil. No impacto, observe também a posição dos incisivos em relação aos lábios de ambos os lados. O segundo quadro de controle usa o braço mais baixo para expor a mordida.

## Cabeça e mandíbula

O [comparativo de perfil e frontal](perfil.png) mostra o vídeo, a revisão anterior (`ebfa8a3`) e a malha atual. O enquadramento mantém a escala de cada pose na imagem de referência. O volume posterior do crânio, a testa, a região sob o lóbulo e a base da mandíbula têm curvas próprias. A arcada inferior recua sob os lábios. As sobrancelhas acompanham a superfície da testa em cada expressão.

A [verificação da mandíbula](controle.png) usa os quadros [315](../../../fight/quadros/315.png) e [319](referencia-319.png) do vídeo. A segunda linha conserva a cabeça de impacto com uma aproximação da posição do braço e do marcador quatro quadros depois. Essa configuração serve apenas para inspeção. O arquivo 3D contém os cinco clipes da tabela. As [vistas sem o braço](rotacao.png) mostram o mesmo impacto no Blender com a câmera em quatro posições.

## Verificação visual

Na raiz do repositório, execute `python3 -m http.server 8000 --bind 127.0.0.1` e abra [o comparador local](http://127.0.0.1:8000/modelo/fight/zero/). A terceira coluna carrega o GLB diretamente. Arraste para girar, use a roda para ampliar e restaure a vista para comparar as três colunas. O controle **Sobrepor vídeo ao Blender** coloca o quadro de referência sobre a segunda coluna com a transparência escolhida. **Isolar cabeça no 3D** oculta o corpo e o marcador na terceira coluna para inspecionar a mandíbula. **Restaurar vista** exibe o corpo novamente e zera a sobreposição.

Ative **Rosto de frente** e alterne as poses para comparar os gestos sem a inclinação da cabeça. Apenas a terceira coluna muda de orientação. Você pode girar e ampliar o rosto. A troca de pose recentraliza a vista. Para sair do modo frontal, desative o botão, alterne o isolamento, selecione o corpo inteiro ou restaure a vista.

| Cena | Quadro no Blender | Quadro do vídeo | Clipe GLB |
| --- | --- | --- | --- |
| Sorriso | 1 | 199 | Video199 |
| Impacto | 2 | 315 | Video315 |
| Susto | 3 | 181 | Video181 |
| Mergulho | 4 | 589 | Video589 |
| Fecho | 5 | 703 | Video703 |

O enquadramento é ortográfico, estimado por pose. A profundidade dos membros e a parte oculta do crânio são interpretações. O vídeo corta os pés no impacto. Há diferenças de iluminação entre Cycles e WebGL. Cada clipe mantém uma pose estática. A integração com as animações do jogo é uma etapa separada.

## Gerar novamente

Com Python 3.13, `bpy==5.3.1` e NumPy, execute em processo separado dentro desta pasta.

```sh
python3 gerar.py saida
```

O script inicializa o Blender com uma cena vazia. O diretório de saída recebe o BLEND, o GLB e dez imagens PNG. Os arquivos de mesmo nome na saída serão substituídos. Para uma prévia rápida das imagens, use `SAVE=0 SIZE=320 SAMPLES=2 python3 gerar.py previa`. Com a exportação ativa, o cálculo da luz do GLB usa 48 amostras independentemente da resolução dos PNGs.

A malha do rosto usa curvas distintas para testa, mandíbula e nuca. Os anéis de vértices acompanham o contorno da boca. As chaves de forma corrigem expressões e dobras dos membros ao trocar de pose. O script `clips.py` reagrupa os canais do GLB exportado pelo Blender em cinco clipes. As posições do modelo e da câmera constam em `gerar.py`. Atualize os valores de `shots` do comparador ao mudar a calibração.

Para reproduzir a segunda linha da verificação, use uma cópia do gerador com `SAVE=0` e renderize a pose de impacto. Em `centros[315]`, o centro passa para `(293.5, 176.1)`. Em `plans[315]`, substitua os três pontos do braço que segura o marcador por `((275, 272, 49), (355, 235, 79), (411, 189, 97))` e as extremidades do marcador por `((445, 227, 96), (374, 132, 103))`. A orientação, a escala e a malha da cabeça permanecem iguais.

## Verificar a entrega

Execute `python3 verificar.py` para validar a estrutura do GLB, os cinco campos de luz difusa, a cor das duas íris, os ossos, os clipes e a expressão facial de cada quadro. Para validar uma nova geração, use `python3 verificar.py saida/Elemarzinho-Zero.glb`.

Com o mesmo ambiente Python usado na geração, execute `python3 verificar_arcadas.py` ou `python3 verificar_arcadas.py saida/Elemarzinho-Zero.blend`. O teste projeta raios em direção aos vértices das duas arcadas nas cinco poses. Verifica 35 ângulos de −85° a 85°, em passos de 5°. Em cada vista, compara a projeção dos vértices visíveis com a abertura delimitada pelas bordas dos lábios e exige que os dentes fiquem ocultos no susto e no fecho. A verificação depende da ordem dos anéis e das 256 colunas da malha do rosto.

Execute `python3 verificar_armacao.py` ou `python3 verificar_armacao.py saida/Elemarzinho-Zero.blend` para detectar interseções entre a superfície do rosto e os dois aros e a ponte dos óculos. O teste usa as malhas deformadas nas cinco poses e verifica cada peça separadamente. O teste também verifica se cada rebite frontal toca a haste e permanece exposto. No sorriso e no mergulho, verifica se as peças das narinas atravessam a pele. O contato das hastes com as orelhas requer inspeção visual.

O modelo anterior continua disponível no histórico do Git em `ebfa8a3`. Os arquivos desta pasta são independentes dos modelos carregados pelo site público e pelo jogo.
