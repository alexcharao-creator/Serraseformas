#!/usr/bin/env python3
"""Gera o site estático Serras & Formas a partir de _fonte/*.json.
Uso (na raiz do repositório): python3 _fonte/gerar.py [--dominio https://www.serraseformas.com.br]
As páginas são escritas na raiz do repositório; a pasta media/ é mantida como está."""
import json, re, sys, os, shutil, html, math, unicodedata
from urllib.parse import quote_plus

args = sys.argv[1:]
FONTE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(FONTE)
SEM_VIDEOS = "--sem-videos" in args
DOM = args[args.index("--dominio") + 1] if "--dominio" in args else "https://www.serraseformas.com.br"
ler = lambda n: json.load(open(os.path.join(FONTE, n + ".json"), encoding="utf-8"))
A = sorted(ler("artigos"), key=lambda a: a["data"], reverse=True)  # sort estável: mantém a ordem do arquivo nos empates
R, F = ler("referencias"), ler("fotos")
sys.path.insert(0, FONTE)
import xiloteca
xiloteca.SEC_ARTIGO = {f"artigo-{a['slug']}.html": a["secao"] for a in A}

SECOES = [
 ("afiacao","Afiação","Pedras, ângulos e métodos para um fio que entra na fibra sem esforço."),
 ("ferramentas","Ferramentas manuais","Uma a uma: anatomia, escolha, uso e cuidado de cada ferramenta."),
 ("maquinas","Máquinas","Regulagem, manutenção e segurança das máquinas estacionárias."),
 ("encaixes","Técnicas e encaixes","Espiga e furo, rabo de andorinha, sashimono e outras uniões."),
 ("madeiras","Madeiras","Espécies brasileiras e estrangeiras, com nome científico, secagem e madeira de demolição."),
 ("acabamento","Acabamento","Lixas, óleos, ceras e vernizes: quando a madeira revela o seu desenho."),
 ("oficina","Oficina","Bancadas, gabaritos, acessórios e máquinas feitas em casa."),
 ("projetos","Projetos","Peças construídas e projetos em andamento, com medidas."),
 ("traducoes","Traduções","Artigos clássicos e atuais vertidos do inglês para o português."),
 ("formacao","Formação","Escolas e cursos presenciais, no Brasil e no exterior: onde ir para ter aula."),
 ("historia","História","A origem das ferramentas, dos fabricantes e dos ofícios: séculos de bancada."),
 ("glossario","Glossário","Vocabulário da marcenaria em português e inglês."),
 ("mestres","Mestres e leituras","Perfis de marceneiros, autores e canais, e resenhas de livros."),
]
SEC = {s[0]: s for s in SECOES}
BANCADA = ["afiacao","ferramentas","maquinas","encaixes","madeiras","acabamento","oficina","projetos"]
MESES = "janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split()
e = lambda s: html.escape(str(s), quote=True)
sem_tags = lambda h: re.sub(r"<[^>]+>", " ", h)
def minutos(a): return max(1, round(len(sem_tags(a["corpo"]).split()) / 200))
def data_br(s): y, m, dd = map(int, s.split("-")); return f"{dd} de {MESES[m-1]} de {y}"
def plural(n, s, p): return f"{n} {s if n == 1 else p}"
def conta(sid): return sum(1 for a in A if a["secao"] == sid) + (1 if sid == "formacao" else 0)
def pag_artigo(a): return f"artigo-{a['slug']}.html"
def pag_secao(sid): return f"secao-{sid}.html"
def norm(s): return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn").lower()

# ---- estilo, símbolos e script das tabelas ----
css = open(os.path.join(FONTE, "estilo.css"), encoding="utf-8").read()
css += "\n.lista a{color:inherit}.sr{position:absolute;left:-9999px}\n.grade .grupo{grid-column:1/-1;margin:0;padding:14px 22px 10px;background:var(--bg);font:600 12px/1.2 system-ui,sans-serif;letter-spacing:.08em;text-transform:uppercase;color:var(--mata)}\n.ref-cat{margin:44px 0 6px;scroll-margin-top:90px}.ref-cat>h2{font-size:30px}.ref-cat>p{color:var(--muted);margin:4px 0 18px}.ref-grupo h3{font-size:19px;margin:22px 0 10px;font-weight:400}\n.corpo figure.foto img{max-height:560px;background:#fff;object-fit:contain}.corpo figure.foto figcaption strong{color:var(--ink,#1d2a22)}.corpo .credito{display:block;font-size:12px;margin-top:4px;opacity:.85}.corpo .credito a{color:inherit}.corpo .par.fotos2{align-items:start}.corpo .par.fotos2 img{aspect-ratio:auto;max-height:420px;object-fit:contain}.corpo .ver-museu{border:1px dashed var(--line);border-radius:10px;padding:14px 18px;margin:20px 0;background:var(--card)}.corpo .ver-museu p{margin:4px 0;font-size:15px}.corpo .ver-museu .vm-t{font-weight:600}@media(max-width:600px){.corpo .par.fotos2{grid-template-columns:1fr}}\n"
css += open(os.path.join(FONTE, "inicio.css"), encoding="utf-8").read()
simbolos = '<svg width="0" height="0" style="position:absolute" aria-hidden="true"><symbol id="lupa" viewBox="0 0 20 20"><circle cx="8.5" cy="8.5" r="6" fill="none" stroke="currentColor" stroke-width="2"/><path d="M13 13l5 5" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></symbol></svg>'
stack_js = """<script>new MutationObserver(()=>{for(const c of document.querySelectorAll('.stack td:not([data-l])')){let i=0,p=c;while(p=p.previousElementSibling)i+=p.colSpan;c.dataset.l=c.closest('table').rows[0].cells[i]?.textContent||''}}).observe(document,{childList:true,subtree:true})</script>"""
ESCOLAS, PAUTAS = ler("escolas"), ler("pautas")
ASSINATURA = open(os.path.join(FONTE, "assinatura.svg"), encoding="utf-8").read()

MARCA = " — Serras & Formas"
def titulo_seo(t):
    return t[:-len(MARCA)] if t.endswith(MARCA) and len(t) > 62 else t
