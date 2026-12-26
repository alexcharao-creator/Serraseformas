/* Serras & Formas — comportamentos comuns a todas as páginas.
   Sem dependências. Tudo continua funcionando sem JavaScript:
   "Buscar" leva à busca da Biblioteca, o menu do celular é um <details>
   e os diagramas ficam visíveis no próprio artigo. */
(function () {
  'use strict';
  /* Compatibilidade com páginas anteriores à atualização do rodapé. */
  var rodLinks = document.querySelector('.rodape .rod-links');
  if (rodLinks && !rodLinks.querySelector('.rod-topo')) {
    var topo = document.createElement('a');
    topo.className = 'rod-topo'; topo.href = '#'; topo.textContent = 'Voltar ao topo da página ↑';
    rodLinks.appendChild(topo);
  }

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

  /* Contato: preparar mensagem no dispositivo, sem transmitir dados ao site. */
  var contato = document.getElementById('contato-form');
  if (contato) {
    var canalContato = document.getElementById('ct-canal');
    var botaoContato = contato.querySelector('button[type=submit]');
    botaoContato.disabled = false;
    canalContato.addEventListener('change', function () {
      botaoContato.textContent = canalContato.value === 'whatsapp' ? 'Abrir WhatsApp para enviar →' : 'Abrir e-mail para enviar →';
    });
  }
  if (contato) contato.addEventListener('submit', function (ev) {
    ev.preventDefault();
    if (!contato.reportValidity()) return;
    var nome = document.getElementById('ct-nome').value.trim();
    var assunto = document.getElementById('ct-assunto').value;
    var mensagem = document.getElementById('ct-msg').value.trim();
    var canal = document.getElementById('ct-canal').value;
    if (!mensagem) { document.getElementById('ct-aviso').textContent = 'Escreva uma mensagem antes de continuar.'; document.getElementById('ct-msg').focus(); return; }
    var corpo = (nome ? 'Nome: ' + nome + '\n\n' : '') + mensagem;
    var aviso = document.getElementById('ct-aviso');
    aviso.textContent = 'Mensagem preparada. Revise e confirme o envio no aplicativo; o site não enviou nada.';
    var destino = canal === 'whatsapp' ? 'https://wa.me/5521992845525?text=' + encodeURIComponent('Serras & Formas — ' + assunto + '\n\n' + corpo) : 'mailto:alexcharao@gmail.com?subject=' + encodeURIComponent('Serras & Formas — ' + assunto) + '&body=' + encodeURIComponent(corpo);
    var link = document.createElement('a');
    link.href = destino;
    if (canal === 'whatsapp') { link.target = '_blank'; link.rel = 'noopener noreferrer'; }
    document.body.appendChild(link);
    link.click();
    link.remove();
  });

  /* ---- Diagramas: janela que abre com o desenho ajustado à tela; ampliar, reduzir e arrastar ---- */
  var svgs = Array.prototype.filter.call(document.querySelectorAll('.corpo figure svg'), function (s) {
    return !s.parentElement.closest('svg') && !s.closest('button');
  });
  var fotos = Array.from(document.querySelectorAll('.mast .capa img, .corpo figure img, main figure img')).filter(function (f) {
    return !f.closest('a,button,.video-yt,.manual') && (!f.hasAttribute('width') || Number(f.getAttribute('width')) >= 400);
  });
  if ((!svgs.length && !fotos.length) || typeof HTMLDialogElement !== 'function') return;
  var dlg = document.createElement('dialog');
  dlg.className = 'diagrama-janela';
  dlg.setAttribute('aria-label', 'Diagrama ampliado');
  dlg.innerHTML = '<div class="jan-topo"><span class="jan-tit"></span><div class="jan-ctl">' +
    '<button type="button" class="jan-z" data-z="menos" aria-label="Reduzir">−</button>' +
    '<output class="jan-nivel" aria-live="polite"></output>' +
    '<button type="button" class="jan-z" data-z="mais" aria-label="Ampliar">+</button>' +
    '<button type="button" data-z="ajustar">Ajustar</button>' +
    '<button type="button" class="jan-fechar">Fechar</button></div></div>' +
    '<div class="jan-rola" tabindex="0" aria-label="Diagrama: arraste para mover"><div class="jan-palco"></div></div>' +
    '<p class="jan-dica">Arraste para mover · + e − (ou dois dedos, ou Ctrl + roda) para ampliar e reduzir · Esc fecha</p>';
  document.body.appendChild(dlg);
  var rola = dlg.querySelector('.jan-rola'), palco = dlg.querySelector('.jan-palco'), nivel = dlg.querySelector('.jan-nivel');
  var atual = null, vbW = 760, vbH = 400, escala = 1, ajuste = 1, origem = null, ajustado = true;
  function medidas() { return { w: rola.clientWidth - 24, h: rola.clientHeight - 24 }; }
  function aplica(nova, fx, fy) {          // fx, fy: ponto da janela que fica parado ao ampliar
    var min = ajuste * 0.5, max = Math.max(ajuste * 6, 4);
    nova = Math.min(max, Math.max(min, nova));
    if (fx == null) { fx = rola.clientWidth / 2; fy = rola.clientHeight / 2; }
    var cx = (rola.scrollLeft + fx) / escala, cy = (rola.scrollTop + fy) / escala;
    escala = nova;
    atual.style.width = Math.round(vbW * escala) + 'px';
    atual.style.height = Math.round(vbH * escala) + 'px';
    rola.scrollLeft = cx * escala - fx; rola.scrollTop = cy * escala - fy;
    nivel.textContent = Math.round(escala / ajuste * 100) + '%';
    ajustado = Math.abs(escala - ajuste) < 0.001;
  }
  function ajustar() {
    var m = medidas();
    ajuste = Math.max(0.05, Math.min(m.w / vbW, m.h / vbH));
    escala = ajuste; aplica(ajuste); rola.scrollLeft = 0; rola.scrollTop = 0;
  }
  dlg.querySelector('.jan-ctl').addEventListener('click', function (ev) {
    var b = ev.target.closest('button'); if (!b) return;
    if (b.classList.contains('jan-fechar')) { dlg.close(); return; }
    if (b.dataset.z === 'mais') aplica(escala * 1.25);
    else if (b.dataset.z === 'menos') aplica(escala / 1.25);
    else if (b.dataset.z === 'ajustar') ajustar();
  });
  dlg.addEventListener('click', function (ev) { if (ev.target === dlg) dlg.close(); });
  dlg.addEventListener('close', function () { palco.replaceChildren(); if (origem) origem.focus({ preventScroll: true }); });
  dlg.addEventListener('keydown', function (ev) {
    if (ev.key === '+' || ev.key === '=') { aplica(escala * 1.25); ev.preventDefault(); }
    else if (ev.key === '-' || ev.key === '_') { aplica(escala / 1.25); ev.preventDefault(); }
    else if (ev.key === '0') { ajustar(); ev.preventDefault(); }
  });
  rola.addEventListener('wheel', function (ev) {          // Ctrl + roda e pinça do trackpad
    if (!ev.ctrlKey) return;
    ev.preventDefault();
    var r = rola.getBoundingClientRect();
    aplica(escala * Math.exp(-ev.deltaY * 0.01), ev.clientX - r.left, ev.clientY - r.top);
  }, { passive: false });
  // arrastar com o mouse; pinça com dois dedos
  var toques = {}, pinca = null, arrasto = null;
  rola.addEventListener('pointerdown', function (ev) {
    toques[ev.pointerId] = { x: ev.clientX, y: ev.clientY };
    var ids = Object.keys(toques);
    if (ids.length === 2) {
      var a = toques[ids[0]], b = toques[ids[1]], r = rola.getBoundingClientRect();
      pinca = { d: Math.hypot(a.x - b.x, a.y - b.y), e: escala, fx: (a.x + b.x) / 2 - r.left, fy: (a.y + b.y) / 2 - r.top };
      arrasto = null;
    } else if (ev.pointerType === 'mouse' && ev.button === 0) {
      arrasto = { x: ev.clientX, y: ev.clientY, l: rola.scrollLeft, t: rola.scrollTop };
      rola.classList.add('arrastando'); rola.setPointerCapture(ev.pointerId);
    }
  });
  rola.addEventListener('pointermove', function (ev) {
    if (toques[ev.pointerId]) toques[ev.pointerId] = { x: ev.clientX, y: ev.clientY };
    if (pinca) {
      var ids = Object.keys(toques); if (ids.length < 2) return;
      var a = toques[ids[0]], b = toques[ids[1]];
      aplica(pinca.e * Math.hypot(a.x - b.x, a.y - b.y) / pinca.d, pinca.fx, pinca.fy);
      ev.preventDefault();
    } else if (arrasto) {
      rola.scrollLeft = arrasto.l - (ev.clientX - arrasto.x);
      rola.scrollTop = arrasto.t - (ev.clientY - arrasto.y);
    }
  });
  function solta(ev) {
    delete toques[ev.pointerId];
    if (Object.keys(toques).length < 2) pinca = null;
    if (arrasto) { arrasto = null; rola.classList.remove('arrastando'); }
  }
  rola.addEventListener('pointerup', solta);
  rola.addEventListener('pointercancel', solta);
  window.addEventListener('resize', function () { if (dlg.open && ajustado) ajustar(); });

  function abrir(svg, i, botao) {
    var foto = svg.tagName === 'IMG';
    var copia = svg.cloneNode(true);
    dlg.setAttribute('aria-label', foto ? 'Imagem ampliada' : 'Diagrama ampliado');
    rola.setAttribute('aria-label', 'Arraste para mover a imagem');
    if (foto) {
      copia.removeAttribute('loading');
      copia.removeAttribute('sizes');
      copia.removeAttribute('srcset');
      copia.removeAttribute('class');
      copia.draggable = false;
    }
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
    if (foto) {
      vbW = Number(svg.getAttribute('width')) || svg.naturalWidth;
      vbH = Number(svg.getAttribute('height')) || svg.naturalHeight;
    } else if (vb && vb.width) { vbW = vb.width; vbH = vb.height; }
    else { var r = svg.getBoundingClientRect(); vbW = r.width || 760; vbH = r.height || 400; }
    copia.removeAttribute('width'); copia.removeAttribute('height');
    copia.style.maxWidth = 'none';
    palco.replaceChildren(copia);
    atual = copia;
    var fig = svg.closest('figure'), leg = fig && fig.querySelector('figcaption strong');
    dlg.querySelector('.jan-tit').textContent = foto ? svg.alt : (leg ? leg.textContent.replace(/\.$/, '') : (svg.getAttribute('aria-label') || 'Diagrama ampliado'));
    origem = botao;
    dlg.showModal();
    ajustar();
    dlg.querySelector('.jan-fechar').focus();
  }
  fotos.forEach(function (img, i) {
    var btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'sf-ampliar';
    btn.textContent = 'Ampliar imagem';
    btn.setAttribute('aria-label', 'Ampliar imagem · ' + img.alt);
    function mostrar() { abrir(img, i, btn); }
    img.classList.add('sf-foto');
    img.after(btn);
    img.addEventListener('click', mostrar);
    btn.addEventListener('click', mostrar);
    img.addEventListener('error', function () { btn.remove(); });
  });
  svgs.forEach(function (svg, i) {
    var btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'diagrama-abrir';
    btn.textContent = 'Ampliar diagrama';
    var nome = svg.getAttribute('aria-label');
    if (nome) btn.setAttribute('aria-label', 'Ampliar diagrama: ' + nome);
    var alvo = svg.parentElement.tagName === 'FIGURE' ? svg : svg.parentElement;   // diagramas dentro de um <div>
    alvo.after(btn);
    btn.addEventListener('click', function () { abrir(svg, i, btn); });
    svg.addEventListener('click', function () { abrir(svg, i, btn); });
  });
})();


