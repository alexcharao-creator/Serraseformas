# Diagramas "Biblioteca visual" (figure class="diagrama sf-visual"), da revisão
# visual de 6/12/2026: propostos pelo ChatGPT e redesenhados em pé (400 px de
# largura) para leitura no celular. Cada figura em _fonte/artigos.json tem
# data-sf-visual="<chave>"; a função da chave desenha o <svg>.
#
# Para mudar um diagrama: edite a função abaixo e rode, na raiz do repositório,
#   python3 _fonte/diagramas_sf_visual.py && python3 _fonte/gerar.py
# O script troca só o <svg> dessas figuras; legendas e textos ficam como estão.
# Cada função devolve o <svg> completo. Chave = data-sf-visual.
import math, textwrap

INK = "#34463d"; GREEN = "#547963"; RED = "#a14c3c"; BG = "#faf8f3"; RULE = "#d8d5cb"
STEEL = "#a8b4b5"; WOOD = "#c4a079"; WOOD_LINE = "#a78462"; CREAM = "#e9dfce"; PALE = "#efe0ad"
W = 400


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def t(x, y, s, size=15, weight=400, fill=INK, anchor="middle", italic=False):
    st = ' font-style="italic"' if italic else ""
    return f'<text x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{fill}"{st}>{esc(s)}</text>'


def p(d, fill="none", stroke=INK, sw=2, extra=""):
    cap = "" if "stroke-linecap" in extra else ' stroke-linecap="round"'
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{cap} stroke-linejoin="round"{extra}/>'


def r(x, y, w, h, fill=STEEL, stroke=INK, sw=2, rx=3, extra=""):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{extra}/>'


def c(cx, cy, rr, fill=RED, stroke=INK, sw=2):
    return f'<circle cx="{cx:g}" cy="{cy:g}" r="{rr:g}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'


def seta(x1, y1, x2, y2, color=GREEN, sw=2.5, head=8):
    a = math.atan2(y2 - y1, x2 - x1)
    hx1 = x2 - head * math.cos(a - 0.45); hy1 = y2 - head * math.sin(a - 0.45)
    hx2 = x2 - head * math.cos(a + 0.45); hy2 = y2 - head * math.sin(a + 0.45)
    return p(f"M{x1:g} {y1:g} L{x2:g} {y2:g}", stroke=color, sw=sw) + p(f"M{hx1:.1f} {hy1:.1f} L{x2:g} {y2:g} L{hx2:.1f} {hy2:.1f}", stroke=color, sw=sw)


def linha_div(y):
    return p(f"M20 {y} L380 {y}", stroke=RULE, sw=1, extra=' stroke-dasharray="4 5"')


def wrap_bal(title, maxc=30):
    if len(title) <= maxc:
        return [title]
    meio = len(title) / 2
    espacos = [i for i, ch in enumerate(title) if ch == " "]
    k = min(espacos, key=lambda i: abs(i - meio))
    return [title[:k], title[k + 1:]]


def frame(title, H, body, wrap=30):
    linhas = wrap_bal(title, wrap)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="system-ui, sans-serif" role="img" aria-label="{esc(title)}">',
           f'<rect width="{W}" height="{H}" rx="8" fill="{BG}"/>',
           t(20, 26, "SERRAS & FORMAS  /  BIBLIOTECA VISUAL", 10.5, 600, GREEN, "start")]
    y = 52
    for ln in linhas:
        out.append(t(20, y, ln, 19, 600, INK, "start")); y += 24
    out.append(p(f"M20 {y - 10} L380 {y - 10}", stroke=RULE, sw=1))
    out.append(f'<g transform="translate(0 {y - 76})">{body}</g>')
    out.append("</svg>")
    return "".join(out), y - 76  # deslocamento extra do título longo


def H_(base, title, wrap=30):
    return base + 24 * (len(wrap_bal(title, wrap)) - 1)


# ---------- plaina de bancada (frente à direita) ----------
PLAINA = ('<path d="M0 74 L0 60 Q12 51 25 55 L220 55 Q240 55 240 68 L240 74 Z" fill="#a8b4b5" stroke="#34463d" stroke-width="2"/>'
          '<path d="M70 55 Q48 25 65 9 Q77 -1 83 16 L100 51 Z" fill="#c4a079" stroke="#34463d" stroke-width="2"/>'
          '<path d="M180 55 Q168 42 174 24 Q181 13 194 24 L198 55 Z" fill="#c4a079" stroke="#34463d" stroke-width="2"/>'
          '<path d="M117 69 L86 20 L99 13 L136 69 Z" fill="#a8b4b5" stroke="#34463d" stroke-width="2"/>')


