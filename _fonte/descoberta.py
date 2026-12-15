"""Publicação das páginas de navegação e revisão final após gerar os artigos."""
import html, json, re
from pathlib import Path
from urllib.parse import urlsplit, unquote

F=Path(__file__).resolve().parent
ACERVO=json.loads((F/'acervo.json').read_text(encoding='utf8'))
E=html.escape
DATA='2026-12-12'
AUTOR='Alexandre Charão'
SOBRE='sobre.html'
GUIA='marcenaria-para-iniciantes.html'
PLAINAS='guia-de-plainas.html'
def link(p,t):
    return f'<a href="{p}">{E(t)}</a>'
def artigo(slug,t):
    return link('artigo-'+slug+'.html',t)
def key(s):
    parts=unquote(urlsplit(html.unescape(s)).path).split('/')
    return parts[-2] if 'thumb' in parts else parts[-1]
def colecao(s):
    return ACERVO.get(key(s)) if s.startswith('https://') else None

def imagem(m):
    tag=m[0]
    match=re.search(r'\ssrc="([^"]+)"',tag)
    if not match:return tag
    src=match[1]
    item=colecao(src)
    if not item:return tag
    local,w,h=item['file']
    mini='330px-' in src or 'width=330' in src
    tag=re.sub(r'\s(?:width|height|srcset|sizes)="[^"]*"','',tag)
    attrs=f'width="{w}" height="{h}"'
    if w>600:
        menor=local.replace('.webp','-480.webp')
        sizes='(max-width: 550px) 92vw, 240px' if mini else '(max-width: 800px) 92vw, 740px'
        attrs+=f' srcset="{menor} 480w, {local} {w}w" sizes="{sizes}"'
        if mini:local=menor
    return tag.replace('src="'+src+'"',f'src="{local}" {attrs}',1)
def foto(nome,alt,leg,fonte,autor,w,h):
    src='media/acervo/'+nome
    return f'<figure class="foto"><img src="{src}.webp" width="{w}" height="{h}" srcset="{src}-480.webp 480w, {src}.webp {w}w" sizes="(max-width:800px) 90vw, 620px" loading="lazy" decoding="async" alt="{alt}"><figcaption>{leg} <span class="credito">Foto de {link(fonte,autor)}, <a href="https://creativecommons.org/publicdomain/zero/1.0/" rel="license">CC0</a>, via Wikimedia Commons.</span></figcaption></figure>'

def guia(titulo,intro,temas,rotulo,imagem):
    links=''.join(f'<a href="#passo-{i}">{i:02} · {E(t[0])}</a>' for i,t in enumerate(temas,1))
    partes=''.join(f'<section id="passo-{i}"><h2>{E(t[0])}</h2>{t[1]}</section>' for i,t in enumerate(temas,1))
    return f'''<div class="wrap"><div class="trilha"><a href="index.html">Início</a> / {rotulo}</div>
<article class="sf-guia"><header class="mast"><div><span class="eyebrow">{rotulo}</span><h1 class="medio">{titulo}</h1><p class="deck">{intro}</p></div>
<figure class="capa">{imagem}</figure></header>
<div class="leitura-grade"><nav aria-label="Nesta página" class="sf-atalhos">{links}</nav>
<div class="leitura-col"><div class="corpo">{partes}</div></div></div></article></div>'''

