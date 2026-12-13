"""Camada editorial dos artigos publicados. Aplicar à saída de pagina() antes da gravação."""
import re
import html
import json
from pathlib import Path

DIM = json.loads(Path(__file__).with_name('dimensoes_externas.json').read_text(encoding='utf-8'))
CAPAS = {
    'poltrona-losango': ('losango','Losango de madeira sobre os eixos de simetria','O losango que inspira a lateral da poltrona. Estudo de forma, sem escala.'),
    'construcao-pequena-mesa': ('mesa','Mesa lateral com tampo retangular, aventais e quatro pernas','Os aventais ligam as pernas logo abaixo do tampo. Estudo de proporções, sem escala.'),
    'create-andre-gobel-madeira-curvada-no-vapor': ('curva','Um arco de madeira e uma régua reta sobre uma grade','Da reta à curva. Estudo de forma inspirado na madeira curvada a vapor.'),
}
LEITURAS = {
    'chaves-sempre-a-mao-organizar-a-marcenaria': [('artigo-chaves-de-boca-e-chaves-estrela','Como distinguir chaves de boca e chaves estrela'),('galeria','Galeria da oficina e organização das ferramentas')],
    'glossario-portugues-ingles': [('artigo-plainas-de-metal-guia','Partes da plaina de metal'),('artigo-espiga-e-furo','Vocabulário do encaixe de espiga e furo')],
    'o-misterio-da-madeira-albina': [('artigo-madeiras-de-demolicao','Madeiras de demolição'),('galeria','Registros da oficina na galeria')],
    'poltrona-losango': [('artigo-espiga-e-furo','O encaixe de espiga e furo'),('artigo-curso-cadeiras-adrian-ferrazzutti-fernando-belchior','Do desenho à construção de uma cadeira')],
    'sites-de-marcenaria-pelo-mundo': [('referencias','Livros, mestres e referências do acervo'),('escolas','Escolas e cursos de marcenaria')],
    'tabuas-de-corte': [('artigo-tabuas-de-corte-curvas-tupia','Tábuas de corte com curvas acentuadas'),('artigo-escolher-armazenar-madeira','Escolha e armazenamento da madeira')],
}
INTERTITULOS = {
    'livro-o-artifice-richard-sennett': [('A obra é dividida','As três partes do livro'),('Na segunda parte','Como a mão aprende'),('O livro é o primeiro','A trilogia de Sennett')],
    'o-misterio-da-madeira-albina': [('Na primeira raspada','O pó branco'),('Foi só quando','A forma do enxerto')],
    'um-rabo-de-andorinha-por-dia': [('Depois de duas semanas','O espaçamento das caudas')],
}

def dimensionar(m):
    tag = m[0]
    src = re.search(r'\ssrc="([^"]+)"', tag)
    if not src or re.search(r'\s(?:width|height)=', tag):
        return tag
    d = DIM.get(html.unescape(src[1]))
    if not d:
        return tag
    return tag.replace('<img ', f'<img width="{d[0]}" height="{d[1]}" ', 1)

ESTUDOS = {
    'do-sarrafo-ao-bastao-berco-em-v': ('sarrafo','Quatro peças alinhadas, da seção quadrada à circular, com duas etapas facetadas entre elas.','Acompanhe o topo de cada peça, da esquerda para a direita. À medida que as quinas desaparecem, as faces ficam mais estreitas.'),
    'martelo-de-madeira-inspirado-no-zen-wu-f-4': ('martelo','Cabeça cilíndrica escura, cabo claro com espiga e duas cunhas de madeira arroxeada sobre a bancada.','As quatro peças antes da montagem. Para conferir o encaixe e as medidas, use os desenhos do projeto.'),
    'tabuas-de-corte': ('tabuas','Cinco tábuas vistas de cima, com xadrez, canaleta, alça, cubos em perspectiva e uma faixa azul de resina.','Na fileira de cima, o xadrez, a canaleta e a alça. Abaixo, o desenho de cubos e o rio de resina.'),
}

def estudo(slug,pagina):
    nome, alt, leg = ESTUDOS[slug]
    foto=f'media/estudo-{nome}-1440.webp'
    srcset=', '.join(f'media/estudo-{nome}-{w}.webp {w}w' for w in (480,960,1440))
    nova=f'<figure class="capa"><img src="{foto}" srcset="{srcset}" sizes="(max-width: 550px) calc(100vw - 40px), (max-width: 850px) 89vw, 610px" width="1440" height="960" alt="{alt}" fetchpriority="high" decoding="async"><figcaption>{leg} <span class="credito">Ilustração gerada por IA para Serras &amp; Formas, sem escala.</span></figcaption></figure>'
    head,body=pagina.split('</head>',1)
    old=re.search(r'<figure class="capa"><img [^>]*?src="([^"]+)"',body)
    if not old:
        return pagina
    base='https://www.serraseformas.com.br/'
    anterior=html.unescape(old[1])
    if not anterior.startswith('https://'):
        anterior=base+anterior
    head=head.replace(anterior,base+foto)
    return head+'</head>'+re.sub(r'<figure class="capa">.*?</figure>',lambda m:nova,body,count=1,flags=re.S)

