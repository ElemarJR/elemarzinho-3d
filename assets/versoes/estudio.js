import { configurarZero } from '../../modelo/fight/zero/luz.js?v=zero703a';
import * as T from 'three';
import { GLTFLoader } from '../js/lib/GLTFLoader.js';
import { MeshoptDecoder } from '../js/lib/meshopt_decoder.module.js';

const area = document.querySelector('#dupla');
const tela = area.querySelector('canvas'),
  aviso = area.querySelector('output');
const controle = (id) => area.querySelector('#' + id);
const gltf = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
let visivel = false,
  rodando = !matchMedia('(prefers-reduced-motion: reduce)').matches;
let tempo = 0,
  angulo = 0,
  dados,
  antes = 0,
  pedido;
const camera = new T.OrthographicCamera(-1, 1, 1, -1, 0.01, 20);

let estudio = true,
  original,
  arena,
  solicitacao = 0;
let zero;
const seletores = area.querySelectorAll('[data-zero]');
const numeros = Array.from(seletores, (b) => Number(b.dataset.zero));
let foto = Number(new URLSearchParams(location.search).get('q'));
if (!numeros.includes(foto)) foto = 703;
async function carregarZero() {
  const g = await gltf.loadAsync('modelo/fight/zero/Elemarzinho-Zero.glb?v=zero703a');
  const cena = new T.Scene();
  cena.add(g.scene);
  const iluminar = configurarZero(renderer, cena, g);
  const mixer = new T.AnimationMixer(g.scene);
  const meio = new T.Vector3();
  let altura = 1,
    largura = 1;
  function pose() {
    mixer.stopAllAction();
    const clipe = T.AnimationClip.findByName(g.animations, 'Video' + foto);
    const acao = mixer.clipAction(clipe).reset().play();
    acao.paused = true;
    mixer.update(0);
    cena.updateMatrixWorld(true);
    g.scene.traverse((o) => {
      if (o.isSkinnedMesh) o.skeleton.update();
    });
    iluminar(foto);
    const caixa = new T.Box3().setFromObject(g.scene, true);
    caixa.getCenter(meio);
    const tam = caixa.getSize(new T.Vector3());
    altura = tam.y;
    largura = Math.max(tam.x, tam.z);
    painel.dataset.quadro = String(foto);
    for (const b of seletores) b.setAttribute('aria-pressed', Number(b.dataset.zero) === foto);
    controle('lab').href = 'modelo/fight/zero/#' + foto;
  }
  return {
    cena,
    pose,
    quadro() {},
    centro: () => new T.Vector3(),
    meio: () => meio.clone(),
    get altura() {
      return altura;
    },
    get largura() {
      return largura;
    },
    revisao: 'Zero',
  };
}
for (const b of seletores)
  b.onclick = () => {
    foto = Number(b.dataset.zero);
    if (estudio && dados) dados[1].pose();
    const url = new URL(location.href);
    url.searchParams.set('q', foto);
    url.hash = 'dupla';
    history.replaceState(history.state, '', url);
    pedir();
  };
