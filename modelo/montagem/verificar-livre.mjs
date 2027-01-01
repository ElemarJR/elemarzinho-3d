import assert from 'node:assert/strict';
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { fileURLToPath } from 'node:url';
const pasta = fileURLToPath(new URL('../fight/livre/', import.meta.url));
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS);
const doc = await io.read(pasta + 'Elemarzinho-Fight.glb');
const r = doc.getRoot();
assert.equal(r.listScenes()[0].getExtras().revisao, 'Zero');
const nos = r.listNodes();
const achar = (nome) => nos.find((n) => n.getName() === nome);
const h = achar('CabecaZero');
assert.equal(h.getParentNode().getName(), 'mixamorig:Head');
for (const nome of ['Rosto', 'Orelha1', 'Orelha-1', 'Aro1', 'Aro-1', 'Ponte', 'Pupila1', 'Pupila-1']) {
  assert.equal(achar(nome)?.getParentNode(), h, nome);
}
assert.equal(
  nos.filter((n) =>
    n
      .getMesh()
      ?.listPrimitives()
      .some((p) => p.getMaterial().getName() === 'Castanho'),
  ).length,
  2,
);
assert.ok(!nos.some((n) => /^(cabeca|olho|palpebra|oculos_)/.test(n.getName())));
assert.equal(r.listAnimations().length, 22);
for (const a of r.listAnimations()) {
  const canais = a.listChannels();
  for (const n of h.listChildren()) {
    const nomes = n.getMesh()?.getExtras()?.targetNames;
    if (!nomes) continue;
    const c = canais.find((c) => c.getTargetPath() === 'weights' && c.getTargetNode() === n);
    assert.ok(c, a.getName() + ' ' + n.getName());
    const s = c.getSampler();
    assert.equal(s.getInput().getCount() * nomes.length, s.getOutput().getCount());
    assert.ok(
      s
        .getOutput()
        .getArray()
        .every((v) => v >= 0 && v <= 1),
    );
  }
}
console.log('Fight Zero · cabeça, olhos, armação e 22 movimentos verificados');
