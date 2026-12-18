#!/usr/bin/env python3
"""Gera o site estático Serras & Formas a partir de _fonte/*.json.
Uso (na raiz do repositório): python3 _fonte/gerar.py [--dominio https://www.serraseformas.com.br]
As páginas são escritas na raiz do repositório; a pasta media/ é mantida como está.

Identidade visual "Carvalho e Papel" (manual v2.0, 12/12/2026): visual em _fonte/estilo.css
(base, páginas e artigos) e _fonte/inicio.css (página inicial); comportamentos em _fonte/site.js;
destaque, guias e fotos da página inicial em _fonte/inicio.json."""
import json, re, sys, os, shutil, html, math, unicodedata
from urllib.parse import quote_plus, unquote, urlparse

args = sys.argv[1:]
FONTE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(FONTE)
SEM_VIDEOS = "--sem-videos" in args
DOM = args[args.index("--dominio") + 1] if "--dominio" in args else "https://www.serraseformas.com.br"
ler = lambda n: json.load(open(os.path.join(FONTE, n + ".json"), encoding="utf-8"))
A = sorted(ler("artigos"), key=lambda a: a["data"], reverse=True)  # sort estável: mantém a ordem do arquivo nos empates
R, F = ler("referencias"), ler("fotos")
INICIO = ler("inicio")
sys.path.insert(0, FONTE)
from revisao import revisar
# O fundo de madeira com amostras ("xiloteca", _fonte/xiloteca.py) saiu na identidade Carvalho e Papel:
# o manual pede fundo papel, sem texturas. O módulo continua na pasta, mas não é mais aplicado.

SECOES = [
 ("afiacao","Afiação","Pedras, ângulos e métodos para um fio que entra na fibra sem esforço."),
 ("ferramentas","Ferramentas manuais","Uma a uma: anatomia, escolha, uso e cuidado de cada ferramenta."),
 ("maquinas","Máquinas","Regulagem, manutenção e segurança das máquinas estacionárias."),
 ("encaixes","Técnicas e encaixes","Espiga e furo, exercícios de plaina, curvas na tupia e os cuidados de cada encaixe."),
 ("madeiras","Madeiras","Espécies brasileiras e estrangeiras, com nome científico, secagem e madeira de demolição."),
 ("acabamento","Acabamento","Lixas, óleos, ceras e vernizes: quando a madeira revela o seu desenho."),
 ("oficina","Oficina","Bancadas, gabaritos, acessórios e máquinas feitas em casa."),
 ("projetos","Projetos","Peças construídas e projetos em andamento, com medidas."),
 ("traducoes","Traduções","Textos clássicos e atuais de outras línguas, resumidos e comentados em português."),
 ("formacao","Formação","Escolas e cursos presenciais, no Brasil e no exterior: onde ir para ter aula."),
 ("historia","História","A origem das ferramentas, dos fabricantes e dos ofícios: séculos de bancada."),
 ("glossario","Glossário","Vocabulário da marcenaria em português e inglês."),
 ("mestres","Mestres e leituras","Perfis de marceneiros, autores e canais, e resenhas de livros."),
]
SEC = {s[0]: s for s in SECOES}
# Índice da página inicial em três famílias (manual, seção 5). Seção nova que não estiver
# aqui entra sozinha na última família, para nunca ficar fora do índice.
FAMILIAS = [("Na oficina", ["oficina", "ferramentas", "maquinas", "afiacao", "acabamento"]),
            ("Da madeira à peça", ["madeiras", "encaixes", "projetos", "glossario"]),
            ("Cultura e aprendizado", ["mestres", "historia", "formacao", "traducoes"])]
_mapeadas = {s for _, ss in FAMILIAS for s in ss}
FAMILIAS[-1][1].extend(s[0] for s in SECOES if s[0] not in _mapeadas)
FAMILIA_DE = {s: nome for nome, ss in FAMILIAS for s in ss}
MESES = "janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split()
e = lambda s: html.escape(str(s), quote=True)
sem_tags = lambda h: re.sub(r"<[^>]+>", " ", h)
def minutos(a): return max(1, round(len(sem_tags(a["corpo"]).split()) / 200))
def data_br(s): y, m, dd = map(int, s.split("-")); return f"{dd} de {MESES[m-1]} de {y}"
def plural(n, s, p): return f"{n} {s if n == 1 else p}"
def conta(sid): return sum(1 for a in A if a["secao"] == sid) + (1 if sid == "formacao" else 0)
def conta_art(sid): return sum(1 for a in A if a["secao"] == sid)
def pag_artigo(a): return f"artigo-{a['slug']}.html"
def pag_secao(sid): return f"secao-{sid}.html"
def norm(s): return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn").lower()
def classe_tamanho(t, medio, longo):
    return "" if len(t) <= medio else ("medio" if len(t) <= longo else "longo")

# ---- estilo, símbolos e script ----
css = open(os.path.join(FONTE, "estilo.css"), encoding="utf-8").read()
css += open(os.path.join(FONTE, "inicio.css"), encoding="utf-8").read()
simbolos = '<svg width="0" height="0" style="position:absolute" aria-hidden="true"><symbol id="lupa" viewBox="0 0 20 20"><circle cx="8.5" cy="8.5" r="6" fill="none" stroke="currentColor" stroke-width="2"/><path d="M13 13l5 5" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></symbol></svg>'
LUPA = '<svg aria-hidden="true"><use href="#lupa"/></svg>'
ESCOLAS, PAUTAS = ler("escolas"), ler("pautas")
ASSINATURA = open(os.path.join(FONTE, "assinatura.svg"), encoding="utf-8").read()

# ---- dimensões das imagens locais (width/height explícitos evitam saltos na leitura) ----
_DIM = {}
def dim(src):
    if src in _DIM: return _DIM[src]
    r = None
    if src and not re.match(r"https?://", src):
        p = os.path.join(OUT, unquote(src))
        try:
            if src.lower().endswith(".svg"):
                m = re.search(r'viewBox="[\d.\-]+[ ,]+[\d.\-]+[ ,]+([\d.]+)[ ,]+([\d.]+)"', open(p, encoding="utf-8").read(4000))
                if m: r = (round(float(m.group(1))), round(float(m.group(2))))
            else:
                from PIL import Image
                with Image.open(p) as im: r = im.size
        except Exception:
            r = None
    _DIM[src] = r
    return r
def wh(src):
    d = dim(src)
    return f' width="{d[0]}" height="{d[1]}"' if d else ""

# ---- versões reduzidas das fotos locais (WebP 480/800/1200 px) para srcset ----
# Feitas uma vez em media/derivadas/; o nome leva a impressão digital da foto original, então só são refeitas
# se a foto mudar; derivados antigos são preservados para auditoria. Sem a biblioteca PIL,
# o site sai sem srcset (com a foto original), como antes.
DERIVADAS, LARGURAS = "media/derivadas", (480, 800, 1200)
_SRCSET, _IMPRESSAO = {}, {}
def impressao(src):
    """8 caracteres do MD5 da foto original: entra no nome da versão reduzida, que só é refeita se a foto mudar."""
    if src not in _IMPRESSAO:
        import hashlib
        _IMPRESSAO[src] = hashlib.md5(open(os.path.join(OUT, unquote(src)), "rb").read()).hexdigest()[:8]
    return _IMPRESSAO[src]
def srcset(src):
    if src in _SRCSET: return _SRCSET[src]
    r, d = "", dim(src)
    if d and src.startswith("media/") and src.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
        try:
            from PIL import Image
            orig = os.path.join(OUT, unquote(src))
            nome = os.path.splitext(unquote(src)[len("media/"):])[0].replace("/", "-") + "-" + impressao(src)
            partes = []
            for lw in LARGURAS:
                if lw >= d[0] * 0.9: break
                rel = f"{DERIVADAS}/{nome}-{lw}.webp"; dest = os.path.join(OUT, rel)
                if not os.path.exists(dest):
                    os.makedirs(os.path.dirname(dest), exist_ok=True)
                    with Image.open(orig) as im:
                        im = im.convert("RGBA" if im.mode in ("RGBA", "LA", "P") else "RGB")
                        im.resize((lw, round(d[1] * lw / d[0])), Image.LANCZOS).save(dest, "WEBP", quality=78, method=6)
                partes.append(f"{rel} {lw}w")
            if partes: r = ", ".join(partes + [f"{src} {d[0]}w"])
        except Exception:
            r = ""
    _SRCSET[src] = r
    return r
_RECORTE = {}
def recorte(src, fx=0.5, fy=0.5, prop=1.5):
    """Recorte editorial único, a partir do original. O HTML usa a proporção resultante.
    Nunca recortar um derivado; nunca ampliar. A proporção integra a chave do arquivo.
    """
    fx, fy = max(0, min(1, fx)), max(0, min(1, fy))
    k = (src, fx, fy, prop)
    if k in _RECORTE: return _RECORTE[k]
    r, d = None, dim(src)
    if d and src.startswith("media/") and not src.startswith(DERIVADAS + "/") and src.lower().endswith((".jpg", ".jpeg", ".webp")) and abs(d[0] / d[1] - prop) > 0.015:
        try:
            from PIL import Image
            W, H = d
            if W / H > prop: cw, ch = round(H * prop), H; cx, cy = round((W - cw) * fx), 0
            else: cw, ch = W, round(W / prop); cx, cy = 0, round((H - ch) * fy)
            orig = os.path.join(OUT, unquote(src))
            ratio = "43" if abs(prop - 4/3) < .001 else "32"
            nome = os.path.splitext(unquote(src)[len("media/"):])[0].replace("/", "-") + f"-{impressao(src)}-cp2-{ratio}-r{round(fx*100)}-{round(fy*100)}"
            larg = sorted(set([lw for lw in LARGURAS if lw < cw * 0.9] + [min(cw, 1600)]))
            partes = []
            for lw in larg:
                rel = f"{DERIVADAS}/{nome}-{lw}.webp"; dest = os.path.join(OUT, rel)
                if not os.path.exists(dest):
                    os.makedirs(os.path.dirname(dest), exist_ok=True)
                    with Image.open(orig) as im:
                        im = im.convert("RGB").crop((cx, cy, cx + cw, cy + ch))
                        im.resize((lw, round(lw * ch / cw)), Image.LANCZOS).save(dest, "WEBP", quality=82, method=6)
                partes.append((rel, lw))
            r = (partes[-1][0], ", ".join(f"{a} {b}w" for a, b in partes), (partes[-1][1], round(partes[-1][1] * ch / cw)))
        except Exception:
            r = None
    _RECORTE[k] = r
    return r

def foco(v):
    m = {"left": 0, "top": 0, "center": .5, "right": 1, "bottom": 1}
    xs = [(float(t[:-1]) / 100 if t.endswith("%") else m.get(t, .5)) for t in (v or "").split()]
    if len(xs) == 1:
        return (.5, xs[0]) if v in ("top", "bottom") else (xs[0], .5)
    return tuple(xs[:2]) if xs else (.5, .5)

