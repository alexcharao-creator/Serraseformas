"""Recria o índice por URL da Biblioteca a partir das páginas que vão ao ar."""
from html import unescape
from pathlib import Path
import json
import re
import sys
import unicodedata

ARTIGO = re.compile(r"artigo-[a-z0-9-]+\.html")
BIBLIOTECA = re.compile(r'<ul\b[^>]*\bid="todos"[^>]*>(.*?)</ul>', re.S)
LINK = re.compile(r'<a\b[^>]*\bhref="([^"]+)"', re.S)
FIGURAS_NAO_TEXTUAIS = re.compile(r'<(?:svg|script|style)\b[^>]*>.*?</(?:svg|script|style)\s*>', re.S | re.I)

def limpar(valor):
    texto = unescape(re.sub(r"<[^>]*>", " ", valor))
    sem_acentos = "".join(x for x in unicodedata.normalize("NFD", texto) if unicodedata.category(x) != "Mn")
    return " ".join(sem_acentos.lower().split())

def trecho(texto, padrao):
    m = re.search(padrao, texto, re.S)
    return m[1] if m else ""

def atualizar(diretorio="."):
    pasta = Path(diretorio)
    bib = (pasta / "biblioteca.html").read_text(encoding="utf8")
    lista = BIBLIOTECA.search(bib)
    if not lista:
        raise ValueError("Biblioteca sem lista #todos")
    nomes = dict.fromkeys(n for n in LINK.findall(lista[1]) if ARTIGO.fullmatch(n))
    if not nomes:
        raise ValueError("Biblioteca sem links de artigo")
    fontes = json.loads((pasta / "_fonte/artigos.json").read_text(encoding="utf8"))
    metadados = {f'artigo-{x["slug"]}.html': x for x in fontes}
    indice = {}
    for nome in nomes:
        pag = (pasta / nome).read_text(encoding="utf8")
        corpo = trecho(pag, r'<div class="corpo">(.*?)(?:<section class="fontes"|</article>)')
        if not corpo:
            corpo = trecho(pag, r'<article\b[^>]*>(.*?)</article>') or trecho(pag, r'<main\b[^>]*>(.*?)</main>')
        corpo = FIGURAS_NAO_TEXTUAIS.sub(" ", corpo)
        titulo = limpar(trecho(pag, r'<h1\b[^>]*>(.*?)</h1>'))
        if not titulo or not limpar(corpo):
            raise ValueError(f"Artigo sem título ou texto: {nome}")
        palavras = metadados.get(nome, {}).get("palavras") or ""
        if isinstance(palavras, list):
            palavras = " ".join(palavras)
        intertitulos = " ".join(re.findall(r'<h[23]\b[^>]*>(.*?)</h[23]>', corpo, re.S))
        descricao = trecho(pag, r'<meta name="description" content="([^"]*)"')
        resumo = trecho(pag, r'<p class="deck">(.*?)</p>')
        indice[nome] = {
            "t": titulo,
            "k": limpar(" ".join([nome[7:-5].replace("-", " "), palavras, intertitulos])),
            "d": limpar(descricao + " " + resumo),
            "c": limpar(corpo),
        }
    (pasta / "busca.json").write_text(json.dumps(indice, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf8")
    print(f"Busca: {len(indice)} artigos indexados por URL.")

if __name__ == "__main__":
    atualizar(sys.argv[1] if len(sys.argv) > 1 else ".")
