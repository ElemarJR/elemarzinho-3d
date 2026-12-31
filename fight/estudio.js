import * as T from 'three';
import { GLTFLoader } from '../assets/js/lib/GLTFLoader.js';
import { MeshoptDecoder } from '../assets/js/lib/meshopt_decoder.module.js';
const $ = (id) => document.getElementById(id);
const modes = [...document.querySelectorAll('[data-q]')];
const frames = {
  181: { body: [212, 254, 325], face: [210, 178, 172], angle: -1 },
  199: { body: [212, 254, 325], face: [210, 177, 172], angle: -1 },
  315: { body: [260, 263, 390], face: [297, 169, 150], angle: -79 },
  589: { body: [245, 174, 250], face: [257, 100, 104], angle: -34 },
  703: { body: [257, 253, 356], face: [258, 146, 142], angle: -12 },
};
// Centro e altura da silhueta E3 em pixels do vídeo (848 × 480).
// O quadro de impacto termina antes das solas. O modelo inteiro permanece visível.
const bodyE3 = {
  181: [214, 255, 323],
  199: [214, 255, 323],
  315: [271, 297, 400],
  589: [248, 173, 248],
  703: [253, 255, 355],
};
let lighting;
const params = new URLSearchParams(location.search);
const initialFrame = Number(params.get('q'));
let q = Object.hasOwn(frames, initialFrame) ? initialFrame : 199,
  head = false,
  live = true,
  model,
  renderer,
  mixer,
  glb,
  failed = false;
const canvas = document.querySelector('canvas'),
  scene = new T.Scene(),
  cam = new T.OrthographicCamera(-1, 1, 1, -1, 0.01, 30);
const versions = new Map();
const files = Array.from(document.querySelectorAll('.files a'), (a) => [a, a.getAttribute('href')]);
const versionParam = params.get('rev');
let revision = versionParam === 'E2' ? 'E2' : 'E3';
const modelPath = (rev) =>
  '../modelo/fight/' + rev.toLowerCase() + '/web.glb' + (rev === 'E3' ? '?v=f104' : '');
const imagePath = (n) => 'quadros/' + n + '.png' + (String(n).startsWith('E3-') ? '?v=f104' : '');
const mark = (el, v) => el.setAttribute('aria-pressed', String(v));
const v = new T.Vector3();
let cache = [],
  pending = 0;
const request = () => {
  if (!pending)
    pending = requestAnimationFrame(() => {
      pending = 0;
      paint();
    });
};
function pose() {
  if (!model) return;
  mixer.stopAllAction();
  const clip = T.AnimationClip.findByName(glb.animations, 'Video' + q);
  mixer.clipAction(clip).reset().play();
  mixer.update(0);
  scene.updateMatrixWorld(true);
  cache = [];
  model.traverseVisible((o) => {
    if (!o.isMesh) return;
    o.skeleton?.update();
    const pts = [];
    for (let i = 0; i < o.geometry.attributes.position.count; i += 2)
      pts.push(o.getVertexPosition(i, new T.Vector3()).applyMatrix4(o.matrixWorld));
    cache.push([o.name, pts]);
  });
}
function apply() {
  mark($('e2'), revision === 'E2');
  mark($('e3'), revision === 'E3');
  $('rev').textContent = revision;
  $('files-title').textContent = 'Fight ' + revision;
  document.title = 'Elemarzinho Fight · ' + revision + ' | Elemar Jr.';
  for (const [a, path] of files)
    a.href =
      path.replace('e3/', revision.toLowerCase() + '/').replace('E3.blend', revision + '.blend') +
      (revision === 'E3' ? '?v=f104' : '');
  $('ref').src = imagePath(q);
  $('photo').src = imagePath((revision === 'E2' ? '' : 'E3-') + 'Blender-' + q);
  $('time').textContent = (q / 24).toFixed(2).replace('.', ',') + ' s';
  $('video').href =
    'https://elemarjr.github.io/eximia-fight/assets/video/referencia.mp4#t=' +
    Math.max(0, q / 24 - 0.45) +
    ',' +
    (q / 24 + 1.25);
  modes.forEach((b) => mark(b, +b.dataset.q === q));
  mark($('body'), !head);
  mark($('head'), head);
  mark($('live'), live);
  mark($('bake'), !live);
  $('tools').hidden = !live;
  canvas.hidden = !model || !live;
  $('photo').hidden = !canvas.hidden;
  $('title').textContent = (canvas.hidden ? 'Blender · ' : '3D · Fight ') + revision;
  $('note').textContent = failed
    ? 'O 3D não carregou. Exibindo os renders do Blender.'
    : !model
      ? 'Preparando o modelo…'
      : live
        ? 'Arraste para girar. Use o zoom para conferir os detalhes.'
        : 'Renderização da mesma pose no Blender com iluminação de estúdio.';
  if (q === 315 && !head && !failed && model) $('note').textContent += ' O vídeo corta os pés.';
  request();
}
function reset() {
  $('angle').value = 0;
  $('zoom').value = 1;
  apply();
}
for (const b of modes)
  b.onclick = () => {
    q = +b.dataset.q;
    pose();
    reset();
  };
