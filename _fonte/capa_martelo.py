# Capa do artigo "Um martelo todo de madeira, inspirado no Zen-Wu F-4", na identidade Carvalho e Papel
# (Manual de Identidade Visual e Editorial v1.0; refeita em 10/12/2026, no lugar da capa de fundo verde e
# elementos dourados da identidade anterior).
#
# É um DESENHO DO PROJETO, NÃO FOTO: o martelo ainda não foi feito. A legenda do artigo diz isso.
# Linguagem: contemplativa (luz natural lateral e difusa, fundo claro desfocado, madeira e fibras em primeiro
# plano) e didática (a lupa mostra o pé visto de baixo: a ponta da espiga e as duas cunhas atravessadas).
# Medidas do texto do artigo: cabeça de ipê Ø 50 × 80 mm, fibra de face a face, chanfro de 3 mm, face plana à
# direita e abaulada à esquerda; cabo de guatambu, 300 mm do pé à ponta, pescoço de 22 mm, ressalto de 1 mm,
# curva de 20 mm para o lado oposto ao da face plana, fibra reta paralela ao pescoço, oito faces nos últimos
# 45 mm (quadrado de 30 mm); pé de 4 mm com a espiga aberta (28 × 12 mm) e duas cunhas de roxinho de 3 mm.
# Sem texto dentro da imagem (ela vira miniatura na home, na seção e no "Leia também").
#
# Uso, na raiz do repositório:  python3 _fonte/capa_martelo.py
# Gera media/martelo-madeira-capa.webp (1600 × 1067, 3:2). Precisa de Playwright (Chromium) e Pillow.
import math, os, random, sys

W, H = 1600, 1067
K = 2.05                     # px por mm no martelo
CX = 650                     # eixo do martelo (na espiga)
Y_PE = 770                   # onde o pé toca a bancada
Y_FUNDO_BANCADA = 694        # borda de trás da bancada (câmera baixa, quase na altura da cabeça)
# Enquadramento pensado para os três recortes do site: a imagem inteira (3:2, celular e "Leia também"),
# a abertura do artigo no computador (~1,9:1, presa a 45% da altura: y de ~107 a ~950) e o cartão de
# "Novos no acervo" (~3,2:1, centrado: y de ~282 a ~785), onde cabeça, pé e lupa precisam caber.
# madeiras ao natural (a capa é imagem, não diagrama: as cores são as das madeiras com óleo)
IPE = "#6b5539"; IPE_ESC = "#43341f"; IPE_CLARO = "#9a8160"
GUA = "#e8d9b2"; GUA_CLARO = "#f6eedb"; GUA_SOMBRA = "#b9a476"; GUA_VEIO = "#b49c6c"
ROX = "#653046"; ROX_ESC = "#4a2032"
NOGUEIRA = "#806044"; PAPEL = "#fcfbf7"; AREIA = "#e7d8bf"
R = random.Random(7)


def f(v):
    return f"{v:.1f}"


def caminho(pts, fechar=True):
    return "M" + " L".join(f"{f(x)} {f(y)}" for x, y in pts) + (" Z" if fechar else "")


# ---------------- perfil do cabo ----------------
TAB = [(0, 26), (0.04, 25.5), (0.17, 22), (0.62, 28), (0.8, 30), (1, 30)]   # largura (mm) ao longo do cabo
Y_CAB = Y_PE - 4 * K - 50 * K           # topo da cabeça = saída do cabo
L_CABO = 246 * K                         # 300 mm do pé à ponta = 4 (pé) + 50 (cabeça) + 246
DESVIO = 20 * K                          # a ponta se afasta 20 mm da linha do olho (para a esquerda)
U_FACES = 1 - 45 / 246                   # as oito faces começam a 45 mm do fim


def largura(u):
    for (u0, w0), (u1, w1) in zip(TAB, TAB[1:]):
        if u0 <= u <= u1:
            return (w0 + (w1 - w0) * (u - u0) / (u1 - u0)) * K
    return TAB[-1][1] * K