def novas(pag):
    def mini(arquivo):
        m=re.search(r'<img [^>]*src="media/'+re.escape(arquivo)+r'"[^>]*>',pag['galeria.html'])
        if not m:raise ValueError(arquivo)
        return m[0].replace('loading="lazy"','fetchpriority="high"').replace('300px"','610px"')+'<figcaption>Acervo Serras &amp; Formas · Petrópolis, RJ</figcaption>'
    sobre=[
    ('A oficina em Petrópolis',f'''<p>Comecei na marcenaria em janeiro de 2020. Ainda me considero um aprendiz. Foi na minha pequena oficina em Petrópolis, na Serra Fluminense, que as dúvidas começaram a virar anotações.</p>
<p>Uma delas é muito concreta por aqui. Quanto tempo uma prancha precisa ficar na oficina antes de virar móvel? Para responder, precisei olhar para a umidade do ar, para a maneira de empilhar e para o que muda de uma semana para a outra. Esse caminho está no texto sobre {artigo("secar-e-armazenar-madeira","secagem e armazenamento da madeira")}.</p>
<p>Na {link("galeria.html","galeria da oficina")} você pode ver as bancadas, as ferramentas e algumas soluções que experimentei.</p>'''),
    ('O que aprendo com os outros','\n<p>Uma das coisas que mais me encantam na marcenaria é descobrir quantas maneiras diferentes existem de chegar a um mesmo resultado. Cada marceneiro tem seus métodos, suas preferências e seus pequenos segredos de oficina. Até hoje, tive quatro oportunidades de aprender presencialmente com marceneiros que admiro.</p>\n<p>Em <strong>2022</strong>, fiz meu primeiro curso com <strong>Fernando Belchior</strong>. Foram duas semanas de uma introdução à marcenaria bastante completa. Foi quando comecei a organizar muito do que vinha aprendendo por conta própria.</p>\n<p>Em <strong>2023</strong>, voltei a estudar com Fernando, dessa vez também com o canadense <strong>Adrian Ferrazzutti</strong>, em um <a href="artigo-curso-cadeiras-adrian-ferrazzutti-fernando-belchior.html">curso inteiramente dedicado à construção de cadeiras</a>. Em cinco dias, passamos do desenho no papel à construção de um <em>mock-up</em>, um modelo de cadeira em tamanho real que nos permitiu testar as proporções e o conforto. Desenhar uma cadeira antes mesmo de pensar nos cortes mudou a maneira como olho para um móvel.</p>\n<p>Ainda em <strong>2023</strong>, fiz um curso com <strong>Vinicius Carvas</strong> para construir uma <strong>mesa Ban</strong>. O que mais me chamou a atenção nesse projeto foi a maneira como os encaixes permitem desmontar a mesa inteira e depois montá-la de novo.</p>\n<p>Em <strong>2026</strong>, fiz o <a href="artigo-afiacao-metodo-morito.html">curso de afiação com Morito Ebine</a> e, logo em seguida, o de construção de uma minicadeira. Ao longo desses oito dias, explorei diferentes tipos de encaixe e trabalhei com ferramentas manuais e elétricas. É curioso perceber quanto conhecimento de marcenaria pode caber em uma cadeira tão pequena.</p>\n<p>Boa parte do meu aprendizado também acontece fora da oficina, com livros, revistas especializadas e manuais publicados em outros idiomas. Há muito material sobre marcenaria que ainda é difícil encontrar em português.</p>\n<p>O Serras &amp; Formas nasceu também dessa vontade de compartilhar o que encontro pelo caminho, registrar minhas experiências, reunir conhecimentos dispersos e indicar as fontes originais para quem quiser se aprofundar.</p>\n<p><strong>Afinal, escrever sobre marcenaria é, para mim, mais uma maneira de aprender marcenaria.</strong></p>'),
    ('Como preparo os artigos',f'''<p>Um relato de oficina descreve uma experiência minha. Uma resenha ou tradução comentada apresenta o trabalho de outra pessoa. Nos projetos em andamento, os desenhos mostram decisões que ainda podem mudar.</p><p>Dou preferência a fotografias próprias, em domínio público ou CC0. Quando uso uma imagem licenciada, mantenho o crédito e a indicação da licença. Algumas imagens foram convertidas para WebP e redimensionadas. As ilustrações geradas por IA ajudam a visualizar uma ideia. Para medidas e encaixes, consulte as cotas e os diagramas.</p><p>Se você identificar um erro de medida, uma fonte ausente ou um crédito incompleto, {link("contato.html","escreva para mim")} com o título do artigo e o trecho em questão.</p>''')]
    inic=[
    ('Por onde começar na marcenaria?',f'''<p>Escolha uma peça pequena e identifique o que precisa aprender para fazê-la. Uma mesa lateral, por exemplo, obriga a pensar na altura, na união das pernas com os aventais e no movimento do tampo. O {artigo("construcao-pequena-mesa","projeto da pequena mesa")} mostra essas decisões antes do primeiro corte.</p><p>Para começar com um exercício menor, pegue dois retalhos. Escolha uma borda reta em cada um e marque a mesma distância a partir dela. Junte as peças para conferir se os riscos se encontram. É uma maneira de entender {artigo("graminho-tipos-uso-e-exercicios","o que o graminho faz")}.</p>'''),
    ('Quais ferramentas vale conhecer primeiro?',f'''<p>O esquadro confere o ângulo. O graminho repete uma distância. A plaina regulariza uma superfície e o formão permite ajustar cantos e encaixes. Antes de comprar, associe cada ferramenta a uma tarefa do seu projeto.</p><p>Veja {link(PLAINAS,"como escolher uma plaina")} e {artigo("formao-anatomia-e-tipos","como distinguir os tipos de formão")}. Para acompanhar um vídeo estrangeiro, consulte o {artigo("glossario-portugues-ingles","glossário de marcenaria em português e inglês")}.</p>'''),
    ('Como ler uma prancha?',f'''<p>Olhe primeiro a peça de comprido. Depois examine as faces e o topo. Uma prancha bonita de frente pode revelar uma torção quando vista pela ponta. O guia de {artigo("escolher-armazenar-madeira","escolha da madeira")} mostra o que procurar. Na oficina, a próxima questão é {artigo("secar-e-armazenar-madeira","como empilhar e acompanhar a umidade")}.</p>'''),
    ('Como estudar o primeiro encaixe?',f'''<p>Observe uma cadeira de lado e siga a travessa até a perna. Como as duas se unem? O artigo sobre {artigo("espiga-e-furo","espiga e furo")} abre essa junção em desenho. Antes de decidir pelo acabamento, compare os {artigo("lixas-graos-e-sequencia","grãos de lixa")} em uma sobra da mesma madeira.</p>'''),
    ('Onde aprender no Rio de Janeiro?',f'''<p>O {link("escolas.html#rj","guia de cursos no estado do Rio de Janeiro")} reúne opções na capital e em Nova Friburgo. Antes da matrícula, pergunte se a turma aceita iniciantes, quais ferramentas a escola oferece e que peça você vai construir. Para aprender a trabalhar com máquinas, procure orientação presencial.</p><p>Em Petrópolis, compartilho aqui a experiência de {artigo("como-montar-sua-oficina","montar minha pequena oficina")}. Para outras regiões, consulte as {link("escolas.html","escolas de marcenaria no Brasil")}.</p>''')]
    plan=[
    ('Qual plaina comprar primeiro?',f'''<p>Para alisar e fazer pequenos ajustes, a nº 4 é um ponto de partida versátil. Para acertar uma borda longa, o comprimento da sola ganha importância. Se a tarefa for trabalhar o topo de uma peça, compare também as plainas de bisel para cima.</p><p>Leia {artigo("que-plaina-comprar-no-brasil","o guia de compra no Brasil")} e veja {artigo("plaina-n4-e-plaina-164-bisel-para-baixo-ou-para-cima","as diferenças entre as nº 4, 164 e 604")}.</p>'''),
    ('Como identificar as peças?',f'''<p>Vire a plaina e observe a sola e a abertura por onde aparece o fio. Volte ao lado de cima e localize o ferro, o contraferro e os ajustes. O {artigo("plainas-de-metal-guia","guia ilustrado de plainas metálicas")} explica a função de cada parte.</p>'''),
    ('O que conferir antes de regular?',f'''<p>Comece pelo estado do fio. Uma lâmina sem corte dificulta perceber o efeito de cada ajuste. O texto sobre {artigo("gabaritos-de-afiacao","gabaritos de afiação")} explica como repetir a posição da lâmina. Depois, siga o roteiro de {artigo("como-afiar-regular-e-usar-sua-plaina","afiação, regulagem e uso")}.</p>'''),
    ('E se a plaina for antiga?',f'''<p>Antes de pensar no acabamento dos punhos, examine o corpo fundido, a região da boca e as peças que faltam. O guia de {artigo("plainas-antigas-identificar-escolher-e-restaurar","identificação e restauração")} ajuda a pesar o trabalho de recuperação.</p>'''),
    ('Como praticar?',f'''<p>Reserve retalhos e compare os resultados enquanto muda uma regulagem de cada vez. Experimente os {artigo("cinco-exercicios-plaina","cinco exercícios de bancada")}. Para ver como a plaina também produz curvas, acompanhe {artigo("do-sarrafo-ao-bastao-berco-em-v","a passagem do sarrafo quadrado ao bastão")}.</p>''')]
    return {SOBRE:('Alexandre Charão e a oficina em Petrópolis','Comecei na marcenaria em janeiro de 2020. No Serras & Formas, compartilho o que aprendo na oficina, em cursos e nos livros que leio.',guia('Alexandre Charão','Sou aprendiz de marcenaria. Escrevo em português sobre as ferramentas, os projetos e as dúvidas que me acompanham na bancada.',sobre,'Sobre o autor',mini('oficina-bancada.webp')),'ProfilePage','media/oficina-bancada.webp'),
    GUIA:('Marcenaria para iniciantes em português','Um roteiro para começar na marcenaria, da escolha da madeira ao primeiro encaixe, com projetos, ferramentas e cursos no Brasil.',guia('Marcenaria para iniciantes','Comece com uma peça que gostaria de fazer. A partir dela, escolha a madeira, entenda as ferramentas e estude um encaixe de cada vez.',inic,'Roteiro de leitura',mini('bancada-pecas-cadeira.webp')),'CollectionPage','media/bancada-pecas-cadeira.webp'),
    PLAINAS:('Plainas manuais: guia de leitura','Qual plaina comprar no Brasil, como identificar as peças e por onde começar a afiação, a regulagem e a restauração.',guia('Qual plaina usar?','Da primeira compra à primeira apara, cinco perguntas para encontrar a leitura que faz falta na bancada.',plan,'Ferramentas manuais',re.search(r'<figure class="capa">(.+?)</figure>',pag['artigo-plainas-de-metal-guia.html'],re.S)[1]),'CollectionPage','media/plaina-stanley-morito.webp')}
