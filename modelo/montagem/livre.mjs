import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { copyToDocument, prune, dedup, unpartition } from '@gltf-transform/functions';
import { fileURLToPath } from 'node:url';
const root = fileURLToPath(new URL('../fight/livre/', import.meta.url));
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS);
const doc = await io.read(root + 'corpo.glb'),
  r = doc.getRoot();
// O bordo dianteiro da gola acompanha a base do pescoço. Os ombros
// descem gradualmente até a costura, preservando a pele e o esqueleto.
const camisa = r.listMeshes().find((m) => m.getName() === 'camiseta');
const pos = camisa.listPrimitives()[0].getAttribute('POSITION');
for (let i = 0; i < pos.getCount(); i++) {
  const [x, y, z] = pos.getElement(i, []);
  if (y <= 1.07) continue;
  const t = Math.min(1, (y - 1.07) / 0.13);
  const gola = Math.exp(-((x / 0.091) ** 2 + ((z - 0.105) / 0.082) ** 2));
  const ombro = Math.exp(-(((Math.abs(x) - 0.181) / 0.069) ** 2));
  pos.setElement(i, [x, y + t * t * (3 - 2 * t) * (0.016 * gola - 0.011 * ombro), z]);
}
const h = await io.read(process.argv[2]);
const cranio = doc.createNode('CabecaZero').setTranslation([0, 0.319, -0.005]).setScale([1.034, 1.034, 0.986]);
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
