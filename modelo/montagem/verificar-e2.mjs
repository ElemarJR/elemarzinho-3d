import { Matrix4, Vector3 } from 'three';
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { MeshoptDecoder } from 'meshoptimizer';
import assert from 'node:assert/strict';
import { fileURLToPath } from 'node:url';

// Amostra uma pose fixa e calcula a altura das solas com os mesmos pesos do GLB.
function conferirImpacto(root, channels, file) {
  for (const c of channels) {
    const target = c.getTargetNode(),
      value = c.getSampler().getOutput();
    if (c.getTargetPath() === 'translation') target.setTranslation(value.getElement(0, []));
    if (c.getTargetPath() === 'rotation') target.setRotation(value.getElement(0, []));
  }
  for (const name of ['sola_D', 'sola_E']) {
    const mesh = root.listMeshes().find((m) => m.getName() === name);
    assert(mesh, file + ' ' + name);
    const skin = root
        .listNodes()
        .find((n) => n.getMesh() === mesh)
        .getSkin(),
      bind = skin.getInverseBindMatrices();
    const matrices = skin
      .listJoints()
      .map((bone, i) =>
        new Matrix4()
          .fromArray(bone.getWorldMatrix())
          .multiply(new Matrix4().fromArray(bind.getElement(i, []))),
      );
    let min = Infinity;
    const v = new Vector3(),
      p = new Vector3();
    for (const primitive of mesh.listPrimitives()) {
      const positions = primitive.getAttribute('POSITION');
      const joints = primitive.getAttribute('JOINTS_0');
      const weights = primitive.getAttribute('WEIGHTS_0');
      for (let i = 0; i < positions.getCount(); i++) {
        p.fromArray(positions.getElement(i, []));
        const ids = joints.getElement(i, []),
          w = weights.getElement(i, []);
        let y = 0;
        for (let j = 0; j < w.length; j++) if (w[j]) y += w[j] * v.copy(p).applyMatrix4(matrices[ids[j]]).y;
        min = Math.min(min, y);
      }
    }
    assert(Math.abs(min) < 0.002, file + ' Video315 ' + name + ' fora do piso em ' + min + ' m');
  }
}

// Em Video181, o alvo de susto desloca a arcada. Confira a malha deformada
// antes da rotação da cabeça, no eixo vertical comum aos dentes e ao queixo.
function conferirQueixo(channels, file) {
  function base(name) {
    const channel = channels.find(
      (c) => c.getTargetPath() === 'weights' && c.getTargetNode().getMesh()?.getName() === name,
    );
    assert(channel, file + ' Video181 sem pesos em ' + name);
    const weights = channel.getSampler().getOutput().getArray();
    let lowest = Infinity;
    for (const primitive of channel.getTargetNode().getMesh().listPrimitives()) {
      const pos = primitive.getAttribute('POSITION');
      const targets = primitive.listTargets().map((t) => t.getAttribute('POSITION'));
      const delta = [];
      for (let i = 0; i < pos.getCount(); i++) {
        const point = pos.getElement(i, []);
        // Exclui pescoço e gola da medição da face.
        if (name === 'cabeca' && point[2] < 0.15) continue;
        let y = point[1];
        for (let j = 0; j < targets.length; j++) {
          if (weights[j] && targets[j]) y += weights[j] * targets[j].getElement(i, delta)[1];
        }
        lowest = Math.min(lowest, y);
      }
    }
    assert(Number.isFinite(lowest), name);
    return lowest;
  }
  assert(base('dentes_inf') > base('cabeca'), file + ' Video181 com dentes abaixo do queixo');
}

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
const revision = process.argv.includes('--e3') ? 'E3' : 'E2';
for (const file of ['elemarzinho_alta', 'elemarzinho_jogo', 'web']) {
  const scene = await load(revision.toLowerCase() + '/' + file);
  assert.equal(scene.getDefaultScene().getExtras().revisao, revision);
  assert.deepEqual(ids(skeleton(scene)), ids(skeleton(base)));
  assert.deepEqual(expressions(scene), expressions(base));
  assert.deepEqual(ids(scene.listAnimations()), [...ids(base.listAnimations()), ...shots].sort());
  for (const acc of scene.listAccessors())
    assert(acc.getArray().every(Number.isFinite), file + ' ' + acc.getName());
  if (revision === 'E3') {
    for (const name of ['cabeca', 'dentes_inf', 'dentes_sup', 'braco_D', 'braco_E', 'camiseta', 'calca']) {
      const mesh = scene.listMeshes().find((m) => m.getName() === name);
      assert(mesh, name);
      for (const p of mesh.listPrimitives()) {
        const count = p.getAttribute('POSITION').getCount();
        for (const attribute of p.listAttributes()) assert.equal(attribute.getCount(), count, name);
        for (const target of p.listTargets())
          for (const attr of target.listAttributes()) assert.equal(attr.getCount(), count, name);
        assert(
          p
            .getIndices()
            .getArray()
            .every((i) => i < count),
          name,
        );
      }
    }
  }
  const marker = scene.listNodes().find((n) => n.getName() === 'Caneta' + revision);
  assert.deepEqual(marker.getScale(), [0, 0, 0]);
  for (const clip of scene.listAnimations().filter((a) => shots.includes(a.getName()))) {
    const ch = clip.listChannels();
    if (revision === 'E3') {
      const cover = ch.find(
        (c) => c.getTargetNode().getName() === 'TampaFecho' && c.getTargetPath() === 'scale',
      );
      assert(cover, file + ' tampa em ' + clip.getName());
      const closed = clip.getName() === 'Video703';
      assert(
        cover
          .getSampler()
          .getOutput()
          .getArray()
          .every((x) => (closed ? x > 0 : x === 0)),
        file + ' tampa em ' + clip.getName(),
      );
      // As poses guardam o comprimento dos segmentos junto com a rotação.
      // Sem a translação o GLB volta à distância da posição de repouso.
      for (const suffix of ['LeftForeArm', 'RightForeArm', 'LeftHand', 'RightHand', 'LeftLeg', 'RightLeg']) {
        const channel = ch.find(
          (c) =>
            c.getTargetPath() === 'translation' &&
            c
              .getTargetNode()
              .getName()
              .endsWith(':' + suffix),
        );
        const name = file + ' ' + clip.getName() + ' ' + suffix;
        assert(channel, name);
        const xyz = channel.getSampler().getOutput().getElement(0, []);
        const length = Math.hypot(...xyz);
        assert(length > 0.09 && length < 0.45, name + ' comprimento ' + length);
      }
    }

    assert(ch.some((c) => c.getTargetPath() === 'weights'));
    if (revision === 'E3' && clip.getName() === 'Video181') conferirQueixo(ch, file);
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
  if (revision === 'E3')
    conferirImpacto(
      scene,
      scene
        .listAnimations()
        .find((a) => a.getName() === 'Video315')
        .listChannels(),
      file,
    );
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
