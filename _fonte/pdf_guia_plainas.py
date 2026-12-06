from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table,
                                TableStyle, KeepTogether, PageBreak, ListFlowable, ListItem, CondPageBreak)
import sys

SAIDA = sys.argv[1]
MARROM = colors.HexColor("#7a5230")
CREME = colors.HexColor("#f4ecdc")
LINHA = colors.HexColor("#d9cbb0")
TINTA = colors.HexColor("#2b2b26")
CINZA = colors.HexColor("#5b5b52")

st = {
 "titulo": ParagraphStyle("t", fontName="Helvetica-Bold", fontSize=24, leading=29, textColor=MARROM, alignment=1),
 "sub": ParagraphStyle("s", fontName="Helvetica", fontSize=11.5, leading=15, textColor=MARROM, alignment=1),
 "marca": ParagraphStyle("m", fontName="Helvetica", fontSize=9, leading=12, textColor=CINZA, alignment=1),
 "h1": ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=15, leading=19, textColor=MARROM, spaceBefore=12, spaceAfter=6, keepWithNext=1),
 "h2": ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=11.5, leading=15, textColor=MARROM, spaceBefore=9, spaceAfter=4, keepWithNext=1),
 "p": ParagraphStyle("p", fontName="Helvetica", fontSize=10, leading=13.6, textColor=TINTA, spaceAfter=6),
 "li": ParagraphStyle("li", fontName="Helvetica", fontSize=10, leading=13.6, textColor=TINTA),
 "nota": ParagraphStyle("n", fontName="Helvetica", fontSize=9, leading=12.5, textColor=CINZA),
 "cel": ParagraphStyle("c", fontName="Helvetica", fontSize=9, leading=11.5, textColor=TINTA),
 "cab": ParagraphStyle("cb", fontName="Helvetica-Bold", fontSize=9, leading=11.5, textColor=colors.white),
 "miudo": ParagraphStyle("mi", fontName="Helvetica", fontSize=8, leading=10.5, textColor=CINZA, spaceAfter=6),
}

H = []
def h1(t): H.append(CondPageBreak(40 * mm)); H.append(Paragraph(t, st["h1"]))
def h2(t): H.append(CondPageBreak(30 * mm)); H.append(Paragraph(t, st["h2"]))
def p(t): H.append(Paragraph(t, st["p"]))
def miudo(t): H.append(Paragraph(t, st["miudo"]))
def lista(itens, numerada=False):
    H.append(ListFlowable([ListItem(Paragraph(i, st["li"]), leftIndent=14, value=(n + 1) if numerada else None) for n, i in enumerate(itens)],
                          bulletType="1" if numerada else "bullet", start="1" if numerada else "•", leftIndent=14,
                          bulletFontName="Helvetica", bulletFontSize=9 if not numerada else 10, spaceAfter=6))
    H.append(Spacer(1, 4))
def nota(t):
    tb = Table([[Paragraph(t, st["nota"])]], colWidths=[170 * mm])
    tb.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), CREME), ("LEFTPADDING", (0, 0), (-1, -1), 8),
                            ("RIGHTPADDING", (0, 0), (-1, -1), 8), ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    H.append(tb); H.append(Spacer(1, 8))
def tabela(cab, linhas, larguras):
    dados = [[Paragraph(c, st["cab"]) for c in cab]] + [[Paragraph(str(c), st["cel"]) for c in l] for l in linhas]
    tb = Table(dados, colWidths=[w * mm for w in larguras], repeatRows=1)
    estilo = [("BACKGROUND", (0, 0), (-1, 0), MARROM), ("GRID", (0, 0), (-1, -1), 0.4, LINHA),
              ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]
    for i in range(1, len(dados)):
        if i % 2 == 0: estilo.append(("BACKGROUND", (0, i), (-1, i), colors.HexColor("#faf6ee")))
    tb.setStyle(TableStyle(estilo)); H.append(tb); H.append(Spacer(1, 8))

# ---------------- conteúdo ----------------
H.append(Spacer(1, 52 * mm))
H.append(Paragraph("Plainas de metal para madeira", st["titulo"]))
H.append(Spacer(1, 3))
H.append(Paragraph("Princípio, tamanhos, regulagem, afiação, manutenção e problemas", st["sub"]))
H.append(Spacer(1, 4))
H.append(Paragraph("Serras &amp; Formas · serraseformas.com.br · versão revista em dezembro de 2026", st["marca"]))
H.append(Spacer(1, 14 * mm))
p("Guia para plainas de padrão ocidental (Stanley/Bailey e equivalentes: Lie-Nielsen, Veritas e outras).")
nota("<b>Como ler este guia.</b> As medidas seguem a numeração Stanley/Bailey e são aproximadas; confira a ficha do fabricante "
     "antes de comprar. A tabela de distância do contra-ferro segue o <i>Planecraft</i> (Hampton &amp; Clifford), citado por fontes "
     "secundárias. Os valores de boca e de saliência do ferro são prática geral.")