$('head').onclick = () => {
  head = true;
  reset();
};
$('body').onclick = () => {
  head = false;
  reset();
};
$('bake').onclick = () => {
  live = false;
  reset();
};
$('live').onclick = () => {
  live = !failed;
  reset();
};
$('reset').onclick = reset;
$('angle').oninput = $('zoom').oninput = request;
function orbit(dx) {
  $('angle').value = ((+$('angle').value + dx + 540) % 360) - 180;
  request();
}
let start;
canvas.onpointerdown = (e) => {
  canvas.setPointerCapture(e.pointerId);
  start = e.clientX;
};
canvas.onpointermove = (e) => {
  if (canvas.hasPointerCapture(e.pointerId)) {
    orbit(((start - e.clientX) * 285) / canvas.clientWidth);
    start = e.clientX;
  }
};
canvas.onkeydown = (e) => {
  if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') {
    e.preventDefault();
    orbit(e.key === 'ArrowLeft' ? -8 : 8);
  }
  if (e.key === 'Home') reset();
};
function fit(img, x, y, scale, w, h, full) {
  img.style.width = scale * full + 'px';
  img.style.left = w * 0.5 - x * scale + 'px';
  img.style.top = h * 0.5 - y * scale + 'px';
}
function paint() {
  const w = $('result').clientWidth,
    h = $('result').clientHeight,
    f = frames[q];
  if (!w || !h) return;
  const [x, y, dy] = head ? f.face : revision === 'E3' ? bodyE3[q] : f.body;
  const height = head
    ? Math.min(h * 0.79, w * 0.91)
    : Math.min(h * 0.906, w * (q === 315 && revision === 'E3' ? 1.024 : q === 589 ? 1.12 : 1.39));
  const k = height / dy;
  fit($('ref'), x, y, k, w, h, 848);
  const [cx, cy, ch] = {
    181: [0.5, 0.298, 0.485],
    199: [0.5, 0.298, 0.485],
    315: [0.45, 0.237, 0.4],
    589: [0.55, 0.255, 0.43],
    703: [0.5, 0.23, 0.375],
  }[q];
  if (head) fit($('photo'), cx, cy, height / ch, w, h, 1);
  else fit($('photo'), 0.5, 0.5, height * 1.083, w, h, 1);
  if (!model || !live) return;
  if (
    canvas.width !== Math.floor(w * renderer.getPixelRatio()) ||
    canvas.height !== Math.floor(h * renderer.getPixelRatio())
  )
    renderer.setSize(w, h, false);
  const theta = ((f.angle + Number($('angle').value)) * Math.PI) / 180;
  cam.position.setFromSphericalCoords(6, Math.PI / 2, theta);
  cam.lookAt(0, 0, 0);
  cam.updateMatrixWorld();
  const box = new T.Box3();
  for (const [n, points] of cache) {
    if (head && n !== 'cabeca') continue;
    for (const p of points) box.expandByPoint(v.copy(p).applyMatrix4(cam.matrixWorldInverse));
  }
  const center = box.getCenter(v),
    size = box.max.y - box.min.y;
  const scale = Math.max(size / height, (box.max.x - box.min.x) / (0.94 * w)) / +$('zoom').value;
  cam.top = center.y + (scale * h) / 2;
  cam.bottom = center.y - (scale * h) / 2;
  cam.left = center.x - (scale * w) / 2;
  cam.right = center.x + (scale * w) / 2;
  cam.updateProjectionMatrix();
  renderer.render(scene, cam);
}
new ResizeObserver(request).observe($('result'));