def plaina_bancada(x0, yb, L):
    """Plaina de bancada de perfil, comprimento L, base em yb, frente à direita."""
    h = 16
    body = p(f"M{x0} {yb} L{x0} {yb-h+4} Q{x0+5} {yb-h} {x0+14} {yb-h} L{x0+L-12} {yb-h} Q{x0+L} {yb-h} {x0+L} {yb-h+7} L{x0+L} {yb} Z", fill=STEEL)
    xm = x0 + 0.56 * L  # boca
    # ferro inclinado a 45°, topo para trás (esquerda)
    blade = p(f"M{xm:.1f} {yb-2} L{xm-40:.1f} {yb-46} L{xm-31:.1f} {yb-53} L{xm+11:.1f} {yb-2} Z", fill=STEEL)
    xt = xm - 62
    tote = p(f"M{xt+30:.1f} {yb-h} Q{xt+6:.1f} {yb-h-24} {xt+14:.1f} {yb-h-38} Q{xt+22:.1f} {yb-h-47} {xt+30:.1f} {yb-h-34} L{xt+46:.1f} {yb-h-3} Z", fill=WOOD)
    xk = x0 + L - 34
    knob = p(f"M{xk:.1f} {yb-h} Q{xk-6:.1f} {yb-h-12} {xk:.1f} {yb-h-22} Q{xk+8:.1f} {yb-h-28} {xk+15:.1f} {yb-h-20} L{xk+16:.1f} {yb-h} Z", fill=WOOD)
    return body + tote + knob + blade


def plaina_bloco(x0, yb, L):
    h = 14
    body = p(f"M{x0} {yb} L{x0} {yb-h+3} Q{x0+3} {yb-h-4} {x0+18} {yb-h-6} L{x0+L-22} {yb-h-6} Q{x0+L-4} {yb-h-4} {x0+L} {yb-h+3} L{x0+L} {yb} Z", fill=STEEL)
    xm = x0 + 0.66 * L
    # ferro de bisel para cima, deitado (~20°), topo para trás
    blade = p(f"M{xm:.1f} {yb-2} L{xm-62:.1f} {yb-25} L{xm-59:.1f} {yb-32} L{xm+4:.1f} {yb-9} Z", fill=STEEL)
    cap = p(f"M{xm-52:.1f} {yb-27} Q{xm-40:.1f} {yb-46} {xm-14:.1f} {yb-26} Z", fill="#c3c8c9")
    return body + blade + cap


# ---------------- D1 ----------------
def d16_altura_facas():
    title = "A mesa de saída como referência"
    b = []
    # mesa de saída (esquerda, mais alta) e de entrada (direita, mais baixa)
    b.append(r(20, 150, 138, 30))
    b.append(r(242, 170, 138, 30))
    b.append(c(200, 200, 48, fill=CREAM))
    # três facas a 120°
    for ang in (0, 120, 240):
        b.append(f'<g transform="rotate({ang} 200 200)">' + r(195, 150, 10, 24, fill=STEEL, sw=1.6, rx=1) + "</g>")
    b.append(p("M158 150 L242 150", stroke=GREEN, sw=2, extra=' stroke-dasharray="6 5"'))
    b.append(p("M200 148 L200 108", stroke=GREEN, sw=1.5))
    b.append(t(200, 86, "Fio da faca no ponto mais alto", 15))
    b.append(t(200, 102, "do giro, rente à mesa de saída", 15))
    b.append(t(89, 204, "Mesa de saída", 15))
    b.append(t(311, 224, "Mesa de entrada", 15))
    b.append(t(311, 241, "(mais baixa)", 13, fill=GREEN))
    b.append(seta(330, 133, 262, 133, sw=2))
    b.append(t(354, 128, "peça", 13, anchor="middle", fill=GREEN))
    b.append(t(200, 285, "Igual nas duas pontas da faca", 15, 600))
    b.append(t(200, 304, "e igual nas três facas", 15, 600))
    H = H_(330, title)
    svg, _ = frame(title, H, "".join(b))
    return svg


# ---------------- D2 ----------------
def d01_retorno():
    title = "Retorno elástico da madeira"
    b = []
    b.append(p("M60 175 Q200 75 340 175", stroke=WOOD, sw=24))
    b.append(p("M60 175 Q200 75 340 175", stroke=INK, sw=2))
    b.append(t(200, 214, "1 · Curva presa na forma", 15, 600))
    b.append(linha_div(236))
    b.append(p("M60 345 Q200 275 340 345", stroke=WOOD, sw=24))
    b.append(p("M60 345 Q200 245 340 345", stroke=GREEN, sw=2, extra=' stroke-dasharray="7 5"'))
    b.append(seta(200, 284, 200, 306, sw=2.5))
    b.append(t(200, 384, "2 · Depois de solta, a curva abre", 15, 600))
    b.append(t(200, 403, "tracejado: a curva da forma", 13, fill=GREEN))
    H = H_(425, title)
    return frame(title, H, "".join(b))[0]


