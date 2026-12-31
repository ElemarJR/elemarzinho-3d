import * as T from 'three';
import { GLTFLoader } from '../../../assets/js/lib/GLTFLoader.js';
import { OrbitControls } from '../../../assets/js/lib/OrbitControls.js';
const $ = (id) => document.getElementById(id),
  scene = new T.Scene(),
  camera = new T.OrthographicCamera(-1, 1, 1, -1, 0.01, 50);
const render = new T.WebGLRenderer({
  canvas: $('tela'),
  antialias: true,
  alpha: true,
  preserveDrawingBuffer: true,
});
render.setPixelRatio(2);
render.outputColorSpace = T.SRGBColorSpace;
const orbit = new OrbitControls(camera, render.domElement);
orbit.minZoom = 0.58;
orbit.maxZoom = 6;
orbit.enablePan = true;
const luz = (x, y, z, p, col) => {
  const l = new T.DirectionalLight(col, p);
  l.position.set(x, y, z);
  scene.add(l);
};
scene.add(new T.HemisphereLight(0xfff4ee, 0xced1e1, 1.15));
luz(-3, 6, 5, 1.97, 0xffefee);
luz(3, 2, 4, 0.54, 0xffece2);
luz(4, 7, -6, 2.35, 0xffddad);
luz(-4, 1, -5, 1.47, 0xc9c9ff);
let face = true,
  pose = 199,
  mixer,
  glb;
const shots = window.shots;
function draw() {
  render.render(scene, camera);
}
function size() {
  const w = $('view').clientWidth;
  render.setSize(w, w, false);
  draw();
}
function sync() {
  const [x, y, k, label] = shots[pose];
  const span = (face ? 206 : 452) / 250,
    cy = face ? 0 : -119 / 250;
  camera.position.set(0, cy, 5);
  orbit.target.set(0, cy, 0);
  Object.assign(camera, { left: -span / 2, right: span / 2, bottom: -span / 2, top: span / 2, zoom: 1 });
  orbit.update();
  camera.updateProjectionMatrix();
  mixer.stopAllAction();
  let a = mixer.clipAction(glb.animations.find((a) => a.name === 'Video' + pose));
  a.reset().play();
  a.paused = true;
  mixer.update(0);
  scene.updateMatrixWorld(true);
  let img = $('original');
  img.src = window.imagens[pose];
  let px = 100 / (span * 250 * k);
  img.style.width = 848 * px + '%';
  img.style.left = 50 - x * px + '%';
  img.style.top = 50 - (y - cy * 250 * k) * px + '%';
  $('nome').textContent = label + ' · ' + pose;
  $('blender').src = window.renders[(face ? '' : 'corpo') + pose];
  for (const b of document.querySelectorAll('[data-pose]'))
    b.setAttribute('aria-pressed', +b.dataset.pose === pose);
  $('head').setAttribute('aria-pressed', face);
  $('body').setAttribute('aria-pressed', !face);
  draw();
}
orbit.addEventListener('change', draw);
new ResizeObserver(size).observe($('view'));
const erro = (e) => {
  $('status').textContent = 'Falha ao abrir o GLB';
  console.error(e);
};
new GLTFLoader().load(
  window.modelo,
  (g) => {
    glb = g;
    scene.add(g.scene);
    mixer = new T.AnimationMixer(g.scene);
    g.scene.traverse((o) => {
      if (o.isMesh) o.frustumCulled = false;
    });
    for (const b of document.querySelectorAll('[data-pose]'))
      b.onclick = () => {
        pose = +b.dataset.pose;
        sync();
      };
    $('head').onclick = () => {
      face = true;
      sync();
    };
    $('body').onclick = () => {
      face = false;
      sync();
    };
    $('reset').onclick = sync;
    $('plus').onclick = () => {
      camera.zoom = Math.min(6, camera.zoom * 1.24);
      camera.updateProjectionMatrix();
      draw();
    };
    $('minus').onclick = () => {
      camera.zoom = Math.max(0.58, camera.zoom / 1.24);
      camera.updateProjectionMatrix();
      draw();
    };
    $('reverse').onclick = () => {
      camera.position
        .sub(orbit.target)
        .applyAxisAngle(new T.Vector3(0, 1, 0), Math.PI)
        .add(orbit.target);
      orbit.update();
      draw();
    };
    $('status').textContent = 'Arraste para girar ou use a roda para ampliar.';
    size();
    sync();
    window.pronto = true;
  },
  undefined,
  erro,
);
