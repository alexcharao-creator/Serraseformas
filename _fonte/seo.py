"""Revisão final de SEO, GEO e AEO das páginas prontas.

Roda no fim do gerador (gerar.py) e outra vez no GitHub Actions, antes do envio
por FTP, para alcançar também as páginas montadas ou editadas à mão.
É idempotente: rodar duas vezes deixa tudo igual.

O que faz:
- corrige títulos e descrições longos ou curtos demais (TITULOS e DESCRICOES);
- completa metadados que faltam (robots, Open Graph, Twitter, datas do artigo);
- padroniza os dados estruturados dos artigos (autor, editora, site, datas,
  trilha de navegação) e descreve a editora e o autor na página inicial;
- preenche o texto alternativo das fotos a partir da legenda;
- mantém o lastmod do sitemap igual à data de revisão de cada artigo;
- gera feed.xml (RSS), llms.txt (mapa para assistentes de IA) e robots.txt.

Uso: python3 _fonte/seo.py [pasta do site]
"""
import html
import json
import re
import sys
from datetime import date
from email.utils import format_datetime
from datetime import datetime, timedelta, timezone
from pathlib import Path
from xml.sax.saxutils import escape as xesc

DOM = "https://www.serraseformas.com.br/"
NOME = "Serras & Formas"
AUTOR = "Alexandre Charão"
SOBRE = "sobre.html"
PESSOA_ID = DOM + SOBRE + "#autor"
EDITORA_ID = DOM + "#editora"
SITE_ID = DOM + "#site"
LOGO = DOM + "media/logo-serras-formas.webp"
LOGO_PEQ = DOM + "media/logo-96.png"
LOCAL = "Petrópolis, RJ, Brasil"
DESCR_SITE = ("Biblioteca brasileira de marcenaria em português: ferramentas manuais, afiação, "
              "máquinas, encaixes, madeiras, acabamento, projetos e história do mobiliário, "
              "com as fontes citadas em cada artigo.")
ASSUNTOS = ["Marcenaria", "Ferramentas manuais de marcenaria", "Afiação de formões e plainas",
            "Plainas manuais", "Encaixes de marcenaria", "Madeiras brasileiras",
            "Secagem e armazenamento de madeira", "Acabamento de madeira", "Serra de fita",
            "Oficina de marcenaria", "História do mobiliário", "Design de móveis"]
ROBOTS = "index, follow, max-image-preview:large"
FEED = "feed.xml"
IGNORAR = re.compile(r"^(404\.html|google[0-9a-f]+\.html)$")
BR = timezone(timedelta(hours=-3))