def desc_seo(d, n=155):
    d = re.sub(r"\s+", " ", sem_tags(html.unescape(d))).strip()
    if len(d) <= n: return d
    frases, out = re.split(r"(?<=[.!?])\s+", d), ""
    for f in frases:
        if len(out) + len(f) + 1 > n: break
        out = (out + " " + f).strip()
    if len(out) >= 90: return out
    return d[:n - 1].rsplit(" ", 1)[0].rstrip(",;:") + "…"
def url_abs(u):
    return u if not u or re.match(r"https?://", u) else DOM.rstrip("/") + "/" + u.lstrip("/")
def pagina(nome, titulo, descricao, corpo, ativo="", imagem="media/logo-serras-formas.webp", tipo="website", ld=None, publicado=None):
    def item(href, rot, k):
        cur = ' aria-current="page"' if k == ativo else ""
        return f'<a href="{href}"{cur}>{rot}</a>'
    nav = item("index.html","Início","inicio") + item("biblioteca.html","Biblioteca","biblioteca") + item("escolas.html","Escolas e cursos","cursos") + item("referencias.html","Referências","referencias") + item("galeria.html","Galeria","galeria")
    url = DOM.rstrip("/") + "/" + ("" if nome == "index.html" else nome)
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titulo_seo(titulo))}</title>
<meta name="description" content="{e(desc_seo(descricao))}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="google-site-verification" content="gIDhWt_2H_TGv1tY9i73rjH0lJe2ZNy08E8XJ0AUv8Q" />
<link rel="canonical" href="{e(url)}">
<meta property="og:type" content="{tipo}"><meta property="og:url" content="{e(url)}"><meta property="og:site_name" content="Serras & Formas">
<meta property="og:title" content="{e(titulo_seo(titulo))}"><meta property="og:description" content="{e(desc_seo(descricao))}">
<meta property="og:image" content="{e(url_abs(imagem))}"><meta name="twitter:card" content="summary_large_image">{f'<meta property="article:published_time" content="{publicado}">' if publicado else ""}
<meta property="og:locale" content="pt_BR">
{"".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in (ld or []))}
<link rel="icon" href="media/favicon.png" type="image/png">
<link rel="stylesheet" href="style.css">
{'<script src="fotos.js"></script>' if re.search(r'<img[^>]+src="https?://', corpo) else ""}
{stack_js}
</head>
<body>
{simbolos}
<header class="top"><div class="wrap">
<a class="marca" href="index.html" aria-label="Serras &amp; Formas, página inicial"><img src="media/logo-96.png" alt="" width="38" height="38"><span class="tit"><b>Serras <em>&amp;</em> Formas</b><small>Artigos e técnicas de marcenaria</small></span></a>
<nav class="menu" aria-label="Principal">{nav}</nav>
</div></header>
<main id="app">
{corpo}
</main>
<footer><div class="wrap"><div class="rod"><img src="media/logo-96.png" alt="Logotipo Serras &amp; Formas" width="64" height="64"><div><b>Serras &amp; Formas</b><small>Marcenaria • Projetos • Técnicas · Petrópolis, Serra Fluminense</small><small>Um projeto pessoal de compartilhamento de conhecimento, por</small>{ASSINATURA}</div></div><span>{plural(len(A),"artigo","artigos")} no acervo · <a href="index.html#seguranca">Segurança</a></span></div></footer>
</body>
</html>
"""

_pagina_base = pagina
def pagina(nome, *a, **k):
    h = _pagina_base(nome, *a, **k)
    return h.replace("<body>", '<body class="inicio2">', 1) if nome == "index.html" else xiloteca.decorar(nome, h)

def miniatura(a):
    u = foto_de(a)
    return u.replace("/960px-", "/330px-") if "thumb.wikimedia.org" in u else u
def item_lista(a, foto=False):
    s = SEC[a["secao"]][1]
    mini = f'<img class="mini" src="{miniatura(a)}" alt="" loading="lazy">' if foto else ""
    return f'<li data-s="{a["secao"]}"><a href="{pag_artigo(a)}">{mini}<h3>{e(a["titulo"])}</h3><p>{e(a["resumo"])}</p><span class="meta"><b>{e(s)}</b>{e(a["tipo"])} · {minutos(a)} min</span></a></li>'

def link_ref(it): return it.get("u") or ("https://www.youtube.com/results?search_query=" + quote_plus(it["yt"]))
def onde(it):
    if not it.get("u"): return "Abrir no YouTube"
    return re.sub(r"^https?://(www\.)?", "", it["u"]).rstrip("/").split("/")[0]

def ajusta_corpo(h):
    """Troca vídeos por capa clicável na versão sem vídeos e marca as tabelas para o celular."""
    if SEM_VIDEOS:
        def troca(m):
            poster = re.search(r'poster="([^"]+)"', m.group(0)).group(1)
            return f'<img src="{poster}" alt="Quadro do vídeo" loading="lazy">'
        h = re.sub(r"<video[^>]*></video>", troca, h)
        h = h.replace("<figcaption>Vídeo da oficina:", "<figcaption>Vídeo da oficina (em breve no canal):")
    return ligar_marcas(h)

MARCAS_LINK = {"Lie-Nielsen": "eua", "Stanley": "eua", "Starrett": "eua", "Benchcrafted": "eua", "Veritas": "canada", "Lee Valley": "canada",
               "Vonder": "brasil", "Tramontina": "brasil", "Makita": "japao", "Festool": "alemanha", "Narex": "republica-tcheca"}
def ligar_marcas(h):
    """Liga a primeira menção de cada marca ao guia de fabricantes, só em texto corrido (fora de links, títulos, legendas e SVG)."""
    feitas, saida, dentro = set(), [], []
    for parte in re.split(r"(<[^>]+>)", h):
        if parte.startswith("<"):
            m = re.match(r"<(/?)([a-zA-Z0-9]+)", parte)
            if m and m.group(2).lower() in ("a", "h1", "h2", "h3", "figcaption", "svg", "script", "style", "button"):
                if m.group(1): 
                    if dentro: dentro.pop()
                elif not parte.endswith("/>"): dentro.append(m.group(2))
            saida.append(parte); continue
        if not dentro:
            for n, pid in MARCAS_LINK.items():
                if n in feitas: continue
                mm = re.search(r"\b" + re.escape(n) + r"\b", parte)
                if mm:
                    parte = parte[:mm.start()] + f'<a class="marca" href="fabricantes.html#{pid}">{n}</a>' + parte[mm.end():]
                    feitas.add(n)
        saida.append(parte)
    return "".join(saida)

os.makedirs(OUT, exist_ok=True)
w = lambda nome, txt: open(os.path.join(OUT, nome), "w", encoding="utf-8").write(txt)
w("style.css", css + xiloteca.CSS)
shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fotos.js"), os.path.join(OUT, "fotos.js"))

# ---- início ----
oficina = next((a for a in A if a["slug"] == "como-montar-sua-oficina"), A[0])
def foto_de(a):
    if a.get("capa"): return a["capa"]
    if a["slug"] == "como-montar-sua-oficina": return "media/oficina-desengrosso-entrada.webp"
    imgs = re.findall(r'<img src="([^"]+)"', a["corpo"])
    return next((u for u in imgs if not u.lower().endswith(".png")), imgs[0] if imgs else "media/pedra-itaipava.webp")
# ---- início (estrutura "portal por assunto", dez/2026) ----
CARTA = [
 "Já procurou como afiar um formão, regular uma plaina ou escolher a lixa certa e só encontrou respostas em inglês, dispersas em vídeos soltos? Pois o melhor da marcenaria repousa em livros, manuais e revistas de outros idiomas.",
 "Para devolver à bancada o tempo gasto garimpando a internet, criei o Serras &amp; Formas, uma biblioteca de guias práticos, projetos, estudos de ferramentas e traduções comentadas, escritos em português e sempre com as fontes.",
 "Sou um entusiasta, com uma pequena oficina na serra de Petrópolis, entre o perfume do cedro e o chiado da plaina. Não sou profissional… mas anoto, com todo o rigor, o que aprendo, para que a sua próxima peça saia melhor.",
]
MOSAICO = [  # (seção, imagem, resumo curto, estilo extra da imagem)
 ("oficina", "media/oficina-vista-fundo.webp", "Layout, bancada, organização", ""),
 ("ferramentas", "media/plaina-stanley-morito.webp", "Plainas, formões, graminhos", "object-position:center 40%"),
 ("maquinas", "media/guias-serra-frente.jpg", "Serra de fita, regulagens", ""),
 ("encaixes", "media/cunhas-espiga-passante.webp", "Espiga, furo, rabo de andorinha", "object-position:center 55%"),
 ("madeiras", "media/madeiras-secao-tronco.svg", "Escolher, secar, armazenar", "object-fit:contain;object-position:center 18%;background:#1b4136"),
 ("afiacao", "media/gabarito-veritas-mk2.webp", "Pedras, ângulos e escolas", ""),
 ("acabamento", "media/maquete-graos-lixa.webp", "Lixas, óleos e sequências", ""),
 ("projetos", "media/mini-cadeira-cunhas.webp", "Mesas, tábuas, cadeiras", "object-position:center 72%;transform:scale(1.35);transform-origin:60% 62%"),
]
LER = ["mestres", "historia", "formacao", "traducoes", "glossario"]
LER_DESC = {"mestres": "Perfis de marceneiros, autores e livros", "historia": "Design, ferramentas e tradições",
            "formacao": "Escolas presenciais no Brasil e no mundo", "traducoes": "Textos clássicos em português",
            "glossario": "Vocabulário português–inglês"}
def tile(sid, img, res, est, grande=False):
    n = conta(sid)
    return (f'<a href="{pag_secao(sid)}"{" class=\"grande\"" if grande else ""}><img src="{img}" alt="{e(SEC[sid][1])}: {e(res)}" loading="eager"{f" style=\"{est}\"" if est else ""}>'
            f'<div><h3>{SEC[sid][1]}</h3><span>{plural(n, "artigo", "artigos")} · {res}</span></div></a>')
mosaico = "".join(tile(*m, grande=(i == 0)) for i, m in enumerate(MOSAICO))
mosaico += ('<a href="biblioteca.html" class="todos"><img src="media/estojo-formoes-narex.webp" alt="Estojo com jogo de formões" style="object-position:left 40%">'
            f'<div><h3>Todos os {len(SECOES)} assuntos →</h3><span>Biblioteca completa</span></div></a>')
def cartao_artigo(a, resumo=True):
    p = f"<p>{e(a['resumo'][:130].rsplit(' ', 1)[0])}…</p>" if resumo and len(a["resumo"]) > 130 else (f"<p>{e(a['resumo'])}</p>" if resumo else "")
    return (f'<a class="cartao" href="{pag_artigo(a)}"><img src="{foto_de(a)}" alt="{e(a["titulo"])}" loading="lazy"><div>'
            f'<span class="meta"><b>{e(SEC[a["secao"]][1])}</b>{e(a["tipo"])} · {minutos(a)} min</span><h3>{e(a["titulo"])}</h3>{p}</div></a>')
GUIAS = ["como-montar-sua-oficina", "plainas-de-metal-guia", "regulagem-serra-de-fita", "afiacao-metodo-morito", "graminho-tipos-uso-e-exercicios", "cinco-exercicios-plaina", "espiga-e-furo", "escolher-armazenar-madeira"]
POR = {a["slug"]: a for a in A}
guias = [POR[g] for g in GUIAS if g in POR]
pautas = "".join(f'<li><small>{e(x["s"])} · {e(x["st"])}</small><b>{e(x["t"])}</b><span>{e(x["d"])}</span></li>' for x in PAUTAS)
bloco_pautas = (f'<section class="band faixa-clara"><div class="wrap"><span class="eyebrow">Próximos artigos</span><h2>Em preparação</h2><p class="contagem" style="margin-bottom:18px">Pautas planejadas, ainda não publicadas.</p><ul class="pautas">{pautas}</ul></div></section>') if PAUTAS else ""
escolas_li = "".join(f'<li><a href="{e(x["u"]) if x["u"] else "escolas.html"}"{" target=\"_blank\" rel=\"noopener\"" if x["u"] else ""}><b>{e(x["nome"])}</b><span>{e(x["local"])}</span></a></li>' for x in ESCOLAS[:9])
inicio = f"""<section class="portal">
 <div class="esq"><span class="eyebrow">Biblioteca de marcenaria em português</span>
  <h1>Do tronco à peça fina: aprenda a técnica, escolha o assunto.</h1>
  <p class="sub">Guias, ferramentas, encaixes, madeiras e os grandes mestres, escritos numa pequena oficina na serra de Petrópolis, sempre com as fontes.</p>
  <form class="busca" role="search" action="biblioteca.html" method="get"><svg aria-hidden="true"><use href="#lupa"/></svg><label class="sr" for="q-inicio">Buscar no acervo</label><input id="q-inicio" name="q" type="search" placeholder="O que você quer aprender? Afiação, plaina, encaixe…" autocomplete="off"></form>
  <figure class="mestre"><img src="media/morito-curso-capa.jpg" alt="Alexandre Charão com o mestre Morito Ebine" width="901" height="901">
   <figcaption><p><b>Com o mestre Morito Ebine</b>, no curso de afiação e lixamento a óleo. Aqui eu registro o que aprendo com quem ensina de verdade.</p>
   <div class="nums"><div><b>{len(A)}</b><span>artigos</span></div><div><b>{len(SECOES)}</b><span>assuntos</span></div><div><b>{len(ESCOLAS)}</b><span>escolas no Brasil</span></div></div></figcaption></figure>
 </div>
 <nav class="mosaico" aria-label="Assuntos">{mosaico}</nav>