H.append(Spacer(1, 6))
h1("Conteúdo")
lista(["1. Princípio de funcionamento", "2. História: de Roma a Stanley e Bailey", "3. A plaina Bailey", "4. A plaina Bedrock",
       "5. Outras plainas Stanley", "6. Tamanhos e usos", "7. Regulagem do contra-ferro, da boca e do ferro",
       "8. Planificação da sola e afiação", "9. Manutenção", "10. Problemas comuns", "11. Fontes para estudar"])
H.append(PageBreak())

h1("1. Princípio de funcionamento")
p("A plaina é uma cunha controlada: o ferro corta uma apara fina e a sola, que desliza sobre a superfície, limita a profundidade do corte.")
lista(["<b>Ferro:</b> a lâmina de corte. Fica com o bisel para baixo, assentada no frog, num ângulo de 45° nas Stanley/Bailey.",
       "<b>Contra-ferro</b> (<i>cap iron</i>): peça presa sobre o ferro. Dobra e quebra a apara logo após o corte, o que evita que a fibra seja arrancada à frente da lâmina (<i>tearout</i>).",
       "<b>Boca:</b> abertura da sola à frente do ferro. Segura a fibra para baixo, perto do corte.",
       "<b>Sola:</b> a superfície que desliza. Quanto mais longa, mais ela ignora ondulações e deixa a peça plana.",
       "<b>Frog:</b> a base inclinada em que o ferro se apoia. Movê-lo muda a abertura da boca.",
       "<b>Regulagens:</b> a roda de profundidade regula a saliência do ferro; a alavanca lateral centraliza o fio."])

h1("2. História: de Roma a Stanley e Bailey")
nota("<b>Sobre os nomes.</b> \"Stanley\" não é uma pessoa só: é o nome de uma empresa de New Britain, Connecticut. Frederick Stanley "
     "fundou a Stanley Works em 1843 (ferragens), e seu primo Henry Stanley criou a Stanley Rule &amp; Level em 1857 (réguas e níveis). "
     "Leonard Bailey, de Boston, foi o inventor que desenhou as plainas de ferro fundido. Justus Traut, inventor contratado da Stanley, "
     "as aperfeiçoou depois. A \"plaina Stanley\" é a soma dessas pessoas.")
h2("2.1 Antes de Stanley: plainas de metal já existiam?")
p("Sim, e desde a Roma antiga, mas eram outra coisa.")
lista(["<b>Roma.</b> As plainas mais antigas conhecidas vêm de Pompeia (79 d.C.). Tinham corpo de madeira revestido por uma chapa de ferro dobrada em forma de caixa rasa, com reforços de ferro na boca. O ferro de corte era preso por uma cunha de madeira batida contra uma barra transversal.",
       "<b>Outros achados.</b> A maioria das plainas romanas era de madeira, com ou sem sola de ferro, como a encontrada no forte de Saalburg, na Alemanha. A plaina de Goodmanham (Inglaterra) tem corpo de marfim rebitado a uma sola de ferro.",
       "<b>O que faltava.</b> Nenhuma dessas plainas tinha regulagem fina. Para ajustar o corte, batia-se na cunha ou no próprio ferro com um martelo. Isso continuou por séculos na Europa."])
h2("2.2 De madeira para metal: o caminho até Bailey")
p("A plaina de madeira, com cunha, dominou até o século XIX. As grandes mudanças vieram quando a fundição passou a produzir peças de ferro precisas e baratas:")
lista(["O bronze já era usado em plainas pequenas (de nariz de touro e de ombro), em busca de mais exatidão na sola e na boca; o ferro fundido logo o seguiu.",
       "Houve patentes de plainas com sola de ferro fundido e de modelos com o ferro preso por um grampo de parafuso, no lugar da cunha.",
       "Nos Estados Unidos surgiram as <i>transitional planes</i>: corpo de madeira com mecanismo metálico de regulagem (na Stanley, por exemplo, as nº 26 e nº 127).",
       "Na Inglaterra, as <i>infill planes</i> (como as de Norris e de Spiers) levaram a plaina de metal ao extremo da qualidade, a um preço alto."])
h2("2.3 Leonard Bailey: a regulagem mecânica")
p("Leonard Bailey, ferramenteiro de Boston, patenteou sua primeira plaina em 1855. Em meados dos anos 1860 já produzia plainas de corpo de "
  "ferro fundido, e a patente de 1867, chamada simplesmente de \"Bench Plane\", mostra o desenho de plaina que conhecemos hoje. Seu grande "
  "avanço foi a regulagem da profundidade do ferro por uma roda: em vez de bater com o martelo, o marceneiro passou a girar a roda. "
  "A alavanca de ajuste lateral viria depois, por volta de 1885.")
