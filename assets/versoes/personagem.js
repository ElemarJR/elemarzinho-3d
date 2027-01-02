import * as T from 'three';
import { GLTFLoader } from '../js/lib/GLTFLoader.js';
import { MeshoptDecoder } from '../js/lib/meshopt_decoder.module.js';

const gltf = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const modelo = (arquivo) => new URL('../../modelo/' + arquivo, import.meta.url).href;
// a página mostra a versão comprimida; o botão de baixar entrega a completa
export const fightCompleto = modelo('fight/livre/Elemarzinho-Fight.glb?v=f303');
export const fightGLB = modelo('fight/livre/Elemarzinho-Fight-web.glb?v=f303');

// Mesmo instante, expressão e câmera para a galeria, o estúdio e o comparador.
export const poses = {
  181: { movimento: 'Agachar', tempo: 0.32, expressao: 'susto', graus: -5, alto: 6 },
  199: { movimento: 'Agachar', tempo: 0.4, expressao: 'sorriso', graus: 5, alto: 1 },
  315: { movimento: 'Riscar', tempo: 0.435, expressao: 'esforco', graus: 57, alto: 2 },
  589: { movimento: 'Mergulho', tempo: 0.41, expressao: 'sorriso', graus: 32, alto: -25 },
  703: { movimento: 'Marcar', tempo: 0.35, expressao: 'neutra', graus: 9, alto: 2 },
};

