import * as T from 'three';
import { carregar, poses } from '../../../assets/versoes/personagem.js?v=f266';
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

const shots = window.shots;
const solicitado = Number(location.hash.slice(1));
let frontal = false,
  isolada = false,
  face = true,
  pose = Object.hasOwn(shots, solicitado) ? solicitado : 703,
  personagem;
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
  const cabeca = personagem.cena.getObjectByName('CabecaZero');
  personagem.cena.traverse((o) => {
    if (o.isMesh) o.visible = !isolada || o.parent === cabeca;
  });
  $('frente').setAttribute('aria-pressed', frontal);
  $('modo').textContent = frontal ? '3D interativo · rosto de frente' : '3D interativo';
  $('isolar').setAttribute('aria-pressed', isolada);
  render.shadowMap.needsUpdate = true;
  draw();
}
function sync() {
  const caixa = personagem.fixar(pose);
  if (!face) isolada = frontal = false;
  const [x, y, k, label] = shots[pose];
  const span = (face ? 206 : 452) / 250,
    cy = face ? 0 : -119 / 250;
  const { graus, alto } = poses[pose];
  const raio = face ? 0.48 : Math.max(caixa.largura, caixa.altura) * 0.61;
  const alvo = face ? personagem.centro() : caixa.meio;
  if (face) alvo.y -= 0.039;
  orbit.target.copy(alvo);
  if (frontal) {
    const q = personagem.head.getWorldQuaternion(new T.Quaternion());
    camera.position.set(0, 0, 5).applyQuaternion(q);
    camera.up.set(0, 1, 0).applyQuaternion(q);
  } else {
    camera.up.set(0, 1, 0);
    camera.position.setFromSphericalCoords(5, T.MathUtils.degToRad(90 - alto), -T.MathUtils.degToRad(graus));
  }
  camera.position.add(alvo);
  Object.assign(camera, { left: -raio, right: raio, bottom: -raio, top: raio, zoom: 1 });
  orbit.update();
  camera.updateProjectionMatrix();
  mostrarCabeca();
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
  $('captura').src = '../../../assets/versoes/f266/' + (face ? 'rosto-' : '') + label.toLowerCase() + '.webp';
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
carregar(true)
  .then((modelo) => {
    personagem = modelo;
    scene.add(modelo.cena);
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
  })
  .catch(erro);