RESPOSTAS={
'bloco-em-v':('Para que serve um bloco em V?', 'As duas faces inclinadas apoiam a peça em dois pontos e mantêm seu eixo no plano central do V. Essa geometria ajuda a assentar um bastão redondo ou a apresentar uma quina do sarrafo para cima.'),
'que-plaina-comprar-no-brasil':('Qual é uma boa primeira plaina?', 'A nº 4 é a escolha inicial dos três marceneiros citados neste guia. Antes de comparar marcas, confira a condição da sola, do ferro e dos mecanismos de ajuste.'),
'do-sarrafo-ao-bastao-berco-em-v':('Como arredondar um sarrafo sem torno?', 'Com a peça apoiada em um berço em V, as quatro quinas são aplainadas até formar um octógono. Ao dividir as novas arestas em faces cada vez menores, a seção se aproxima de um círculo.'),
'secar-e-armazenar-madeira':('Quanto tempo a madeira precisa ficar na oficina?', 'O calendário sozinho não responde. A espessura da prancha, a ventilação e a umidade do ambiente afetam o prazo. Compare medições ao longo do tempo e considere o ambiente onde o móvel vai ficar.'),
'escolher-armazenar-madeira':('O que observar antes de comprar uma prancha?', 'Examine as duas faces, olhe de uma ponta à outra pelas bordas e confira o topo. Procure rachaduras e torções. A leitura de umidade complementa essa inspeção.'),
'espiga-e-furo':('Por que abrir o furo antes de fazer a espiga?', 'É mais fácil ajustar as faces externas da espiga à largura do furo já aberto do que corrigir as paredes internas de um furo estreito. A montagem a seco mostra onde o encaixe ainda precisa de ajuste.'),
'graminho-tipos-uso-e-exercicios':('Para que serve um graminho?', 'O graminho transfere uma distância de uma peça para outra. A guia acompanha uma borda de referência e a ponta risca uma linha paralela a ela. A regulagem permanece a mesma enquanto você marca as peças do conjunto.'),
'formao-anatomia-e-tipos':('Para que serve o formão na marcenaria?', 'O formão retira pequenas porções de madeira para abrir ou ajustar encaixes, aparar espigas e limpar cantos. A largura e o perfil da lâmina determinam os espaços que a ferramenta consegue alcançar.'),
'lixas-graos-e-sequencia':('Quando passar para uma lixa mais fina?', 'Observe a superfície com luz lateral. Quando os riscos da etapa anterior tiverem desaparecido e o padrão estiver uniforme, passe ao próximo grão. Um risco profundo que ficou para trás dá mais trabalho com uma lixa fina.'),
'gabaritos-de-afiacao':('O que o gabarito de afiação mantém constante?', 'O gabarito mantém a lâmina inclinada em relação à pedra. Para repetir o ajuste, é preciso reproduzir a distância entre a borda do gabarito e o fio da lâmina, conhecida como saliência.'),
'do-que-e-feita-uma-lixa':('Quais são as partes de uma lixa?', 'Uma lixa combina um suporte, uma camada que fixa os grãos e um material abrasivo. O suporte dá flexibilidade à folha. São as arestas dos grãos que removem material da superfície.'),
'plainas-de-metal-guia':('Como funciona uma plaina manual?', 'A sola se apoia na madeira enquanto o fio do ferro se projeta ligeiramente pela boca. Ao avançar, a plaina retira uma apara. A projeção do ferro influencia a espessura dessa apara.'),
'como-montar-sua-oficina':('Como planejar uma oficina pequena?', 'Desenhe o percurso da madeira, desde a entrada até a bancada e a montagem. Reserve espaço para a peça mais longa que pretende trabalhar. Depois, confira a circulação e os pontos de luz, energia e coleta de pó.'),
'construcao-pequena-mesa':('O que liga as pernas de uma mesa lateral?', 'Neste projeto, quatro aventais unem as pernas logo abaixo do tampo. Cada extremidade do avental tem uma espiga que entra no furo da perna. Ao calcular a peça, inclua o comprimento das duas espigas.'),
'plaina-n4-e-plaina-164-bisel-para-baixo-ou-para-cima':('O que distingue a nº 164 da nº 4?', 'Na nº 164, o bisel fica voltado para cima e participa do ângulo de corte. Na nº 4 de bancada, fica voltado para baixo e a inclinação do apoio do ferro define o ângulo de corte usual.'),
}
RESPOSTAS.update({"martelo-de-marcenaria-com-lastro-interno":["Para que serve o lastro fixo no martelo de marcenaria?","O lastro aumenta a massa da cabeça sem aumentar suas dimensões. Neste projeto, dois discos de aço de 30 mm de diâmetro por 18 mm de espessura somam cerca de 200 g. Como ficam fixos, não funcionam como um sistema antirrebote."],"tirar-marcas-da-serra-de-fita-na-furadeira-vertical":["Por que o esforço lateral merece atenção na furadeira vertical?","Ao lixar uma curva, o esforço atua de lado no eixo da furadeira. Essa diferença em relação à furação é o ponto crítico ao avaliar o uso de um tambor ou disco."],"desempenadeira-afiar-e-reinstalar-as-facas":["O que conferir depois de afiar as facas da desempenadeira?","A afiação deve preservar a linha reta do fio. Na montagem, a altura das facas em relação à mesa de saída também influencia o resultado do corte."],"thinner-aguarras-querosene-origens-e-quimica":["Qual a diferença entre thinner, aguarrás e querosene?","A composição de cada líquido influencia o que ele consegue dissolver e a velocidade de evaporação. O nome thinner pode designar misturas diferentes."],"cinco-erros-mais-comuns-ao-usar-a-serra-de-fita":["Por que a serra de fita desvia do risco?","A escolha da lâmina, a tensão, o alinhamento, as guias e o esquadro da mesa influenciam o corte. Um mesmo sintoma pode ter mais de uma causa."],"plainas-antigas-identificar-escolher-e-restaurar":["O que observar numa plaina Stanley usada?","Comece pela condição da sola, do corpo e das peças de regulagem. A ferrugem superficial e a falta de componentes têm pesos diferentes na restauração."],"plaina-n4-e-plaina-164-bisel-para-baixo-ou-para-cima":["Qual a diferença entre as plainas nº 164 e nº 4?","Na nº 164, o bisel fica voltado para cima e participa do ângulo de corte. Na nº 4 de bancada, fica voltado para baixo e a inclinação do apoio do ferro define o ângulo de corte usual."],"como-lixar-acabamento-quatro-escolas":["Até que grão vale a pena lixar a madeira?","Para verniz, laca ou goma-laca, este guia sugere parar entre os grãos 180 e 240 na madeira crua. Confira a orientação do fabricante e teste o acabamento num retalho da mesma madeira."],"sites-de-marcenaria-pelo-mundo":["Em quais idiomas há sites de marcenaria neste roteiro?","A seleção reúne sites, revistas e canais em português, inglês, francês e espanhol. As notas indicam o que vale a pena estudar em cada fonte."],"manual-serra-de-fita-harvey-hw616":["O que inclui o manual das serras de fita Harvey HW614 e HW616?","O guia organiza as especificações dos modelos HW614 e HW616, identifica as partes da serra de fita e reúne os problemas descritos no manual em uma tabela."],"serra-de-fita-harvey-hw616-manutencao":["O que foi revisado na serra de fita Harvey HW616 após 15 anos?","Depois de 15 anos de uso, a revisão abrange a borracha dos volantes, a coplanaridade, a tensão da lâmina e as guias. O artigo inclui um calendário de cuidados."],"lixadeira-de-fuso-oscilante-caseira":["O que faz o fuso da lixadeira oscilar?","Um came, um conjunto de biela e manivela ou um jugo escocês podem produzir a oscilação. Os diagramas comparam o movimento dos três mecanismos."],"escolas-de-marcenaria-pelo-mundo":["Quais países aparecem no roteiro de escolas de marcenaria?","O roteiro reúne escolas do Brasil, Estados Unidos, Canadá, Reino Unido, França, Espanha, Suécia, Japão e Austrália, com leituras por país."]})

