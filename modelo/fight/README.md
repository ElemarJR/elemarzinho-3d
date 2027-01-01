# Elemarzinho Fight Zero

[Explorar o modelo animado](https://elemarjr.github.io/elemarzinho-3d/?modelo=fight&vista=rosto#dupla) · [Ficha Fight](ficha.png) · [Poses e vídeo](zero/README.md)

O estúdio tem dois modos de visualização da Fight atual.

- **Animar** usa a [malha articulada](livre/Elemarzinho-Fight.glb), também disponível em [Blender](livre/Elemarzinho-Fight.blend). A cabeça parte da escultura Fight do quadro 703. A órbita, o pavilhão da orelha, a mandíbula e a armação foram adaptados para o giro livre. As íris são castanhas por escolha do autor. O corpo, o esqueleto e as curvas de movimento foram preservados da Fight animada. O arquivo de montagem `livre/corpo.glb` contém essa base sem a cabeça.
- **Poses** usa a [escultura para os cinco quadros](zero/Elemarzinho-Zero.glb) com suas expressões, câmeras e correções específicas para o vídeo. [Instruções de reprodução](zero/README.md).

![Ficha Fight e capturas do navegador em três ângulos](livre/vistas.png)

## Gerar a Fight animada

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

O verificador do Blender testa o encaixe das hastes, rebites e dobradiças, as folgas da armação e a posição dos dentes em repouso, susto e piscada. Durante a piscada, a íris, a pupila e o reflexo só podem tocar a superfície interna da pálpebra superior. O teste de montagem verifica o vínculo da cabeça, as íris e os canais de animação.
