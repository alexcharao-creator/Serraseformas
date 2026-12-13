// Se o servidor de uma escola não entregar a foto, mostrar um encaixe identificado.
const vistas = [...document.querySelectorAll('img.escola-foto')];
const disponiveis = Array.from({length:16}, (_,i)=>i).filter(i=>i!==14);
for (const foto of vistas) {
  function alternativa() {
    if (!foto.isConnected) return;
    const i = disponiveis.shift();
    if (i === undefined) { foto.remove(); return; }
    const pos = n => (n*1.025+.0125)*100/3.1+'%';
    const detalhe = document.createElement('span');
    detalhe.className = 'escola-foto escola-encaixe';
    detalhe.style.setProperty('--x',pos(i%4));
    detalhe.style.setProperty('--y',pos(Math.floor(i/4)));
    detalhe.setAttribute('role','img');
    detalhe.setAttribute('aria-label','Encaixe em madeira ilustrado por IA');
    detalhe.title = 'Ilustração de encaixe por IA';
    foto.replaceWith(detalhe);
  }
  foto.addEventListener('error', alternativa, {once:true});
  if (foto.complete && !foto.naturalWidth) alternativa();
}
