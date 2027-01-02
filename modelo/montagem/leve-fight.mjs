// Versão da Fight que a página carrega: a mesma malha, os mesmos ossos, nomes, expressões e movimentos, só que comprimida.
//   node leve-fight.mjs ../fight/livre/Elemarzinho-Fight.glb ../fight/livre/Elemarzinho-Fight-web.glb
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { meshopt, textureCompress } from '@gltf-transform/functions';
import { MeshoptEncoder } from 'meshoptimizer';
import sharp from 'sharp';
import fs from 'node:fs';

const [entrada, saida] = process.argv.slice(2);
if (!saida || entrada === saida) throw Error('uso: node leve-fight.mjs entrada.glb saida.glb');
await MeshoptEncoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder });
const doc = await io.read(entrada);
const antes = doc.getRoot().listNodes().map((n) => n.getName());
await doc.transform(
  textureCompress({ encoder: sharp, targetFormat: 'webp', quality: 90, slots: /baseColor/ }),
  meshopt({ encoder: MeshoptEncoder, level: 'high', quantizePosition: 16, quantizeNormal: 10, quantizeTexcoord: 14, quantizeColor: 12 }),
);
const depois = doc.getRoot().listNodes().map((n) => n.getName());
if (antes.some((n) => !depois.includes(n))) throw Error('A compressão perdeu alguma peça.');
await io.write(saida, doc);
const mb = (a) => (fs.statSync(a).size / 1048576).toFixed(1) + ' MB';
console.log(mb(entrada), '->', mb(saida));