# Títulos acima de ~60 caracteres são cortados no Google; descrições boas ficam
# entre ~110 e 160. Estes ajustes valem para o <title>/og:title e para a
# description/og:description e o resumo dos dados estruturados.
TITULOS = {
    "artigo-regulagem-guia-inferior-serra-de-fita-harvey.html": "Regulagem da guia inferior da serra de fita",
    "artigo-regulagem-guia-superior-serra-de-fita-harvey.html": "Regulagem da guia superior da serra de fita",
    "artigo-serra-de-fita-harvey-hw616-manutencao.html": "Manutenção da serra de fita: volantes e lâmina",
    "artigo-serras-de-fita-semelhantes-harvey-hw616.html": "Serras de fita: marcas, modelos e tipos de guia",
    "artigo-vernizes-farben-madeira.html": "Verniz para madeira: como escolher o tipo",
    "artigo-maxistain-farben-madeira.html": "Stain para madeira: como escolher o impregnante",
    "artigo-tingidores-farben-madeira.html": "Tingidor para madeira: como escolher e acertar a cor",
    "artigo-seladoras-farben-madeira.html": "Seladora para madeira: como preparar antes do verniz",
    "artigo-thinners-diluentes-farben-madeira.html": "Thinner para madeira: códigos e tipos de diluente",
    "artigo-bau-de-ferramentas-de-marcenaria.html": "Como fazer um baú de ferramentas de marcenaria",
    "artigo-plainas-de-metal-guia.html": "Plaina manual de metal: tipos, regulagem e manutenção",
    "artigo-plainas-antigas-identificar-escolher-e-restaurar.html": "Plainas antigas: como identificar, escolher e restaurar",
    "artigo-afiacao-metodo-morito.html": "Como afiar formões e plainas: método Morito Ebine",
    "artigo-metodo-morito-ebine-lixamento-a-oleo.html": "Como lixar madeira com óleo: método Morito Ebine",
    "artigo-solventes-thinner-aguarras-querosene.html": "Thinner, aguarrás ou querosene: quando usar cada um?",
    "artigo-thinner-aguarras-querosene-origens-e-quimica.html": "Aguarrás e querosene são a mesma coisa? Veja a diferença",
    "artigo-do-que-e-feita-uma-lixa.html": "Do que é feita uma lixa de madeira?",
    "artigo-secar-e-armazenar-madeira.html": "Como secar madeira e evitar empenamento",
    "artigo-regulagem-serra-de-fita.html": "Como regular uma serra de fita: guia prático",
    "artigo-joaquim-tenreiro-leveza-da-madeira.html": "Joaquim Tenreiro: a leveza que reinventou o móvel brasileiro",
    "artigo-sergio-rodrigues-conforto-e-madeira.html": "Sérgio Rodrigues: móveis, cadeiras e história",
    "secao-maquinas.html": "Máquinas de marcenaria e serra de fita | Serras & Formas",
    "artigo-dos-shakers-a-nakashima.html": "Dos Shakers a Nakashima: a evolução da marcenaria americana",
    "artigo-como-limpar-pinceis-de-verniz.html": "Como limpar pincéis de verniz sem estragá-los",
    "artigo-espiga-e-furo.html": "Como fazer o encaixe de espiga e furo",
    "artigo-formao-anatomia-e-tipos.html": "Tipos de formão: qual escolher para marcenaria?",
    "artigo-lixas-graos-e-sequencia.html": "Qual lixa usar na madeira? Guia de granulometria",
}
DESCRICOES = {
    "artigo-joaquim-tenreiro-leveza-da-madeira.html": "Das oficinas de móveis de estilo ao desenho moderno: a Poltrona Leve, a cadeira de três pés e a palhinha na obra de Joaquim Tenreiro.",
    "artigo-jorge-zalszupin-madeira-moldada.html": "Como Jorge Zalszupin e a L’Atelier trabalharam o compensado moldado, da mesa Pétalas à poltrona Dinamarquesa, e o que essas curvas ensinam na oficina.",
    "artigo-lina-bo-bardi-arte-de-sentar.html": "As cadeiras de Lina Bo Bardi: o Studio de Arte Palma, as poltronas de couro, o compensado e a Bowl de 1951, que se inclina sobre um aro de metal.",
    "artigo-lina-bo-bardi-vida-e-historia.html": "Quem foi Lina Bo Bardi: de Roma a São Paulo, a Casa de Vidro, o MASP e os anos na Bahia da arquiteta que uniu madeira, cultura popular e design moderno.",
    "artigo-moveis-dinamarqueses-vintage-lanoba-design.html": "Como a Lanoba Design garimpa móveis de meados do século XX em casas da Dinamarca e os restaura em Nova York, com Lars Noah Balderskilde e David Singh.",
    "artigo-regulagem-guia-inferior-serra-de-fita-harvey.html": "Veja como funciona a guia inferior da serra de fita, as pastilhas laterais e o apoio posterior. Fotos da Harvey HW616 e manual original como referência.",
    "artigo-regulagem-guia-superior-serra-de-fita-harvey.html": "Entenda como regular a guia superior da serra de fita, alinhar os rolamentos e conferir a lâmina. Exemplo ilustrado da Harvey HW616.",
    "artigo-serra-de-fita-harvey-hw616-manutencao.html": "Veja a revisão dos volantes, borrachas, tensão e alinhamento da lâmina, guias e manutenção periódica de uma serra de fita Harvey HW616.",
    "artigo-serras-de-fita-semelhantes-harvey-hw616.html": "Compare os tipos de guia de serras de fita Harvey, Laguna, Grizzly e Axminster. Identifique rolamentos e pastilhas antes de consultar uma regulagem.",
    "artigo-vernizes-farben-madeira.html": "Compare verniz nitrocelulose, PU, sintético e marítimo para móveis, portas e janelas. Veja exemplos Farben, brilho e compatibilidade com o fundo.",
    "artigo-maxistain-farben-madeira.html": "Entenda a diferença entre stain e verniz, escolha a proteção para deck e madeira externa e conheça as versões MaxiStain Farben e seus cuidados.",
    "artigo-tingidores-farben-madeira.html": "Aprenda a escolher a cor de tingidor para madeira, testar amostras e combinar com acabamento compatível. Exemplos da linha 262 da Farben.",
    "artigo-seladoras-farben-madeira.html": "Entenda para que serve a seladora de madeira, como preparar a superfície e avaliar a compatibilidade entre seladora e verniz. Exemplos Farben.",
    "artigo-thinners-diluentes-farben-madeira.html": "Escolha o thinner ou diluente pela resina, código e tarefa. Compare aplicações NC e PU, limpeza de ferramentas e referências Farben.",
    "artigo-bau-de-ferramentas-de-marcenaria.html": "Veja como construir um baú compacto de ferramentas com gavetas, tampa, divisórias e travas, inspirado no projeto de Mike Pekovich.",
    "artigo-plainas-de-metal-guia.html": "Aprenda como funciona a plaina manual de metal, os tipos Stanley, Bailey e Bedrock, tamanhos, contraferro, regulagem, afiação e manutenção.",
    "artigo-plainas-antigas-identificar-escolher-e-restaurar.html": "Saiba identificar uma plaina Stanley antiga, avaliar a sola e as peças antes de comprar e restaurar a ferramenta para a bancada.",
    "artigo-afiacao-metodo-morito.html": "Conheça a sequência de afiação de formões e ferros de plaina: preparo das costas, bisel, microbisel e pedras, com o método de Morito Ebine.",
    "artigo-metodo-morito-ebine-lixamento-a-oleo.html": "Entenda como o lixamento a óleo combina o pó da madeira com o acabamento para preencher poros. Conheça o processo ensinado por Morito Ebine.",
    "artigo-como-lixar-acabamento-quatro-escolas.html": "Para verniz, laca ou goma-laca, o guia sugere parar entre os grãos 180 e 240 na madeira crua. Teste o acabamento num retalho da mesma madeira.",
    "artigo-dos-shakers-a-nakashima.html": "Dos Shakers a George Nakashima: a evolução da marcenaria americana vista pela madeira, pelos encaixes e pela relação entre a mão e a máquina.",
    "artigo-sergio-rodrigues-conforto-e-madeira.html": "Conheça a história de Sérgio Rodrigues, da Oca à poltrona Mole. Veja as cadeiras Oscar e Kilin, o banco Mocho e como madeira, couro e palhinha dialogam.",
    "artigo-lina-bo-bardi-beleza-do-essencial.html": "As cadeiras Girafa e Frei Egídio e o mobiliário de uso coletivo do Sesc Pompeia na obra de Lina Bo Bardi.",
    "artigo-solventes-thinner-aguarras-querosene.html": "Descubra qual diluente usar em vernizes, esmaltes e seladoras de madeira, quando limpar as ferramentas e por que o querosene não é substituto universal.",
    "artigo-thinner-aguarras-querosene-origens-e-quimica.html": "Aguarrás e querosene têm composições diferentes. Veja como se distinguem do thinner e confira por que a ficha do verniz indica qual diluente usar.",
    "artigo-como-limpar-pinceis-de-verniz.html": "Veja como limpar pincéis e trinchas após o verniz, escolher entre água e sabão, aguarrás ou thinner e separar corretamente os resíduos para descarte.",
    "artigo-do-que-e-feita-uma-lixa.html": "Conheça o suporte, o adesivo e os grãos abrasivos de uma lixa para madeira. Entenda como essas partes influenciam o corte, a durabilidade e a escolha.",
    "artigo-secar-e-armazenar-madeira.html": "Aprenda a secar e armazenar madeira em clima úmido com apoios alinhados, tabiques, ventilação e proteção da chuva. Saiba como acompanhar a umidade.",
    "artigo-regulagem-serra-de-fita.html": "Entenda a ordem de regulagem da serra de fita: tensão, alinhamento da lâmina, guias e mesa. Veja os registros da Harvey e consulte o manual do seu modelo.",
    "artigo-espiga-e-furo.html": "Aprenda as proporções da espiga, por que abrir o furo primeiro, a ordem de execução e como conferir o ajuste a seco antes da colagem do móvel.",
    "artigo-formao-anatomia-e-tipos.html": "Conheça a anatomia do formão, os tipos de lâmina ocidentais e japoneses e como escolher as larguras do primeiro jogo para trabalhar madeira.",
    "artigo-lixas-graos-e-sequencia.html": "Entenda o que faz cada faixa de grão, do 40 ao 400, como escolher e trocar a lixa, reconhecer riscos e decidir quando parar antes do acabamento.",
}