TITULOS={
'do-sarrafo-ao-bastao-berco-em-v':'Como arredondar um sarrafo sem torno com um berço em V',
'bloco-em-v':'Como fazer um bloco em V de madeira para a bancada',
'plaina-n4-e-plaina-164-bisel-para-baixo-ou-para-cima':'Plainas nº 4, 164 e 604: bisel para cima ou para baixo?',
'como-montar-sua-oficina':'Como montar uma oficina de marcenaria pequena em Petrópolis',
'curso-cadeiras-adrian-ferrazzutti-fernando-belchior':'Curso de cadeiras com Fernando Belchior e Adrian Ferrazzutti',
'ishitani-furniture-canal-e-cama-kigumi':'Ishitani Furniture: a cama Kigumi e os encaixes japoneses',
'metodo-morito-ebine-lixamento-a-oleo':'Lixamento a óleo na madeira pelo método de Morito Ebine',
'como-lixar-acabamento-quatro-escolas':'Como lixar madeira para acabamento: quatro métodos',
'glossario-portugues-ingles':'Glossário de marcenaria em português e inglês',
'secar-e-armazenar-madeira':'Como secar e armazenar madeira em clima úmido',
}
ALT={'bloco-em-v-capa.webp':'Bloco de madeira com canal em V ao lado de um bastão na bancada','plaina-bancada-oficina.webp':'Plaina de metal na bancada da oficina','cunhas-espiga-passante.webp':'Detalhe das cunhas que travam a espiga passante na madeira','plaina-stanley-morito.webp':'Plaina Stanley de metal sobre a bancada de marcenaria','solventes-uso-capa.webp':'Ilustração de pincel e recipientes de acabamento','solventes-capa.webp':'Ilustração de frascos de produtos para acabamento de madeira'}
def metadados(pag,titulo,desc=None):
    if titulo:
        pag=re.sub('<title>.*?</title>',lambda m:'<title>'+E(titulo)+'</title>',pag,1)
        pag=re.sub('(<meta property="og:title" content=")[^"]*',lambda m:m[1]+E(titulo),pag)
    if desc:
        pag=re.sub('(<meta (?:name="description"|property="og:description") content=")[^"]*',lambda m:m[1]+E(desc),pag)
    return pag