</section>

<section class="faixa-inicio"><div class="wrap">
 <div class="tb"><div><span class="eyebrow">Novidades</span><h2>Novos no acervo</h2></div><a href="biblioteca.html">Ver todas as publicações →</a></div>
 <div class="cartoes">{"".join(cartao_artigo(a) for a in A[:4])}</div>
</div></section>

<section class="faixa-inicio" style="padding-top:0"><div class="wrap">
 <div class="tb"><div><span class="eyebrow">Para ler e aprender</span><h2>Além da bancada</h2></div><a href="referencias.html">Referências: canais, sites e livros →</a></div>
 <div class="ler">{"".join(f'<a href="{pag_secao(s)}"><b>{plural(conta(s), "artigo", "artigos")}</b><h3>{SEC[s][1]}</h3><p>{LER_DESC[s]}</p></a>' for s in LER)}</div>
</div></section>

<section class="carta-serra" id="sobre"><div class="wrap">
 <figure><img src="media/plaina-bancada-oficina.webp" alt="Plaina na bancada da oficina" loading="lazy"></figure>
 <div class="txt"><span class="eyebrow">Por que este site existe</span><h2>Um caderno aberto de marcenaria</h2>
 {"".join(f"<p>{p}</p>" for p in CARTA)}
 <div class="assina">{ASSINATURA}<span>Petrópolis, Serra Fluminense</span></div></div>