# ---------------- D3 ----------------
def d02_laminacao():
    title = "Laminação empilhada e curvada"
    b = []
    for i in range(4):
        y = 110 + 16 * i
        b.append(r(24, y, 130, 13, fill=WOOD))
        b.append(p(f"M30 {y+6.5} L148 {y+6.5}", stroke=WOOD_LINE, sw=0.9))
    b.append(seta(166, 140, 206, 140))
    b.append('<clipPath id="sf02c"><path d="M216 174 Q290 82 376 148 L376 174 Z"/></clipPath>')
    b.append('<g clip-path="url(#sf02c)">' + "".join(r(214, 110 + 16 * i, 164, 16, fill=WOOD, sw=1, rx=0) for i in range(4)) + "</g>")
    b.append(p("M216 174 Q290 82 376 148 L376 174 Z", sw=2))
    b.append(t(200, 208, "1 · Camadas retas, coladas", 15, 600))
    b.append(t(200, 226, "e depois esculpidas", 15, 600))
    b.append(linha_div(246))
    # forma + tiras finas
    b.append(p("M50 352 Q200 272 350 352 L350 372 L50 372 Z", fill=CREAM))
    for i, col in enumerate((WOOD_LINE, WOOD, WOOD_LINE, WOOD)):
        o = 4 + 6 * i
        b.append(p(f"M50 {352-o} Q200 {272-o} 350 {352-o}", stroke=col, sw=6, extra=' stroke-linecap="butt"'))
    b.append(t(200, 366, "forma", 13, fill=GREEN))
    b.append(t(200, 404, "2 · Tiras finas coladas sobre", 15, 600))
    b.append(t(200, 422, "uma forma, na bolsa de vácuo", 15, 600))
    H = H_(446, title)
    return frame(title, H, "".join(b))[0]


# ---------------- D4 ----------------
def d03_cabeceira():
    title = "Movimento do tampo e fixação da cabeceira"
    b = []
    b.append(r(30, 104, 340, 130, fill=WOOD))
    for x in range(42, 370, 14):
        b.append(p(f"M{x} 108 L{x} 230", stroke=WOOD_LINE, sw=1, extra=' opacity=".6"'))
    b.append(r(30, 234, 340, 38, fill=CREAM))
    # zona colada (hachurada) na ponta esquerda
    b.append('<clipPath id="sf03c"><rect x="31" y="235" width="62" height="36"/></clipPath>')
    b.append('<g clip-path="url(#sf03c)">' + "".join(p(f"M{x} 271 L{x+36} 235", stroke=RED, sw=1.6) for x in range(0, 110, 9)) + "</g>")
    # furos oblongos, mais longos longe da ponta colada
    for cx, ln in ((150, 26), (240, 36), (325, 46)):
        b.append(r(cx - ln / 2, 246, ln, 14, fill=BG, rx=7))
        b.append(c(cx, 253, 5.5, fill=GREEN))
    b.append(seta(76, 192, 345, 192))
    b.append(t(210, 150, "o tampo trabalha a partir", 15))
    b.append(t(210, 169, "da ponta colada", 15))
    b.append(t(62, 296, "cola só", 13, fill=RED))
    b.append(t(62, 312, "nesta ponta", 13, fill=RED))
    b.append(t(240, 296, "parafusos em furos oblongos", 13, fill=GREEN))
    b.append(t(200, 346, "Cabeceira presa sem travar o tampo,", 15, 600))
    b.append(t(200, 365, "que trabalha com a umidade", 15, 600))
    H = H_(390, title)
    return frame(title, H, "".join(b))[0]


# ---------------- D5 ----------------
def d04_plainas_usos():
    title = "Três plainas, três funções"
    b = []
    # comprimentos em proporção aproximada: nº 5 ≈ 35 cm, nº 4 ≈ 24 cm, bloco ≈ 16 cm (1 px ≈ 1 mm)
    linhas = [("Nº 5 · jack", "desbastar, desempenar bordas", "e superfícies maiores", 350, "b"),
              ("Nº 4 · de alisar", "acabamento", "", 240, "b"),
              ("Plaina de topo", "chanfros, cantos e", "madeira de topo", 160, "k")]
    y = 108
    for nome, l1, l2, L, tipo in linhas:
        x0 = 25
        b.append(plaina_bancada(x0, y + 62, L) if tipo == "b" else plaina_bloco(x0, y + 62, L))
        b.append(t(x0, y + 86, nome, 16, 600, anchor="start"))
        b.append(t(x0, y + 104, l1, 14, anchor="start"))
        if l2:
            b.append(t(x0, y + 120, l2, 14, anchor="start"))
        y += 142
    b.append(t(375, 102, "frente →", 12, fill=GREEN, anchor="end"))
    H = H_(y + 4, title)
    return frame(title, H, "".join(b))[0]