def eixo(u):
    return CX - DESVIO * u * u, Y_CAB - L_CABO * u


def bordas(u, extra=0.0):
    x, y = eixo(u)
    w = largura(u) / 2 + extra
    return (x - w, y), (x + w, y)


def faixa_cabo(a, b, u0=0.0, u1=1.0, n=90):
    """Polígono entre as frações a e b da largura (0 = borda esquerda, 1 = direita), de u0 a u1."""
    ida, volta = [], []
    for i in range(n + 1):
        u = u0 + (u1 - u0) * i / n
        (xe, y), (xd, _) = bordas(u)
        ida.append((xe + (xd - xe) * a(u), y))
        volta.append((xe + (xd - xe) * b(u), y))
    return caminho(ida + volta[::-1])


def cabo():
    contorno = faixa_cabo(lambda u: 0, lambda u: 1, -0.012, 1.0)
    s = [f'<clipPath id="cl-cabo"><path d="{contorno}"/></clipPath>',
         f'<path d="{contorno}" fill="{GUA}"/>', '<g clip-path="url(#cl-cabo)">']
    # luz da janela à esquerda: brilho na borda esquerda e sombra na direita (só na parte oval)
    s.append(f'<path d="{faixa_cabo(lambda u: -0.1, lambda u: 0.34, -0.02, U_FACES + 0.02)}" fill="{GUA_CLARO}" opacity=".85" filter="url(#b6)"/>')
    s.append(f'<path d="{faixa_cabo(lambda u: 0.62, lambda u: 1.12, -0.02, U_FACES + 0.02)}" fill="{GUA_SOMBRA}" opacity=".7" filter="url(#b8)"/>')
    s.append(f'<path d="{faixa_cabo(lambda u: 0.86, lambda u: 1.1, -0.02, U_FACES + 0.02)}" fill="#8f7b52" opacity=".35" filter="url(#b3)"/>')
    # fibra reta, paralela ao pescoço: as linhas são verticais e escapam pela borda perto da ponta
    xs = []
    x = CX - 70
    while x < CX + 44:
        xs.append(x); x += R.uniform(3.2, 5.6)
    for x in xs:
        pts = []
        for i in range(70):
            y = Y_CAB + 6 - (L_CABO + 10) * i / 69
            pts.append((x + 0.7 * math.sin(i * 0.37 + x), y))
        cor = GUA_VEIO if R.random() < 0.8 else "#9c8455"
        s.append(f'<path d="{caminho(pts, False)}" fill="none" stroke="{cor}" stroke-width="{R.uniform(.55, 1.1):.2f}" opacity="{R.uniform(.28, .55):.2f}"/>')
    # oito faces: três à vista (esquerda iluminada, frente em meio-tom, direita na sombra)
    a = lambda u: 0.293 * min(1, max(0, (u - U_FACES + 0.03) / 0.1)) ** 0.8
    b = lambda u: 1 - 0.293 * min(1, max(0, (u - U_FACES + 0.03) / 0.1)) ** 0.8
    s.append(f'<path d="{faixa_cabo(lambda u: -0.05, a, U_FACES - 0.025, 1.01)}" fill="#f4ead0" opacity=".7"/>')
    s.append(f'<path d="{faixa_cabo(a, b, U_FACES + 0.03, 1.01)}" fill="{GUA}" opacity=".55"/>')
    s.append(f'<path d="{faixa_cabo(b, lambda u: 1.05, U_FACES - 0.025, 1.01)}" fill="#c2ad7f" opacity=".75"/>')
    for fr in (a, b):
        pts = []
        for i in range(41):
            u = U_FACES - 0.025 + (1 - U_FACES + 0.025) * i / 40
            (xe, y), (xd, _) = bordas(u)
            pts.append((xe + (xd - xe) * fr(u), y))
        s.append(f'<path d="{caminho(pts, False)}" fill="none" stroke="#a18b5f" stroke-width="1" opacity=".7"/>')
    # ressalto de 1 mm logo acima da cabeça
    (xe, y), (xd, _) = bordas(0.04)
    s.append(f'<path d="M{f(xe)} {f(y)} L{f(xd)} {f(y)}" stroke="{GUA_SOMBRA}" stroke-width="1.2" opacity=".8"/>')
    s.append("</g>")
    # topo cortado reto, com chanfro leve
    (xe, y), (xd, _) = bordas(1.0)
    s.append(f'<path d="M{f(xe + 2)} {f(y + 1.5)} L{f(xd - 2)} {f(y + 1.5)}" stroke="#fffaf0" stroke-width="2" opacity=".8"/>')
    s.append(f'<path d="{contorno}" fill="none" stroke="#8c7a55" stroke-width="1" opacity=".55"/>')
    return "".join(s)


