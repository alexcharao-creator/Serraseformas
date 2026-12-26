"""Atualiza somente a capa editorial e as coleções da homepage.

Leia o HTML publicado, inclusive artigos feitos à mão. Não regenere o acervo.
Executado antes das miniaturas, SEO e pré-voo, em todos os deploys.
"""
import argparse
import datetime as dt
import html
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

BASE = "https://www.serraseformas.com.br/"
SECOES = {"acabamento": "Acabamento", "afiacao": "Afiação", "maquinas": "Máquinas",
          "ferramentas": "Ferramentas manuais", "oficina": "Oficina", "madeiras": "Madeiras",
          "encaixes": "Técnicas e encaixes", "projetos": "Projetos", "mestres": "Mestres e leituras",
          "historia": "História", "cronicas": "Crônicas", "formacao": "Formação",
          "traducoes": "Traduções", "glossario": "Glossário"}

def e(value):
    return html.escape(str(value or ""), quote=True)

def plain(value):
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", value or "")).split())

class Attrs(HTMLParser):
    def __init__(self, s):
        super().__init__(convert_charrefs=True)
        self.tags = []
        self.feed(s)
    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))
    handle_startendtag = handle_starttag

def attr(s, tag):
    return next((a for t, a in Attrs(s).tags if t == tag), {})

def date(value):
    try:
        return dt.date.fromisoformat(str(value)[:10])
    except (ValueError, TypeError):
        return None

def read_json(path, fallback):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return fallback

def article_ld(s):
    def walk(node):
        if isinstance(node, dict):
            types = node.get("@type", [])
            if isinstance(types, str):
                types = [types]
            if set(types) & {"Article", "BlogPosting", "NewsArticle", "TechArticle"}:
                yield node
            for child in node.get("@graph", []):
                yield from walk(child)
        elif isinstance(node, list):
            for child in node:
                yield from walk(child)
    for tag in re.findall(r"<script\b[^>]*type=['\"]application/ld\+json['\"][^>]*>(.*?)</script>", s, re.S | re.I):
        try:
            yield from walk(json.loads(tag))
        except ValueError:
            continue

def local_image(root, value):
    if not value:
        return ""
    if value.startswith(BASE):
        value = value[len(BASE):]
    if value.startswith("/media/"):
        value = value[1:]
    if value.startswith("media/") and (root / value).is_file():
        return value
    return ""

def figures(s):
    for m in re.finditer(r"<figure\b([^>]*)>(.*?)</figure>", s, re.S | re.I):
        a = attr("<figure " + m[1] + ">", "figure")
        im = attr(m[2], "img")
        cap = re.search(r"<figcaption\b[^>]*>(.*?)</figcaption>", m[2], re.S | re.I)
        yield a, im, (cap[1] if cap else "")

def safe_credit(caption):
    # Não reproduz HTML arbitrário do artigo; mantém texto e links explícitos.
    credit = re.search(r'<span\b[^>]*class=["\'][^"\']*\b(?:credito|sf-credit)\b[^"\']*["\'][^>]*>(.*?)</span>', caption, re.S | re.I)
    s = credit[1] if credit else caption
    if not s:
        return ""
    label = plain(s)
    if not credit and not re.search(r"foto|imagem|fonte|acervo|©", label, re.I):
        return ""
    # Preserve o crédito e os links de origem sem duplicar seus textos.
    pieces = []
    pos = 0
    for m in re.finditer(r"<a\b[^>]*>(.*?)</a>", s, re.S | re.I):
        pieces.append(e(html.unescape(re.sub(r"<[^>]+>", "", s[pos:m.start()]))))
        url = attr(m[0], "a").get("href", "")
        rel = attr(m[0], "a").get("rel", "")
        if url.startswith(("https://", "http://")):
            safe_rel = "license noopener noreferrer" if "license" in rel.split() else "noopener noreferrer"
            pieces.append(f'<a href="{e(url)}" rel="{safe_rel}">{e(plain(m[1]))}</a>')
        else:
            pieces.append(e(plain(m[1])))
        pos = m.end()
    pieces.append(e(html.unescape(re.sub(r"<[^>]+>", "", s[pos:]))))
    return "".join(pieces).strip()

def editorial_summary(*values):
    """Chamada de leitura, nunca legenda, autoria ou crédito da fotografia."""
    for value in values:
        text = plain(value)
        if not text or re.search(r"^(?:créditos?\b|foto(?:grafia)?\s*(?:de|:|©)|imagem\s*(?:de catálogo|:|©)|fonte\s*:|©)", text, re.I):
            continue
        if len(text) <= 250:
            return text
        # Preserva frases completas quando possível, sem cortar uma palavra.
        end = max(text.rfind(mark, 100, 251) for mark in ".!?")
        if end >= 100:
            return text[:end + 1]
        return text[:247].rsplit(" ", 1)[0].rstrip(" ,;:") + "…"
    return ""