h2("2.4 Stanley compra Bailey (1869) e cria o catálogo")
p("Em 1869, a Stanley Rule &amp; Level comprou as patentes de Bailey e a fábrica dele em Boston (Bailey, Chaney &amp; Co.). Bailey passou a "
  "receber royalties e a trabalhar para a Stanley, supervisionando a produção em New Britain até 1875. O primeiro catálogo, de janeiro de "
  "1870, oferecia plainas de ferro fundido numeradas de 1 a 12 e plainas com sola de madeira numeradas de 21 a 37. A linha foi anunciada em "
  "catálogo e distribuída por revendedores a marceneiros de todo o país.")
h2("2.5 De onde veio a numeração e o que ela padronizou")
p("As fontes não dizem ao certo quem criou os números. Há quem defenda que Bailey desenhou uma linha completa de oito tamanhos, do menor ao "
  "maior, e que a Stanley a organizou no catálogo. A lógica, essa, é clara: o número cresce com o comprimento, e a largura do ferro cresce junto.")
tabela(["Nº", "Comprimento", "Ferro", "Nome tradicional"],
       [["1", "5½\" (14 cm)", "1¼\"", "Alisadora minúscula"], ["2", "7\" (18 cm)", "1-5/8\"", "Alisadora pequena"],
        ["3", "8\" (20 cm)", "1¾\"", "Alisadora"], ["4", "9\" (23 cm)", "2\"", "Alisadora (<i>smoother</i>)"],
        ["4½", "10\" (25 cm)", "2-3/8\"", "Alisadora larga"], ["5", "14\" (36 cm)", "2\"", "<i>Jack</i>"],
        ["5½", "15\" (38 cm)", "2¼\"", "<i>Jack</i> larga"], ["6", "18\" (46 cm)", "2-3/8\"", "<i>Fore</i>"],
        ["7", "22\" (56 cm)", "2-3/8\"", "<i>Jointer</i>"], ["8", "24\" (61 cm)", "2-5/8\"", "<i>Jointer</i> maior"]],
       [16, 40, 30, 84])
lista(["<b>Nomes herdados.</b> <i>Smoother</i>, <i>jack</i>, <i>fore</i> e <i>jointer</i> já designavam as plainas de madeira, por tamanho e função. Os números 1 a 8 cobrem essa escada de comprimentos em ferro fundido.",
       "<b>Os \"meios\".</b> A 4½ e a 5½ são uma polegada mais longas que a nº 4 e a nº 5 e têm o ferro mais largo (2-3/8\" e 2¼\", em vez de 2\").",
       "<b>Depois do 8.</b> A numeração deixa de seguir o tamanho: a nº 9 é uma plaina de bloco (<i>block plane</i>), e as faixas seguintes são de rebaixadoras, combinadas e outras especializadas.",
       "<b>Padrão da indústria.</b> Os concorrentes (como a Millers Falls) copiaram o sistema, e hoje Lie-Nielsen, Veritas e outras marcas ainda vendem \"nº 4\", \"nº 5½\", \"nº 7\" na mesma lógica."])
h2("2.6 Justus Traut: o inventor por trás da Stanley")
p("Traut foi um dos inventores contratados da Stanley, lembrado pelo museu industrial de New Britain como \"o rei das patentes\". Muitas das "
  "patentes dele eram refinamentos das plainas de Bailey. Em 1875, ele patenteou a plaina de bloco nº 110, de baixo custo; Bailey alegou que "
  "ela cortava seus royalties e rompeu o contrato. Bailey montou então a linha concorrente Victor, e em 1880 a Stanley passou a ser a agente "
  "exclusiva dessas plainas. A linha Bedrock, patenteada em 1895 e associada a Traut, chegou aos catálogos em 1898, com um modo melhor de "
  "prender o frog, que assenta numa base usinada (veja o capítulo 4).")
h2("2.7 Por que tantos números? Uma interpretação")
p("Não há resposta oficial. O que as fontes permitem concluir:")
lista(["<b>Cobrir tudo.</b> A Stanley queria uma plaina de metal para cada tarefa que a plaina de madeira fazia, de alisar peças pequenas a nivelar tábuas de 2 metros.",
       "<b>Fabricar em série.</b> Com peças de ferro fundido usinadas, cada tamanho era o mesmo desenho em outra escala, e o número simplificava catálogo, pedido e reposição.",
       "<b>Vender para cada ofício.</b> Piano, órgão, marcenaria, carpintaria: o catálogo mostrava um tamanho, e depois um tipo, para cada necessidade.",
       "<b>Competir.</b> Com patentes em disputa, ter linhas completas e mais baratas fechava espaço para os rivais. A plaina nº 110 é o exemplo.",
       "<b>Durar.</b> Entre cerca de 1890 e 1960, a Stanley produziu plainas Bailey em enorme quantidade, e a numeração virou o idioma comum dos marceneiros de língua inglesa."])