def resp(src, sizes):
    ss = srcset(src)
    return f' srcset="{ss}" sizes="{sizes}"' if ss else ""
TAM = {  # larguras de exibição (atributo sizes), por lugar
 "destaque": "(max-width: 550px) calc(100vw - 40px), (max-width: 850px) 89vw, 690px",
 "cartao": "(max-width: 550px) calc(100vw - 40px), (max-width: 740px) 89vw, (max-width: 900px) 43vw, 410px",
 "guia": "(max-width: 550px) 100vw, (max-width: 900px) 50vw, 300px",
 "cultura": "(max-width: 740px) 100vw, 420px",
 "sobre": "190px",
 "capa": "(max-width: 550px) calc(100vw - 40px), (max-width: 850px) 89vw, 610px",
 "leia": "(max-width: 550px) 100vw, (max-width: 850px) 50vw, 230px",
 "galeria": "(max-width: 550px) 100vw, 300px",
 "corpo": "(max-width: 550px) calc(100vw - 40px), (max-width: 850px) 89vw, 740px",
 "par": "(max-width: 550px) calc(100vw - 40px), 370px",
}

# ---- legendas e créditos das imagens, lidos dos próprios artigos ----
def chave_img(u):
    """Mesma foto em tamanhos diferentes da Wikimedia vira a mesma chave."""
    u = html.unescape(u or "")
    if "wikimedia.org" in u:
        p = unquote(urlparse(u).path)
        if "/Special:FilePath/" in p: n = p.split("/Special:FilePath/")[1]
        elif "/thumb/" in p: n = p.split("/thumb/")[1].split("/")[2]
        else: n = p.rsplit("/", 1)[-1]
        return "wm:" + n.replace(" ", "_")
    return u
LEGENDAS, ALTS = {}, {}
for _a in A:
    for _fig in re.findall(r"<figure\b.*?</figure>", _a["corpo"], flags=re.S):
        _cap = re.search(r"<figcaption[^>]*>(.*?)</figcaption>", _fig, flags=re.S)
        for _img in re.findall(r"<img\b[^>]*>", _fig):
            _s = re.search(r'src="([^"]+)"', _img); _al = re.search(r'alt="([^"]*)"', _img)
            if not _s: continue
            k = chave_img(_s.group(1))
            if _cap and k not in LEGENDAS: LEGENDAS[k] = _cap.group(1).strip()
            if _al and _al.group(1) and k not in ALTS: ALTS[k] = html.unescape(_al.group(1))
for _f in F:
    LEGENDAS.setdefault(chave_img(_f["src"]), e(_f.get("legenda", "")))
    ALTS.setdefault(chave_img(_f["src"]), _f.get("alt", ""))
# fotos de terceiros (licença livre) baixadas e hospedadas no próprio site, com crédito, fonte e licença
# (autorizado por Alexandre em 9/12/2026; originais conferidos no Wikimedia Commons)
FOTOS_CC_LOCAIS = {
 "media/formao-fiskars-12mm-nilsson.webp": {
   "alt": "Formão de chanfro lateral de 12 mm, de cabo laranja, apoiado numa pedra",
   "autor": "R. Henrik Nilsson", "licenca": "CC BY 4.0", "alteracao": "recortada",
   "fonte": "https://commons.wikimedia.org/wiki/File:Circa_2001_12_mm_bevel_edge_chisel_model_66120_by_Fiskars_Finland.jpg"},
 "media/pranchas-empilhadas-shixart1985.webp": {
   "alt": "Pranchas de madeira empilhadas numa oficina, vistas de perto",
   "autor": "Shixart1985", "licenca": "CC BY 2.0", "alteracao": "recortada",
   "fonte": "https://commons.wikimedia.org/wiki/File:Stacked_wooden_planks_in_an_indoor_workshop_closeup.jpg"},
}
for _u, _f in FOTOS_CC_LOCAIS.items(): ALTS.setdefault(_u, _f["alt"])
def _link_licenca(t):
    """Liga "CC BY 4.0", "CC BY-SA 3.0" etc. à página da licença (texto já escapado)."""
    return re.sub(r"\bCC (BY(?:-NC)?(?:-SA|-ND)?) (\d\.\d)\b",
                  lambda x: f'<a href="https://creativecommons.org/licenses/{LICENCAS_CC.get(x.group(1), x.group(1).lower())}/{x.group(2)}/" target="_blank" rel="license noopener">{x.group(0)}</a>', t)
def credito_html(src):
    """Crédito em HTML para a linha de créditos de uma página (autor com link da fonte, licença com link)."""
    f = FOTOS_CC_LOCAIS.get(src)
    if f:
        alt = f", {e(f['alteracao'])}" if f.get("alteracao") else ""
        return (f'Foto: <a href="{e(f["fonte"])}" rel="noopener">{e(f["autor"])}</a>, '
                f'{_link_licenca(e(f["licenca"]))}, via Wikimedia Commons{alt}')
    c = credito_de(src)
    return _link_licenca(e(c)) if c else ""
def credito_de(src):
    """Crédito publicado na legenda da foto (span.credito/sf-credit ou "Foto: ...")."""
    f = FOTOS_CC_LOCAIS.get(src)
    if f: return f'Foto: {f["autor"]}, {f["licenca"]}, via Wikimedia Commons' + (f', {f["alteracao"]}' if f.get("alteracao") else "")
    leg = LEGENDAS.get(chave_img(src))
    if not leg: return ""
    m = re.search(r'<span class="(?:credito|sf-credit)">(.*?)</span>', leg, flags=re.S)
    t = sem_tags(m.group(1)) if m else ""
    if not t:
        m = re.search(r"((?:Foto|Fotos|Imagem|Ilustração)\s*:\s*[^<]+?)(?:\.\s|\.$|$)", sem_tags(leg))
        t = m.group(1) if m else ""
    return re.sub(r"\s+([,;.])", r"\1", re.sub(r"\s+", " ", html.unescape(t))).strip().rstrip(".")
# fotos do curso no ateliê de Morito Ebine, de Rafael Mollica (crédito já publicado no site)
# (autorizações do Morito e do Rafael registradas em 5/12/2026, doc 03)
CURSO_MORITO = {"media/plaina-stanley-morito.webp", "media/morito-retrato-plaina.webp", "media/mini-cadeira-cunhas.webp",
                "media/morito-curso-capa.jpg", "media/curso-morito.jpg", "media/atelie-morito-capa.jpg",
                "media/cunhas-espiga-passante.webp"}
# capas desenhadas para o site (vetor, por código), sem legenda no corpo: identificadas como ilustrativas
ORIGEM_CAPA = {
 "media/solventes-capa.webp": "Ilustração: Serras &amp; Formas · imagem ilustrativa, desenhada para o site; não é foto.",
 "media/solventes-uso-capa.webp": "Ilustração: Serras &amp; Formas · imagem ilustrativa, desenhada para o site; não é foto.",
 "media/tambor-ou-roda-flap.webp": "Ilustração: Serras &amp; Formas · esquema didático, sem escala.",
 "media/sarrafo-bastao-capa.webp": "Ilustração: Serras &amp; Formas · imagem ilustrativa, desenhada para o site; não é foto.",
}
LICENCAS_CC = {"BY": "by", "BY-SA": "by-sa", "BY-ND": "by-nd", "BY-NC": "by-nc", "BY-NC-SA": "by-nc-sa", "BY-NC-ND": "by-nc-nd"}
def _licencas(h):
    """Liga o nome da licença Creative Commons ao texto da licença, nos créditos das fotos (pedido das licenças CC BY/BY-SA)."""
    def credito(m):
        partes, dentro_a, out = re.split(r"(<[^>]+>)", m.group(2)), 0, []
        for pt in partes:
            if pt.startswith("<"):
                if re.match(r"<a\b", pt): dentro_a += 1
                elif pt.startswith("</a"): dentro_a = max(0, dentro_a - 1)
                out.append(pt); continue
            if not dentro_a:
                pt = re.sub(r"\bCC (BY(?:-NC)?(?:-SA|-ND)?) (\d\.\d)\b", lambda x: f'<a href="https://creativecommons.org/licenses/{LICENCAS_CC.get(x.group(1), x.group(1).lower())}/{x.group(2)}/" target="_blank" rel="license noopener">{x.group(0)}</a>', pt)
                pt = re.sub(r"\bCC0\b", '<a href="https://creativecommons.org/publicdomain/zero/1.0/" target="_blank" rel="license noopener">CC0</a>', pt)
            out.append(pt)
        return m.group(1) + "".join(out) + "</span>"
    return re.sub(r'(<span class="(?:credito|sf-credit)">)(.*?)</span>', credito, h, flags=re.S)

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