def load_articles(root):
    lib = (root / "biblioteca.html").read_text(encoding="utf-8")
    # Empates de data seguem a ordem editorial visível da lista, não a data de revisão.
    content = re.search(r'<ul\b[^>]*\bid=["\']todos["\'][^>]*>(.*?)</ul>', lib, re.S | re.I)
    main = content[1] if content else lib
    order = list(dict.fromkeys(re.findall(r'href=["\'](artigo-[^"\'#?]+\.html)["\']', main + lib)))
    categories = {}
    for a in re.finditer(r"<li\b[^>]*data-s=['\"]([^'\"]+)['\"][^>]*>\s*<a\b[^>]*href=['\"](artigo-[^'\"]+)['\"]", main, re.S | re.I):
        categories[a[2]] = a[1]
    source = {f'artigo-{a["slug"]}.html': a for a in read_json(root / "_fonte/artigos.json", []) if a.get("slug")}
    chamadas = read_json(root / "_fonte/chamadas.json", {})
    articles = {}
    for ix, path in enumerate(order):
        file = root / path
        if not file.is_file():
            continue
        s = file.read_text(encoding="utf-8")
        j = next(article_ld(s), {})
        item = source.get(path, {})
        meta = {a.get("property") or a.get("name"): a.get("content") for t, a in Attrs(s.split("</head>", 1)[0]).tags if t == "meta"}
        h1 = re.search(r"<h1\b[^>]*>(.*?)</h1>", s, re.S | re.I)
        title = plain(h1[1] if h1 else j.get("headline") or item.get("titulo") or "")
        if not title:
            continue
        selected = None
        pics = list(figures(s))
        for a, im, caption in sorted(pics, key=lambda f: "capa" not in f[0].get("class", "").split()):
            img = local_image(root, im.get("src"))
            if img and not img.endswith(".svg"):
                selected = (img, im, caption)
                break
        if not selected:
            img = local_image(root, meta.get("og:image")) or local_image(root, item.get("capa"))
            if img:
                selected = (img, {"alt": meta.get("og:image:alt") or title}, "")
        if not selected:
            continue
        img, im, caption = selected
        sec = categories.get(path) or item.get("secao") or ""
        articles[path] = {
            "path": path, "title": title, "image": img, "alt": im.get("alt") or title,
            "width": im.get("width"), "height": im.get("height"),
            "credit": safe_credit(caption) or f'Créditos e origem da imagem: <a href="{e(path)}">no artigo</a>.',
            "date": date(j.get("datePublished")) or date(meta.get("article:published_time")) or date(item.get("data")),
            "section": SECOES.get(sec, "Marcenaria"), "index": ix, "raw": s,
            "description": plain(j.get("description") or meta.get("description") or item.get("resumo") or ""),
            "summary": editorial_summary(chamadas.get(path, {}).get("resumo"),
                                         meta.get("description"), j.get("description"), item.get("resumo"))
        }
    return articles, len([p for p in order if (root / p).is_file()])

def image_tag(a, source=None, *, hero=False, contain=False):
    src = source or a["image"]
    # Latas e peças isoladas mantêm o enquadramento integral, sem corte do rótulo.
    fit = contain or any(folder in src for folder in ("/farben/", "/acabamentos/")) or hero
    style = (' style="width:100%;height:auto;aspect-ratio:4/3;object-fit:contain;max-height:460px;background:var(--fundo-2)"' if hero and fit
             else ' style="object-fit:contain;background:var(--fundo-2)"' if fit else "")
    dim = ""
    if str(a.get("width")).isdigit() and str(a.get("height")).isdigit():
        dim = f' width="{e(a["width"])}" height="{e(a["height"])}"'
    prio = 'fetchpriority="high"' if hero else 'loading="lazy"'
    kind = "hero" if hero else "card"
    return f'<img src="{e(src)}"{dim} alt="{e(a["alt"])}" {prio} decoding="async" data-sf-home="{kind}"{style}>'

def card(a):
    summary = a.get("summary") or a.get("description") or ""
    credit = a.get("credit") or ""
    credit_html = (f'<details class="ini-card-credit"><summary aria-label="Créditos da imagem" title="Créditos da imagem">'
                   f'<span aria-hidden="true">ⓘ</span></summary><div class="ini-credit-panel">{credit}</div></details>'
                   if credit else "")
    desc = f'<p class="ini-card-resumo">{e(summary)}</p>' if summary else ""
    return (f'<article class="ini-card"><a class="ini-card-link" href="{e(a["path"])}">{image_tag(a)}'
            f'<span class="eyebrow">{e(a["section"])}</span><h3>{e(a["title"])}</h3>{desc}</a>'
            f'{credit_html}</article>')

