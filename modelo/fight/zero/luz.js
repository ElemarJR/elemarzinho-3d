import * as T from 'three';
// A página principal e o comparador usam os mesmos materiais e luzes.
export function configurarZero(render, scene, g) {
  const scissor = render.getScissorTest();
  render.setScissorTest(false);
  // Reconstruir no ambiente de reflexão os discos de luz do gerador.
  // As posições estão em unidades do desenho e os diâmetros em metros.
  function estudio(quadro) {
    const susto = quadro === 181,
      sorriso = quadro === 199,
      mergulho = quadro === 589;
    const ambiente = new T.Scene();
    ambiente.background = new T.Color(0.256, 0.208, 0.251);
    const geo = new T.CircleGeometry(1, 64);
    function disco(x, y, z, potencia, diametro, r, g, b) {
      const raio = diametro * 0.5;
      const cor = new T.Color(r, g, b).multiplyScalar(potencia / (Math.PI * Math.PI * raio * raio));
      const m = new T.MeshBasicMaterial({ color: cor, side: T.DoubleSide });
      const fonte = new T.Mesh(geo, m);
      fonte.scale.setScalar(raio);
      fonte.position.set(x, y, z).multiplyScalar(1 / 250);
      fonte.lookAt(0, 0, 0);
      ambiente.add(fonte);
    }
    if (quadro === 703) {
      disco(-140, 10, 700, 36, 3.1, 1, 0.925, 0.89);
      disco(-197, 564, 607, 59, 2.16, 1, 0.89, 0.84);
      disco(540, 185, 365, 11, 2.4, 1, 0.89, 0.85);
      disco(-516, 166, 584, 31, 2.26, 1, 0.874, 0.76);
      disco(-164, 552, -317, 61, 1.21, 0.84, 0.84, 1);
      disco(-96, 690, 334, 29, 1.71, 1, 0.937, 0.965);
      disco(615, -47, -211, 25, 3.28, 0.97, 0.89, 0.9);
      disco(-26, 639, -15, 21, 0.67, 1, 0.91, 0.91);
    } else if (susto) {
      disco(-140, 10, 700, 31, 3.1, 1, 0.925, 0.89);
      disco(-197, 564, 607, 32, 2.16, 1, 0.89, 0.84);
      disco(540, 185, 365, 14, 2.4, 1, 0.89, 0.85);
      disco(-516, 166, 584, 74, 2.26, 1, 0.874, 0.76);
      disco(-24, 710, -117, 33, 0.99, 1, 0.95, 0.93);
      disco(572, 586, -246, 179, 0.97, 1, 0.793, 0.34);
      disco(-96, 690, 334, 19, 1.71, 1, 0.937, 0.965);
      disco(615, -47, -211, 24, 3.28, 0.97, 0.89, 0.9);
    } else {
      disco(-140, 10, 700, mergulho ? 56 : sorriso ? 51 : 39, 3.1, 1, 0.943, 0.91);
      disco(-197, 564, 607, sorriso || mergulho ? 51 : 62, 2.16, 1, 0.89, 0.84);
      disco(540, 185, 365, mergulho ? 33 : sorriso ? 11 : 21, 2.4, 1, 0.89, 0.85);
      disco(474, 687, -24, mergulho ? 113 : sorriso ? 134 : 179, 1.59, 1, 0.824, 0.572);
      disco(-96, 690, 334, 37, 1.56, 1, 0.937, 0.965);
      disco(615, -47, -211, 37, 3.28, 0.97, 0.89, 0.9);
    }
    if (susto || sorriso || mergulho) disco(-26, 639, -15, susto ? 30 : sorriso ? 25 : 17, 0.67, 1, 0.91, 0.91);
    if (sorriso) disco(539, 512, -278, 86, 0.78, 1, 0.819, 0.32);
    disco(
      -560,
      300,
      -480,
      susto ? 50 : sorriso ? 46 : mergulho ? 64 : quadro === 703 ? 138 : 94,
      2.65,
      0.68,
      0.75,
      1,
    );
    const pmrem = new T.PMREMGenerator(render);
    const mapa = pmrem.fromScene(ambiente, 0, 0.1, 15).texture;
    scene.environmentIntensity = 0.843;
    pmrem.dispose();
    geo.dispose();
    for (const fonte of ambiente.children) fonte.material.dispose();
    return mapa;
  }
  const base = estudio(315);
  const ambientes = { 181: estudio(181), 199: estudio(199), 589: estudio(589), 703: estudio(703) };
  scene.environment = base;
  // Parte da luz da janela projeta sombra da armação e do braço.
  const janela = new T.DirectionalLight(0xfff4ea, 1.206);
  janela.position.set(-1.97, 5.64, 6.07);
  janela.castShadow = true;
  janela.target.position.set(0, -0.46, 0);
  scene.add(janela.target, janela);
  const sombra = janela.shadow;
  Object.assign(sombra.camera, { left: -1.21, right: 1.21, top: 1.25, bottom: -1.25, near: 1, far: 15 });
  sombra.camera.updateProjectionMatrix();
  sombra.mapSize.set(1024, 1024);
  sombra.bias = -0.00014;
  sombra.normalBias = 0.0019;
  sombra.radius = 11;
  sombra.intensity = 0.91;
  render.setScissorTest(scissor);
  const ordem = [199, 315, 181, 589, 703];
  const selecao = { value: new T.Vector4() };
  const reflexos = new Set();
  g.scene.traverse((o) => {
    if (o.isMesh) {
      if (o.material.name === 'Luz') reflexos.add(o.material);
      // Oclusão gravada nos vértices no Blender. A luz continua acompanhando a vista.
      if (o.geometry.hasAttribute('_luz0') && o.geometry.hasAttribute('_luz1')) {
        o.material = o.material.clone();
        const dentes = o.material.name === 'Osso';
        if (dentes) o.material.emissiveIntensity = 0.064;
        const pele = o.material.name === 'Pele';
        const tons = o.geometry.hasAttribute('_tom589');
        if (pele) o.material.roughness = Math.max(o.material.roughness, o.name === 'Rosto' ? 0.397 : 0.54);
        const forca =
          o.material.name === 'Osso' ? 0.352 : o.material.name === 'Esclera' ? 0.69 : pele ? 0.728 : 0.487;
        o.material.onBeforeCompile = (shader) => {
          shader.uniforms.selecaoLuz = selecao;
          shader.uniforms.forcaOclusao = { value: forca };
          shader.vertexShader =
            `
    attribute vec4 _luz0;
    attribute vec4 _luz1;
    uniform vec4 selecaoLuz;
    varying float visibilidade;
   ` +
            shader.vertexShader.replace(
              '#include <begin_vertex>',
              `
    #include <begin_vertex>
    visibilidade=dot(_luz0,selecaoLuz)+_luz1.x*(1.-dot(vec4(1.),selecaoLuz));
   `,
            );
          if (dentes)
            shader.vertexShader = shader.vertexShader.replace(
              '#include <color_vertex>',
              `
    #include <color_vertex>
    vColor.rgb=mix(vColor.rgb,_luz1.yzw,selecaoLuz.x);
   `,
            );
          if (tons)
            shader.vertexShader =
              'attribute vec4 _tom589, _tom315;\n' +
              (dentes ? '' : 'attribute vec4 _tom703;\n') +
              shader.vertexShader.replace(
                '#include <color_vertex>',
                [
                  '#include <color_vertex>',
                  ...(dentes ? [] : ['vColor.rgb=mix(vColor.rgb,_luz1.yzw,selecaoLuz.z);']),
                  'vColor.rgb=mix(vColor.rgb,_tom589.rgb,selecaoLuz.w);',
                  'vColor.rgb=mix(vColor.rgb,_tom315.rgb,selecaoLuz.y);',
                  ...(dentes ? [] : ['vColor.rgb=mix(vColor.rgb,_tom703.rgb,1.-dot(selecaoLuz,vec4(1.)));']),
                ].join('\n'),
              );
          shader.fragmentShader =
            `
    varying float visibilidade;
    uniform vec4 selecaoLuz;
    uniform float forcaOclusao;
   ` +
            shader.fragmentShader.replace(
              '#include <opaque_fragment>',
              `
    outgoingLight *= 1.-forcaOclusao*(1.-visibilidade);
    #include <opaque_fragment>
   `,
            );
          if (o.material.name === 'Esclera')
            shader.fragmentShader = shader.fragmentShader.replace(
              '#include <opaque_fragment>',
              `
    // Luz da pele refletida no branco dos olhos, sobretudo junto à armação.
    outgoingLight+=selecaoLuz.z*((1.-visibilidade)*vec3(.091,.061,.048)
      -.16*smoothstep(.28,.84,outgoingLight.r)*outgoingLight);
    #include <opaque_fragment>
   `,
            );
          if (dentes)
            shader.fragmentShader = shader.fragmentShader.replace(
              '#include <emissivemap_fragment>',
              `
    #include <emissivemap_fragment>
    totalEmissiveRadiance=mix(totalEmissiveRadiance,diffuseColor.rgb*.074,selecaoLuz.x+selecaoLuz.w);
   `,
            );
          if (dentes)
            shader.fragmentShader = shader.fragmentShader.replace(
              '#include <opaque_fragment>',
              `
    // Luz rebatida entre as arcadas.
    outgoingLight += selecaoLuz.w*((.22+.205*(1.-visibilidade))*diffuseColor.rgb-.305*outgoingLight);
    outgoingLight += selecaoLuz.x*((.194+.17*(1.-visibilidade))*diffuseColor.rgb-.372*outgoingLight);
    #include <opaque_fragment>
   `,
            );
          if (pele)
            shader.fragmentShader = shader.fragmentShader.replace(
              '#include <opaque_fragment>',
              `
    // Luz difusa rebatida nas áreas de meia-sombra da pele.
    float protegido = 1.-smoothstep(.52,.965,visibilidade);
    outgoingLight += selecaoLuz.x*(protegido*(.135*diffuseColor.rgb-.32*reflectedLight.indirectSpecular)-.045*outgoingLight-.22*reflectedLight.indirectSpecular-.53*reflectedLight.directSpecular);
    // Comprimir suavemente as altas luzes do rosto.
    outgoingLight *= 1.-.155*selecaoLuz.x*smoothstep(.34,1.28,outgoingLight.r);
    outgoingLight += selecaoLuz.z*protegido*(.128*diffuseColor.rgb-.54*reflectedLight.indirectSpecular);
    #include <opaque_fragment>
   `,
            );
          if (pele)
            shader.fragmentShader = shader.fragmentShader.replace(
              '#include <roughnessmap_fragment>',
              `
    #include <roughnessmap_fragment>
    // Atenuar o reflexo do recorte nas regiões protegidas pelos óculos.
    roughnessFactor+=.24*(selecaoLuz.z+selecaoLuz.w+.43*selecaoLuz.x)*(1.-smoothstep(.61,.99,visibilidade));
    roughnessFactor=mix(.98,roughnessFactor,smoothstep(.12,.54,diffuseColor.r));
   `,
            );
        };
        o.material.customProgramCacheKey = () =>
          o.material.name === 'Esclera'
            ? 'esclera'
            : dentes
              ? 'esmalte'
              : pele
                ? 'pele'
                : tons
                  ? 'pigmento'
                  : 'superficie';
      }
      if (o.geometry.hasAttribute('_dif181')) {
        if (!o.geometry.hasAttribute('_luz0')) o.material = o.material.clone();
        const anterior = o.material.onBeforeCompile;
        const id = o.material.customProgramCacheKey();
        const ganho = { Pele: 0.68, Armação: 2.39, Castanho: 1.27, Pupila: 1.24 }[o.material.name] ?? 0.76;
        const rosto = o.name === 'Rosto',
          inferior = o.name.startsWith('Pálpebra-1');
        o.material.customProgramCacheKey = () => id + '-luz' + ganho + rosto + inferior;
        o.material.onBeforeCompile = function (shader, renderer) {
          anterior.call(this, shader, renderer);
          shader.uniforms.ciclos = selecao;
          shader.vertexShader =
            `
    attribute vec4 _dif181,_dif315,_dif589,_dif199,_dif703;
    varying vec3 energia;
    ${inferior ? 'varying float borda;' : ''}
    uniform vec4 ciclos;
   ` +
            shader.vertexShader.replace(
              '#include <begin_vertex>',
              `
    #include <begin_vertex>
    vec3 fluxo = _dif199.rgb*ciclos.x+_dif315.rgb*ciclos.y+_dif181.rgb*ciclos.z+_dif589.rgb*ciclos.w+_dif703.rgb*(1.-dot(ciclos,vec4(1.)));
    energia=4.0*fluxo*fluxo;
    ${
      inferior
        ? `
    // Grade do gerador, 91 amostras por linha e seis linhas de retorno.
    float linha=float(gl_VertexID / 91);
    float coluna=float(gl_VertexID % 91);
    borda=smoothstep(4.,8.,linha)*(1.-smoothstep(7.,16.,linha))*(1.-smoothstep(11.,25.,abs(coluna-45.)));
    `
        : ''
    }
   `,
            );
          // A difusa acompanha a pose. Retomar a luz dinâmica ao reorientar o modelo.
          shader.vertexShader =
            'varying float pesoEstudio;\n' +
            shader.vertexShader.replace(
              '#include <project_vertex>',
              `
    #include <project_vertex>
    pesoEstudio=smoothstep(.22,.98,(modelMatrix[0].x+modelMatrix[1].y+modelMatrix[2].z-1.)*.5);
   `,
            );
          shader.fragmentShader =
            `
    varying vec3 energia;
    ${inferior ? 'varying float borda;' : ''}
    varying float pesoEstudio;
    uniform vec4 ciclos;
   ` +
            shader.fragmentShader.replace(
              '#include <opaque_fragment>',
              `
    vec3 spec=reflectedLight.indirectSpecular+reflectedLight.directSpecular;
    float oclusao=smoothstep(.01,.53,energia.g);
    vec3 baseLuz=.87965*(energia*diffuseColor.rgb+totalEmissiveRadiance);
    vec3 reflexo=spec*${ganho.toFixed(3)}*mix(.24,1.,oclusao);
    ${
      rosto
        ? `
    // Compensar a perda dos dois discos pequenos na filtragem do ambiente.
    vec3 quente=normalize((viewMatrix*vec4(2.288,2.344,-.984,1.)).xyz+vViewPosition);
    vec3 alto=normalize((viewMatrix*vec4(-.104,2.556,-.060,1.)).xyz+vViewPosition);
    vec3 olho=vec3(0.,0.,1.);
    float recorte=pow(max(0.,dot(normal,normalize(quente+olho))),84.);
    float topo=pow(max(0.,dot(normal,normalize(alto+olho))),96.);
    reflexo+=smoothstep(.72,1.07,baseLuz.r)*(vec3(.182,.148,.08)*recorte*(ciclos.z+.43*ciclos.x)+vec3(.085,.08,.077)*topo*(ciclos.z+ciclos.x));
    `
        : ''
    }
    ${
      inferior
        ? `
    // O filtro de vizinhança atenua o reflexo da borda úmida na pálpebra.
    float inclinacao=dot(normal,viewMatrix[1].xyz);
    float margem=smoothstep(.04,.66,inclinacao);
    baseLuz+=borda*ciclos.z*(vec3(.079,.040,.027)*margem-.099*baseLuz*smoothstep(.22,.64,-inclinacao));
    `
        : ''
    }
    outgoingLight=mix(outgoingLight,baseLuz+reflexo,pesoEstudio);
    #include <opaque_fragment>
   `,
            );
        };
      }
      o.frustumCulled = false;
      o.castShadow = true;
      o.receiveShadow = true;
    }
  });

  return function iluminar(pose) {
    scene.environment = ambientes[pose] ?? base;
    for (const material of reflexos) {
      material.color.setHex(pose === 181 ? 0xa4a9ae : 0xffffff);
      material.emissive.setRGB(1, 1, 1);
      material.emissiveIntensity = pose === 181 ? 0.112 : 0.8;
    }
    janela.intensity =
      pose === 181 ? 0.65 : pose === 199 ? 0.72 : pose === 589 ? 0.98 : pose === 703 ? 0.81 : 1.206;
    const indice = ordem.indexOf(pose);
    selecao.value.set(...[0, 1, 2, 3].map((i) => Number(indice === i)));
  };
}
