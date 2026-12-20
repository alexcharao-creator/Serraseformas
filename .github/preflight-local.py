"""Checks the built static site before FTP, without making network requests."""
import json
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit
from xml.etree import ElementTree as ET

ROOT = Path(".").resolve()
BASE = "https://www.serraseformas.com.br/"
HOSTS = {"serraseformas.com.br", "www.serraseformas.com.br"}
NS = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}


class Page(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.references, self.canonicals, self.json_ld = [], [], []
        self.ids = set()
        self.block = None
        self.feed(source)
        self.close()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("id"): self.ids.add(a["id"])
        if tag == "a" and a.get("name"): self.ids.add(a["name"])
        if tag == "link" and "canonical" in (a.get("rel") or "").lower().split():
            self.canonicals.append(a.get("href"))
        if tag in {"a", "link", "area", "image", "use"}:
            keys = ("href", "xlink:href")
        elif tag in {"img", "source", "video", "audio", "script", "iframe", "embed", "track", "input"}:
            keys = ("src", "poster")
        elif tag == "object":
            keys = ("data",)
        else:
            keys = ()
        line = self.getpos()[0]
        self.references.extend((line, a[k]) for k in keys if a.get(k))
        if tag in {"img", "source"} and a.get("srcset") and "data:" not in a["srcset"]:
            self.references.extend((line, x.strip().split()[0]) for x in a["srcset"].split(",") if x.strip())
        if tag == "script" and (a.get("type") or "").lower() == "application/ld+json":
            self.block = [line, ""]

    def handle_endtag(self, tag):
        if tag == "script" and self.block is not None:
            self.json_ld.append(self.block)
            self.block = None

    def handle_data(self, text):
        if self.block is not None: self.block[1] += text


def expected(name):
    return BASE + ("" if name == "index.html" else name)


def target(url):
    p = (ROOT / unquote(url.path).lstrip("/")).resolve()
    if not p.is_relative_to(ROOT):
        return None
    return (p / "index.html" if p.is_dir() else p).relative_to(ROOT).as_posix()


def reject_constant(value):
    raise ValueError(f"constante não permitida em JSON: {value}")


def main():
    problems = set()
    pages = {p.name: Page(p.read_text(encoding="utf8")) for p in ROOT.glob("*.html")}
    try:
        site = ET.parse("sitemap.xml").getroot()
        urls = [(x.text or "").strip() for x in site.findall("s:url/s:loc", NS)]
        if not urls: problems.add(("sitemap.xml", "nenhuma URL no namespace correto"))
    except (ET.ParseError, OSError) as exc:
        urls = []
        problems.add(("sitemap.xml", str(exc)))
    seen = set()
    for raw in urls:
        try: name = target(urlsplit(raw))
        except ValueError: name = None
        if raw in seen: problems.add(("sitemap.xml", "URL duplicada: " + raw))
        seen.add(raw)
        if name not in pages or raw != expected(name):
            problems.add(("sitemap.xml", "URL não canônica ou sem HTML local: " + raw))
        elif pages[name].canonicals != [raw]:
            problems.add((name, "canonical não coincide com o sitemap"))
    for name, p in pages.items():
        if p.canonicals and p.canonicals != [expected(name)]:
            problems.add((name, "canonical errado ou duplicado"))
        if p.block is not None: problems.add((name, "script JSON-LD sem fechamento"))
        for line, raw in p.json_ld:
            try: json.loads(raw, parse_constant=reject_constant)
            except ValueError as exc: problems.add((name, f"linha {line}: JSON-LD inválido: {exc}"))
        for line, raw in p.references:
            try: u = urlsplit(urljoin(expected(name), raw))
            except ValueError:
                problems.add((name, f"linha {line}: referência inválida"))
                continue
            if u.scheme not in {"http", "https"} or u.hostname not in HOSTS:
                continue
            dest = target(u)
            if not dest or not (ROOT / dest).is_file():
                problems.add((name, f"linha {line}: arquivo local ausente: {raw}"))
            elif u.fragment and not u.fragment.startswith(":~:text=") and dest in pages and unquote(u.fragment) not in pages[dest].ids:
                problems.add((name, f"linha {line}: âncora inexistente: {raw}"))
    for name, problem in sorted(problems): print(f"{name}: {problem}")
    print(f"Pré-voo local: {len(pages)} páginas, {len(urls)} URLs no sitemap, {len(problems)} achados.")
    return bool(problems)


if __name__ == "__main__":
    sys.exit(main())
