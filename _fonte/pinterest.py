"""Feed RSS curado para publicação orgânica no Pinterest.

A fila é exclusiva de imagens próprias, CC0 ou domínio público verificadas no
artigo. Acrescente novos itens ao JSON com data, imagem e crédito explícitos.
As datas são de liberação para o feed, não da publicação original do artigo.
Importar apenas pinterest.xml no Pinterest; o feed geral permanece independente.
"""
from datetime import date, datetime, time, timedelta, timezone
from email.utils import format_datetime
from pathlib import Path
import json
import sys
import xml.etree.ElementTree as ET
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
DOM = "https://www.serraseformas.com.br/"
TZ = timezone(timedelta(hours=-3))
ATOM = "http://www.w3.org/2005/Atom"
ET.register_namespace("atom", ATOM)

def fill(parent, values):
    for key, value in values.items():
        ET.SubElement(parent, key).text = value

def build(root=ROOT, today=None):
    root = Path(root)
    today = today or datetime.now(TZ).date()
    queue = json.loads((root / "_fonte/pinterest-fila.json").read_text(encoding="utf-8"))
    dates, articles, images = set(), set(), set()
    for row in queue:
        day = date.fromisoformat(row["dia"])
        article, image = row["artigo"], row["imagem"]
        if day in dates or article in articles or image in images:
            raise ValueError("Data, artigo ou imagem repetida na fila")
        if not article.startswith("artigo-") or "/" in article or not article.endswith(".html"):
            raise ValueError("Link de artigo inválido")
        if not image.startswith("media/") or ".." in image.split("/"):
            raise ValueError("Imagem fora do acervo")
        if not (root / article).is_file() or not (root / image).is_file():
            raise FileNotFoundError(f"{article} / {image}")
        if not 1 <= len(row["titulo"]) <= 100 or not row["credito"] or len(row["descricao"] + row["credito"]) > 780:
            raise ValueError("Título, descrição ou crédito inválido")
        dates.add(day); articles.add(article); images.add(image)
    released = sorted((row for row in queue if date.fromisoformat(row["dia"]) <= today), key=lambda row: row["dia"])
    rss = ET.Element("rss", {"version": "2.0"})
    channel = ET.SubElement(rss, "channel")
    fill(channel, {"title": "Serras & Formas — Biblioteca de Marcenaria",
                   "link": DOM, "description": "Seleção editorial de artigos ilustrados sobre marcenaria em português.",
                   "language": "pt-BR"})
    ET.SubElement(channel, f"{{{ATOM}}}link", {"href": DOM + "pinterest.xml", "rel": "self", "type": "application/rss+xml"})
    if released:
        ET.SubElement(channel, "lastBuildDate").text = format_datetime(datetime.combine(date.fromisoformat(released[-1]["dia"]), time(8), TZ))
    for row in released:
        article, image = row["artigo"], row["imagem"]
        # Apenas converter para JPEG RGB e limitar resolução; preserva foto e enquadramento.
        slug = Path(article).stem.removeprefix("artigo-")
        rel = Path("media/pinterest") / (slug + ".jpg")
        target = root / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        with Image.open(root / image) as original:
            im = ImageOps.exif_transpose(original).convert("RGB")
            im.thumbnail((1600, 1800), Image.Resampling.LANCZOS)
            im.save(target, "JPEG", quality=88, optimize=True)
        item = ET.SubElement(channel, "item")
        link = DOM + article
        fill(item, {"title": row["titulo"], "link": link,
                    "description": row["descricao"] + " " + row["credito"],
                    "category": row["categoria"],
                    "pubDate": format_datetime(datetime.combine(date.fromisoformat(row["dia"]), time(8), TZ))})
        ET.SubElement(item, "guid", {"isPermaLink":"true"}).text = link
        ET.SubElement(item, "enclosure", {"url": DOM+rel.as_posix(), "length": str(target.stat().st_size), "type": "image/jpeg"})
    ET.indent(rss, space="  ")
    ET.ElementTree(rss).write(root / "pinterest.xml", encoding="utf-8", xml_declaration=True)
    print(f"Pinterest: {len(released)} artigo(s) liberado(s); {len(queue)-len(released)} na fila.")
    return len(released)

if __name__ == "__main__":
    build(today=date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else None)