# ---------------- cabeça (cilindro de ipê, eixo na horizontal, vista em 3/4 pela esquerda) ----------------
XL, XR = CX - 40 * K, CX + 40 * K
YT, YB = Y_CAB, Y_PE - 4 * K
YC = (YT + YB) / 2
RY = 25 * K
RX = 8.5 * K                              # escorço da face esquerda (abaulada)
CHANF = 3 * K


def cabeca():
    corpo = f"M{f(XL)} {f(YT)} L{f(XR)} {f(YT)} A{RX} {f(RY)} 0 0 1 {f(XR)} {f(YB)} L{f(XL)} {f(YB)} Z"
    s = [f'<clipPath id="cl-cab"><path d="{corpo}"/></clipPath>', f'<path d="{corpo}" fill="{IPE}"/>',
         '<g clip-path="url(#cl-cab)">']
    # fibra de face a face (na horizontal): fitas do grão entrecruzado do ipê e veios finos
    y = YT - 4
    while y < YB + 4:
        h = R.uniform(7, 15)
        s.append(f'<rect x="{f(XL - 30)}" y="{f(y)}" width="{f(XR - XL + 60)}" height="{f(h)}" fill="{"#ffffff" if R.random() < .5 else "#000000"}" opacity="{R.uniform(.025, .06):.3f}"/>')
        y += h
    y = YT + 2
    while y < YB:
        pts = [(XL - 25 + i * (XR - XL + 50) / 40, y + 1.1 * math.sin(i * 0.5 + y * 0.3)) for i in range(41)]
        claro = R.random() < 0.25
        s.append(f'<path d="{caminho(pts, False)}" fill="none" stroke="{"#b39a72" if claro else IPE_ESC}" stroke-width="{R.uniform(.5, 1.2):.2f}" opacity="{R.uniform(.18, .42):.2f}"/>')
        y += R.uniform(2.2, 4.4)
    # luz: alto da cabeça mais claro (janela acima, à esquerda), base escura; falloff para a direita
    s.append(f'<rect x="{f(XL - 30)}" y="{f(YT)}" width="{f(XR - XL + 60)}" height="{f(YB - YT)}" fill="url(#g-cil)"/>')
    s.append(f'<rect x="{f(XL - 30)}" y="{f(YT)}" width="{f(XR - XL + 60)}" height="{f(YB - YT)}" fill="url(#g-lado)"/>')
    # brilho do óleo
    s.append(f'<path d="M{f(XL + 20)} {f(YT + 24)} L{f(XR - 30)} {f(YT + 22)}" stroke="#fff4dc" stroke-width="9" opacity=".16" filter="url(#b6)"/>')
    # chanfro de 3 mm na face plana (direita): filete de luz rente ao contorno
    s.append(f'<path d="M{f(XR)} {f(YT + 3)} A{RX - 3} {f(RY - 3)} 0 0 1 {f(XR)} {f(YB - 3)}" fill="none" stroke="#a88f68" stroke-width="3" opacity=".5"/>')
    s.append("</g>")
    # face abaulada (esquerda), topo de fibra: chanfro, anéis e poros, em escorço
    sx = RX / RY
    s.append(f'<g transform="translate({f(XL)} {f(YC)}) scale({sx:.4f} 1)">')
    s.append(f'<circle r="{f(RY)}" fill="url(#g-chanfro)"/>')
    s.append(f'<circle r="{f(RY - CHANF)}" fill="url(#g-topo)"/>')
    s.append(f'<clipPath id="cl-topo"><circle r="{f(RY - CHANF)}"/></clipPath><g clip-path="url(#cl-topo)">')
    for rr in range(70, 260, 8):
        s.append(f'<circle cx="30" cy="150" r="{rr + R.uniform(-2, 2):.1f}" fill="none" stroke="{IPE_ESC}" stroke-width="{R.uniform(.8, 1.6):.2f}" opacity="{R.uniform(.18, .32):.2f}"/>')
    for _ in range(260):
        ang = R.uniform(0, 2 * math.pi); rr = (RY - CHANF) * math.sqrt(R.random())
        s.append(f'<circle cx="{f(rr * math.cos(ang))}" cy="{f(rr * math.sin(ang))}" r="{R.uniform(.5, 1.1):.2f}" fill="{IPE_ESC}" opacity=".35"/>')
    s.append(f'<circle r="{f(RY - CHANF)}" fill="url(#g-domo)"/>')
    s.append("</g>")
    s.append("</g>")
    return "".join(s)


