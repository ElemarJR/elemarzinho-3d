import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { dedup, prune, weld, meshopt, textureCompress } from '@gltf-transform/functions';
import { MeshoptEncoder, MeshoptDecoder } from 'meshoptimizer';
import sharp from 'sharp';

const [entrada, saida] = process.argv.slice(2);
await Promise.all([MeshoptEncoder.ready, MeshoptDecoder.ready]);
const io = new NodeIO()
  .registerExtensions(ALL_EXTENSIONS)
  .registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });
const doc = await io.read(entrada);
doc.setLogger({ debug() {}, info() {}, warn: console.warn, error: console.error });
await doc.transform(dedup({ propertyTypes: ['Accessor', 'Texture'] }), weld());

// Texturas em WebP. Só a pele do rosto continua em 2048.
const grupos = [
  [/head_col/, 2048, 93],
  [/(head|shirt)_nrm/, 1024, 90],
  [/(shirt|jeans|arm|upper)_col/, 1024, 84],
  [/(jeans|arm|upper|sole)_nrm/, 512, 92],
  [/_orm/, 512, 75],
  [/eye|sole_col|dente|oculos|palpebra/, 1024, 90],
];
for (const [pattern, lado, quality] of grupos)
  await doc.transform(
    textureCompress({ encoder: sharp, targetFormat: 'webp', pattern, resize: [lado, lado], quality, effort: 90 }),
  );

await doc.transform(prune({ keepAttributes: false }), meshopt({ encoder: MeshoptEncoder, level: 'high' }));
await io.write(saida, doc);