</div></section>

<section class="faixa-inicio"><div class="wrap">
 <div class="tb"><div><span class="eyebrow">Por onde começar</span><h2>Guias essenciais</h2></div><a href="biblioteca.html">Todos os guias →</a></div>
 <div class="cartoes">{"".join(cartao_artigo(a) for a in guias)}</div>
</div></section>

{bloco_pautas}

<section class="escolas-inicio" id="cursos"><div class="wrap">
 <figure><img src="media/morito-retrato-plaina.webp" alt="Morito Ebine aplainando na bancada do seu ateliê" loading="lazy"><figcaption>O mestre Morito Ebine na bancada do seu ateliê. Foto: Rafael Mollica.</figcaption></figure>
 <div><div class="tb"><div><span class="eyebrow">Formação presencial</span><h2>Escolas e cursos</h2></div><a href="escolas.html">Ver as {len(ESCOLAS)} escolas no Brasil →</a></div>
  <p>Nenhum livro, nenhum vídeo substitui a mão de um mestre corrigindo a sua. Minha recomendação mais importante para quem começa: <strong>procure aulas práticas com orientação de profissionais</strong>.</p>
  <ul class="lst">{escolas_li}</ul>
  <p class="ext">No exterior: <a href="artigo-escolas-de-marcenaria-eua.html">Estados Unidos</a>, <a href="artigo-escolas-de-marcenaria-canada.html">Canadá</a>, <a href="artigo-escolas-de-marcenaria-reino-unido.html">Inglaterra e Escócia</a>, <a href="artigo-escolas-de-marcenaria-franca.html">França</a>, <a href="artigo-escolas-de-marcenaria-espanha.html">Espanha</a> e <a href="artigo-escolas-de-marcenaria-pelo-mundo.html">pelo mundo</a> · <a href="fabricantes.html">Quem faz as ferramentas?</a></p>
 </div>
</div></section>