# ---------------- pé: espiga aberta e duas cunhas, 4 mm abaixo da cabeça ----------------
def pe():
    x0, x1 = CX - 14 * K, CX + 14 * K
    y0, y1 = YB, Y_PE
    ch = 0.8 * K
    d = f"M{f(x0)} {f(y0)} L{f(x1)} {f(y0)} L{f(x1)} {f(y1 - ch)} L{f(x1 - ch)} {f(y1)} L{f(x0 + ch)} {f(y1)} L{f(x0)} {f(y1 - ch)} Z"
    s = [f'<clipPath id="cl-pe"><path d="{d}"/></clipPath>', f'<path d="{d}" fill="#dccb9f"/>', '<g clip-path="url(#cl-pe)">']
    for i in range(18):
        x = x0 + 2 + (x1 - x0 - 4) * i / 17
        s.append(f'<path d="M{f(x)} {f(y0)} L{f(x)} {f(y1)}" stroke="{GUA_VEIO}" stroke-width=".7" opacity=".45"/>')
    for dx in (-14 * K / 3, 14 * K / 3):
        s.append(f'<rect x="{f(CX + dx - 1.5 * K)}" y="{f(y0)}" width="{f(3 * K)}" height="{f(y1 - y0)}" fill="{ROX}"/>')
        s.append(f'<rect x="{f(CX + dx - 1.5 * K)}" y="{f(y0)}" width="{f(1.1 * K)}" height="{f(y1 - y0)}" fill="#8a4a64" opacity=".5"/>')
    s.append(f'<rect x="{f(x0)}" y="{f(y0)}" width="{f(x1 - x0)}" height="{f(y1 - y0)}" fill="url(#g-pe)"/>')
    s.append("</g>")
    return "".join(s)


# ---------------- bancada, parede e sombras ----------------
def fundo():
    s = [f'<rect width="{W}" height="{H}" fill="url(#g-parede)"/>',
         f'<ellipse cx="260" cy="250" rx="620" ry="420" fill="#fbf8f2" opacity=".75" filter="url(#b60)"/>',
         # prateleira e ferramentas ao fundo, fora de foco
         '<g filter="url(#b9)" opacity=".75">',
         '<rect x="-20" y="312" width="470" height="16" fill="#cbbca3"/>',
         '<path d="M90 312 L96 278 Q104 266 126 266 L268 266 Q284 266 286 280 L290 312 Z" fill="#a89a86"/>',
         '<path d="M150 266 Q146 242 166 238 L184 238 Q196 242 190 266 Z" fill="#b69a74"/>',
         '<rect x="330" y="260" width="44" height="52" rx="5" fill="#d9ccb6"/>',
         '<rect x="384" y="278" width="30" height="34" rx="4" fill="#c9b79b"/>',
         "</g>",
         f'<rect x="-40" y="0" width="70" height="{Y_FUNDO_BANCADA}" fill="#ddd2c1" opacity=".55" filter="url(#b14)"/>']
    return "".join(s)


