import sharp from 'sharp';
// Rasterização no UV original. O desenho acompanha os morph targets e a pele em qualquer vista.
function smooth(a, b, x) {
  const t = Math.max(0, Math.min(1, (x - a) / (b - a)));
  return t * t * (3 - 2 * t);
}
const G = (x, w) => Math.exp(-((x / w) ** 2));
function tinta(x, y, z, base) {
  const a = Math.abs(x),
    f = smooth(0.1, 0.175, z) * smooth(0.22, 0.18, a);
  if (y < 1.5) {
    // Faz a transição do lábio para a pele sem clarear a fenda da boca.
    const w = G(y - 1.417, 0.021) * smooth(0.215, 0.278, z) * smooth(0.12, 0.057, a) * smooth(1.394, 1.409, y);
    return base.map((v, i) => v + ([235, 142, 113][i] - v) * w * 0.58);
  }
  if (y > 1.721) {
    const v = y - 0.018 * G(a - 0.117, 0.064);
    const mask = smooth(0.192, 0.088, a) * smooth(0.118, 0.22, z);
    const sulcos = G(v - 1.731, 0.0046) + 0.69 * G(v - 1.755, 0.004);
    const luz = G(v - 1.723, 0.006) + 0.67 * G(v - 1.748, 0.005);
    return base.map((n, i) => Math.max(0, Math.min(255, n + mask * (luz * 6 - sulcos * [17, 21, 16][i]))));
  }
  const arco = 1.676 - 0.024 * ((a - 0.103) / 0.079) ** 2 - 0.011 * smooth(0.115, 0.218, a);
  const hair =
    G(y - arco, 0.0105 + 0.005 * G(a - 0.079, 0.04) - 0.005 * smooth(0.126, 0.2, a)) *
    smooth(0.036, 0.062, a) *
    smooth(0.2, 0.155, a);
  const fio =
    0.83 + 0.094 * Math.sin(y * 1830 + Math.sin(35 * x) * 4 + x * 211) + 0.065 * Math.cos(y * 2987 + 54 * x);
  const strip = smooth(1.608, 1.642, y) * smooth(1.718, 1.685, y) * f;
  const sombra = G(y - 1.639, 0.042) * G(a - 0.105, 0.069);
  const lum = 0.77 + 0.23 * smooth(1.6, 1.684, y);
  const grain = (base[1] - 120) * 0.075;
  const mark = 0.23 * G(y - arco, 0.019) * smooth(0.02, 0.079, a) * smooth(0.2, 0.145, a);
  return base.map((v, i) => {
    const pele = ([244, 161, 126][i] + grain) * lum - [17, 27, 22][i] * sombra;
    const tinta = [54, 25, 14][i];
    const op = Math.min(1, mark + hair * fio);
    return v * (1 - strip) + strip * (pele + (tinta - pele) * op);
  });
}
export async function sobrancelhas(p) {
  const tex = p.getMaterial().getBaseColorTexture(),
    pos = p.getAttribute('POSITION'),
    uv = p.getAttribute('TEXCOORD_0'),
    idx = p.getIndices().getArray();
  const {
    data,
    info: { width: w, height: h },
  } = await sharp(tex.getImage()).removeAlpha().raw().toBuffer({ resolveWithObject: true });
  const input = Buffer.from(data);
  for (let j = 0; j < idx.length; j += 3) {
    const ids = [idx[j], idx[j + 1], idx[j + 2]],
      pts = ids.map((i) => pos.getElement(i, []));
    if (pts.every((t) => t[1] < 1.36 || t[1] > 1.801 || t[2] < 0.09 || (t[1] < 1.6 && t[1] > 1.448))) continue;
    const [a, b, c] = ids.map((i) => uv.getElement(i, []).map((x, k) => x * (k ? h : w) - 0.5));
    const u = b[0] - a[0],
      v = b[1] - a[1],
      r = c[0] - a[0],
      s = c[1] - a[1],
      det = u * s - v * r;
    if (Math.abs(det) < 1e-8) continue;
    for (
      let y = Math.max(0, Math.ceil(Math.min(a[1], b[1], c[1])));
      y <= Math.min(h - 1, a[1] > b[1] ? Math.max(a[1], c[1]) : Math.max(b[1], c[1]));
      y++
    ) {
      for (
        let x = Math.max(0, Math.ceil(Math.min(a[0], b[0], c[0])));
        x <= Math.min(w - 1, Math.max(a[0], b[0], c[0]));
        x++
      ) {
        const l = ((x - a[0]) * s - (y - a[1]) * r) / det,
          m = ((y - a[1]) * u - (x - a[0]) * v) / det;
        if (l < 0 || m < 0 || l + m > 1) continue;
        const t = pts[0].map((val, k) => val * (1 - l - m) + pts[1][k] * l + pts[2][k] * m);
        const i = 3 * (y * w + x);
        data.set(
          tinta(...t, [input[i], input[i + 1], input[i + 2]]).map((v) =>
            Math.min(255, Math.max(0, Math.round(v))),
          ),
          i,
        );
      }
    }
  }
  tex
    .setImage(
      await sharp(data, { raw: { width: w, height: h, channels: 3 } })
        .jpeg({ quality: 95, chromaSubsampling: '4:4:4' })
        .toBuffer(),
    )
    .setMimeType('image/jpeg');
}