def ajustar(p,s,base):
    perfil=base+SOBRE
    pessoa={'@type':'Person','@id':perfil+'#autor','name':AUTOR,'url':perfil}
    if p=='index.html':
        s=s.replace('Serras &amp; Formas: artigos e técnicas de marcenaria em português','Serras &amp; Formas, biblioteca brasileira de marcenaria em português')
    if p==GUIA:
        desenho=(F/'referencia.svg').read_text(encoding='utf8')
        figura='<figure class="diagrama">'+desenho+'<figcaption><strong>A borda que importa.</strong> Os retalhos têm larguras diferentes. Com as bordas de baixo alinhadas, os dois riscos devem se encontrar. <span class="credito">Desenho de Serras &amp; Formas.</span></figcaption></figure>'
        s=s.replace('</section><section id="passo-2">',figura+'</section><section id="passo-2">',1)
    if p=='artigo-como-lixar-acabamento-quatro-escolas.html':
        nova='<figure class="foto"><img src="media/lixas-1440.webp" width="1440" height="960" srcset="media/lixas-480.webp 480w, media/lixas-960.webp 960w, media/lixas-1440.webp 1440w" sizes="(max-width:800px) 90vw, 740px" loading="lazy" decoding="async" alt="Taco de madeira e três folhas de lixa com texturas diferentes"><figcaption><span class="fig-n">FIG. 04 —</span> <strong>Do grosso ao fino.</strong> O taco distribui a pressão sobre a superfície plana. Para comparar os grãos, confira a numeração no verso da folha. <span class="credito">Ilustração gerada por IA para Serras &amp; Formas, sem escala.</span></figcaption></figure>'
        s=re.sub(r'<figure class="foto"[^>]*><img [^>]*Orbital_Sander_-_unbranded.jpg.*?</figure>',lambda m:nova,s,flags=re.S)
        s=s.replace('https://upload.wikimedia.org/wikipedia/commons/8/8f/Orbital_Sander_-_unbranded.jpg',base+'media/lixas-1440.webp')
    if p=='index.html':
        s=re.sub('<img src="media/martelo-madeira-capa.webp"[^>]*>', '<img src="media/estudo-martelo-960.webp" srcset="media/estudo-martelo-480.webp 480w, media/estudo-martelo-960.webp 960w" sizes="(max-width:740px) 90vw, 390px" width="960" height="640" loading="lazy" decoding="async" alt="Cabeça, cabo e cunhas de um martelo de madeira, ilustração gerada por IA">',s)
        s=s.replace('Créditos das imagens desta página:', 'Créditos das imagens desta página: martelo desmontado, ilustração gerada por IA para Serras &amp; Formas. ')
    if p.startswith('artigo-'):
        slug=p[7:-5]
        s=metadados(s,TITULOS.get(slug))
        s=s.replace('<p class="meta"><span>',f'<p class="meta"><a rel="author" href="{SOBRE}">{AUTOR}</a><span>',1)
        if slug in RESPOSTAS:
            q,r=RESPOSTAS[slug]
            s=s.replace('<div class="corpo">',f'<div class="corpo"><aside class="sf-resposta"><h2>{E(q)}</h2><p>{E(r)}</p></aside>',1)
        if slug=='thinner-aguarras-querosene-origens-e-quimica':
            f=foto('resina-de-pinheiro','Resina de cor âmbar sobre um toco de pinheiro','A resina do pinheiro é a matéria-prima da terebintina. A aguarrás mineral tem outra origem, o petróleo.','https://commons.wikimedia.org/wiki/File:Resin_on_pine.jpg','RealGatba',960,1707)
            s=s.replace('<h2 id="os-quatro-frascos',f+'<h2 id="os-quatro-frascos',1)
        if slug=='solventes-thinner-aguarras-querosene':
            f=foto('pinceis-com-tinta','Pincéis de duas larguras com tinta azul e vermelha nas cerdas','A cor da tinta não indica qual produto usar na limpeza. Consulte a indicação do fabricante no rótulo.','https://commons.wikimedia.org/wiki/File:Big_and_small_paintbrush_(Unsplash).jpg','William Felker',960,960)
            s=s.replace('<h2 id="seguranca-indispensavel',f+'<h2 id="seguranca-indispensavel',1)
        def cap(m):
            tag=m[0];path=re.search(r' src="([^"]+)"',tag)[1].split('/')[-1]
            return re.sub(r'alt="[^"]*"',lambda a:'alt="'+ALT[path]+'"',tag) if path in ALT else tag
        s=re.sub('<figure class="capa"><img [^>]+>',cap,s)
        if slug in ('thinner-aguarras-querosene-origens-e-quimica','solventes-thinner-aguarras-querosene'):
            n=[-1]
            def numero(m):
                n[0]+=1
                if not n[0]:return m[0]
                return m[1]+f'<span class="fig-n">FIG. {n[0]:02} —</span> '
            s=re.sub(r'(<figcaption[^>]*>)(?:<span class="fig-n">FIG. \d+ —</span> )?',numero,s)
        if 'plaina' in slug:
            s=s.replace('<aside class="leia-tambem"', '<p class="sf-rota">'+link(PLAINAS,'Guia de plainas manuais →')+'</p><aside class="leia-tambem"',1)
    if p=='index.html':
        s=metadados(s,'Serras & Formas | Marcenaria em português','Biblioteca brasileira de marcenaria em português. Aprenda sobre ferramentas, madeiras e encaixes com projetos ilustrados e relatos de uma oficina em Petrópolis, RJ.')
        s=s.replace('Sou um entusiasta com uma pequena oficina na serra de Petrópolis, não um profissional, e anoto com rigor o que aprendo para que a sua próxima peça saia melhor.', 'Comecei na marcenaria em janeiro de 2020. Ainda sou aprendiz e escrevo sobre o que descubro na minha pequena oficina em Petrópolis, no estado do Rio de Janeiro. '+link(SOBRE,'Conheça minha trajetória →'))
        s=s.replace('Quatro leituras para construir uma base sólida na marcenaria.', 'Primeiros passos na bancada? '+link(GUIA,'Veja o roteiro de marcenaria para iniciantes →'))
    if p=='biblioteca.html':
        s=metadados(s,'Biblioteca de marcenaria em português | Serras & Formas')
        s=s.replace('<div class="filtro"', '<nav class="sf-rota" aria-label="Roteiros">'+link(GUIA,'Marcenaria para iniciantes')+' · '+link(PLAINAS,'Guia de plainas manuais')+' · '+link('escolas.html#rj','Cursos no Rio de Janeiro')+'</nav><div class="filtro"',1)
    if p=='secao-ferramentas.html':
        s=s.replace('<p class="contagem">','<p class="sf-rota">'+link(PLAINAS,'Como escolher, regular e usar uma plaina →')+'</p><p class="contagem">',1)
    if p=='escolas.html':
        s=s.replace('<h2>Rio de Janeiro</h2>','<h2>Onde aprender marcenaria no Rio de Janeiro?</h2><p>Na capital, compare as propostas da Craftwerk, do Polo Maker e do Studio Carvas. Na Região Serrana, veja as oficinas de O Ebanista em Nova Friburgo. Consulte cada escola para confirmar turmas, pré-requisitos e materiais. Para estudar em casa, veja o '+link(GUIA,'roteiro de marcenaria para iniciantes')+'.</p>')
    if p=='galeria.html':s=metadados(s,'Oficina de marcenaria em Petrópolis, RJ | Galeria do Serras & Formas')
    s=s.replace('<nav aria-label="Rodapé">','<nav aria-label="Rodapé"><a href="sobre.html">Sobre</a>',1)
    s=s.replace('href="style.css"','href="style.css?v=sf83"').replace('src="site.js"','src="site.js?v=sf83"')
    if p.startswith('artigo-'):
        def referencias(m):
            fontes=[]
            for src in re.findall(r'<img [^>]*?src="([^"]+)"',m[0]):
                reg=colecao(src)
                if not reg:continue
                lic=reg['license']
                label=reg['credit'].split(', via Wikimedia')[0]
                if len(label)>110 or '—' in label:
                    label=label.split('Gravura:')[-1].split('Ilustração:')[-1].split('Desenho:')[-1].strip()
                if len(label)>110: label=key(src).replace('_',' ')+' · '+lic
                ref=link(reg['source'],label)
                if lic.startswith('CC BY'):
                    tipo='by-sa' if 'BY-SA' in lic else 'by'
                    ref+=' ('+link('https://creativecommons.org/licenses/'+tipo+'/'+lic.split()[-1]+'/','licença')+')'
                if ref not in fontes:fontes.append(ref)
            if not fontes:return m[0]
            return m[0][:-8]+'<details class="sf-creditos"><summary>Créditos das miniaturas do Wikimedia Commons</summary><p>Versões em WebP, redimensionadas para a tela.</p><ul>'+''.join('<li>'+a+'</li>' for a in fontes)+'</ul></details></aside>'
        s=re.sub(r'<aside class="leia-tambem".*?</aside>',referencias,s,flags=re.S)
    if p in ('biblioteca.html','escolas.html','referencias.html','galeria.html','contato.html','fabricantes.html') or p.startswith('secao-'):
        titulo=html.unescape(re.search(r'<title>(.*?)</title>',s)[1])
        desc=html.unescape(re.search(r'<meta name="description" content="([^"]*)',s)[1])
        tipo='ContactPage' if p=='contato.html' else 'ImageGallery' if p=='galeria.html' else 'CollectionPage'
        card={'@context':'https://schema.org','@type':tipo,'name':titulo,'url':base+p,'description':desc,'inLanguage':'pt-BR','isPartOf':{'@id':base+'#site'}}
        artigos=list(dict.fromkeys(re.findall(r'href="(artigo-[^"]+?\.html)"',s)))
        if artigos:
            card['mainEntity']={'@type':'ItemList','numberOfItems':len(artigos),'itemListElement':[{'@type':'ListItem','position':i,'url':base+href} for i,href in enumerate(artigos,1)]}
        s=s.replace('</head>',script(card)+'\n</head>')
    s=re.sub(r'<img\b[^>]*>',imagem,s)
    def local(u):
        item=colecao(u)
        return base+item['file'][0] if item else u
    s=re.sub(r'(<meta property="og:image" content=")([^"]+)',lambda m:m[1]+local(m[2]),s)
    def dados(m):
        v=json.loads(m[1])
        if v.get('@type')=='Article':
            v['author']=pessoa
            v['dateModified']=max(DATA,v.get('dateModified') or '')
            v['image']=list(dict.fromkeys(local(x) for x in v['image']))
            for novo in re.findall(r'<img [^>]*?src="(media/acervo/(?:resina-de-pinheiro|pinceis-com-tinta)\.webp)"',s):
                if base+novo not in v['image']:v['image'].append(base+novo)
            v['mainEntityOfPage']=base+p
            v['isPartOf']={'@id':base+'#site'}
            v['description']=html.unescape(re.search('<meta name="description" content="([^"]*)',s)[1])
        if v.get('@type')=='WebSite':
            v.update({'@id':base+'#site','creator':pessoa})
        return script(v)
    s=re.sub(r'<script type="application/ld\+json">(.*?)</script>',dados,s,flags=re.S)
    return s