def bancada():
    s = [f'<path d="M0 {Y_FUNDO_BANCADA} L{W} {Y_FUNDO_BANCADA} L{W} {H} L0 {H} Z" fill="url(#g-bancada)"/>',
         f'<clipPath id="cl-banc"><path d="M0 {Y_FUNDO_BANCADA} L{W} {Y_FUNDO_BANCADA} L{W} {H} L0 {H} Z"/></clipPath>',
         '<g clip-path="url(#cl-banc)">']
    longe, perto = ['<g filter="url(#b1)">'], ["<g>"]
    i = 0
    while True:
        y = Y_FUNDO_BANCADA + 2 + 0.9 * i ** 1.6
        if y > H + 10: break
        prox = (y - Y_FUNDO_BANCADA) / (H - Y_FUNDO_BANCADA)
        amp = 0.6 + 3.5 * prox
        fase = R.uniform(0, 6)
        pts = [(-20 + j * (W + 40) / 60, y + amp * math.sin(j * 0.21 + fase) + 0.8 * math.sin(j * 0.9 + fase)) for j in range(61)]
        alvo = longe if y < Y_FUNDO_BANCADA + 50 else perto
        alvo.append(f'<path d="{caminho(pts, False)}" fill="none" stroke="#a5865a" stroke-width="{0.5 + 1.3 * prox:.2f}" opacity="{R.uniform(.12, .3):.2f}"/>')
        i += 1
    s += longe + ["</g>"] + perto + ["</g>"]
    s.append(f'<rect x="0" y="{Y_FUNDO_BANCADA}" width="{W}" height="{H - Y_FUNDO_BANCADA}" fill="url(#g-luz-banc)"/>')
    s.append(f'<path d="M-60 {Y_FUNDO_BANCADA + 8} L520 {Y_FUNDO_BANCADA + 8} L700 {H} L-60 {H} Z" fill="#fff6e4" opacity=".16" filter="url(#b14)"/>')
    s.append("</g>")
    s.append(f'<path d="M0 {Y_FUNDO_BANCADA + 1} L{W} {Y_FUNDO_BANCADA + 1}" stroke="#efe2c8" stroke-width="2.5" opacity=".9"/>')
    return "".join(s)


def sombras():
    # luz alta à esquerda, um pouco de frente: a sombra cai para a direita, rente à bancada
    s = ['<g filter="url(#b10)" opacity=".24">',
         f'<path d="M{f(XL + 10)} {f(Y_PE - 1)} L{f(XR + 10)} {f(Y_PE - 1)} L{f(XR + 210)} {f(Y_PE - 31)} L{f(XL + 160)} {f(Y_PE - 27)} Z" fill="#4b3a26"/>',
         f'<path d="M{f(XR + 150)} {f(Y_PE - 28)} L{f(XR + 205)} {f(Y_PE - 31)} L{f(XR + 600)} {f(Y_PE - 66)} L{f(XR + 572)} {f(Y_PE - 66)} Z" fill="#4b3a26" opacity=".6"/>',
         "</g>",
         f'<ellipse cx="{CX}" cy="{Y_PE + 1}" rx="44" ry="5" fill="#3a2c1a" opacity=".55" filter="url(#b3)"/>',
         f'<ellipse cx="{CX + 6}" cy="{Y_PE - 1}" rx="{f(40 * K)}" ry="9" fill="#3a2c1a" opacity=".22" filter="url(#b6)"/>']
    return "".join(s)


