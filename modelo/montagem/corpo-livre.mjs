import {
  Euler,
  Quaternion,
  Vector3,
  Ray,
  Triangle,
  TubeGeometry,
  CatmullRomCurve3,
  TorusGeometry,
} from 'three';

const transicao = (a, b, x) => {
  const t = Math.min(1, Math.max(0, (x - a) / (b - a)));
  return t * t * (3 - 2 * t);
};
const sino = (x, largura) => Math.exp(-((x / largura) ** 2));

// Corrigir as rotações no referencial do personagem e gravar no espaço
// local de cada junta. O balanço original de cada amostra é preservado.
function repouso(r) {
  const clipe = r.listAnimations().find((a) => a.getName() === 'Parado');
  const ajustes = {
    Foot: [0.003, 0.062, 0],
    Arm: [0.015, 0, 0.229],
    ForeArm: [0.269, 0, 0.044],
    Hand: [-0.128, 0.097, -0.169],
    HandIndex1: [-0.041, 0, 0.059],
    HandMiddle1: [-0.032, 0, 0.082],
    HandRing1: [0.032, 0, 0.076],
    HandPinky1: [0.087, 0, 0.051],
    HandIndex2: [0, 0, 0.106],
    HandMiddle2: [0, 0, 0.191],
    HandRing2: [0, 0, 0.174],
    HandPinky2: [0, 0, 0.151],
    HandThumb1: [-0.188, 0, -0.042],
    HandThumb2: [-0.033, 0, -0.069],
  };
  for (const canal of clipe.listChannels()) {
    if (canal.getTargetPath() !== 'rotation') continue;
    const no = canal.getTargetNode();
    const partes = no.getName().match(/:(Left|Right)(.+)$/);
    const ajuste = partes && ajustes[partes[2]];
    if (!ajuste) continue;
    const lado = partes[1] === 'Left' ? 1 : -1;
    const [x, y, z] = ajuste;
    const pai = new Quaternion().fromArray(no.getParentNode().getWorldRotation());
    const q = new Quaternion().setFromEuler(new Euler(x, lado * y, lado * z));
    q.premultiply(pai.clone().invert()).multiply(pai);
    const sampler = canal.getSampler();
    const dados = sampler.getOutput().clone();
    sampler.setOutput(dados);
    for (let i = 0; i < dados.getCount(); i++) {
      const antes = new Quaternion().fromArray(dados.getElement(i, []));
      dados.setElement(i, antes.premultiply(q).normalize().toArray());
    }
  }
}

