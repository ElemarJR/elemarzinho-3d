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
  if (y > 1.721 || y < 1.6) {
    const frente = smooth(0.055, 0.199, z);
    const centro = 1.397 + 0.005 * (a / 0.102) ** 2;
    const boca = G(y - centro, 0.012) * smooth(0.188, 0.25, z) * smooth(0.145, 0.074, a);
    const interior = G(y - centro, 0.035) * smooth(0.28, 0.245, z) * smooth(0.11, 0.04, a);
    const nariz = G(y - 1.467, 0.022) * G(a, 0.057);
    const suavizar =
      frente *
      (1 - 0.83 * nariz) *
      (1 - interior) *
      (1 - 0.68 * boca) *
      smooth(0.24, 0.166, a) *
      (y > 1.721 ? smooth(1.721, 1.758, y) : smooth(1.6, 1.56, y));
    const testa = frente * smooth(0.194, 0.133, a);
    const nivel = y - 0.015 * G(a - 0.121, 0.072);
    const linhas = (G(nivel - 1.738, 0.006) + 0.78 * G(nivel - 1.768, 0.006)) * testa;
    const rubor = G(y - 1.465, 0.064) * G(a - 0.156, 0.074) * frente;
    return base.map(
      (c, i) =>
        c +
        ([242, 150, 118][i] - c) * suavizar * (y > 1.721 ? 0.67 : 0.72) -
        [12, 18, 16][i] * linhas -
        [0, 14, 8][i] * rubor,
    );
  }
  const arco = 1.677 - 0.022 * ((a - 0.103) / 0.079) ** 2 - 0.011 * smooth(0.115, 0.218, a);
  const hair =
    G(y - arco, 0.0094 + 0.005 * G(a - 0.079, 0.04) - 0.005 * smooth(0.126, 0.2, a)) *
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
    if (pts.every((t) => t[2] < 0.04)) continue;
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