def objetos():
    s = [# sobra do sarrafo de roxinho das cunhas, em primeiro plano, fora de foco
         '<g filter="url(#b2)"><path d="M232 902 L454 874 L458 894 L236 924 Z" fill="#5a2c3f"/>'
         '<path d="M232 902 L454 874 L455 880 L233 909 Z" fill="#7d3e5a" opacity=".8"/>'
         '<path d="M454 874 L468 876 L472 896 L458 894 Z" fill="#4a2032"/></g>']
    return "".join(s)


# ---------------- lupa: o pé visto de baixo ----------------
LX, LY, LR = 1215, 490, 200
K2 = 3.8


def lupa():
    hw, hh = 80 * K2, 50 * K2
    x0, y0 = LX - hw / 2, LY - hh / 2
    ch = 3 * K2
    s = [f'<clipPath id="cl-lupa"><circle cx="{LX}" cy="{LY}" r="{LR}"/></clipPath>',
         f'<circle cx="{LX}" cy="{LY}" r="{LR}" fill="{PAPEL}"/>',
         '<g clip-path="url(#cl-lupa)">',
         f'<ellipse cx="{LX + 8}" cy="{LY + 12}" rx="{f(hw / 2 + 6)}" ry="{f(hh / 2 + 4)}" fill="#3a2c1a" opacity=".12" filter="url(#b10)"/>']
    # parte de baixo da cabeça: fibra de face a face, chanfros nas duas pontas, face abaulada à esquerda
    contorno = (f"M{f(x0 + 4)} {f(y0)} L{f(x0 + hw)} {f(y0)} L{f(x0 + hw)} {f(y0 + hh)} L{f(x0 + 4)} {f(y0 + hh)} "
                f"Q{f(x0 - 6)} {f(LY)} {f(x0 + 4)} {f(y0)} Z")
    s.append(f'<clipPath id="cl-lupa-cab"><path d="{contorno}"/></clipPath><path d="{contorno}" fill="{IPE}"/><g clip-path="url(#cl-lupa-cab)">')
    y = y0 - 2
    while y < y0 + hh + 2:
        h = R.uniform(9, 20)
        s.append(f'<rect x="{f(x0 - 10)}" y="{f(y)}" width="{f(hw + 20)}" height="{f(h)}" fill="{"#ffffff" if R.random() < .5 else "#000000"}" opacity="{R.uniform(.025, .06):.3f}"/>')
        y += h
    y = y0 + 2
    while y < y0 + hh:
        pts = [(x0 - 10 + i * (hw + 20) / 40, y + 1.3 * math.sin(i * 0.45 + y * 0.2)) for i in range(41)]
        s.append(f'<path d="{caminho(pts, False)}" fill="none" stroke="{IPE_ESC}" stroke-width="{R.uniform(.6, 1.3):.2f}" opacity="{R.uniform(.2, .42):.2f}"/>')
        y += R.uniform(3, 5.5)
    s.append(f'<rect x="{f(x0 - 10)}" y="{f(y0)}" width="{f(hw + 20)}" height="{f(hh)}" fill="url(#g-cil-baixo)"/>')
    for xa in (x0 - 4, x0 + hw - ch):
        s.append(f'<rect x="{f(xa)}" y="{f(y0)}" width="{f(ch + 4)}" height="{f(hh)}" fill="#a68c66" opacity=".55"/>')
    s.append("</g>")
    # ponta da espiga aberta (28 × 12 mm), topo de fibra com anéis no sentido do golpe, e as duas cunhas
    ew, et = 28 * K2, 12 * K2
    ex, ey = LX - ew / 2, LY - et / 2
    s.append(f'<rect x="{f(ex + 3)}" y="{f(ey + 4)}" width="{f(ew)}" height="{f(et)}" fill="#20180e" opacity=".35" filter="url(#b3)"/>')
    s.append(f'<clipPath id="cl-espiga"><rect x="{f(ex)}" y="{f(ey)}" width="{f(ew)}" height="{f(et)}" rx="2"/></clipPath>')
    s.append(f'<rect x="{f(ex)}" y="{f(ey)}" width="{f(ew)}" height="{f(et)}" rx="2" fill="#e2cfa2"/><g clip-path="url(#cl-espiga)">')
    for k in range(-9, 10):
        yy = LY + k * 5.2
        s.append(f'<path d="M{f(ex - 4)} {f(yy + 3)} Q{f(LX)} {f(yy - 3)} {f(ex + ew + 4)} {f(yy + 3)}" fill="none" stroke="#b59c6c" stroke-width="1" opacity=".55"/>')
    for dx in (-ew / 6, ew / 6):
        s.append(f'<rect x="{f(LX + dx - 1.5 * K2)}" y="{f(ey - 2)}" width="{f(3 * K2)}" height="{f(et + 4)}" fill="{ROX}"/>')
        for j in range(4):
            yy = ey + 6 + j * 11
            s.append(f'<path d="M{f(LX + dx - 1.5 * K2)} {f(yy)} q{f(1.5 * K2)} 2 {f(3 * K2)} 0" fill="none" stroke="{ROX_ESC}" stroke-width="1" opacity=".6"/>')
    s.append(f'<rect x="{f(ex)}" y="{f(ey)}" width="{f(ew)}" height="{f(et)}" fill="none" stroke="#f4ead2" stroke-width="2.4" opacity=".7"/>')
    s.append("</g>")
    s.append(f'<rect x="{f(ex)}" y="{f(ey)}" width="{f(ew)}" height="{f(et)}" rx="2" fill="none" stroke="#2c2214" stroke-width="1.2" opacity=".6"/>')
    s.append("</g>")
    s.append(f'<circle cx="{LX}" cy="{LY}" r="{LR - 7}" fill="none" stroke="{AREIA}" stroke-width="1"/>')
    s.append(f'<circle cx="{LX}" cy="{LY}" r="{LR}" fill="none" stroke="{NOGUEIRA}" stroke-width="2.5"/>')
    return "".join(s)


