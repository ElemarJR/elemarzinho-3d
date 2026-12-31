import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { MeshoptDecoder } from 'meshoptimizer';
import assert from 'node:assert/strict';
import { fileURLToPath } from 'node:url';

await MeshoptDecoder.ready;
const io = new NodeIO()
  .registerExtensions(ALL_EXTENSIONS)
  .registerDependencies({ 'meshopt.decoder': MeshoptDecoder });
const load = async (name) =>
  (await io.read(fileURLToPath(new URL('../fight/' + name + '.glb', import.meta.url)))).getRoot();
const ids = (xs) => xs.map((x) => x.getName()).sort();
const skeleton = (r) => r.listSkins()[0].listJoints();
const expressions = (r) => [...new Set(r.listMeshes().flatMap((m) => m.getExtras().targetNames ?? []))].sort();
const shots = [181, 199, 315, 589, 703].map((q) => 'Video' + q);
const base = await load('elemarzinho_jogo');
assert.equal(skeleton(base).length, 54);
assert.equal(base.listAnimations().length, 22);
for (const file of ['elemarzinho_alta', 'elemarzinho_jogo', 'web']) {
  const scene = await load('e2/' + file);
  assert.equal(scene.getDefaultScene().getExtras().revisao, 'E2');
  assert.deepEqual(ids(skeleton(scene)), ids(skeleton(base)));
  assert.deepEqual(expressions(scene), expressions(base));
  assert.deepEqual(ids(scene.listAnimations()), [...ids(base.listAnimations()), ...shots].sort());
  for (const acc of scene.listAccessors())
    assert(acc.getArray().every(Number.isFinite), file + ' ' + acc.getName());
  const marker = scene.listNodes().find((n) => n.getName() === 'CanetaE2');
  assert.deepEqual(marker.getScale(), [0, 0, 0]);
  for (const clip of scene.listAnimations().filter((a) => shots.includes(a.getName()))) {
    const ch = clip.listChannels();
    assert(ch.some((c) => c.getTargetPath() === 'weights'));
    assert(
      ch.some(
        (c) =>
          c.getTargetNode() === marker &&
          c.getTargetPath() === 'scale' &&
          c
            .getSampler()
            .getOutput()
            .getArray()
            .every((v) => v > 0),
      ),
    );
    for (const joint of skeleton(scene))
      assert(ch.some((c) => c.getTargetNode() === joint && c.getTargetPath() === 'rotation'));
  }
  console.log(
    file,
    skeleton(scene).length,
    'ossos,',
    expressions(scene).length,
    'canais,',
    scene.listAnimations().length,
    'clipes',
  );
}
