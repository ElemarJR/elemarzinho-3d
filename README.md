[![Elemarzinho em 3D com o Original acenando e a Fight em guarda](docs/home.jpg)](https://elemarjr.github.io/elemarzinho-3d/)

# Elemarzinho em 3D

**[Explorar o rosto da Fight](https://elemarjr.github.io/elemarzinho-3d/?modelo=fight&vista=rosto#dupla)** · [Original e Fight lado a lado](https://elemarjr.github.io/elemarzinho-3d/?vista=rosto#dupla) · [Comparar as cinco poses com o vídeo](https://elemarjr.github.io/elemarzinho-3d/modelo/fight/zero/#703)

**Saiu de um desenho. Hoje anda, fala e luta.**

O Elemarzinho nasceu como uma [ficha de personagem](modelo/ficha.png), com frente, perfil e costas. A partir dessa única imagem, o Claude criou um modelo 3D com esqueleto, expressões e 22 animações, 18 delas de luta.

**[Conhecer o Elemarzinho ↗](https://elemarjr.github.io/elemarzinho-3d/)** · [Mexer com ele](https://elemarjr.github.io/elemarzinho-3d/#mexa) · [Ver a evolução](https://elemarjr.github.io/elemarzinho-3d/#noite)

Ele é um dos lutadores do [eximia FIGHT](https://elemarjr.github.io/eximia-fight/).

## Duas versões

A [comparação interativa](https://elemarjr.github.io/elemarzinho-3d/#dupla) coloca Original e Fight na mesma pose. Gire a câmera, pause o movimento e aproxime o rosto para conferir a expressão.

- **Original** segue a ficha inicial. Os caminhos dos arquivos originais continuam disponíveis.
- **[Fight](modelo/fight/)** tem proporções próprias. Em **Animar**, explore a cabeça livre com olhos castanhos, expressões e 22 movimentos. Em **Poses**, examine as cinco cenas da galeria no mesmo modelo. O [comparador](modelo/fight/zero/) reúne vídeo, captura e modelo 3D. Veja a [ficha Fight](modelo/fight/ficha.png) e a [comparação em três ângulos](modelo/fight/livre/vistas.png).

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

## Clonar e abrir os modelos

Instale o [Git LFS](https://git-lfs.com/) e execute uma vez por computador:

```sh
git lfs install
git clone https://github.com/ElemarJR/elemarzinho-3d.git
cd elemarzinho-3d
git lfs fsck
```

O Git LFS baixa os arquivos `.blend`, `.glb` e `.npz` da versão aberta. Para baixar só o código e as imagens, use `GIT_LFS_SKIP_SMUDGE=1 git clone --depth 1 https://github.com/ElemarJR/elemarzinho-3d.git`. Dentro do clone, execute `git lfs pull` antes de abrir os modelos ou testar o site.

O histórico foi migrado para o LFS. Se você tem um clone anterior, preserve seu trabalho local e faça um clone novo em outra pasta. Evite mesclar o histórico antigo de volta à main.
