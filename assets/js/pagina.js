// Carga do modelo. O aguarde da abertura mostra quanto já chegou.
(() => {
  const palco = document.querySelector(".montando"),
    barras = document.querySelectorAll(".montando progress, .espera progress"),
    numero = palco.querySelector("output"),
    aviso = palco.querySelector(".aviso"),
    total = +palco.dataset.bytes;
  const mostrar = (p) => {
    palco.style.setProperty("--p", p);
    barras.forEach((b) => (b.value = p));
    numero.textContent = Math.round(p * 100) + "%";
  };
  const lento = setTimeout(() => (aviso.textContent = "A conexão está lenta, mas ele está vindo."), 9000);
  async function ler() {
    const r = await window.pedido;
    if (!r.ok) throw Error("modelo: " + r.status);
    const leitor = r.body.getReader(),
      partes = [];
    let n = 0;
    for (;;) {
      const { done, value } = await leitor.read();
      if (done) break;
      partes.push(value);
      n += value.length;
      mostrar(Math.min(1, n / total));
    }
    mostrar(1);
    aviso.textContent = "Pronto. Só falta entrar em cena.";
    return new Blob(partes).arrayBuffer();
  }
  window.modelo = ler().finally(() => clearTimeout(lento));
  window.falhou = (texto) => {
    palco.classList.add("falhou");
    palco.querySelector(".aguarde b").textContent = "Ele não apareceu";
    aviso.textContent = texto;
    const espera = document.querySelector(".espera span");
    if (espera) espera.textContent = texto;
  };
  window.modelo.catch(() => window.falhou("O modelo não carregou. Verifique a conexão e recarregue a página."));
})();

// Abertura em capítulos e linha do tempo. O boneco em 3D fica em boneco.js.
const palco = (window.palco = { passo: 0, capitulo: 0 });
const um = (s) => document.querySelector(s),
  todos = (s) => [...document.querySelectorAll(s)];
const limite = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));

const capitulos = todos(".capitulos button"),
  legendas = todos(".chamada [aria-live] p"),
  percurso = um(".percurso"),
  abertura = um(".abre"),
  reduzir = matchMedia("(prefers-reduced-motion: reduce)"),
  ultimo = capitulos.length - 1;
let distancia = 0,
  atual = -1,
  posicao = -1;

function mostrar(i) {
  if (atual === i) return;
  atual = palco.capitulo = i;
  if (!distancia) palco.passo = i;
  capitulos.forEach((b, k) => {
    b.setAttribute("aria-pressed", k === i);
    legendas[k].hidden = !distancia && k !== i;
    legendas[k].setAttribute("aria-hidden", k !== i);
  });
}
function desenhar() {
  if (!distancia) return;
  const p = limite(-percurso.getBoundingClientRect().top / distancia);
  if (p === posicao) return;
  posicao = p;
  const passo = (palco.passo = Math.min(ultimo, p * (ultimo + 0.32)));
  mostrar(Math.round(passo));
  abertura.style.setProperty("--percurso", p);
  capitulos.forEach((b, i) => {
    const d = i - passo;
    legendas[i].style.opacity = limite((0.5 - Math.abs(d)) / 0.19);
    legendas[i].style.transform = `translateY(${limite(d, -1) * 65}%)`;
    const avanco =
      i === 0 ? passo * 2 : i === ultimo ? (passo - ultimo + 0.5) / 0.5 : passo - i + 0.5;
    b.style.setProperty("--avanco", limite(avanco));
  });
}
function configurar() {
  const animar = !reduzir.matches && abertura.offsetHeight <= innerHeight + 2;
  percurso.classList.toggle("parallax", animar);
  distancia = animar ? percurso.offsetHeight - abertura.offsetHeight : 0;
  const antes = Math.max(0, atual);
  posicao = atual = -1;
  if (distancia) return desenhar();
  legendas.forEach((l) => l.removeAttribute("style"));
  mostrar(antes);
}
function irPara(i) {
  if (!distancia) return mostrar(i);
  scrollTo({
    top: scrollY + percurso.getBoundingClientRect().top + (distancia * i) / (ultimo + 0.32),
    behavior: "smooth",
  });
}
capitulos.forEach((b, i) => b.addEventListener("click", () => irPara(i)));
um(".capitulos").addEventListener("keydown", (e) => {
  const d = { ArrowLeft: -1, ArrowRight: 1 }[e.key];
  if (!d) return;
  e.preventDefault();
  const i = (atual + d + capitulos.length) % capitulos.length;
  irPara(i);
  capitulos[i].focus({ preventScroll: true });
});
configurar();
new ResizeObserver(configurar).observe(abertura);
reduzir.addEventListener("change", configurar);
addEventListener("resize", configurar);
addEventListener("scroll", desenhar, { passive: true });

// A noite: na primeira vez que aparece, a linha do tempo corre sozinha uma vez.
const hora = um("#hora"),
  rostos = todos(".rostos img"),
  passos = todos(".passo > div"),
  horas = todos(".horas span");
function mostrarHora() {
  const k = +hora.value;
  rostos.forEach((r, i) => r.classList.toggle("visivel", i === k));
  passos.forEach((p, i) => (p.hidden = i !== k));
  horas.forEach((h, i) => h.classList.toggle("agora", i === k));
  hora.style.setProperty("--p", k / 5);
  hora.setAttribute("aria-valuetext", passos[k].querySelector("h3").textContent);
}
mostrarHora();
let correndo = 0;
hora.addEventListener("input", () => {
  clearInterval(correndo);
  mostrarHora();
});
horas.forEach((h, i) =>
  h.addEventListener("click", () => {
    clearInterval(correndo);
    hora.value = i;
    mostrarHora();
  }),
);
const olho = new IntersectionObserver(
  ([e]) => {
    if (!e.isIntersecting) return;
    olho.disconnect();
    if (reduzir.matches) return;
    hora.value = 0;
    mostrarHora();
    correndo = setInterval(() => {
      hora.value = +hora.value + 1;
      mostrarHora();
      if (+hora.value === 5) clearInterval(correndo);
    }, 1300);
  },
  { threshold: 0.6 },
);
olho.observe(um(".rostos"));

// Problemas conhecidos: cada botão leva o boneco ao ângulo, à expressão ou ao movimento em que a falha aparece.
todos("[data-ver]").forEach((b) =>
  b.addEventListener("click", () => {
    const pedidos = b.dataset.ver.split(",").map((x) => x.split(":"));
    const ver = (detail) => dispatchEvent(new CustomEvent("ver", { detail }));
    ver();
    // o que ficou de outro pedido sai antes
    todos("#expressoes [aria-pressed=true]").forEach((x) => x.click());
    if (!pedidos.some(([k]) => k === "a")) um('[data-a="Parado"]')?.click();
    for (const [k, v] of pedidos) k === "v" ? ver(v) : um(`#mexa [data-${k}="${v}"]`)?.click();
    um("#palco").scrollIntoView({ block: "center", behavior: reduzir.matches ? "auto" : "smooth" });
  }),
);