h2("Linha do tempo")
tabela(["Data", "Fato"],
       [["79 d.C.", "Plainas de Pompeia: madeira com sola de ferro"], ["Séc. I a III", "Plainas romanas na Alemanha, como a de Saalburg"],
        ["1843", "Frederick Stanley funda a empresa em New Britain, Connecticut"], ["1855", "Primeira patente de plaina de Bailey, em Boston"],
        ["1857", "Henry Stanley cria a Stanley Rule &amp; Level"], ["Anos 1860", "Bailey produz plainas de corpo de ferro fundido"],
        ["1867", "Patente \"Bench Plane\" de Bailey"], ["1869", "A Stanley compra as patentes e a fábrica de Bailey, em Boston"],
        ["Jan. 1870", "Primeiro catálogo: ferro fundido nº 1 a 12; sola de madeira nº 21 a 37"],
        ["1875", "Traut patenteia a nº 110; Bailey rompe o contrato e cria a linha Victor"],
        ["1880", "A Stanley passa a vender a linha Victor"], ["c. 1885", "Surge a alavanca de ajuste lateral"],
        ["1898", "Linha Bedrock (patente de 1895)"], ["1890 a 1960", "Auge da produção das plainas Bailey da Stanley"]],
       [30, 140])
nota("Datas de fontes secundárias (Lemelson-MIT, Patrick Leach, Fine Woodworking e outras). Para citar num trabalho, confira nos catálogos "
     "Stanley e nos livros indicados no capítulo de fontes.")

h1("3. A plaina Bailey")
nota("<b>Stanley é a empresa; Bailey é a linha.</b> É como fabricante e modelo: a Stanley fez milhões de plainas \"Bailey\" (nº 1 a 8) com o "
     "desenho patenteado por Leonard Bailey. Por isso são chamadas de \"Stanley\", \"Bailey\" ou \"Stanley Bailey\", e os três nomes estão certos.")
h2("3.1 Como é uma Bailey por dentro")
lista(["Corpo de ferro fundido com a sola usinada e a boca fresada.",
       "Frog parafusado na parte de dentro do corpo. Na Bailey ele se apoia em poucos pontos de contato usinados (quatro pequenas áreas, das quais só duas levam parafuso) e para antes da boca: entre o frog e a boca, o ferro atravessa um vão.",
       "Ajuste de profundidade por roda de latão e, desde cerca de 1885, alavanca lateral para centralizar o fio.",
       "Ferro e contra-ferro presos pela cunha (<i>lever cap</i>), com o ferro a 45°.",
       "Punhos de madeira: o da frente (<i>knob</i>) e o de trás (<i>tote</i>)."])
h2("3.2 Por que o frog Bailey é limitado")
lista(["Os parafusos que prendem o frog ficam embaixo do ferro. Para regular a boca é preciso tirar o ferro, soltar o frog, mover e remontar.",
       "O frog Bailey desliza paralelo à sola, o que facilita pequenos desalinhamentos.",
       "O parafuso de ajuste do frog, que facilita o movimento, chegou às Bailey em 1907."])
h2("3.3 Tipos, datação e sola corrugada")
p("A Stanley mudou detalhes das Bailey ao longo de décadas (formato dos punhos, da cunha, do ajustador, marcações na base). Os colecionadores "
  "organizaram isso nos estudos de tipos (<i>type studies</i>), com cerca de vinte tipos para as Bailey. A referência mais usada é o "
  "\"Blood &amp; Gore\", de Patrick Leach (supertool.com).")
p("A letra C depois do número (como em nº 5C) indica sola corrugada, com sulcos que reduzem o atrito e o grude da resina.")
h2("3.4 Concorrentes e clones")
p("Quando as patentes venceram, muitas empresas fizeram plainas no estilo Bailey, como Sargent, Union e Millers Falls. Hoje as marcas boas "
  "(Lie-Nielsen, Veritas e outras) continuam usando a numeração Stanley.")
h2("3.5 Vale a pena uma Bailey antiga?")
lista(["<b>Vantagens:</b> abundante e barata, com peças fáceis de achar; é a base de toda a regulagem descrita neste guia.",
       "<b>Desvantagens:</b> costuma pedir restauração (sola, ferro, frog), e a regulagem do frog é mais trabalhosa que na Bedrock.",
       "<b>Para começar:</b> a nº 4 e a nº 5 são as mais comuns, e muitos marceneiros dizem que as Bailey fazem tudo de que precisam."])

h1("4. A plaina Bedrock")
nota("Bedrock é a linha mais cara da Stanley, criada para melhorar a Bailey. A patente é de 1895, e as Bedrock foram feitas de 1898 a 1943, "
     "quando as restrições de material da guerra encerraram a linha.")
