import * as T from 'three';
import { GLTFLoader } from '../js/lib/GLTFLoader.js';
import { MeshoptDecoder } from '../js/lib/meshopt_decoder.module.js';

const gltf = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const modelo = (arquivo) => new URL('../../modelo/' + arquivo, import.meta.url).href;
export const fightGLB = modelo('fight/livre/Elemarzinho-Fight.glb?v=perfil265');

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
  if (fight && (g.scene.userData.revisao !== 'F265' || !g.scene.getObjectByName('CabecaZero')))
    throw Error('O modelo carregado não corresponde à revisão F265 da Fight.');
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
      if (o.material.name === 'pele_bracos') {
        // Luz difusa nos dedos em flexão. A textura já traz sombra entre
        // as juntas, que ficava duplicada quando a mão se fechava.
        o.material.onBeforeCompile = (shader) => {
          shader.vertexShader =
            'varying float dedos;\n' +
            shader.vertexShader.replace(
              '#include <begin_vertex>',
              '#include <begin_vertex>\n dedos = 1. - smoothstep(.53, .67, position.y);',
            );
          shader.fragmentShader =
            'varying float dedos;\n' +
            shader.fragmentShader.replace(
              '#include <color_fragment>',
              `#include <color_fragment>
             float sombra = 1. - smoothstep(.09,.52,diffuseColor.r);
             diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.71,.28,.155), dedos*(.14+.51*sombra));`,
            );
        };
      }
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
      if (o.material.name === 'Osso') o.material.emissive.setRGB(0.028, 0.021, 0.016);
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
