"""Gerador isolado do diretório; não regenera artigos ou índices."""
from html import escape, unescape
from pathlib import Path
from urllib.parse import urlsplit
import json, re, sys, unicodedata

BASE=Path(__file__).resolve().parent
def e(s):return escape(str(s or ""),quote=True)
def slug(s):
    s=unicodedata.normalize("NFKD",s).encode("ascii","ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+","-",s).strip("-")
def limpa(s):
    return " ".join(unescape(re.sub(r"<[^>]*>"," ",s or "")).split())
def seguro(s):
    if not isinstance(s,str):return ""
    p=urlsplit(s)
    return s if p.scheme in ("https","http") and p.netloc and not p.username and not p.password else ""
def link(u,rotulo,classe=""):
    return f'<a class="{e(classe)}" href="{e(u)}">{e(rotulo)}</a>'
def fone(n):
    if not isinstance(n,str):return ""
    d=re.sub(r"[^0-9+]","",n)
    return d if re.fullmatch(r"\+?\d{7,16}",d) else ""
def initials(n):
    v=[t for t in re.findall(r"[^\W_]+",n) if t.lower() not in {"de","da","do","das","dos","e"}]
    if not v:return "SF"
    if len(v)==1:return v[0][:3].upper()
    return "".join(x[0] for x in v[:3]).upper()
PRES={"nac":"Fabricante brasileiro","loja":"Loja brasileira","vende":"Vende no Brasil","ext":"Disponibilidade no Brasil não confirmada"}
RELATED={
 "Harvey Industries":[("media/harvey-hw614-hw616-manual-original-en.pdf","Manual original em inglês HW614/HW616 (PDF, 20 páginas)"),("artigo-manual-serra-de-fita-harvey-hw616.html","Manual Harvey HW614/HW616: resumo"),("artigo-serra-de-fita-harvey-hw616-manutencao.html","Manutenção da Harvey HW616")],
 "Stanley":[("artigo-plainas-de-metal-guia.html","Guia de plainas de metal"),("artigo-plainas-antigas-identificar-escolher-e-restaurar.html","Como escolher e restaurar plainas antigas")],
 "Maksiwa":[("artigo-desempenadeira-afiar-e-reinstalar-as-facas.html","Desempenadeira: afiação e reinstalação")],
 "Indfema":[("artigo-desempenadeira-afiar-e-reinstalar-as-facas.html","Desempenadeira: afiação e reinstalação")],
 "Lie-Nielsen Toolworks":[("artigo-plainas-de-metal-guia.html","Guia de plainas de metal")],
 "Veritas (Lee Valley)":[("artigo-gabaritos-de-afiacao.html","Gabaritos de afiação"),("artigo-plainas-de-metal-guia.html","Guia de plainas de metal"),("artigo-do-sarrafo-ao-bastao-berco-em-v.html","Do sarrafo ao bastão: berço em V")],
 "Silmar Rodrigues":[("artigo-que-plaina-comprar-no-brasil.html","Que plaina comprar no Brasil")],
 "RMW Tools — Ricardo Morcegão Woodworking":[("artigo-que-plaina-comprar-no-brasil.html","Que plaina comprar no Brasil")],
}
def categoria(it):
    if it.get("tipo"):return it["tipo"]
    if it.get("cat")=="Marcas históricas":return "Marca histórica"
    if it.get("cat")=="Lojas" or it.get("br")=="loja":return "Revenda"
    if it.get("cat")=="Artesãos":return "Artesão"
    return "Fabricante ou marca"

