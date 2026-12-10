/* Serras & Formas — comportamentos comuns a todas as páginas.
   Sem dependências. Tudo continua funcionando sem JavaScript:
   "Buscar" leva à busca da Biblioteca, o menu do celular é um <details>
   e os diagramas ficam visíveis no próprio artigo. */
(function () {
  'use strict';

  /* ---- Buscar: abre a busca do cabeçalho (usa a busca real da Biblioteca) ---- */
  var form = document.getElementById('busca-topo');
  function abrirBusca(ev) {
    var q = document.getElementById('q');            // já estamos na Biblioteca
    if (q) { ev.preventDefault(); q.focus(); q.scrollIntoView({ block: 'center' }); return; }
    if (!form) return;
    ev.preventDefault();
    form.hidden = !form.hidden;
    var menu = document.querySelector('.menu-movel details[open]');
    if (menu) menu.open = false;
    if (!form.hidden) form.querySelector('input').focus();
  }
  document.querySelectorAll('a.buscar').forEach(function (a) { a.addEventListener('click', abrirBusca); });

  /* ---- Menu do celular: fecha com Esc ou ao tocar fora ---- */
  var mais = document.querySelector('.menu-movel details');
  document.addEventListener('keydown', function (ev) {
    if (ev.key !== 'Escape') return;
    if (mais && mais.open) { mais.open = false; mais.querySelector('summary').focus(); }
    if (form && !form.hidden && form.contains(document.activeElement)) { form.hidden = true; }
  });
  document.addEventListener('click', function (ev) {
    if (mais && mais.open && !mais.contains(ev.target)) mais.open = false;
  });

  /* ---- Sumário do celular: fecha depois de escolher a seção ---- */
  document.querySelectorAll('.sumario-movel a').forEach(function (a) {
    a.addEventListener('click', function () { a.closest('details').open = false; });
  });

  /* ---- Tabelas: aviso de rolagem só quando a tabela não cabe ---- */
  function marcarTabelas() {
    document.querySelectorAll('.tabela-rola').forEach(function (t) {
      var dica = t.previousElementSibling;
      var rola = t.scrollWidth > t.clientWidth + 2;
      if (dica && dica.classList.contains('tabela-dica')) dica.classList.toggle('ver', rola);
    });
  }
  marcarTabelas();
  window.addEventListener('resize', marcarTabelas);

  /* ---- Diagramas: ampliar numa janela, voltar ao mesmo ponto da leitura ---- */
  var svgs = document.querySelectorAll('.corpo figure svg');
  if (!svgs.length || typeof HTMLDialogElement !== 'function') return;
  var dlg = document.createElement('dialog');
  dlg.className = 'diagrama-janela';
  dlg.setAttribute('aria-label', 'Diagrama ampliado');
  dlg.innerHTML = '<div class="jan-topo"><span>Diagrama ampliado · deslize para os lados</span>' +
    '<button type="button" class="jan-fechar">Fechar</button></div><div class="jan-rola" tabindex="0"></div>';
  document.body.appendChild(dlg);
  var origem = null;
  dlg.querySelector('.jan-fechar').addEventListener('click', function () { dlg.close(); });
  dlg.addEventListener('click', function (ev) { if (ev.target === dlg) dlg.close(); });
  dlg.addEventListener('close', function () { if (origem) origem.focus({ preventScroll: true }); });
  svgs.forEach(function (svg, i) {
    var btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'diagrama-abrir';
    btn.textContent = 'Ampliar diagrama';
    var nome = svg.getAttribute('aria-label');
    if (nome) btn.setAttribute('aria-label', 'Ampliar diagrama: ' + nome);
    svg.after(btn);
    btn.addEventListener('click', function () {
      var copia = svg.cloneNode(true);
      // ids únicos dentro da cópia (marcadores, gradientes, máscaras)
      copia.querySelectorAll('[id]').forEach(function (el) {
        var velho = el.id, novo = 'amp' + i + '-' + velho;
        el.id = novo;
        copia.querySelectorAll('*').forEach(function (n) {
          Array.prototype.forEach.call(n.attributes, function (at) {
            if (at.value.indexOf('url(#' + velho + ')') > -1) n.setAttribute(at.name, at.value.split('url(#' + velho + ')').join('url(#' + novo + ')'));
            else if (at.value === '#' + velho) n.setAttribute(at.name, '#' + novo);
          });
        });
      });
      var vb = svg.viewBox && svg.viewBox.baseVal;
      var larg = vb && vb.width ? Math.min(Math.max(vb.width * 1.8, 640), 1100) : 760;
      copia.style.width = larg + 'px';
      copia.removeAttribute('width'); copia.removeAttribute('height');
      dlg.querySelector('.jan-rola').replaceChildren(copia);
      origem = btn;
      dlg.showModal();
      dlg.querySelector('.jan-fechar').focus();
    });
  });
})();
