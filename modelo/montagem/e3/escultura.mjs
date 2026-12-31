import { arcada } from './arcadas.mjs';
import { sobrancelhas } from './pele.mjs';
// Espaço de repouso do Fight E1, em metros. Eixo Y para cima, rosto para +Z.
import sharp from 'sharp';
// Esclera, íris e luz de recorte em duas metades da parametrização esférica.
async function iris(m) {
  const w = 1024,
    h = 512,
    data = Buffer.alloc(w * h * 3);
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      const u = ((x % 512) - 256) / 31,
        v = (y - 256) / 27,
        r = Math.hypot(u, v);
      const risca = 0.04 * Math.sin(47 * Math.atan2(v, u) + Math.sin(20 * r));
      const lume =
        1 -
        S(0.1, 0.16, Math.hypot(u + 0.17, v + 0.27)) +
        0.57 * (1 - S(0.05, 0.085, Math.hypot(u - 0.31, v - 0.26)));
      const limbo = 1 - S(0.8, 1, r),
        pupila = S(0.48, 0.59, r);
      const cor = [81, 106, 115].map((n, i) => {
        const t = (n + risca * 255 + 20 * v) * pupila * limbo + 14;
        const branco =
          [235, 224, 217][i] - Math.min(135, Math.max(0, (-v - 0.63) * 40) + Math.max(0, r - 1.22) * 31);
        return Math.min(255, Math.max(0, t + (branco - t) * S(0.98, 1.075, r) + 255 * lume));
      });
      data.set(cor, (w * y + x) * 3);
    }
  m.getBaseColorTexture()
    .setImage(
      await sharp(data, { raw: { width: w, height: h, channels: 3 } })
        .png()
        .toBuffer(),
    )
    .setMimeType('image/png');
}
import { Matrix3, Vector3 } from 'three';
const G = (x, w) => Math.exp(-((x / w) ** 2));
function S(a, b, x) {
  const t = Math.min(1, Math.max(0, (x - a) / (b - a)));
  return t * t * (3 - 2 * t);
}
const head = /^(cabeca|oculos|olho|palpebra|dentes|lingua)/;
export function forma(n, [x, y, z]) {
  const a = Math.abs(x),
    s = Math.sign(x);
  if (!head.test(n)) {
    if (n === 'camiseta')
      return [
        x * (0.966 + 0.053 * G(y - 0.731, 0.092) + 0.067 * S(0.15, 0.269, a) + 0.058 * G(y - 1.096, 0.099)),
        y - 0.052 * S(0.901, 0.683, y) - 0.038 * S(0.179, 0.24, a) * G(y - 0.987, 0.09),
        z * (1.11 + 0.047 * G(y - 0.722, 0.095) + 0.078 * G(y - 1.055, 0.133)),
      ];
    if (n === 'calca')
      return [
        x * (1.105 - 0.122 * S(0.4, 0.69, y) - 0.198 * S(0.633, 0.748, y)),
        y + 0.047 * G(x, 0.093) * G(y - 0.49, 0.09),
        z * (1.012 - 0.182 * S(0.636, 0.748, y)),
      ];
    if (/^braco/.test(n)) {
      // Recolhe o braço sob a manga sem mudar o volume do cotovelo e da mão.
      const manga = S(0.916, 1.007, y);
      const cx = s * 0.234;
      const X = x + s * 0.001 * S(0.63, 0.89, y) + (0.076 - 0.081 * S(0.7, 0.95, y)) * (x - s * 0.244);
      return [
        cx + (X - cx) * (1 - 0.465 * manga),
        y,
        z * (1.092 - 0.03 * S(0.7, 0.91, y)) * (1 - 0.428 * manga),
      ];
    }
    if (/tenis|sola/.test(n)) return [x + 0.111 * (x - s * 0.147), y, z * 1.021];
    return [x, y, z];
  }
  // Máscara de gola, transição contínua até o maxilar.
  const t = Math.max(S(1.23, 1.395, y), S(0.099, 0.27, z) * S(1.216, 1.25, y));
  const f = S(0.06, 0.171, z);
  const olho = G(a - 0.103, 0.066) * G(y - 1.589, 0.053) * f;
  const sulco = G(y - 1.396, 0.068) * S(0.08, 0.19, z) * G(a, 0.158);
  const nariz = G(y - 1.493, 0.048) * G(a, 0.064) * S(0.246, 0.323, z);
  const maca = G(y - 1.444, 0.084) * G(a - 0.147, 0.067) * f;
  const queixo = G(y - 1.301, 0.095) * S(0.111, 0.234, z);
  let X = x * (1.114 - 0.208 * queixo - 0.053 * maca - 0.122 * G(y - 1.347, 0.061) * S(0.125, 0.19, a));
  let Y = 1.178 + 1.192 * (y - 1.253);
  let Z = z * 1.205;
  if (n.startsWith('oculos')) {
    X = x * 1.132;
    if (n === 'oculos_hastes') Y += 0.55 * (1.622 - y);
    Y += 0.012 + 0.016 * S(0.04, 0.222, a) - 0.022 - 0.026 * S(1.626, 1.662, y) + 0.015 * S(1.558, 1.497, y);
    Z += 0.01;
  } else {
    X -= s * 0.012 * G(y - 1.379, 0.06) * S(0.116, 0.19, a) * S(-0.07, 0.108, z);
    X += x * 0.432 * sulco + s * (a - 0.103) * 0.42 * olho + x * 0.07 * nariz;
    Y += -0.024 * G(y - 1.596, 0.09) * f + 0.716 * (y - 1.589) * olho - 0.01 * nariz;
    Z += -0.022 * queixo + 0.013 * maca - 0.017 * nariz - 0.017 * G(y - 1.42, 0.07) * S(0.27, 0.32, z);
    Z -= 0.024 * S(1.35, 1.246, y) * S(0.156, 0.307, z);
    Y += 0.004 * G(y - 1.29, 0.052) * S(0.145, 0.24, z) * G(a, 0.076);
    if (n.startsWith('olho')) Y += 0.002;
    if (n === 'cabeca') Y -= 0.004 * G(y - 1.56, 0.025) * G(a - 0.1, 0.057) * f;
    if (n.startsWith('dentes')) {
      Z -= 0.015 + 0.011 * S(0.065, 0.11, a);
      if (n === 'dentes_sup') {
        Y += 0.024 * S(1.405, 1.431, y);
        Z -= 0.008 * S(1.407, 1.43, y);
      }
      if (n === 'dentes_inf') Y -= 0.004 * S(1.4, 1.378, y);
      if (n === 'dentes_sup') Y += 0.012 * S(1.417, 1.439, y) * G(a - 0.062, 0.035);
      X *= 0.97;
    }
    Y -= 0.001 * G(y - 1.405, 0.061) * f;
    if (n === 'dentes_sup') Y -= 0.001;
    if (n === 'dentes_inf') Y -= 0.008;
  }
  // Arredonda a transição do queixo para o pescoço
  const jaw = S(1.385, 1.279, y) * S(0.07, 0.196, z);
  Y += 0.012 * G(y - 1.319, 0.045) * S(0.057, 0.142, a) * S(0.089, 0.171, z);
  Y += jaw * (0.014 + 0.009 * G(z - 0.29, 0.063));
  Z -= 0.013 * jaw * G(y - 1.328, 0.055);
  X *= 0.889 + 0.018 * S(1.63, 1.78, y) - 0.058 * S(0.178, 0.248, a);
  Y = 1.29 + 0.854 * (Y - 1.29);
  Z *= 0.926;
  return [x + t * (X - x), y + t * (Y - y), z + t * (Z - z)];
}
function mapNormal(n, v, normal) {
  if (n.startsWith('dentes') && normal[2] > 0.1)
    return new Vector3(6 * v[0], 0, 1)
      .lerp(new Vector3(...normal), 0.33)
      .normalize()
      .toArray();
  const m = new Matrix3();
  for (let j = 0; j < 3; j++) {
    const p = v.slice(),
      q = v.slice();
    p[j] += 0.00005;
    q[j] -= 0.00005;
    const u = forma(n, p),
      w = forma(n, q);
    for (let k = 0; k < 3; k++) m.elements[3 * j + k] = (u[k] - w[k]) * 1e4;
  }
  return new Vector3(...normal).applyMatrix3(m.invert().transpose()).normalize().toArray();
}
function add(v, d, f = 1) {
  return v.map((x, j) => x + f * d[j]);
}
const gain = {
  mouthSmile: 1.54,
  mouthUpperUp: 1.38,
  mouthLowerDown: 1.13,
  browDown: 1.18,
  eyeSquint: 0.92,
  jawOpen: 0.83,
};
function delta(v, d, name, n) {
  const [x, y, z] = v,
    a = Math.abs(x),
    k = name.replace(/(Left|Right)$/, '');
  const q = d.map((h) => h * (gain[k] ?? 1));
  if (k === 'mouthSmile') {
    q[0] +=
      Math.sign(x) *
      0.022 *
      G(a - 0.114, 0.079) *
      G(y - 1.398, 0.048) *
      S(0.106, 0.189, z) *
      S(-0.02, 0.05, name.endsWith('Left') ? x : -x);
    q[1] +=
      0.034 *
      S(0.016, 0.124, a) *
      G(y - 1.4, 0.052) *
      S(0.157, 0.237, z) *
      S(-0.02, 0.035, name.endsWith('Left') ? x : -x);
  }
  const side = S(-0.02, 0.034, name.endsWith('Left') ? x : -x);
  if (k === 'browDown') {
    q[1] += (-0.018 - 0.038 * G(a - 0.064, 0.066)) * G(y - 1.682, 0.041) * S(0.127, 0.2, z) * side;
  }
  if (k === 'browOuterUp') q[1] += 0.007 * G(a - 0.117, 0.055) * G(y - 1.687, 0.052) * S(0.13, 0.2, z) * side;
  if (k === 'mouthFrown' && n === 'cabeca') {
    q[1] += 0.005 * G(a, 0.022) * G(y - 1.418, 0.038) * S(0.21, 0.254, z);
    q[2] -= 0.016 * G(y - 1.418, 0.033) * G(a, 0.088) * side * S(0.13, 0.222, z);
    q[0] += Math.sign(x) * 0.021 * G(a - 0.09, 0.048) * G(y - 1.403, 0.044) * side * S(0.151, 0.22, z);
    q[1] +=
      0.029 *
      Math.tanh((y - 1.397) / 0.009) *
      G(a - 0.074, 0.062) *
      G(y - 1.401, 0.044) *
      side *
      S(0.15, 0.215, z);
    q[1] += 0.024 * G(y - 1.402, 0.038) * G(a - 0.093, 0.06) * side * S(0.16, 0.21, z);
  }
  if (k === 'mouthFrown') {
    q[0] += Math.sign(x) * 0.003 * G(a - 0.099, 0.073) * G(y - 1.404, 0.049) * S(0.13, 0.26, z) * side;
  }
  if (k === 'mouthFunnel' && n === 'cabeca') {
    q[1] -= 0.058 * G(a, 0.052) * G(y - 1.405, 0.05) * S(0.16, 0.234, z);
    q[0] -= Math.sign(x) * 0.026 * G(a - 0.095, 0.09) * G(y - 1.4, 0.063) * S(0.13, 0.23, z);
    q[2] += 0.037 * G(a - 0.105, 0.035) * G(y - 1.398, 0.048) * S(0.15, 0.21, z);
    q[1] -= 0.095 * G(a - 0.083, 0.039) * G(y - 1.402, 0.038) * S(0.13, 0.23, z);
  }
  if (k === 'mouthFunnel' && n.startsWith('dentes')) {
    q[2] -= 0.084;
    q[1] += n === 'dentes_sup' ? 0.082 : -0.165;
  }
  return q;
}
export async function remodelar(doc) {
  const root = doc.getRoot(),
    seen = new Set();
  for (const m of root.listMeshes()) {
    const n = m.getName();
    for (const p of m.listPrimitives()) {
      if (n.startsWith('dentes')) arcada(doc, m, p);
      if (n === 'cabeca') await sobrancelhas(p);
      const pos = p.getAttribute('POSITION'),
        norm = p.getAttribute('NORMAL');
      if (seen.has(pos)) continue;
      seen.add(pos);
      const tint = [];
      const targets = p
        .listTargets()
        .map((b, j) => [b.getAttribute('POSITION'), b.getAttribute('NORMAL'), m.getExtras().targetNames[j]]);
      for (let i = 0; i < pos.getCount(); i++) {
        const v = pos.getElement(i, []),
          old = norm.getElement(i, []),
          out = forma(n, v),
          nn = mapNormal(n, v, old);
        for (const [dp, dn, name] of targets) {
          const d = dp.getElement(i, []),
            dn0 = dn?.getElement(i, []);
          const next = add(v, delta(v, d, name, n));
          dp.setElement(i, add(forma(n, next), out, -1));
          if (dn && dn0.some((x) => x !== 0)) dn.setElement(i, add(mapNormal(n, next, add(old, dn0)), nn, -1));
        }
        if (n === 'cabeca') {
          const [x, y, z] = v,
            a = Math.abs(x),
            f = S(0.12, 0.221, z);
          const shade =
            0.35 * G(y - 1.51, 0.048) * f +
            0.72 * G(y - 1.244, 0.089) * S(0.245, 0.11, z) +
            0.32 * G(y - 1.636, 0.036) * f +
            0.23 * G(y - 1.44, 0.068) * G(a - 0.133, 0.06) * f;

          tint.push(1 - shade * 0.69, 1 - shade, 1 - shade * 0.95);
        }
        if (n === 'camiseta' || n === 'calca' || n.startsWith('braco')) {
          const [x, y, z] = v,
            a = Math.abs(x);
          const shade =
            n === 'camiseta'
              ? 0.77 * G(y - 1.225, 0.141) * G(a, 0.169) * S(-0.13, 0.04, z) + 0.19 * G(y - 0.71, 0.045)
              : n === 'calca'
                ? 0.4 * G(y - 0.672, 0.12)
                : 0.53 * G(y - 1.012, 0.073);
          tint.push(1 - shade, 1 - shade, 1 - shade);
        }
        pos.setElement(i, out);
        norm.setElement(i, nn);
      }
      if (tint.length)
        p.setAttribute(
          'COLOR_0',
          doc
            .createAccessor()
            .setBuffer(root.listBuffers()[0])
            .setType('VEC3')
            .setArray(Float32Array.from(tint)),
        );
    }
  }
  for (const m of root.listMaterials()) {
    if (m.getName() === 'olho') await iris(m);
    if (m.getName() === 'pele_cabeca' || m.getName() === 'pele_bracos') {
      m.setBaseColorFactor([1, 0.915, 0.887, 1]).setNormalScale(0.095).setRoughnessFactor(1);
    }
    if (m.getName() === 'camiseta' || m.getName() === 'jeans') m.setNormalScale(0.13);
    if (m.getName() === 'jeans') m.setBaseColorFactor([0.48, 0.49, 0.66, 1]);
    if (m.getName() === 'dentes')
      m.setBaseColorTexture(null)
        .setBaseColorFactor([0.6, 0.548, 0.486, 1])
        .setNormalScale(0.05)
        .setRoughnessFactor(0.68);
    if (m.getName() === 'camiseta') m.setBaseColorFactor([0.46, 0.43, 0.51, 1]);
  }
}
