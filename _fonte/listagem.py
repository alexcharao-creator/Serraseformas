"""Regra editorial das listas: três linhas completas e imagem à direita.
Para cada artigo, incluir em chamadas.json a versão breve para celular
(aprox. 65–78 caracteres). Usar o resumo do artigo ou fornecer 'resumo'
com cerca de 195–215 caracteres. Conferir as quebras com Inter carregada.
Priorizar foto do tema, preservar os créditos e não cortar frases.
"""
from pathlib import Path
from html import escape, unescape
import re,json
F=Path(__file__).parent
def publicar(root):
    root=Path(root)
    textos=json.loads((F/'chamadas.json').read_text(encoding='utf8'))
    acervo={a['file'][0]:a for a in json.loads((F/'acervo.json').read_text(encoding='utf8')).values()}
    def ficha(m):
        href=m[1]
        dados=textos.get(href,{})
        breve=dados.get('breve','').strip()
        resumo=dados.get('resumo',unescape(m[3])).strip()
        if not (58<=len(breve)<=84 and 178<=len(resumo)<=222):
            raise ValueError(f'{href}: revisar chamadas.json (breve {len(breve)}, resumo {len(resumo)})')
        artigo=(root/href).read_text(encoding='utf8')
        foto=re.search(r'<figure class="capa">\s*(<img [^>]+>)',artigo)[1]
        if href=='artigo-construcao-pequena-mesa.html':
            foto=re.search(r'<img [^>]*src="media/acervo/back-side-table-[^>]*>',artigo)[0]
        attrs=dict(re.findall(r'([\w-]+)="([^"]*)"',foto))
        src=attrs['src']
        thumb=(attrs.get('srcset') or src).split()[0]
        if src in acervo:
            reg=acervo[src]
            cred='<a href="'+escape(reg['source'])+'">'+escape(reg['credit'])+'</a>'
            lic=reg['license']
            if lic.startswith('CC BY'):
                tipo='by-sa' if 'BY-SA' in lic else 'by'
                cred+=f' (<a href="https://creativecommons.org/licenses/{tipo}/{lic.split()[-1]}/">licença</a>)'
            creditos[src]=cred
        classe=' integral' if src.endswith('.svg') or int(attrs['height'])>int(attrs['width']) else ''
        mini=f'<img class="sf-mini{classe}" alt="" src="{thumb}" width="{attrs["width"]}" height="{attrs["height"]}" loading="lazy" decoding="async">'
        return (f'<a class="sf-item" href="{href}">'+m[2]+'<p><span class="extenso">'+escape(resumo)+'</span><span class="breve">'+escape(breve)+'</span></p>'+mini)
    for path in [root/'biblioteca.html',*root.glob('secao-*.html')]:
        s=path.read_text(encoding='utf8')
        creditos={}
        s=re.sub(r'<a href="(artigo-[^"]+\.html)">(<h2>.*?</h2>)<p>(.*?)</p>',ficha,s)
        if creditos:
            bloco='<details class="sf-creditos"><summary>Créditos das imagens da lista</summary><p>Miniaturas do Wikimedia Commons redimensionadas para a lista. As demais fontes e ilustrações estão identificadas em cada artigo.</p><ul>'+''.join('<li>'+x+'</li>' for x in creditos.values())+'</ul></details>'
            s=re.sub(r'(<ul class="lista"[^>]*>.*?</ul>)',lambda m:m[1]+bloco,s,count=1,flags=re.S)
        path.write_text(s.replace('style.css?v=sf83','style.css?v=sf85'),encoding='utf8')
    with (root/'style.css').open('a',encoding='utf8') as f:f.write((F/'listagem.css').read_text(encoding='utf8'))
