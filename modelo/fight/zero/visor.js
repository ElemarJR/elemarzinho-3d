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
const luz = (x, y, z, p, col, sombra = false) => {
  const l = new T.DirectionalLight(col, p);
  l.position.set(x, y, z);
  scene.add(l);
  if (sombra) {
    l.castShadow = true;
    l.target.position.set(0, -0.46, 0);
    scene.add(l.target);
    Object.assign(l.shadow.camera, { left: -1.21, right: 1.21, top: 1.25, bottom: -1.25, near: 1, far: 15 });
    l.shadow.camera.updateProjectionMatrix();
    l.shadow.mapSize.set(1024, 1024);
    l.shadow.bias = -0.00014;
    l.shadow.normalBias = 0.0019;
    l.shadow.radius = 5;
    l.shadow.intensity = 0.69;
  }
};
scene.add(new T.HemisphereLight(0xfff5fa, 0xead8df, 0.96));
luz(-1.87, 5.7, 5.9, 1.48, 0xfff2ec, true);
luz(-1, 0, 5, 0.46, 0xf4fbff);
luz(4, 1, 4, 0.41, 0xffedf1);
luz(4.5, 7, -0.48, 1.75, 0xffdab2);
luz(6.15, -0.47, -2.11, 0.32, 0xffeaea);
luz(-5.6, 3, -4.8, 1.04, 0xdde3ff);
luz(-0.92, 6.9, 3.3, 0.36, 0xfff3ff);
let frontal = false,
  isolada = false,
  face = true,
  pose = 199,
  mixer,
  glb;
const shots = window.shots;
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
    g.scene.traverse((o) => {
      if (o.isMesh) {
        // A cor dos vértices escurece a cavidade oral. Evitar o brilho especular ali.
        if (o.name === 'Rosto' || o.name.startsWith('Pálpebra')) {
          o.material = o.material.clone();
          o.material.roughness = Math.max(o.material.roughness, o.name === 'Rosto' ? 0.49 : 0.62);
          o.material.onBeforeCompile = (shader) => {
            const etapa = '#include <roughnessmap_fragment>';
            shader.fragmentShader = shader.fragmentShader.replace(
              etapa,
              etapa + '\n roughnessFactor = mix(0.98, roughnessFactor, smoothstep(0.12,0.54,diffuseColor.r));',
            );
          };
        }
        o.frustumCulled = false;
        o.castShadow = true;
        o.receiveShadow = true;
      }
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