# Resposta rápida no topo do artigo (AEO): uma pergunta e a resposta em 2 ou 3
# frases, tiradas do próprio texto. Só entra se a página ainda não tiver uma.
RESPOSTAS = {
    "artigo-anna-maria-niemeyer-os-interiores-dos-palacios-de-brasilia.html": (
        "Quem mobiliou os palácios de Brasília?",
        "Em boa parte, Anna Maria Niemeyer, filha de Oscar Niemeyer. Contratada pela Novacap em 1957, ela escolheu praticamente tudo o que entrou no Palácio da Alvorada, com o jacarandá como madeira principal, e trabalhou nos interiores do Planalto, do Congresso e do Supremo até 1973."),
    "artigo-bernardo-figueiredo-o-carioca-que-mobiliou-o-itamaraty.html": (
        "Quem foi Bernardo Figueiredo?",
        "Arquiteto carioca (1934–2012) que, a convite do embaixador Wladimir Murtinho, desenhou em 1967 sofás, cadeiras e mesas para o Palácio Itamaraty, em Brasília. A peça mais conhecida é a cadeira dos Arcos, feita para o Salão de Banquetes de 120 pessoas. Sua linha Desenho Brasileiro valorizava o couro, a palhinha e o jacarandá."),
    "artigo-jacaranda-da-bahia-dalbergia-nigra.html": (
        "Por que o jacarandá-da-bahia é protegido?",
        "A Dalbergia nigra, endêmica da Mata Atlântica, foi explorada por mais de 300 anos e quase não se regenera sozinha na floresta. Em 1992 entrou na lista brasileira de espécies ameaçadas e no Apêndice I da CITES, o grau mais alto de proteção no comércio internacional. O corte comercial está proibido."),
    "artigo-jean-gillon-o-romeno-que-fez-a-jangada.html": (
        "O que é a poltrona Jangada, de Jean Gillon?",
        "É a peça mais famosa do designer romeno naturalizado brasileiro Jean Gillon, criada em 1968 depois de viagens pelo litoral. Sobre uma estrutura de madeira, o assento e o encosto se apoiam numa rede de corda, como a de pesca, e recebem almofadas de couro."),
    "artigo-joaquim-tenreiro-leveza-da-madeira.html": (
        "Por que os móveis de Joaquim Tenreiro parecem leves?",
        "Tenreiro tirou a ornamentação, mas manteve o que aprendeu copiando móveis de época: a direção das fibras, a união escondida das peças e a espessura controlada. Na Poltrona Leve, há um espaço aberto sob o braço; nas cadeiras de palhinha, a trama deixa passar a luz."),
    "artigo-jorge-zalszupin-madeira-moldada.html": (
        "Como Jorge Zalszupin fazia as curvas da mesa Pétalas?",
        "Com compensado moldado: lâminas finas são coladas sob pressão sobre um molde e conservam o perfil depois da colagem. Na Pétalas, módulos semelhantes dispostos em círculo fazem ao mesmo tempo o tampo e o pé, e a escolha das folhas de revestimento muda o desenho dos veios."),
    "artigo-lina-bo-bardi-arte-de-sentar.html": (
        "Como é a poltrona Bowl, de Lina Bo Bardi?",
        "Desenhada em 1951, a Bowl tem duas partes: quatro pernas sustentam um aro metálico, e sobre ele repousa uma concha estofada em forma de meia esfera. A concha pode mudar de inclinação sobre o aro, então quem senta escolhe a própria postura. A Arper a reeditou em 2012 com o Instituto Bardi."),
    "artigo-lina-bo-bardi-beleza-do-essencial.html": (
        "O que é a cadeira Girafa?",
        "É a cadeira que Lina Bo Bardi, Marcelo Ferraz e Marcelo Suzuki desenharam em 1986 para o restaurante da Casa do Benin, em Salvador. O assento circular repousa em três apoios, e um deles sobe pelas costas até uma travessa curta: esse encosto em T dá a silhueta e o nome à cadeira."),
    "artigo-lina-bo-bardi-vida-e-historia.html": (
        "Quem foi Lina Bo Bardi?",
        "Arquiteta nascida em Roma em 1914, veio para o Brasil em 1946 com Pietro Maria Bardi. Em São Paulo, desenhou móveis no Studio de Arte Palma, lançou a revista Habitat em 1950 e viveu na Casa de Vidro; no MASP da Avenida Paulista, os cavaletes de vidro afastavam as pinturas das paredes. Morreu em 1992."),
    "artigo-sergio-rodrigues-conforto-e-madeira.html": (
        "O que é a poltrona Mole, de Sérgio Rodrigues?",
        "Apresentada em 1957, a Mole tem uma armação de madeira grossa com correias de couro que formam uma base flexível; sobre elas, almofadas grandes se espalham além da estrutura. Em 1961, uma versão venceu o concurso internacional de mobiliário de Cantù, na Itália, onde foi produzida com o nome Sheriff."),
    "artigo-dos-shakers-a-nakashima.html": (
        "O que liga os Shakers, Stickley, os Greene e Nakashima?",
        "A honestidade do material e a recusa de esconder como o móvel é feito. Os Shakers tiraram o excesso, Stickley assumiu a estrutura com espigas aparentes, os Greene e a oficina dos Hall refinaram o detalhe, e Nakashima deixou a borda natural e a chave borboleta guiarem o desenho."),
}