def cartao(it,pais,card_id):
    nome=it["n"]
    cidade,estado=it.get("cidade",""),it.get("estado","")
    if cidade and estado:
        local_html=f'{e(cidade)} <span class="fab-ponto" aria-hidden="true">·</span> {e(estado)}'
    elif cidade or estado:
        local_html=f'{e(cidade or estado)} <small>({"região" if cidade else "cidade"} não confirmada)</small>'
    else:
        local_html='<span class="fab-sem-base">Cidade e região não confirmadas</span>'
    place=" ".join(x for x in (cidade,estado,it.get("local","")) if x)
    cat=it.get("cat") or "Ferramentas e materiais"
    tipo=categoria(it)
    br=it.get("br","ext")
    site=seguro(it.get("u"))
    contato=seguro(it.get("contato") or it.get("contato_url"))
    fonte_logo=seguro(it.get("logo_fonte"))
    logo=it.get("logo","")
    if fonte_logo and re.fullmatch(r"media/fabricantes/[a-z0-9.-]+\.(?:webp|png|svg)",logo):
        sinal=f'<span class="fab-sinal"><img src="{e(logo)}" loading="lazy" decoding="async" alt="" width="78" height="43"></span>'
    else:
        sinal=f'<span class="fab-sinal fab-monograma" aria-label="Identificador editorial; não é o logo oficial" title="Identificador editorial, não é o logo oficial">{e(initials(nome))}</span>'
    rawmail=it.get("email") or ""
    mail=rawmail if isinstance(rawmail,str) and re.fullmatch(r"[A-Za-z0-9_.+%-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",rawmail) else ""
    rawtel=it.get("telefone") or ""
    tel=fone(rawtel)
    w=it.get("whatsapp") or ""
    wa=""
    if isinstance(w,str) and w.startswith("https://wa.me/") and re.fullmatch(r"https://wa\.me/\d{8,15}/?",w):
        wa=w
    elif fone(w).startswith("+"):
        wa="https://wa.me/"+fone(w)[1:]
    canais=[]
    if tel:
        canais.append(link("tel:"+tel,rawtel))
    if wa:
        canais.append(link(wa,"WhatsApp"))
    if mail:
        canais.append(link("mailto:"+mail,mail))
    if contato:
        canais.append(link(contato,"Página de contato"))
    canais_html="".join(canais) if canais else '<span>Sem telefone ou e-mail verificado nesta ficha.</span>'
    if not canais and site:
        canais_html+=" "+link(site,"Consultar site oficial")
    A=[link(u,t) for u,t in RELATED.get(nome,[])]
    if site:A.append(link(site,"Site oficial da marca"))
    if contato and contato!=site:A.append(link(contato,"Canal oficial de atendimento"))
    fonte_local=seguro(it.get("local_fonte"))
    if fonte_local and fonte_local not in (site,contato):A.append(link(fonte_local,"Fonte da localização e do contato" if it.get("contato_fonte")==fonte_local else "Fonte da localização"))
    fonte_contato=seguro(it.get("contato_fonte"))
    if fonte_contato and fonte_contato not in (site,contato,fonte_local):A.append(link(fonte_contato,"Fonte do telefone e e-mail"))
    if fonte_logo:A.append(link(fonte_logo,it.get("logo_credito") or "Origem e direitos do logotipo"))
    if seguro(it.get("logo_licenca")):A.append(link(it["logo_licenca"],"Licença do logotipo"))
    texto=limpa(it.get("d")) or "Consulte a ficha técnica no canal oficial."
    procura=" ".join((nome,pais,place,cat,it.get("faz",""),texto)).lower()
    detalhes="<ul>"+"".join(f"<li>{x}</li>" for x in A)+"</ul>" if A else "<p>Não há um site oficial confirmado nesta ficha.</p>"
    notas=" ".join(limpa(it.get(k)) for k in ("nota","nota_email","contato_nota","nota_contato","local_nota")).strip()
    if notas:detalhes+=f"<p>{e(notas)}</p>"
    return f'''<article class="fab-cartao" id="{e(card_id)}" data-pais="{e(pais)}" data-cat="{e(cat)}" data-br="{e(br)}" data-busca="{e(procura)}">
<header class="fab-cab-cartao">{sinal}<div><span class="fab-tipo">{e(tipo)}</span><h3>{e(nome)}</h3></div></header>
<p class="fab-local"><strong>Cidade e região:</strong> {local_html} <span class="fab-pais-ficha">{e(pais)}</span></p>
<p class="fab-faz"><strong>O que faz:</strong> {e(it.get("faz",""))}</p>
<p class="fab-desc">{e(texto)}</p>
<div class="fab-contatos"><span class="fab-contato-titulo">Contato</span><div>{canais_html}</div></div>
<details class="fab-ficha"><summary>Abrir ficha e links</summary><p>{e(cat)}</p>{detalhes}<a href="#{e(card_id)}">Link desta ficha</a></details>
</article>'''

