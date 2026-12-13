"""Revisão sequencial da publicação estática. A pauta é indexada pela URL estável."""
from pathlib import Path
from html import escape as e,unescape
import json,re
from urllib.parse import urljoin,urlsplit
from xml.etree import ElementTree as ET
F=Path(__file__).resolve().parent
DATA='2026-12-13'
def ler(f):return json.loads((F/f).read_text(encoding='utf8'))
def texto(s):return ' '.join(unescape(re.sub(r'<[^>]*>',' ',s)).split())
def attr(s):return {k:unescape(v) for k,v in re.findall(r'([\w-]+)="([^"]*)"',s)}
def link(h,t):return '<a href="'+e(h)+'">'+e(t)+'</a>'
def ld(obj):return '<script type="application/ld+json">'+json.dumps(obj,ensure_ascii=False).replace('</','<\\/')+'</script>'
LD=r'<script type="application/ld\+json">(.*?)</script>'
def captura(s,pat):return re.search(pat,s,re.S)[1]
def ficha(s):
    return [attr(x) for x in re.findall(r'<img\b[^>]*>',s)]
def editorial(p,s,d):
    t,a=d['titulo'],d['descricao']
    if not t or not a or a.endswith('…'):raise ValueError(p)
    if not p.startswith('artigo-'):return s
    corpo=captura(s,r'<div class="corpo">(.*?)<section class="fontes"')
    if not texto(corpo) or not re.search('<h1[^>]*>.+?</h1>',s,re.S):raise ValueError(p)
    if d.get('pergunta') and 'class="sf-resposta"' not in corpo:
        r='<aside class="sf-resposta"><h2>'+e(d['pergunta'])+'</h2><p>'+e(a)+'</p></aside>'
        s=s.replace('<div class="corpo">','<div class="corpo">'+r,1)
    if 'leitura' in d:
        itens=''.join('<li>'+link(u,t)+'</li>' for t,u in d['leitura'])
        if 'tupia' in p:itens=captura(s,r'id="fontes-t">.*?</h2><ul>(.*?)</ul>')+itens
        s=re.sub(r'(id="fontes-t">.*?</h2><ul>).*?</ul>',lambda m:m[1]+itens+'</ul>',s,count=1,flags=re.S)
    s=s.replace('escolas e cursos presenciais brasileiros</a> na página inicial','escolas e cursos presenciais brasileiros</a> por estado')
    s=s.replace('class="sf-resposta"','class="sf-resposta" id="resposta" aria-labelledby="pergunta"',1).replace('aria-labelledby="pergunta"><h2>','aria-labelledby="pergunta"><h2 id="pergunta">',1)
    return s