def pagina(nome, titulo, descricao, corpo, ativo="", imagem="media/logo-serras-formas.webp", tipo="website", ld=None, publicado=None, classe=""):
    def item(href, rot, k, extra=""):
        cur = ' aria-current="page"' if k == ativo else ""
        return f'<a href="{href}"{cur}{extra}>{rot}</a>'
    nav = (item("biblioteca.html", "Biblioteca", "biblioteca") + item("escolas.html", "Escolas e cursos", "cursos")
           + item("referencias.html", "Referências", "referencias") + item("galeria.html", "Galeria", "galeria") + item("contato.html", "Contato", "contato")
           + f'<a class="buscar" href="biblioteca.html#q">{LUPA}Buscar</a>')
    nav_movel = (item("biblioteca.html", "Biblioteca", "biblioteca")
                 + f'<a class="buscar" href="biblioteca.html#q" aria-label="Buscar no acervo">{LUPA}Buscar</a>'
                 + '<details class="mais"><summary aria-label="Menu: mais páginas"><span aria-hidden="true">☰</span> Menu</summary><div class="mais-links">'
                 + item("index.html", "Início", "inicio") + item("escolas.html", "Escolas e cursos", "cursos")
                 + item("referencias.html", "Referências", "referencias") + item("galeria.html", "Galeria", "galeria") + item("contato.html", "Contato", "contato") + "</div></details>")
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
<meta name="theme-color" content="#FCFBF7">
<link rel="preload" href="media/fontes/eb-garamond-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="media/fontes/inter-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="style.css">
{'<script src="fotos.js"></script>' if re.search(r'<img[^>]+src="https?://', corpo) else ""}
<script src="site.js" defer></script>
{'<link rel="stylesheet" href="escolas-fotos.css?v=2"><script defer src="escolas-fotos.js?v=2"></script>' if nome == 'escolas.html' else ''}
</head>
<body{f' class="{classe}"' if classe else ""}>
{simbolos}
<a class="pular" href="#app">Pular para o conteúdo</a>
<header class="topo">
<a class="marca" href="index.html" aria-label="Serras &amp; Formas, página inicial"><span class="marca-nome">Serras &amp; Formas</span></a>
<p class="lema">A arte de trabalhar a madeira</p>
<nav class="menu" aria-label="Principal">{nav}</nav>
<nav class="menu-movel" aria-label="Principal no celular">{nav_movel}</nav>
<form class="busca-topo" id="busca-topo" action="biblioteca.html" method="get" role="search" hidden><label class="sr" for="q-topo">Buscar no acervo</label><input id="q-topo" name="q" type="search" placeholder="Buscar no acervo: plaina, encaixe, afiação…" autocomplete="off"><button type="submit">Buscar</button></form>
</header>
<main id="app">
{corpo}
</main>
<footer class="rodape">
<div class="rod-marca"><strong>Serras &amp; Formas</strong><span>A arte de trabalhar a madeira</span><span>Petrópolis, Serra Fluminense</span></div>
<div class="rod-assina"><small>Um projeto pessoal de compartilhamento de conhecimento, por</small>{ASSINATURA}</div>
<div class="rod-links"><nav aria-label="Rodapé"><a href="biblioteca.html">Biblioteca</a><a href="escolas.html">Escolas</a><a href="referencias.html">Referências</a><a href="fabricantes.html">Fabricantes</a><a href="galeria.html">Galeria</a><a href="contato.html">Contato</a></nav><span>{plural(len(A),"artigo","artigos")} no acervo · <a href="index.html#seguranca">Segurança</a></span><a class="rod-topo" href="#">Voltar ao topo da página <span aria-hidden="true">↑</span></a></div>
</footer>
</body>
</html>
"""

def miniatura(a):
    u = foto_de(a)
    return u.replace("/960px-", "/330px-") if "thumb.wikimedia.org" in u else u
def item_lista(a, foto=False):
    s = SEC[a["secao"]][1]
    mini = f'<img class="mini" src="{miniatura(a)}" alt="" loading="lazy">' if foto else ""
    return f'<li data-s="{a["secao"]}"><a href="{pag_artigo(a)}">{mini}<h2>{e(a["titulo"])}</h2><p>{e(a["resumo"])}</p><span class="meta"><b>{e(s)}</b>{e(a["tipo"])} · {minutos(a)} min</span></a></li>'

def link_ref(it): return it.get("u") or ("https://www.youtube.com/results?search_query=" + quote_plus(it["yt"]))
def onde(it):
    if not it.get("u"): return "Abrir no YouTube"
    return re.sub(r"^https?://(www\.)?", "", it["u"]).rstrip("/").split("/")[0]

# ---- corpo dos artigos: ajustes de apresentação feitos na geração (a fonte não muda) ----
CORES_SVG = {  # diagramas com identidade uniforme: verdes e cinzas antigos → Carvalho e Papel
 "#34463d": "#292923", "#1d3a2c": "#292923", "#2b2b26": "#292923",   # traço e texto → grafite
 "#547963": "#806044",                                               # acento verde → nogueira
 "#d8d5cb": "#e7d8bf",                                               # divisórias → areia
 "#a8b4b5": "#cdd0cb",                                               # aço
 "#c4a079": "#d6b68b",                                               # madeira clara
 "#a14c3c": "#a34e3c",                                               # ponto crítico → terracota
}
FONTE_SVG_SANS = 'font-family="Inter Variable, Inter, Arial, sans-serif"'
FONTE_SVG_SERIF = 'font-family="EB Garamond Variable, EB Garamond, Georgia, serif"'
def _tema_svg(h):
    def fig_sf(m):  # títulos da Biblioteca visual (acima da linha divisória) em EB Garamond
        f = m.group(0)
        corte = f.find('stroke="#d8d5cb"')
        if corte < 0: return f
        topo = re.sub(r'font-size="19" font-weight="600"', f'font-size="22" font-weight="500" {FONTE_SVG_SERIF}', f[:corte])
        return topo + f[corte:]
    h = re.sub(r"<figure\b[^>]*sf-visual.*?</figure>", fig_sf, h, flags=re.S)
    def svg(m):
        s = re.sub(r'font-family="system-ui,\s*sans-serif"', FONTE_SVG_SANS, m.group(0))
        return re.sub(r'(fill|stroke|stop-color)="(#[0-9a-fA-F]{6})"', lambda x: f'{x.group(1)}="{CORES_SVG.get(x.group(2).lower(), x.group(2))}"', s)
    return re.sub(r"<svg\b.*?</svg>", svg, h, flags=re.S)

def _classes_diagramas(h):
    """Diagramas em paisagem (antigos, texto miúdo) ganham a largura da margem direita no computador;
    os da Biblioteca visual com muitos rótulos e altura moderada sobem de 440 para 520 px."""
    def f(m):
        fig = m.group(0)
        cab = fig[:fig.find(">") + 1]
        if "<svg" not in fig or "class=" not in cab: return fig
        vb = re.search(r'viewBox="\s*[\d.\-]+[ ,]+[\d.\-]+[ ,]+([\d.]+)[ ,]+([\d.]+)"', fig, flags=re.I)
        if not vb: return fig
        vw, vh = float(vb.group(1)), float(vb.group(2))
        textos = len(re.findall(r"<text\b", fig))
        extra = ""
        if "sf-visual" in cab:
            if textos >= 14 and vh <= 700: extra = " detalhado"
        elif vw >= 600: extra = " larga"
        return fig.replace(cab, re.sub(r'class="([^"]*)"', lambda x: f'class="{x.group(1)}{extra}"', cab, count=1), 1) if extra else fig
    return re.sub(r"<figure\b.*?</figure>", f, h, flags=re.S)

def _numerar_figuras(h):
    """FIG. 01, 02… nas fotos e diagramas (vídeos e capas de vídeo do YouTube ficam de fora)."""
    n = [0]
    def f(m):
        fig = m.group(0)
        cab = fig[:fig.find(">") + 1]
        if "video-yt" in cab or "<video" in fig or "<figcaption" not in fig or not re.search(r"<img\b|<svg\b", fig):
            return fig
        n[0] += 1
        return re.sub(r"(<figcaption[^>]*>)", lambda x: x.group(1) + f'<span class="fig-n">FIG. {n[0]:02d} —</span> ', fig, count=1)
    return re.sub(r"<figure\b.*?</figure>", f, h, flags=re.S)

def _tabelas(h):
    """Cada tabela num contêiner com rolagem própria (no celular, a página não rola para o lado)."""
    def rotulo(tab):
        ths = [re.sub(r"\s+", " ", html.unescape(sem_tags(x))).strip() for x in re.findall(r"<th\b[^>]*>(.*?)</th>", tab, flags=re.S)][:4]
        return e("Tabela" + (": " + ", ".join(t for t in ths if t) if any(ths) else ""))
    dica = '<p class="tabela-dica" aria-hidden="true">Deslize a tabela para os lados →</p>'
    def f(m):
        antes, tab = m.group(1) or "", m.group(2)
        if antes:  # já vinha num <div class="tabela">
            return f'{dica}<div class="tabela tabela-rola" role="region" tabindex="0" aria-label="{rotulo(tab)}">{tab}'
        return f'{dica}<div class="tabela-rola" role="region" tabindex="0" aria-label="{rotulo(tab)}">{tab}</div>'
    return re.sub(r'(<div class="tabela">\s*)?(<table\b.*?</table>)', f, h, flags=re.S)

def _seguranca(h):
    """Notas que começam com "Segurança" ganham o destaque de segurança (o rótulo já está no texto)."""
    return re.sub(r'<aside class="nota"([^>]*)>(\s*(?:<strong>|<b>)?\s*Segurança\b)', r'<aside class="nota seguranca"\1>\2', h)

def _dimensoes(h):
    """width/height explícitos e srcset (versões reduzidas) nas fotos locais do corpo."""
    def f(m, tam):
        tag = m.group(0)
        s = re.search(r'src="([^"]+)"', tag)
        if not s: return tag
        extra = ("" if re.search(r"\swidth=", tag) else wh(s.group(1))) + ("" if "srcset=" in tag else resp(s.group(1), tam))
        if not extra: return tag
        return tag[:-2].rstrip() + extra + " />" if tag.endswith("/>") else tag[:-1] + extra + ">"
    h = re.sub(r'<div class="par[^"]*">.*?</div>', lambda mm: re.sub(r"<img\b[^>]*>", lambda x: f(x, TAM["par"]), mm.group(0)), h, flags=re.S)
    return re.sub(r"<img\b[^>]*>", lambda x: f(x, TAM["corpo"]), h)

def _secoes_e_sumario(h):
    """Âncoras nos intertítulos (h2) e lista para o sumário 'Neste artigo'."""
    usados = set(re.findall(r'\bid="([^"]+)"', h)) | {"fontes", "app", "lupa"}
    toc = []
    def f(m):
        attrs, inner = m.group(1), m.group(2)
        texto = re.sub(r"\s+", " ", html.unescape(sem_tags(inner))).strip()
        mid = re.search(r'\bid="([^"]+)"', attrs)
        if mid:
            i, novo = mid.group(1), m.group(0)
        else:
            base = re.sub(r"[^a-z0-9]+", "-", norm(texto)).strip("-")[:56].strip("-") or "secao"
            i, k = base, 2
            while i in usados: i, k = f"{base}-{k}", k + 1
            novo = f'<h2{attrs} id="{i}">{inner}</h2>'
        usados.add(i)
        toc.append((i, texto))
        return novo
    return re.sub(r"<h2\b([^>]*)>(.*?)</h2>", f, h, flags=re.S), toc

def _figura_img(h):
    """Figura marcada inteira como imagem (role="img") passa a marcação para o desenho: assim a legenda
    continua legível para leitores de tela e o botão "Ampliar diagrama" não fica dentro de uma imagem."""
    def f(m):
        fig = m.group(0)
        cab = fig[:fig.find(">") + 1]
        if 'role="img"' not in cab or "<svg" not in fig: return fig
        rot = re.search(r'aria-label="([^"]*)"', cab)
        cab2 = re.sub(r'\s(?:role="img"|aria-label="[^"]*")', "", cab)
        resto = fig[len(cab):]
        def s(mm):
            t = mm.group(0)
            if "role=" not in t: t = t[:-1] + ' role="img">'
            if rot and "aria-label=" not in t: t = t[:-1] + f' aria-label="{rot.group(1)}">'
            return t
        return cab2 + re.sub(r"<svg\b[^>]*>", s, resto, count=1)
    return re.sub(r"<figure\b.*?</figure>", f, h, flags=re.S)

def ajusta_corpo(h):
    """Troca vídeos por capa clicável na versão sem vídeos e aplica a diagramação de livro técnico."""
    if SEM_VIDEOS:
        def troca(m):
            poster = re.search(r'poster="([^"]+)"', m.group(0)).group(1)
            return f'<img src="{poster}" alt="Quadro do vídeo" loading="lazy">'
        h = re.sub(r"<video[^>]*></video>", troca, h)
        h = h.replace("<figcaption>Vídeo da oficina:", "<figcaption>Vídeo da oficina (em breve no canal):")
    h = ligar_marcas(h)
    h = _tema_svg(h)
    h = _figura_img(h)
    h = _classes_diagramas(h)
    h = _licencas(h)
    h = _numerar_figuras(h)
    h = _tabelas(h)
    h = _seguranca(h)
    h = _dimensoes(h)
    return _secoes_e_sumario(h)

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
                    parte = parte[:mm.start()] + f'<a class="marca-link" href="fabricantes.html#{pid}">{n}</a>' + parte[mm.end():]
                    feitas.add(n)
        saida.append(parte)
    return "".join(saida)

os.makedirs(OUT, exist_ok=True)
w = lambda nome, txt: open(os.path.join(OUT, nome), "w", encoding="utf-8").write(txt)
w("style.css", css)
shutil.copy(os.path.join(FONTE, "fotos.js"), os.path.join(OUT, "fotos.js"))
shutil.copy(os.path.join(FONTE, "site.js"), os.path.join(OUT, "site.js"))

def foto_de(a):
    if a.get("capa"): return a["capa"]
    if a["slug"] == "como-montar-sua-oficina": return "media/oficina-desengrosso-entrada.webp"
    imgs = re.findall(r'<img src="([^"]+)"', a["corpo"])
    return next((u for u in imgs if not u.lower().endswith(".png")), imgs[0] if imgs else "media/pedra-itaipava.webp")
POR = {a["slug"]: a for a in A}

# ---- início: revista editorial dinâmica (manual, seção 5) ----
CARTA = [
 "Já procurou como afiar um formão, regular uma plaina ou escolher a lixa certa e só encontrou respostas em inglês, dispersas em vídeos soltos? Boa parte do melhor da marcenaria está em livros, manuais e revistas de outras línguas.",
 "Por isso criei o Serras &amp; Formas: guias práticos, projetos, estudos de ferramentas e resumos comentados de textos de outras línguas, em português e sempre com as fontes. Sou um entusiasta com uma pequena oficina na serra de Petrópolis, não um profissional, e anoto com rigor o que aprendo para que a sua próxima peça saia melhor.",
]
SEGURANCA = "A lâmina que corta a madeira não distingue a fibra do dedo. Este site não substitui cursos, manuais nem a orientação de profissionais. Antes de ligar uma máquina, faça um curso e use proteção."
def primeira_frase(t):
    t = re.sub(r"\s+", " ", t).strip()
    m = re.match(r"(.+?[.!?])(\s|$)", t)
    return m.group(1) if m else t
def img_tag(src, alt, cls="", eager=False, extra="", tam="", corte=None, preservar=False):
    lz = ' fetchpriority="high"' if eager else ' loading="lazy"'
    rc = recorte(src, *corte) if corte and not preservar else None
    if rc:
        attrs = f'src="{e(rc[0])}" srcset="{rc[1]}" sizes="{TAM[tam]}" width="{rc[2][0]}" height="{rc[2][1]}"'
    else:
        attrs = f'src="{e(src)}"{resp(src, TAM[tam]) if tam else ""}{wh(src)}'
    return f'<img {attrs} alt="{e(alt)}"{lz} decoding="async"{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}{extra}>'

_d = INICIO.get("destaque") or {}
dest = POR.get(_d.get("slug")) or A[0]
dest_titulo = _d.get("titulo") or dest["titulo"]
dest_chamada = _d.get("chamada") or primeira_frase(dest["resumo"])
dest_img = _d.get("imagem") or foto_de(dest)
# enquadramento da foto do destaque: "50% 38%" (horizontal, vertical) ou palavras: centro, topo, base, esquerda, direita
_ENQ = {"centro": "center", "topo": "top", "base": "bottom", "esquerda": "left", "direita": "right"}
def enquadramento(v):
    v = " ".join(_ENQ.get(x, x) for x in str(v or "").lower().split())
    return v if re.fullmatch(r"((\d{1,3}(\.\d+)?%|center|top|bottom|left|right)\s*){1,2}", v) else ""
dest_enq = enquadramento(_d.get("enquadramento"))
recentes = [a for a in A if a is not dest][:3]  # sem duplicar o destaque
usadas_inicio = [dest_img]

def cartao_novo(a):
    src = foto_de(a); usadas_inicio.append(src)
    return (f'<article class="ini-card"><a href="{pag_artigo(a)}">{img_tag(src, a["titulo"], tam="cartao")}'
            f'<span class="eyebrow">{e(SEC[a["secao"]][1])}</span><h3>{e(a["titulo"])}</h3></a></article>')
def cartao_guia(g):
    a = POR.get(g.get("slug"))
    if not a: return ""
    src = g.get("imagem") or foto_de(a); usadas_inicio.append(src)
    return (f'<article class="ini-guia"><a href="{pag_artigo(a)}">{img_tag(src, ALTS.get(chave_img(src)) or a["titulo"], tam="guia", corte=(*foco(enquadramento(g.get("enquadramento"))), 1.5), preservar=g.get("preservar", False))}'
            f'<h3>{e(g.get("titulo") or a["titulo"])}</h3><p>{e(g.get("texto") or primeira_frase(a["resumo"]))}</p></a></article>')
def foto_oficina(o):
    usadas_inicio.append(o["imagem"])
    return f'<a href="galeria.html">{img_tag(o["imagem"], o.get("alt") or o.get("legenda", ""), tam="cartao")}<span>{e(o.get("legenda", ""))}</span></a>'
familias = "".join(
    f'<div class="ini-familia"><h3>{e(nome)}</h3><ul>'
    + "".join(f'<li><a href="{pag_secao(s)}">{e(SEC[s][1])}<span aria-hidden="true">→</span></a></li>' for s in ss if s in SEC)
    + "</ul></div>" for nome, ss in FAMILIAS)
pautas = "".join(f'<li><small>{e(x["s"])} · {e(x["st"])}</small><b>{e(x["t"])}</b><span>{e(x["d"])}</span></li>' for x in PAUTAS)
bloco_pautas = (f'<section class="ini-sec ini-baixo" aria-labelledby="pautas-t"><div class="ini-cab"><div><span class="eyebrow">Próximos artigos</span><h2 id="pautas-t">Em preparação</h2></div></div>'
                f'<p class="ini-intro">Pautas planejadas, ainda não publicadas.</p><ul class="ini-pautas">{pautas}</ul></section>') if PAUTAS else ""
FOTO_CULTURA = "media/morito-retrato-plaina.webp"
FOTO_SOBRE = "media/morito-curso-capa.jpg"

html_novos = "".join(cartao_novo(a) for a in recentes)
html_guias = "".join(cartao_guia(g) for g in INICIO.get("comece_por_aqui", []))
html_oficina = "".join(foto_oficina(o) for o in INICIO.get("da_oficina", []))
usadas_inicio += [FOTO_CULTURA, FOTO_SOBRE]
creditos = []
if any(u in CURSO_MORITO for u in usadas_inicio):
    creditos.append("Fotos do curso no Estúdio de Móveis Morito Ebine: Rafael Mollica")
for u in dict.fromkeys(usadas_inicio):
    c = credito_html(u)
    if u not in CURSO_MORITO and c and c not in creditos: creditos.append(c)
bloco_creditos = f'<p class="ini-creditos">Créditos das imagens desta página: {"; ".join(creditos)}.</p>' if creditos else ""

inicio = f"""<div class="wrap">
<h1 class="sr">Serras &amp; Formas: artigos e técnicas de marcenaria em português</h1>
<section class="ini-destaque" aria-labelledby="destaque-t">
 <a class="ini-destaque-foto" href="{pag_artigo(dest)}" tabindex="-1" aria-hidden="true">{img_tag(dest_img, ALTS.get(chave_img(dest_img)) or dest["titulo"], eager=True, tam="destaque", corte=(*foco(dest_enq), 4/3), preservar=_d.get("preservar", False))}</a>
 <div class="ini-destaque-txt"><span class="eyebrow">Em destaque · {e(SEC[dest["secao"]][1])}</span>
  <h2 class="manchete {classe_tamanho(dest_titulo, 42, 64)}" id="destaque-t"><a href="{pag_artigo(dest)}">{e(dest_titulo)}</a></h2>
  <p class="ini-desc">{e(dest_chamada)}</p>
  <a class="cta" href="{pag_artigo(dest)}" aria-label="Ler o artigo: {e(dest["titulo"])}">Ler o artigo →</a>
  <form class="ini-busca" action="biblioteca.html" method="get" role="search" aria-label="Buscar na biblioteca"><label for="ini-q">Buscar no acervo</label><div class="ini-busca-linha"><input id="ini-q" name="q" type="search" placeholder="Ex.: plaina, encaixe, Nakashima…" required><button type="submit">Buscar</button></div><p>Pesquise por técnica, ferramenta, autor ou palavra-chave.</p></form></div>
