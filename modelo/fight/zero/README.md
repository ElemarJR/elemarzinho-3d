# Elemarzinho Fight Zero

Modelo independente com cinco poses reconstruídas a partir dos quadros do vídeo. O gerador abre uma cena vazia e constrói cabeça, corpo, esqueleto, roupas, óculos e marcador. As únicas imagens usadas na comparação são os quadros do vídeo e as renderizações do novo modelo. A cor verde das íris é intencional.

[Comparação dos rostos](rostos.png) · [Corpo inteiro](poses.png) · [Giro no navegador](giro.png) · [Cena do Blender](Elemarzinho-Zero.blend) · [Modelo 3D](Elemarzinho-Zero.glb)

## Verificação visual

Na raiz do repositório, execute `python3 -m http.server 8000 --bind 127.0.0.1` e abra [o comparador local](http://127.0.0.1:8000/modelo/fight/zero/). A terceira coluna carrega o GLB diretamente. Arraste para girar, use a roda para ampliar e restaure a vista para comparar as três colunas. O controle **Sobrepor vídeo ao Blender** coloca o quadro de referência sobre a segunda coluna com a transparência escolhida. **Restaurar vista** também zera a sobreposição.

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

O script inicializa o Blender com uma cena vazia. O diretório de saída recebe o BLEND, o GLB e dez imagens PNG. Os arquivos de mesmo nome na saída serão substituídos. Para uma prévia rápida, use `SIZE=320 SAMPLES=2 python3 gerar.py previa`. Para renderizar somente as imagens, defina `SAVE=0`.

A malha do rosto usa curvas distintas para testa, mandíbula e nuca. Os anéis de vértices acompanham o contorno da boca. As chaves de forma corrigem expressões e dobras dos membros ao trocar de pose. O script `clips.py` reagrupa os canais do GLB exportado pelo Blender em cinco clipes. As posições do modelo e da câmera constam em `gerar.py`. Atualize os valores de `shots` do comparador ao mudar a calibração.

## Verificar a entrega

Execute `python3 verificar.py` para validar a estrutura do GLB, os ossos, os clipes e a expressão facial de cada quadro. Para validar uma nova geração, use `python3 verificar.py saida/Elemarzinho-Zero.glb`.

O modelo anterior continua disponível no histórico do Git em `a7db3a6`. Os arquivos desta pasta são independentes dos modelos carregados pelo site público e pelo jogo.