E = lambda s: html.escape(s, quote=True)
U = html.unescape
ATTR = re.compile(r'([\w:-]+)\s*=\s*"([^"]*)"')
META = re.compile(r"<meta\b[^>]*>", re.I)
LD = re.compile(r'<script type="application/ld\+json"([^>]*)>(.*?)</script>', re.S)


def cabeca(s):
    i = s.find("</head>")
    return s[:i] if i >= 0 else ""


def ler_meta(s, chave):
    for m in META.finditer(cabeca(s)):
        a = dict(ATTR.findall(m[0]))
        if a.get("name") == chave or a.get("property") == chave:
            return U(a.get("content", ""))
    return None


def por_meta(s, chave, valor, tipo="name"):
    """Atualiza o content de todas as metas com essa chave ou cria uma antes de </head>."""
    fim = s.find("</head>")
    if fim < 0:
        return s
    head, resto = s[:fim], s[fim:]
    achou = [False]

    def troca(m):
        a = dict(ATTR.findall(m[0]))
        if a.get("name") != chave and a.get("property") != chave:
            return m[0]
        achou[0] = True
        return re.sub(r'content="[^"]*"', lambda _: 'content="' + E(valor) + '"', m[0], count=1)

    head = META.sub(troca, head)
    if not achou[0]:
        head += f'<meta {tipo}="{chave}" content="{E(valor)}">\n'
    return head + resto


def script(d, ident=""):
    attr = f' id="{ident}"' if ident else ""
    return f'<script type="application/ld+json"{attr}>' + json.dumps(d, ensure_ascii=False).replace("</", "<\\/") + "</script>"