</section>

<section class="ini-sec ini-novos" aria-labelledby="novos-t">
 <div class="ini-cab"><h2 id="novos-t">Novos no acervo</h2><a href="biblioteca.html">Ver todos os artigos →</a></div>
 <div class="ini-cards">{html_novos}</div>
</section>

<section class="ini-sec ini-baixo" aria-labelledby="guias-t">
 <div class="ini-cab"><div><span class="eyebrow">01 · Fundamentos</span><h2 id="guias-t">Comece por aqui</h2></div><a href="biblioteca.html">Explorar a biblioteca →</a></div>
 <p class="ini-intro">Quatro leituras para construir uma base sólida na marcenaria.</p>
 <div class="ini-guias">{html_guias}</div>
</section>

<section class="ini-sec ini-baixo ini-assuntos" aria-labelledby="assuntos-t">
 <div class="ini-cab"><div><span class="eyebrow">02 · Biblioteca</span><h2 id="assuntos-t">Explore por assunto</h2></div><a href="biblioteca.html">Todos os artigos →</a></div>
 <nav class="ini-familias" aria-label="Volumes da biblioteca">{familias}</nav>
</section>

<section class="ini-sec ini-baixo" aria-labelledby="cultura-t">
 <div class="ini-cab"><div><span class="eyebrow">03 · Além da oficina</span><h2 id="cultura-t">Aprender com quem faz</h2></div><a href="referencias.html">Ver referências →</a></div>
 <div class="ini-cultura-grade">
  <figure class="ini-cultura-foto"><a href="{pag_secao("mestres")}" tabindex="-1" aria-hidden="true">{img_tag(FOTO_CULTURA, "Morito Ebine aplainando na bancada do seu ateliê", tam="cultura")}</a><figcaption>O mestre Morito Ebine na bancada do seu ateliê. Foto: Rafael Mollica.</figcaption></figure>
  <div class="ini-cultura-txt"><h3>Mestres e referências</h3><p>Gente que ensina a olhar a madeira, dominar as ferramentas e construir melhor.</p><ul class="ini-mestres-lista"><li><a href="artigo-afiacao-metodo-morito.html"><strong>Morito Ebine</strong></a><span>Afiação e tradição japonesa</span><a class="ini-mestre-curso" href="https://www.moritoebine.com/register-list.php?param=cursos" target="_blank" rel="noopener noreferrer">Cursos ↗</a></li><li><a href="artigo-curso-cadeiras-adrian-ferrazzutti-fernando-belchior.html"><strong>Fernando Belchior</strong></a><span>Marcenaria fina e formação prática</span><a class="ini-mestre-curso" href="https://www.fernandobelchior.com.br/cursospresenciais" target="_blank" rel="noopener noreferrer">Cursos ↗</a></li><li><a href="artigo-curso-cadeiras-adrian-ferrazzutti-fernando-belchior.html"><strong>Adrian Ferrazzutti</strong></a><span>Design e construção de cadeiras</span></li><li><a href="artigo-james-krenov-o-marceneiro-impraticavel.html"><strong>James Krenov<sup title="Falecido" style="font-size:.62em;line-height:0;vertical-align:super;font-weight:500;margin-left:.18em;color:var(--nogueira)">†</sup></strong></a><span>Madeira, precisão e sensibilidade</span></li><li><a href="artigo-sam-maloof-o-marceneiro-das-cadeiras-de-balanco.html"><strong>Sam Maloof<sup title="Falecido" style="font-size:.62em;line-height:0;vertical-align:super;font-weight:500;margin-left:.18em;color:var(--nogueira)">†</sup></strong></a><span>Cadeiras e formas escultóricas</span></li><li><a href="https://www.oebanista.com.br/workshops/"><strong>Ricardo Graham Ferreira</strong></a><span>Ferramentas manuais e encaixes</span></li></ul><a class="cta" href="secao-mestres.html">Conhecer outros mestres e livros →</a>
