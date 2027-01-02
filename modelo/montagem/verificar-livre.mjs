import assert from 'node:assert/strict';
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { fileURLToPath } from 'node:url';
const pasta = fileURLToPath(new URL('../fight/livre/', import.meta.url));
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS);
const doc = await io.read(pasta + 'Elemarzinho-Fight.glb');
const r = doc.getRoot();
assert.equal(r.listScenes()[0].getExtras().revisao, 'F300');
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
console.log('Fight F300 · cabeça, olhos, armação e 22 movimentos verificados');
const detalhes = {
  camiseta: [],
  tenis_E: ['cadarço', 'ilhós'],
  tenis_D: ['cadarço', 'ilhós'],
  braco_E: [],
  braco_D: [],
};
for (const [nome, materiais] of Object.entries(detalhes)) {
  const no = nos.find((n) => n.getMesh()?.getName() === nome);
  assert.ok(no?.getSkin(), nome);
  const numeroJuntas = no.getSkin().listJoints().length;
  const partes = no.getMesh().listPrimitives();
  for (const mat of materiais)
    assert.ok(
      partes.some((p) => p.getMaterial().getName() === mat),
      nome + ' ' + mat,
    );
  for (const p of partes) {
    const pos = p.getAttribute('POSITION'),
      juntas = p.getAttribute('JOINTS_0'),
      pesos = p.getAttribute('WEIGHTS_0');
    assert.ok(pos.getCount() > 0 && pos.getArray().every(Number.isFinite), nome);
    assert.ok(
      p
        .getIndices()
        .getArray()
        .every((i) => i < pos.getCount()),
      nome,
    );
    assert.equal(juntas.getCount(), pos.getCount());
    assert.equal(pesos.getCount(), pos.getCount());
    assert.ok(
      juntas.getArray().every((j) => j < numeroJuntas),
      nome,
    );
    for (let i = 0; i < pesos.getCount(); i++) {
      const w = pesos.getElement(i, []);
      assert.ok(
        w.every((v) => v >= 0 && v <= 1) && Math.abs(w.reduce((a, b) => a + b, 0) - 1) < 0.0001,
        nome + ' ' + i,
      );
    }
  }
}
// Conferir os canais dos dois lados em cada amostra, inclusive nos golpes.
const livres = new Set(['Parado', 'Acenar', 'Andar', 'Falar']);
const pegada = new Map();
for (const clipe of r.listAnimations()) {
  const dedos = new Set();
  const salto = ['Saltar', 'Voadora'].includes(clipe.getName());
  const curvas = new Map();
  for (const canal of clipe.listChannels()) {
    const nome = canal.getTargetNode().getName();
    const saida = canal.getSampler().getOutput();
    assert.ok(saida.getArray().every(Number.isFinite), clipe.getName() + ' ' + nome);
    if (canal.getTargetPath() !== 'rotation') continue;
    const dedo = /:(Left|Right)Hand(Thumb|Index|Middle|Ring|Pinky)[123]$/.test(nome);
    if (dedo) dedos.add(nome);
    if (salto && /:LeftHand(Ring|Pinky)[123]$/.test(nome)) {
      const tempo = canal.getSampler().getInput().getArray();
      const id = nome.split('LeftHand')[1];
      assert.equal(tempo.length, saida.getCount());
      assert.ok(tempo.length > 2 && tempo[0] === 0);
      assert.deepEqual(saida.getElement(0, []), saida.getElement(tempo.length - 1, []), nome);
      // Ângulo da junta no ponto de maior abertura da mão.
      const i = tempo.findIndex((t) => t >= 0.38 * tempo.at(-1));
      const graus = (j) => (360 / Math.PI) * Math.acos(Math.abs(saida.getElement(j, [])[3]));
      assert.ok(graus(i) < graus(0), clipe.getName() + ' ' + id);
      curvas.set(id, graus(i));
    }
    for (let i = 0; i < saida.getCount(); i++) {
      const q = saida.getElement(i, []);
      assert.ok(Math.abs(Math.hypot(...q) - 1) < 0.0001, nome);
      if (livres.has(clipe.getName()) || !dedo) continue;
      // A mão direita acompanha o mesmo marcador rígido em todos os golpes.
      if (nome.includes('RightHand')) {
        if (!pegada.has(nome)) pegada.set(nome, q);
        assert.deepEqual(q, pegada.get(nome), clipe.getName() + ' ' + nome);
      }
      if (nome.endsWith('LeftHandPinky3')) {
        const flexao = 2 * Math.acos(Math.min(1, Math.abs(q[3])));
        assert.ok(flexao < Math.PI / 6, 'Flexão excessiva do mínimo em ' + clipe.getName());
      }
    }
  }
  assert.equal(dedos.size, 30, clipe.getName());
  if (salto) {
    assert.equal(curvas.size, 6);
    assert.ok(curvas.get('Pinky3') < 12, clipe.getName());
    assert.ok(curvas.get('Pinky2') > 30 && curvas.get('Pinky2') < curvas.get('Ring2'), clipe.getName());
  }
}
assert.equal(pegada.size, 15);
console.log('Fight livre · rotação em repouso, articulação das mãos, gola e calçados verificados');

// A versão que a página carrega tem de ser o mesmo personagem.
const { MeshoptDecoder } = await import('meshoptimizer');
await MeshoptDecoder.ready;
const web = (
  await new NodeIO()
    .registerExtensions(ALL_EXTENSIONS)
    .registerDependencies({ 'meshopt.decoder': MeshoptDecoder })
    .read(pasta + 'Elemarzinho-Fight-web.glb')
).getRoot();
const resumo = (q) => ({
  extras: q.listScenes()[0].getExtras(),
  nos: q.listNodes().map((n) => n.getName()).sort(),
  ossos: q.listSkins()[0].listJoints().map((n) => n.getName()),
  movimentos: q.listAnimations().map((a) => [a.getName(), a.listChannels().length]),
  triangulos: q.listMeshes().flatMap((m) => m.listPrimitives()).reduce((t, p) => t + p.getIndices().getCount() / 3, 0),
  expressoes: q.listMeshes().map((m) => [m.getName(), m.getExtras().targetNames]),
});
assert.deepEqual(resumo(web), resumo(r));
assert.equal(resumo(r).ossos.length, 54);
console.log('Versão da página · mesmas peças, 54 ossos, expressões, movimentos e triângulos');