# ---------------- D6 ----------------
def d05_sola():
    title = "Três regiões de referência da sola"
    b = []
    b.append(f'<g transform="translate(32 96) scale(1.4)">{PLAINA}</g>')
    yb = 96 + 74 * 1.4
    b.append(p(f"M32 {yb+6:.0f} L368 {yb+6:.0f}", stroke=GREEN, sw=3))
    xs = [(32 + 6, "Traseira"), (32 + 128 * 1.4, "Boca"), (368 - 6, "Frente")]
    for x, lab in xs:
        b.append(c(x, yb, 6))
        b.append(t(x, yb + 32, lab, 15, anchor="start" if lab == "Traseira" else ("end" if lab == "Frente" else "middle")))
    b.append(t(200, yb + 74, "As três precisam tocar", 15, 600))
    b.append(t(200, yb + 93, "o mesmo plano", 15, 600))
    H = H_(int(yb + 118), title)
    return frame(title, H, "".join(b))[0]


# ---------------- D7 ----------------
def _rot(ang, cx, cy):
    a = math.radians(ang)
    def f(x, y):
        return (cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a))
    return f

def d06_contra_ferro():
    title = "Assentamento do contra-ferro"
    b = []
    ANG = -15
    # ---------- 1 · visão geral: o contra-ferro é curvo ----------
    cx, cy = 200, 150
    P = _rot(ANG, cx, cy)
    g = []
    # ferro (bisel para baixo, fio à esquerda)
    g.append(p("M-150 0 L160 0 L160 11 L-128 11 Z", fill=STEEL))
    # contra-ferro: assenta atrás, sobe e desce até encostar perto do fio
    g.append(p("M145 0 L60 0 C20 0 -30 -24 -80 -19 C-108 -16 -122 -6 -127 0 L-137 0 "
               "L-134 -6 C-121 -12 -108 -22 -80 -25 C-30 -31 20 -6 60 -6 L145 -6 Z", fill="#7fa08b"))
    g.append(c(108, -3, 3.2, fill=INK, stroke=INK, sw=1))
    b.append(f'<g transform="translate({cx} {cy}) rotate({ANG})">' + "".join(g) + "</g>")
    # círculo do detalhe na ponta
    tx, ty = P(-136, -2)
    b.append(c(tx, ty, 16, fill="none", stroke=RED, sw=1.8))
    # rótulos
    fx, fy = P(150, 11); b.append(p(f"M{fx:.0f} {fy:.0f} L346 146", stroke=GREEN, sw=1.2)); b.append(t(350, 162, "ferro", 14, anchor="end"))
    sx, sy = P(108, -3); b.append(p(f"M{sx:.0f} {sy:.0f} L296 98", stroke=GREEN, sw=1.2)); b.append(t(296, 92, "parafuso: assenta aqui", 13, anchor="middle"))
    hx, hy = P(-40, -28); b.append(p(f"M{hx:.0f} {hy:.0f} L140 104", stroke=GREEN, sw=1.2)); b.append(t(140, 98, "sobe…", 13, anchor="middle"))
    b.append(t(tx + 22, ty + 26, "…e desce até encostar", 13, anchor="start"))
    b.append(t(tx + 22, ty + 42, "no ferro, perto do fio", 13, anchor="start"))
    b.append(t(200, 268, "1 · O contra-ferro é curvo: sobe e desce,", 15, 600))
    b.append(t(200, 287, "e a pressão da ponta estabiliza o ferro", 15, 600))
    b.append(linha_div(306))

    # ---------- 2 · a ponta vista de perto (lupa) ----------
    def lupa(cx, cy, ok, cid):
        R = 78
        q = []
        q.append(f'<clipPath id="{cid}"><circle cx="{cx}" cy="{cy}" r="{R}"/></clipPath>')
        h = []
        # ferro: face de cima é o eixo x; bisel embaixo, fio à esquerda
        h.append(p("M-62 0 L140 0 L140 34 L-20 34 Z", fill=STEEL))
        if ok:
            ponta = ("M-34 0 L-18 0 C14 -2 46 -24 90 -66 L76 -82 C36 -42 6 -20 -28 -17 Z")
            h.append(p(ponta, fill="#7fa08b"))
            # apara bate na frente da ponta e sobe
            h.append(p("M-60 -3 L-40 -6 Q-30 -12 -32 -30 Q-36 -50 -58 -54", stroke=WOOD, sw=6))
        else:
            ponta = ("M-34 -14 L-18 0 C14 -2 46 -24 90 -66 L76 -82 C36 -42 6 -20 -30 -25 Z")
            h.append(p(ponta, fill="#7fa08b"))
            h.append(p("M-34 0 L-34 -14 L-18 0 Z", fill="#fbe3dc", stroke=RED, sw=1.6))
            # apara entra na fresta
            h.append(p("M-64 -3 L-24 -3", stroke=WOOD, sw=4))
        q.append(f'<g clip-path="url(#{cid})"><rect x="{cx-R}" y="{cy-R}" width="{2*R}" height="{2*R}" fill="{BG}"/>'
                 f'<g transform="translate({cx} {cy+12}) rotate(-14)">' + "".join(h) + "</g></g>")
        q.append(c(cx, cy, R, fill="none", stroke=RED if not ok else GREEN, sw=2.2))
        return "".join(q)

    b.append(lupa(104, 400, True, "sf06a"))
    b.append(lupa(296, 400, False, "sf06b"))
    b.append(t(104, 500, "Certo: encosta em", 14, 600, GREEN))
    b.append(t(104, 518, "toda a espessura", 14, 600, GREEN))
    b.append(t(104, 536, "a apara bate e sobe", 13, fill=GREEN))
    b.append(t(296, 500, "Errado: ângulo da ponta", 14, 600, RED))
    b.append(t(296, 518, "fora, encosta só em parte", 14, 600, RED))
    b.append(t(296, 536, "a apara entra na fresta", 13, fill=RED))
    b.append(t(200, 568, "2 · A ponta vista de perto (ampliada)", 15, 600))
    H = H_(592, title)
    return frame(title, H, "".join(b))[0]