<div class="ini-subref"><h3>Escolas e cursos</h3><p>Nenhum livro, nenhum vídeo substitui a mão de um mestre corrigindo a sua. <strong>Procure aulas práticas com orientação de profissionais.</strong></p><ul class="ini-escolas-lista"><li><a href="escolas.html#sp">Stopa Lab</a><span>São Paulo, SP</span></li><li><a href="escolas.html#rs">Fabrique</a><span>Porto Alegre, RS</span></li><li><a href="escolas.html#rj">Studio Carvas</a><span>Rio de Janeiro, RJ</span></li><li><a href="escolas.html#rj">Craftwerk</a><span>Rio de Janeiro, RJ</span></li><li><a href="escolas.html#sp">Escola da Marcenaria · Leo Madeiras</a><span>Barueri, SP</span></li><li><a href="escolas.html#sc">Marcenaria do Bosque</a><span>Campo Alegre, SC</span></li></ul><a class="cta" href="escolas.html">Consultar todas as escolas e cursos →</a></div></div>
 </div>
</section>

<section class="ini-sec ini-baixo" aria-labelledby="oficina-t">
 <div class="ini-cab"><div><span class="eyebrow">04 · Na prática</span><h2 id="oficina-t">Da oficina</h2></div><a href="galeria.html">Visitar a galeria →</a></div>
 <div class="ini-oficina-grade">{html_oficina}</div>
</section>

{bloco_pautas}

<section class="ini-sobre ini-baixo" id="sobre" aria-labelledby="sobre-t">
 <figure>{img_tag(FOTO_SOBRE, "O autor com o mestre Morito Ebine", tam="sobre")}</figure>
 <div><span class="eyebrow">05 · Sobre o projeto</span><h2 id="sobre-t">Um caderno aberto de marcenaria</h2>
 {"".join(f"<p>{p}</p>" for p in CARTA)}
 <div class="assina">{ASSINATURA}<span>Petrópolis, Serra Fluminense</span></div><p><a class="cta" href="contato.html">Envie uma dúvida, crítica ou sugestão →</a></p></div>
</section>

<aside class="ini-seguranca" id="seguranca" aria-labelledby="seguranca-t">
 <h2 id="seguranca-t">Atenção à segurança</h2>
 <div><p>{SEGURANCA}</p></div>
