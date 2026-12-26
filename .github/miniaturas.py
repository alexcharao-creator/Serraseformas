"""Reduz apenas cópias locais na árvore de publicação. Preserva os originais."""
from pathlib import Path
import hashlib
import re
import json
import xml.etree.ElementTree as ET

# O HTML da Biblioteca pode ser alterado sem rodar o gerador integral.
# Reindexar antes de publicar também inclui artigos feitos diretamente em HTML.
from subprocess import run
import sys
run([sys.executable, "_fonte/atualizar_indice_busca.py"], check=True)

# Padroniza apenas o rótulo da marca, inclusive nas páginas legadas.
for page in Path('.').glob('*.html'):
    original = page.read_text(encoding='utf8')
    novo = original.replace('>Petrópolis, Serra Fluminense<', '>Petrópolis - Serra Fluminense<')
    if novo != original:
        page.write_text(novo, encoding='utf8')

ET.parse('sitemap.xml')
for path in ('busca.json', '_fonte/artigos.json'):
    json.loads(Path(path).read_text(encoding='utf8'))

try:
    from PIL import Image, ImageOps
except ImportError:
    print('::warning::Sem Pillow. Publicando as imagens originais.')
    raise SystemExit(0)

out = Path('media/derivadas/listas')
out.mkdir(exist_ok=True, parents=True)
cache = {}
before = after = 0

def variant(src, size):
    path = Path(src)
    if (src, size) in cache:
        return cache[src, size]
    with Image.open(path) as im:
        photo = ImageOps.exif_transpose(im)
        original_width = photo.width
        photo.thumbnail((size, 4096), Image.Resampling.LANCZOS)
        key = hashlib.sha256(path.read_bytes()).hexdigest()[:10]
        dest = out / f'{path.stem[:48]}-{key}-{photo.width}.webp'
        photo.save(dest, quality=82, method=5)
        if dest.stat().st_size >= path.stat().st_size:
            dest.unlink(missing_ok=True)
            result = (original_width, src)
        else:
            result = (photo.width, dest.as_posix())
    cache[src, size] = result
    return result

def prepare(m):
    global before, after
    tag = m.group()
    match = re.search(r' src="(media/[^"]+\.(?:jpg|jpeg|webp|png))"', tag)
    if not match:
        return tag
    src = match[1]
    if not Path(src).is_file():
        return tag
    try:
        if 'class="sf-mini' in tag:
            choices = dict(variant(src, n) for n in (200, 400))
            small = choices[min(choices)]
            if page.name == 'biblioteca.html':
                before += Path(src).stat().st_size
                after += Path(small).stat().st_size
            sizes = '(max-width:550px) 25vw, (max-width:760px) 35vw, (max-width:875px) 120px, (max-width:1180px) 194px, 206px'
            tag = re.sub(r' (srcset|sizes)="[^"]*"', '', tag)
            candidates = ', '.join(f'{url} {width}w' for width, url in sorted(choices.items()))
            return tag.replace(match[0], f' src="{small}" srcset="{candidates}" sizes="{sizes}"')
        if page.name == 'index.html' and 'data-sf-home="' in tag:
            hero = 'data-sf-home="hero"' in tag
            sizes = '(max-width:740px) 94vw, (max-width:1180px) 55vw, 650px' if hero else '(max-width:740px) 94vw, (max-width:900px) 46vw, (max-width:1200px) 30vw, 380px'
            choices = dict(variant(src, n) for n in ((480, 768, 1200) if hero else (360, 640, 960)))
            candidates = ', '.join(f'{url} {width}w' for width, url in sorted(choices.items()))
            # Atributos width e height originais permanecem; srcset troca apenas a resolução.
            tag = re.sub(r' (srcset|sizes)="[^"]*"', '', tag)
            return tag.replace(match[0], f'{match[0]} srcset="{candidates}" sizes="{sizes}"')
        if page.name == 'index.html' and ' srcset="' in tag:
            old = re.search(r' srcset="([^"]+)"', tag)[1]
            choices = {int(w[:-1]):url for url,w in (x.split() for x in old.split(','))}
            for n in (360, 640):
                if n < max(choices) and n not in choices:
                    width, url = variant(src, n)
                    if url != src:
                        choices[width] = url
            return tag.replace(old, ', '.join(f'{url} {width}w' for width,url in sorted(choices.items())))
    except (OSError, ValueError, KeyError) as err:
        print(f'::warning::Original preservado para {src} ({err})')
    return tag

for page in [Path('index.html'), Path('biblioteca.html'), *Path('.').glob('secao-*.html')]:
    html = page.read_text(encoding='utf8')
    result = re.sub(r'<img\b[^>]*>', prepare, html)
    page.write_text(result, encoding='utf8')
print(f'Biblioteca WebP em bytes, conjunto de menores imagens locais {before} -> {after}')
