const botoes = document.querySelectorAll('[data-angulo]');
const origem = document.querySelector('select');
const quadro = document.querySelector('.quadro');
const atual = document.querySelector('#atual');
const referencia = document.querySelector('#referencia');
const faixa = document.querySelector('input');
let angulo = '0';

// Mesmo recorte da prancha da Fight. Centros na ficha de 1000 px de largura.
const centros = { 0: 144, 35: 381, 90: 614 };
const escala = 82.9 / 120.1;

function mostrar() {
  const ficha = origem.value === 'ficha';
  atual.src = 'f177-' + angulo + '.png';
  referencia.src = ficha ? '../modelo/fight/ficha.png' : origem.value + '-' + angulo + '.png';
  referencia.alt = origem.selectedOptions[0].textContent;
  referencia.classList.toggle('modelo', !ficha);
  referencia.style.width = ficha ? 1000 * escala + '%' : '';
  referencia.style.left = ficha ? 50 - centros[angulo] * escala + '%' : '';
  referencia.style.top = ficha ? 50 - 69 * escala + '%' : '';
  for (const botao of botoes) {
    botao.setAttribute('aria-pressed', String(botao.dataset.angulo === angulo));
  }
}

for (const botao of botoes) {
  botao.addEventListener('click', () => {
    angulo = botao.dataset.angulo;
    mostrar();
  });
}
origem.addEventListener('change', mostrar);
function dividir() {
  quadro.style.setProperty('--corte', faixa.value + '%');
}
faixa.addEventListener('input', dividir);
mostrar();
dividir();
document.querySelector('#interativo').hidden = false;