def revisar_acervo(root,dom):
    root=Path(root);base=dom.rstrip('/')+'/'
    pauta=ler('busca.json');nomes=ler('imagens_busca.json')
    xml=(root/'sitemap.xml').read_text(encoding='utf8')
    paths=[x[len(base):] or 'index.html' for x in re.findall('<loc>(.*?)</loc>',xml) if x.startswith(base)]
    orig={p:(root/p).read_text(encoding='utf8') for p in paths}
    secoes=[p for p in paths if p.startswith('secao-')]
    def titulo(p):return texto(captura(orig[p],r'<h1[^>]*>(.*?)</h1>'))
    def lista(ps):return '<ul>'+''.join('<li>'+link(p,titulo(p))+'</li>' for p in ps)+'</ul>'
    mapa='mapa-do-site.html'
    principais=[p for p in paths if p not in secoes and not p.startswith('artigo-') and p!=mapa]
    conteudo='<div class="wrap"><div class="cabeca"><div class="trilha">'+link('./','Início')+' / Mapa do site</div><h1>Mapa do site</h1><p>Encontre um artigo pelo assunto ou vá direto a um guia de leitura.</p></div><div class="corpo" style="max-width:780px;margin:0 auto 4rem"><h2>Guias e páginas da revista</h2>'+lista(principais)
    for sec in sorted(secoes,key=titulo):
        links=re.findall('class="sf-item" href="(artigo-[^"]+)"',orig[sec])
        conteudo+='<h2 id="'+sec[:-5]+'">'+link(sec,titulo(sec))+'</h2>'+lista(links)
    s=re.sub('<main id="app">.*?</main>',lambda m:'<main id="app">'+conteudo+'</div></div></main>',orig['secao-encaixes.html'],flags=re.S)
    s=re.sub(LD,'',s,flags=re.S).replace(' aria-current="page"','')
    s=s.replace('</head>',ld({'@context':'https://schema.org','@type':'CollectionPage','isPartOf':{'@id':base+'#site'}})+'</head>')
    orig[mapa]=s;paths=list(dict.fromkeys(paths+[mapa]))
    urls=[];result={};titulos=set();resumos=set()
    for p in paths:
        s=orig[p];art=p.startswith('artigo-');url=base+('' if p=='index.html' else p)
        d=pauta.get(p) or {'titulo':texto(captura(s,'<title>(.*?)</title>')),'descricao':unescape(captura(s,'<meta name="description" content="([^"]+)"'))}
        t=d['titulo'];a=d['descricao']
        # 1. Pauta, texto, resposta, autoria e leituras de apoio.
        s=editorial(p,s,d)
        if p=='index.html':
            s=s.replace('Veja o roteiro de marcenaria para iniciantes →</a></p>','Roteiro de marcenaria para iniciantes</a> · <a href="guia-de-plainas.html">Guia de plainas manuais</a></p>')
        s=s.replace('<a href="contato.html">Contato</a></nav><span>', '<a href="contato.html">Contato</a><a href="mapa-do-site.html">Mapa do site</a></nav><span>')
        s=s.replace('href="index.html"','href="./"').replace('href="index.html#','href="./#')
        for old,new in nomes.items():s=s.replace('media/'+old,'media/'+new)
        if p=='index.html':
            # Usar a descrição visual da capa quando o cartão apenas repetia o título.
            def capa(m):
                alvo=orig.get(m[1],'')
                if not alvo or 'class="capa"' not in alvo:return m[0]
                img=ficha(captura(alvo,'<figure class="capa">(.*?)</figure>'))[0]
                if unescape(m[3])!=titulo(m[1]):return m[0]
                return m[0].replace('alt="'+m[3]+'"','alt="'+e(img['alt'])+'"')
            s=re.sub(r'<a [^>]*href="(artigo-[^"]+)"[^>]*>(\s*<img [^>]*?)alt="([^"]+)"',capa,s)
        main=captura(s,'<main id="app">(.*?)</main>')
        if not any(x.get('src','').startswith('http') for x in ficha(s)) and 'onerror=' not in s:
            s=s.replace('<script src="fotos.js"></script>','')

        # 2. Conferência técnica desta mesma página antes de seguir para outra.
        imgs=ficha(main)
        alvo=captura(main,'<figure class="capa">(.*?)</figure>') if art else main
        if art:alvo+=''.join(re.findall(r'<figure\b[^>]*>.*?</figure>',main,re.S))
        fotos={i['src']:i for i in ficha(alvo) if i.get('alt','').strip() and i['src'].startswith('media/')}
        if art and not fotos:raise ValueError('Sem capa '+p)
        if p not in ('index.html','galeria.html','sobre.html','marcenaria-para-iniciantes.html','guia-de-plainas.html') and not art:fotos={}
        thumb=next(iter(fotos.values()),None)
        og=base+thumb['src'] if thumb else unescape(captura(s,'<meta property="og:image" content="([^"]+)"'))
        if p==mapa:og=base+'media/oficina-bancada.webp'
        s=re.sub('<title>.*?</title>',lambda m:'<title>'+e(t)+'</title>',s,count=1)
        for k,v in [('name="description"',a),('property="og:description"',a),('property="og:title"',t),('property="og:url"',url),('property="og:image"',og)]:
            s=re.sub('<meta '+k+' content="[^"]*">',lambda m:'<meta '+k+' content="'+e(v)+'">',s)
        s=re.sub('<link rel="canonical" href="[^"]*">',lambda m:'<link rel="canonical" href="'+e(url)+'">',s)
        meta=''
        if thumb:
            for k in ['alt','width','height']:meta+='<meta property="og:image:'+k+'" content="'+e(thumb[k])+'">'
        if art:
            meta+='<meta name="author" content="Alexandre Charão"><meta property="article:modified_time" content="'+DATA+'">'
        s=s.replace('</head>',meta+'\n</head>')
        def schema(m):
            obj=json.loads(m[1]);tipo=obj['@type']
            if tipo=='BreadcrumbList':
                for j in obj['itemListElement']:
                    if j.get('item')==base+'index.html':j['item']=base
                return ld(obj)
            obj.update(url=url,description=a,inLanguage='pt-BR')
            if tipo!='WebSite':obj.update({'@id':url+'#pagina','name':t.split(' | ')[0]})
            if tipo=='Article':
                obj.pop('name',None)
                corpo=captura(main,'<div class="corpo">(.*?)<section class="fontes"')
                conteudo=re.sub('<(?:svg|figure)\\b.*?</(?:figure|svg)>','',corpo,flags=re.S)
                obj.update(headline=titulo(p),dateModified=max(DATA,obj['datePublished']),image=[base+u for u in fotos],wordCount=len(texto(conteudo).split()),mainEntityOfPage=url)
                obj['publisher']['@id']=base+'#editora'
                fontes=captura(main,'<section class="fontes".*?</h2>(.*?)</section>')
                refs=list(dict.fromkeys(unescape(u) for u in re.findall('href="(https?://[^"]+)"',fontes)))
                if refs:obj['citation']=refs
                if 'class="sf-resposta"' in main:obj['abstract']=texto(captura(main,'class="sf-resposta".*?<p>(.*?)</p>'))
            if tipo=='WebSite':obj['publisher']={'@type':'Organization','@id':base+'#editora','name':'Serras & Formas','url':base}
            if tipo=='ImageGallery':obj['image']=[{'@type':'ImageObject','contentUrl':base+u,'description':i['alt']} for u,i in fotos.items()]
            if tipo=='ProfilePage':obj['dateModified']=DATA
            if tipo=='CollectionPage' and (p in secoes or p in ('biblioteca.html',mapa)):
                artigos=list(dict.fromkeys(re.findall(r'href="(artigo-[^"]+?\.html)"',main)))
                obj['mainEntity']={'@type':'ItemList','numberOfItems':len(artigos),'itemListElement':[{'@type':'ListItem','position':i,'name':titulo(v),'url':base+v} for i,v in enumerate(artigos,1)]}
            return ld(obj)
        s=re.sub(LD,schema,s,flags=re.S)
        if t in titulos or a in resumos:raise ValueError('Repetição '+p)
        titulos.add(t);resumos.add(a)
        if art and p in pauta:
            assert s.count('id="resposta"')==s.count('id="pergunta"')==1,p
            assert 'rel="author"' in s and 'id="fontes"' in s,p
        assert len(re.findall(r'<h1\b',s))==1 and 'href="'+url+'"' in s,p
        for i in imgs:
            assert all(k in i for k in ('src','alt','width','height')),p
        for h in re.findall('<a [^>]*?href="([^"]+)"',main):
            dest=urljoin(url,unescape(h))
            if dest.startswith(base) and urlsplit(dest).path.endswith('.html'):
                assert urlsplit(dest).path.lstrip('/') in orig,(p,h)
        urls.append((url,list(fotos)))
        result[p]=s
    for p,s in result.items():(root/p).write_text(s,encoding='utf8')
    doc=ET.Element('urlset',{'xmlns':'http://www.sitemaps.org/schemas/sitemap/0.9','xmlns:image':'http://www.google.com/schemas/sitemap-image/1.1'})
    for url,imgs in urls:
        node=ET.SubElement(doc,'url');ET.SubElement(node,'loc').text=url
        last=re.search('<loc>'+re.escape(url)+'</loc>\\s*<lastmod>([^<]+)',xml)
        ET.SubElement(node,'lastmod').text=max(DATA,last[1] if last else DATA)
        for src in imgs:ET.SubElement(ET.SubElement(node,'image:image'),'image:loc').text=base+src
    ET.indent(doc)
    ET.ElementTree(doc).write(root/'sitemap.xml',encoding='utf-8',xml_declaration=True)