def conteudo(fab):
    paises=[p for p in fab if p.get("itens")]
    all_itens=[it for p in paises for it in p["itens"]]
    total=len(all_itens)
    merc=sum(categoria(i) not in ("Revenda","Marca histórica") for i in all_itens)
    cats=sorted({it.get("cat","Ferramentas e materiais") for it in all_itens})
    def opts(seq):
        return "".join(f'<option value="{e(x)}">{e(x)}</option>' for x in seq)
    blocos=[]
    seen=set()
    for p in paises:
        cards=[]
        for it in sorted(p["itens"],key=lambda it:slug(it["n"])):
            idc="marca-"+slug(it["n"])
            if idc in seen:idc+="-"+slug(p["pais"])
            if idc in seen:raise ValueError("Marca duplicada: "+idc)
            seen.add(idc)
            cards.append(cartao(it,p["pais"],idc))
        blocos.append(f'<section class="fab-pais" id="{e(p["id"])}"><h2>{e(p["pais"])} <small>{len(cards)} fichas</small></h2><div class="fab-grade">{"".join(cards)}</div></section>')
    paislinks="".join(link("#"+p["id"],p["pais"]) for p in paises)
    busca=f'''<div class="fab-filtros" id="fab-filtros" hidden>
<label class="fab-busca">Buscar por marca, ferramenta ou país<input type="search" id="fab-q" placeholder="Ex.: Harvey, serra de fita, Canadá" autocomplete="off"></label>
<label>País<select id="fab-pais"><option value="">Todos</option>{opts([p["pais"] for p in paises])}</select></label>
<label>Especialidade<select id="fab-cat"><option value="">Todas</option>{opts(cats)}</select></label>
<label>Presença no Brasil<select id="fab-br"><option value="">Todas</option>{"".join(f'<option value="{e(k)}">{e(v)}</option>' for k,v in PRES.items())}</select></label>
<button type="button" id="fab-limpar">Limpar filtros</button></div>'''
    html=f'''
<div class="wrap fab" id="guia-fabricantes">
<div class="trilha"><a href="./">Início</a> / <a href="referencias.html">Referências</a> / Fabricantes</div>
<header class="fab-abertura">
<div><span class="fab-sobrelinha">Diretório de oficina</span><h1>Fabricantes e marcas de marcenaria</h1>
<p>Descubra quem faz ferramentas, máquinas e materiais para trabalhar madeira, onde cada marca está e como falar com ela.</p></div>
<dl><div><dt>Fabricantes, marcas e artesãos</dt><dd>{merc}</dd></div><div><dt>Países no guia</dt><dd>{len(paises)}</dd></div></dl>
</header>
<p class="fab-intro">O guia reúne {total} fichas. Lojas e marcas históricas aparecem identificadas. Os contatos apontam para canais da empresa; quando não há telefone ou e-mail verificado, a ficha indica o site ou formulário oficial, se disponível.</p>
{busca}
<p id="fab-status" class="fab-status" aria-live="polite">{total} fichas</p>
<nav class="fab-paises" aria-label="Navegar por país">{paislinks}</nav>
<p id="fab-sem-resultado" hidden>Nenhuma ficha encontrada. Tente outro termo ou limpe os filtros.</p>
{"".join(blocos)}
<section id="para-fabricantes" class="fab-parceria"><span class="fab-sobrelinha">Informações e parcerias</span><h2>Para fabricantes e lojas</h2>
<p>Quer corrigir uma ficha, disponibilizar um logotipo para uso editorial ou conversar sobre patrocínio? Conte à equipe qual marca representa e inclua o link da ficha, se existir.</p>
<p>Os perfis são editoriais. Os logotipos identificam as marcas e não indicam endosso ou parceria; iniciais em fundo liso são identificadores do guia, não logotipos oficiais. Apoios e eventuais links comerciais são identificados separadamente.</p>
<p><a class="fab-cta" href="contato.html">Falar com o Serras &amp; Formas</a></p></section></div>
<script src="fabricantes-guia.js?v=1" defer></script>'''
    return html, f"Guia de {total} fabricantes, marcas e lojas de marcenaria em {len(paises)} países, com especialidades, links oficiais e canais públicos de contato."

def carregar(path=BASE/"fabricantes.json"):
    return json.loads(Path(path).read_text(encoding="utf-8"))
def publicar(root=BASE.parent):
    root=Path(root); page=root/"fabricantes.html"
    html,descricao=conteudo(carregar(root/"_fonte/fabricantes.json"))
    s=page.read_text(encoding="utf-8")
    s,n=re.subn(r'(<main\b[^>]*>).*?(</main>)',lambda m:m[1]+html+m[2],s,count=1,flags=re.S)
    if n!=1:raise ValueError("Página de fabricantes sem <main>")
    s=s.replace(">Petrópolis, Serra Fluminense<",">Petrópolis - Serra Fluminense<")
    s=s.replace('fabricantes-guia.css?v=1','fabricantes-guia.css?v=2')
    if 'href="fabricantes-guia.css?v=2"' not in s:
        s=s.replace("</head>",'<link rel="stylesheet" href="fabricantes-guia.css?v=2">\n</head>',1)
    for prefix in ('<meta name="description" content="','<meta property="og:description" content="'):
        s=re.sub(re.escape(prefix)+r'[^"]*',lambda m:prefix+e(descricao),s,count=1)
    page.write_text(s,encoding="utf-8")

if __name__=="__main__":
    publicar(sys.argv[1] if len(sys.argv)>1 else BASE.parent)
