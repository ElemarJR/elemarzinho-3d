# Elemarzinho Fight E3 · Estudo F104

Esta branch contém a F104. O site público continua na F78. Para inspecionar a F104, sirva a raiz desta branch por HTTP e abra `/fight/?rev=E3&q=315`. Os links externos desta página levam à versão pública.

![Vídeo, F78 e F104 nas cinco poses, com a mesma câmera entre versões](comparacao-f104.png)

O estudo altera a nuca, a testa, a mandíbula e as hastes dos óculos. Os lábios usam a abertura da mandíbula para distinguir a parte superior da inferior. A verificação de `Video181` compara a altura da arcada inferior com a base do queixo após aplicar os pesos da expressão.

Ainda é possível ver a diferença de formato da orelha e do canto da boca no impacto. A base do queixo e as pálpebras inferiores também precisam de revisão nas vistas frontais.

[Comparar o modelo com o vídeo](https://elemarjr.github.io/elemarzinho-3d/fight/) · [Assistir à referência](https://elemarjr.github.io/eximia-fight/assets/video/referencia.mp4)

A E3 é uma candidata para o eximia FIGHT. O Original, a primeira Fight e a E2 permanecem disponíveis. A E3 parte das malhas da primeira Fight, altera as proporções da cabeça, do corpo e dos óculos, reposiciona os olhos e remodela as expressões. O esqueleto mantém 54 ossos e 23 canais de expressão.

## Comparação

[Estúdio da E3](https://elemarjr.github.io/elemarzinho-3d/fight/) · [Abrir na E2](https://elemarjr.github.io/elemarzinho-3d/fight/?rev=E2) · [Arquivos da E2](../e2/)

Ao alternar E2 e E3, o estúdio preserva pose, enquadramento escolhido, giro e zoom. O ajuste automático do tamanho considera a silhueta visível de cada modelo. O render do Blender usa uma câmera fixa por quadro. A referência mostra recortes dos quadros do vídeo.

Na vista de corpo da E3, o recorte usa a projeção da pose na escala estimada do vídeo. No quadro 315 o vídeo termina antes dos pés. O estúdio mostra a imagem até esse limite e mantém os dois tênis visíveis no 3D. O ângulo de referência é de −79°. A posição dos pés foi estimada pelo apoio das solas e pela direção das pernas.

A E3 refaz o contorno do maxilar, as arcadas, o material das sobrancelhas, a direção dos olhos e a relação entre cabeça, tronco e membros. Os dedos da mão direita contornam o eixo do marcador. A mão esquerda se apoia na perna nas duas poses de joelhos e segura a outra extremidade do marcador no fecho.

## Arquivos

- [Projeto Blender](Elemarzinho-Fight-E3.blend) com texturas incorporadas, cinco câmeras e iluminação de estúdio. Abre no sorriso, no quadro 199. Use os marcadores na linha do tempo para trocar de cena.
- [GLB em alta resolução](elemarzinho_alta.glb) para edição e [GLB do jogo](elemarzinho_jogo.glb) para integração.
- [GLB do visualizador](web.glb) derivado do GLB do jogo com Meshopt e texturas WebP. O visualizador verifica a revisão E3 antes de montar a cena. A iluminação, a transparência das lentes e o tratamento dos dentes diferem entre o Blender e o navegador.

## Referências

Cada clipe Video contém uma pose fixa extraída do estudo do [vídeo a 24 quadros por segundo](https://elemarjr.github.io/eximia-fight/assets/video/referencia.mp4). A linha do tempo mantém cada pose até a próxima marca. Os 22 movimentos anteriores continuam disponíveis separadamente.

| Quadro | Clipe | Cena |
| --- | --- | --- |
| [181](https://elemarjr.github.io/elemarzinho-3d/fight/?rev=E3&q=181) | Video181 | Surpresa de joelhos |
| [199](https://elemarjr.github.io/elemarzinho-3d/fight/?rev=E3&q=199) | Video199 | Sorriso de joelhos, mão esquerda apoiada na perna |
| [315](https://elemarjr.github.io/elemarzinho-3d/fight/?rev=E3&q=315) | Video315 | Impacto de perfil, com o oponente fora do estudo |
| [589](https://elemarjr.github.io/elemarzinho-3d/fight/?rev=E3&q=589) | Video589 | Mergulho com o marcador erguido |
| [703](https://elemarjr.github.io/elemarzinho-3d/fight/?rev=E3&q=703) | Video703 | Fecho com o olhar no marcador tampado |

O marcador integrado é filho da mão direita e aparece nas cinco poses. A tampa da ponta acompanha o marcador no fecho e fica oculta nos outros quatro quadros. Nos movimentos anteriores, ele fica oculto para o jogo continuar a usar o acessório externo. As cinco poses incluem ajustes locais de posição dos ombros e da cabeça. O alcance dos braços e o avanço do joelho dianteiro no impacto são ajustados na pose. A escala da cabeça é definida na malha e permanece constante. Ao comparar, considere que a câmera do estudo é ortográfica e que o vídeo corta parte das pernas no impacto.

O gerador usa a posição dos cotovelos em pixels do vídeo e uma profundidade estimada em metros. Essas coordenadas servem para calcular as transformações do esqueleto durante a montagem. As poses podem ser vistas de qualquer ângulo. A verificação da E3 cobre as translações dos membros, a tampa no fecho e o contato de ambas as solas com o chão no impacto, com tolerância de 2 mm nos três GLBs.

## Reconstrução

Desde a raiz do repositório, com Node.js e Python com o módulo bpy 5.3.1 instalado, os comandos abaixo substituem os arquivos gerados da E3. Os quadros de referência em fight/quadros são mantidos.

```sh
cd modelo/montagem
npm ci
npm test
node reconstruir.mjs ../fight/e3 --alta --e3
node web-e2.mjs ../fight/e3/elemarzinho_jogo.glb ../fight/e3/web.glb
node verificar-e2.mjs --e3
python3 blender-e2.py ../fight/e3 32 --e3
for f in ../fight/e3/Blender-*.png
do
  mv "$f" "../../fight/quadros/E3-$(basename "$f")"
done
```

Para inspecionar o comparador, sirva a raiz do projeto com um servidor HTTP local e abra /fight/. Os módulos, as fontes e arquivos 3D do comparador estão no repositório.
