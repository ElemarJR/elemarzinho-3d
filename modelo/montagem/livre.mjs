import { ajustarCorpo } from './corpo-livre.mjs';
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { copyToDocument, prune, dedup, unpartition } from '@gltf-transform/functions';
import { fileURLToPath } from 'node:url';
const root = fileURLToPath(new URL('../fight/livre/', import.meta.url));
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS);
const doc = await io.read(root + 'corpo.glb'),
  r = doc.getRoot();
ajustarCorpo(doc);
const h = await io.read(process.argv[2]);
// A dobra da pálpebra fica tangente à órbita. Suavizar também a normal
// de cada expressão evita uma segunda linha de sombra ao cerrar os olhos.
for (const m of h.getRoot().listMeshes()) {
  const palpebra = m.getName().startsWith('Pálpebra');
  if (!palpebra && m.getName() !== 'Rosto') continue;
  const transicao = (lo, hi, x) => {
    const t = Math.min(1, Math.max(0, (x - lo) / (hi - lo)));
    return t * t * (3 - 2 * t);
  };
  for (const p of m.listPrimitives()) {
    const pos = p.getAttribute('POSITION'),
      norm = p.getAttribute('NORMAL');
    for (let i = 0; i < pos.getCount(); i++) {
      const [x, y, z] = pos.getElement(i, []);
      // Unir o acabamento da pele à volta das pálpebras na malha em repouso.
      const distancia = Math.abs(x) / 0.00404,
        u = distancia - 26,
        v = y / 0.00404;
      const orbita =
        transicao(25, 16, Math.abs(u)) *
        transicao(-24, -18, v) *
        transicao(18, 6, v) *
        transicao(0.13, 0.195, z);
      const maca =
        transicao(0.15, 0.242, z) *
        transicao(-64, -46, v) *
        transicao(-10, -23, v) *
        transicao(53, 29, Math.abs(x) / 0.004);
      if (!palpebra && orbita === 0 && maca === 0) continue;
      const covinha =
        Math.exp(-(((Math.abs(u) - 7) / 7) ** 2 + ((v + 45.69) / 5.61) ** 2)) * transicao(0.14, 0.235, z);
      // Dissolver a sombra do lábio inferior antes de chegar à covinha.
      const labio =
        transicao(0.22, 0.28, z) *
        Math.exp(-(((v + 56.75 - 0.009 * distancia ** 2) / 3.47) ** 2)) *
        transicao(22, 5, distancia);
      const borda =
        orbita *
        Math.max(
          palpebra ? transicao(10.7, 13, Math.abs(u)) : transicao(8, 11, Math.abs(u)),
          transicao(-14, -18, v),
          transicao(3.4 - 0.036 * u * u, 7.4 - 0.032 * u * u, v),
        );
      // Aproximar a cor das duas superfícies onde a pálpebra encontra a testa.
      const contato = transicao(3.7 - 0.037 * u * u, 7.9 - 0.034 * u * u, v);
      const tom = [0.775 - 0.097 * contato, 0.295 - 0.048 * contato, 0.181 - 0.028 * contato];
      const cores = p.getAttribute('COLOR_0'),
        cor = cores.getElement(i, []);
      const dobra = Math.exp(-(((v + 19.54 - 0.039 * u * u) / 1.56) ** 2)) * transicao(15, 7, Math.abs(u));
      const luz = Math.exp(-(((v + 13.19 - 0.023 * u * u) / 0.84) ** 2)) * transicao(15, 7, Math.abs(u));
      cores.setElement(
        i,
        cor.map(
          (c, k) =>
            (c + 0.995 * borda * (tom[k] - c)) * (1 + orbita * (0.38 * luz - 0.26 * dobra)),
        ),
      );
      const origem = norm.getElement(i, []);
      const normalizar = (v) => v.map((c) => c / Math.hypot(...v));
      const apoio = normalizar([x * 2.07, y * 2.13, 1]);
      const suavizar = (n) =>
        normalizar(
          n.map(
            (c, k) =>
              c +
              (apoio[k] - c) *
                (palpebra
                  ? 0.61 + 0.36 * orbita
                  : Math.min(0.96, 0.96 * orbita + 0.56 * maca + 0.79 * covinha + 0.39 * labio)),
          ),
        );
      const base = suavizar(origem);
      for (const t of p.listTargets()) {
        const delta = t.getAttribute('NORMAL');
        if (!delta) continue;
        const fim = suavizar(delta.getElement(i, []).map((c, k) => c + origem[k]));
        delta.setElement(
          i,
          fim.map((c, k) => c - base[k]),
        );
      }
      norm.setElement(i, base);
    }
  }
}
const cranio = doc
  .createNode('CabecaZero')
  .setTranslation([0, 0.319, -0.005])
  .setScale([1.034, 1.034, 0.986]);
const head = r.listNodes().find((n) => n.getName() === 'mixamorig:Head');
head.addChild(cranio);
const nodes = h.getRoot().listScenes()[0].listChildren();
const mp = copyToDocument(doc, h, nodes);
const nomes = ['sorriso', 'susto', 'esforco', 'fala', 'piscar'];
const alvos = nodes.map((n) => mp.get(n));
for (const n of alvos) cranio.addChild(n);
for (const a of r.listAnimations()) {
  const { tempo, pesos } = a.getExtras();
  const entrada = doc
    .createAccessor()
    .setType('SCALAR')
    .setArray(Float32Array.from(tempo, (x) => x / 1000))
    .setBuffer(r.listBuffers()[0]);
  const amostras = new Map();
  for (const no of alvos) {
    const canais = no.getMesh()?.getExtras().targetNames;
    if (!canais?.length) continue;
    const chave = canais.join(',');
    if (!amostras.has(chave)) {
      const dados = pesos.flatMap((v) => canais.map((k) => v[nomes.indexOf(k)] / 1000));
      const saida = doc
        .createAccessor()
        .setType('SCALAR')
        .setArray(new Float32Array(dados))
        .setBuffer(r.listBuffers()[0]);
      const amostra = doc.createAnimationSampler().setInput(entrada).setOutput(saida);
      amostras.set(chave, amostra);
      a.addSampler(amostra);
    }
    a.addChannel(
      doc.createAnimationChannel().setTargetNode(no).setTargetPath('weights').setSampler(amostras.get(chave)),
    );
  }
  a.setExtras({});
}
await doc.transform(prune({ keepLeaves: true }), dedup({ propertyTypes: ['Accessor'] }), unpartition());
await io.write(root + 'Elemarzinho-Fight.glb', doc);
