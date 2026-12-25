"""Publica nomes semânticos de imagens sem apagar os endereços anteriores.

Uso no pipeline FTP, DEPOIS de gerar miniaturas e os metadados SEO.
O mapa versionado mantém a migração determinística entre publicações.
Os originais e seus créditos continuam no repositório; a árvore do deploy
recebe cópias idênticas, referências novas e redirecionamentos permanentes.
"""
import hashlib
import json
import re
import shutil
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(".").resolve()
MAPA = ROOT / "_fonte/imagens-seo-nomes.json"
RELATORIO = ROOT / "_fonte/imagens-seo-paginas-alteradas.json"
EXT = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".avif"}
TEXTOS = {".html", ".xml", ".json", ".css", ".js", ".txt", ".svg"}
BEGIN = "# SF-IMAGENS-SEO-INICIO"
END = "# SF-IMAGENS-SEO-FIM"


def valid_path(value):
    p = Path(value)
    return (not p.is_absolute() and ".." not in p.parts and p.parts[0] == "media"
            and p.suffix.lower() in EXT and re.fullmatch(r"media/[a-zA-Z0-9._/-]+", value))


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def validate(mapping):
    if len(set(mapping.values())) != len(mapping):
        raise ValueError("Mais de uma imagem com o mesmo novo nome.")
    if set(mapping) & set(mapping.values()):
        raise ValueError("Ciclo ou cadeia no mapa de imagens.")
    for old, new in mapping.items():
        if not valid_path(old) or not valid_path(new) or Path(old).suffix != Path(new).suffix:
            raise ValueError(f"Mapa de imagem inválido: {old!r} -> {new!r}")
        if not (ROOT / old).is_file():
            raise FileNotFoundError(old)
        target = ROOT / new
        if target.exists() and digest(ROOT / old) != digest(target):
            raise FileExistsError(f"Destino já existe com conteúdo diferente: {new}")


def generated_thumbnails(mapping):
    # O conversor existente cria srcset de listas por nome-base + hash dos bytes.
    # Mantém também endereços de miniaturas geradas nas publicações anteriores.
    directory = ROOT / "media/derivadas/listas"
    if not directory.is_dir():
        return {}
    out = {}
    for old, new in sorted(mapping.items()):
        src = ROOT / old
        prefix = f"{src.stem[:48]}-{digest(src)[:10]}-"
        for derivative in directory.glob(prefix + "*.webp"):
            width = derivative.stem[len(prefix):]
            if not width.isdigit():
                continue
            target = f"{Path(new).stem[:48]}-{digest(src)[:10]}-{width}.webp"
            prev = derivative.relative_to(ROOT).as_posix()
            next_ = (directory / target).relative_to(ROOT).as_posix()
            if prev != next_ and prev not in mapping:
                out.setdefault(prev, next_)
    # Uma miniatura idêntica pode ser reutilizada por mais de uma variante.
    # Em casos de colisão, escolha um alias único determinístico.
    taken = set(mapping.values())
    clean = {}
    for old, new in sorted(out.items()):
        if new in taken or new in mapping or new in out:
            p = Path(new)
            new = (p.parent / f"{p.stem}-{digest(ROOT / old)[:6]}{p.suffix}").as_posix()
            if new in taken or new in mapping or new in out:
                # Não há necessidade de alterar uma miniatura ambígua.
                continue
        taken.add(new)
        clean[old] = new
    return clean


def aliases(mapping):
    for old, new in mapping.items():
        src, dst = ROOT / old, ROOT / new
        dst.parent.mkdir(parents=True, exist_ok=True)
        if not dst.exists():
            shutil.copy2(src, dst)
        if digest(src) != digest(dst):
            raise ValueError(f"Imagem não preservada: {old}")


def rewrite_references(mapping):
    # Não toca URLs de fontes externas, mesmo se coincidirem em algum nome.
    alternatives = "|".join(re.escape(x) for x in sorted(mapping, key=len, reverse=True))
    pattern = re.compile(r"(?P<prefix>https?://(?:www\.)?serraseformas\.com\.br/|(?<![\w./:-])/?)(?P<path>" + alternatives + r")(?![\w./-])")
    modified = []
    paths = list(ROOT.glob("*")) + list((ROOT / "media").rglob("*"))
    for p in paths:
        if not p.is_file() or p.suffix.lower() not in TEXTOS:
            continue
        # SVGs locais podem referir outras imagens, mas não alteramos seu desenho.
        source = p.read_text(encoding="utf-8")
        new = pattern.sub(lambda m: m["prefix"] + mapping[m["path"]], source)
        if new != source:
            p.write_text(new, encoding="utf-8")
            modified.append(p.relative_to(ROOT).as_posix())
    return modified


def redirects(mapping):
    # Preserva a normalização HTTPS/www e a página 404 já configuradas.
    htaccess = ROOT / ".htaccess"
    text = htaccess.read_text(encoding="utf-8")
    text = re.sub(r"\n?" + re.escape(BEGIN) + r".*?" + re.escape(END) + r"\n?", "\n", text, flags=re.S)
    rules = [BEGIN, "# URLs legadas das imagens; originais mantidos como segurança.",
             f"RewriteRule ^(?!media/) - [S={len(mapping)}]"]
    for old, new in sorted(mapping.items()):
        # O diretório é o mesmo; nunca direciona imagens da fonte externa.
        # O arquivo antigo permanece acessível caso mod_rewrite não esteja ativo.
        rules.append(f"RewriteRule ^{re.escape(old)}$ https://www.serraseformas.com.br/{new} [R=301,L,NE]")
    rules.append(END)
    marker = "</IfModule>"
    start = text.index("<IfModule mod_rewrite.c>")
    pos = text.index(marker, start)
    text = text[:pos] + "\n".join(rules) + "\n" + text[pos:]
    htaccess.write_text(text, encoding="utf-8")


def check_sitemap(mapping):
    root = ET.parse(ROOT / "sitemap.xml").getroot()
    affected = 0
    for node in root.findall(".//{http://www.google.com/schemas/sitemap-image/1.1}loc"):
        url = (node.text or "").strip()
        base = "https://www.serraseformas.com.br/"
        if not url.startswith(base):
            continue
        rel = url[len(base):]
        if rel in mapping:
            raise ValueError(f"Endereço antigo ainda presente no sitemap: {url}")
        if not (ROOT / rel).is_file():
            raise FileNotFoundError(f"Imagem do sitemap ausente: {rel}")
        if rel in set(mapping.values()):
            affected += 1
    return affected


def main():
    mapping = json.loads(MAPA.read_text(encoding="utf-8"))
    validate(mapping)
    extra = generated_thumbnails(mapping)
    mapping.update(extra)
    validate(mapping)
    aliases(mapping)
    modified = rewrite_references(mapping)
    redirects(mapping)
    affected = check_sitemap(mapping)
    pages = sorted(p for p in modified if "/" not in p and p.endswith(".html"))
    RELATORIO.write_text(json.dumps(pages, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"SEO de imagens: {len(mapping)} arquivos com nomes semânticos ({len(extra)} miniaturas geradas), "
          f"{len(pages)} páginas atualizadas, {affected} referências de imagens no sitemap. "
          "Originais preservados e aliases verificados byte a byte.")


if __name__ == "__main__":
    main()