<section class="band seguranca" id="seguranca"><div class="wrap">
<span class="eyebrow">Antes de começar</span><h2>Segurança em primeiro lugar</h2>
<p>A lâmina que corta a madeira não distingue a fibra do dedo. Ferramentas afiadas, máquinas de alta rotação e a poeira fina pedem respeito.</p>
<p>Este site reúne estudos e experiência pessoal: não substitui cursos presenciais, manuais dos fabricantes nem a orientação de profissionais. Cada leitor responde pelos riscos que assume.</p>
<p>Antes de ligar uma máquina, faça um curso, conheça cada equipamento e use a proteção adequada. A segurança também é parte da arte.</p>
<p class="creditos-inicio">Fotos do curso no Estúdio de Móveis Morito Ebine: Rafael Mollica. Gabarito Veritas Mk.II: Lee Valley Tools.</p>
</div></section>"""

LD_SITE = {"@context": "https://schema.org", "@type": "WebSite", "name": "Serras & Formas", "url": DOM.rstrip("/") + "/", "inLanguage": "pt-BR",
  "description": "Biblioteca de marcenaria em português: técnicas, ferramentas manuais, afiação, encaixes, madeiras e mestres.",
  "potentialAction": {"@type": "SearchAction", "target": DOM.rstrip("/") + "/biblioteca.html?q={search_term_string}", "query-input": "required name=search_term_string"}}
w("index.html", pagina("index.html", "Serras & Formas: marcenaria em português, técnicas e ferramentas",
  "Biblioteca de marcenaria em português: afiação, ferramentas manuais, encaixes, madeiras brasileiras, máquinas e grandes mestres, sempre com as fontes.",
  inicio, "inicio", imagem="media/plaina-stanley-morito.webp", ld=[LD_SITE]))

# ---- biblioteca (lista completa + busca no navegador) ----
indice = [{"s": a["secao"], "t": norm(a["titulo"] + " " + a["resumo"] + " " + sem_tags(a["corpo"]))} for a in A]
chips = '<button type="button" data-s="" aria-pressed="true">Todas</button>' + "".join(f'<button type="button" data-s="{sid}" aria-pressed="false">{nome}</button>' for sid, nome, _ in SECOES if conta(sid))
bib = f"""<div class="wrap">
<div class="cabeca"><h1>Biblioteca</h1><p>Todo o acervo, do mais recente ao mais antigo, como as tábuas de uma pilha bem organizada. Busque por palavra ou filtre por seção.</p></div>
<div class="filtro"><svg aria-hidden="true"><use href="#lupa"/></svg><label class="sr" for="q">Buscar no acervo</label><input id="q" type="search" placeholder="Buscar no acervo" autocomplete="off"></div>
<div class="chips" role="group" aria-label="Filtrar por seção" id="chips" style="margin-top:14px">{chips}</div>
<p class="contagem" id="cont" aria-live="polite">{plural(len(A),"artigo","artigos")}</p>
<ul class="lista" id="todos">{"".join(item_lista(a) for a in A)}</ul>
<p class="vazio" id="vazio" hidden>Nada encontrado. Tente outra palavra, como “plaina” ou “madeira”.</p>
</div>
<script>
{{
const I = {json.dumps(indice, ensure_ascii=False)};
const q = document.getElementById("q"), lis = [...document.querySelectorAll("#todos li")], chips = document.getElementById("chips");
let sec = "";
const norm = s => s.normalize("NFD").replace(/[\\u0300-\\u036f]/g, "").toLowerCase();
function desenha() {{
  const t = norm(q.value.trim()); let n = 0;
  lis.forEach((li, i) => {{ const ok = (!sec || I[i].s === sec) && (!t || I[i].t.includes(t)); li.hidden = !ok; if (ok) n++; }});
  document.getElementById("cont").textContent = n + (n === 1 ? " artigo" : " artigos") + (t ? " para “" + q.value.trim() + "”" : "");
  document.getElementById("vazio").hidden = n > 0;
}}
chips.addEventListener("click", ev => {{ const b = ev.target.closest("button"); if (!b) return; sec = b.dataset.s; chips.querySelectorAll("button").forEach(x => x.setAttribute("aria-pressed", x === b)); desenha(); }});
q.addEventListener("input", desenha);
const p = new URLSearchParams(location.search).get("q"); if (p) {{ q.value = p; desenha(); }}
}}
</script>"""
w("biblioteca.html", pagina("biblioteca.html", "Biblioteca — Serras & Formas", "Todos os artigos de marcenaria do acervo Serras & Formas, com busca e filtro por seção.", bib, "biblioteca"))

# ---- seções ----
for sid, nome, desc in SECOES:
    lista = [a for a in A if a["secao"] == sid]
    corpo = f'<div class="wrap"><div class="cabeca"><div class="trilha"><a href="biblioteca.html">Biblioteca</a> / Seção</div><h1>{nome}</h1><p>{desc}</p></div>'
    extra = ""
    if sid == "formacao":
        extra = f'<li data-s="formacao"><a href="escolas.html"><h3>Escolas de marcenaria no Brasil</h3><p>Mestres e escolas brasileiras com cursos presenciais: {len(ESCOLAS)} endereços, de Cruzeiro (SP) a Nova Friburgo (RJ) e Campo Alegre (SC). Lista completa, separada por estado.</p><span class="meta"><b>Formação</b>Lista por estado</span></a></li>'
    corpo += (f'<p class="contagem">{plural(len(lista) + (1 if extra else 0),"item","itens") if extra else plural(len(lista),"artigo","artigos")}</p><ul class="lista">{extra}{"".join(item_lista(a) for a in lista)}</ul>' if lista
              else '<div class="vazio">Esta seção ainda não tem artigos. Os primeiros chegam em breve.</div>') + "</div>"
    lds = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
      {"@type": "ListItem", "position": 1, "name": "Biblioteca", "item": DOM.rstrip("/") + "/biblioteca.html"},
      {"@type": "ListItem", "position": 2, "name": nome, "item": DOM.rstrip("/") + "/" + pag_secao(sid)}]}]
    capa_sec = next((foto_de(a) for a in lista if not foto_de(a).startswith("http")), "media/logo-serras-formas.webp")
    w(pag_secao(sid), pagina(pag_secao(sid), f"{nome}: guias de marcenaria em português — Serras & Formas",
      f"{desc} {plural(len(lista), 'artigo', 'artigos')} em português, com fontes e fotos.", corpo, "biblioteca", imagem=capa_sec, ld=lds))


# ---- "Leia também": artigos relacionados ----
_STOP = set("a o e de da do das dos em no na nas nos para com um uma uns umas que por como seu sua seus suas os as ao aos à às mais sem sobre entre cada quando onde quem qual pela pelo pelas pelos este esta isso essa esse".split())
def _toks(a):
    t = norm(a["titulo"] + " " + (a.get("descricao") or a["resumo"]))
    return {w for w in re.findall(r"[a-z0-9]+", t) if len(w) > 3 and w not in _STOP}
_TOK = {a["slug"]: _toks(a) for a in A}
_LINKS = {a["slug"]: set(re.findall(r'href="artigo-([^"#]+)\.html', a["corpo"])) for a in A}
def _nota(a, b):
    ta, tb = _TOK[a["slug"]], _TOK[b["slug"]]
    j = len(ta & tb) / (len(ta | tb) or 1)
    return j + (0.12 if b["secao"] == a["secao"] else 0) + (0.08 if b["slug"] in _LINKS[a["slug"]] or a["slug"] in _LINKS[b["slug"]] else 0)
_REL = {a["slug"]: sorted((b for b in A if b["slug"] != a["slug"]), key=lambda b: _nota(a, b), reverse=True)[:3] for a in A}
# todo artigo é indicado por pelo menos um outro: o órfão entra no lugar do 3º do anfitrião mais próximo
for _o in A:
    _rec = lambda: {x["slug"]: sum(1 for v in _REL.values() for y in v if y["slug"] == x["slug"]) for x in A}
    if _rec()[_o["slug"]]: continue
    cont = _rec()
    for host in sorted((h for h in A if h["slug"] != _o["slug"]), key=lambda h: _nota(h, _o), reverse=True):
        ult = _REL[host["slug"]][-1]
        if cont[ult["slug"]] > 1:
            _REL[host["slug"]][-1] = _o; break
def relacionados(a, n=3): return _REL[a["slug"]][:n]
def bloco_leia(a):
    cs = "".join(f'<a href="{pag_artigo(b)}"><img src="{miniatura(b)}" alt="{e(b["titulo"])}" loading="lazy"><span class="lt-sec">{e(SEC[b["secao"]][1])}</span><strong>{e(b["titulo"])}</strong></a>' for b in relacionados(a))
    return f'<aside class="leia-tambem" aria-label="Leia também"><h2>Leia também</h2><div class="lt-grade">{cs}</div></aside>'

# ---- artigos ----
for a in A:
    s = SEC[a["secao"]]
    irm = [x for x in A if x["secao"] == a["secao"]]
    i = irm.index(a); ant = irm[i+1] if i + 1 < len(irm) else None; prox = irm[i-1] if i > 0 else None
    fontes = ""
    if a.get("fontes"):
        fontes = '<div class="fontes"><h3>Fontes e leitura complementar</h3><ul>' + "".join((f'<li><a href="{e(f["u"])}" target="_blank" rel="noopener">{e(f["t"])}</a></li>' if f.get("u") else f'<li>{e(f["t"])}</li>') for f in a["fontes"]) + "</ul></div>"
    viz = ""
    if ant or prox:
        viz = '<nav class="vizinhos" aria-label="Outros artigos da seção">'
        if ant: viz += f'<a href="{pag_artigo(ant)}"><small>Anterior</small>{e(ant["titulo"])}</a>'
        if prox: viz += f'<a class="prox" href="{pag_artigo(prox)}"><small>Próximo</small>{e(prox["titulo"])}</a>'
        viz += "</nav>"
    capa = foto_de(a)
    url_a = DOM.rstrip("/") + "/" + pag_artigo(a)
    imgs_a = [url_abs(u) for u in re.findall(r'<img src="([^"]+)"', a["corpo"])][:6]
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": a["titulo"][:110], "description": desc_seo(a.get("descricao") or a["resumo"]),
          "image": [url_abs(capa)] + [u for u in imgs_a if u != url_abs(capa)], "datePublished": a["data"], "dateModified": a["data"],
          "inLanguage": "pt-BR", "articleSection": s[1], "wordCount": len(sem_tags(a["corpo"]).split()), "mainEntityOfPage": url_a,
          "author": {"@type": "Person", "name": "Alexandre Charão", "url": DOM.rstrip("/") + "/"}, "publisher": {"@type": "Organization", "name": "Serras & Formas", "logo": {"@type": "ImageObject", "url": url_abs("media/logo-96.png")}}}
    trilha = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
          {"@type": "ListItem", "position": 1, "name": "Biblioteca", "item": DOM.rstrip("/") + "/biblioteca.html"},
          {"@type": "ListItem", "position": 2, "name": s[1], "item": DOM.rstrip("/") + "/" + pag_secao(s[0])},
          {"@type": "ListItem", "position": 3, "name": a["titulo"], "item": url_a}]}
    corpo = f"""<div class="wrap"><article class="texto">