</aside>
{bloco_creditos}
</div>"""

LD_SITE = {"@context": "https://schema.org", "@type": "WebSite", "name": "Serras & Formas", "url": DOM.rstrip("/") + "/", "inLanguage": "pt-BR",
  "description": "Biblioteca de marcenaria em português: técnicas, ferramentas manuais, afiação, encaixes, madeiras e mestres.",
  "potentialAction": {"@type": "SearchAction", "target": DOM.rstrip("/") + "/biblioteca.html?q={search_term_string}", "query-input": "required name=search_term_string"}}
w("index.html", pagina("index.html", "Serras & Formas: marcenaria em português, técnicas e ferramentas",
  "Biblioteca de marcenaria em português: afiação, ferramentas manuais, encaixes, madeiras brasileiras, máquinas e grandes mestres, sempre com as fontes.",
  inicio, "inicio", imagem="media/plaina-stanley-morito.webp", ld=[LD_SITE], classe="pg-inicio"))

# ---- biblioteca (lista completa + busca no navegador) ----
# Busca com relevância: título > palavras-chave > descrição e resumo > corpo; empate pela data (mais recente
# primeiro; a palavra exata no título vale 1 ponto a mais que o plural). Sem busca, a lista fica em ordem cronológica. Palavras-chave = campo opcional "palavras" do
# artigo + palavras do endereço (slug) + seção + intertítulos (h2/h3).
def _palavras_chave(a):
    inter = " ".join(sem_tags(x) for x in re.findall(r"<h[23][^>]*>(.*?)</h[23]>", re.sub(r"<svg\b.*?</svg>", " ", a["corpo"], flags=re.S), flags=re.S))
    extra = a.get("palavras") or ""
    if isinstance(extra, list): extra = " ".join(extra)
    return " ".join([extra, a["slug"].replace("-", " "), SEC[a["secao"]][1], html.unescape(inter)])
_limpa = lambda t: re.sub(r"\s+", " ", norm(html.unescape(sem_tags(t)))).strip()
indice = [{"s": a["secao"], "t": _limpa(a["titulo"]), "k": _limpa(_palavras_chave(a)),
           "d": _limpa((a.get("descricao") or "") + " " + a["resumo"]),
           "c": _limpa(re.sub(r"<svg\b.*?</svg>", " ", a["corpo"], flags=re.S))} for a in A]
chips = '<button type="button" data-s="" aria-pressed="true">Todas</button>' + "".join(f'<button type="button" data-s="{sid}" aria-pressed="false">{nome}</button>' for sid, nome, _ in SECOES if conta(sid))
bib = f"""<div class="wrap">
<div class="cabeca"><div class="trilha"><a href="index.html">Início</a> / Biblioteca</div><h1>Biblioteca</h1><p>Todo o acervo, do mais recente ao mais antigo, como as tábuas de uma pilha bem organizada. Busque por palavra ou filtre por seção.</p></div>
<div class="filtro" role="search">{LUPA}<label class="sr" for="q">Buscar no acervo</label><input id="q" type="search" placeholder="Buscar no acervo" autocomplete="off"></div>
<div class="chips" role="group" aria-label="Filtrar por seção" id="chips" style="margin-top:14px">{chips}</div>
<p class="contagem" id="cont" aria-live="polite">{plural(len(A),"artigo","artigos")}</p>
<ul class="lista" id="todos">{"".join(item_lista(a) for a in A)}</ul>
<p class="vazio" id="vazio" hidden>Nada encontrado. Tente outra palavra, como “plaina” ou “madeira”.</p>
</div>
<script>
{{
const S = {json.dumps([x["s"] for x in indice])};   // seção de cada artigo (filtro); o texto para a busca vem de busca.json
let I = null, pedido = null;
const carrega = () => pedido || (pedido = fetch("busca.json").then(r => r.json()).then(j => (I = j)).catch(() => (pedido = null)));
const q = document.getElementById("q"), ul = document.getElementById("todos"), lis = [...ul.children], chips = document.getElementById("chips");
let sec = "";
const norm = s => s.normalize("NFD").replace(/[\\u0300-\\u036f]/g, "").toLowerCase();
const esc = s => s.replace(/[.*+?^${{}}()|[\\]\\\\]/g, "\\\\$&");
// formão/formões, afiação/afiações: o singular acha o plural e vice-versa; a palavra casa pelo começo
function variantes(t) {{ const v = [t];
  if (/[^c]ao$/.test(t)) v.push(t.slice(0, -2) + "oes", t.slice(0, -2) + "aes");
  if (/cao$/.test(t)) v.push(t.slice(0, -3) + "coes");
  if (/(oes|aes)$/.test(t)) v.push(t.slice(0, -3) + "ao");
  const rs = v.map(x => new RegExp("(^|[^a-z0-9])" + esc(x)));
  rs.exata = new RegExp("(^|[^a-z0-9])" + esc(t) + "([^a-z0-9]|$)");   // a palavra exata no título vale 1 ponto a mais
  return rs; }}
function nota(i, termos, frase) {{
  let total = 0;
  for (const rs of termos) {{
    const tem = campo => rs.some(r => r.test(I[i][campo]));
    const n = (tem("t") ? 8 + (rs.exata.test(I[i].t) ? 1 : 0) : 0) + (tem("k") ? 4 : 0) + (tem("d") ? 2 : 0) + (tem("c") ? 1 : 0);
    if (!n) return 0;               // todas as palavras precisam aparecer
    total += n;
  }}
  if (frase && I[i].t.includes(frase)) total += 16;
  return total;
}}
async function desenha() {{
  const t = norm(q.value.trim()).replace(/[^a-z0-9 \\-]/g, " ").trim();
  const palavras = t.split(/\\s+/).filter(x => x.length > 1);
  if (palavras.length && !I) {{ await carrega(); if (!I) return; }}
  const termos = palavras.map(variantes), frase = palavras.length > 1 ? palavras.join(" ") : "";
  const notas = lis.map((li, i) => (!sec || S[i] === sec) ? (palavras.length ? nota(i, termos, frase) : 1) : 0);
  const ordem = lis.map((li, i) => i).sort((a, b) => palavras.length ? (notas[b] - notas[a]) || (a - b) : a - b);
  let n = 0;
  ordem.forEach(i => {{ const ok = notas[i] > 0; lis[i].hidden = !ok; if (ok) n++; ul.appendChild(lis[i]); }});
  document.getElementById("cont").textContent = n + (n === 1 ? " artigo" : " artigos") + (t ? " para “" + q.value.trim() + "”, do mais relevante ao menos relevante" : "");
  document.getElementById("vazio").hidden = n > 0;
}}
chips.addEventListener("click", ev => {{ const b = ev.target.closest("button"); if (!b) return; sec = b.dataset.s; chips.querySelectorAll("button").forEach(x => x.setAttribute("aria-pressed", x === b)); desenha(); }});
q.addEventListener("input", desenha);
q.addEventListener("focus", carrega, {{ once: true }});
const p = new URLSearchParams(location.search).get("q"); if (p) {{ q.value = p; desenha(); }}
if (location.hash === "#q") q.focus();
}}
</script>"""
w("busca.json", json.dumps([{k: x[k] for k in ("t", "k", "d", "c")} for x in indice], ensure_ascii=False, separators=(",", ":")))
w("biblioteca.html", pagina("biblioteca.html", "Biblioteca — Serras & Formas", "Todos os artigos de marcenaria do acervo Serras & Formas, com busca e filtro por seção.", bib, "biblioteca", classe="pg-lista"))

# ---- seções ----
for sid, nome, desc in SECOES:
    lista = [a for a in A if a["secao"] == sid]
    corpo = f'<div class="wrap"><div class="cabeca"><div class="trilha"><a href="index.html">Início</a> / <a href="biblioteca.html">Biblioteca</a> / Seção</div><span class="eyebrow" style="margin-bottom:10px">{e(FAMILIA_DE.get(sid, ""))}</span><h1>{nome}</h1><p>{desc}</p></div>'
    extra = ""
    if sid == "formacao":
        extra = f'<li data-s="formacao"><a href="escolas.html"><h2>Escolas de marcenaria no Brasil</h2><p>Mestres e escolas brasileiras com cursos presenciais: {len(ESCOLAS)} opções em oito estados, de Porto Alegre a Recife. Consulte os cursos por estado.</p><span class="meta"><b>Formação</b>Lista por estado</span></a></li>'
    corpo += (f'<p class="contagem">{plural(len(lista) + (1 if extra else 0),"item","itens") if extra else plural(len(lista),"artigo","artigos")}</p><ul class="lista">{extra}{"".join(item_lista(a) for a in lista)}</ul>' if lista
              else '<div class="vazio">Esta seção ainda não tem artigos. Os primeiros chegam em breve.</div>') + "</div>"
    lds = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
      {"@type": "ListItem", "position": 1, "name": "Biblioteca", "item": DOM.rstrip("/") + "/biblioteca.html"},
      {"@type": "ListItem", "position": 2, "name": nome, "item": DOM.rstrip("/") + "/" + pag_secao(sid)}]}]
    capa_sec = next((foto_de(a) for a in lista if not foto_de(a).startswith("http")), "media/logo-serras-formas.webp")
    w(pag_secao(sid), pagina(pag_secao(sid), f"{nome}: guias de marcenaria em português — Serras & Formas",
      f"{desc} {plural(len(lista), 'artigo', 'artigos')} em português, com fontes e fotos.", corpo, "biblioteca", imagem=capa_sec, ld=lds, classe="pg-lista"))


# ---- "Leia também": artigos relacionados por proximidade temática ----
# TF-IDF com pesos por campo (título ×3, descrição e intertítulos ×2, texto ×1), similaridade do cosseno,
# mais um bônus pequeno para a mesma seção e um maior quando um artigo cita o outro no texto.
_STOP = set("""a o e de da do das dos em no na nas nos para com um uma uns umas que por como seu sua seus suas os as ao aos à às mais
 sem sobre entre cada quando onde quem qual pela pelo pelas pelos este esta isso essa esse isto aquele aquela muito muita muitos
 muitas pouco mesmo mesma tambem também ainda depois antes porque pois tudo todo toda todos todas nada nem mas ou se ja já ser
 sao são era foi tem ter vai vem fica ficam faz fazer pode podem deve devem outro outra outros outras ate até bem mal so só
 voce você ele ela eles elas meu minha nosso nossa lhe isso aqui ali assim entao então cada vez vezes onde
 artigo artigos texto foto fotos imagem figura video videos vídeo vídeos site serras formas""".split())
_SUF_DERIV = ("amentos", "imentos", "amento", "imento", "adoras", "adores", "acoes", "icoes", "acao", "icao", "adora", "ador",
              "agens", "agem", "adeiras", "adeira", "ados", "adas", "idos", "idas", "ando", "endo", "indo", "ado", "ada", "ido", "ida", "ar", "er", "ir")
_SUF_FLEX = ("as", "os", "es", "a", "o", "e", "s")
def _stem(w):
    """Radical simples em português: afiar/afiação/afiado → afi; plaina/plainas → plain; formão/formões → formao."""
    if w.endswith(("oes", "aes")) and not w.endswith(("coes", "soes")) and len(w) > 5: return w[:-3] + "ao"
    if w.endswith("ao") and not w.endswith(("cao", "sao")) and len(w) > 4: return w
    for suf in _SUF_DERIV:
        if w.endswith(suf) and len(w) - len(suf) >= 3: return w[:-len(suf)]
    for suf in _SUF_FLEX:
        if w.endswith(suf) and len(w) - len(suf) >= 4: return w[:-len(suf)]
    return w
def _palavras(t):
    return [_stem(w) for w in re.findall(r"[a-z][a-z0-9\-]+", norm(html.unescape(t))) if len(w) > 3 and w not in _STOP and not w.isdigit()]
# vocabulário de assunto: palavras que aparecem em algum título, descrição ou resumo do acervo
_VOCAB = {w for a in A for w in _palavras(a["titulo"] + " " + (a.get("descricao") or "") + " " + a["resumo"])}
def _vetor_bruto(a):
    corpo = re.sub(r"<svg\b.*?</svg>|<span class=\"(?:credito|sf-credit)\">.*?</span>", " ", a["corpo"], flags=re.S)
    inter = " ".join(re.findall(r"<h[23][^>]*>(.*?)</h[23]>", corpo, flags=re.S))
    c = Counter()
    for peso, txt in ((6, a["titulo"]), (3, (a.get("descricao") or "") + " " + a["resumo"]), (2, sem_tags(inter)), (1, sem_tags(corpo))):
        for w in _palavras(sem_tags(txt)): c[w] += peso if (peso > 1 or w in _VOCAB) else 0.25
    return c
from collections import Counter
_BRUTO = {a["slug"]: _vetor_bruto(a) for a in A}
_DF = Counter(w for v in _BRUTO.values() for w in v)
_N = len(A)
def _tfidf(v):
    x = {w: (1 + math.log(1 + n)) * math.log(_N / _DF[w]) for w, n in v.items() if _DF[w] < _N}
    nrm = math.sqrt(sum(y * y for y in x.values())) or 1
    return {w: y / nrm for w, y in x.items()}
_VET = {k: _tfidf(v) for k, v in _BRUTO.items()}
_LINKS = {a["slug"]: set(re.findall(r'href="artigo-([^"#]+)\.html', a["corpo"])) for a in A}
def _nota(a, b):
    va, vb = _VET[a["slug"]], _VET[b["slug"]]
    if len(va) > len(vb): va, vb = vb, va
    cos = sum(y * vb.get(w, 0) for w, y in va.items())
    cita = b["slug"] in _LINKS[a["slug"]] or a["slug"] in _LINKS[b["slug"]]
    return cos + (0.03 if b["secao"] == a["secao"] else 0) + (0.10 if cita else 0)
_REL = {a["slug"]: sorted((b for b in A if b["slug"] != a["slug"]), key=lambda b: _nota(a, b), reverse=True)[:3] for a in A}
# Artigo que nenhum outro indica entra no lugar do 3º de um anfitrião só se for quase tão próximo quanto ele
# (pelo menos 75% da nota do substituído: a proximidade temática tem prioridade; todo artigo continua
# a ter links na Biblioteca e na sua seção).
for _o in A:
    _rec = lambda: Counter(y["slug"] for v in _REL.values() for y in v)
    if _rec()[_o["slug"]]: continue
    cont = _rec()
    for host in sorted((h for h in A if h["slug"] != _o["slug"]), key=lambda h: _nota(h, _o), reverse=True)[:5]:
        ult = _REL[host["slug"]][-1]
        if cont[ult["slug"]] > 1 and _nota(host, _o) >= 0.75 * _nota(host, ult):
            _REL[host["slug"]][-1] = _o; break
def relacionados(a, n=3): return _REL[a["slug"]][:n]
def bloco_leia(a):
    cs = "".join(f'<a href="{pag_artigo(b)}">{img_tag(miniatura(b), b["titulo"], tam="leia", corte=(*foco(enquadramento(b.get("enquadramento_capa"))), 1.5), preservar=b.get("preservar_capa", False))}<span class="lt-sec">{e(SEC[b["secao"]][1])}</span><strong>{e(b["titulo"])}</strong></a>' for b in relacionados(a))
    return f'<aside class="leia-tambem" aria-label="Leia também"><h2>Leia também</h2><div class="lt-grade">{cs}</div></aside>'

# ---- artigos: livro técnico ilustrado (manual, seção 6) ----
def capa_artigo(a):
    """Capa da abertura: a capa do artigo ou, sem ela, a primeira foto do corpo (nunca capa de vídeo
    ou de PDF). Foto externa só entra se o crédito estiver publicado na legenda dela."""
    src = a.get("capa")
    if not src:
        for fig in re.findall(r"<figure\b.*?</figure>", a["corpo"], flags=re.S):
            if "video-yt" in fig[:80] or "<video" in fig: continue
            m = re.search(r'<img\b[^>]*src="([^"]+)"', fig)
            if m and not m.group(1).lower().endswith(".png") and "ytimg.com" not in m.group(1):
                src = m.group(1); break
    if not src: return None
    leg = LEGENDAS.get(chave_img(src))
    if not leg and src in CURSO_MORITO: leg = "Foto do curso no Estúdio de Móveis Morito Ebine: Rafael Mollica."
    if not leg and src in ORIGEM_CAPA: leg = ORIGEM_CAPA[src]
    if leg: leg = _licencas(leg)
    if src.startswith("http") and not leg: return None
    return src, ALTS.get(chave_img(src)) or a["titulo"], leg

for a in A:
    s = SEC[a["secao"]]
    irm = [x for x in A if x["secao"] == a["secao"]]
    i = irm.index(a); ant = irm[i+1] if i + 1 < len(irm) else None; prox = irm[i-1] if i > 0 else None
    corpo_html, toc = ajusta_corpo(a["corpo"])
    fontes = ""
    if a.get("fontes"):
        fontes = '<section class="fontes" id="fontes" aria-labelledby="fontes-t"><h2 id="fontes-t">Fontes e leitura complementar</h2><ul>' + "".join((f'<li><a href="{e(f["u"])}" target="_blank" rel="noopener">{e(f["t"])}</a></li>' if f.get("u") else f'<li>{e(f["t"])}</li>') for f in a["fontes"]) + "</ul></section>"
    viz = ""
    if ant or prox:
        viz = '<nav class="vizinhos" aria-label="Outros artigos da seção">'
        if ant: viz += f'<a href="{pag_artigo(ant)}"><small>Anterior</small>{e(ant["titulo"])}</a>'
        if prox: viz += f'<a class="prox" href="{pag_artigo(prox)}"><small>Próximo</small>{e(prox["titulo"])}</a>'
        viz += "</nav>"
    itens = [(f"#{i_}", f"{n:02d}", t) for n, (i_, t) in enumerate(toc, 1)]
    if fontes: itens.append(("#fontes", "", "Fontes e leitura complementar"))
    lista_toc = "".join(f'<li><a href="{h}"><span>{n}</span>{e(t)}</a></li>' for h, n, t in itens)
    com_sumario = len(toc) >= 3
    sumario = (f'<nav class="sumario" aria-label="Neste artigo"><h2>Neste artigo</h2><ol>{lista_toc}</ol></nav>' if com_sumario else '<div class="sumario-vazio" aria-hidden="true"></div>')
    sumario_movel = f'<details class="sumario-movel"><summary>Neste artigo</summary><nav aria-label="Neste artigo (celular)"><ol>{lista_toc}</ol></nav></details>' if com_sumario else ""
    cp = capa_artigo(a)
    capa_html = ""
    if cp:
        src, alt, leg = cp
        capa_html = f'<figure class="capa">{img_tag(src, alt, eager=True, tam="capa")}{f"<figcaption>{leg}</figcaption>" if leg else ""}</figure>'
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
<nav class="trilha" aria-label="Trilha"><a href="index.html">Início</a> / <a href="biblioteca.html">Biblioteca</a> / <a href="{pag_secao(s[0])}">{s[1]}</a></nav>
<header class="mast{"" if capa_html else " sem-capa"}">
<div><span class="eyebrow">{e(s[1])} · {e(a["tipo"])}</span>
<h1 class="{classe_tamanho(a["titulo"], 45, 75)}">{e(a["titulo"])}</h1>
<p class="deck">{e(a["resumo"])}</p>
<p class="meta"><span>{data_br(a["data"])}</span><span>{minutos(a)} min de leitura</span></p></div>
{capa_html}
</header>
<div class="leitura-grade">
{sumario}
<div class="leitura-col">
{sumario_movel}
<div class="corpo">{corpo_html}</div>
{fontes}{bloco_leia(a)}{viz}
<p class="voltar"><a href="biblioteca.html">Voltar à biblioteca →</a></p>
</div>
</div>
</article></div>"""
    w(pag_artigo(a), revisar(a["slug"], pagina(pag_artigo(a), f"{a['titulo']} — Serras & Formas", a.get("descricao") or a["resumo"], corpo, "biblioteca", imagem=capa, tipo="article", ld=[ld, trilha], publicado=a["data"], classe="pg-artigo")))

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
refs = f'<div class="wrap"><div class="cabeca"><div class="trilha"><a href="index.html">Início</a> / Referências</div><h1>Referências</h1><p>{total} canais, sites, cursos online, livros, revistas e lojas de mais de dez países, comentados em português. Aqui está o que se aprende pela tela ou pelo papel, à espera da bancada. Para ter aula presencial, veja <a href="escolas.html">Escolas e cursos</a>. Uma seleção maior de sites, por língua, está em <a href="artigo-sites-de-marcenaria-pelo-mundo.html">Sites de marcenaria pelo mundo</a>. Quem faz as ferramentas? Veja os <a href="fabricantes.html">fabricantes e lojas pelo mundo</a>.</p></div>'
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
  "Canais de YouTube, sites e cursos online, livros, editoras, revistas e lojas de marcenaria do Brasil, EUA, Inglaterra, Japão, França e outros países.", refs, "referencias", classe="pg-lista"))

