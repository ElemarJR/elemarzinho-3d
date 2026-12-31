# Elemarzinho Fight E2

[Comparar o modelo com o vídeo](https://elemarjr.github.io/elemarzinho-3d/fight/) · [Assistir à referência](https://elemarjr.github.io/eximia-fight/assets/video/referencia.mp4)

A E2 é uma candidata para o eximia FIGHT. O Original e a primeira versão Fight permanecem nas pastas anteriores. A E2 parte das malhas da primeira Fight, altera as proporções da cabeça, do corpo e dos óculos, reposiciona os olhos e remodela as expressões. O esqueleto mantém 54 ossos e 23 canais de expressão.

## Arquivos

- [Projeto Blender](Elemarzinho-Fight-E2.blend) com texturas incorporadas, cinco câmeras e iluminação de estúdio. Abre no sorriso, no quadro 199. Use os marcadores na linha do tempo para trocar de cena.
- [GLB em alta resolução](elemarzinho_alta.glb) para edição e [GLB do jogo](elemarzinho_jogo.glb) para integração.
- [GLB do visualizador](web.glb) derivado do GLB do jogo com Meshopt e texturas WebP. O visualizador verifica a revisão E2 antes de montar a cena. A iluminação, a transparência das lentes e o tratamento dos dentes diferem entre o Blender e o navegador.

## Referências

Cada clipe Video contém uma pose fixa extraída do estudo do [vídeo a 24 quadros por segundo](https://elemarjr.github.io/eximia-fight/assets/video/referencia.mp4). A linha do tempo mantém cada pose até a próxima marca. Os 22 movimentos anteriores continuam disponíveis separadamente.

| Quadro | Clipe | Cena |
| --- | --- | --- |
| 181 | Video181 | Surpresa de joelhos |
| 199 | Video199 | Sorriso com as duas mãos no marcador |
| 315 | Video315 | Impacto de perfil, com o oponente fora do estudo |
| 589 | Video589 | Mergulho com o marcador erguido |
| 703 | Video703 | Fecho com o olhar no marcador |

O marcador integrado é filho da mão direita e aparece nas cinco poses. Nos movimentos anteriores, ele fica oculto para o jogo continuar a usar o acessório externo. As poses de impacto e mergulho incluem um ajuste de alcance do braço direito para a silhueta do vídeo. Ao comparar, considere que a câmera do estudo é ortográfica e que o vídeo corta parte das pernas no impacto.

## Reconstrução

Desde a raiz do repositório, com Node.js e Python com o módulo bpy 5.3.1 instalado, os comandos abaixo substituem os arquivos gerados da E2. Os quadros de referência em fight/quadros são mantidos.

```sh
cd modelo/montagem
npm ci
npm test
node reconstruir.mjs ../fight/e2 --alta
node web-e2.mjs ../fight/e2/elemarzinho_jogo.glb ../fight/e2/web.glb
node verificar-e2.mjs
python3 blender-e2.py ../fight/e2 32
mv ../fight/e2/Blender-*.png ../../fight/quadros/
```

Para inspecionar o comparador, sirva a raiz do projeto com um servidor HTTP local e abra /fight/. Os módulos, fontes e arquivos 3D do comparador estão no repositório.