<div class="cabeca" style="border:0;margin:0;padding-bottom:0"><div class="trilha"><a href="biblioteca.html">Biblioteca</a> / <a href="{pag_secao(s[0])}">{s[1]}</a></div>
<h1>{e(a["titulo"])}</h1>
<div class="linha-meta"><span><b>{e(a["tipo"])}</b></span><span>{data_br(a["data"])}</span><span>{minutos(a)} min de leitura</span></div></div>
<p class="lead" style="margin-top:22px">{e(a["resumo"])}</p>
<div class="corpo">{ajusta_corpo(a["corpo"])}</div>
{fontes}{bloco_leia(a)}{viz}
</article></div>"""
    w(pag_artigo(a), pagina(pag_artigo(a), f"{a['titulo']} — Serras & Formas", a.get("descricao") or a["resumo"], corpo, "biblioteca", imagem=capa, tipo="article", ld=[ld, trilha], publicado=a["data"]))

# ---- referências ----
CATS = [("canais","Canais do YouTube","Para assistir: quem ensina em vídeo.",("Canal",)),
        ("sites","Sites e cursos online","Para ler e estudar no seu ritmo: blogs, cursos online, bancos de dados e encontros.",("Site","Banco de dados","Evento")),
        ("livros","Livros e editoras","Para ter na estante.",("Livro","Editora")),
        ("revistas","Revistas","Técnica, projetos e testes, com décadas de acervo.",("Revista",)),
        ("lojas","Fabricantes, lojas e fóruns","Quem faz ferramentas de qualidade, onde comprar e comunidades para tirar dúvidas.",("Fabricante","Loja","Fórum"))]
def link_ref2(it):
    u = link_ref(it); ext = u.startswith("http")
    return u, (' target="_blank" rel="noopener"' if ext else "")
def onde2(it):
    u = it.get("u") or ""
    return "Neste site" if u and not u.startswith("http") else onde(it)
total = sum(len(p["itens"]) for p in R)
refs = f'<div class="wrap"><div class="cabeca"><h1>Referências</h1><p>{total} canais, sites, cursos online, livros, revistas e lojas de {len(R)} países, comentados em português. Aqui está o que se aprende pela tela ou pelo papel, à espera da bancada. Para ter aula presencial, veja <a href="escolas.html">Escolas e cursos</a>. Uma seleção maior de sites, por língua, está em <a href="artigo-sites-de-marcenaria-pelo-mundo.html">Sites de marcenaria pelo mundo</a>.</p></div>'
refs += '<div class="paises claro" style="margin-bottom:12px">' + "".join(f'<a href="#{cid}">{cn}</a>' for cid, cn, _, tps in CATS if any(it["tipo"] in tps for p in R for it in p["itens"])) + "</div>"
for cid, cn, cd, tps in CATS:
    grupos = [(p, [it for it in p["itens"] if it["tipo"] in tps]) for p in R]
    grupos = [(p, its) for p, its in grupos if its]
    if not grupos: continue
    n = sum(len(its) for _, its in grupos)
    refs += f'<section class="ref-cat" id="{cid}"><h2>{cn}</h2><p>{cd} {plural(n,"referência","referências")}.</p>'
    for p, its in grupos:
        refs += f'<div class="ref-grupo"><h3>{p["pais"]}</h3><div class="refs">'
        for it in its:
            u, tg = link_ref2(it)
            refs += f'<a href="{e(u)}"{tg}><span class="tipo">{e(it["tipo"])}</span><strong>{e(it["n"])}</strong><p>{e(it["d"])}</p><em>{e(onde2(it))}</em></a>'
        refs += "</div></div>"
    refs += "</section>"
refs += "</div>"
w("referencias.html", pagina("referencias.html", "Referências de marcenaria: canais, sites, livros e revistas — Serras & Formas",
  "Canais de YouTube, sites e cursos online, livros, editoras, revistas e lojas de marcenaria do Brasil, EUA, Inglaterra, Japão, França e outros países.", refs, "referencias"))

# ---- escolas ----
UFS = {"SP": "São Paulo", "RJ": "Rio de Janeiro", "SC": "Santa Catarina", "RS": "Rio Grande do Sul", "MG": "Minas Gerais", "PR": "Paraná"}
por_uf = {}
for x in ESCOLAS:
    uf = x["local"].rsplit(",", 1)[-1].strip()
    por_uf.setdefault(uf, []).append(x)
ordem = sorted(por_uf, key=lambda u: (-len(por_uf[u]), UFS.get(u, u)))
esc = f'<div class="wrap"><div class="cabeca"><h1>Escolas e cursos de marcenaria no Brasil</h1><p>Nenhum livro, nenhum vídeo substitui a mão de um mestre corrigindo a sua. Minha recomendação mais importante para quem começa é ter aulas práticas com orientação de profissionais. Aqui estão {len(ESCOLAS)} escolas e mestres, separados por estado. Confirme diretamente com cada um as turmas, os requisitos e a disponibilidade.</p></div>'
esc += '<div class="paises claro" style="margin-bottom:12px">' + "".join(f'<a href="#{u.lower()}">{UFS.get(u, u)}</a>' for u in ordem) + "</div>"
for u in ordem:
    esc += f'<section class="ref-cat" id="{u.lower()}"><h2>{UFS.get(u, u)}</h2><div class="refs">'
    for x in por_uf[u]:
        href = e(x["u"]) if x["u"] else "#"
        alvo = ' target="_blank" rel="noopener"' if x["u"] else ""
        esc += f'<a href="{href}"{alvo}><span class="tipo">{e(x["local"])}</span><strong>{e(x["nome"])}</strong><p>{e(x["d"])}</p><em>{e(x.get("em") or ("Site e cursos" if x["u"] else "Agenda a confirmar"))}</em></a>'
    esc += "</div></section>"
esc += '<p class="lede" style="margin:28px 0 0;color:var(--muted)">No exterior: escolas nos <a href="artigo-escolas-de-marcenaria-eua.html">Estados Unidos</a>, no <a href="artigo-escolas-de-marcenaria-canada.html">Canadá</a>, na <a href="artigo-escolas-de-marcenaria-reino-unido.html">Inglaterra e Escócia</a>, na <a href="artigo-escolas-de-marcenaria-franca.html">França</a>, na <a href="artigo-escolas-de-marcenaria-espanha.html">Espanha</a> e <a href="artigo-escolas-de-marcenaria-pelo-mundo.html">pelo mundo</a>.</p></div>'
w("escolas.html", pagina("escolas.html", "Escolas e cursos de marcenaria no Brasil — Serras & Formas",
  "Escolas e mestres de marcenaria com cursos presenciais no Brasil, separados por estado: São Paulo, Rio de Janeiro, Rio Grande do Sul e Santa Catarina.", esc, "cursos"))

# ---- fabricantes ----
FAB = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fabricantes.json"), encoding="utf-8"))
nf = sum(len(p["itens"]) for p in FAB)
ORDEM_CAT = ["Grandes fabricantes", "Ferramentas manuais finas", "Artesãos", "Máquinas e serras de fita", "Ferramentas de corte para máquinas", "Chaves e ferramentas de aperto", "Marcas históricas", "Lojas"]
from collections import Counter
cc = Counter(it["cat"] for p in FAB for it in p["itens"])
def cartao_fab(it):
    miolo = f'<span class="tipo">{e(it["local"])}</span><strong>{e(it["n"])}</strong><p>{it["d"]}</p><em>{e(it["faz"])}</em>'
    return f'<a href="{e(it["u"])}" target="_blank" rel="noopener">{miolo}</a>' if it.get("u") else f'<div class="sem-link">{miolo}</div>'
fab = f"""<div class="wrap"><div class="cabeca"><h1>Fabricantes e lojas de marcenaria pelo mundo</h1>
<p>Por trás de cada boa ferramenta há uma mão que temperou o aço, afiou o fio e ajustou a sola. Este guia reúne {nf} marcas de {len(FAB)} países: do artesão paraibano que faz uma plaina por vez às fábricas que abastecem o mundo, das serras de fita de ferro fundido aos serrotes japoneses de puxar.</p></div>
<div class="guia-fab">
<p>A marcenaria brasileira sempre conviveu com dois mundos. De um lado, as ferramentas de loja de ferragens, fáceis de achar e às vezes boas. Do outro, as marcas que a gente só conhecia por revista estrangeira e que hoje chegam por importação. Entre os dois, há uma história nacional que vale lembrar: a Invicta, de Limeira, já foi a maior fabricante de máquinas para madeira da América do Sul, e suas serras de fita de ferro fundido ainda trabalham em muita marcenaria do interior.</p>
<p><strong>Como ler este guia.</strong> As marcas estão separadas por país e, dentro de cada país, por tipo: <em>grandes fabricantes</em> de ferramentas elétricas e de uso geral; <em>ferramentas manuais finas</em> (plainas, formões, serrotes, instrumentos de marcação e pedras de afiar); <em>artesãos</em>; <em>máquinas e serras de fita</em>; <em>chaves e ferramentas de aperto</em>; <em>marcas históricas</em>, que já não existem ou mudaram de dono mas seguem vivas no mercado de usados; e <em>lojas</em>. Cada cartão leva ao site oficial quando há um.</p>
<p><strong>Para quem está começando.</strong> Não é preciso comprar o topo de linha. Um jogo de formões Narex, uma plaina Stanley antiga bem regulada, um serrote japonês de lâmina trocável e uma boa pedra de afiar fazem quase tudo. As marcas caras pagam a si mesmas no conforto e no acabamento, não na possibilidade de fazer um bom móvel.</p>
<p class="guia-tipos">""" + " · ".join(f"{c}: {cc[c]}" for c in ORDEM_CAT if cc[c]) + """</p>
<p class="guia-nota">Este guia é independente: nenhuma marca pagou para aparecer, e não há links de afiliado. Informações conferidas em dezembro de 2026; preços e linhas mudam, então confirme no site de cada fabricante.</p>
</div>"""
fab += '<div class="paises claro" style="margin-bottom:12px">' + "".join(f'<a href="#{p["id"]}">{p["pais"]}</a>' for p in FAB) + '<a href="#para-fabricantes">Para fabricantes e lojas</a></div>'
for p in FAB:
    fab += f'<section class="ref-cat" id="{p["id"]}"><h2>{p["pais"]} <small>{len(p["itens"])} marcas</small></h2>'
    for c in ORDEM_CAT:
        its = [it for it in p["itens"] if it["cat"] == c]
        if its:
            fab += f'<h3 class="fab-cat">{c}</h3><div class="refs">' + "".join(cartao_fab(it) for it in its) + "</div>"
    fab += "</section>"
fab += """<section class="ref-cat para-fab" id="para-fabricantes"><h2>Para fabricantes e lojas</h2>
<p>Sua marca está aqui porque faz ou vende ferramentas que merecem ser conhecidas por quem trabalha madeira em português. Se algum dado estiver desatualizado, se faltar uma linha de produtos ou se você quiser indicar uma marca que ficou de fora, a correção é bem-vinda.</p>
<p>O Serras & Formas é uma biblioteca independente e sem fins comerciais: os textos falam de técnica, história e experiência de bancada, e citam ferramentas quando elas fazem parte da explicação. Fabricantes que queiram enviar fotos, catálogos, a história da empresa ou ferramentas para avaliação honesta podem entrar em contato. As avaliações seguem a mesma regra dos artigos: o que funciona e o que não funciona.</p>
</section></div>"""
w("fabricantes.html", pagina("fabricantes.html", "Fabricantes e lojas de marcenaria pelo mundo — Serras & Formas",
  f"Guia com {nf} fabricantes e lojas de marcenaria do Brasil e do mundo: plainas, formões, serrotes japoneses, serras de fita, máquinas e chaves.", fab, "referencias"))

# ---- galeria ----
gal = '<div class="wrap"><div class="cabeca"><h1>Galeria</h1><p>A oficina, as ferramentas e algumas peças, ainda com cheiro de serragem. Toque numa foto para abrir o artigo relacionado.</p></div><div class="fotos">'
gal += "".join(f'<a class="foto" href="{(f["link"].replace("artigo-", "artigo-", 1) + ".html") if f.get("link") else "galeria.html"}"><img src="{e(f["src"])}" alt="{e(f["alt"])}" loading="lazy"><span>{e(f.get("legenda",""))}</span></a>' for f in F)
gal += "</div></div>"
w("galeria.html", pagina("galeria.html", "Galeria — Serras & Formas", "Fotos da oficina na serra de Petrópolis: máquinas, ferramentas manuais, encaixes e peças prontas, cada uma ligada ao artigo que a explica.", gal, "galeria"))

# ---- 404, robots e sitemap ----
w("404.html", pagina("404.html", "Página não encontrada — Serras & Formas", "Página não encontrada.",
  '<div class="wrap"><div class="cabeca"><h1>Página não encontrada</h1><p>O endereço pode ter mudado. <a href="biblioteca.html" style="color:var(--mata)">Voltar à biblioteca</a>.</p></div></div>'))
paginas = ["", "biblioteca.html", "referencias.html", "escolas.html", "fabricantes.html", "galeria.html"] + [pag_secao(s[0]) for s in SECOES] + [pag_artigo(a) for a in A]
base = DOM.rstrip("/") + "/"
DATA_PAG = {pag_artigo(a): a["data"] for a in A}
DATA_PAG[""] = A[0]["data"]
for _s in SECOES:
    _l = [a["data"] for a in A if a["secao"] == _s[0]]
    if _l: DATA_PAG[pag_secao(_s[0])] = max(_l)
w("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
  "".join(f"  <url><loc>{base}{p}</loc>{('<lastmod>' + DATA_PAG[p] + '</lastmod>') if p in DATA_PAG else ''}</url>\n" for p in paginas) + "</urlset>\n")
w("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {base}sitemap.xml\n")

print("ok", len(os.listdir(OUT)), "arquivos na raiz")
