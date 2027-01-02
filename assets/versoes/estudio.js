import { carregar, fightCompleto, poses } from './personagem.js?v=f303';
import * as T from 'three';

const area = document.querySelector('#dupla');
const tela = area.querySelector('canvas'),
  aviso = area.querySelector('output');
const controle = (id) => area.querySelector('#' + id);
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
let limites;
const seletores = area.querySelectorAll('[data-zero]');
const numeros = Array.from(seletores, (b) => Number(b.dataset.zero));
let foto = Number(new URLSearchParams(location.search).get('q'));
if (!numeros.includes(foto)) foto = 703;
function aplicarPose() {
  const { graus, alto } = poses[foto];
  limites = dados.map((d) => d.fixar(foto));
  painel.dataset.quadro = String(foto);
  for (const b of seletores) b.setAttribute('aria-pressed', Number(b.dataset.zero) === foto);
  controle('lab').href = 'modelo/fight/zero/#' + foto;
  zoom = 1;
  deslocamento.set(0, 0, 0);
  girar(-T.MathUtils.degToRad(graus), T.MathUtils.degToRad(alto));
  if (rosto) marcarVista(area.querySelector('[data-vista=rosto]'));
}
for (const b of seletores)
  b.onclick = () => {
    foto = Number(b.dataset.zero);
    if (estudio && dados) aplicarPose();
    const url = new URL(location.href);
    url.searchParams.set('q', foto);
    url.hash = 'dupla';
    history.replaceState(history.state, '', url);
    pedir();
  };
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
    const [base, fight] = await Promise.all([(original ??= carregar(false)), (arena ??= carregar(true))]);
    if (seq !== solicitacao) return;
    const abrirMovimento = !dados && !est && params.has('movimento');
    dados = [base, fight];
    estudio = est;
    controle('versao3d').textContent = est ? 'Fight · Poses' : 'Fight · Livre';
    mostrar(modo);
    controle('lab').href = 'modelo/fight/zero/#' + foto;
    if (!est) delete painel.dataset.quadro;
    painel.dataset.revisao = fight.revisao;
    painel.dataset.fonte = fonte;
    for (const x of fontes) x.setAttribute('aria-pressed', x.dataset.fonte === fonte);
    controles.hidden = est;
    controles.disabled = est;
    controle('baixarPose').href = fightCompleto;
    tempo = 0;
    if (est) aplicarPose();
    else {
      if (limites) {
        zoom = 1;
        deslocamento.set(0, 0, 0);
        girar(0, 0);
        marcarVista(rosto ? area.querySelector('[data-vista=rosto]') : vistas[0]);
        limites = null;
      }
      const gesto = controle('gesto');
      if (abrirMovimento && Array.from(gesto.options).some((op) => op.value === params.get('movimento'))) {
        gesto.value = params.get('movimento');
        const instante = Number(params.get('instante'));
        if (params.has('instante') && instante >= 0 && instante < 1) {
          tempo = instante;
          rodando = false;
        }
        const graus = Number(params.get('angulo'));
        if (params.has('angulo') && Math.abs(graus) <= 180) girar(-T.MathUtils.degToRad(graus), 0);
      }
      dados.forEach((d) => d.pose(gesto.value));
    }
    aviso.hidden = true;
    pausar();
  } catch (e) {
    if (seq !== solicitacao) return;
    console.error(e);
    arena = null;
    if (!dados) original = null;
    // Página guardada pelo navegador com o modelo de outra versão: busca a página atual, uma vez só.
    if (e.versao && !params.has('atual')) {
      const url = new URL(location.href);
      url.searchParams.set('atual', Date.now());
      location.replace(url);
      return;
    }
    aviso.textContent = e.versao
      ? 'O site acabou de mudar de versão. Recarregue a página em alguns minutos.'
      : 'Falha ao abrir o 3D. Selecione o modo para tentar de novo.';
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
  if (estudio && dados) aplicarPose();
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
  const detalhe = rosto && modo === 'fight' && w * h <= 760000;
  const densidade = Math.min(2, Math.max(devicePixelRatio, detalhe ? 1.5 : 1));
  if (renderer.getPixelRatio() !== densidade) renderer.setPixelRatio(densidade);
  if (
    tela.width !== Math.floor(quantos * w * renderer.getPixelRatio()) ||
    tela.height !== Math.floor(h * renderer.getPixelRatio())
  )
    renderer.setSize(quantos * w, h, false);
  const lista = quantos === 2 ? dados : [dados[modo === 'fight' ? 1 : 0]];
  lista.forEach((d, i) => {
    if (!estudio) d.quadro(tempo, controle('humor').value);
    const caixa = limites?.[dados.indexOf(d)];
    const k = (caixa?.altura ?? d.altura) / 2;
    const centro = rosto ? d.centro() : caixa ? caixa.meio.clone() : new T.Vector3(0, k, 0);
    const salto = !estudio && /Saltar|Voadora|SaltoLongo|Mergulho|Cair/.test(controle('gesto').value);
    if (salto && !rosto) centro.y += 0.44;

    const v = rosto ? Math.max(0.565, (0.55 * h) / w) : Math.max(salto ? 1.78 : 1.16, (0.68 * h) / w);
    // Reserve espaço para os controles e ajuste cada pose à sua metade da tela.
    const margem = tela.clientWidth < 680 ? (quantos === 2 ? 1.45 : 1.3) : 1.14;
    const semialtura = caixa
      ? rosto
        ? d.altura * 0.2825 * Math.max(1, h / w)
        : Math.max(k * margem, (0.63 * caixa.largura * h) / w)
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
  dados.forEach((d) => d.pose(controle('gesto').value));
  rodando = true;
  pausar();
};
controle('humor').onchange = () => {
  dados.forEach((d) => d.pose(controle('gesto').value));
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
