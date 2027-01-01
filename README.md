[![Elemarzinho em 3D: careca, de óculos pretos e camiseta cinza, acenando na página do projeto](docs/home.jpg)](https://elemarjr.github.io/elemarzinho-3d/)

# Elemarzinho em 3D

**[Fight Zero no estúdio](https://elemarjr.github.io/elemarzinho-3d/?modelo=fight&q=703#dupla)** · [Comparar as cinco poses com o vídeo](https://elemarjr.github.io/elemarzinho-3d/modelo/fight/zero/#703) · [Modelo e código](modelo/fight/zero/)

O estúdio abre com Original e Fight Zero lado a lado. Para explorar as animações da versão E3, selecione **Animar · E3**.

[Arquivo Fight E3](https://elemarjr.github.io/elemarzinho-3d/fight/?rev=E3) · [Arquivos e montagem](modelo/fight/e3/)

É possível alternar entre E3 e [E2](modelo/fight/e2/) com a mesma pose e a mesma câmera. O laboratório anterior continua disponível com o Original e a primeira versão Fight.

**Saiu de um desenho. Hoje anda, fala e luta.**

O Elemarzinho nasceu como uma [ficha de personagem](modelo/ficha.png), com frente, perfil e costas. A partir dessa única imagem, o Claude criou um modelo 3D com esqueleto, expressões e 22 animações, 18 delas de luta.

**[Conhecer o Elemarzinho ↗](https://elemarjr.github.io/elemarzinho-3d/)** · [Mexer com ele](https://elemarjr.github.io/elemarzinho-3d/#mexa) · [Ver a evolução](https://elemarjr.github.io/elemarzinho-3d/#noite)

Ele é um dos lutadores do [eximia FIGHT](https://elemarjr.github.io/eximia-fight/).

## Duas versões

A [comparação interativa](https://elemarjr.github.io/elemarzinho-3d/#dupla) coloca Original e Fight na mesma pose. Gire a câmera, pause o movimento e aproxime o rosto para conferir a expressão.

- **Original** segue a ficha inicial. Os caminhos dos arquivos originais continuam disponíveis.
- **[Fight](modelo/fight/)** adapta o personagem às proporções do vídeo. Veja a [ficha de estudo](modelo/fight/ficha.png), as [poses no jogo](modelo/fight/bancada.jpg) e os arquivos de [jogo](modelo/fight/elemarzinho_jogo.glb), [alta resolução](modelo/fight/elemarzinho_alta.glb) e [Blender](modelo/fight/elemarzinho.blend).

## O modelo Original

| Arquivo | Para que serve | Tamanho |
| --- | --- | --- |
| [`elemarzinho_leve.glb`](modelo/elemarzinho_leve.glb) | O que a página carrega. 97 mil triângulos, malha e texturas compactadas | 2,0 MB |
| [`elemarzinho_jogo.glb`](modelo/elemarzinho_jogo.glb) | Jogos e outros programas. 122 mil triângulos, sem compactação | 12 MB |
| [`elemarzinho_alta.glb`](modelo/elemarzinho_alta.glb) | Vídeo e imagem. Mais detalhe na malha e nas texturas | 29 MB |
| [`elemarzinho.blend`](modelo/elemarzinho.blend) | Abrir e editar no Blender | 22 MB |
| [`marcador.glb`](modelo/marcador.glb) | A arma dele na luta. Basta pôr como filho do osso `mixamorig:RightHand`, já vem na posição certa | 16 KB |

- **Esqueleto:** 54 ossos, com os nomes usados pelo Mixamo. Inclui todos os dedos e os olhos.
- **Animações do dia a dia:** `Parado`, `Acenar`, `Andar` e `Falar`.
- **Animações de luta:** `Guarda`, `Avancar`, `Recuar`, `Correr`, `Agachar`, `Saltar`, `SaltoLongo`, `Rolar`, `Defender`, `Riscar`, `Marcar`, `Chute`, `Rasteira`, `Voadora`, `Mergulho`, `Atordoado`, `Cair` e `Vencer`. O rosto acompanha cada golpe. Todas ficam no lugar: quem desloca o personagem é o jogo. As que não são ciclo começam e terminam na `Guarda`.
- **Rosto:** controles com os nomes usados pelo ARKit, como `jawOpen`, `mouthSmileLeft` e `eyeBlinkRight`.

Ainda não foi testado com animações do Mixamo nem com captura de rosto pelo iPhone.

## Por dentro

A ficha serviu duas vezes. Primeiro como medida: o contorno das três vistas define o volume do corpo. Depois como tinta: as cores do desenho são projetadas na malha.

| Pasta | O que tem |
| --- | --- |
| [`index.html`](index.html) e [`assets/`](assets/) | A página. O 3D fica em [`boneco.js`](assets/js/boneco.js) |
| [`modelo/`](modelo/) | A ficha e os arquivos do personagem |
| [`modelo/montagem/`](modelo/montagem/) | O código em Python que junta malhas, texturas, esqueleto e animações |

Para montar o `elemarzinho_jogo.glb` de novo, use Python 3.13 e um compilador C.

```sh
pip install bpy==5.3.1 numpy scipy scikit-image opencv-python-headless
cd modelo/montagem
python3 montar.py
```

### Os movimentos de luta

Eles nascem no [eximia FIGHT](https://github.com/ElemarJR/eximia-fight), onde cada golpe tem seu tempo e cada passo tem peso: o pé fica cravado no chão, a bacia oscila e o corpo absorve a queda. A caminhada do dia a dia também vem de lá. A versão Original mantém a gravação histórica em [`luta.json`](modelo/montagem/luta.json), e o [`luta.py`](modelo/montagem/luta.py) põe nos arquivos do personagem, sem tocar em malha nem textura.

```sh
cd modelo/montagem
python3 luta.py ../elemarzinho_jogo.glb ../elemarzinho_alta.glb ../elemarzinho.blend
```

### A versão leve

Ela sai do `elemarzinho_jogo.glb` com o [`leve.mjs`](modelo/montagem/leve.mjs), em Node. Para abri-la em three.js, use o `MeshoptDecoder`.

A pasta traz as malhas e as texturas já prontas. As etapas de escultura e pintura, que vieram antes, não estão aqui.

## Abrir a página no seu computador

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

Depois acesse [localhost na porta 8000](http://127.0.0.1:8000/).

## O que falta

A página mostra a ficha e a [lista do que ainda não bate com ela](https://elemarjr.github.io/elemarzinho-3d/#problemas).

- [ ] [Alisar a orelha e apoiar a haste dos óculos, vistas de costas](https://github.com/ElemarJR/elemarzinho-3d/issues/3)
- [ ] [Dar dobra à pálpebra fechada](https://github.com/ElemarJR/elemarzinho-3d/issues/4)
- [ ] [Arredondar a boca no “ô” e na surpresa](https://github.com/ElemarJR/elemarzinho-3d/issues/5)
- [ ] [Encher o nariz e curvar os óculos, de perfil](https://github.com/ElemarJR/elemarzinho-3d/issues/6)
- [ ] [Baixar a sobrancelha na cara de bravo](https://github.com/ElemarJR/elemarzinho-3d/issues/7)
- [ ] [Alisar a gola nos ombros](https://github.com/ElemarJR/elemarzinho-3d/issues/8)
- [x] Criar os movimentos de luta
- [x] Levar o modelo para o eximia FIGHT

[Recursos e licenças](licencas/README.md)

## Sobre o projeto

Um experimento de [Elemar Jr](https://elemarjr.com/), feito com o Claude. Para levar IA à engenharia de software da sua empresa, [conheça a eximia.co](https://eximia.co/).