export async function carregar(fight) {
  const [g, arma] = await Promise.all([
    gltf.loadAsync(fight ? fightGLB : modelo('elemarzinho_leve.glb')),
    gltf.loadAsync(modelo(fight ? 'fight/marcador.glb' : 'marcador.glb')),
  ]);
  if (fight && (g.scene.userData.revisao !== 'F300' || !g.scene.getObjectByName('CabecaZero')))
    throw Object.assign(Error('O modelo carregado não corresponde à revisão F300 da Fight.'), { versao: true });
  const cena = new T.Scene();
  const luz = new T.DirectionalLight(0xfff0dc, 2.95),
    fill = new T.DirectionalLight(0xffe3d7, 1.31),
    rim = new T.DirectionalLight(0xa6cfff, 2.1);
  luz.position.set(-3.15, 3.68, 4.02);
  fill.position.set(-4, 2, -1);
  rim.position.set(2, 3, -3);
  if (fight) {
    // A mesma luz de modelo/fight/f300/pintar.py. A cor do modelo foi medida sob ela.
    for (const [l, cor, k, p] of [
      [luz, 0xffffff, 0.36, [-3.2, 5.2, 6.4]],
      [fill, 0xffffff, 0.2, [4.6, 1.6, 2.4]],
      [rim, 0xffffff, 0.36, [0.6, 3.6, -6]],
    ]) {
      l.color.setHex(cor);
      l.intensity = k * Math.PI;
      l.position.set(...p);
    }
    cena.add(new T.HemisphereLight(0xffffff, 0x000000, 0.12 * Math.PI));
  }
  luz.castShadow = true;
  luz.shadow.mapSize.set(1536, 1536);
  Object.assign(luz.shadow.camera, { left: -1.25, right: 1.25, top: 2.3, bottom: -0.69, near: 0.2, far: 12 });
  luz.shadow.camera.updateProjectionMatrix();
  luz.shadow.normalBias = 0.0031;
  luz.shadow.bias = -0.00019;
  cena.add(g.scene, luz, fill, rim, new T.AmbientLight(0xffffff, fight ? 0.62 * Math.PI : 1.395));
  const faces = [];
  g.scene.traverse((o) => {
    if (o.isBone && /RightHand$/.test(o.name)) o.add(arma.scene);
    if (o.morphTargetDictionary) faces.push(o);
    if (!o.isMesh) return;
    o.frustumCulled = false;
    o.receiveShadow = true;
    o.castShadow = o.material.name !== 'oculos_lente';
    if (!o.castShadow) Object.assign(o.material, { transparent: true, opacity: 0.065, depthWrite: false });
    if (fight) {
      if (o.material.name === 'Luz') o.material = new T.MeshBasicMaterial({ color: 0xffffff });
      if (o.material.name === 'Armação') {
        // Faixa clara da janela sobre o acetato polido, como na ficha.
        o.material.onBeforeCompile = (shader) => {
          shader.fragmentShader = shader.fragmentShader.replace(
            '#include <opaque_fragment>',
            `vec3 reflexo = reflect(-normalize(vViewPosition), normal);
             float janela = exp(-pow(abs((reflexo.y - .66) / .2), 2.)) * smoothstep(-.42, .41, reflexo.z);
             outgoingLight += vec3(.085, .095, .115) * janela;
             #include <opaque_fragment>`,
          );
        };
      }
      // A ficha já traz as sombras suaves no pigmento. Sombra projetada só no corpo.
      if (o.parent.name === 'CabecaZero') {
        o.castShadow = false;
        o.receiveShadow = false;
      }
    }
  });
  const corpo = new T.AnimationMixer(g.scene),
    acessorio = new T.AnimationMixer(arma.scene);
  let acao, objeto;
  function pose(n) {
    corpo.stopAllAction();
    acessorio.stopAllAction();
    // Uma expressão selecionada manualmente não deve passar ao próximo clipe.
    for (const o of faces) o.morphTargetInfluences.fill(0);
    acao = corpo.clipAction(T.AnimationClip.findByName(g.animations, n)).reset().play();
    const clipe = T.AnimationClip.findByName(arma.animations, n);
    objeto = clipe && acessorio.clipAction(clipe).reset().play();
    arma.scene.visible = !['Acenar', 'Andar', 'Falar', 'Parado'].includes(n);
  }
  function quadro(t, expr) {
    acao.time = (t % 1) * acao.getClip().duration;
    corpo.update(0);
    if (objeto) {
      objeto.time = (t % 1) * objeto.getClip().duration;
      acessorio.update(0);
    }
    if (!expr) return;
    const pesos = fight
      ? { [expr]: 1 }
      : {
          sorriso: { mouthSmile: 1, mouthUpperUp: 0.62, jawOpen: 0.15, browDown: 0.7 },
          susto: { eyeWide: 0.8, browOuterUp: 0.8, browInnerUp: 0.8, jawOpen: 0.8 },
          esforco: { mouthFrown: 0.8, mouthUpperUp: 0.8, jawOpen: 0.29, browDown: 0.92 },
        }[expr];
    for (const o of faces)
      for (const [key, i] of Object.entries(o.morphTargetDictionary))
        o.morphTargetInfluences[i] = pesos?.[key.replace(/(Left|Right)$/, '')] ?? 0;
  }
  const head = g.scene.getObjectByName('mixamorigHead');
  // Medir a malha já articulada uma vez por escolha, inclusive no salto.
  function fixar(numero) {
    const { movimento, tempo, expressao } = poses[numero];
    pose(movimento);
    quadro(tempo, expressao);
    cena.updateMatrixWorld(true);
    g.scene.traverse((o) => {
      if (o.isSkinnedMesh) o.skeleton.update();
    });
    const caixa = new T.Box3().setFromObject(g.scene, true);
    const tamanho = caixa.getSize(new T.Vector3());
    return {
      meio: caixa.getCenter(new T.Vector3()),
      altura: tamanho.y,
      largura: Math.max(tamanho.x, tamanho.z),
    };
  }
  return {
    cena,
    head,
    fixar,
    pose,
    quadro,
    centro: () => head.localToWorld(new T.Vector3(0, fight ? 0.307 : 0.225, 0)),
    altura: fight ? 1.91 : 1.73,
    duracao: () => acao.getClip().duration,
    revisao: g.scene.userData.revisao,
  };
}