def blocos(s):
    out = []
    for m in LD.finditer(s):
        try:
            out.append((m, json.loads(m[2])))
        except ValueError:
            pass
    return out


def tipo(d):
    t = d.get("@type") if isinstance(d, dict) else None
    return t if isinstance(t, str) else (t[0] if t else None)


def texto(fragmento):
    return re.sub(r"\s+", " ", U(re.sub(r"<[^>]+>", " ", fragmento))).strip()


def curto(t, n=150):
    if len(t) <= n:
        return t
    t = t[:n].rsplit(" ", 1)[0]
    return t.rstrip(",;:—– ") + "…"


def alt_legenda(cap):
    cap = re.sub(r'<span class="(?:credito|fig-n)"[^>]*>.*?</span>', " ", cap, flags=re.S)
    t = texto(cap)
    t = re.sub(r"^FIG\.\s*\d+\s*[—–-]\s*", "", t)
    partes = [p.strip() for p in t.split(" · ") if p.strip()]
    if not partes:
        return ""
    t = partes[0] if len(partes[0]) >= 12 or len(partes) == 1 else partes[0] + ", " + partes[1]
    return curto(t)


def preencher_alt(s):
    """Fotos com alt vazio recebem a legenda: <figure> com <figcaption> e as placas da edição impressa."""
    def placa(m):
        alt = alt_legenda(m[3])
        return m[0] if not alt else m[1] + '<img alt="' + E(alt) + '"' + m[2] + ">" + "<div>" + m[3] + "</div>"
    s = re.sub(r'(<div class="placa">)<img alt=""([^>]*)><div>(.*?)</div>', placa, s, flags=re.S)

    def figura(m):
        f = m[0]
        cap = re.search(r"<figcaption[^>]*>(.*?)</figcaption>", f, re.S)
        if not cap:
            return f
        alt = alt_legenda(cap[1])
        if not alt:
            return f

        def img(i):
            t = i[0]
            if "sf-mini" in t or not re.search(r'\salt=""', t):
                return t
            return re.sub(r'\salt=""', ' alt="' + E(alt) + '"', t, count=1)
        return re.sub(r"<img\b[^>]*>", img, f)
    return re.sub(r"<figure\b.*?</figure>", figura, s, flags=re.S)


def ajustar_titulo(s, titulo):
    s = re.sub(r"<title>.*?</title>", lambda _: "<title>" + E(titulo) + "</title>", s, count=1, flags=re.S)
    return por_meta(s, "og:title", titulo, "property")


def ajustar_descricao(s, desc):
    s = por_meta(s, "description", desc)
    return por_meta(s, "og:description", desc, "property")


def pessoa():
    return {"@type": "Person", "@id": PESSOA_ID, "name": AUTOR, "url": DOM + SOBRE}


def editora():
    return {"@type": "Organization", "@id": EDITORA_ID, "name": NOME, "url": DOM,
            "logo": {"@type": "ImageObject", "url": LOGO_PEQ}}


def secao_da_pagina(s, secoes):
    """Seção pelo BreadcrumbList; sem ele, pelo primeiro link para uma página de seção."""
    for _, d in blocos(s):
        if tipo(d) == "BreadcrumbList":
            for it in d.get("itemListElement", []):
                url = it.get("item", "")
                if "/secao-" in url:
                    return url[len(DOM):]
    m = re.search(r'href="(secao-[a-z-]+\.html)"', s.split("</head>", 1)[-1])
    return m[1] if m and m[1] in secoes else None


INSTAGRAM = "https://www.instagram.com/serraseformas/"


def ligar_instagram(s):
    """Garante o link do Instagram no rodapé, sem repetir o que a página já tem."""
    if re.search(r'<a\b[^>]*href="' + re.escape(INSTAGRAM) + '"', s):
        return s
    nav = ('<nav aria-label="Serras &amp; Formas nas redes sociais">'
           f'<a href="{INSTAGRAM}" rel="me">Instagram</a></nav>')
    s, n = re.subn(r'(<div class="rod-links"><nav\b[^>]*>.*?</nav>)', lambda m: m[1] + nav, s, count=1, flags=re.S)
    if not n and 'class="rodape"' not in s and "</main>" in s:
        # Página montada à mão, sem o rodapé do site: rodapé curto com estilo próprio, fora da impressão.
        s = s.replace("</main>", '</main>\n<style>@media print{.sf-rodape-curto{display:none!important}}</style>'
                      '<footer class="sf-rodape-curto" style="max-width:760px;margin:0 auto;padding:24px 20px 40px;'
                      'text-align:center;font:15px/1.6 Inter,Arial,sans-serif">'
                      f'<a href="{INSTAGRAM}" rel="me" style="display:inline-block;padding:10px 12px;color:#65452F">'
                      'Serras &amp; Formas no Instagram</a></footer>', 1)
    return s