async function carregar(fight) {
  const [g, arma] = await Promise.all([
    gltf.loadAsync(
      fight ? 'modelo/fight/livre/Elemarzinho-Fight.glb?v=perfil244' : 'modelo/elemarzinho_leve.glb',
    ),
    gltf.loadAsync(fight ? 'modelo/fight/marcador.glb' : 'modelo/marcador.glb'),
  ]);
  if (fight && !g.scene.getObjectByName('CabecaZero')) throw Error('Cabeça Zero ausente');
  const cena = new T.Scene();
  const luz = new T.DirectionalLight(0xfff0dc, 2.95),
    fill = new T.DirectionalLight(0xffe3d7, 1.31),
    rim = new T.DirectionalLight(0xa6cfff, 2.1);
  if (fight) {
    luz.intensity = 1.59;
    fill.intensity = 0.61;
    rim.intensity = 1.83;
    rim.color.setHex(0xdfdcff);
    luz.color.setHex(0xfff8f8);
    fill.color.setHex(0xf6e9eb);
    cena.add(new T.HemisphereLight(0xf4f6ff, 0xffefe5, 0.87));
  }
  luz.position.set(-3.15, 3.68, 4.02);
  if (fight) {
    luz.position.set(4.42, 5.91, 7.25);
    fill.position.set(-3.1, 1.77, 3.58);
  }
  if (!fight) fill.position.set(-4, 2, -1);
  rim.position.set(fight ? -3.7 : 2, 3, -3);
  luz.castShadow = true;
  luz.shadow.mapSize.set(1536, 1536);
  Object.assign(luz.shadow.camera, { left: -1.25, right: 1.25, top: 2.3, bottom: -0.69, near: 0.2, far: 12 });
  luz.shadow.camera.updateProjectionMatrix();
  luz.shadow.normalBias = 0.0031;
  luz.shadow.bias = -0.00019;
  cena.add(g.scene, luz, fill, rim, new T.AmbientLight(0xffffff, fight ? 1.05 : 1.395));
  const faces = [];
  const surpresa = { value: 0 };
  g.scene.traverse((o) => {
    if (o.isBone && /RightHand$/.test(o.name)) o.add(arma.scene);
    if (o.morphTargetDictionary) faces.push(o);
    if (!o.isMesh) return;
    o.frustumCulled = false;
    o.receiveShadow = true;
    o.castShadow = o.material.name !== 'oculos_lente';
    if (!o.castShadow) Object.assign(o.material, { transparent: true, opacity: 0.065, depthWrite: false });
    if (fight) {
      if (o.material.name === 'jeans') {
        // Sarja diagonal em UV. Atenuar a trama quando o ponto é menor que um pixel.
        o.material.onBeforeCompile = (shader) => {
          shader.fragmentShader = shader.fragmentShader.replace(
            '#include <map_fragment>',
            `
            #include <map_fragment>
            vec2 fio=vMapUv*156.;
            float sarja=fio.x+fio.y*.63;
            float trama=sin(6.283185*sarja)*(1.-smoothstep(.2,.67,fwidth(sarja)));
            float ponto=sin(6.283185*fio.y)*(1.-smoothstep(.25,.72,fwidth(fio.y)));
            float costura=smoothstep(.001,.02,diffuseColor.r-diffuseColor.b);
            diffuseColor.rgb*=vec3(.92,.99,1.03)*(1.+.27*trama+.12*ponto+costura*.48);
          `,
          );
        };
      }
      if (o.material.name === 'Osso') o.material.emissive.setRGB(0.053, 0.042, 0.034);
      if (o.parent.name === 'CabecaZero') {
        if (o.material.name === 'Luz') {
          o.material.emissive.multiplyScalar(0.8);
          o.material.color.multiplyScalar(0.94);
          o.material.roughness = 0.58;
        }
        if (o.material.name === 'Esclera') o.material.roughness = 0.48;
        if (o.material.name === 'Castanho' || o.name.startsWith('Pupila')) o.material.roughness = 0.51;
        if (o.material.name === 'Aço') {
          o.material.color.setHex(0xdedfe2);
          o.material.roughness = 0.34;
        }
        if (o.material.name === 'Armação') {
          o.material.color.setHex(0x0a0a0d);
          o.material.roughness = 0.222;
          // Faixa de reflexão da janela de cima sobre o acetato polido.
          o.material.onBeforeCompile = (shader) => {
            shader.vertexShader =
              'varying float interior;\n' +
              shader.vertexShader.replace(
                '#include <begin_vertex>',
                `#include <begin_vertex>
              interior=smoothstep(.22,.25,abs(position.x))*smoothstep(.01,.55,-sign(position.x)*normal.x)*(1.-smoothstep(.258,.305,position.z));`,
              );
            shader.fragmentShader =
              'varying float interior;\n' +
              shader.fragmentShader.replace(
                '#include <opaque_fragment>',
                `outgoingLight+=vec3(.088,.081,.076)*interior;
               vec3 reflexo = reflect(-normalize(vViewPosition),normal);
               float janela = exp(-pow(abs((reflexo.y-.63)/.225),2.)) * smoothstep(-.42,.41,reflexo.z);
               outgoingLight += vec3(.138,.151,.176)*janela + vec3(.073,.079,.086)*exp(-pow(abs((reflexo.y+.72)/.13),2.))*smoothstep(-.33,.54,reflexo.z) + vec3(.014,.018,.026)*pow(1.-max(0.,dot(normal,normalize(vViewPosition))),2.);
               #include <opaque_fragment>`,
              );
          };
        }
        if (o.material.name === 'Pele') {
          o.material.roughness = 0.66;
          // Textura fina ancorada à superfície em repouso, sem deslizar ao girar.
          o.material.onBeforeCompile = (shader) => {
            shader.uniforms.surpresa = surpresa;
            shader.vertexShader =
              'varying vec3 peleLocal;\n' +
              shader.vertexShader.replace(
                '#include <begin_vertex>',
                '#include <begin_vertex>\npeleLocal=position;',
              );
            shader.fragmentShader =
              `
              varying vec3 peleLocal;
              uniform float surpresa;
              float gauss(float x) {return exp(-x*x);}
              float grao(vec3 p){
                p=fract(p*vec3(.1031,.1030,.0973));
                p+=dot(p,p.yxz+33.33);
                return fract((p.x+p.y)*p.z);
              }
            ` +
              shader.fragmentShader
                .replace(
                  '#include <color_fragment>',
                  `
              #include <color_fragment>
              // Vincos em coordenadas locais de repouso, sob luz rasante.
              vec3 p=peleLocal/.004044;
              float a=abs(p.x);
              float frente=smoothstep(16.,47.,p.z);
              float t=p.y-36.52+2.35*gauss(a/15.)-2.38*gauss((a-31.)/14.)+.012*pow(max(a-29.,0.),2.);
              float testa=frente*(1.-smoothstep(39.,55.,a));
              float sulco=gauss(t/.48)+gauss((t-8.16)/.49);
              float bordaLuz=gauss((t+.78)/.73)+gauss((t-7.38)/.75);
              diffuseColor.rgb*=1.+testa*(.069*bordaLuz-.146*sulco);
              float orbita=frente*(1.-smoothstep(21.,30.,abs(a-27.)))*smoothstep(-19.,-6.,p.y)*(1.-smoothstep(9.,18.,p.y));
              diffuseColor.rgb*=1.-orbita*vec3(.215,.354,.402);
              // A abertura do olho estica a dobra da pálpebra inferior.
              float inferior=frente*surpresa*gauss((a-26.)/12.);
              float altura=p.y-.026*(a-26.)*(a-26.);
              diffuseColor.rgb*=1.+inferior*(.28*gauss((altura+18.56)/2.)-.22*gauss((altura+14.1)/1.8));
              float asa=smoothstep(64.,77.,p.z)*gauss((a-9.47)/2.78)*gauss((p.y+34.85-.275*(a-9.17)+.064*(a-9.17)*(a-9.17))/.59);
              diffuseColor.rgb*=1.-asa*vec3(.38,.52,.52);
              // Pequeno reflexo na ponta, modulado pela textura da pele.
              float ponta = smoothstep(83.,93.,p.z) * gauss((p.y+27.)/1.37) * gauss((p.x-1.74)/1.64);
              diffuseColor.rgb += ponta*vec3(.36,.176,.142)*(.62+.63*grao(floor(peleLocal*443.)));
              // Luz refletida pela pele sob a mandíbula e sobre a têmpora.
              float mandibula=(1.-smoothstep(-79.,-41.,p.y))*smoothstep(-103.,-80.,p.y);
              float malar=frente*gauss((p.y+34.-.37*(a-43.))/13.)*gauss((a-43.)/11.);
              float testaAlta=smoothstep(23.,54.,p.y);
              diffuseColor.rgb*=1.+mandibula*vec3(.047,-.019,-.043)+malar*vec3(.446,.274,.262)
                                   +testaAlta*vec3(-.067,-.008,.057);
              float queixo=gauss((p.y+68.5)/7.)*gauss(p.x/19.)*frente;
              float labio=gauss((p.y+55.45-.004*p.x*p.x)/2.02)*gauss(p.x/11.84)*frente;
              diffuseColor.rgb*=1.-queixo*vec3(.245,.254,.245)+labio*vec3(.31,.174,.129);
              // A maçã e o plano lateral recebem preenchimento até a têmpora.
              float faceLado=smoothstep(32.,57.,a)*gauss((p.z-17.)/28.)*gauss((p.y+26.)/27.);
              float sobNariz=frente*gauss((p.y+40.)/4.3)*gauss(a/13.);
              diffuseColor.rgb*=1.-sobNariz*vec3(.288,.345,.344);
              float nuca=(1.-smoothstep(-57.,-19.,p.z))*(1.-smoothstep(0.,40.,p.y));
              diffuseColor.rgb*=1.+faceLado*vec3(.126,.032,-.028)-nuca*vec3(.205,.349,.371);
              float temporal=gauss((p.y-18.)/35.)*gauss((p.z+14.)/34.)*smoothstep(44.,62.,a);
              diffuseColor.rgb*=1.+temporal*vec3(.221,.232,.271);
              float rubor=frente*gauss((p.y+30.)/7.)*gauss(a/10.);
              diffuseColor.rgb*=1.+rubor*vec3(.097,.04,.087);
              float bochecha=gauss((p.y+47.)/13.)*gauss((a-56.)/10.)*smoothstep(12.,33.,p.z);
              float maxilar=gauss((p.y+58.)/14.)*gauss((a-42.)/12.)*frente;
              diffuseColor.rgb*=1.+bochecha*vec3(.334,.196,.131)-maxilar*vec3(.243,.276,.266);
              float sorriso=gauss((p.y+45.)/9.)*gauss((a-24.)/11.)*frente;
              diffuseColor.rgb*=1.+sorriso*vec3(.221,.21,.192);
              float poro=grao(floor(peleLocal*695.0))-.5;
              float pele=poro*.51 + .36*(grao(floor(peleLocal*259.0))-.5)
                         + .31*(grao(floor(peleLocal*134.0))-.5);
              diffuseColor.rgb*=vec3(.835,.982,1.017)+pele*vec3(.084,.105,.13)*(.43+.98*grao(floor(peleLocal*35.)));
            `,
                )
                .replace(
                  '#include <opaque_fragment>',
                  `// Difusão quente em ângulos rasantes da pele.
                 float borda = 1. - clamp(dot(normal,normalize(vViewPosition)),0.,1.);
                 float orelha=smoothstep(.24,.29,abs(peleLocal.x))*(1.-smoothstep(-.02,.04,peleLocal.z));
                 outgoingLight=mix(outgoingLight, outgoingLight*vec3(1.,.988,1.013)+vec3(.021,.0,.0),orelha);
                 outgoingLight.b = min(outgoingLight.b,mix(outgoingLight.b,outgoingLight.g*.67,orelha));
                 outgoingLight += diffuseColor.rgb * vec3(.081,.071,.055) * borda * borda;
                 // Preenchimento difuso, concentrado no plano da bochecha.
                 float incidencia=pow(1.-borda,3.);
                 float perfil=incidencia*smoothstep(45.,57.,a)*(1.-smoothstep(65.,72.,a));
                 outgoingLight+=perfil*gauss(p.z/17.)*gauss((p.y+26.)/22.)*vec3(.451,.19,.10);
                 outgoingLight+=incidencia*gauss((p.y+31.)/17.)*gauss((p.z-32.)/14.)*smoothstep(42.,54.,a)*vec3(.157,.112,.09);
                 // Na curva do queixo a luz acompanha a orientação da superfície.
                 float queixoLado=gauss((p.y+68.)/14.)*gauss((p.z-62.)/16.)*smoothstep(4.,25.,a);
                 float inferiorQueixo=gauss((p.y+69.)/12.)*gauss((p.z-61.)/14.)*gauss((a-31.)/15.);
                 // Preencher só a sombra do mento. A parte já iluminada
                 // mantém o gradiente natural quando a cabeça gira.
                 float sombraMento=1.-smoothstep(.42,.81,outgoingLight.r);
                 outgoingLight+=inferiorQueixo*(borda*.36+sombraMento)*vec3(.297,.141,.081);
                 outgoingLight+=incidencia*queixoLado*vec3(.089,.059,.046);
                 float baseLateral=gauss((p.y+61.)/16.)*gauss((p.z-21.)/22.)*smoothstep(32.,50.,a);
                 outgoingLight+=baseLateral*vec3(.058,.019,.009);
                 float lateral=pow(borda,2.25)*smoothstep(.37,.89,-normal.x);
                 outgoingLight+=lateral*vec3(.037,.031,.032)*smoothstep(.014,.072,abs(peleLocal.x))*smoothstep(.0,.084,peleLocal.z);
                 #include <opaque_fragment>`,
                );
          };
        }
        o.castShadow = false;
        o.receiveShadow = false;
      }
    }
  });
  const corpo = new T.AnimationMixer(g.scene),
    acessorio = new T.AnimationMixer(arma.scene);
  let acao, objeto;
  function pose() {
    const n = estudio ? 'Parado' : controle('gesto').value;
    corpo.stopAllAction();
    acessorio.stopAllAction();
    acao = corpo.clipAction(T.AnimationClip.findByName(g.animations, n)).reset().play();
    const clipe = T.AnimationClip.findByName(arma.animations, n);
    objeto = clipe && acessorio.clipAction(clipe).reset().play();
    arma.scene.visible = !['Acenar', 'Andar', 'Falar', 'Parado'].includes(n);
  }
  function quadro(t) {
    acao.time = (t % 1) * acao.getClip().duration;
    corpo.update(0);
    if (objeto) {
      objeto.time = (t % 1) * objeto.getClip().duration;
      acessorio.update(0);
    }
    const expr = estudio ? '' : controle('humor').value;
    if (face) {
      surpresa.value = expr
        ? Number(expr === 'susto')
        : (face?.morphTargetInfluences?.[face.morphTargetDictionary.susto] ?? 0);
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
  const face = fight ? g.scene.getObjectByName('Rosto') : null;
  const head = g.scene.getObjectByName('mixamorigHead');
  return {
    cena,
    pose,
    quadro,
    centro: () => head.localToWorld(new T.Vector3(0, fight ? 0.307 : 0.225, 0)),
    altura: fight ? 1.91 : 1.73,
    duracao: () => acao.getClip().duration,
    revisao: g.scene.userData.revisao,
  };
}
let renderer,
  modo = 'dupla',
  elevacao = 0,
  zoom = 1,
  rosto = false;
const painel = tela.parentElement,
  deslocamento = new T.Vector3();
const vistas = area.querySelectorAll('[data-vista]');
const limitar = T.MathUtils.clamp;
function marcarVista(b) {
  for (const x of vistas) x.setAttribute('aria-pressed', x === b);
}
function mostrar(valor) {
  modo = painel.dataset.modo = valor;
  controle('posesZero').hidden = !estudio || modo === 'original';
  for (const b of area.querySelectorAll('[data-modelo]'))
    b.setAttribute('aria-pressed', b.dataset.modelo === valor);
  tela.setAttribute(
    'aria-label',
    {
      original: 'Original',
      fight: controle('versao3d').textContent,
      dupla: 'Original à esquerda e ' + controle('versao3d').textContent + ' à direita',
    }[valor],
  );

  pedir();
}
const params = new URLSearchParams(location.search);
const inicial = params.get('modelo') || (controle('lab') && params.get('versao'));
if (['original', 'fight'].includes(inicial)) mostrar(inicial);
if (params.get('vista') === 'rosto') enquadrar(Array.from(vistas).find((b) => b.dataset.vista === 'rosto'));
for (const b of area.querySelectorAll('[data-modelo]'))
  b.onclick = () => {
    mostrar(b.dataset.modelo);
    const url = new URL(location.href);
    if (controle('lab')) url.searchParams.delete('versao');
    if (modo === 'dupla') url.searchParams.delete('modelo');
    else url.searchParams.set('modelo', modo);
    url.hash = 'dupla';
    history.replaceState(history.state, '', url);
  };
function girar(a, e) {
  angulo = Math.atan2(Math.sin(a), Math.cos(a));
  elevacao = limitar(e, -1.53, 1.53);
  if (controle('giro')) controle('giro').value = (angulo * 180) / Math.PI;
  marcarVista(null);
  pedir();
}
const fontes = area.querySelectorAll('[data-fonte]');
const controles = area.querySelector('fieldset');
async function trocar(fonte) {
  if (!renderer) return;
  const seq = ++solicitacao;
  const est = fonte === 'estudio';
  aviso.hidden = false;
  aviso.textContent = 'Carregando 3D…';
  try {
    const [base, fight] = await Promise.all([
      (original ??= carregar(false)),
      est ? (zero ??= carregarZero()) : (arena ??= carregar(true)),
    ]);
    if (seq !== solicitacao) return;
    dados = [base, fight];
    estudio = est;
    controle('versao3d').textContent = est ? 'Fight · Vídeo' : 'Fight · Livre';
    mostrar(modo);
    controle('lab').href = 'modelo/fight/zero/#' + foto;
    if (!est) delete painel.dataset.quadro;
    painel.dataset.revisao = fight.revisao;
    painel.dataset.fonte = fonte;
    for (const x of fontes) x.setAttribute('aria-pressed', x.dataset.fonte === fonte);
    controles.hidden = est;
    controles.disabled = est;
    controle('baixarPose').href = est
      ? 'modelo/fight/zero/Elemarzinho-Zero.glb'
      : 'modelo/fight/livre/Elemarzinho-Fight.glb?v=perfil244';

    dados.forEach((d) => d.pose());
    tempo = 0;
    aviso.hidden = true;
    pausar();
  } catch (e) {
    if (seq !== solicitacao) return;
    console.error(e);
    aviso.textContent = 'Falha ao abrir o 3D. Selecione o modo para tentar de novo.';
    if (est) zero = null;
    else arena = null;
    if (!dados) original = null;
  }
}
for (const b of fontes)
  b.onclick = () => {
    const url = new URL(location.href);
    if (b.dataset.fonte === 'arena') url.searchParams.set('fonte', 'arena');
    else url.searchParams.set('fonte', 'estudio');
    url.hash = 'dupla';
    history.replaceState(history.state, '', url);
    trocar(b.dataset.fonte);
  };
function enquadrar(b) {
  rosto = b.dataset.vista === 'rosto';
  painel.dataset.detail = rosto;
  zoom = 1;
  deslocamento.set(0, 0, 0);
  if (!rosto) girar((-Number(b.dataset.graus) * Math.PI) / 180, 0);
  marcarVista(b);
  pedir();
}
for (const b of vistas)
  b.onclick = () => {
    enquadrar(b);
    const url = new URL(location.href);
    if (rosto) url.searchParams.set('vista', 'rosto');
    else url.searchParams.delete('vista');
    history.replaceState(history.state, '', url);
  };
function repor() {
  enquadrar(vistas[0]);
}
function ampliar(fator) {
  zoom = limitar(zoom * fator, 0.48, 6);
  pedir();
}
for (const b of area.querySelectorAll('[data-lente]'))
  b.onclick = () => {
    const op = b.dataset.lente;
    if (op === 'inicio') repor();
    else ampliar(op === 'mais' ? 1.25 : 0.8);
  };
function pedir() {
  if (visivel && dados && !pedido) pedido = requestAnimationFrame(pintar);
}
function pintar(agora) {
  pedido = 0;
  if (!visivel) return;
  if (!estudio && rodando && antes) tempo += Math.min((agora - antes) / 1000, 0.08) / dados[0].duracao();
  antes = agora;
  const quantos = modo === 'dupla' ? 2 : 1;
  const w = Math.floor(tela.clientWidth / quantos),
    h = tela.clientHeight;
  if (!w || !h) return;
  // Suavizar silhuetas no detalhe em telas de baixa densidade.
  const detalhe = rosto && modo === 'fight' && !estudio && w * h <= 760000;
  const densidade = Math.min(2, Math.max(devicePixelRatio, detalhe ? 1.5 : 1));
  if (renderer.getPixelRatio() !== densidade) renderer.setPixelRatio(densidade);
  if (
    tela.width !== Math.floor(quantos * w * renderer.getPixelRatio()) ||
    tela.height !== Math.floor(h * renderer.getPixelRatio())
  )
    renderer.setSize(quantos * w, h, false);
  const lista = quantos === 2 ? dados : [dados[modo === 'fight' ? 1 : 0]];
  lista.forEach((d, i) => {
    d.quadro(tempo);
    const k = d.altura / 2;
    const centro = rosto ? d.centro() : d.meio ? d.meio() : new T.Vector3(0, k, 0);
    const salto = !estudio && /Saltar|Voadora|SaltoLongo|Mergulho|Cair/.test(controle('gesto').value);
    if (salto && !rosto) centro.y += 0.44;

    const v = rosto ? Math.max(0.565, (0.55 * h) / w) : Math.max(salto ? 1.78 : 1.16, (0.68 * h) / w);
    // Reserve espaço para os controles e ajuste cada pose à sua metade da tela.
    const margem = tela.clientWidth < 680 ? (quantos === 2 ? 1.45 : 1.3) : 1.14;
    const semialtura = d.meio
      ? rosto
        ? 0.414 * Math.max(1, h / w)
        : Math.max(k * margem, (0.58 * d.largura * h) / w)
      : v * k;
    camera.top = semialtura / zoom;
    camera.bottom = -camera.top;
    camera.right = (camera.top * w) / h;
    camera.left = -camera.right;
    centro.addScaledVector(deslocamento, k);
    camera.position.setFromSphericalCoords(5, Math.PI / 2 - elevacao, angulo).add(centro);
    camera.lookAt(centro);
    camera.updateProjectionMatrix();
    renderer.setViewport(i * w, 0, w, h);
    renderer.setScissor(i * w, 0, w, h);
    renderer.render(d.cena, camera);
  });
  if (!estudio && rodando) pedir();
}
function pausar() {
  controle('pausa').textContent = rodando ? 'Pausar' : 'Reproduzir';
  antes = 0;
  pedir();
}
controle('pausa').onclick = () => {
  rodando = !rodando;
  pausar();
};
controle('gesto').onchange = () => {
  tempo = 0;
  dados.forEach((d) => d.pose());
  rodando = true;
  pausar();
};
controle('humor').onchange = () => {
  dados.forEach((d) => d.pose());
  pedir();
};
if (controle('giro')) controle('giro').oninput = (e) => girar((+e.target.value * Math.PI) / 180, elevacao);
const toques = new Map();
function gesto() {
  const [a, b] = toques.values();
  return b ? { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2, r: Math.hypot(a.x - b.x, a.y - b.y) } : a;
}
tela.oncontextmenu = (e) => e.preventDefault();
tela.onpointerdown = (e) => {
  tela.setPointerCapture(e.pointerId);
  toques.set(e.pointerId, e);
};
tela.onlostpointercapture = tela.onpointerup = tela.onpointercancel = (e) => toques.delete(e.pointerId);
tela.onpointermove = (e) => {
  if (!toques.has(e.pointerId)) return;
  const a = gesto();
  toques.set(e.pointerId, e);
  const b = gesto();
  const dx = b.x - a.x,
    dy = b.y - a.y;
  if (toques.size > 1 || e.buttons === 2 || e.shiftKey) {
    if (a.r && b.r) ampliar(b.r / a.r);
    const passo = (2 * camera.top) / tela.clientHeight;
    deslocamento
      .add(new T.Vector3(-dx, dy, 0).applyQuaternion(camera.quaternion).multiplyScalar(passo))
      .clampLength(0, 2);
    pedir();
  } else girar(angulo - (dx * 6) / tela.clientWidth, elevacao + (dy * 4) / tela.clientHeight);
};
tela.addEventListener(
  'wheel',
  (e) => {
    if (controle('viewer') && !e.ctrlKey && !e.metaKey && !controle('viewer').classList.contains('amplo'))
      return;
    e.preventDefault();
    ampliar(Math.exp(-limitar(e.deltaY, -200, 200) * 0.002));
  },
  { passive: false },
);
tela.onkeydown = (e) => {
  const acao = {
    ArrowLeft: () => girar(angulo - 0.12, elevacao),
    ArrowRight: () => girar(angulo + 0.12, elevacao),
    ArrowUp: () => girar(angulo, elevacao + 0.12),
    ArrowDown: () => girar(angulo, elevacao - 0.12),
    '+': () => ampliar(1.2),
    '-': () => ampliar(1 / 1.2),
    Home: () => repor(),
  }[e.key];
  if (acao) {
    e.preventDefault();
    acao();
  }
};
new ResizeObserver(pedir).observe(tela);
new IntersectionObserver(async ([entrada]) => {
  visivel = entrada.isIntersecting;
  antes = 0;
  if (!visivel) return;
  if (!renderer)
    try {
      renderer = new T.WebGLRenderer({ canvas: tela, alpha: true, antialias: true });
      renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
      renderer.setScissorTest(true);
      renderer.shadowMap.enabled = true;
      renderer.shadowMap.type = T.PCFShadowMap;
      await trocar(
        params.get('fonte') === 'estudio' || (!params.has('fonte') && params.has('q')) ? 'estudio' : 'arena',
      );
    } catch (e) {
      console.error(e);
      aviso.textContent = 'Não foi possível abrir a comparação em 3D. As fichas estão disponíveis abaixo.';
    }
  pedir();
}).observe(tela);
