// Gera elemarzinho_leve.glb, a versão que a página carrega, a partir de elemarzinho_jogo.glb.
//   npm i @gltf-transform/core@4 @gltf-transform/extensions@4 @gltf-transform/functions@4 meshoptimizer sharp
//   node leve.mjs ../elemarzinho_jogo.glb ../elemarzinho_leve.glb
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { dedup, prune, weld, simplifyPrimitive, meshopt, textureCompress } from '@gltf-transform/functions';
import { MeshoptEncoder, MeshoptDecoder, MeshoptSimplifier } from 'meshoptimizer';
import sharp from 'sharp';

const [entrada, saida] = process.argv.slice(2);
await Promise.all([MeshoptEncoder.ready, MeshoptDecoder.ready, MeshoptSimplifier.ready]);
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });
const doc = await io.read(entrada);
doc.setLogger({ debug() {}, info() {}, warn: console.warn, error: console.error });
await doc.transform(dedup({ propertyTypes: ['Accessor', 'Texture'] }), weld());

// Menos triângulos onde não há expressão. O rosto fica inteiro.
for (const malha of doc.getRoot().listMeshes())
  for (const p of malha.listPrimitives())
    if (!p.listTargets().length) simplifyPrimitive(p, { simplifier: MeshoptSimplifier, ratio: 0.5, error: 0.0006, lockBorder: false });

// Texturas em WebP. Só a pele do rosto continua em 2048.
const grupos = [
  [/head_col/, 2048, 80],
  [/(head|shirt)_nrm/, 1024, 90],
  [/(shirt|jeans|arm|upper)_col/, 1024, 84],
  [/(jeans|arm|upper|sole)_nrm/, 512, 92],
  [/_orm/, 512, 75],
  [/eye|sole_col|dente|oculos|palpebra/, 1024, 90],
];
for (const [pattern, lado, quality] of grupos)
  await doc.transform(textureCompress({ encoder: sharp, targetFormat: 'webp', pattern, resize: [lado, lado], quality, effort: 90 }));

await doc.transform(prune({ keepAttributes: false }), meshopt({ encoder: MeshoptEncoder, level: 'high' }));
await io.write(saida, doc);