# ---------------- D8 ----------------
def d07_inspecao():
    title = "Pontos críticos de uma plaina usada"
    b = []
    s = 1.45
    ox, oy = 26, 120
    b.append(f'<g transform="translate({ox} {oy}) scale({s})">{PLAINA}</g>')
    P = lambda x, y: (ox + x * s, oy + y * s)
    tx, ty = P(70, 25); kx, ky = P(186, 30); fx, fy = P(108, 35); mx, my = P(128, 72)
    b.append(p(f"M{tx:.0f} {ty:.0f} L70 98", stroke=GREEN, sw=1.5)); b.append(t(70, 92, "Punho de trás", 14))
    b.append(p(f"M{kx:.0f} {ky:.0f} L330 98", stroke=GREEN, sw=1.5)); b.append(t(330, 92, "Punho da frente", 14))
    b.append(p(f"M{fx:.0f} {fy:.0f} L200 72", stroke=GREEN, sw=1.5)); b.append(t(200, 66, "Ferro e frog", 14))
    b.append(c(mx, my, 17, fill="none", stroke=RED))
    b.append(p(f"M{mx-6:.0f} {my-9:.0f} l7 -8 l-3 -8 l7 -8", stroke=RED, sw=3))
    b.append(p(f"M{mx:.0f} {my+18:.0f} L{mx:.0f} {my+34:.0f}", stroke=GREEN, sw=1.5))
    b.append(t(mx, my + 52, "Trinca na lateral, junto à boca", 15))
    b.append(t(200, my + 92, "Trincas primeiro: o corpo é de ferro", 14, fill=RED))
    b.append(t(200, my + 110, "fundido, difícil de soldar", 14, fill=RED))
    H = H_(int(my + 134), title)
    return frame(title, H, "".join(b))[0]


# ---------------- D9 ----------------
def d08_pecas():
    title = "Componentes para desmontagem"
    b = []
    cells = []
    # linha 1
    cells.append((67, "Corpo", r(22, 146, 90, 18) + r(30, 126, 74, 20)))
    cells.append((200, "Frog", p("M170 164 L232 164 L232 102 Z", fill=STEEL)))
    cells.append((333, "Ferro", r(310, 98, 46, 68) + r(326, 108, 14, 36, fill=BG)))
    # linha 2
    cells.append((133, "Contra-ferro", r(110, 232, 46, 68) + c(133, 262, 7, fill=BG)))
    cells.append((267, "Capa", r(244, 232, 46, 68) + c(267, 252, 7, fill=BG) + p("M254 292 L280 292", sw=4)))
    for x, lab, g in cells:
        b.append(g)
    for x, lab, g in cells:
        b.append(t(x, 196 if lab in ("Corpo", "Frog", "Ferro") else 330, lab, 15))
    b.append(t(200, 372, "Separe e identifique as peças", 15, 600))
    b.append(t(200, 391, "antes da limpeza", 15, 600))
    H = H_(414, title)
    return frame(title, H, "".join(b))[0]


# ---------------- D10 ----------------
def d09_restauro():
    title = "Sequência de restauração"
    b = []
    etapas = [("1", "Desmontar", "e identificar as peças"), ("2", "Limpar", "separando os metais"),
              ("3", "Conferir", "sola e ferro"), ("4", "Proteger", "e remontar")]
    y = 100
    for i, (n, a, s) in enumerate(etapas):
        b.append(r(30, y, 340, 62, fill=CREAM, stroke=RULE, rx=9))
        b.append(t(62, y + 41, n, 26, 600, GREEN))
        b.append(t(96, y + 28, a, 17, 600, anchor="start"))
        b.append(t(96, y + 48, s, 14, anchor="start"))
        if i < 3:
            b.append(seta(200, y + 64, 200, y + 82, sw=2.2, head=7))
        y += 86
    H = H_(y + 4, title)
    return frame(title, H, "".join(b))[0]


