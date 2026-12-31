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
      x = (sup ? 0.119 : 0.117) * Math.sin(u * 1.27),
      a = Math.abs(x);
    const incisal = (sup ? 1.394 : 1.405) + (sup ? 2.29 : 2.19) * x * x;
    const z0 = (sup ? 0.29 : 0.287) - 4.26 * x * x - 134 * x ** 4;
    const passo = u * (sup ? 4 : 4.65) + 0.038 * Math.sin(9 * u) + 0.024 * Math.sin(19 * u);
    const sep = Math.exp(-((Math.sin(passo * Math.PI) / 0.228) ** 2));
    for (const [j, [h, d]] of section.entries()) {
      const y =
        incisal +
        (sup ? 1 : -1) *
          (h * (sup ? 0.061 : 0.056) +
            sep * 0.00191 +
            0.002 * Math.sin(8.5 * u + 0.6) +
            0.0009 * Math.sin(17 * u + 1.02));
      const z = z0 - d - sep * 0.00056 - h * h * 0.008;
      vertices.push(x, y, z);
      const brightness =
        (sup ? 1 : 0.939) *
        (1 - 0.127 * sep - 0.027 * Math.cos(17 * u) - 0.215 * h - 0.523 * u * u - 0.628 * Math.exp(-h * 9));
      colors.push(brightness, brightness, brightness);
      joints.push(...bone);
      weights.push(1, 0, 0, 0);
      uv.push(i / N, h);
      jaw.push(0, sup ? -0.0118 : -0.064, sup ? 0 : -0.021);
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