def section(title, id_, items):
    return (f'<section class="ini-sec ini-baixo" aria-labelledby="{id_}"><div class="ini-cab">'
            f'<h2 id="{id_}">{e(title)}</h2><a href="biblioteca.html">Explorar a biblioteca →</a></div>'
            f'<div class="ini-cards">{"".join(card(a) for a in items)}</div></section>')

def get_ranking(root, today, articles):
    data = read_json(root / "_fonte/mais_lidos.json", {})
    if data.get("source") != "GA4" or data.get("metric") != "screenPageViews":
        return []
    start, finish = date(data.get("start")), date(data.get("end"))
    if not start or not finish or (finish-start).days != 29 or not 0 <= (today-finish).days <= 8:
        return []
    views = {}
    for row in data.get("rows", []):
        p = str(row.get("path", "")).lstrip("/")
        v = row.get("views")
        if p in articles and isinstance(v, int) and not isinstance(v, bool) and v > 0:
            views[p] = views.get(p, 0) + v
    if len(views) < 3 or sum(views.values()) < 30:
        return []
    return sorted(views, key=lambda p: (-views[p], p))[:3]

def update(root, today):
    config = json.loads((root / "_fonte/inicio.json").read_text(encoding="utf-8"))
    rota = config["rotacao_semanal"]
    articles, total = load_articles(root)
    if len(articles) < 4:
        raise RuntimeError("Acervo insuficiente para atualizar a homepage")
    # O último lançamento de 20/12 foi a seladora. Para outras datas (sem
    # horário disponível), a ordem da Biblioteca resolve os empates.
    def publication_key(a):
        tie = config.get("desempate_publicacoes", {}).get(str(a["date"]), [])
        slug = a["path"][7:-5]
        priority = tie.index(slug) if slug in tie else len(tie) + a["index"]
        return (-a["date"].toordinal(), priority, a["index"])
    eligible = sorted((a for a in articles.values() if a["date"] and a["date"] <= today),
                      key=publication_key)
    if len(eligible) < 4:
        raise RuntimeError("Faltam datas de publicação verificáveis")
    offset = max(0, (today - date(rota["inicio"])).days // 7)
    entries = rota["capas"]
    featured = entries[offset % len(entries)]
    path = f'artigo-{featured["slug"]}.html'
    a = articles.get(path)
    if not a:
        a = eligible[0]
        featured = {}
    else:
        a = dict(a)
    override = local_image(root, featured.get("imagem"))
    if override:
        for _, im, cap in figures(a["raw"]):
            if local_image(root, im.get("src")) == override:
                a.update(image=override, alt=im.get("alt") or a["alt"], width=im.get("width"),
                         height=im.get("height"), credit=safe_credit(cap) or a["credit"])
                break
        else:
            if featured.get("alt") and featured.get("credito"):
                a.update(image=override, alt=featured["alt"], width=featured.get("width"),
                         height=featured.get("height"), credit=featured["credito"])
    if featured.get("credito"):
        a["credit"] = featured["credito"]
    if featured.get("alt"):
        a["alt"] = featured["alt"]
    title = featured.get("titulo") or a["title"]
    tagline = featured.get("chamada") or a["description"]
    sec = featured.get("secao") or a["section"]
    size = " longo" if len(title) > 62 else " medio" if len(title) > 42 else ""
    secondary = ""
    if featured.get("serie_href") and featured.get("serie_titulo"):
        secondary = f'<a class="cta" href="{e(featured["serie_href"])}">{e(featured["serie_titulo"])} →</a>'
    path = a["path"]
    homepage = root / "index.html"
    old = homepage.read_text(encoding="utf-8")
    # Reaproveita o formulário de busca que já existe, sem modificar a navegação.
    form = re.search(r'<form\b[^>]*class=["\']ini-busca["\'][^>]*>.*?</form>', old, re.S)
    if not form:
        raise RuntimeError("Formulário da homepage não encontrado")
    hero = (f'<section class="ini-destaque" aria-labelledby="destaque-t">\n'
            f' <a class="ini-destaque-foto" href="{e(path)}" tabindex="-1" aria-hidden="true">{image_tag(a, hero=True)}</a>\n'
            f' <div class="ini-destaque-txt"><span class="eyebrow">Destaque da semana · {e(sec)}</span>\n'
            f'  <h2 class="manchete{size}" id="destaque-t"><a href="{e(path)}">{e(title)}</a></h2>\n'
            f'  <p class="ini-desc">{e(tagline)}</p>\n'
            f'  <a class="cta" href="{e(path)}">Ler o artigo →</a>{secondary}\n'
            f'  <p style="font-size:.72rem;line-height:1.4;margin:0;color:var(--legenda)">{a["credit"]}</p>\n'
            f'  {form[0]}</div>\n</section>')
    # As novidades seguem dataPublished; revisão de artigo antigo não torna a publicação nova.
    # Uma pauta por assunto. Alternar os guias da mesma leva sem alterar datas.
    guides = ['artigo-stain-ou-verniz.html', 'artigo-vernizes-suvinil.html', 'artigo-osmocolor-montana.html', 'artigo-seladora-sparlack.html', 'artigo-cetol-sparlack.html', 'artigo-seladora-suvinil.html', 'artigo-vernizes-sparlack.html', 'artigo-stain-suvinil.html']
    batch = [a for a in eligible if a["path"] in guides and a["path"] != path]
    if batch:
        batch.sort(key=lambda a: guides.index(a["path"]))
        pick = batch[offset % len(batch)]
        first = next(a for a in eligible if a in batch)
        eligible = [pick if a is first else a for a in eligible if a not in batch or a is first]
    recent, seen = [], set()
    for item in eligible:
        if item["path"] == path or item["section"] in seen:
            continue
        recent.append(item)
        seen.add(item["section"])
        if len(recent) == 3:
            break
    latest = (f'<section class="ini-sec ini-novos" aria-labelledby="novos-t">\n'
              f' <div class="ini-cab"><h2 id="novos-t">Novos no acervo</h2><a href="biblioteca.html">Ver todos os artigos →</a></div>\n'
              f' <div class="ini-cards">{"".join(card(x) for x in recent)}</div>\n</section>')
    excluded = {path, *(x["path"] for x in recent)}
    archival = []
    for slug in config.get("redescobrir", []):
        p = f'artigo-{slug}.html'
        if p in articles and p not in excluded:
            archival.append(articles[p])
            excluded.add(p)
        if len(archival) == 3:
            break
    ranked = get_ranking(root, today, articles)
    popular = ""
    if ranked:
        popular = ('<section class="ini-sec ini-baixo" aria-labelledby="mais-lidos-t"><div class="ini-cab">'
                   '<h2 id="mais-lidos-t">Mais lidos nos últimos 30 dias</h2></div>'
                   '<ul class="ini-pautas">' + "".join(
                       f'<li><a href="{e(p)}"><b>{e(articles[p]["title"])}</b></a></li>' for p in ranked) +
                   '</ul><p class="ini-creditos">Classificação por visualizações de página registradas no Google Analytics, considerando as visitas medidas com consentimento.</p></section>')
    archive = section("Do nosso acervo", "redescobrir-t", archival) if archival else ""
    # O bloco dinâmico pode ser executado repetidamente sem duplicar seções.
    old = re.sub(r"<!-- SF-HOME-COLECOES-INICIO -->.*?<!-- SF-HOME-COLECOES-FIM -->", "", old, flags=re.S)
    old, hero_n = re.subn(r'<section\b[^>]*class=["\']ini-destaque["\'][^>]*>.*?</section>', lambda _: hero, old, count=1, flags=re.S)
    old, recent_n = re.subn(r'<section\b[^>]*class=["\']ini-sec ini-novos["\'][^>]*>.*?</section>', lambda _: latest + '\n<!-- SF-HOME-COLECOES-INICIO -->\n' + popular + archive + '\n<!-- SF-HOME-COLECOES-FIM -->', old, count=1, flags=re.S)
    if hero_n != 1 or recent_n != 1:
        raise RuntimeError("Blocos dinâmicos da homepage não encontrados")
    old = re.sub(r"\b\d+ artigos no acervo\b", f"{total} artigos no acervo", old)
    for name, value in (("og:image", BASE+a["image"]), ("og:image:alt", a["alt"]), ("og:image:width", a.get("width")), ("og:image:height", a.get("height"))):
        if value:
            p = rf'(<meta\s+property="{name}"\s+content=")[^"]*(")'
            old = re.sub(p, lambda m: m[1] + e(value) + m[2], old, count=1)
    homepage.write_text(old, encoding="utf-8")
    print(f"Homepage: destaque={path}; recentes={[x['path'] for x in recent]}; ranking={len(ranked)}; acervo={total}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--date", type=dt.date.fromisoformat, default=dt.datetime.now(ZoneInfo("America/Sao_Paulo")).date())
    args = parser.parse_args()
    update(args.root.resolve(), args.date)