function prepare(rev) {
  const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  return loader.loadAsync(modelPath(rev)).then((g) => {
    if (g.scene.userData.revisao !== rev) throw Error('Revisão inesperada para ' + rev);
    g.scene.traverse((o) => {
      if (!o.isMesh) return;
      o.frustumCulled = false;
      o.castShadow = o.material.name !== 'oculos_lente';
      o.receiveShadow = true;
      if (o.material.name === 'oculos_lente')
        Object.assign(o.material, { transparent: true, opacity: 0.065, depthWrite: false });
      if (o.material.name === 'dentes') o.material.emissive.setRGB(0.23, 0.21, 0.19);
    });
    return g;
  });
}
let requestId = 0;
async function select(rev) {
  const id = ++requestId;
  revision = rev;
  failed = false;
  if (model) {
    mixer.stopAllAction();
    scene.remove(model);
    model = null;
  }
  apply();
  try {
    if (!versions.has(rev)) versions.set(rev, prepare(rev));
    const g = await versions.get(rev);
    if (id !== requestId) return;
    if (!renderer) {
      renderer = new T.WebGLRenderer({ canvas, alpha: true, antialias: true });
      renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
      const key = new T.DirectionalLight(0xfff0dc, 2.27),
        rim = new T.DirectionalLight(0xa6cfff, 2.1);
      renderer.shadowMap.enabled = true;
      renderer.shadowMap.type = T.PCFShadowMap;
      key.position.set(-2.1, 4, 4.3);
      key.castShadow = true;
      key.shadow.mapSize.set(1536, 1536);
      Object.assign(key.shadow.camera, {
        left: -1.25,
        right: 1.25,
        top: 2.3,
        bottom: -0.69,
        near: 0.2,
        far: 12,
      });
      key.shadow.camera.updateProjectionMatrix();
      key.shadow.normalBias = 0.0031;
      key.shadow.bias = -0.00019;
      key.shadow.radius = 7;
      rim.position.set(2, 3, -3);
      const fill = new T.DirectionalLight(0xffe3d7, 0);
      fill.position.set(-4, 2, -1);
      const ambient = new T.AmbientLight(0xffffff, 1.695);
      scene.add(key, rim, fill, ambient);
      lighting = { key, fill, ambient };
    }
    const { key, fill, ambient } = lighting;
    const current = revision === 'E3';
    key.position.set(...(current ? [-3.15, 3.68, 4.02] : [-2.1, 4, 4.3]));
    key.intensity = current ? 2.95 : 2.27;
    fill.intensity = current ? 1.31 : 0;
    ambient.intensity = current ? 1.395 : 1.695;
    glb = g;
    model = glb.scene;
    scene.add(model);
    mixer = new T.AnimationMixer(model);
    pose();
  } catch (e) {
    if (id !== requestId) return;
    versions.delete(rev);
    console.error(e);
    failed = true;
    model = null;
  }
  apply();
}
for (const rev of ['E2', 'E3'])
  $(rev.toLowerCase()).onclick = () => {
    if (rev !== revision || failed) select(rev);
  };
select(revision);