# ---------------- D11 ----------------
def d10_angulos():
    title = "O ângulo de corte muda com o bisel"
    b = []
    rows = [("12° + 25°", "37° de corte", "M45 220 L172.16 192.97 L164.16 175.97 L80.94 192.92 Z", "M45 220 L80.94 192.92"),
            ("12° + 33°", "45° de corte", "M45 220 L172.16 192.97 L164.16 175.97 L76.82 188.18 Z", "M45 220 L76.82 188.18"),
            ("12° + 38°", "50° de corte", "M45 220 L172.16 192.97 L164.16 175.97 L73.93 185.53 Z", "M45 220 L73.93 185.53")]
    y0 = -92
    for soma, res, corpo, fio in rows:
        g = p("M30 220 L205 220", stroke=GREEN) + p(corpo, fill=STEEL) + p(fio, stroke=RED, sw=3)
        b.append(f'<g transform="translate(0 {y0})">{g}</g>')
        b.append(t(370, y0 + 196, soma, 17, anchor="end"))
        b.append(t(370, y0 + 218, res, 17, 600, anchor="end"))
        y0 += 92
    b.append(t(30, 412, "base da plaina a 12° · em vermelho, o bisel", 13, fill=GREEN, anchor="start"))
    H = H_(436, title)
    return frame(title, H, "".join(b))[0]


# ---------------- D12 ----------------
def d11_fibras():
    title = "Fibra longitudinal e madeira de topo"
    b = []
    b.append(r(40, 104, 320, 90, fill=WOOD))
    for y in range(112, 192, 10):
        b.append(p(f"M47 {y} L353 {y}", stroke=WOOD_LINE, sw=0.9))
    b.append(seta(80, 149, 320, 149))
    b.append(t(200, 222, "1 · Ao longo das fibras: corte fácil", 15, 600))
    b.append(linha_div(242))
    b.append(r(40, 262, 320, 90, fill=WOOD))
    for yy in range(276, 350, 22):
        for xx in range(52, 350, 22):
            b.append(p(f"M{xx} {yy} q7 -7 14 0 q-7 7 -14 0", stroke="#956c46", sw=1.3))
    b.append(seta(80, 307, 320, 307))
    b.append(t(200, 380, "2 · Madeira de topo: as fibras", 15, 600))
    b.append(t(200, 399, "são cortadas de frente", 15, 600))
    H = H_(422, title)
    return frame(title, H, "".join(b))[0]


# ---------------- D13 ----------------
def d12_cantos():
    title = "A diferença está nos cantos"
    b = []
    b.append(r(120, 100, 160, 92))
    b.append(p("M120 192 L280 192", stroke=RED, sw=4))
    b.append(t(200, 220, "Formão: fio reto, cantos vivos", 15, 600))
    b.append(p("M60 252 L120 252 L120 244 L200 244 L200 252 L260 252 L260 244 L340 244", stroke=WOOD_LINE, sw=2.5))
    b.append(t(200, 274, "numa plaina, cantos vivos deixariam degraus", 13, fill=RED))
    b.append(linha_div(296))
    b.append(p("M120 316 L280 316 L280 398 Q280 408 268 408 L132 408 Q120 408 120 398 Z", fill=STEEL))
    b.append(p("M120 398 Q120 408 132 408 L268 408 Q280 408 280 398", stroke=RED, sw=4))
    b.append(t(200, 436, "Ferro de plaina: fio reto,", 15, 600))
    b.append(t(200, 455, "cantos levemente arredondados", 15, 600))
    b.append(p("M60 486 Q90 480 120 486 Q150 480 180 486 Q210 480 240 486 Q270 480 300 486 Q320 482 340 486", stroke=WOOD_LINE, sw=2.5))
    b.append(t(200, 508, "as passadas se emendam sem degrau", 13, fill=GREEN))
    H = H_(530, title)
    return frame(title, H, "".join(b))[0]