def script(d):
    return '<script type="application/ld+json">'+json.dumps(d,ensure_ascii=False).replace('</','<\\/')+'</script>'

def aplicar(root,dom):
    base=dom.rstrip('/')+'/'
    root=Path(root)
    mapa=root/'sitemap.xml'
    xml=mapa.read_text(encoding='utf8')
    nomes=['index.html' if url==base else url[len(base):] for url in re.findall('<loc>(.*?)</loc>',xml) if url.startswith(base)]
    pag={p:(root/p).read_text(encoding='utf8') for p in nomes}
    for p,(title,desc,body,tipo,img) in novas(pag).items():
        s=pag['index.html'].replace('class="pg-inicio"','class="pg-lista"').replace('aria-current="page"','')
        s=re.sub('<main id="app">.*?</main>',lambda m:'<main id="app">'+body+'</main>',s,flags=re.S)
        s=metadados(s,title+' | Serras & Formas',desc)
        s=s.replace('href="'+base+'"','href="'+base+p+'"').replace('property="og:url" content="'+base+'"','property="og:url" content="'+base+p+'"')
        s=re.sub('(<meta property="og:image" content=")[^"]*',lambda m:m[1]+base+img,s)
        data={'@context':'https://schema.org','@type':tipo,'url':base+p,'name':title,'description':desc,'inLanguage':'pt-BR','isPartOf':{'@id':base+'#site'}}
        if p==SOBRE:
            data['mainEntity']={'@type':'Person','@id':base+SOBRE+'#autor','name':AUTOR,'url':base+SOBRE,'description':'Aprendiz de marcenaria desde janeiro de 2020 e autor do Serras & Formas, em Petrópolis, RJ.'}
        else:
            data['author']={'@type':'Person','@id':base+SOBRE+'#autor','name':AUTOR,'url':base+SOBRE}
            ls=list(dict.fromkeys(re.findall('href="(artigo-[^"]+?.html)"',body)))
            data['mainEntity']={'@type':'ItemList','itemListElement':[{'@type':'ListItem','position':i,'url':base+url} for i,url in enumerate(ls,1)]}
        s=re.sub(r'<script type="application/ld\+json">.*?</script>',lambda m:script(data),s,flags=re.S)
        pag[p]=s
        xml=xml.replace('</urlset>',f'  <url><loc>{base}{p}</loc><lastmod>{DATA}</lastmod></url>\n</urlset>')
    for p,s in pag.items():
        (root/p).write_text(ajustar(p,s,base),encoding='utf8')
    xml=re.sub(r'(<url><loc>[^<]*</loc>)(?:<lastmod>(.*?)</lastmod>)?</url>',lambda m:m[1]+'<lastmod>'+max(DATA,m[2] or '')+'</lastmod></url>',xml)
    mapa.write_text(xml,encoding='utf8')
    with (root/'style.css').open('a',encoding='utf8') as css:css.write((F/'leitura.css').read_text(encoding='utf8'))