h2("4.1 A diferença está no frog")
p("Na Bailey o frog apoia em poucos pontos. Na Bedrock a base inteira do frog é usinada plana e casa com uma área igualmente usinada no corpo, "
  "que vai até a boca. Esse apoio total é a característica essencial de toda Bedrock, de qualquer época.")
lista(["<b>Parafuso de ajuste do frog:</b> permite avançar ou recuar o frog com precisão, mudando a abertura da boca.",
       "<b>1911, patente de Edmund Schade:</b> os parafusos que prendem o frog passaram a ser apertados por trás, e o frog passou a se mover sem tirar a cunha e o ferro.",
       "<b>Sem folga lateral:</b> o frog Bedrock não tem movimento lateral nem rotação sobre a base, ao contrário da Bailey."])
h2("4.2 Numeração")
p("As Bedrock usam a numeração Stanley mais 600: a nº 4 vira 604, a nº 5 vira 605, e assim até a 608. Nunca existiu uma 601 original. Os "
  "sufixos ½ e C valem como nas Bailey: a 604½ é uma alisadora larga, e a 606C tem sola corrugada. As primeiras Bedrock tinham os lados "
  "arredondados; depois vieram os lados retos, chamados de \"flat-top\". O estudo de tipos das Bedrock é separado do das Bailey.")
h2("4.3 Bailey x Bedrock")
tabela(["Item", "Bailey", "Bedrock"],
       [["Apoio do frog", "Poucos pontos usinados", "Base inteira plana, casada com o corpo"],
        ["Regular a boca", "Tirar o ferro, soltar o frog, mover e remontar", "Parafuso de ajuste; desde 1911, sem tirar a cunha e o ferro"],
        ["Movimento do frog", "Paralelo à sola; pode girar um pouco", "Sem folga lateral"],
        ["Numeração", "1 a 8", "602 a 608 (não existe 601 original)"],
        ["Preço e oferta", "Abundante e barata", "Mais rara; sempre mais cara que a Bailey equivalente"],
        ["Desempenho", "Muito bom depois de bem regulada", "Um pouco mais fácil de regular e com menos vibração, segundo testes de usuários"]],
       [34, 62, 74])
h2("4.4 A Bedrock vale o preço?")
p("Uma comparação informal entre uma Bedrock 604 e uma Bailey nº 4, com a mesma lâmina e sete madeiras, achou a regulagem do frog da Bedrock um "
  "pouco mais fácil e menos vibração do ferro. O autor concluiu que a Bedrock é \"um degrau acima\", mas que a Bailey fez o trabalho de que ele "
  "precisava. Outros lembram que a afiação, a planicidade da sola e a espessura do ferro pesam mais no resultado.")
p("Em resumo: a Bedrock compensa para quem mexe muito na boca (por exemplo, trocando entre desbaste e acabamento na mesma plaina) ou quer o "
  "desenho mais rígido. Para começar, uma Bailey bem restaurada (nº 4, 5 e 7) entrega quase tudo, por bem menos dinheiro. As plainas de "
  "bancada da Lie-Nielsen usam um frog de desenho Bedrock.")

h1("5. Outras plainas Stanley")
p("Além das de bancada (nº 1 a 8), a Stanley numerou centenas de modelos: plainas de bloco, de rebaixo, de ranhura, de fundo, raspadoras e "
  "combinadas. Cada tipo de trabalho ganhou o seu número.")
h2("5.1 Como os números estão organizados")
tabela(["Faixa", "Família"],
       [["1 a 8", "Plainas de bancada (<i>bench planes</i>)"], ["9 a 9¾", "Plainas de bloco (<i>block planes</i>)"],
        ["10 a 10½", "Rebaixadoras grandes de carroceiro (<i>carriage maker's rabbet</i>)"], ["11 e 12", "Raspadoras e plainas para correeiros"],
        ["13 a 20", "Plainas circulares e de bloco"], ["21 a 37", "<i>Transitional planes</i>: sola de madeira com mecanismo metálico"],
        ["39 a 44", "Plainas de encaixe, de desbaste (<i>scrub</i>) e de ranhura"], ["45 a 47", "Combinadas e de encaixe"],
        ["48 a 54", "Macho e fêmea, ranhura e tábua de esquadrejar"], ["55 a 57", "Combinada universal e <i>core box</i> (canais redondos)"],
        ["60 a 65", "Bloco de baixo ângulo e <i>jack</i> de baixo ângulo"], ["66 a 71", "Molduras, raspadoras e plaina de fundo (<i>router</i>)"],
        ["72 a 80", "Chanfro, piso, rebaixo e vedação de portas"], ["80 a 99", "Raspadoras, rebaixo e aparar bordas"],
        ["100 a 140", "Bloco, raspadoras e circulares"]],
       [30, 140])