# ---------------- D14 ----------------
def d13_apara():
    title = "Como se forma a apara"
    b = []
    b.append(r(20, 200, 360, 54, fill=WOOD))
    for y in range(208, 252, 10):
        b.append(p(f"M27 {y} L373 {y}", stroke=WOOD_LINE, sw=0.9))
    b.append(r(24, 176, 126, 24))     # sola atrás do ferro
    b.append(r(192, 176, 184, 24))    # sola à frente da boca
    b.append(p("M159 206 L69 102 L86 90 L182 185 Z", fill=STEEL))
    b.append(p("M159 206 Q185 177 176 147 Q163 115 131 129", stroke=WOOD, sw=8))
    b.append(seta(256, 112, 368, 112))
    b.append(t(312, 100, "avanço", 14, fill=GREEN))
    b.append(t(222, 140, "apara", 15)); b.append(p("M206 136 L181 146", stroke=GREEN, sw=1.5))
    b.append(t(40, 88, "ferro", 15, anchor="start"))
    b.append(t(87, 168, "sola", 13, fill=GREEN))
    b.append(t(284, 168, "sola", 13, fill=GREEN))
    b.append(t(200, 284, "O fio levanta a apara, que sobe", 15, 600))
    b.append(t(200, 303, "pela boca, logo à frente dele", 15, 600))
    H = H_(326, title)
    return frame(title, H, "".join(b))[0]


# ---------------- D15 ----------------
def d14_esquadro():
    title = "Mesa a 90° em relação à lâmina"
    b = []
    # 1 · vista de frente: lâmina vista de lado (fina), esquadro encostado na lateral
    b.append(r(30, 220, 340, 22))
    b.append(r(186, 96, 7, 124, rx=1))
    b.append(p("M200 220 L200 128 L216 128 L216 204 L330 204 L330 220 Z", fill=CREAM))
    b.append(p("M216 186 L232 186 L232 204", stroke=GREEN, sw=3))
    b.append(t(270, 172, "90°", 22, 600))
    b.append(t(60, 210, "mesa", 14, fill=GREEN, anchor="start"))
    b.append(t(176, 110, "lâmina", 14, anchor="end"))
    b.append(t(176, 127, "(de frente)", 13, fill=GREEN, anchor="end"))
    b.append(t(345, 196, "esquadro", 14, anchor="end"))
    b.append(t(200, 270, "1 · De frente: o esquadro na mesa", 15, 600))
    b.append(t(200, 289, "e encostado na lateral da lâmina", 15, 600))
    b.append(linha_div(310))
    # 2 · vista de cima: encostar na parte lisa, fora dos dentes
    b.append(r(150, 340, 100, 70, fill="#e4e6e3", stroke=RULE, rx=4))       # mesa vista de cima
    b.append(r(196, 330, 6, 96, rx=1))                                         # lâmina (frente embaixo)
    b.append(p("M193 426 l3 6 l3 -6 l3 6 l3 -6 l3 6", stroke=INK, sw=1.6))     # dentes travados
    b.append(r(202, 340, 70, 9, fill=CREAM, rx=1))                             # lâmina do esquadro
    b.append(t(282, 348, "esquadro", 13, anchor="start"))
    b.append(t(140, 432, "dentes", 13, fill=RED, anchor="end"))
    b.append(t(140, 448, "(frente)", 13, fill=RED, anchor="end"))
    b.append(t(200, 476, "2 · De cima: encoste na parte lisa,", 15, 600))
    b.append(t(200, 495, "atrás do vão dos dentes", 15, 600))
    H = H_(518, title)
    return frame(title, H, "".join(b))[0]


# ---------------- D16 ----------------
def d18_riscos():
    title = "Cada grão apaga os riscos anteriores"
    b = []
    rows = [("Grão 80", "riscos fundos do desbaste", [(4.0, 1.0, 14)]),
            ("Grão 120", "apaga os riscos do 80", [(2.2, 0.9, 8)]),
            ("Grão 180", "apaga os riscos do 120", [(1.2, 0.8, 5)])]
    y = 100
    for i, (g, s, spec) in enumerate(rows):
        b.append(r(30, y, 180, 70, fill=CREAM))
        sw, op, step = spec[0]
        yy = y + 8
        while yy < y + 66:
            b.append(p(f"M38 {yy} L202 {yy}", stroke=WOOD_LINE, sw=sw, extra=f' opacity="{op}"'))
            yy += step
        b.append(t(226, y + 32, g, 17, 600, anchor="start"))
        b.append(t(226, y + 52, s, 13, anchor="start"))
        if i < 2:
            b.append(seta(120, y + 74, 120, y + 94, sw=2.2, head=7))
        y += 98
    b.append(t(200, y + 6, "Sequência segura: 80 · 120 · 180 · 220", 14, 600, GREEN))
    H = H_(y + 30, title)
    return frame(title, H, "".join(b))[0]


