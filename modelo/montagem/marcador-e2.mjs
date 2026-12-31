// Torno em torno do eixo +Y. Centro da empunhadura no zero, tampa no positivo.
import { LatheGeometry, Vector2 } from 'three';
export function marcador(doc, hand) {
  const mesh = doc.createMesh('Marcador E2');
  const make = (type, a) =>
    doc.createAccessor().setType(type).setBuffer(doc.getRoot().listBuffers()[0]).setArray(a);
  function part(n, cor, metal, section) {
    const g = new LatheGeometry(
      section.map(([y, r]) => new Vector2(r, y)),
      40,
    );
    const m = doc
      .createMaterial(n)
      .setBaseColorFactor([...cor, 1])
      .setRoughnessFactor(0.31)
      .setMetallicFactor(metal);
    const p = doc.createPrimitive().setMaterial(m).setIndices(make('SCALAR', g.index.array));
    for (const [a, k] of [
      ['position', 'POSITION'],
      ['normal', 'NORMAL'],
    ])
      p.setAttribute(k, make('VEC3', g.attributes[a].array));
    mesh.addPrimitive(p);
  }
  part('Grafite', [0.014, 0.013, 0.023], 0.14, [
    [-0.135, 0],
    [-0.135, 0.034],
    [-0.128, 0.037],
    [0.115, 0.037],
    [0.12, 0.033],
    [0.12, 0],
  ]);
  part('Ouro', [1, 0.325, 0.012], 0.38, [
    [-0.208, 0.012],
    [-0.191, 0.023],
    [-0.182, 0.023],
    [-0.177, 0.031],
    [-0.15, 0.038],
    [-0.147, 0.036],
    [-0.144, 0.038],
    [-0.128, 0.038],
    [-0.126, 0.037],
  ]);
  part('Tampa', [0.99, 0.344, 0.015], 0.29, [
    [0.071, 0.037],
    [0.074, 0.04],
    [0.186, 0.04],
    [0.194, 0.036],
    [0.195, 0],
  ]);
  part('Anéis', [1, 0.639, 0.173], 0.38, [
    [-0.126, 0.037],
    [-0.123, 0.0385],
    [-0.12, 0.037],
    [-0.12, 0],
    [0.063, 0],
    [0.063, 0.037],
    [0.066, 0.0385],
    [0.07, 0.037],
  ]);
  part('Ponta', [0.04, 0.019, 0.009], 0.05, [
    [-0.242, 0],
    [-0.241, 0.008],
    [-0.212, 0.015],
    [-0.204, 0.015],
  ]);
  const o = doc
    .createNode('CanetaE2')
    .setMesh(mesh)
    .setTranslation([-0.028766, 0.083456, 0.013072])
    .setRotation([0.799, -0.23, 0.18, 0.527].map((x) => x / Math.hypot(0.799, 0.23, 0.18, 0.527)))
    .setScale([0, 0, 0]);
  hand.addChild(o);
  return o;
}
