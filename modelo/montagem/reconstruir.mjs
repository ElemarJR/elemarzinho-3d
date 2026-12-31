import { poses } from './poses-e2.mjs';
// A malha e cada destino de expressão passam pela mesma transformação em repouso.
// Não há escala no osso da cabeça durante a reprodução.
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { Matrix4, Vector3 } from 'three';
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { fileURLToPath } from 'node:url';
import assert from 'node:assert/strict';
import { mkdirSync } from 'node:fs';
import { resolve } from 'node:path';
const dest = resolve(process.argv[2] ?? '../fight/e2');

process.chdir(fileURLToPath(new URL('../../', import.meta.url)));
const nome = 'elemarzinho';
import { forma, remodelar } from './escultura.mjs';
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS);
const pasta = 'modelo/fight';
function conferir() {
  for (const linha of readFileSync(pasta + '/original.sha256', 'utf8')
    .trim()
    .split('\n')) {
    const [hash, arquivo] = linha.split('  ');
    assert.equal(createHash('sha256').update(readFileSync(arquivo)).digest('hex'), hash, arquivo);
  }
}
function olhos(root) {
  const skin = root.listSkins()[0],
    inv = skin.getInverseBindMatrices();
  assert.equal(skin.listJoints().length, 54);
  for (const [i, o] of skin.listJoints().entries()) {
    if (!/Eye$/.test(o.getName())) continue;
    const local = new Vector3(...forma('olho', o.getWorldTranslation())).applyMatrix4(
      new Matrix4().fromArray(o.getParentNode().getWorldMatrix()).invert(),
    );
    const delta = local.clone().sub(new Vector3(...o.getTranslation()));
    o.setTranslation(local.toArray());
    inv.setElement(i, new Matrix4().fromArray(o.getWorldMatrix()).invert().toArray());
    for (const anim of root.listAnimations())
      for (const ch of anim.listChannels()) {
        if (ch.getTargetNode() !== o || ch.getTargetPath() !== 'translation') continue;
        const s = ch.getSampler(),
          out = s.getOutput().clone();
        s.setOutput(out);
        for (let j = 0; j < out.getCount(); j++)
          out.setElement(j, new Vector3(...out.getElement(j, [])).add(delta).toArray());
      }
  }
}
async function gerar(tipo) {
  const arquivo = nome + '_' + tipo + '.glb';
  const doc = await io.read(pasta + '/' + arquivo),
    root = doc.getRoot();
  olhos(root);
  await remodelar(doc);
  poses(doc);
  root.getDefaultScene().setExtras({ variante: 'fight', revisao: 'E2' });
  await io.write(dest + '/' + arquivo, doc);
}
conferir();
assert(![resolve(pasta), resolve('modelo')].includes(dest), 'Use uma pasta separada para a E2');
mkdirSync(dest, { recursive: true });
await gerar('jogo');
if (process.argv.includes('--alta')) await gerar('alta');
conferir();