export function ajustarCorpo(doc) {
  const r = doc.getRoot();
  repouso(r);
  // Alongamento do antebraço em repouso junto com a cadeia da mão.
  for (const canal of r
    .listAnimations()
    .find((a) => a.getName() === 'Parado')
    .listChannels()) {
    if (canal.getTargetPath() !== 'translation') continue;
    const nome = canal.getTargetNode().getName();
    if (!/(Hand|ForeArm|Arm|UpLeg|Hand(Index|Pinky|Ring|Middle|Thumb)[12])$/.test(nome)) continue;
    const sampler = canal.getSampler();
    const dados = sampler.getOutput().clone();
    sampler.setOutput(dados);
    for (let i = 0; i < dados.getCount(); i++) {
      const t = dados.getElement(i, []);
      if (nome.endsWith('UpLeg')) t[2] += nome.includes('Left') ? 0.029 : -0.029;
      else if (/Hand.+[12]$/.test(nome)) t[1] *= 1.048;
      else t[1] *= nome.endsWith('Hand') ? 1.123 : 1.047;

      dados.setElement(i, t);
    }
  }
  for (const m of r.listMeshes()) {
    const nome = m.getName();
    const p = m.listPrimitives()[0];
    const pos = p.getAttribute('POSITION');
    for (let i = 0; i < pos.getCount(); i++) {
      let [x, y, z] = pos.getElement(i, []);
      const a = Math.abs(x),
        lado = Math.sign(x);
      if (nome === 'camiseta') {
        const manga = transicao(0.162, 0.229, a) * transicao(0.872, 0.954, y);
        const tronco = 1 - manga;
        const fundo = transicao(0.93, 0.64, y);
        const costura = transicao(0.91, 1.012, y) * transicao(1.114, 0.998, y) * manga;
        x *= 1 + 0.194 * tronco * transicao(1.18, 0.88, y) + 0.022 * transicao(0.89, 1.14, y);
        x += lado * 0.005 * costura;
        z += 0.032 * sino(y - 0.8, 0.17) * transicao(0, 0.14, z) * tronco;
        z += 0.01 * costura * Math.sign(z);
        y += fundo * (0.007 - 0.084 * z);
        y -= 0.013 * manga * transicao(1.13, 1.01, y);
        const dobra = transicao(1.056, 0.982, y) * manga;
        y += dobra * (0.912 + 0.241 * (a - 0.24) - y) * 0.91;
        y -= 0.017 * dobra + 0.009 * transicao(0.166, 0.204, a) * sino(y - 0.929, 0.065);
        x += lado * 0.011 * dobra;
        y += 0.002 * dobra * transicao(0.212, 0.277, a);
        z += 0.012 * dobra * Math.tanh(z * 23);
        z += 0.012 * transicao(0, 0.14, z) * sino(y - 0.82, 0.22);
        z -= 0.016 * transicao(0, -0.11, z) * sino(y - 0.913, 0.24);
        const gola = sino(x, 0.103) * sino(z - 0.105, 0.088);
        y +=
          transicao(1.062, 1.2, y) *
          (0.022 * gola - 0.001 * sino(a - 0.18, 0.069) - 0.016 * transicao(0.02, -0.09, z));
      } else if (nome.startsWith('braco')) {
        const mao = transicao(0.718, 0.584, y);
        z += mao * (z - 0.068) * 0.243;
        x += mao * lado * (a - 0.276) * 0.106;
        y -= mao * 0.011;
      } else if (nome === 'calca') {
        x += lado * (a - 0.115) * (0.317 * sino(y - 0.34, 0.21) + 0.026 * sino(y - 0.54, 0.15));
        z -= 0.039 * sino(y - 0.59, 0.154) * transicao(0, -0.114, z);
        y += 0.025 * transicao(0.26, 0.09, y) + 0.015 * transicao(0.25, 0.104, y) * transicao(0.014, 0.08, z);
        y -= 0.047 * sino(y - 0.555, 0.102) * transicao(-0.011, -0.09, z);
      } else if (nome.startsWith('tenis') || nome.startsWith('sola')) {
        const sola = nome.startsWith('sola');
        const ponta = transicao(0.01, 0.19, z);
        y += sola
          ? 0.006 * transicao(0.012, 0.052, y) - 0.002 * ponta
          : 0.003 + 0.019 * ponta * transicao(0.032, 0.086, y);
        x += lado * (a - 0.14) * 0.046;
        z += 0.021 * ponta;
        if (sola) y = Math.max(0.003, y);
        const frente = transicao(-0.03, 0.204, z);
        x -= lado * 0.006 * frente;
        const bico = transicao(0.132, 0.238, z);
        y -= 0.012 * bico;
        if (!sola) y += 0.037 * sino(z - 0.06, 0.069) * transicao(0.052, 0.138, y);
        if (sola) y = Math.max(0.002, y);
      }
      pos.setElement(i, [x, y, z]);
    }
    if (nome === 'camiseta' || nome === 'calca' || nome.startsWith('braco')) {
      // Atenuar dobras curtas sem abrir as costuras UV.
      const grupos = new Map(),
        ids = [];
      for (let i = 0; i < pos.getCount(); i++) {
        const chave = pos
          .getElement(i, [])
          .map((x) => Math.round(x * 100000))
          .join('/');
        if (!grupos.has(chave)) grupos.set(chave, { indices: [], vizinhos: new Set() });
        ids[i] = grupos.get(chave);
        ids[i].indices.push(i);
      }
      const idx = p.getIndices().getArray();
      for (let i = 0; i < idx.length; i += 3)
        for (let j = 0; j < 3; j++) {
          const g = ids[idx[i + j]],
            h = ids[idx[i + ((j + 1) % 3)]];
          g.vizinhos.add(h);
          h.vizinhos.add(g);
        }
      if (nome.startsWith('braco')) {
        // Corrigir pesos isolados nos dedos. Respeitar cortes UV e
        // as quatro influências por vértice do esqueleto glTF.
        const juntas = p.getAttribute('JOINTS_0'),
          pesos = p.getAttribute('WEIGHTS_0');
        for (let pass = 0; pass < 4; pass++) {
          for (const g of grupos.values()) {
            const i = g.indices[0];
            g.j = juntas.getElement(i, []);
            g.w = pesos.getElement(i, []);
          }
          for (const g of grupos.values()) {
            if (pos.getElement(g.indices[0], [])[1] > 0.665) continue;
            const soma = new Map();
            for (const h of g.vizinhos)
              h.j.forEach((j, k) => soma.set(j, (soma.get(j) || 0) + h.w[k] / g.vizinhos.size));
            const alfa = g.j.some((j, k) => g.w[k] > 0.23 && (soma.get(j) || 0) < 0.12) ? 0.95 : 0.53;
            for (const [j, v] of soma) soma.set(j, v * alfa);
            g.j.forEach((j, k) => soma.set(j, (soma.get(j) || 0) + g.w[k] * (1 - alfa)));
            const lista = Array.from(soma)
              .sort((a, b) => b[1] - a[1])
              .slice(0, 4);
            const total = lista.reduce((v, l) => v + l[1], 0);
            while (lista.length < 4) lista.push([0, 0]);
            for (const i of g.indices) {
              juntas.setElement(
                i,
                lista.map((l) => l[0]),
              );
              pesos.setElement(
                i,
                lista.map((l) => l[1] / total),
              );
            }
          }
        }
      }
      const normal = p.getAttribute('NORMAL');
      for (let k = 0; k < 7; k++) {
        for (const g of grupos.values()) {
          g.p = pos.getElement(g.indices[0], []);
          g.n = normal.getElement(g.indices[0], []);
        }
        for (const g of grupos.values()) {
          const [, y] = g.p;
          const peso = nome.startsWith('braco')
            ? 0.31 * transicao(0.66, 0.543, y)
            : nome === 'calca'
              ? 0.69 * sino(y - 0.32, 0.19)
              : 0.35 * transicao(0.74, 0.96, y) + 0.46 * sino(y - 0.925, 0.032);
          const centro = new Vector3(),
            n = new Vector3();
          for (const h of g.vizinhos) {
            centro.add(new Vector3(...h.p));
            n.add(new Vector3(...h.n));
          }
          centro.multiplyScalar(1 / g.vizinhos.size).lerp(new Vector3(...g.p), 1 - peso);
          n.normalize()
            .lerp(new Vector3(...g.n), 1 - peso)
            .normalize();
          for (const i of g.indices) {
            pos.setElement(i, centro.toArray());
            normal.setElement(i, n.toArray());
          }
        }
      }
    }
    if (nome === 'camiseta' || nome.startsWith('tenis')) acabamento(doc, m, p);
    const mat = p.getMaterial();
    if (nome === 'calca') {
      // Realçar o pesponto já presente na textura do jeans.
      const tinta = p.getAttribute('COLOR_0');
      for (let i = 0; i < tinta.getCount(); i++) {
        const [, y, z] = pos.getElement(i, []);
        const realce = transicao(-0.04, -0.115, z) * sino(y - 0.594, 0.106);
        tinta.setElement(
          i,
          tinta.getElement(i, []).map((c, j) => (j === 3 ? c : Math.min(1, c * (1.68 + 2.15 * realce)))),
        );
      }
    }
    if (nome === 'braco_D' || nome === 'braco_E') mat.setBaseColorFactor([0.98, 0.985, 0.985, 1]);
    if (nome.startsWith('tenis')) mat.setBaseColorFactor([0.79, 0.76, 0.74, 1]);
    const fator = { camiseta: 1.58, jeans: 1.81 }[mat.getName()];
    if (fator)
      mat
        .setEmissiveFactor(nome === 'calca' ? [0.006, 0.007, 0.006] : [0.004, 0.004, 0.004])
        .setBaseColorFactor(
          mat
            .getBaseColorFactor()
            .map((c, i) => (i === 3 ? c : Math.min(1, c * fator * (nome === 'calca' && i === 2 ? 0.79 : 1)))),
        );
  }
}