def ajustar_pagina(nome, s, secoes):
    if "</head>" not in s:
        return s, None
    url = DOM + ("" if nome == "index.html" else nome)
    if nome in TITULOS:
        s = ajustar_titulo(s, TITULOS[nome])
    elif nome.startswith("artigo-") and "<title>" in s:
        # Título longo de artigo: o Google já mostra o nome do site, então o sufixo sai.
        atual = texto(re.search(r"<title>(.*?)</title>", s, re.S)[1])
        sufixo = " | " + NOME
        if len(atual) > 62 and atual.endswith(sufixo):
            s = re.sub(r"<title>.*?</title>", lambda _: "<title>" + E(atual[:-len(sufixo)]) + "</title>", s, count=1, flags=re.S)
    if nome in DESCRICOES:
        s = ajustar_descricao(s, DESCRICOES[nome])

    robots = ler_meta(s, "robots")
    if robots is None:
        s = por_meta(s, "robots", ROBOTS)
        robots = ROBOTS
    indexavel = "noindex" not in robots
    desc = ler_meta(s, "description") or ""
    titulo = texto(re.search(r"<title>(.*?)</title>", s, re.S)[1]) if "<title>" in s else NOME

    # Open Graph e Twitter mínimos
    if indexavel:
        for chave, valor in (("og:site_name", NOME), ("og:locale", "pt_BR"), ("og:url", url),
                             ("og:title", titulo), ("og:description", desc)):
            if ler_meta(s, chave) is None and valor:
                s = por_meta(s, chave, valor, "property")
        if ler_meta(s, "twitter:card") is None:
            s = por_meta(s, "twitter:card", "summary_large_image")
        if "application/rss+xml" not in cabeca(s):
            s = s.replace("</head>", f'<link rel="alternate" type="application/rss+xml" title="{E(NOME)} — artigos novos" href="{FEED}">\n</head>', 1)

    # Dados estruturados
    info = None
    secao = secao_da_pagina(s, secoes) if nome.startswith("artigo-") else None
    tem_trilha = False
    for m, d in reversed(blocos(s)):
        t = tipo(d)
        novo = d
        if t == "BreadcrumbList":
            tem_trilha = True
        if t in ("Article", "BlogPosting", "NewsArticle"):
            novo = dict(d)
            novo["author"] = pessoa()
            novo.setdefault("publisher", editora())
            novo["isPartOf"] = {"@id": SITE_ID}
            novo["mainEntityOfPage"] = url
            novo.setdefault("url", url)
            novo.setdefault("inLanguage", "pt-BR")
            if desc:
                novo["description"] = desc
            pub = novo.get("datePublished") or ler_meta(s, "article:published_time") or ""
            mod = max(x for x in (novo.get("dateModified") or "", ler_meta(s, "article:modified_time") or "", pub) if x is not None)
            if pub:
                novo["datePublished"] = pub
            if mod:
                novo["dateModified"] = mod
            if secao and secoes.get(secao):
                novo.setdefault("articleSection", secoes[secao]["nome"])
            info = {"url": url, "titulo": novo.get("headline") or titulo, "desc": desc, "pub": pub, "mod": mod,
                    "secao": secao, "imagem": ler_meta(s, "og:image")}
        if t == "WebSite":
            novo = dict(d)
            novo.setdefault("@id", SITE_ID)
            novo.setdefault("alternateName", "Serras e Formas")
            novo.setdefault("inLanguage", "pt-BR")
        if novo is not d:
            s = s[:m.start()] + script(novo, re.search(r'id="([^"]+)"', m[1])[1] if 'id="' in m[1] else "") + s[m.end():]

    if info:
        if info["mod"]:
            s = por_meta(s, "article:modified_time", info["mod"], "property")
        if info["pub"] and ler_meta(s, "article:published_time") is None:
            s = por_meta(s, "article:published_time", info["pub"], "property")
        if not tem_trilha:
            itens = [{"@type": "ListItem", "position": 1, "name": "Biblioteca", "item": DOM + "biblioteca.html"}]
            if secao and secoes.get(secao):
                itens.append({"@type": "ListItem", "position": 2, "name": secoes[secao]["nome"], "item": DOM + secao})
            itens.append({"@type": "ListItem", "position": len(itens) + 1, "name": info["titulo"], "item": url})
            trilha = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": itens}
            s = s.replace("</head>", script(trilha, "sf-trilha") + "\n</head>", 1)

    # Editora e autor descritos por completo na página inicial e na do autor
    if nome in ("index.html", SOBRE):
        grafo = {"@context": "https://schema.org", "@graph": [
            {"@type": "Organization", "@id": EDITORA_ID, "name": NOME, "alternateName": "Serras e Formas",
             "url": DOM, "logo": {"@type": "ImageObject", "url": LOGO, "width": 1200, "height": 1200},
             "description": DESCR_SITE, "founder": {"@id": PESSOA_ID},
             "foundingLocation": {"@type": "Place", "name": LOCAL}, "knowsLanguage": "pt-BR"},
            {"@type": "Person", "@id": PESSOA_ID, "name": AUTOR, "url": DOM + SOBRE,
             "description": "Entusiasta da marcenaria e autor do Serras & Formas, em Petrópolis, RJ.",
             "homeLocation": {"@type": "Place", "name": LOCAL}, "knowsAbout": ASSUNTOS},
        ]}
        novo = script(grafo, "sf-entidades")
        if 'id="sf-entidades"' in s:
            s = re.sub(r'<script type="application/ld\+json" id="sf-entidades">.*?</script>', lambda _: novo, s, flags=re.S)
        else:
            s = s.replace("</head>", novo + "\n</head>", 1)

    if nome in RESPOSTAS and 'class="sf-resposta"' not in s:
        q, r = RESPOSTAS[nome]
        if '<div class="corpo">' in s:
            caixa = f'<aside class="sf-resposta"><h2>{E(q)}</h2><p style="text-align:left;hyphens:manual">{E(r)}</p></aside>'
            s = s.replace('<div class="corpo">', '<div class="corpo">' + caixa, 1)
        else:
            # Página montada à mão, sem o style.css do site: a caixa leva o próprio estilo.
            caixa = (f'<aside class="sf-resposta" style="padding:16px 20px;border-left:3px solid #C6A477;'
                     f'background:#F5F0E6;margin:22px 0;max-width:40em"><h2 style="margin:0 0 8px;font-size:24px;'
                     f'line-height:1.2">{E(q)}</h2><p style="margin:0;font-size:19px;line-height:1.5">{E(r)}</p></aside>')
            s = re.sub(r'(<p class="lede">.*?</p>)', lambda m: m[1] + caixa, s, count=1, flags=re.S)

    # Cache-bust dos CSS/JS comuns depois da melhoria de vitrine e compartilhamento.
    s = re.sub(r'((?:href|src)=["\'](?:\./)?(?:style\.css|site\.js))(?:\?v=[^"\']*)?(["\'])',
               lambda m: m[1] + "?v=sf85" + m[2], s)
    s = preencher_alt(s)
    s = ligar_instagram(s)
    return s, info