# ---- escolas ----
def texto_escola(x):
    foto = x.get("imagem")
    if not foto:
        return e(x["d"])
    alt = e(foto["alt"])
    if "src" in foto:
        origem = e(foto.get("credito", "Acervo Serras & Formas"))
        pos = e(foto.get("pos", "50% 50%"))
        img = f'<img class="escola-foto" width="144" height="144" loading="lazy" decoding="async" referrerpolicy="no-referrer" src="{e(foto["src"])}" alt="{alt}" title="{alt} · {origem}" style="object-position:{pos}">'
    else:
        linha, coluna = divmod(foto["encaixe"], 4)
        pos = f'--x:{(coluna*1.025+.0125)/3.1*100:.3f}%;--y:{(linha*1.025+.0125)/3.1*100:.3f}%'
        img = f'<span class="escola-foto escola-encaixe" style="{pos}" role="img" aria-label="Ilustração por IA. {alt}" title="{alt} · Ilustração por IA"></span>'
    return img + e(x["d"])

def paragrafo_escola(x):
    return f'<p class="escola-texto">{texto_escola(x)}</p>'

UFS = {"SP": "São Paulo", "RJ": "Rio de Janeiro", "SC": "Santa Catarina", "RS": "Rio Grande do Sul", "MG": "Minas Gerais", "PR": "Paraná", "BA": "Bahia", "PE": "Pernambuco"}
por_uf = {}
for x in ESCOLAS:
    uf = x["local"].rsplit(",", 1)[-1].strip()
    por_uf.setdefault(uf, []).append(x)
ordem = sorted(por_uf, key=lambda u: (-len(por_uf[u]), UFS.get(u, u)))
esc = f'<div class="wrap"><div class="cabeca"><div class="trilha"><a href="index.html">Início</a> / Escolas e cursos</div><h1>Escolas e cursos de marcenaria no Brasil</h1><p>Nenhum livro, nenhum vídeo substitui a mão de um mestre corrigindo a sua. Minha recomendação mais importante para quem começa é ter aulas práticas com orientação de profissionais. Aqui estão {len(ESCOLAS)} escolas e mestres, separados por estado. Confirme diretamente com cada um as turmas, os requisitos e a disponibilidade.</p></div>'
esc += '<div class="paises claro" style="margin-bottom:12px">' + "".join(f'<a href="#{u.lower()}">{UFS.get(u, u)}</a>' for u in ordem) + "</div>"
esc += '<p class="nota-escolas">As fotos de divulgação vêm das páginas das escolas e dos cursos. A foto com Morito Ebine é do meu acervo. As imagens marcadas com IA ilustram encaixes e não são registros das aulas.</p>'
for u in ordem:
    esc += f'<section class="ref-cat" id="{u.lower()}"><h2>{UFS.get(u, u)}</h2><div class="refs">'
    for x in por_uf[u]:
        href = e(x["u"]) if x["u"] else "#"
        alvo = ' target="_blank" rel="noopener"' if x["u"] else ""
        esc += f'<a href="{href}"{alvo}><span class="tipo">{e(x["local"])}</span><strong>{e(x["nome"])}</strong>{paragrafo_escola(x)}<em>{e(x.get("em") or ("Site e cursos" if x["u"] else "Agenda a confirmar"))}</em></a>'
    esc += "</div></section>"
esc += '<p class="lede" style="margin:28px 0 0">No exterior: escolas nos <a href="artigo-escolas-de-marcenaria-eua.html">Estados Unidos</a>, no <a href="artigo-escolas-de-marcenaria-canada.html">Canadá</a>, na <a href="artigo-escolas-de-marcenaria-reino-unido.html">Inglaterra e Escócia</a>, na <a href="artigo-escolas-de-marcenaria-franca.html">França</a>, na <a href="artigo-escolas-de-marcenaria-espanha.html">Espanha</a> e <a href="artigo-escolas-de-marcenaria-pelo-mundo.html">pelo mundo</a>.</p></div>'
w("escolas.html", pagina("escolas.html", "Escolas e cursos de marcenaria no Brasil — Serras & Formas",
  "Onde aprender marcenaria no Brasil? Consulte escolas, oficinas compartilhadas e cursos presenciais em SP, RJ, SC, RS, BA, MG, PR e PE, com links para as turmas.", esc, "cursos", classe="pg-lista"))

# ---- fabricantes ----
FAB = json.load(open(os.path.join(FONTE, "fabricantes.json"), encoding="utf-8"))
nf = sum(len(p["itens"]) for p in FAB)
ORDEM_CAT = ["Grandes fabricantes", "Ferramentas manuais finas", "Artesãos", "Máquinas e serras de fita", "Ferramentas de corte para máquinas", "Chaves e ferramentas de aperto", "Marcas históricas", "Lojas"]
from collections import Counter
cc = Counter(it["cat"] for p in FAB for it in p["itens"])
# presença no Brasil (campo "br"): nac = fabricante brasileiro, loja = loja brasileira,
# vende = estrangeira à venda no Brasil (fábrica, filial ou lojas brasileiras), ext = compra no exterior
PRESENCA = {"nac": "Fabricante brasileiro", "loja": "Loja brasileira", "vende": "Estrangeira, vende no Brasil", "ext": "Compra no exterior"}
cp = Counter(it.get("br", "ext") for p in FAB for it in p["itens"])
def cartao_fab(it):
    br = it.get("br", "ext")
    titulo = f' title="{e(it["br_nota"])}"' if it.get("br_nota") else ""
    selo = f'<span class="presenca p-{br}"{titulo}>{PRESENCA[br]}{(" · " + e(it["br_nota"])) if it.get("br_nota") else ""}</span>'
    miolo = f'<span class="tipo">{e(it["local"])}</span><strong>{e(it["n"])}</strong><p>{it["d"]}</p><em>{e(it["faz"])}</em>{selo}'
    return f'<a href="{e(it["u"])}" target="_blank" rel="noopener" data-p="{br}">{miolo}</a>' if it.get("u") else f'<div class="sem-link" data-p="{br}">{miolo}</div>'