// Acrescentar os detalhes ao mesmo mesh e copiar os pesos da pele vizinha.
// Assim o acabamento acompanha a gola, o peito do pé e a flexão dos dedos.
function acabamento(doc, m, primitive) {
  const vertices = primitive.getAttribute('POSITION');
  const indices = primitive.getIndices().getArray();
  const pontos = Array.from({ length: vertices.getCount() }, (_, i) =>
    new Vector3().fromArray(vertices.getElement(i, [])),
  );
  const faces = [];
  for (let i = 0; i < indices.length; i += 3)
    faces.push(new Triangle(pontos[indices[i]], pontos[indices[i + 1]], pontos[indices[i + 2]]));
  const dados = new Map();
  function projetar(origem, direcao) {
    const raio = new Ray(origem, direcao);
    const hits = [];
    for (const f of faces) {
      const p = raio.intersectTriangle(f.a, f.b, f.c, false, new Vector3());
      if (p) hits.push(p);
    }
    return hits.sort((a, b) => origem.distanceToSquared(a) - origem.distanceToSquared(b))[0];
  }
  function incluir(geo, tom) {
    if (!dados.has(tom)) dados.set(tom, { xyz: [], n: [], idx: [], juntas: [], pesos: [] });
    const { xyz, n, idx, juntas, pesos } = dados.get(tom);
    const base = xyz.length / 3;
    for (const i of geo.index.array) idx.push(base + i);
    const pos = geo.attributes.position;
    const nor = geo.attributes.normal;
    for (let i = 0; i < pos.count; i++) {
      const v = new Vector3().fromBufferAttribute(pos, i);
      xyz.push(...v.toArray());
      n.push(nor.getX(i), nor.getY(i), nor.getZ(i));
      let dist = Infinity,
        perto = 0;
      for (let k = 0; k < pontos.length; k++) {
        const d = pontos[k].distanceToSquared(v);
        if (d < dist) {
          dist = d;
          perto = k;
        }
      }
      juntas.push(...primitive.getAttribute('JOINTS_0').getElement(perto, []));
      pesos.push(...primitive.getAttribute('WEIGHTS_0').getElement(perto, []));
    }
  }
  if (m.getName() === 'camiseta') {
    // Pesponto do ombro e arco da cava projetados sobre a malha vestida.
    for (const lado of [-1, 1]) {
      const ombro = [],
        cava = [];
      for (let i = 0; i <= 22; i++) {
        const x = lado * (0.113 + 0.004 * i);
        const p = projetar(new Vector3(x, 1.43, -0.016), new Vector3(0, -1, 0));
        if (p) ombro.push(p);
      }
      for (let i = -27; i <= 27; i++) {
        const t = i * 0.055;
        const d = new Vector3(0, Math.cos(t), Math.sin(t));
        const p = projetar(
          new Vector3(lado * (0.206 - 0.015 * Math.sin(t) ** 2), 1.018, 0).addScaledVector(d, 0.44),
          d.negate(),
        );
        if (p) cava.push(p);
      }
      for (const curva of [ombro, cava]) {
        if (curva.length < 4) throw Error('Costura da camiseta sem apoio');
        incluir(new TubeGeometry(new CatmullRomCurve3(curva), 56, 0.00166, 7, false), 'costura');
      }
    }
    const curva = [];
    for (let i = 0; i < 80; i++) {
      const t = (i * Math.PI) / 40,
        c = Math.cos(t);
      curva.push(
        new Vector3(
          0.13 * Math.sin(t),
          1.195 - 0.032 * c - 0.005 * c * c + 0.005 * Math.max(0, -c) ** 7,
          0.008 + 0.115 * c - 0.005 * Math.max(0, -c) ** 7,
        ),
      );
    }
    for (let k = 0; k < 7; k++) {
      const path = curva.map(
        (p) => new Vector3(p.x * (1 + k * 0.01), p.y - k * 0.0047, p.z * (1 + 0.005 * k)),
      );
      incluir(
        new TubeGeometry(new CatmullRomCurve3(path, true), 96, 0.006, 8, true),
        k === 4 ? 'costura' : 'gola',
      );
    }
  } else {
    const lado = m.getName().endsWith('E') ? 1 : -1;
    for (let k = 0; k < 4; k++) {
      const linha = [];
      for (let i = -5; i <= 5; i++) {
        const z = 0.061 + k * 0.01 - 0.00162 * i;
        const x = lado * (0.119 + z * 0.366 + i * 0.00754);
        const p = projetar(new Vector3(x, 0.32, z), new Vector3(0, -1, 0));
        if (!p) throw Error('Cadarço sem apoio ' + m.getName() + ' ' + i + ' ' + k);
        p.y += 0.0052;
        if (Math.abs(i) === 5)
          incluir(
            new TorusGeometry(0.00734, 0.00207, 8, 20).rotateX(-0.974).translate(...p.toArray()),
            'ilhós',
          );
        linha.push(p);
      }
      if (linha.length >= 3)
        incluir(new TubeGeometry(new CatmullRomCurve3(linha), 24, 0.00477, 8, false), 'cadarço');
    }
  }
  const cores = {
    gola: [0.029, 0.028, 0.034],
    costura: [0.023, 0.022, 0.026],
    ilhós: [0.68, 0.665, 0.636],
    cadarço: [0.019, 0.018, 0.018],
  };
  for (const [nome, d] of dados) {
    const mat = doc
      .createMaterial(nome)
      .setBaseColorFactor([...cores[nome], 1])
      .setMetallicFactor(nome === 'ilhós' ? 0.41 : 0)
      .setRoughnessFactor(0.75);
    const acc = (tipo, lista) =>
      doc.createAccessor().setBuffer(vertices.getBuffer()).setType(tipo).setArray(lista);
    m.addPrimitive(
      doc
        .createPrimitive()
        .setMaterial(mat)
        .setIndices(acc('SCALAR', new Uint16Array(d.idx)))
        .setAttribute('POSITION', acc('VEC3', new Float32Array(d.xyz)))
        .setAttribute('NORMAL', acc('VEC3', new Float32Array(d.n)))
        .setAttribute('JOINTS_0', acc('VEC4', new Uint16Array(d.juntas)))
        .setAttribute('WEIGHTS_0', acc('VEC4', new Float32Array(d.pesos))),
    );
  }
}