def chamada():
    """Linha fina do pé até a lupa, passando por baixo da cabeça."""
    xf, yf = LX + LR * math.cos(math.radians(130)), LY + LR * math.sin(math.radians(130))
    x0, y0 = CX + 14 * K + 3, Y_PE - 5
    d = f"M{f(x0)} {f(y0)} C{f(XR + 140)} {f(y0 + 1)} {f(xf - 40)} {f(yf + 140)} {f(xf)} {f(yf)}"
    return (f'<path d="{d}" fill="none" stroke="{NOGUEIRA}" stroke-width="1.8" stroke-dasharray="6 5" stroke-linecap="round"/>'
            f'<circle cx="{f(x0)}" cy="{f(y0)}" r="3.6" fill="{NOGUEIRA}" stroke="{PAPEL}" stroke-width="1.2"/>')


def defs():
    blur = "".join(f'<filter id="b{n}" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="{n / 2 if n < 4 else n}"/></filter>'
                   for n in (1, 2, 3, 6, 8, 9, 10, 14, 60))
    return ("<defs>" + blur +
            '<linearGradient id="g-parede" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#f4efe6"/><stop offset=".55" stop-color="#ece5da"/><stop offset="1" stop-color="#e2d9cb"/></linearGradient>'
            f'<linearGradient id="g-bancada" gradientUnits="userSpaceOnUse" x1="0" y1="{Y_FUNDO_BANCADA}" x2="0" y2="{H}"><stop offset="0" stop-color="#dcc39c"/><stop offset=".45" stop-color="#d2b487"/><stop offset="1" stop-color="#c3a274"/></linearGradient>'
            '<linearGradient id="g-luz-banc" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff8ea" stop-opacity=".22"/><stop offset=".5" stop-color="#fff8ea" stop-opacity="0"/><stop offset="1" stop-color="#3a2c1a" stop-opacity=".10"/></linearGradient>'
            f'<linearGradient id="g-cil" gradientUnits="userSpaceOnUse" x1="0" y1="{f(YT)}" x2="0" y2="{f(YB)}"><stop offset="0" stop-color="#000" stop-opacity=".15"/><stop offset=".07" stop-color="#fff2d8" stop-opacity=".16"/><stop offset=".22" stop-color="#fff2d8" stop-opacity=".22"/><stop offset=".5" stop-color="#000" stop-opacity=".02"/><stop offset=".82" stop-color="#000" stop-opacity=".3"/><stop offset="1" stop-color="#000" stop-opacity=".45"/></linearGradient>'
            f'<linearGradient id="g-lado" gradientUnits="userSpaceOnUse" x1="{f(XL)}" y1="0" x2="{f(XR)}" y2="0"><stop offset="0" stop-color="#fff2d8" stop-opacity=".12"/><stop offset=".5" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".2"/></linearGradient>'
            '<radialGradient id="g-topo" cx=".35" cy=".38" r=".75"><stop offset="0" stop-color="#a68c65"/><stop offset=".6" stop-color="#8a7150"/><stop offset="1" stop-color="#6c5639"/></radialGradient>'
            '<linearGradient id="g-chanfro" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#cfb68c"/><stop offset=".5" stop-color="#937a56"/><stop offset="1" stop-color="#5a4630"/></linearGradient>'
            '<radialGradient id="g-domo" cx=".3" cy=".32" r=".6"><stop offset="0" stop-color="#fff3da" stop-opacity=".28"/><stop offset="1" stop-color="#fff3da" stop-opacity="0"/></radialGradient>'
            f'<linearGradient id="g-pe" gradientUnits="userSpaceOnUse" x1="0" y1="{f(YB)}" x2="0" y2="{Y_PE}"><stop offset="0" stop-color="#1e160c" stop-opacity=".45"/><stop offset=".6" stop-color="#1e160c" stop-opacity=".12"/><stop offset="1" stop-color="#1e160c" stop-opacity=".2"/></linearGradient>'
            f'<linearGradient id="g-cil-baixo" gradientUnits="userSpaceOnUse" x1="0" y1="{f(LY - 25 * K2)}" x2="0" y2="{f(LY + 25 * K2)}"><stop offset="0" stop-color="#000" stop-opacity=".38"/><stop offset=".3" stop-color="#fff2d8" stop-opacity=".1"/><stop offset=".5" stop-color="#fff2d8" stop-opacity=".16"/><stop offset=".7" stop-color="#fff2d8" stop-opacity=".06"/><stop offset="1" stop-color="#000" stop-opacity=".4"/></linearGradient>'
            "</defs>")


def svg():
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">' + defs() +
            fundo() + bancada() + sombras() + objetos() + cabo() + cabeca() + pe() + chamada() + lupa() + "</svg>")


if __name__ == "__main__":
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    destino = os.path.join(raiz, "media", "martelo-madeira-capa.webp")
    if len(sys.argv) > 1:
        destino = sys.argv[1]
    import asyncio, io
    from PIL import Image
    from playwright.async_api import async_playwright

    async def render():
        async with async_playwright() as p:
            b = await p.chromium.launch()
            pg = await b.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
            await pg.set_content(f'<html><body style="margin:0;background:#fff">{svg()}</body></html>')
            png = await pg.screenshot(clip={"x": 0, "y": 0, "width": W, "height": H})
            await b.close()
            return png
    png = asyncio.run(render())
    Image.open(io.BytesIO(png)).convert("RGB").save(destino, "WEBP", quality=86, method=6)
    print(destino, os.path.getsize(destino), "bytes")