miudo("As faixas se sobrepõem em alguns pontos, porque a Stanley reutilizou números. Fonte: índices de colecionadores, como o Blood &amp; Gore, de Patrick Leach.")
h2("5.2 Plainas de bloco (block planes)")
p("Plainas pequenas, para uma mão, sem contra-ferro. A diferença entre elas é o ângulo da cama do ferro.")
lista(["<b>Nº 9½:</b> ângulo padrão, cama a 20°. É a mais comum.",
       "<b>Nº 60½:</b> baixo ângulo, cama a 12°. É a mais procurada hoje e a mais indicada para madeira de topo.",
       "<b>Nº 65:</b> baixo ângulo com boca ajustável.",
       "<b>Nº 110:</b> a plaina de bloco barata que Traut patenteou em 1875 (capítulo 2).",
       "Nas plainas de bloco o ferro vai com o bisel para cima, e o ângulo de corte é a soma do ângulo da cama com o do bisel."])
h2("5.3 Rebaixadoras (rabbet planes)")
lista(["<b>Nº 10 e 10½:</b> rebaixadoras grandes de carroceiro, hoje usadas em rebaixos largos.",
       "<b>Nº 78:</b> rebaixadora com guia lateral e profundidade ajustável, a mais comum para rebaixos.",
       "<b>Nº 79:</b> rebaixadora lateral, de 5½\" de comprimento.",
       "<b>Nº 75 e nº 90:</b> de nariz curto (<i>bullnose</i>), para trabalhar até o fim de um rebaixo ou perto de cantos.",
       "<b>Nº 92:</b> plaina de ombro, para acertar ombros de espigas e cantos internos."])
h2("5.4 Plaina de fundo (router plane)")
p("As nº 71 e 71½, também chamadas de tupia manual, nivelam o fundo de rebaixos, canais e entalhes de dobradiça, com um ferro que sai da base. "
  "Costumam ser lembradas, junto com a 78 e a raspadora nº 80, como plainas que merecem estar em toda caixa de ferramentas.")
h2("5.5 Combinadas e de ranhura")
lista(["<b>Nº 45:</b> combinada de 10½\" (11½\" a partir de 1897), com vários ferros, para ranhuras, rebaixos, molduras e outros trabalhos.",
       "<b>Nº 46 e 47:</b> plainas de encaixe e ranhura ajustáveis, de peso e preço diferentes.",
       "<b>Nº 50:</b> combinada leve.",
       "<b>Nº 55:</b> combinada universal, uma das mais complexas, com dezenas de ferros.",
       "<b>Nº 48 e 49:</b> macho e fêmea, para encaixes em lambris.",
       "<b>Nº 56 e 57:</b> <i>core box</i>, para canais de fundo redondo."])
h2("5.6 Raspadoras e outras")
lista(["<b>Nº 80:</b> raspadora de marceneiro (<i>cabinet scraper</i>), com lâmina de aço que raspa a madeira de veio difícil.",
       "<b>Nº 62:</b> <i>jack</i> de baixo ângulo, muito usada na tábua de esquadrejar.",
       "<b>Nº 72:</b> plaina de chanfro.",
       "<b>Nº 26, 27, 127 e outras:</b> as <i>transitional planes</i>, de sola de madeira."])
h2("5.7 Quais valem mais a pena? (opinião de usuários)")
lista(["Entre marceneiros que listam suas plainas de encaixe, as mais citadas são a 45, a 78, a 75, a plaina de fundo 71 e a de bloco de baixo ângulo 60½.",
       "A 45 só compensa completa, com todos os ferros.",
       "Quem faz rebaixos e canais com frequência resolve muita coisa com a combinação 60½ + 71 + 78, que custa pouco na versão antiga."])
nota("Esta seção reúne opiniões de fóruns e de blogs. Preços mudam: confirme antes de comprar.")

h1("6. Tamanhos e usos")
tabela(["Nº", "Comprimento", "Largura do ferro", "Tipo e uso"],
       [["1", "~14 cm", "~32 mm", "Alisadora mínima, trabalhos miúdos"], ["2", "~18 cm", "~41 mm", "Alisadora pequena"],
        ["3", "~20 cm", "~45 mm", "Alisadora leve, peças pequenas e uso prolongado"], ["4", "~23 cm", "~50 mm", "Alisadora padrão, a mais versátil"],
        ["4½", "~25 cm", "~60 mm", "Alisadora larga e pesada, boa em madeira dura"], ["5", "~36 cm", "~50 mm", "<i>Jack</i>: desbaste e uso geral"],
        ["5½", "~38 cm", "~57 mm", "<i>Jack</i> larga e pesada"], ["6", "~46 cm", "~60 mm", "<i>Fore</i>: nivela painéis e tampos"],
        ["7", "~56 cm", "~60 mm", "<i>Jointer</i>: juntas e bordas longas"], ["8", "~61 cm", "~67 mm", "<i>Jointer</i> maior: peças muito longas"]],
       [14, 30, 34, 92])