// Estatísticas opcionais. Nenhum contato com o Google antes da escolha.
(function () {
  'use strict';
  if (location.hostname !== 'www.serraseformas.com.br' || document.querySelector('#sf-medicao')) return;
  const id = 'G-ZXP31382DD';
  const pref = 'sf-estatisticas-v1';
  function choice() {
    try {
      const stored = JSON.parse(localStorage.getItem(pref));
      if (stored && stored.until > Date.now()) return stored.allow;
    } catch (_) {}
  }
  const panel = document.createElement('aside');
  panel.id = 'sf-medicao';
  panel.setAttribute('aria-label', 'Privacidade e estatísticas');
  panel.style.cssText = 'position:fixed;z-index:9999;bottom:12px;left:12px;width:min(440px,calc(100% - 24px));box-sizing:border-box;max-height:65vh;overflow:auto;background:#fcfbf7;color:#292923;border:1px solid #c6a477;box-shadow:0 4px 20px #2929231f;padding:16px;font:14px/1.5 Inter, sans-serif;text-align:left';
  panel.innerHTML = '<strong>Estatísticas de leitura</strong><div style="margin:6px 0 12px">Com sua permissão, usamos cookies do Google Analytics para saber quais páginas você visita e quanto tempo passa nelas. Guardamos sua escolha por 180 dias. Você pode alterá-la no rodapé. <a href="https://policies.google.com/technologies/partner-sites?hl=pt-BR" target="_blank" rel="noopener noreferrer" style="color:#654831;text-decoration:underline">Como o Google usa os dados</a></div>';
  const manage = document.createElement('button');
  manage.type = 'button';
  manage.textContent = 'Preferências de cookies';
  manage.style.cssText = 'display:block;margin:0 auto;font:14px Inter,sans-serif;color:inherit;border:0;background:transparent;text-decoration:underline;cursor:pointer;padding:12px';
  (document.querySelector('footer .rod-links') || document.querySelector('footer') || document.body).append(manage);
  document.body.append(panel);
  const active = choice() === true;
  panel.hidden = choice() !== undefined;
  function stop() {
    window['ga-disable-' + id] = true;
    for (const pair of document.cookie.split(';')) {
      const name = pair.trim().split('=')[0];
      if (name === '_ga' || name === '_ga_' + id.slice(2)) {
        for (const attr of ['', ';domain=serraseformas.com.br', ';domain=www.serraseformas.com.br'])
          document.cookie = name + '=;Max-Age=0;path=/' + attr;
      }
    }
  }
  let started = false;
  function measure() {
    if (started) return;
    started = true;
    window['ga-disable-' + id] = false;
    window.dataLayer = window.dataLayer || [];
    function tag() { window.dataLayer.push(arguments); }
    tag('consent','default',{analytics_storage:'granted',ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied'});
    tag('js', new Date());
    tag('config',id,{cookie_expires:15552000,cookie_update:false,allow_google_signals:false,allow_ad_personalization_signals:false,
      page_location:location.origin + location.pathname,
      page_referrer:document.referrer ? new URL(document.referrer).origin : ''});
    const script = document.createElement('script');
    script.async = true;
    script.referrerPolicy = 'origin';
    script.src = 'https://www.googletagmanager.com/gtag/js?id=' + id;
    document.head.append(script);
  }
  for (const allow of [false,true]) {
    const button = document.createElement('button');
    button.type = 'button';
    button.textContent = allow ? 'Aceitar' : 'Recusar';
    button.style.cssText = 'width:48%;margin:0 1%;padding:10px 0;background:#654831;color:#fcfbf7;border:0;cursor:pointer;font:600 14px/1.6 Inter,sans-serif';
    button.onclick = function () {
      try { localStorage.setItem(pref, JSON.stringify({allow,until:Date.now()+180*86400000})); } catch (_) {}
      panel.hidden = true;
      if (allow) measure();
      else { stop(); if (started) location.reload(); }
    };
    panel.append(button);
  }
  manage.onclick = function () {
    panel.hidden = !panel.hidden;
    if (!panel.hidden) panel.querySelector('button').focus();
  };
  window.addEventListener('storage', function (e) {
    if ((e.key === pref || e.key === null) && choice() !== true && started) { stop(); location.reload(); }
  });
  if (active) measure();
  else stop();
})();

// Links de transparência nos rodapés de páginas publicadas anteriormente.
(() => {
  const footer = document.querySelector('footer.rodape nav[aria-label="Rodapé"]');
  if (!footer) return;
  for (const [href, label] of [['privacidade.html','Privacidade'],['politica-editorial.html','Política editorial']]) {
    if (footer.querySelector('a[href="' + href + '"]')) continue;
    const link = document.createElement('a');
    link.href = href;
    link.textContent = label;
    footer.append(link);
  }
})();

// Leitura e compartilhamento: sem conexões externas até o clique do leitor.
(function () {
  'use strict';
  var footer = document.querySelector('footer.rodape nav[aria-label="Rodapé"]');
  if (footer && !footer.querySelector('a[href="feed.xml"]')) {
    var rss = document.createElement('a');
    rss.href = 'feed.xml'; rss.textContent = 'RSS';
    rss.setAttribute('aria-label', 'Acompanhar novos artigos pelo RSS');
    footer.appendChild(rss);
  }
  if (!/^\/artigo-[^/]+\.html$/.test(location.pathname)) return;
  var article = document.querySelector('main article') || document.querySelector('main');
  if (!article || article.querySelector('.sf-compartilhar')) return;
  var title = article.querySelector('h1');
  if (!title) return;
  var url;
  try {
    var canon = document.querySelector('link[rel="canonical"]');
    url = new URL(canon ? canon.href : location.pathname, location.href);
    if (url.origin !== location.origin) url = new URL(location.pathname, location.origin);
    url.search = ''; url.hash = '';
  } catch (_) { return; }
  var box = document.createElement('aside');
  box.className = 'sf-compartilhar';
  box.setAttribute('aria-label', 'Compartilhar artigo');
  var label = document.createElement('strong');
  label.textContent = 'Compartilhe com quem gosta de marcenaria';
  var actions = document.createElement('div'); actions.className = 'sf-share-actions';
  var status = document.createElement('p'); status.className = 'sf-share-status'; status.setAttribute('role', 'status');
  function button(label, fn) {
    var btn = document.createElement('button'); btn.type = 'button'; btn.textContent = label;
    btn.addEventListener('click', fn); actions.appendChild(btn); return btn;
  }
  function manualCopy() {
    var input = box.querySelector('.sf-share-fallback');
    if (!input) {
      input = document.createElement('input'); input.className = 'sf-share-fallback';
      input.readOnly = true; input.value = url.href; input.setAttribute('aria-label', 'Endereço do artigo para copiar');
      box.appendChild(input);
    }
    input.focus(); input.select();
    status.textContent = 'Selecione e copie o endereço do artigo.';
  }
  button('Copiar link', function () {
    if (!navigator.clipboard || !navigator.clipboard.writeText) { manualCopy(); return; }
    navigator.clipboard.writeText(url.href).then(function () { status.textContent = 'Link copiado.'; }, manualCopy);
  });
  var whatsapp = document.createElement('a');
  whatsapp.href = 'https://wa.me/?text=' + encodeURIComponent(title.textContent.trim() + '\n' + url.href);
  whatsapp.textContent = 'WhatsApp'; whatsapp.target = '_blank'; whatsapp.rel = 'noopener noreferrer';
  actions.appendChild(whatsapp);
  if (typeof navigator.share === 'function') button('Compartilhar', function () {
    navigator.share({title: title.textContent.trim(), url: url.href}).catch(function (err) {
      if (err.name !== 'AbortError') manualCopy();
    });
  });
  box.append(label, actions, status);
  var anchor = article.querySelector('aside.leia-tambem, p.voltar, nav.vizinhos');
  if (anchor) anchor.before(box); else (article.querySelector('.corpo') || article).appendChild(box);
})();