fab = f"""<div class="wrap"><div class="cabeca"><div class="trilha"><a href="index.html">Início</a> / <a href="referencias.html">Referências</a> / Fabricantes</div><h1>Fabricantes e lojas de marcenaria pelo mundo</h1>
<p>Por trás de cada boa ferramenta há uma mão que temperou o aço, afiou o fio e ajustou a sola. Este guia reúne {nf} marcas de {len(FAB)} países: do artesão paraibano que faz uma plaina por vez às fábricas que abastecem o mundo, das serras de fita de ferro fundido aos serrotes japoneses de puxar.</p></div>
<div class="guia-fab">
<p>A marcenaria brasileira sempre conviveu com dois mundos. De um lado, as ferramentas de loja de ferragens, fáceis de achar e às vezes boas. Do outro, as marcas que a gente só conhecia por revista estrangeira e que hoje chegam por importação. Entre os dois, há uma história nacional que vale lembrar: a Invicta, de Limeira, já foi a maior fabricante de máquinas para madeira da América do Sul, e suas serras de fita de ferro fundido ainda trabalham em muita marcenaria do interior.</p>
<p><strong>Como ler este guia.</strong> As marcas estão separadas por país e, dentro de cada país, por tipo: <em>grandes fabricantes</em> de ferramentas elétricas e de uso geral; <em>ferramentas manuais finas</em> (plainas, formões, serrotes, instrumentos de marcação e pedras de afiar); <em>artesãos</em>; <em>máquinas e serras de fita</em>; <em>ferramentas de corte para máquinas</em> (discos, fresas e facas); <em>chaves e ferramentas de aperto</em>; <em>marcas históricas</em>, que já não existem ou mudaram de dono mas seguem vivas no mercado de usados; e <em>lojas</em>. Cada cartão leva ao site oficial quando há um.</p>
<p><strong>Para quem está começando.</strong> Não é preciso comprar o topo de linha. Um jogo de formões Narex, uma plaina Stanley antiga bem regulada, um serrote japonês de lâmina trocável e uma boa pedra de afiar fazem quase tudo. As marcas caras pagam a si mesmas no conforto e no acabamento, não na possibilidade de fazer um bom móvel.</p>
<p><strong>Onde comprar.</strong> Cada cartão diz também se a marca é <em>brasileira</em>, se é <em>estrangeira e vende no Brasil</em> (com fábrica, filial ou venda em lojas brasileiras) ou se, por enquanto, só se compra <em>no exterior</em>, por importação. Use os botões abaixo para ver só um desses grupos.</p>
<p class="guia-tipos">""" + " · ".join(f"{c}: {cc[c]}" for c in ORDEM_CAT if cc[c]) + """</p>
<p class="guia-nota">Este guia é independente: nenhuma marca pagou para aparecer, e não há links de afiliado. Informações conferidas em dezembro de 2026; preços, linhas e distribuidores mudam, então confirme no site de cada fabricante. "Compra no exterior" quer dizer que não encontramos fábrica, filial ou venda regular em lojas brasileiras: se a sua marca já vende aqui, avise e corrigimos.</p>
</div>"""
fab += '<div class="chips fab-filtro" role="group" aria-label="Filtrar por presença no Brasil"><button type="button" data-p="" aria-pressed="true">Todas (' + str(nf) + ')</button>' + "".join(f'<button type="button" data-p="{k}" aria-pressed="false">{({"nac": "Fabricantes brasileiros", "loja": "Lojas brasileiras", "vende": "Estrangeiras que vendem no Brasil", "ext": "Só no exterior"})[k]} ({cp[k]})</button>' for k in ("nac", "vende", "ext", "loja") if cp[k]) + '</div>'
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
<p><strong>Apoio e patrocínio.</strong> Marcas e lojas que queiram ajudar a manter a biblioteca no ar podem apoiar o site com um patrocínio mensal. O patrocínio aparece sempre identificado como tal e não compra nem muda o que os artigos dizem: a avaliação continua honesta, com o que funciona e o que não funciona.</p>
<p><a href="contato.html">Entre em contato pelo formulário, e-mail ou WhatsApp →</a></p>
</section></div>
<style>
.presenca{display:inline-block;margin-top:8px;font:500 12px/1.4 Inter,Arial,sans-serif;letter-spacing:.02em;padding:3px 8px;border:1px solid #C6A477;border-radius:2px;color:#806044;background:#FCFBF7}
.presenca.p-nac,.presenca.p-loja{border-color:#806044}
.presenca.p-vende{background:#E7D8BF;color:#292923}
.presenca.p-ext{border-style:dashed}
.fab-filtro{margin:18px 0 10px}
.pg-lista .ref-cat[hidden],.pg-lista .ref-cat [hidden]{display:none!important}
</style>
<script>
{
const ch = document.querySelector(".fab-filtro");
if (ch) ch.addEventListener("click", ev => {
  const b = ev.target.closest("button"); if (!b) return;
  const p = b.dataset.p;
  ch.querySelectorAll("button").forEach(x => x.setAttribute("aria-pressed", x === b));
  document.querySelectorAll(".ref-cat .refs > [data-p]").forEach(c => { c.hidden = !!p && c.dataset.p !== p; });
  document.querySelectorAll(".ref-cat .refs").forEach(r => { const vazio = ![...r.children].some(c => !c.hidden); r.hidden = vazio; const h = r.previousElementSibling; if (h && h.classList.contains("fab-cat")) h.hidden = vazio; });
  document.querySelectorAll(".ref-cat[id]:not(#para-fabricantes)").forEach(s => { s.hidden = ![...s.querySelectorAll(".refs")].some(r => !r.hidden); });
});
}
</script>"""
w("fabricantes.html", pagina("fabricantes.html", "Fabricantes e lojas de marcenaria pelo mundo — Serras & Formas",
  f"Guia com {nf} fabricantes e lojas de marcenaria do Brasil e do mundo: plainas, formões, serrotes japoneses, serras de fita, máquinas e chaves.", fab, "referencias", classe="pg-lista"))

# ---- galeria ----
gal = '<div class="wrap"><div class="cabeca"><div class="trilha"><a href="index.html">Início</a> / Galeria</div><h1>Galeria</h1><p>A oficina, as ferramentas e algumas peças, ainda com cheiro de serragem. Toque numa foto para abrir o artigo relacionado.</p></div><div class="fotos">'
gal += "".join(f'<a class="foto" href="{(f["link"].replace("artigo-", "artigo-", 1) + ".html") if f.get("link") else "galeria.html"}"><img src="{e(f["src"])}"{resp(f["src"], TAM["galeria"])} alt="{e(f["alt"])}"{wh(f["src"])} loading="lazy" decoding="async"><span>{e(f.get("legenda",""))}</span></a>' for f in F)
gal += "</div></div>"
w("galeria.html", pagina("galeria.html", "Galeria — Serras & Formas", "Fotos da oficina na serra de Petrópolis: máquinas, ferramentas manuais, encaixes e peças prontas, cada uma ligada ao artigo que a explica.", gal, "galeria", classe="pg-lista"))

# ---- contato: composição local, sem servidor nem coleta de dados ----
contato = """<div class="wrap contato">
<div class="cabeca"><div class="trilha"><a href="index.html">Início</a> / Contato</div><span class="eyebrow">Uma conversa de oficina</span><h1>Entre em contato conosco</h1><p>O Serras &amp; Formas é um espaço aberto à troca de conhecimento. Toda mensagem é bem-vinda — de leitores, marceneiros, fabricantes, professores e demais interessados.</p></div>
<div class="contato-grade"><section class="contato-canais" aria-labelledby="canais-t"><h2 id="canais-t">Escolha como conversar</h2><p>Escreva diretamente para Alexandre Charão, responsável pelo Serras &amp; Formas.</p>
<a class="contato-canal" href="https://wa.me/5521992845525" target="_blank" rel="noopener noreferrer"><span class="eyebrow">Mensagem</span><strong>WhatsApp</strong><span>+55 (21) 99284-5525 →</span></a>
<a class="contato-canal" href="mailto:alexcharao@gmail.com"><span class="eyebrow">Correspondência</span><strong>E-mail</strong><span>alexcharao@gmail.com →</span></a>
<div class="contato-nota"><h3>Sobre o que podemos conversar?</h3><p>Dúvidas de técnicas e projetos; críticas, correções e sugestões; apresentação de ferramentas e produtos por fabricantes; escolas e cursos; créditos, licenças e possíveis questões de direitos autorais.</p><p>Se a mensagem tratar de uma foto ou de um artigo, informe o título ou o endereço da página para facilitar a análise.</p></div></section>
<section class="contato-escrever" aria-labelledby="escrever-t"><h2 id="escrever-t">Escreva sua mensagem</h2><p>Preencha abaixo e escolha o canal. O texto será aberto no seu aplicativo para você revisar e enviar.</p>
<form id="contato-form"><label for="ct-nome">Seu nome (opcional)</label><input id="ct-nome" autocomplete="name" maxlength="100">
<label for="ct-assunto">Assunto</label><select id="ct-assunto" ><option>Dúvida sobre marcenaria ou técnica</option><option>Sugestão ou crítica</option><option>Fabricantes, ferramentas e parcerias</option><option>Créditos e direitos autorais</option><option>Correção de artigo</option><option>Escolas e cursos</option><option>Outro assunto</option></select>
<label for="ct-msg">Sua mensagem</label><textarea id="ct-msg" rows="7" required maxlength="1800" placeholder="Conte o que você gostaria de compartilhar…"></textarea>
<label for="ct-canal">Como prefere enviar?</label><select id="ct-canal" ><option value="email">E-mail</option><option value="whatsapp">WhatsApp</option></select>
<button class="contato-enviar" type="submit" disabled>Abrir e-mail para enviar →</button><p id="ct-aviso" class="contato-privacidade" role="status" aria-live="polite">Este formulário não envia nem armazena dados no site. O envio só acontece quando você confirmar no seu aplicativo. Evite incluir informações pessoais sensíveis.</p>
<noscript><p>Para enviar uma mensagem, use um dos links diretos ao lado. O formulário precisa de JavaScript para preparar o texto.</p></noscript></form></section></div></div>"""
w("contato.html", pagina("contato.html", "Contato — Serras & Formas", "Entre em contato com Alexandre Charão: dúvidas de marcenaria, sugestões, fabricantes, correções, créditos e direitos autorais.", contato, "contato", classe="pg-contato"))

# ---- 404, robots e sitemap ----
w("404.html", pagina("404.html", "Página não encontrada — Serras & Formas", "Página não encontrada.",
  '<div class="wrap"><div class="cabeca"><h1>Página não encontrada</h1><p>O endereço pode ter mudado. <a href="biblioteca.html">Voltar à biblioteca</a>.</p></div></div>', classe="pg-lista")
  .replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<base href="/">', 1)
  .replace('content="index, follow, max-image-preview:large"', 'content="noindex, follow"', 1))
paginas = ["", "biblioteca.html", "referencias.html", "escolas.html", "fabricantes.html", "galeria.html", "contato.html"] + [pag_secao(s[0]) for s in SECOES] + [pag_artigo(a) for a in A]
base = DOM.rstrip("/") + "/"
DATA_PAG = {pag_artigo(a): a["data"] for a in A}
DATA_PAG[""] = A[0]["data"]
for _s in SECOES:
    _l = [a["data"] for a in A if a["secao"] == _s[0]]
    if _l: DATA_PAG[pag_secao(_s[0])] = max(_l)
w("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
  "".join(f"  <url><loc>{base}{p}</loc>{('<lastmod>' + DATA_PAG[p] + '</lastmod>') if p in DATA_PAG else ''}</url>\n" for p in paginas) + "</urlset>\n")
w("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {base}sitemap.xml\n")

# Derivados anteriores são preservados. Uma auditoria de referências pode listar
# os que não são mais utilizados, sem remover originais ou arquivos por engano.
print("ok", len(os.listdir(OUT)), "arquivos na raiz")

from descoberta import aplicar
aplicar(OUT, DOM)

from listagem import publicar as publicar_listas
publicar_listas(OUT)

from busca import revisar_acervo
revisar_acervo(OUT, DOM)

# Revisão final de SEO, GEO e AEO: metadados, dados estruturados, feed.xml,
# llms.txt e robots.txt. Também roda no GitHub Actions antes do FTP.
from seo import aplicar as aplicar_seo
aplicar_seo(OUT)