lista(["<b>Sola longa:</b> não segue as ondulações; deixa superfícies planas e retas (nº 6, 7 e 8).",
       "<b>Sola curta:</b> acompanha a peça e alisa (nº 3 e 4).",
       "<b>Peso:</b> a massa ajuda a empurrar o corte; a 4½ e a 5½ aguentam madeira dura, mas cansam mais.",
       "<b>Conjunto enxuto:</b> nº 4 para alisar, nº 5 ou 5½ para desbastar e nº 6 ou 7 para nivelar e fazer juntas. A nº 3 e a nº 8 só valem depois, se o trabalho pedir."])

h1("7. Regulagem")
h2("Contra-ferro")
p("Distância da borda do contra-ferro até o fio do ferro, segundo a tabela do <i>Planecraft</i> citada por fontes secundárias:")
tabela(["Trabalho", "Distância"],
       [["Desbaste", "1/32\" a 1/16\" (~0,8 a 1,6 mm)"], ["Acabamento", "1/64\" (~0,4 mm)"], ["Madeira dura de veio irregular", "o mais perto possível do fio"]],
       [80, 90])
lista(["A borda do contra-ferro precisa encostar no ferro sem vão. Um vão deixa a apara entrar e travar a plaina.",
       "Muito perto, a plaina fica pesada e entope. Comece por cerca de 1 mm e vá fechando.",
       "O ferro precisa estar bem afiado antes de aproximar o contra-ferro."])
h2("Boca (mexendo no frog)")
lista(["Tire o ferro e o contra-ferro.", "Afrouxe, sem tirar, os dois parafusos do frog.",
       "Gire o parafuso de ajuste do frog: para um lado a boca fecha, para o outro abre.",
       "Aperte os parafusos, remonte o ferro e olhe a sola contra a luz. A boca deve ficar paralela ao fio.",
       "Teste com uma passada. Como a posição do ferro muda com o frog, regule a saliência outra vez."], numerada=True)
tabela(["Tipo", "Abertura aproximada*", "Observação"],
       [["Alisadora (nº 3, 4, 4½)", "menos de 1 mm", "Bem fechada; saliência mínima do ferro"],
        ["<i>Jack</i> (nº 5, 5½)", "~1,5 a 2 mm", "Deixa passar aparas mais grossas"],
        ["<i>Fore</i> e <i>jointer</i> (nº 6, 7, 8)", "~2 a 3 mm", "Aqui pesam mais o comprimento da sola e o fio afiado"]],
       [52, 38, 80])
miudo("* Prática geral; não vem do <i>Planecraft</i>.")
lista(["A boca precisa ser maior que a espessura da apara, senão a apara entope.",
       "Quanto mais fechada, menos o veio é arrancado; se a apara travar, abra um pouco.",
       "Boca fechada só funciona com sola plana e borda da boca limpa.",
       "Mude uma coisa de cada vez: boca fechada e contra-ferro muito perto, juntos, entopem."])
h2("Saliência do ferro")
p("Só o suficiente para sair uma apara contínua: no acabamento, quase transparente; no desbaste, mais grossa. Regule pela apara, não por medida: "
  "avance o ferro até o fio aparecer, olhando a sola contra a luz, centralize com a alavanca lateral e faça uma passada de teste.")

h1("8. Planificação da sola e afiação")
h2("Planificar a sola")
p("Não precisa ficar perfeita em toda a extensão. O que importa é a região ao redor da boca.")
lista(["Monte a plaina com o ferro recolhido e o contra-ferro apertado, para a sola ficar como no uso real.",
       "Passe pincel atômico (ou lápis) na sola toda.",
       "Sobre uma superfície plana (vidro grosso, granito ou mármore) com lixa d'água de grão 80 a 120 colada, esfregue em linhas longas até o marcador sumir na frente da boca, atrás dela e nas laterais.",
       "Passe para as lixas 220 e 400 para tirar os riscos mais fundos.",
       "Confira com régua de aço: não pode haver vão visível contra a luz na região da boca.",
       "Se for usar a plaina na tábua de esquadrejar, confira também se as laterais estão a 90° com a sola."], numerada=True)
h2("Afiar o ferro")
lista(["Face plana: alise a face plana junto ao fio (há quem faça 2 a 3 cm, e há quem se contente com 4 a 5 mm). Comece na pedra de grão 1000 e suba até 4000 ou 8000.",
       "Bisel principal: cerca de 25°, com um gabarito de afiação para manter o ângulo.",
       "Microbisel: 30°, só na ponta. Dá menos trabalho a cada afiação e segura mais o fio. (A escola de Morito Ebine usa bisel de 30° e microbisel cerca de 1° acima.)",
       "Rebarba: tire a rebarba na face plana e termine com uma passada leve no couro.",
       "Teste: corte madeira de topo. Se o fio entra limpo e deixa brilho, está pronto; se rasga, volte uma pedra."], numerada=True)
