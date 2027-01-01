# Elemarzinho · Fight Zero

[Comparar com o vídeo](index.html#703) · [Modelo 3D](Elemarzinho-Zero.glb) · [Blender](Elemarzinho-Zero.blend) · [Revisão anterior](https://github.com/ElemarJR/elemarzinho-3d/tree/f08bebf305efdccf275b0bd89c38df5901812d4e/modelo/fight/zero)

O estudo reúne cinco poses fixas do vídeo. O fecho (703) abre o comparador. Selecione susto (181), sorriso (199), impacto (315) ou mergulho (589) para conferir as outras expressões. Para executar localmente, inicie `python3 -m http.server` na raiz do repositório e abra `/modelo/fight/zero/#703`.

![Fecho no vídeo, no Blender e no navegador](web703trio.png)

| Comparação | Rosto | Corpo | Detalhes |
| --- | --- | --- | --- |
| Vídeo, Blender e navegador | [Expressões](webrosto.png) | [Poses](webposes.png) | [Ampliação](webzoom.png) |
| Vídeo, versão anterior e atual | [Expressões](rostos.png) | [Poses](poses.png) | [Mãos](maos.png) |

O olhar do fecho acompanha o marcador. O rosto, a armação, os braços e as mãos foram ajustados nas poses. A largura do queixo no fecho e a posição da mão de apoio no susto e no sorriso ainda diferem do vídeo. O arquivo `luz.js` aplica no navegador os campos de luz do GLB, incluindo `_TOM315` e `_TOM703`. Outros visualizadores podem exibir materiais diferentes.

## Gerar novamente

Com Python 3.13, `bpy==5.3.1` e NumPy, execute em processo separado dentro desta pasta.

```sh
python3 gerar.py saida
```

O script inicializa o Blender com uma cena vazia. O diretório de saída recebe o BLEND, o GLB e dez imagens PNG. Os arquivos de mesmo nome na saída serão substituídos. Para uma prévia rápida das imagens, use `SAVE=0 SIZE=320 SAMPLES=2 python3 gerar.py previa`. Com a exportação ativa, o cálculo da luz do GLB usa 48 amostras independentemente da resolução dos PNGs.

A malha do rosto usa curvas distintas para testa, mandíbula e nuca. Os anéis de vértices acompanham o contorno da boca. As chaves de forma corrigem expressões e dobras dos membros ao trocar de pose. O script `clips.py` reagrupa os canais do GLB exportado pelo Blender em cinco clipes. As posições do modelo e da câmera constam em `gerar.py`. Atualize os valores de `shots` do comparador ao mudar a calibração.

## Verificar a entrega

Execute `python3 verificar.py` para validar a estrutura do GLB, os cinco campos de luz difusa, a cor das duas íris, os ossos, os clipes e a expressão facial de cada quadro. Para validar uma nova geração, use `python3 verificar.py saida/Elemarzinho-Zero.glb`.

Com o mesmo ambiente Python usado na geração, execute `python3 verificar_arcadas.py` ou `python3 verificar_arcadas.py saida/Elemarzinho-Zero.blend`. O teste projeta raios em direção aos vértices das duas arcadas nas cinco poses. Verifica 35 ângulos de −85° a 85°, em passos de 5°. Em cada vista, compara a projeção dos vértices visíveis com a abertura delimitada pelas bordas dos lábios e exige que os dentes fiquem ocultos no susto e no fecho. A verificação depende da ordem dos anéis e das 256 colunas da malha do rosto.

Execute `python3 verificar_armacao.py` ou `python3 verificar_armacao.py saida/Elemarzinho-Zero.blend` para detectar interseções entre a superfície do rosto e os dois aros e a ponte dos óculos. O teste usa as malhas deformadas nas cinco poses e verifica cada peça separadamente. O teste também verifica se cada rebite frontal toca a haste e permanece exposto. No sorriso e no mergulho, verifica se as peças das narinas atravessam a pele. O contato das hastes com as orelhas requer inspeção visual.