def ler_secoes(root, mapa):
    secoes = {}
    for loc in re.findall(r"<loc>(.*?)</loc>", mapa):
        p = loc[len(DOM):]
        if p.startswith("secao-") and (root / p).exists():
            s = (root / p).read_text(encoding="utf8")
            h1 = re.search(r"<h1[^>]*>(.*?)</h1>", s, re.S)
            secoes[p] = {"nome": texto(h1[1]) if h1 else p, "desc": ler_meta(s, "description") or ""}
    return secoes


def rfc822(d):
    a, m, dd = (int(x) for x in d[:10].split("-"))
    return format_datetime(datetime(a, m, dd, 12, 0, tzinfo=BR))


def gerar_feed(root, artigos):
    itens = sorted((a for a in artigos if a["pub"]), key=lambda a: (a["pub"], a["url"]), reverse=True)
    # Distribuir os guias na ordem editorial da biblioteca, mantendo pubDate.
    if (root / "biblioteca.html").exists():
        lista = (root / "biblioteca.html").read_text(encoding="utf8").split('id="todos">')[-1].split("</ul>")[0]
        ordem = re.findall(r'href="(artigo-[^"]+\.html)"', lista)
        posicao = {nome: i for i, nome in enumerate(ordem)}
        itens.sort(key=lambda a: posicao.get(a["url"].rsplit("/", 1)[-1], len(ordem)))
    ultimo = max((a["mod"] or a["pub"] for a in itens), default=str(date.today()))
    partes = []
    for a in itens:
        extra = ""
        img = a.get("imagem") or ""
        if img.startswith(DOM):
            arq = root / img[len(DOM):]
            if arq.exists():
                ext = arq.suffix.lower().lstrip(".")
                mime = {"jpg": "image/jpeg", "jpeg": "image/jpeg", "svg": "image/svg+xml"}.get(ext, "image/" + ext)
                extra = f'\n      <enclosure url="{xesc(img)}" length="{arq.stat().st_size}" type="{mime}"/>'
        cat = f"\n      <category>{xesc(a['secao_nome'])}</category>" if a.get("secao_nome") else ""
        partes.append(f"""    <item>
      <title>{xesc(a['titulo'])}</title>
      <link>{xesc(a['url'])}</link>
      <guid isPermaLink="true">{xesc(a['url'])}</guid>
      <pubDate>{rfc822(a['pub'])}</pubDate>
      <dc:creator>{xesc(AUTOR)}</dc:creator>{cat}
      <description>{xesc(a['desc'])}</description>{extra}
    </item>""")
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom" xmlns:dc="http://purl.org/dc/elements/1.1/">
  <channel>
    <title>{xesc(NOME)}</title>
    <link>{DOM}</link>
    <atom:link href="{DOM}{FEED}" rel="self" type="application/rss+xml"/>
    <description>{xesc(DESCR_SITE)}</description>
    <language>pt-BR</language>
    <lastBuildDate>{rfc822(ultimo)}</lastBuildDate>
    <image>
      <url>{LOGO_PEQ}</url>
      <title>{xesc(NOME)}</title>
      <link>{DOM}</link>
    </image>
{chr(10).join(partes)}
  </channel>