tabela(["Plaina", "Formato do fio"],
       [["Alisadora", "Reto, com os cantos levemente arredondados para não deixar sulcos"],
        ["<i>Jack</i> (nº 5, 5½)", "Levemente curvo, para desbaste rápido"], ["<i>Fore</i> e <i>jointer</i> (nº 6, 7, 8)", "Quase reto, com os cantos suaves"]],
       [56, 114])
h2("Contra-ferro")
p("A borda que toca o ferro precisa encostar sem vão. Passe-a numa pedra fina, em ângulo, para que fique reta e viva.")

h1("9. Manutenção")
tabela(["Quando", "O que fazer"],
       [["A cada uso", "Limpe pó e aparas, recolha o ferro e apoie a plaina de lado ou sobre uma madeira, para o fio não encostar na bancada."],
        ["Corte pesado ou sem brilho", "Reavive o fio na pedra mais fina e no couro, sem voltar às grossas. Em geral, algumas vezes por sessão."],
        ["Falha ou lasca no fio", "Volte à pedra de 1000 e refaça o bisel."],
        ["A cada poucos meses", "Passe cera em pasta ou parafina na sola e nas laterais."],
        ["Uma ou duas vezes por ano", "Desmonte, limpe o frog, a base e os parafusos, passe óleo leve e confira a planicidade da sola."],
        ["Ferrugem", "Guarde em local seco, com óleo fino ou cera. Se aparecer, tire com lixa fina e óleo."]],
       [48, 122])

h1("10. Problemas comuns")
tabela(["Sintoma", "Causa provável", "O que fazer"],
       [["Aparas entopem na boca", "Boca fechada demais ou contra-ferro muito perto", "Abra a boca um pouco e afaste o contra-ferro"],
        ["Madeira rasga (<i>tearout</i>)", "Contra-ferro longe, fio cego ou boca aberta", "Aproxime o contra-ferro, reafie e feche a boca"],
        ["Riscos longos na superfície", "Falha no fio ou canto do ferro marcando", "Reafie e arredonde levemente os cantos"],
        ["Corta só de um lado", "Ferro torto ou sola desalinhada", "Regule a alavanca lateral e confira a planicidade da sola"],
        ["Plaina pula ou vibra", "Contra-ferro com vão, ferro frouxo ou frog solto", "Ajuste o contra-ferro rente ao ferro e aperte o frog"],
        ["Plaina pesada", "Fio cego, saliência demais ou sola sem cera", "Reafie, reduza a saliência e passe cera"],
        ["Aparas grossas demais", "Saliência excessiva", "Recolha o ferro até sair uma apara fina"],
        ["Plaina não corta", "Ferro recolhido ou invertido (bisel para cima)", "Confira a montagem, com o bisel para baixo"]],
       [46, 60, 64])

h1("11. Fontes para estudar")
lista(["Patrick Leach, \"Blood &amp; Gore\" (supertool.com): história e tipos das Stanley, inclusive as Bedrock.",
       "Lemelson-MIT (lemelson.mit.edu): perfil de Leonard Bailey.",
       "Paul Sellers (paulsellers.com): regulagem e uso da nº 4 e da nº 5.",
       "Lie-Nielsen (lie-nielsen.com): textos e vídeos sobre boca, ângulo e contra-ferro.",
       "Lost Art Press (lostartpress.com): blog de Christopher Schwarz.",
       "Fine Woodworking (finewoodworking.com): afiação, ajuste e solução de problemas; \"Making Sense of Handplane Numbers\", de Garrett Hack.",
       "Derek Cohen, In the Woodshop (inthewoodshop.com): escolha e regulagem de plainas, ângulo do frog e contra-ferro.",
       "Rob Cosman e Rex Krueger: técnica e ajuste de ferramentas acessíveis.",
       "Livro: <i>Planecraft</i>, de C. W. Hampton e E. Clifford.",
       "Livro: <i>Leonard Bailey and His Woodworking Planes</i>.",
       "Livro: <i>Patented Transitional &amp; Metallic Planes in America</i>, de Roger Smith."])

# ---------------- página ----------------
def rodape(c, doc):
    c.saveState()
    c.setFont("Helvetica", 7.5); c.setFillColor(CINZA)
    c.drawString(20 * mm, 12 * mm, "Guia de plainas de metal para madeira · Serras & Formas")
    c.drawRightString(190 * mm, 12 * mm, f"Página {doc.page}")
    c.restoreState()

doc = BaseDocTemplate(SAIDA, pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm, topMargin=18 * mm, bottomMargin=20 * mm,
                      title="Guia de plainas de metal para madeira", author="Serras & Formas",
                      subject="Princípio, tamanhos, regulagem, afiação, manutenção e problemas", creator="Serras & Formas")
frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="f")
doc.addPageTemplates([PageTemplate(id="p", frames=[frame], onPage=rodape)])
doc.build(H)
print("ok")