def revisar(slug, pagina):
    if slug in ESTUDOS:
        pagina = estudo(slug,pagina)
    if slug == 'bloco-em-v':
        pagina = pagina.replace('Representação de um bastão cilíndrico apoiada no canal longitudinal de um bloco em V.', 'Bastão cilíndrico apoiado no canal longitudinal de um bloco em V.')
    if slug == 'curso-cadeiras-adrian-ferrazzutti-fernando-belchior' and 'Casey levou' in pagina:
        foto = 'media/derivadas/bancada-pecas-cadeira-c6f5a7b2-cp2-32-r50-50-901.webp'
        old = re.search(r'<figure class="capa"><img src="([^"]+)"', pagina)
        if old:
            nova = '<figure class="capa"><img src="'+foto+'" width="901" height="601" alt="Peças curvas de cadeira sobre a bancada da oficina" fetchpriority="high" decoding="async"><figcaption>Peças curvas de cadeira na bancada da oficina em Petrópolis. <span class="credito">Imagem ilustrativa do acervo Serras &amp; Formas.</span></figcaption></figure>'
            pagina = re.sub(r'<figure class="capa">.*?</figure>',lambda m:nova,pagina,count=1,flags=re.S)
            head,body=pagina.split('</head>',1)
            pagina=head.replace(old[1],'https://www.serraseformas.com.br/'+foto)+'</head>'+body
    if slug in CAPAS and '<header class="mast sem-capa">' in pagina:
        nome,alt,leg=CAPAS[slug]
        figura=f'<figure class="capa"><img src="media/estudo-{nome}.svg" width="1200" height="900" alt="{alt}" fetchpriority="high" decoding="async"><figcaption>{leg} <span class="credito">Ilustração de Serras &amp; Formas.</span></figcaption></figure>'
        pagina=pagina.replace('<header class="mast sem-capa">','<header class="mast">').replace('</header>\n<div class="leitura-grade">',figura+'\n</header>\n<div class="leitura-grade">',1)
    if slug in LEITURAS and 'id="fontes"' not in pagina:
        links=''.join(f'<li><a href="{url}.html">{label}</a></li>' for url,label in LEITURAS[slug])
        sec=f'<section class="fontes" id="fontes" aria-labelledby="fontes-t"><h2 id="fontes-t">Leitura complementar</h2><ul>{links}</ul></section>'
        pagina=pagina.replace('<aside class="leia-tambem"',sec+'\n<aside class="leia-tambem"',1)
        pagina=pagina.replace('</ol></nav>', '<li><a href="#fontes"><span></span>Leitura complementar</a></li></ol></nav>',2)
    vazio='<div class="sumario-vazio" aria-hidden="true"></div>'
    if vazio in pagina and (slug in INTERTITULOS or slug.startswith(('escolas-de-marcenaria-', 'cuidados-de-a-a-z-'))):
        for i,(marca,titulo) in enumerate(INTERTITULOS.get(slug,[]),1):
            pagina=pagina.replace('<p>'+marca,f'<h2 id="leitura-{i}">{titulo}</h2>\n<p>'+marca,1)
        pre,resto=pagina.split('<div class="corpo">',1)
        corpo,pos=resto.split('<section class="fontes"',1)
        itens=[]
        def ancorar(m):
            nivel,attr,txt=m.groups()
            nome=html.unescape(re.sub('<[^>]*>','',txt)).strip()
            if nivel=='3' and slug.startswith('cuidados-'):
                letra=nome[:1]
                if any(t.startswith(letra+' ·') for _,t in itens):return m[0]
            key=re.search(r'id="([^"]+)"',attr)
            ident=key[1] if key else f'topico-{len(itens)+1}'
            itens.append((ident,nome))
            return m[0] if key else m[0].replace('<h3>',f'<h3 id="{ident}">',1)
        corpo=re.sub(r'<h([23])([^>]*)>(.*?)</h\1>',ancorar,corpo,flags=re.S)
        lista=''.join(f'<li><a href="#{k}"><span>{n:02}</span>{html.escape(t)}</a></li>' for n,(k,t) in enumerate(itens,1))
        label='Leitura complementar' if slug in LEITURAS else 'Fontes e leitura complementar'
        lista+=f'<li><a href="#fontes"><span></span>{label}</a></li>'
        nav=f'<nav class="sumario" aria-label="Neste artigo"><h2>Neste artigo</h2><ol>{lista}</ol></nav>'
        mov=f'<details class="sumario-movel"><summary>Neste artigo</summary><nav aria-label="Neste artigo (celular)"><ol>{lista}</ol></nav></details>'
        pagina=pre.replace(vazio,nav)+mov+'\n<div class="corpo">'+corpo+'<section class="fontes"'+pos
    return re.sub(r'<img\b[^>]*>', dimensionar, pagina)