</rss>
"""
    (root / FEED).write_text(xml, encoding="utf8")


def gerar_llms(root, artigos, secoes, paginas):
    def item(url, t, d):
        return f"- [{t}]({url})" + (f": {d}" if d else "")

    def pag(p):
        s = paginas.get(p)
        if not s:
            return None
        h1 = re.search(r"<h1[^>]*>(.*?)</h1>", s, re.S)
        t = texto(h1[1]) if h1 else texto(re.search(r"<title>(.*?)</title>", s, re.S)[1])
        return item(DOM + ("" if p == "index.html" else p), t, ler_meta(s, "description") or "")

    linhas = [f"# {NOME}", "",
              f"> Biblioteca brasileira de marcenaria em português, escrita por {AUTOR}, entusiasta da "
              "marcenaria, a partir da sua oficina em Petrópolis (RJ). Ferramentas manuais, afiação, máquinas, "
              "encaixes, madeiras, acabamento, projetos e história do mobiliário.", "",
              "Site independente e sem fins comerciais. Cada artigo traz, no final, as fontes consultadas "
              "e os créditos das imagens. Ao citar um texto, indique o título do artigo e o endereço da página.", "",
              "## Comece por aqui", ""]
    for p in ("marcenaria-para-iniciantes.html", "guia-de-plainas.html", "guia-serra-de-fita.html",
              "guia-de-acabamento.html", "biblioteca.html", "artigo-glossario-portugues-ingles.html", SOBRE):
        l = pag(p)
        if l:
            linhas.append(l)
    por_secao = {}
    for a in artigos:
        por_secao.setdefault(a["secao"] if a["secao"] in secoes else None, []).append(a)
    for p, info in secoes.items():
        lst = por_secao.get(p)
        if not lst:
            continue
        linhas += ["", f"## {info['nome']}", ""]
        if info["desc"]:
            linhas += [f"Seção: [{info['nome']}]({DOM}{p}). {info['desc']}", ""]
        for a in sorted(lst, key=lambda a: a["titulo"].lower()):
            linhas.append(item(a["url"], a["titulo"], a["desc"]))
    if por_secao.get(None):
        linhas += ["", "## Outros artigos", ""]
        for a in sorted(por_secao[None], key=lambda a: a["titulo"].lower()):
            linhas.append(item(a["url"], a["titulo"], a["desc"]))
    linhas += ["", "## Optional", ""]
    for p in ("escolas.html", "referencias.html", "fabricantes.html", "galeria.html", "mapa-do-site.html", "contato.html"):
        l = pag(p)
        if l:
            linhas.append(l)
    linhas += ["", f"Mapa completo das páginas: {DOM}sitemap.xml · Artigos novos (RSS): {DOM}{FEED}", ""]
    (root / "llms.txt").write_text("\n".join(linhas), encoding="utf8")


def gerar_robots(root):
    (root / "robots.txt").write_text(
        "# Serras & Formas\n"
        "# Buscadores e assistentes de IA podem ler todo o conteúdo público do site.\n"
        "User-agent: *\n"
        "Allow: /\n\n"
        f"Sitemap: {DOM}sitemap.xml\n"
        f"Sitemap: {DOM}{FEED}\n", encoding="utf8")


def atualizar_sitemap(root, mapa, artigos):
    mod = {a["url"]: a["mod"] for a in artigos if a["mod"]}

    def troca(m):
        loc, atual = m[1], m[2]
        nova = max(atual or "", mod.get(loc, ""))
        return m[0] if not nova or nova == atual else m[0].replace(
            f"<lastmod>{atual}</lastmod>", f"<lastmod>{nova}</lastmod>") if atual else m[0].replace(
            "</loc>", f"</loc>\n    <lastmod>{nova}</lastmod>", 1)
    novo = re.sub(r"<url>\s*<loc>([^<]+)</loc>(?:\s*<lastmod>([^<]*)</lastmod>)?", troca, mapa)
    if novo != mapa:
        (root / "sitemap.xml").write_text(novo, encoding="utf8")


def aplicar(root="."):
    root = Path(root)
    mapa = (root / "sitemap.xml").read_text(encoding="utf8")
    secoes = ler_secoes(root, mapa)
    artigos, paginas, mudou = [], {}, 0
    for arq in sorted(root.glob("*.html")):
        if IGNORAR.match(arq.name):
            continue
        s = arq.read_text(encoding="utf8")
        novo, info = ajustar_pagina(arq.name, s, secoes)
        paginas[arq.name] = novo
        if novo != s:
            arq.write_text(novo, encoding="utf8")
            mudou += 1
        if info and arq.name.startswith("artigo-"):
            info["secao_nome"] = secoes.get(info["secao"], {}).get("nome")
            artigos.append(info)
    atualizar_sitemap(root, mapa, artigos)
    gerar_feed(root, artigos)
    gerar_llms(root, artigos, secoes, paginas)
    gerar_robots(root)
    print(f"seo: {mudou} página(s) ajustada(s), {len(artigos)} artigos no feed e no llms.txt")


if __name__ == "__main__":
    aplicar(sys.argv[1] if len(sys.argv) > 1 else ".")
