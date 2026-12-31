import { BufferGeometry, Float32BufferAttribute } from 'three';
// Duas arcadas arredondadas com limite incisal contínuo, sem faces internas entre incisivos.
export function arcada(doc, mesh, p) {
  const sup = mesh.getName() === 'dentes_sup';
  const vertices = [],
    index = [],
    colors = [],
    weights = [],
    joints = [],
    jaw = [],
    funnel = [],
    uv = [];
  const N = 152;
  const section = [
    [0.003, 0.008],
    [0, 0.005],
    [0.028, 0.002],
    [0.09, 0.0004],
    [0.21, 0],
    [0.63, 0],
    [0.88, 0.0006],
    [0.97, 0.003],
    [1, 0.008],
    [1, 0.016],
    [0.96, 0.024],
    [0.07, 0.022],
    [0.03, 0.016],
  ];
  const count = section.length;
  const bone = p.getAttribute('JOINTS_0').getElement(0, []);
  for (let i = 0; i <= N; i++) {
    const u = (i / N) * 2 - 1,
      x = (sup ? 0.102 : 0.094) * Math.sin(u * 1.27),
      a = Math.abs(x);
    const incisal = (sup ? 1.394 : 1.405) + (sup ? 1.29 : 1.05) * x * x;
    const z0 = (sup ? 0.29 : 0.287) - 4.26 * x * x - 197 * x ** 4;
    const sep = Math.exp(-((Math.sin(u * 4 * Math.PI) / 0.215) ** 2));
    for (const [j, [h, d]] of section.entries()) {
      const y = incisal + (sup ? 1 : -1) * (h * (sup ? 0.06 : 0.043) + sep * 0.00061);
      const z = z0 - d - sep * 0.00058 - h * h * 0.008;
      vertices.push(x, y, z);
      const brightness =
        (sup ? 1 : 0.81) * (1 - 0.17 * sep - 0.15 * h - 0.16 * u * u - 0.678 * Math.exp(-h * 9));
      colors.push(brightness, brightness, brightness);
      joints.push(...bone);
      weights.push(1, 0, 0, 0);
      uv.push(i / N, h);
      jaw.push(0, sup ? -0.0118 : -0.064, sup ? 0 : -0.026);
      funnel.push(-x * 0.49, sup ? 0.014 : -0.031, -0.019);
      if (i < N) {
        const k = i * count + j,
          b = i * count + ((j + 1) % count);
        if (sup) index.push(k, k + count, b, b, k + count, b + count);
        else index.push(k, b, k + count, b, b + count, k + count);
      }
    }
  }
  const geo = new BufferGeometry();
  geo.setAttribute('position', new Float32BufferAttribute(vertices, 3));
  geo.setIndex(index);
  geo.computeVertexNormals();
  function attr(type, values) {
    return doc.createAccessor().setBuffer(doc.getRoot().listBuffers()[0]).setType(type).setArray(values);
  }
  p.setIndices(attr('SCALAR', Uint16Array.from(index)));
  for (const [sem, values] of Object.entries({
    POSITION: vertices,
    NORMAL: geo.attributes.normal.array,
    TEXCOORD_0: uv,
    COLOR_0: colors,
    JOINTS_0: joints,
    WEIGHTS_0: weights,
  })) {
    p.setAttribute(
      sem,
      attr(
        sem === 'TEXCOORD_0' ? 'VEC2' : sem.endsWith('_0') && sem !== 'COLOR_0' ? 'VEC4' : 'VEC3',
        sem === 'JOINTS_0' ? Uint16Array.from(values) : Float32Array.from(values),
      ),
    );
  }
  for (const [i, t] of p.listTargets().entries()) {
    t.setAttribute(
      'POSITION',
      attr('VEC3', new Float32Array(mesh.getExtras().targetNames[i] === 'jawOpen' ? jaw : funnel)),
    );
    if (t.getAttribute('NORMAL')) t.setAttribute('NORMAL', attr('VEC3', new Float32Array(vertices.length)));
  }
  geo.dispose();
}