# ---------------- D17 ----------------
def d17_formao():
    title = "O encontro das costas com o bisel"
    b = []
    b.append(p("M24 118 L270 118 L360 180 L24 180 Z", fill=STEEL))
    b.append(p("M270 118 L360 180", stroke=RED, sw=3))
    b.append(p("M300 180 A60 60 0 0 0 310 150", stroke=GREEN, sw=1.5))
    b.append(t(292, 166, "25° a 30°", 13, fill=GREEN, anchor="end"))
    b.append(p("M318 142 L350 104", stroke=GREEN, sw=1.5)); b.append(t(352, 98, "bisel", 15, anchor="middle"))
    b.append(p("M360 182 L360 214", stroke=GREEN, sw=1.5)); b.append(t(360, 232, "fio", 15, anchor="end"))
    b.append(p("M120 182 L120 214", stroke=GREEN, sw=1.5)); b.append(t(120, 232, "costas planas", 15))
    b.append(t(200, 270, "O fio nasce onde as duas", 15, 600))
    b.append(t(200, 289, "superfícies se encontram", 15, 600))
    b.append(t(200, 310, "perfil lateral · ângulo ampliado", 13, fill=GREEN))
    H = H_(332, title)
    return frame(title, H, "".join(b))[0]


# ---------------- D18 ----------------
def d15_lingueta():
    title = "Da lingueta oculta ao enxerto circular"
    JEQ = "#d2a887"; MAC = "#7d4636"; PER = "#c9a46a"
    b = []

    def tabua(y0):
        g = r(30, y0, 340, 34, fill=JEQ, rx=2) + r(30, y0 + 34, 340, 34, fill=MAC, rx=0) + r(30, y0 + 68, 340, 34, fill=PER, rx=2)
        return g

    # 1 · a lingueta escondida, ao longo da junta jequitibá/maçaranduba
    b.append(tabua(100))
    b.append(r(48, 128, 304, 12, fill="none", stroke=PALE, sw=2, rx=1, extra=' stroke-dasharray="6 4"'))
    b.append(t(38, 121, "lingueta de caixeta, na junta", 12, 600, "#3a2a20", "start"))
    b.append(t(362, 121, "jequitibá", 11, fill="#3a2a20", anchor="end"))
    b.append(t(362, 160, "maçaranduba", 11, fill="#f3e6dc", anchor="end"))
    b.append(t(362, 194, "peroba", 11, fill="#3a2a20", anchor="end"))
    b.append(c(250, 148, 4, fill="#1e120d", stroke="#1e120d", sw=1))
    b.append(t(200, 228, "1 · O furo escuro na maçaranduba", 15, 600))
    b.append(t(200, 247, "era a lingueta clara por baixo", 15, 600))
    b.append(linha_div(268))
    # 2 · o conserto: furo redondo de 35 mm + tarugo
    b.append(tabua(288))
    b.append(r(48, 316, 304, 12, fill="none", stroke=PALE, sw=2, rx=1, extra=' stroke-dasharray="6 4"'))
    b.append(c(250, 336, 24, fill="#9a6a4a", stroke="#faf8f3", sw=3))
    b.append(c(250, 336, 24, fill="none", stroke=INK, sw=1.5))
    b.append(t(200, 416, "2 · Furo de 35 mm com broca chata,", 15, 600))
    b.append(t(200, 435, "fechado com um tarugo", 15, 600))
    H = H_(458, title)
    return frame(title, H, "".join(b))[0]


DIAGRAMAS = {
    "16-altura-facas": d16_altura_facas,
    "01-retorno-elastico": d01_retorno,
    "02-laminacao": d02_laminacao,
    "03-cabeceira-tampo": d03_cabeceira,
    "04-plainas-usos": d04_plainas_usos,
    "05-sola-referencia": d05_sola,
    "06-contra-ferro": d06_contra_ferro,
    "07-inspecao-plaina": d07_inspecao,
    "08-pecas-plaina": d08_pecas,
    "09-restauro-fluxo": d09_restauro,
    "10-angulos-164": d10_angulos,
    "11-fibras": d11_fibras,
    "12-fio-formao-plaina": d12_cantos,
    "13-formacao-apara": d13_apara,
    "14-mesa-esquadro": d14_esquadro,
    "18-riscos-lixa": d18_riscos,
    "17-formao-perfil": d17_formao,
    "15-lingueta-enxerto": d15_lingueta,
}


if __name__ == "__main__":
    import json, os, re
    caminho = os.path.join(os.path.dirname(os.path.abspath(__file__)), "artigos.json")
    artigos = json.load(open(caminho, encoding="utf-8"))
    n = 0
    for a in artigos:
        def troca(m):
            global n
            k = re.search(r'data-sf-visual="([^"]+)"', m.group(0)).group(1)
            if k not in DIAGRAMAS:
                return m.group(0)
            n += 1
            return re.sub(r"<svg\b.*?</svg>", lambda _: DIAGRAMAS[k](), m.group(0), count=1, flags=re.S)
        a["corpo"] = re.sub(r'<figure class="diagrama sf-visual"[^>]*>.*?</figure>', troca, a["corpo"], flags=re.S)
    open(caminho, "w", encoding="utf-8").write(json.dumps(artigos, ensure_ascii=False, indent=1))
    print(n, "diagramas atualizados")
