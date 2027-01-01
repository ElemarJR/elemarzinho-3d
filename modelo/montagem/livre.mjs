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
  if (!m.getName().startsWith('Pálpebra')) continue;
  for (const p of m.listPrimitives()) {
    const pos = p.getAttribute('POSITION'),
      norm = p.getAttribute('NORMAL');
    for (let i = 0; i < pos.getCount(); i++) {
      const [x, y] = pos.getElement(i, []);
      const origem = norm.getElement(i, []);
      const normalizar = (v) => v.map((c) => c / Math.hypot(...v));
      const apoio = normalizar([x * 2.07, y * 2.13, 1]);
      const suavizar = (n) => normalizar(n.map((c, k) => 0.39 * c + 0.61 * apoio[k]));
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
