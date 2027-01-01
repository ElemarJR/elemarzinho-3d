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
// A sombra só precisa ser recalculada quando a pose muda.
render.shadowMap.enabled = true;
render.shadowMap.type = T.PCFShadowMap;
render.shadowMap.autoUpdate = false;
import { configurarZero } from './luz.js';
let iluminar;
const shots = window.shots;
const solicitado = Number(location.hash.slice(1));
let frontal = false,
  isolada = false,
  face = true,
  pose = Object.hasOwn(shots, solicitado) ? solicitado : 703,
  mixer,
  glb;
function misturar() {
  const nivel = $('mistura').valueAsNumber;
  $('sobre').style.opacity = nivel / 100;
  $('valor').textContent = nivel + '%';
}
$('mistura').oninput = misturar;
function draw() {
  render.render(scene, camera);
}
function size() {
  const w = $('view').clientWidth;
  render.setSize(w, w, false);
  draw();
}
function mostrarCabeca() {
  // Só a coluna interativa muda de orientação. O centro da cabeça é a origem.
  const [yaw, pitch, roll] = shots[pose].slice(4).map(T.MathUtils.degToRad);
  glb.scene.quaternion.identity();
  if (frontal) glb.scene.quaternion.setFromEuler(new T.Euler(pitch, yaw, roll, 'ZXY')).invert();
  $('frente').setAttribute('aria-pressed', frontal);
  $('modo').textContent = frontal ? '3D interativo · rosto de frente' : '3D interativo';
  $('isolar').setAttribute('aria-pressed', isolada);
  glb.scene.traverse((o) => {
    if (!o.isMesh) return;
    const joint = o.geometry.getAttribute('skinIndex').getX(0);
    o.visible = !isolada || o.skeleton.bones[joint].name === 'Cabeca';
  });
  render.shadowMap.needsUpdate = true;
  draw();
}
function sync() {
  iluminar(pose);
  if (!face) isolada = frontal = false;
  mostrarCabeca();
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
  render.shadowMap.needsUpdate = true;
  let img = $('original');
  img.src = window.imagens[pose];
  let px = 100 / (span * 250 * k);
  img.style.width = 848 * px + '%';
  img.style.left = 50 - x * px + '%';
  img.style.top = 50 - (y - cy * 250 * k) * px + '%';
  $('sobre').src = img.src;
  $('sobre').style.cssText = img.style.cssText;
  misturar();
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
    iluminar = configurarZero(render, scene, g);
    for (const b of document.querySelectorAll('[data-pose]'))
      b.onclick = () => {
        pose = +b.dataset.pose;
        history.replaceState(history.state, '', '#' + pose);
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
    $('frente').onclick = () => {
      frontal = !frontal;
      face = true;
      isolada = frontal;
      sync();
    };
    $('isolar').onclick = () => {
      frontal = false;
      isolada = !isolada;
      if (!face) {
        face = true;
        sync();
      } else mostrarCabeca();
    };
    $('reset').onclick = () => {
      isolada = frontal = false;
      $('mistura').value = 0;
      sync();
    };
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
