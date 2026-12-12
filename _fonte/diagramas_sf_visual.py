# Diagramas "Biblioteca visual" (figure class="diagrama sf-visual"), da revisão
# visual de 6/12/2026: propostos pelo ChatGPT e redesenhados em pé (400 px de
# largura) para leitura no celular. Cada figura em _fonte/artigos.json tem
# data-sf-visual="<chave>"; a função da chave desenha o <svg>.
#
# Para mudar um diagrama: edite a função abaixo e rode, na raiz do repositório,
#   python3 _fonte/diagramas_sf_visual.py && python3 _fonte/gerar.py
# O script troca só o <svg> dessas figuras; legendas e textos ficam como estão.
# Cada função devolve o <svg> completo. Chave = data-sf-visual.
import math, re, textwrap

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


# ---------- Identidade Carvalho e Papel (Manual de Identidade Visual e Editorial v1.0, 8/12/2026) ----------
# OBRIGATÓRIO para todo diagrama novo: use frame_cp() e estes tokens direto na fonte, sem verde nem dourado.
# Fundo Papel; traço e texto em Grafite; rótulos e acentos em Nogueira; linhas e detalhes em Carvalho;
# divisórias e áreas leves em Areia; peças de madeira em Madeira clara / Nogueira; metal em Aço.
# Terracota fica reservada a medidas (cotas), ângulos e pontos críticos. Título em EB Garamond; o resto em Inter.
PAPEL = "#fcfbf7"; AREIA = "#e7d8bf"; CARVALHO = "#c6a477"; NOGUEIRA = "#806044"; GRAFITE = "#292923"
MADEIRA_CLARA = "#d6b68b"; ACO = "#cdd0cb"; TERRACOTA = "#a34e3c"
FONTE_SANS = "Inter Variable, Inter, Arial, sans-serif"
FONTE_SERIF = "EB Garamond Variable, EB Garamond, Georgia, serif"
# cores dos auxiliares antigos (t, p, r, c, seta) → tokens da paleta
CP_MAPA = {INK: GRAFITE, GREEN: NOGUEIRA, RED: TERRACOTA, BG: PAPEL, RULE: AREIA, STEEL: ACO,
           WOOD: MADEIRA_CLARA, WOOD_LINE: CARVALHO, CREAM: AREIA, PALE: AREIA}


def cp_cores(svg):
    """Troca as cores antigas dos auxiliares pelos tokens Carvalho e Papel."""
    return re.sub(r'(fill|stroke)="(#[0-9a-fA-F]{6})"', lambda m: f'{m.group(1)}="{CP_MAPA.get(m.group(2).lower(), m.group(2))}"', svg)


def frame_cp(title, H, body, wrap=30, nota=None):
    """Quadro da Biblioteca visual na identidade Carvalho e Papel (mesma diagramação de frame()).
    'nota' sai à direita da marca: use nota="sem escala" nos esquemas novos que não seguem uma escala
    declarada (manual, seção 8). Os do martelo ficaram sem a nota para não mudar o texto publicado."""
    linhas = wrap_bal(title, wrap)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="{FONTE_SANS}" role="img" aria-label="{esc(title)}">',
           f'<rect width="{W}" height="{H}" rx="8" fill="{PAPEL}"/>',
           t(20, 26, "SERRAS & FORMAS  /  BIBLIOTECA VISUAL", 10.5, 600, NOGUEIRA, "start")]
    if nota:
        out.append(t(380, 26, nota, 10.5, 400, NOGUEIRA, "end"))
    y = 52
    for ln in linhas:
        out.append(f'<text x="20" y="{y}" text-anchor="start" font-size="22" font-weight="500" fill="{GRAFITE}" font-family="{FONTE_SERIF}">{esc(ln)}</text>')
        y += 24
    out.append(p(f"M20 {y - 10} L380 {y - 10}", stroke=AREIA, sw=1))
    out.append(f'<g transform="translate(0 {y - 76})">{cp_cores(body)}</g>')
    out.append("</svg>")
    return "".join(out), y - 76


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



# ======================================================================
# Lote 5 (revisão de 6/12/2026): diagramas antigos de Projetos, Traduções
# e Formação redesenhados em pé. Chaves começam com "l5-".
# ======================================================================

def linha_tempo(title, itens, nota=None):
    """Linha do tempo vertical: (ano, nome, lugar), um por linha."""
    b = []
    y = 104
    passo = 56
    x_l = 112
    b.append(p(f"M{x_l} {y} L{x_l} {y + passo * (len(itens) - 1)}", stroke=RULE, sw=3))
    for ano, nome, lugar in itens:
        b.append(t(x_l - 18, y + 6, ano, 15, 600, GREEN, "end"))
        b.append(c(x_l, y, 7, fill=GREEN, stroke=BG, sw=2))
        b.append(t(x_l + 20, y - 1, nome, 16, 600, anchor="start"))
        b.append(t(x_l + 20, y + 18, lugar, 13.5, anchor="start"))
        y += passo
    y -= passo
    if nota:
        y += 30
        for ln in textwrap.wrap(nota, 46):
            y += 20
            b.append(t(20, y, ln, 13.5, fill=GREEN, anchor="start", italic=True))
    H = H_(y + 30, title)
    return frame(title, H, "".join(b))[0]


def caixa_lista(y, titulo, itens, rodape, fill=CREAM):
    h = 46 + 26 * len(itens) + 30
    g = r(20, y, 360, h, fill=fill, stroke=RULE, rx=9)
    g += t(36, y + 30, titulo, 17, 600, anchor="start")
    yy = y + 58
    for it in itens:
        g += c(42, yy - 5, 3.5, fill=GREEN, stroke=GREEN, sw=0)
        g += t(54, yy, it, 14.5, anchor="start")
        yy += 26
    g += t(36, yy + 8, rodape, 13.5, fill=GREEN, anchor="start", italic=True)
    return g, y + h


# ---------------- Pequena mesa ----------------
def l5_mesa_frente():
    title = "A mesa vista de frente"
    s = 5.6  # px por cm
    x0 = 46
    yt = 110  # topo do tampo
    b = []
    # tampo 50 x 2 cm
    b.append(r(x0, yt, 50 * s, 2 * s, fill=WOOD, stroke=WOOD_LINE, rx=1))
    # pernas 4 cm, recuadas 3 cm, até o chão (altura total 58 cm)
    yb = yt + 58 * s
    for xl in (x0 + 3 * s, x0 + 43 * s):
        b.append(r(xl, yt + 2 * s, 4 * s, 56 * s, fill=WOOD, stroke=WOOD_LINE, rx=1))
    # avental 8 cm entre as pernas
    b.append(r(x0 + 7 * s, yt + 2 * s, 36 * s, 8 * s, fill=CREAM, stroke=WOOD_LINE, rx=1))
    # espigas de 25 mm dentro das pernas, tracejadas
    for xa, xb in ((x0 + 7 * s - 2.5 * s, x0 + 7 * s), (x0 + 43 * s, x0 + 43 * s + 2.5 * s)):
        b.append(r(xa, yt + 3.5 * s, xb - xa, 5 * s, fill="none", stroke=RED, sw=1.6, rx=0, extra=' stroke-dasharray="4 3"'))
    # chão
    b.append(p(f"M30 {yb} L370 {yb}", stroke=RULE, sw=2))
    # cotas
    b.append(p(f"M{x0} {yt - 14} L{x0 + 50 * s} {yt - 14}", stroke=GREEN, sw=1.4))
    b.append(t(x0 + 25 * s, yt - 20, "tampo · 50 cm (40 cm de fundo)", 13.5, 600, GREEN))
    b.append(p(f"M{x0 + 50 * s + 14} {yt} L{x0 + 50 * s + 14} {yb}", stroke=GREEN, sw=1.4))
    b.append(t(x0 + 50 * s + 22, (yt + yb) / 2, "58 cm", 13.5, 600, GREEN, "start"))
    b.append(t(x0 + 25 * s, yt + 2 * s + 28, "avental · 8 cm", 13.5))
    b.append(t(x0 + 25 * s, yt + 150, "espigas de 25 mm,", 13.5, fill=RED))
    b.append(t(x0 + 25 * s, yt + 168, "tracejadas, dentro das pernas", 13.5, fill=RED))
    b.append(t(x0 + 5 * s, yb + 26, "perna · 4 × 4 cm", 13.5, anchor="start"))
    b.append(t(200, yb + 56, "vista de frente, sem escala exata", 13, fill=GREEN, italic=True))
    H = H_(yb + 80, title)
    return frame(title, H, "".join(b))[0]


def l5_mesa_diagonais():
    title = "Diagonais iguais: estrutura no esquadro"
    b = []
    y0 = 104 + 24  # título em duas linhas desloca o corpo; o frame já compensa
    # 1 · no esquadro
    x1, y1, w, h = 70, 112, 260, 190
    b.append(r(x1, y1, w, h, fill="none", stroke=WOOD_LINE, sw=10, rx=2))
    b.append(p(f"M{x1} {y1} L{x1 + w} {y1 + h}", stroke=GREEN, sw=2.2))
    b.append(p(f"M{x1 + w} {y1} L{x1} {y1 + h}", stroke=GREEN, sw=2.2, extra=' stroke-dasharray="7 5"'))
    b.append(t(200, y1 + h + 34, "1 · Diagonais iguais = no esquadro", 15, 600))
    b.append(linha_div(y1 + h + 56))
    # 2 · fora do esquadro (paralelogramo exagerado)
    y2 = y1 + h + 80
    d = 34
    b.append(p(f"M{x1 + d} {y2} L{x1 + w + d} {y2} L{x1 + w - d} {y2 + h} L{x1 - d} {y2 + h} Z", stroke=WOOD_LINE, sw=10))
    b.append(p(f"M{x1 + d} {y2} L{x1 + w - d} {y2 + h}", stroke=RED, sw=2.2))
    b.append(p(f"M{x1 + w + d} {y2} L{x1 - d} {y2 + h}", stroke=RED, sw=2.2, extra=' stroke-dasharray="7 5"'))
    b.append(t(200, y2 + h + 34, "2 · Diagonais diferentes = fora", 15, 600))
    b.append(t(200, y2 + h + 54, "do esquadro", 15, 600))
    b.append(t(200, y2 + h + 80, "vista de cima, distorção exagerada", 13, fill=GREEN, italic=True))
    H = H_(y2 + h + 104, title)
    return frame(title, H, "".join(b))[0]


def l5_mesa_botao():
    title = "Botões: o tampo preso e livre"
    b = []
    # 1 · corte: avental paralelo à fibra, folga no fundo do canal
    b.append(t(20, 104, "1 · Avental no sentido da fibra (corte)", 15, 600, anchor="start"))
    yt = 124
    b.append(r(20, yt, 360, 28, fill=WOOD, stroke=WOOD_LINE, rx=1))          # tampo
    b.append(t(30, yt + 19, "tampo", 13, 600, "#3a2a20", "start"))
    b.append(seta(250, yt + 14, 300, yt + 14, color=BG, sw=2))
    b.append(seta(250, yt + 14, 200, yt + 14, color=BG, sw=2))
    xa, wa = 60, 70                                                          # avental
    b.append(r(xa, yt + 32, wa, 150, fill=CREAM, stroke=WOOD_LINE, rx=1))
    b.append(t(xa + wa / 2, yt + 206, "avental", 13.5))
    # canal na face do avental, 10 mm abaixo do topo: 28 de fundo, 18 de altura
    yc = yt + 32 + 20
    xfundo = xa + wa - 28
    b.append(r(xfundo, yc, 28, 18, fill=BG, stroke=WOOD_LINE, sw=1.4, rx=0))
    # botão: corpo sob o tampo, língua no canal sem tocar o fundo
    xb = xa + wa + 4
    yb0 = yt + 28
    b.append(p(f"M{xb + 110} {yb0} L{xb + 110} {yb0 + 52} L{xb} {yb0 + 52} L{xb} {yc + 14} L{xfundo + 10} {yc + 14} L{xfundo + 10} {yc + 4} L{xb} {yc + 4} L{xb} {yb0} Z", fill=PALE, stroke=INK, sw=1.8))
    b.append(p(f"M{xb + 70} {yt + 6} L{xb + 70} {yb0 + 48}", stroke=INK, sw=1.6, extra=' stroke-dasharray="3 3"'))
    b.append(t(xb + 122, yb0 + 22, "botão parafusado", 13.5, anchor="start"))
    b.append(t(xb + 122, yb0 + 40, "no tampo", 13.5, anchor="start"))
    # folga: chamada para o vão entre a língua e o fundo
    b.append(p(f"M{xfundo + 5} {yc + 9} L{xfundo + 5} {yc + 30} L{xa + wa + 14} {yc + 76}", stroke=RED, sw=1.4))
    b.append(c(xfundo + 5, yc + 9, 2.5, fill=RED, stroke=RED, sw=0))
    b.append(t(xa + wa + 18, yc + 82, "folga de 2 a 3 mm no fundo", 13.5, 600, RED, "start"))
    b.append(t(xa + wa + 18, yc + 100, "do canal: o tampo anda para", 13.5, 600, RED, "start"))
    b.append(t(xa + wa + 18, yc + 118, "dentro e para fora", 13.5, 600, RED, "start"))
    b.append(linha_div(yt + 230))
    # 2 · vista do avental atravessado à fibra: o botão desliza ao longo do canal
    y2 = yt + 260
    b.append(t(20, y2, "2 · Avental atravessado à fibra (de frente)", 15, 600, anchor="start"))
    b.append(r(20, y2 + 20, 360, 70, fill=CREAM, stroke=WOOD_LINE, rx=1))
    b.append(p(f"M30 {y2 + 36} L370 {y2 + 36}", stroke=WOOD_LINE, sw=1.4, extra=' stroke-dasharray="5 4"'))
    b.append(r(170, y2 + 26, 60, 18, fill=PALE, stroke=INK, sw=1.8, rx=2))
    b.append(seta(240, y2 + 66, 300, y2 + 66, sw=2))
    b.append(seta(160, y2 + 66, 100, y2 + 66, sw=2))
    b.append(t(200, y2 + 122, "o botão desliza ao longo do canal", 15, 600))
    b.append(t(200, y2 + 142, "e pode ficar encostado no fundo", 15, 600))
    H = H_(y2 + 168, title)
    return frame(title, H, "".join(b))[0]


# ---------------- Tábuas de corte ----------------
def l5_tabua_face_topo():
    title = "Fibra de face e fibra de topo"
    b = []
    # 1 · face: fibras deitadas, faca corta de través
    y = 100
    b.append(r(40, y, 320, 90, fill=WOOD, stroke=WOOD_LINE, rx=3))
    for k in range(7):
        yy = y + 12 + k * 11
        b.append(p(f"M48 {yy} Q140 {yy - 4} 220 {yy} T352 {yy}", stroke=WOOD_LINE, sw=1.4))
    b.append(p(f"M190 {y - 30} L200 {y + 40}", stroke=STEEL, sw=7))
    b.append(t(200, y + 122, "1 · Fibra de face: a faca corta as fibras", 15, 600))
    b.append(t(200, y + 141, "de través e as marcas ficam", 15, 600))
    b.append(linha_div(y + 164))
    # 2 · topo: fibras em pé (anéis e poros), faca entra entre elas
    y2 = y + 196
    b.append(r(40, y2, 320, 90, fill=WOOD, stroke=WOOD_LINE, rx=3))
    for cx in range(60, 350, 26):
        for cy in range(int(y2 + 14), int(y2 + 86), 20):
            b.append(c(cx + (10 if (cy // 20) % 2 else 0), cy, 3.2, fill=WOOD_LINE, stroke=WOOD_LINE, sw=0))
    b.append(p(f"M196 {y2 - 30} L200 {y2 + 30}", stroke=STEEL, sw=7))
    b.append(t(200, y2 + 122, "2 · Fibra de topo: a faca entra entre", 15, 600))
    b.append(t(200, y2 + 141, "as fibras, que se fecham depois", 15, 600))
    H = H_(y2 + 168, title)
    return frame(title, H, "".join(b))[0]


def l5_tabua_estilos():
    title = "Cinco estilos, vistos de cima"
    b = []
    y = 100
    passo = 92
    nomes = [("Topo em xadrez", "quadrados de topo alternados"), ("Canaleta", "sulco que segura o caldo"),
             ("Borda viva e alça", "o contorno natural da tora"), ("Ilusão 3D", "cubos que parecem saltar"),
             ("Rio de resina", "duas tábuas e um rio no meio")]
    CLARA = "#d8bb93"; ESCURA = "#8a5a3c"; RESINA = "#9cc3c9"
    for i, (nome, sub) in enumerate(nomes):
        x0, w, h = 24, 130, 68
        if i == 0:
            b.append(r(x0, y, w, h, fill=CLARA, stroke=WOOD_LINE, rx=4))
            for gx in range(5):
                for gy in range(3):
                    if (gx + gy) % 2:
                        b.append(r(x0 + gx * 26, y + gy * 22.7, 26, 22.7, fill=ESCURA, stroke="none", sw=0, rx=0))
            b.append(r(x0, y, w, h, fill="none", stroke=WOOD_LINE, rx=4))
        elif i == 1:
            b.append(r(x0, y, w, h, fill=CLARA, stroke=WOOD_LINE, rx=6))
            b.append(r(x0 + 9, y + 9, w - 18, h - 18, fill="none", stroke=ESCURA, sw=3, rx=8))
        elif i == 2:
            b.append(p(f"M{x0} {y + 8} Q{x0 + 40} {y - 4} {x0 + 80} {y + 6} T{x0 + w} {y + 4} L{x0 + w} {y + h} L{x0} {y + h} Z", fill=CLARA, stroke=WOOD_LINE))
            b.append(p(f"M{x0} {y + 8} Q{x0 + 40} {y - 4} {x0 + 80} {y + 6} T{x0 + w} {y + 4}", stroke=ESCURA, sw=4))
            b.append(c(x0 + w - 20, y + 36, 7, fill=BG, stroke=WOOD_LINE, sw=1.6))
        elif i == 3:
            b.append(r(x0, y, w, h, fill=CLARA, stroke=WOOD_LINE, rx=4))
            for k in range(3):
                cx = x0 + 22 + k * 43; cy = y + 34
                b.append(p(f"M{cx} {cy - 22} L{cx + 19} {cy - 11} L{cx} {cy} L{cx - 19} {cy - 11} Z", fill=PALE, stroke=WOOD_LINE, sw=1))
                b.append(p(f"M{cx - 19} {cy - 11} L{cx} {cy} L{cx} {cy + 22} L{cx - 19} {cy + 11} Z", fill=ESCURA, stroke=WOOD_LINE, sw=1))
                b.append(p(f"M{cx + 19} {cy - 11} L{cx} {cy} L{cx} {cy + 22} L{cx + 19} {cy + 11} Z", fill=WOOD, stroke=WOOD_LINE, sw=1))
        else:
            b.append(r(x0, y, w, h, fill=CLARA, stroke=WOOD_LINE, rx=4))
            b.append(p(f"M{x0 + 50} {y} Q{x0 + 76} {y + 20} {x0 + 58} {y + 36} T{x0 + 72} {y + h} L{x0 + 86} {y + h} Q{x0 + 70} {y + 52} {x0 + 84} {y + 36} T{x0 + 70} {y} Z", fill=RESINA, stroke=WOOD_LINE, sw=1.2))
        b.append(t(176, y + 30, nome, 16, 600, anchor="start"))
        b.append(t(176, y + 52, sub, 13.5, anchor="start"))
        y += passo
    H = H_(y + 4, title)
    return frame(title, H, "".join(b))[0]


def l5_tabua_cuidados():
    title = "Quatro cuidados com a tábua"
    b = []
    itens = [("1", "Lavar à mão", "e nunca deixar de molho"), ("2", "Secar em pé", "para secar por igual dos dois lados"),
             ("3", "Reaplicar óleo", "sempre que a madeira parecer seca")]
    y = 92
    for n, a, s in itens:
        b.append(r(20, y, 360, 70, fill=CREAM, stroke=RULE, rx=9))
        b.append(c(48, y + 35, 16, fill=GREEN, stroke=GREEN, sw=0))
        b.append(t(48, y + 41, n, 17, 600, BG))
        b.append(t(78, y + 30, a, 17, 600, anchor="start"))
        b.append(t(78, y + 52, s, 14.5, anchor="start"))
        y += 84
    b.append(r(20, y, 360, 70, fill="#f3e2dc", stroke=RED, sw=1.5, rx=9))
    b.append(c(48, y + 35, 16, fill=RED, stroke=RED, sw=0))
    b.append(t(48, y + 41, "4", 17, 600, BG))
    b.append(t(78, y + 30, "Lava-louças, nunca", 17, 600, RED, "start"))
    b.append(t(78, y + 52, "calor e água demais trincam a madeira", 14.5, anchor="start"))
    H = H_(y + 96, title)
    return frame(title, H, "".join(b))[0]


# ---------------- Poltrona losango ----------------
def l5_poltrona_regras():
    title = "As regras da lateral"
    b = []
    # 1 · base x braço
    y = 104
    b.append(t(20, y, "1 · A base é o elemento mais longo", 15, 600, anchor="start"))
    b.append(r(20, y + 16, 300, 18, fill=WOOD, stroke=WOOD_LINE, rx=3))
    b.append(t(330, y + 30, "60 cm", 14, 600, GREEN, "start"))
    b.append(t(20, y + 68, "O braço é cerca de 40% mais curto", 15, 600, anchor="start"))
    b.append(r(20, y + 80, 180, 18, fill=WOOD, stroke=WOOD_LINE, rx=3))
    b.append(t(210, y + 94, "≈ 36 cm", 14, 600, GREEN, "start"))
    b.append(linha_div(y + 124))
    # 2 · ângulos: assento 5° para trás, encosto a 100° (inclinado para trás)
    y2 = y + 160
    b.append(t(20, y2, "2 · Assento e encosto (frente à esquerda)", 15, 600, anchor="start"))
    s = 3.0                # px por cm
    yc = y2 + 30 + 88 * s  # chão
    xf = 60                # frente do assento
    ya = yc - 38 * s       # assento a 38 cm
    prof = 46 * s
    a5 = math.radians(5)
    xr = xf + prof * math.cos(a5); yr = ya + prof * math.sin(a5)
    a_enc = math.radians(75)   # 180 - 5 - 100: o encosto deita 15° para trás
    ytop = yc - 88 * s
    L = (yr - ytop) / math.sin(a_enc)
    xt = xr + L * math.cos(a_enc)
    b.append(p(f"M24 {yc} L376 {yc}", stroke=RULE, sw=2))
    b.append(p(f"M{xf} {ya:.1f} L{xr:.1f} {yr:.1f}", stroke=WOOD_LINE, sw=8))
    b.append(p(f"M{xr:.1f} {yr:.1f} L{xt:.1f} {ytop:.1f}", stroke=WOOD_LINE, sw=8))
    rr = 30
    ax1 = xr - rr * math.cos(a5); ay1 = yr - rr * math.sin(a5)
    ax2 = xr + rr * math.cos(a_enc); ay2 = yr - rr * math.sin(a_enc)
    b.append(p(f"M{ax1:.1f} {ay1:.1f} A{rr} {rr} 0 0 1 {ax2:.1f} {ay2:.1f}", stroke=GREEN, sw=1.6))
    b.append(t(xr - 22, yr - 38, "100°", 14, 600, GREEN, "end"))
    b.append(t(xf, ya + 30, "assento 5° para trás", 13.5, fill=GREEN, anchor="start"))
    b.append(t(xt + 8, ytop + 16, "encosto", 13.5, fill=GREEN, anchor="start"))
    b.append(p(f"M36 {yc} L36 {ya:.1f}", stroke=GREEN, sw=1.2))
    b.append(t(42, ya - 16, "38 cm", 13.5, 600, GREEN, "start"))
    b.append(p(f"M366 {yc} L366 {ytop:.1f}", stroke=GREEN, sw=1.2))
    b.append(t(360, ytop + 16, "88 cm", 13.5, 600, GREEN, "end"))
    b.append(t(200, yc + 30, "esquema dos ângulos, não a silhueta final", 13, fill=GREEN, italic=True))
    H = H_(yc + 54, title)
    return frame(title, H, "".join(b))[0]


def l5_poltrona_frente():
    title = "A poltrona vista de frente"
    s = 3.8
    b = []
    yc = 104 + 88 * s       # chão
    xm = 200
    ya = yc - 38 * s
    yt = yc - 88 * s
    b.append(p(f"M30 {yc} L370 {yc}", stroke=RULE, sw=2))
    # encosto 42 cm de largura, de ya até yt (50 cm)
    b.append(r(xm - 21 * s, yt, 42 * s, 50 * s, fill=CREAM, stroke=WOOD_LINE, rx=10))
    # assento 62 cm
    b.append(r(xm - 31 * s, ya - 7 * s, 62 * s, 9 * s, fill=PALE, stroke=WOOD_LINE, rx=6))
    # pés
    for xx in (xm - 29 * s, xm + 27 * s):
        b.append(r(xx, ya + 2 * s, 2 * s, 36 * s - 2 * s, fill=WOOD, stroke=WOOD_LINE, rx=1))
    b.append(t(xm, yt + 50 * s / 2 + 6, "encosto · 42 cm", 14.5, 600))
    b.append(t(xm, ya - 1.5 * s, "assento · 62 cm", 14.5, 600))
    b.append(p(f"M{xm + 21 * s + 14} {yt} L{xm + 21 * s + 14} {ya - 7 * s}", stroke=GREEN, sw=1.2))
    b.append(t(xm + 21 * s + 20, (yt + ya) / 2, "50 cm", 13.5, 600, GREEN, "start"))
    b.append(p(f"M24 {yc} L24 {yt}", stroke=GREEN, sw=1.2))
    b.append(t(30, yt + 14, "88 cm", 13.5, 600, GREEN, "start"))
    b.append(p(f"M{xm + 31 * s + 14} {yc} L{xm + 31 * s + 14} {ya + 2 * s}", stroke=GREEN, sw=1.2))
    b.append(t(xm + 31 * s + 20, (yc + ya) / 2, "38 cm", 13.5, 600, GREEN, "start"))
    b.append(t(200, yc + 30, "vista de frente, proporções aproximadas", 13, fill=GREEN, italic=True))
    H = H_(yc + 54, title)
    return frame(title, H, "".join(b))[0]


def l5_poltrona_referencias():
    return linha_tempo("Seis cadeiras de estudo", [
        ("1928", "LC2", "Le Corbusier, Jeanneret, Perriand"),
        ("1929", "Barcelona", "Mies van der Rohe"),
        ("1950", "CH25", "Hans Wegner"),
        ("c. 1955", "Chandigarh", "Pierre Jeanneret"),
        ("1956", "Lounge Chair", "Charles e Ray Eames"),
        ("1971", "Alta", "Oscar Niemeyer")])


# ---------------- Um rabo de andorinha por dia ----------------
def l5_rabo_anatomia():
    title = "As partes do rabo de andorinha"
    b = []
    CLARA = "#d8bb93"; TOPO = "#b98a5e"
    # 1 · tábua das caudas, de frente: caudas abrem para a ponta; linha de ombro na raiz
    y = 100
    b.append(t(20, y, "1 · Tábua das caudas (de frente)", 15, 600, anchor="start"))
    yb = y + 18          # corpo da tábua
    yo = yb + 70         # linha de ombro
    yp = yo + 56         # ponta da tábua (56 = espessura da tábua dos pinos)
    x0, x1 = 50, 350
    # corpo
    caudas = [(118, 150), (232, 264)]  # centros das caudas: largura na raiz e na ponta
    d = "M{} {} L{} {}".format(x0, yb, x1, yb)
    contorno = [f"M{x0} {yb}", f"L{x1} {yb}", f"L{x1} {yo}"]
    # meias-caudas nas pontas foram evitadas: começa e termina em meio pino (espaço)
    b.append(r(x0, yb, x1 - x0, yo - yb, fill=CLARA, stroke=WOOD_LINE, rx=1))
    for cx in (130, 270):
        wr, wp = 22, 40   # meia largura na raiz e na ponta
        b.append(p(f"M{cx - wr} {yo} L{cx + wr} {yo} L{cx + wp} {yp} L{cx - wp} {yp} Z", fill=CLARA, stroke=WOOD_LINE))
        b.append(t(cx, yo + 34, "cauda", 13.5, 600, "#3a2a20"))
    b.append(p(f"M{x0 - 14} {yo} L{x1 + 14} {yo}", stroke=RED, sw=2, extra=' stroke-dasharray="7 5"'))
    b.append(t(x1 + 14, yo - 8, "linha de ombro", 13.5, 600, RED, "end"))
    b.append(p(f"M{x1 + 4} {yo} L{x1 + 4} {yp}", stroke=GREEN, sw=1.2))
    b.append(t(200, yp + 26, "a linha de ombro fica na espessura", 13.5, fill=GREEN))
    b.append(t(200, yp + 44, "da outra tábua, contada da ponta", 13.5, fill=GREEN))
    b.append(linha_div(yp + 66))
    # 2 · junta montada, de frente: caudas (face) e pinos (topo, hachurado)
    y2 = yp + 98
    b.append(t(20, y2, "2 · A junta montada (de frente)", 15, 600, anchor="start"))
    ya = y2 + 18
    yo2 = ya + 70
    yp2 = yo2 + 56
    b.append(r(x0, ya, x1 - x0, yo2 - ya, fill=CLARA, stroke=WOOD_LINE, rx=1))
    # faixa da tábua dos pinos (topo) entre a linha de ombro e a ponta
    b.append(r(x0, yo2, x1 - x0, yp2 - yo2, fill=TOPO, stroke=WOOD_LINE, rx=1))
    for k in range(int(x0) + 6, int(x1), 9):
        b.append(p(f"M{k} {yo2 + 4} L{k} {yp2 - 4}", stroke="#9a6f48", sw=1))
    for cx in (130, 270):
        wr, wp = 22, 40
        b.append(p(f"M{cx - wr} {yo2} L{cx + wr} {yo2} L{cx + wp} {yp2} L{cx - wp} {yp2} Z", fill=CLARA, stroke=WOOD_LINE))
        b.append(t(cx, yo2 + 34, "cauda", 13.5, 600, "#3a2a20"))
    b.append(t(200, yo2 + 34, "pino", 13.5, 600, BG))
    b.append(t(66, yo2 + 34, "meio", 12, 600, BG, "start"))
    b.append(t(66, yo2 + 48, "pino", 12, 600, BG, "start"))
    b.append(t(200, yp2 + 26, "nos pinos aparece o topo da madeira", 13.5, fill=GREEN))
    b.append(t(200, yp2 + 52, "Serrar além da linha de ombro", 15, 600))
    b.append(t(200, yp2 + 71, "deixa um risco à vista", 15, 600))
    H = H_(yp2 + 96, title)
    return frame(title, H, "".join(b))[0]


def l5_rabo_calendario():
    title = "Trinta juntas, trinta dias"
    b = []
    cols, lado, gap = 5, 58, 12
    x0 = (W - (cols * lado + (cols - 1) * gap)) / 2
    y0 = 100
    for i in range(30):
        cx = x0 + (i % cols) * (lado + gap)
        cy = y0 + (i // cols) * (lado + gap)
        b.append(r(cx, cy, lado, lado, fill=CREAM, stroke=RULE, rx=7))
        # um pequeno rabo de andorinha
        mx = cx + lado / 2; my = cy + 36
        b.append(p(f"M{mx - 7} {my - 12} L{mx + 7} {my - 12} L{mx + 12} {my + 6} L{mx - 12} {my + 6} Z", fill=WOOD, stroke=WOOD_LINE, sw=1.2))
        b.append(t(cx + 9, cy + 17, str(i + 1), 12.5, 600, GREEN, "start"))
    y = y0 + 6 * (lado + gap) + 14
    b.append(t(200, y, "Cada junta é datada e guardada", 15, 600))
    b.append(t(200, y + 20, "no parapeito da janela; na manhã", 15, 600))
    b.append(t(200, y + 40, "seguinte, ele a examina", 15, 600))
    b.append(t(200, y + 66, "esquema do método, não um registro real", 13, fill=GREEN, italic=True))
    H = H_(y + 90, title)
    return frame(title, H, "".join(b))[0]


def l5_rabo_linha():
    title = "Uma linha que se vê"
    b = []
    y = 100

    def corte(yy, grafite):
        g = r(40, yy, 320, 70, fill=WOOD, stroke=WOOD_LINE, rx=2)
        g += p(f"M188 {yy} L200 {yy + 26} L212 {yy}", fill=BG, stroke=WOOD_LINE, sw=1.6)
        if grafite:
            g += p(f"M194 {yy + 12} L200 {yy + 26} L206 {yy + 12} Z", fill="#3b3b3b", stroke="#3b3b3b", sw=1)
        return g

    b.append(corte(y + 10, False))
    b.append(t(200, y + 112, "1 · Risco de faca: sulco fino,", 15, 600))
    b.append(t(200, y + 131, "difícil de ver", 15, 600))
    b.append(linha_div(y + 154))
    y2 = y + 176
    b.append(corte(y2 + 10, True))
    b.append(t(200, y2 + 112, "2 · Lapiseira e depois borracha:", 15, 600))
    b.append(t(200, y2 + 131, "o grafite fica só dentro do sulco", 15, 600))
    b.append(t(200, y2 + 158, "corte ampliado, sem escala", 13, fill=GREEN, italic=True))
    H = H_(y2 + 182, title)
    return frame(title, H, "".join(b))[0]


# ---------------- Feiras ----------------
def l5_feiras_dois_mundos():
    title = "Dois mundos de feiras"
    b = []
    g1, yfim = caixa_lista(92, "Hobbistas e ateliês", ["MEGA Feira de Hobbismo · SP", "Na.Serra · Petrópolis",
                                                          "Tornearia e Arte em Madeira · Pomerode", "Mega Artesanal · SP"],
                           "comunidade, ferramentas manuais, conversa")
    b.append(g1)
    g2, yfim2 = caixa_lista(yfim + 18, "Indústria moveleira", ["ForMóbile · SP", "FIMMA Brasil · Bento Gonçalves",
                                                                 "Movelsul · Bento Gonçalves"],
                            "máquinas, chapas, ferragens", fill="#e7eee6")
    b.append(g2)
    H = H_(yfim2 + 24, title)
    return frame(title, H, "".join(b))[0]


def l5_feiras_proximas():
    return linha_tempo("As próximas datas confirmadas", [
        ("jul/2027", "Mega Artesanal", "São Paulo, 3 a 7 de julho"),
        ("ago/2027", "FIMMA Brasil", "Bento Gonçalves, 9 a 12 de agosto"),
        ("jul/2028", "ForMóbile", "São Paulo, 4 a 7 de julho")],
        nota="MEGA Feira, Na.Serra e Movelsul: próximas edições a confirmar.")


# ---------------- Escolas ----------------
def l5_canada_linha():
    return linha_tempo("Quatro décadas de escolas no Canadá", [
        ("1965", "ENME", "Victoriaville e Montreal, Quebec"),
        ("anos 1970", "Sheridan", "Oakville, Ontário"),
        ("fim dos 70", "Selkirk", "Nelson, Colúmbia Britânica"),
        ("1986", "Compagnons du Devoir", "Montreal, Quebec"),
        ("c. 1988", "Camosun", "Victoria, Colúmbia Britânica"),
        ("2001", "Rosewood Studio", "Almonte, hoje Perth, Ontário"),
        ("2004–05", "Inside Passage", "Roberts Creek, Colúmbia Britânica")])


def l5_uk_linha():
    return linha_tempo("Mais de um século de escolas", [
        ("1893", "Building Crafts College", "Londres"),
        ("1971", "West Dean", "Sussex"),
        ("1977", "Parnham", "Dorset (até 2000)"),
        ("1985", "Chippendale", "Escócia"),
        ("1995", "Rowden", "Devon"),
        ("2006", "Waters & Acland", "Cúmbria"),
        ("2011", "Robinson House", "East Sussex")])


DIAGRAMAS_L5 = {
    "l5-mesa-frente": l5_mesa_frente,
    "l5-mesa-diagonais": l5_mesa_diagonais,
    "l5-mesa-botao": l5_mesa_botao,
    "l5-tabua-face-topo": l5_tabua_face_topo,
    "l5-tabua-estilos": l5_tabua_estilos,
    "l5-tabua-cuidados": l5_tabua_cuidados,
    "l5-poltrona-regras": l5_poltrona_regras,
    "l5-poltrona-frente": l5_poltrona_frente,
    "l5-poltrona-referencias": l5_poltrona_referencias,
    "l5-rabo-anatomia": l5_rabo_anatomia,
    "l5-rabo-calendario": l5_rabo_calendario,
    "l5-rabo-linha": l5_rabo_linha,
    "l5-feiras-dois-mundos": l5_feiras_dois_mundos,
    "l5-feiras-proximas": l5_feiras_proximas,
    "l5-canada-linha": l5_canada_linha,
    "l5-uk-linha": l5_uk_linha,
}

# ---------- Lote 6 (revisão de 7/12/2026): diagramas antigos redesenhados em pé ----------
TECA = "#b98552"; JACA = "#5a3424"


def l6_espanha_linha():
    return linha_tempo("Da escola de 1871 às de hoje", [
        ("1871", "Artes e Ofícios", "decreto em Madri"),
        ("1879", "Bilbao", "o modelo se espalha"),
        ("1929", "Escola Massana", "Barcelona"),
        ("1993", "Encinas Reales", "Andaluzia, formação para a indústria"),
        ("2014", "Carpintería de lo Blanco", "Narros del Castillo, Ávila"),
        ("2015", "Título superior", "Ebanistería Artística")])


def l6_smile_linha():
    return linha_tempo("Johannes Andersen em quatro datas", [
        ("1903", "Nasce em Aarhus", "Dinamarca"),
        ("anos 1930", "Oficina própria", "depois de anos em outras oficinas"),
        ("c. 1957", "A mesa Smile", "modelo 206, CFC Silkeborg"),
        ("1991", "Morre", "fechou a oficina depois dos 80")])


def l6_brasil_linha():
    return linha_tempo("Momentos do móvel moderno brasileiro", [
        ("1942", "Poltrona Leve", "Joaquim Tenreiro"),
        ("c. 1948", "Móveis Artísticos Z", "Zanine Caldas"),
        ("1951", "Bowl", "Lina Bo Bardi"),
        ("1957", "Poltrona Mole", "Sergio Rodrigues"),
        ("1959", "Poltrona Dinamarquesa", "Jorge Zalszupin"),
        ("c. 1970", "Móveis Denúncia", "Zanine Caldas"),
        ("2008", "Prêmio do MCB", "Mendes-Hirth, cadeira Santos-Dumont"),
        ("2011", "Studio Zanini", "Zanini de Zanine")])


def l6_lanoba_caminho():
    title = "O caminho de um móvel"
    etapas = [("Dinamarca", "caça ao tesouro"),
              ("Contêiner", "250 a 300 peças atravessam o Atlântico"),
              ("Galpão", "Jersey City"),
              ("Restauro", "peça a peça"),
              ("Nova casa", "venda")]
    b = []
    y = 96
    for i, (nome, sub) in enumerate(etapas):
        b.append(r(40, y, 320, 58, fill=CREAM if i % 2 == 0 else BG, stroke=INK, rx=10))
        b.append(c(66, y + 29, 13, fill=GREEN, stroke=BG))
        b.append(t(66, y + 34, str(i + 1), 14, 700, BG))
        b.append(t(92, y + 25, nome, 16, 600, anchor="start"))
        b.append(t(92, y + 45, sub, 13, anchor="start"))
        if i < len(etapas) - 1:
            b.append(seta(200, y + 60, 200, y + 82, color=GREEN))
        y += 84
    H = H_(y + 10, title)
    return frame(title, H, "".join(b))[0]


def l6_lanoba_madeiras():
    title = "De cada 20 peças, 19 são de teca"
    b = [t(200, 98, "madeira das peças que a Lanoba recebe, segundo Lars", 13, fill=GREEN, italic=True)]
    s, g, x0, y0 = 56, 8, 44, 118
    for k in range(20):
        col, lin = k % 5, k // 5
        cor = JACA if k == 19 else TECA
        b.append(r(x0 + col * (s + g), y0 + lin * (s + g), s, s, fill=cor, stroke=INK, sw=1.5, rx=4))
    y = y0 + 4 * (s + g) + 18
    b.append(r(44, y, 22, 22, fill=TECA, stroke=INK, sw=1.5, rx=3))
    b.append(t(76, y + 16, "teca: cerca de 95%", 15, anchor="start"))
    b.append(r(44, y + 34, 22, 22, fill=JACA, stroke=INK, sw=1.5, rx=3))
    b.append(t(76, y + 50, "jacarandá: cerca de 5%", 15, anchor="start"))
    H = H_(y + 80, title)
    return frame(title, H, "".join(b))[0]


def l6_smile_bolso():
    title = "Prateleira embaixo ou bolso no tampo"
    b = []
    # 1 · prateleira comum (vista de frente)
    b.append(t(20, 100, "1 · Prateleira comum", 16, 600, anchor="start"))
    b.append(r(60, 120, 280, 16, fill=WOOD, stroke=WOOD_LINE, rx=1))
    b.append(r(74, 136, 10, 104, fill=WOOD, stroke=WOOD_LINE, rx=1))
    b.append(r(316, 136, 10, 104, fill=WOOD, stroke=WOOD_LINE, rx=1))
    b.append(r(84, 196, 232, 10, fill=PALE, stroke=WOOD_LINE, rx=1))
    b.append(t(200, 188, "uma tábua reta sob o tampo", 13.5))
    b.append(linha_div(266))
    # 2 · a Smile, em corte (frente à esquerda)
    b.append(t(20, 300, "2 · A Smile: corte do tampo", 16, 600, anchor="start"))
    yt = 384
    b.append(r(150, yt, 200, 16, fill=WOOD, stroke=WOOD_LINE, rx=1))           # tampo
    # bolso: borda da frente (lábio) e fundo curvo até o tampo
    b.append(p(f"M60 {yt} L104 {yt} L104 {yt+10} Q100 {yt+52} 150 {yt+56} L150 {yt+16} L162 {yt+16} "
               f"L162 {yt+68} Q86 {yt+66} 60 {yt+16} Z", fill=WOOD, stroke=WOOD_LINE, sw=2))
    b.append(r(150, yt, 200, 16, fill=WOOD, stroke=WOOD_LINE, rx=1))
    b.append(seta(127, yt - 30, 127, yt - 4, color=RED))
    b.append(t(116, yt - 38, "a fenda, aberta por cima", 13.5, 600, RED, anchor="start"))
    b.append(t(130, yt + 112, "bolso para revistas", 13.5, anchor="middle"))
    b.append(seta(130, yt + 98, 128, yt + 46, color=GREEN, sw=2))
    b.append(t(60, yt + 136, "frente", 12.5, fill=GREEN, anchor="start", italic=True))
    b.append(t(340, yt + 136, "fundo", 12.5, fill=GREEN, anchor="end", italic=True))
    b.append(t(20, yt + 168, "Esquema do princípio: o espaço fica no tampo,", 13.5, anchor="start"))
    b.append(t(20, yt + 188, "junto à borda da frente, e não embaixo.", 13.5, anchor="start"))
    H = H_(yt + 210, title)
    return frame(title, H, "".join(b))[0]


def l6_roubo_bancada():
    title = "A bancada da prancha 11"
    b = []
    # vista de frente
    b.append(t(20, 100, "De frente", 16, 600, anchor="start"))
    yt, ht = 140, 30
    b.append(r(30, yt, 340, ht, fill=WOOD, stroke=WOOD_LINE, rx=1))
    for xl in (48, 318):
        b.append(r(xl, yt + ht, 34, 150, fill=WOOD, stroke=WOOD_LINE, rx=1))
        b.append(r(xl + 8, yt, 18, ht, fill="#d8bb93", stroke=WOOD_LINE, sw=1.5, rx=0))  # espiga passante
    b.append(r(82, yt + 128, 236, 14, fill=PALE, stroke=WOOD_LINE, rx=1))      # travessa baixa
    # batente com dentes (crochet) na ponta esquerda
    b.append(p(f"M38 {yt} L38 {yt-12} L44 {yt-16} L46 {yt-12} L50 {yt-16} L52 {yt-12} L56 {yt-16} L58 {yt} Z",
               fill=STEEL, stroke=INK, sw=1.5))
    # grampo (valet): braço sobre o tampo, haste no furo (tracejada)
    xv = 292
    b.append(p(f"M{xv} {yt+ht+30} L{xv} {yt}", stroke=INK, sw=4, extra=' stroke-dasharray="5 4"'))
    b.append(p(f"M{xv} {yt} L{xv} {yt-18} Q{xv-4} {yt-30} {xv-30} {yt-26} L{xv-62} {yt-12} L{xv-66} {yt-4}",
               stroke=INK, sw=4))
    b.append(r(196, yt - 8, 70, 8, fill=PALE, stroke=WOOD_LINE, sw=1.5, rx=0))  # peça sob o grampo
    b.append(t(160, yt + 20, "tampo grosso", 13.5, 600))
    b.append(t(20, 124, "batente com dentes", 12.5, anchor="start"))
    b.append(t(282, yt + ht + 22, "grampo: a haste", 12.5, anchor="end"))
    b.append(t(282, yt + ht + 38, "entra no furo do tampo", 12.5, anchor="end"))
    b.append(t(200, yt + 160, "travessa baixa", 12.5))
    b.append(t(200, yt + 196, "espiga das pernas atravessa o tampo", 12.5, fill=GREEN, italic=True))
    b.append(linha_div(yt + 214))
    # vista de lado
    y2 = yt + 248
    b.append(t(20, y2, "De lado", 16, 600, anchor="start"))
    ys = y2 + 40
    b.append(r(110, ys, 190, ht, fill=WOOD, stroke=WOOD_LINE, rx=1))
    b.append(r(110, ys + ht, 34, 150, fill=WOOD, stroke=WOOD_LINE, rx=1))      # perna da frente, rente
    b.append(r(250, ys + ht, 34, 150, fill=WOOD, stroke=WOOD_LINE, rx=1))      # perna de trás
    b.append(r(144, ys + ht + 128, 106, 14, fill=PALE, stroke=WOOD_LINE, rx=1))
    b.append(p(f"M110 {ys-14} L110 {ys+ht+170}", stroke=RED, sw=1.5, extra=' stroke-dasharray="4 4"'))
    b.append(t(104, ys + 6, "frente", 12.5, fill=RED, anchor="end"))
    b.append(t(20, ys + ht + 196, "A perna da frente fica rente à borda do tampo:", 13.5, anchor="start"))
    b.append(t(20, ys + ht + 216, "uma tábua comprida se prende contra ela.", 13.5, anchor="start"))
    H = H_(ys + ht + 240, title)
    return frame(title, H, "".join(b))[0]


def volante(cx, cy, rr=20):
    g = c(cx, cy, rr, fill="none", stroke=RED, sw=5)
    for dx, dy in ((rr, 0), (-rr, 0), (0, rr), (0, -rr)):
        g += p(f"M{cx} {cy} L{cx+dx*0.9:g} {cy+dy*0.9:g}", stroke=RED, sw=2.5)
    return g + c(cx, cy, 5, fill=INK, stroke=INK, sw=1)


def l6_moxon_morsa():
    title = "Como é uma morsa Moxon"
    b = []
    b.append(t(20, 100, "De frente", 16, 600, anchor="start"))
    yb = 300
    b.append(r(20, yb, 360, 16, fill=CREAM, stroke=RULE, rx=1))
    b.append(t(372, yb + 34, "tampo da bancada", 12.5, anchor="end"))
    b.append(r(150, 130, 100, yb - 130, fill=BG, stroke=WOOD_LINE, sw=1.5, rx=0,
               extra=' stroke-dasharray="5 4"'))                              # peça (parte escondida)
    b.append(r(150, 130, 100, 100, fill=PALE, stroke=WOOD_LINE, sw=2, rx=0))   # peça visível
    b.append(t(200, 176, "peça presa,", 13.5, 600))
    b.append(t(200, 194, "mais alta", 13.5, 600))
    b.append(t(200, 212, "que o tampo", 13.5, 600))
    b.append(r(40, 230, 320, 70, fill=WOOD, stroke=WOOD_LINE, rx=1))           # régua da frente
    b.append(volante(78, 265)); b.append(volante(322, 265))
    b.append(t(200, 272, "régua da frente", 13.5))
    b.append(t(20, 130, "volantes na face", 12.5, anchor="start"))
    b.append(t(20, 146, "da régua da frente", 12.5, anchor="start"))
    b.append(seta(60, 154, 74, 238, color=GREEN, sw=2))
    b.append(linha_div(340))
    # de lado (frente à esquerda)
    b.append(t(20, 376, "De lado", 16, 600, anchor="start"))
    yb2 = 540
    b.append(r(150, yb2, 230, 16, fill=CREAM, stroke=RULE, rx=1))
    b.append(p("M128 505 L250 505", stroke=INK, sw=5))                         # fuso horizontal
    b.append(r(172, 470, 26, 70, fill=WOOD, stroke=WOOD_LINE, rx=1))           # régua da frente
    b.append(r(224, 470, 26, 70, fill=WOOD, stroke=WOOD_LINE, rx=1))           # régua de trás
    b.append(r(250, 526, 40, 14, fill=WOOD, stroke=WOOD_LINE, rx=1))           # pé da régua de trás
    b.append(r(198, 410, 26, 130, fill=PALE, stroke=WOOD_LINE, rx=0))          # peça entre as réguas
    b.append(p("M172 505 L250 505", stroke=INK, sw=2, extra=' stroke-dasharray="5 4"'))
    b.append(r(120, 480, 10, 50, fill=RED, stroke=INK, sw=1.5, rx=2))          # volante de perfil
    # grampo em C prendendo o pé da régua de trás à bancada
    b.append(p("M262 518 L300 518 L300 572 L262 572", stroke=INK, sw=3))
    b.append(p("M270 518 L270 524 M270 566 L270 572", stroke=INK, sw=4))
    b.append(t(124, 466, "volante", 12.5, anchor="middle"))
    b.append(t(150, 600, "fuso: atravessa as duas réguas", 12.5, anchor="start"))
    b.append(seta(176, 588, 160, 510, color=GREEN, sw=2))
    b.append(t(372, 444, "régua de trás,", 12.5, anchor="end"))
    b.append(t(372, 460, "presa à bancada", 12.5, anchor="end"))
    b.append(t(372, 476, "com grampos", 12.5, anchor="end"))
    b.append(t(211, 400, "peça", 12.5, 600))
    H = H_(624, title)
    return frame(title, H, "".join(b))[0]


DIAGRAMAS_L6 = {
    "l6-espanha-linha": l6_espanha_linha,
    "l6-smile-linha": l6_smile_linha,
    "l6-smile-bolso": l6_smile_bolso,
    "l6-lanoba-caminho": l6_lanoba_caminho,
    "l6-lanoba-madeiras": l6_lanoba_madeiras,
    "l6-roubo-bancada": l6_roubo_bancada,
    "l6-moxon-morsa": l6_moxon_morsa,
    "l6-brasil-linha": l6_brasil_linha,
}


# ---------- furadeira vertical como lixadeira (matéria de 7/12/2026) ----------
MAQ = "#cfdccd"   # verde-claro da carcaça da furadeira


def fv_mandril(cx, y):
    """Mandril (trapézio) com o topo em y; devolve o y da ponta."""
    return p(f"M{cx-14} {y} L{cx+14} {y} L{cx+8} {y+24} L{cx-8} {y+24} Z", fill=STEEL), y + 24


def fv_roda(x, y, w=50, h=30):
    """Roda flap vista de lado: retângulo com as lâminas."""
    g = r(x, y, w, h, fill=WOOD, stroke=WOOD_LINE, rx=2)
    for xi in range(int(x) + 5, int(x + w) - 2, 6):
        g += p(f"M{xi} {y+2} L{xi} {y+h-2}", stroke=WOOD_LINE, sw=1)
    return g


def fv_conjunto(cx, y_cab, mangote, ferramenta="roda"):
    """Cabeçote, mangote, mandril e broca ou roda. Devolve (svg, y do meio da roda ou ponta da broca)."""
    g = r(cx - 50, y_cab, 100, 30, fill=MAQ, stroke=INK, rx=3)
    yq = y_cab + 30
    g += r(cx - 12, yq, 24, mangote, fill=STEEL, rx=1)
    m, ym = fv_mandril(cx, yq + mangote)
    g += m
    if ferramenta == "broca":
        g += p(f"M{cx} {ym} L{cx} {ym+40}", stroke=INK, sw=4)
        return g, ym + 40
    g += p(f"M{cx} {ym} L{cx} {ym+8}", stroke=INK, sw=4)
    g += fv_roda(cx - 25, ym + 8)
    return g, ym + 23


def fv_cota(x, y1, y2, cor):
    return (p(f"M{x} {y1} L{x} {y2}", stroke=cor, sw=2) +
            p(f"M{x-6} {y1} L{x+6} {y1}", stroke=cor, sw=2) + p(f"M{x-6} {y2} L{x+6} {y2}", stroke=cor, sw=2))


def fv_forca_eixo():
    title = "Para onde vai a força no eixo"
    b = []
    # 1 · furar e lixar
    b.append(t(20, 100, "1 · Furar e lixar", 16, 600, anchor="start"))
    g, yb = fv_conjunto(105, 118, 26, "broca")
    b.append(g)
    b.append(r(55, yb, 100, 18, fill=WOOD, stroke=WOOD_LINE, rx=1))
    b.append(seta(142, 178, 142, 230, color=GREEN, sw=3))
    b.append(t(105, 282, "furar: a força desce", 13, 600, GREEN))
    b.append(t(105, 299, "pelo eixo", 13, 600, GREEN))
    g, ymr = fv_conjunto(285, 118, 10)
    b.append(g)
    b.append(r(310, ymr - 21, 56, 42, fill=PALE, stroke=WOOD_LINE, rx=1))
    b.append(seta(372, ymr - 30, 322, ymr - 30, color=RED, sw=3))
    b.append(t(285, 282, "lixar: a força vem", 13, 600, RED))
    b.append(t(285, 299, "de lado", 13, 600, RED))
    b.append(linha_div(322))
    # 2 · mangote baixado × recolhido
    b.append(t(20, 356, "2 · Mangote em cima e travado", 16, 600, anchor="start"))
    g, ym1 = fv_conjunto(105, 374, 80)
    b.append(g)
    b.append(fv_cota(62, 404, ym1, RED))
    b.append(t(50, 470, "braço", 11.5, 600, RED, anchor="end"))
    b.append(seta(172, ym1, 136, ym1, color=RED, sw=3))
    b.append(t(152, 450, "mangote", 12, anchor="start"))
    b.append(seta(150, 446, 121, 446, color=INK, sw=1.5, head=6))
    g, ym2 = fv_conjunto(285, 374, 8)
    b.append(g)
    b.append(fv_cota(242, 404, ym2, GREEN))
    b.append(t(234, 436, "braço", 11.5, 600, GREEN, anchor="end"))
    b.append(seta(352, ym2, 316, ym2, color=RED, sw=3))
    b.append(t(105, 576, "baixado: braço longo,", 13, 600, RED))
    b.append(t(105, 593, "mais folga e vibração", 13, fill=RED))
    b.append(t(285, 576, "recolhido: braço curto,", 13, 600, GREEN))
    b.append(t(285, 593, "eixo firme", 13, fill=GREEN))
    b.append(t(20, 630, "A altura se acerta pela mesa ou pelos", 13.5, anchor="start"))
    b.append(t(20, 650, "batentes, nunca baixando o mangote.", 13.5, anchor="start"))
    H = H_(674, title)
    return frame(title, H, "".join(b))[0]


def fv_compensado(x, y, w, h, passo=9):
    g = r(x, y, w, h, fill=CREAM, stroke=WOOD_LINE, rx=1)
    yy = y + passo
    while yy < y + h - 2:
        g += p(f"M{x} {yy} L{x+w} {yy}", stroke=WOOD_LINE, sw=1)
        yy += passo
    return g


def fv_roda_fixa(x, y):
    """Roda flap encostada à direita da face, com haste e mandril acima."""
    cx = x + 20
    return (p(f"M{cx-12} {y-32} L{cx+12} {y-32} L{cx+6} {y-8} L{cx-6} {y-8} Z", fill=STEEL) +
            p(f"M{cx} {y-8} L{cx} {y}", stroke=INK, sw=4) + fv_roda(x, y, 40, 30))


def fv_apresentar_peca():
    title = "Como apresentar a peça ao disco"
    b = []
    # 1 · no ar ou no batente
    b.append(t(20, 100, "1 · No ar ou no batente", 16, 600, anchor="start"))
    b.append(r(20, 272, 360, 10, fill=CREAM, stroke=RULE, rx=1))
    b.append(t(380, 266, "mesa", 11.5, fill=GREEN, anchor="end", italic=True))
    b.append(fv_roda_fixa(120, 178))
    b.append(f'<g transform="rotate(-12 85 198)">{r(48, 172, 74, 52, fill=PALE, stroke=WOOD_LINE, rx=1)}</g>')
    b.append(t(105, 306, "no ar: a peça inclina", 13, 600, RED))
    b.append(t(105, 323, "e a face sai chanfrada", 13, fill=RED))
    b.append(fv_compensado(222, 236, 80, 36))
    b.append(r(222, 182, 80, 54, fill=PALE, stroke=WOOD_LINE, rx=1))
    b.append(fv_roda_fixa(302, 194))
    b.append(p("M290 236 L290 224 L302 224", stroke=GREEN, sw=2))
    b.append(t(262, 216, "90°", 13, 600, GREEN))
    b.append(t(262, 260, "batente", 12, fill=INK))
    b.append(t(285, 306, "no batente: apoio plano", 13, 600, GREEN))
    b.append(t(285, 323, "e face em esquadro", 13, fill=GREEN))
    b.append(linha_div(346))
    # 2 · o batente escolhe a faixa (roda sempre na mesma altura)
    b.append(t(20, 380, "2 · O batente escolhe a faixa", 16, 600, anchor="start"))
    for yy in (452, 482):
        b.append(p(f"M20 {yy} L380 {yy}", stroke=GREEN, sw=1.2, extra=' stroke-dasharray="5 5"'))
    b.append(r(20, 560, 360, 10, fill=CREAM, stroke=RULE, rx=1))
    b.append(fv_compensado(40, 540, 100, 20, 10))
    b.append(r(40, 450, 100, 90, fill=PALE, stroke=WOOD_LINE, rx=1))
    b.append(r(133, 452, 7, 30, fill=GREEN, stroke=GREEN, sw=1, rx=1))
    b.append(fv_roda_fixa(140, 452))
    b.append(fv_compensado(230, 490, 100, 70, 14))
    b.append(r(230, 400, 100, 90, fill=PALE, stroke=WOOD_LINE, rx=1))
    b.append(r(323, 452, 7, 30, fill=GREEN, stroke=GREEN, sw=1, rx=1))
    b.append(fv_roda_fixa(330, 452))
    b.append(t(200, 594, "tracejado: a altura do disco, que não muda", 12, fill=GREEN, italic=True))
    b.append(t(90, 620, "batente baixo:", 13, 600))
    b.append(t(90, 637, "faixa no alto da face", 13))
    b.append(t(300, 620, "batente alto:", 13, 600))
    b.append(t(300, 637, "faixa mais embaixo", 13))
    b.append(linha_div(658))
    # 3 · visto de cima: contra o giro
    b.append(t(20, 692, "3 · Visto de cima: contra o giro", 16, 600, anchor="start"))
    cx, cy, rr = 200, 774, 38
    for ang in range(0, 360, 20):
        a = math.radians(ang)
        b.append(p(f"M{cx+12*math.cos(a):.1f} {cy+12*math.sin(a):.1f} L{cx+rr*math.cos(a):.1f} {cy+rr*math.sin(a):.1f}",
                   stroke=WOOD_LINE, sw=1))
    b.append(c(cx, cy, rr, fill="none", stroke=WOOD_LINE, sw=2))
    b.append(c(cx, cy, 12, fill=PALE, stroke=INK, sw=1.5))
    ra = 50
    x1, y1 = cx + ra * math.cos(math.radians(200)), cy + ra * math.sin(math.radians(200))
    x2, y2 = cx + ra * math.cos(math.radians(340)), cy + ra * math.sin(math.radians(340))
    xm, ym = cx + ra * math.cos(math.radians(326)), cy + ra * math.sin(math.radians(326))
    b.append(p(f"M{x1:.1f} {y1:.1f} A{ra} {ra} 0 0 1 {x2:.1f} {y2:.1f}", stroke=RED, sw=2.5))
    b.append(seta(round(xm, 1), round(ym, 1), round(x2, 1), round(y2, 1), color=RED, sw=2.5, head=9))
    b.append(t(258, 736, "gira no sentido", 12.5, fill=RED, anchor="start"))
    b.append(t(258, 752, "horário", 12.5, fill=RED, anchor="start"))
    b.append(r(80, cy + rr, 240, 26, fill=PALE, stroke=WOOD_LINE, rx=1))
    b.append(t(200, cy + rr + 18, "peça", 12.5, 600))
    b.append(seta(110, 862, 290, 862, color=GREEN, sw=3))
    b.append(t(200, 886, "a peça vai da esquerda para a direita", 13.5, 600, GREEN))
    b.append(t(200, 906, "contra o giro: o disco não puxa a peça", 13))
    b.append(t(200, 928, "(você está deste lado)", 12, fill=GREEN, italic=True))
    H = H_(950, title)
    return frame(title, H, "".join(b))[0]


DIAGRAMAS_FV = {
    "fv-forca-eixo": fv_forca_eixo,
    "fv-apresentar-peca": fv_apresentar_peca,
}


def tb_tambor_flap():
    title = "Tambor de lixar ou disco de flap"
    b = []
    BOR = "#3a3a35"; LIXA = "#b5654a"; LIXA_L = "#8c4532"
    # 1 · tambor
    b.append(t(20, 100, "1 · Tambor de lixar", 16, 600, anchor="start"))
    cx = 110
    b.append(p(f"M{cx} 118 L{cx} 300", stroke=STEEL, sw=7))                       # haste
    b.append(r(cx - 30, 150, 60, 10, fill=STEEL, rx=1))                            # arruela de cima
    b.append(r(cx - 30, 160, 60, 110, fill=BOR, stroke=INK, rx=4))                 # borracha
    b.append(r(cx - 30, 270, 60, 10, fill=STEEL, rx=1))                            # arruela de baixo
    b.append(p(f"M{cx-14} 280 L{cx+14} 280 L{cx+10} 294 L{cx-10} 294 Z", fill=STEEL))  # porca
    # capa de lixa ao lado, entrando
    sx = 220
    b.append(r(sx, 150, 66, 110, fill=LIXA, stroke=LIXA_L, rx=3))
    for k in range(4):
        y0 = 160 + k * 28
        b.append(p(f"M{sx} {y0+18} L{sx+66} {y0}", stroke=LIXA_L, sw=1.5))     # emenda em espiral
    b.append(seta(sx - 8, 205, cx + 40, 205, color=GREEN, sw=2.5))
    b.append(t(253, 140, "capa de lixa", 13, 600, anchor="middle"))
    b.append(t(253, 280, "troca-se só a capa,", 12.5, fill=GREEN))
    b.append(t(253, 296, "no grão que quiser", 12.5, fill=GREEN))
    b.append(t(cx, 322, "cilindro de borracha:", 12.5, 600))
    b.append(t(cx, 338, "a porca aperta e ele", 12.5))
    b.append(t(cx, 354, "engorda, prendendo a capa", 12.5))
    b.append(linha_div(378))
    # 2 · roda flap
    b.append(t(20, 412, "2 · Disco de flap (roda flap)", 16, 600, anchor="start"))
    cx2 = 110
    b.append(p(f"M{cx2} 430 L{cx2} 470", stroke=STEEL, sw=7))
    b.append(fv_roda(cx2 - 45, 470, 90, 56))
    b.append(t(cx2, 548, "de lado", 12, fill=GREEN, italic=True))
    cx3, cy3, rr = 290, 500, 46
    for ang in range(0, 360, 15):
        a = math.radians(ang)
        b.append(p(f"M{cx3+14*math.cos(a):.1f} {cy3+14*math.sin(a):.1f} L{cx3+rr*math.cos(a):.1f} {cy3+rr*math.sin(a):.1f}",
                   stroke=WOOD_LINE, sw=1.2))
    b.append(c(cx3, cy3, rr, fill="none", stroke=WOOD_LINE, sw=2))
    b.append(c(cx3, cy3, 14, fill=PALE, stroke=INK, sw=1.5))
    b.append(t(cx3, 566, "de cima", 12, fill=GREEN, italic=True))
    b.append(t(20, 598, "Lâminas de lixa coladas num miolo, peça", 13, anchor="start"))
    b.append(t(20, 616, "única: o grão vem de fábrica e, gasta,", 13, anchor="start"))
    b.append(t(20, 634, "troca-se o disco inteiro.", 13, anchor="start"))
    b.append(linha_div(656))
    b.append(t(20, 686, "Tambor: rígido, segue o risco da curva.", 13.5, 600, anchor="start"))
    b.append(t(20, 708, "Disco de flap: macio, alisa sem corrigir a forma.", 13.5, 600, anchor="start"))
    H = H_(730, title)
    return frame(title, H, "".join(b))[0]


DIAGRAMAS_TB = {"tb-tambor-flap": tb_tambor_flap}


# ---------- Lote 7 (revisão de 7/12/2026): diagramas antigos redesenhados em pé ----------
def l7_finlandia_linha():
    return linha_tempo("Marcos do móvel finlandês", [
        ("1932", "Poltrona Paimio", "Alvar Aalto"),
        ("1935", "Fundação da Artek", "Alvar e Aino Aalto, Gullichsen e Hahl"),
        ("1946", "Domus", "Ilmari Tapiovaara"),
        ("1956", "Mademoiselle", "Ilmari Tapiovaara"),
        ("1963", "Ball Chair", "Eero Aarnio; apresentada em 1966"),
        ("1964", "Karuselli", "Yrjö Kukkapuro"),
        ("1968", "Pastil", "Eero Aarnio"),
        ("1982", "Experiment", "Yrjö Kukkapuro"),
        ("2010", "Artek reedita Tapiovaara", "Domus, Mademoiselle e outras")])


def l7_suecia_linha():
    return linha_tempo("Marcos do móvel sueco", [
        ("1934", "Eva", "Bruno Mathsson"),
        ("1944", "Pernilla", "Bruno Mathsson"),
        ("1945", "Swedese", "fundada por Yngve e Jerker Ekström"),
        ("1956", "Lamino", "Yngve Ekström"),
        ("1981", "Concrete", "Jonas Bohlin"),
        ("1999", "Lamino, móvel do século", "escolha dos leitores da Sköna Hem")])


def l7_dinamarca_linha():
    return linha_tempo("Peças-chave do pós-guerra dinamarquês", [
        ("1944", "Peter's Chair", "Hans J. Wegner"),
        ("1947", "J39", "Børge Mogensen"),
        ("1949", "Wishbone", "Hans J. Wegner"),
        ("1949", "Chieftain", "Finn Juhl"),
        ("1952", "Formiga", "Arne Jacobsen"),
        ("1956", "PK22", "Poul Kjærholm"),
        ("1958", "Ovo e Cisne", "Arne Jacobsen"),
        ("1958", "Cadeira Espanhola", "Børge Mogensen"),
        ("1967", "Panton Chair", "Verner Panton; entra em produção")])


def l7_krenov_linha():
    return linha_tempo("Krenov em sete datas", [
        ("1920", "Nasce em Uelen", "estreito de Bering"),
        ("1947", "Vai para a Suécia", "onde fica cerca de trinta anos"),
        ("1957–59", "Escola Malmsten", "Estocolmo"),
        ("1976", "Primeiro livro", "A Cabinetmaker's Notebook"),
        ("1981", "Fort Bragg", "College of the Redwoods"),
        ("2002", "Aposenta-se", "depois de uns vinte anos"),
        ("2009", "Morre", "em Fort Bragg, aos 88 anos")])


def l7_joinery_caminho():
    title = "O caminho do aprendiz"
    etapas = [("Bancada e ferramentas", "prancha 4 · S.1"),
              ("Plainas, uma a uma", "S.2 a S.9"),
              ("Afiação e formões", "S.10 a S.14"),
              ("Esquadrejar a peça", "esquadro e aplainamento · S.15 e S.16"),
              ("Espiga e furo", "S.17"),
              ("Ângulos e graminho", "meia-esquadria, suta, caixa · S.18 a S.21"),
              ("Furar e desbastar", "arco de pua, verruma, trado, machadinha"),
              ("Serras e serrotes", "S.26 a S.30"),
              ("Régua, compasso e cola", "S.31 a S.35"),
              ("Molduras e lambris", "máquina de ondular, paredes · S.36 e S.37")]
    b = []
    y = 94
    for i, (nome, sub) in enumerate(etapas):
        b.append(r(28, y, 344, 46, fill=CREAM if i % 2 == 0 else BG, stroke=INK, rx=9))
        b.append(c(52, y + 23, 12, fill=GREEN, stroke=BG))
        b.append(t(52, y + 28, str(i + 1), 13, 700, BG))
        b.append(t(74, y + 20, nome, 15, 600, anchor="start"))
        b.append(t(74, y + 38, sub, 12.5, anchor="start"))
        y += 54
    y += 14
    b.append(t(20, y, "a ordem dos temas no texto de Moxon (1678)", 13.5, fill=GREEN, anchor="start", italic=True))
    H = H_(y + 26, title)
    return frame(title, H, "".join(b))[0]


def l7_create_vapor():
    title = "Curvar no vapor, em três tempos"
    b = []
    # 1 · caixa de vapor
    b.append(r(40, 104, 320, 70, fill=CREAM, stroke=INK, rx=6))
    b.append(r(62, 132, 276, 14, fill=WOOD, sw=1.5, rx=2))
    for x in (90, 150, 210, 270, 330):
        b.append(p(f"M{x} 126 q-6 -6 0 -12 q6 -6 0 -12", stroke=GREEN, sw=1.6))
    b.append(t(200, 200, "1 · Caixa de vapor", 15, 600))
    b.append(t(200, 219, "cerca de 1 hora por polegada de espessura", 13, fill=GREEN))
    b.append(linha_div(240))
    # 2 · para a forma, rápido: tábua sobre a forma, cinta de aço do lado de fora
    b.append(p("M60 352 Q200 262 340 352 L340 372 L60 372 Z", fill=CREAM))
    b.append(p("M60 344 Q200 254 340 344", stroke=WOOD, sw=14, extra=' stroke-linecap="butt"'))
    b.append(p("M60 335 Q200 245 340 335", stroke=STEEL, sw=4, extra=' stroke-linecap="butt"'))
    b.append(t(200, 368, "forma", 12.5, fill=GREEN))
    b.append(t(200, 398, "2 · Para a forma, rápido", 15, 600))
    b.append(t(200, 417, "cinta de aço do lado de fora:", 13, fill=GREEN))
    b.append(t(200, 434, "a madeira comprime, não estica", 13, fill=GREEN))
    b.append(linha_div(455))
    # 3 · secar presa
    b.append(p("M60 567 Q200 477 340 567 L340 587 L60 587 Z", fill=CREAM))
    b.append(p("M60 559 Q200 469 340 559", stroke=WOOD, sw=14, extra=' stroke-linecap="butt"'))
    for cx, cy in ((110, 524), (200, 505), (290, 524)):
        b.append(r(cx - 6, cy - 22, 12, 52, fill=RED, stroke=INK, sw=1.5, rx=3))
    b.append(t(200, 613, "3 · Secar presa", 15, 600))
    b.append(t(200, 632, "dias na forma, até a curva se fixar", 13, fill=GREEN))
    H = H_(656, title)
    return frame(title, H, "".join(b))[0]


def l7_create_videos():
    title = "Os vídeos mais vistos"
    dados = [("Steam curved bench", 9.0), ("Steam curved bench twist", 6.0), ("Unique dovetail bar table", 4.6)]
    b = []
    y = 104
    for nome, v in dados:
        b.append(t(24, y, nome, 15, 600, anchor="start"))
        w = 300 * v / 9.0
        b.append(r(24, y + 10, w, 26, fill=GREEN if v > 5 else WOOD, stroke="none", rx=4))
        b.append(t(24 + w + 8, y + 29, f"{v:.1f}".replace(".", ",") + " mi", 14, 600, anchor="start"))
        y += 74
    for ln in ("visualizações aproximadas em novembro de 2026,", "num canal de 28 vídeos e mais de 46 milhões"):
        b.append(t(24, y, ln, 13, fill=GREEN, anchor="start", italic=True))
        y += 19
    H = H_(y + 14, title)
    return frame(title, H, "".join(b))[0]


def l7_create_camadas():
    title = "Camadas desencontradas"
    b = []
    w, h = 64, 22
    y0 = 108
    for lin in range(6):
        off = 0 if lin % 2 == 0 else -w / 2
        x = 40 + off
        while x < 360:
            x1, x2 = max(x, 40), min(x + w, 360)
            b.append(r(x1, y0 + lin * (h + 2), x2 - x1, h, fill=WOOD if lin % 2 == 0 else CREAM, stroke=INK, sw=1.3, rx=2))
            x += w
    yb = y0 + 6 * (h + 2) + 30
    b.append(t(200, yb, "peças finas sobrepostas em grade,", 15, 600))
    b.append(t(200, yb + 19, "desencontradas como tijolos", 15, 600))
    b.append(t(200, yb + 46, "cada camada trava a de baixo:", 13, fill=GREEN))
    b.append(t(200, yb + 63, "sem parafusos e sem pregos", 13, fill=GREEN))
    H = H_(yb + 88, title)
    return frame(title, H, "".join(b))[0]


DIAGRAMAS_L7 = {
    "l7-finlandia-linha": l7_finlandia_linha,
    "l7-suecia-linha": l7_suecia_linha,
    "l7-dinamarca-linha": l7_dinamarca_linha,
    "l7-krenov-linha": l7_krenov_linha,
    "l7-joinery-caminho": l7_joinery_caminho,
    "l7-create-vapor": l7_create_vapor,
    "l7-create-videos": l7_create_videos,
    "l7-create-camadas": l7_create_camadas,
}


# ---------- Lote 8 (revisão de 7/12/2026): diagramas antigos redesenhados em pé ----------
GOLD = "#a8802f"
FEM = "#d9c49a"; FEM_TOP = "#efe3c8"; FEM_DARK = "#bfa577"
MACHO = "#c9d1c4"; MACHO_TOP = "#e6e9e2"; MACHO_DARK = "#aab6a5"


def poly(pts, fill, sw=1.6, extra=""):
    return f'<polygon points="{pts}" fill="{fill}" stroke="{INK}" stroke-width="{sw}" stroke-linejoin="round"{extra}/>'


def tr_pts(pts, s, x0, y0, ox=0.0, oy=0.0):
    """Leva pontos 'x,y x,y' do desenho original para a escala s, com origem (ox, oy) em (x0, y0)."""
    out = []
    for pr in pts.split():
        x, y = (float(v) for v in pr.split(","))
        out.append(f"{x0 + s * (x - ox):.1f},{y0 + s * (y - oy):.1f}")
    return " ".join(out)


def tracejado(x1, y1, x2, y2, color=INK, sw=1.3):
    return p(f"M{x1:.1f} {y1:.1f} L{x2:.1f} {y2:.1f}", stroke=color, sw=sw, extra=' stroke-dasharray="5 4"')


def guia(x1, y1, x2, y2):
    """Linha de chamada fina, do rótulo ao ponto, com um ponto na ponta."""
    return p(f"M{x1:.1f} {y1:.1f} L{x2:.1f} {y2:.1f}", stroke=INK, sw=1.1) + c(x2, y2, 2.6, fill=INK, stroke=INK, sw=0)


def num(cx, cy, n, cor=GOLD, rr=11):
    return c(cx, cy, rr, fill=cor, stroke=BG, sw=1.5) + t(cx, cy + 4.5, str(n), 12.5, 700, BG)


def etapas_lista(title, etapas, y=94, nota=None, destaque=None):
    """Lista vertical numerada: (nome, sub). destaque = índices com fundo dourado-claro."""
    b = []
    for i, (nome, sub) in enumerate(etapas):
        fill = PALE if destaque and i in destaque else (CREAM if i % 2 == 0 else BG)
        b.append(r(28, y, 344, 50, fill=fill, stroke=INK, rx=9))
        b.append(c(54, y + 25, 13, fill=GREEN, stroke=BG))
        b.append(t(54, y + 30, str(i + 1), 13, 700, BG))
        b.append(t(78, y + 21, nome, 15, 600, anchor="start"))
        if sub:
            b.append(t(78, y + 40, sub, 12.5, anchor="start"))
        y += 58
    if nota:
        y += 10
        for ln in textwrap.wrap(nota, 48):
            y += 19
            b.append(t(20, y, ln, 13, fill=GREEN, anchor="start", italic=True))
    H = round(H_(y + 28, title))
    return frame(title, H, "".join(b))[0]


# ----- Sam Maloof -----
def l8_maloof_linha():
    return linha_tempo("Linha do tempo de Sam Maloof", [
        ("1916", "Nasce em Chino", "Califórnia"),
        ("1949", "Móveis por encomenda", "os primeiros, na oficina da garagem"),
        ("1953", "Alta Loma", "casa e oficina por 50 anos"),
        ("1985", "Bolsa MacArthur", "1º artesão premiado")])


def _y_balanco(x):
    # curva do balanço: ponta da frente em x=30, ponta de trás em x=388
    return 350 - 15 * (x - 30) / 358 + 0.0011 * (x - 30) * (388 - x)


def _membro(d, sw=13):
    return p(d, stroke=INK, sw=sw + 4) + p(d, stroke=WOOD, sw=sw)


def l8_maloof_balanco():
    title = "A razão dos balanços longos"
    b = []
    pts = " ".join(f"L{x} {_y_balanco(x):.1f}" for x in range(30, 389, 6))
    d_bal = "M" + pts[1:]
    b.append(_membro(d_bal, 11))
    pts_tras = " ".join(f"L{x} {_y_balanco(x):.1f}" for x in range(276, 389, 4))
    b.append(p("M" + pts_tras[1:], stroke=RED, sw=5))
    # perna de trás e montante do encosto
    b.append(_membro(f"M266 {_y_balanco(266) - 4:.1f} L276 258 L330 112", 12))
    # varetas curvas do encosto
    b.append(p("M282 254 Q272 196 322 120", stroke=INK, sw=7) + p("M282 254 Q272 196 322 120", stroke=WOOD, sw=4))
    b.append(p("M292 254 Q284 198 330 124", stroke=INK, sw=7) + p("M292 254 Q284 198 330 124", stroke=WOOD, sw=4))
    # travessa do alto
    b.append(_membro("M312 112 L356 104", 10))
    # assento esculpido
    b.append(p("M118 250 Q200 274 286 250 L286 262 Q200 288 118 262 Z", fill=WOOD))
    # braço que desce e vira a perna da frente, numa peça só
    b.append(_membro(f"M306 192 Q210 196 150 206 Q126 212 126 240 L122 {_y_balanco(122) - 4:.1f}", 12))
    # rótulos
    b.append(t(20, 144, "braço que flui", 13.5, 600, anchor="start"))
    b.append(t(20, 161, "para a perna", 13.5, 600, anchor="start"))
    b.append(guia(70, 168, 126, 222))
    b.append(t(200, 318, "assento esculpido", 13.5, 600))
    b.append(guia(200, 304, 200, 279))
    b.append(t(30, 400, "frente", 12.5, fill=GREEN, anchor="start"))
    b.append(t(388, 400, "trás", 12.5, fill=GREEN, anchor="end"))
    b.append(guia(330, 424, 344, _y_balanco(344) + 2))
    b.append(t(200, 446, "balanço longo para trás:", 15, 600))
    b.append(t(200, 465, "impede que a cadeira tombe para trás", 13.5, fill=RED))
    H = round(H_(492, title))
    return frame(title, H, "".join(b))[0]


def l8_maloof_junta():
    title = "O princípio da junta Maloof"
    b = []
    # 1 · canto do assento visto de cima
    b.append(t(20, 104, "1 · O canto do assento, visto de cima", 14.5, 600, anchor="start"))
    b.append(p("M40 124 L260 124 L260 178 L214 178 L214 230 L40 230 Z", fill=WOOD))
    b.append(r(208, 172, 66, 66, fill="none", stroke=GREEN, sw=2, rx=2, extra=' stroke-dasharray="6 4"'))
    b.append(t(127, 182, "assento", 14, 600))
    b.append(t(380, 150, "entalhe", 13, anchor="end"))
    b.append(t(380, 166, "no canto", 13, anchor="end"))
    b.append(guia(322, 170, 238, 190))
    b.append(t(380, 214, "a perna", 13, fill=GREEN, anchor="end"))
    b.append(t(380, 230, "entra aqui", 13, fill=GREEN, anchor="end"))
    b.append(linha_div(258))
    # 2 · em corte: rebaixos, lingueta e canal
    b.append(t(20, 288, "2 · Em corte: a lingueta e o canal", 14.5, 600, anchor="start"))
    b.append(p("M40 330 L238 330 L238 342 L262 342 L262 366 L238 366 L238 378 L40 378 Z", fill=WOOD))
    b.append(p("M290 306 L346 306 L346 404 L290 404 L290 366 L314 366 L314 342 L290 342 Z", fill=WOOD))
    b.append(seta(196, 396, 252, 396, sw=2))
    b.append(t(120, 358, "assento", 14, 600))
    b.append(t(318, 428, "perna", 14, 600))
    b.append(t(20, 316, "rebaixos em cima e embaixo", 12.5, anchor="start"))
    b.append(guia(140, 320, 244, 336))
    b.append(t(150, 420, "a lingueta entra no canal", 12.5, fill=GREEN))
    b.append(t(372, 300, "canal", 12.5, anchor="end"))
    b.append(guia(360, 304, 306, 352))
    b.append(linha_div(450))
    # 3 · montada e esculpida
    b.append(t(20, 480, "3 · Montada e esculpida", 14.5, 600, anchor="start"))
    b.append(p("M40 520 L270 520 Q290 520 292 500 L292 494 L348 494 L348 610 L292 610 L292 588 Q290 568 270 568 L40 568 Z", fill=WOOD))
    b.append(tracejado(338, 544, 250, 544, color=INK))
    b.append(c(338, 544, 7, fill=WOOD_LINE, stroke=INK, sw=1.5))
    b.append(t(120, 549, "assento", 14, 600))
    b.append(t(20, 640, "colada e parafusada; o parafuso fica sob", 12.5, anchor="start"))
    b.append(t(20, 657, "um tampão de madeira, e a junta é esculpida", 12.5, anchor="start"))
    b.append(t(20, 674, "até assento e perna parecerem uma peça só", 12.5, anchor="start"))
    H = round(H_(700, title))
    return frame(title, H, "".join(b))[0]


# ----- Curso de cadeiras -----
def l8_cadeira_etapas():
    title = "O caminho da semana"
    b = []
    etapas = [("Desenho", "papel milimetrado, em escala"),
              ("Maquete", "pequena, para ver a forma"),
              ("Mock-up 1:1", "madeira barata: cedro úmido,|compensado ou MDF"),
              ("Um dia…", "a cadeira na madeira definitiva")]
    b.append(t(20, 102, "no curso, de segunda a sexta", 13, 600, GREEN, "start"))
    y = 116
    for i, (nome, sub) in enumerate(etapas):
        if i == 3:
            y += 30
            b.append(t(20, y - 4, "depois do curso", 13, 600, GREEN, "start"))
            y += 12
        subs = sub.split("|")
        hh = 52 + 18 * (len(subs) - 1)
        dash = ' stroke-dasharray="6 4"' if i == 3 else ""
        b.append(r(28, y, 344, hh, fill=CREAM if i < 3 else BG, stroke=INK, rx=9, extra=dash))
        b.append(c(54, y + hh / 2, 13, fill=GREEN if i < 3 else GOLD, stroke=BG))
        b.append(t(54, y + hh / 2 + 5, str(i + 1), 13, 700, BG))
        b.append(t(78, y + 22, nome, 15, 600, anchor="start"))
        for k, ln in enumerate(subs):
            b.append(t(78, y + 41 + 18 * k, ln, 12.5, anchor="start"))
        if i < 2:
            b.append(seta(200, y + hh + 2, 200, y + hh + 14, sw=2, head=6))
        y += hh + 18 if i < 2 else hh
    H = round(H_(y + 26, title))
    return frame(title, H, "".join(b))[0]


# ----- Daniel Stopa -----
def l8_stopa_linha():
    return linha_tempo("Linha do tempo de Daniel Stopa e do Stopa Lab", [
        ("2007", "Casa Stopa", "móveis sob medida, SP"),
        ("2016", "Stopa Lab", "madeira e ensino"),
        ("mai/2017", "Canal no YouTube", ""),
        ("ago/2019", "Marcenarias do Brasil", "8 episódios"),
        ("ago/2020", "Morte de Daniel", "o projeto continua")])


def l8_stopa_episodios():
    return etapas_lista("Os oito episódios", [
        ("Rumo ao Sul", "os polos moveleiros"),
        ("O Brasil colonial e sua produção", "a Estrada Real"),
        ("Uma revolução chamada MDF", "as últimas três décadas"),
        ("Fora da caixinha", "marcenarias fora do convencional"),
        ("Marcenaria sustentável", "o uso responsável da madeira"),
        ("Os nossos japoneses", "a imigração japonesa"),
        ("Design do Brasil", "tradição artesanal e grandes designers"),
        ("Paixão e ofício", "hobbistas e profissionais")])


# ----- ISHITANI FURNITURE: koshikake ari tsugi -----
ISH_EXPLODIDA = [('164.1,253.6 302.2,333.4 302.2,289.9 279.6,276.8 279.6,233.3 164.1,166.6', '#d9c49a'), ('360.0,300.0 302.2,333.4 302.2,289.9 360.0,256.5', '#bfa577'), ('337.4,243.4 360.0,256.5 302.2,289.9 279.6,276.8', '#efe3c8'), ('319.8,253.6 293.4,228.2 253.3,251.4 297.2,266.6', '#bfa577'), ('319.8,253.6 293.4,228.2 293.4,184.7 319.8,210.1', '#d9c49a'), ('293.4,228.2 253.3,251.4 253.3,207.9 293.4,184.7', '#bfa577'), ('337.4,243.4 319.8,253.6 319.8,210.1 337.4,199.9', '#bfa577'), ('297.2,266.6 279.6,276.8 279.6,233.3 297.2,223.2', '#bfa577'), ('221.9,133.2 337.4,199.9 319.8,210.1 293.4,184.7 253.3,207.9 297.2,223.2 279.6,233.3 164.1,166.6', '#efe3c8'), ('334.9,121.7 290.9,106.4 290.9,62.9 334.9,78.2', '#c9d1c4'), ('339.9,188.3 478.0,268.1 478.0,181.1 317.3,88.3 317.3,131.8 339.9,144.8', '#c9d1c4'), ('535.8,234.8 478.0,268.1 478.0,181.1 535.8,147.8', '#aab6a5'), ('535.8,147.8 478.0,181.1 317.3,88.3 334.9,78.2 290.9,62.9 331.1,39.7 357.5,65.1 375.1,55.0', '#e6e9e2')]


def l8_ishitani_explodida():
    title = "O encaixe peça por peça"
    s, x0, y0, ox, oy = 0.95, 200, 180, 350, 40
    b = []
    for pts, fill in ISH_EXPLODIDA:
        b.append(poly(tr_pts(pts, s, x0, y0, ox, oy), fill, sw=1.3))
    X = lambda x: x0 + s * (x - ox)
    Y = lambda y: y0 + s * (y - oy)
    b.append(seta(X(311), Y(103), X(311), Y(147), color=GOLD, sw=2.5))
    b.append(t(380, 104, "男木 ogi — peça macho", 14, 600, anchor="end"))
    b.append(t(380, 121, "entra de cima", 13, fill=GREEN, anchor="end"))
    b.append(guia(330, 128, X(430), Y(112)))
    b.append(t(20, 172, "a cauda alarga", 13, anchor="start"))
    b.append(t(20, 188, "para a ponta", 13, anchor="start"))
    b.append(guia(104, 183, X(324.6), Y(59.5)))
    b.append(t(20, 228, "aba que pousa", 13, anchor="start"))
    b.append(t(20, 244, "no assento", 13, anchor="start"))
    b.append(guia(96, 238, X(332.6), Y(105.5)))
    b.append(t(380, 492, "腰掛け koshikake: o assento", 13, anchor="end"))
    b.append(guia(310, 480, X(354.7), Y(254)))
    b.append(t(20, 518, "蟻 ari: encaixe em rabo de andorinha", 13, anchor="start"))
    b.append(guia(60, 506, X(284.9), Y(252)))
    b.append(t(20, 552, "女木 megi — peça fêmea (recebe)", 14, 600, anchor="start"))
    H = round(H_(578, title))
    return frame(title, H, "".join(b))[0]


# vistas ortogonais: coordenadas do desenho original (fêmea à esquerda, macho à direita)
ISH_F_LADO = "78,215 190,215 190,167 161.2,167 161.2,119 78,119"
ISH_M_LADO_SEP = "190,151 302,151 302,55 116.4,55 116.4,103 190,103"
ISH_M_LADO_MONT = "190,215 302,215 302,119 116.4,119 116.4,167 190,167"
ISH_F_PLANTA = "78,300 161.2,300 161.2,322.4 116.4,311.2 116.4,362.4 161.2,351.2 161.2,373.6 78,373.6"
ISH_ASSENTO_PLANTA = "161.2,300 190,300 190,373.6 161.2,373.6"
ISH_M_PLANTA_SEP = "356.4,300 356.4,373.6 215.6,373.6 215.6,351.2 170.8,362.4 170.8,311.2 215.6,322.4 215.6,300"
ISH_M_PLANTA_MONT = "302,300 302,373.6 161.2,373.6 161.2,351.2 116.4,362.4 116.4,311.2 161.2,322.4 161.2,300"


def l8_ishitani_vistas():
    title = "De lado e de cima"
    s = 1.2
    b = []
    X = lambda x: 34 + s * (x - 78)
    # 1 · de lado, separadas (y original 55 a 215)
    b.append(t(20, 102, "De lado · peças separadas", 14.5, 600, GREEN, "start"))
    Y1 = lambda y: 118 + s * (y - 55)
    b.append(poly(tr_pts(ISH_F_LADO, s, 34, 118, 78, 55), FEM))
    b.append(r(X(116.4), Y1(119), s * 44.8, s * 48, fill="none", stroke=INK, sw=1.3, rx=0, extra=' stroke-dasharray="5 4"'))
    b.append(poly(tr_pts(ISH_M_LADO_SEP, s, 34, 118, 78, 55), MACHO))
    b.append(tracejado(X(161.2), Y1(55), X(161.2), Y1(103)))
    b.append(t(X(138.8), Y1(113) + 4, "encaixe (tracejado)", 11.5))
    b.append(t(X(175.6), Y1(215) + 22, "assento", 12.5))
    b.append(guia(X(175.6), Y1(215) + 9, X(175.6), Y1(195)))
    y = Y1(215) + 58
    b.append(linha_div(y - 16))
    # 2 · de lado, montado (y original 119 a 215)
    b.append(t(20, y + 10, "De lado · montado", 14.5, 600, GREEN, "start"))
    Y2 = lambda yy: y + 26 + s * (yy - 119)
    b.append(poly(tr_pts(ISH_F_LADO, s, 34, y + 26, 78, 119), FEM))
    b.append(poly(tr_pts(ISH_M_LADO_MONT, s, 34, y + 26, 78, 119), MACHO))
    b.append(tracejado(X(161.2), Y2(119), X(161.2), Y2(167)))
    b.append(tracejado(X(116.4), Y2(167), X(161.2), Y2(167)))
    y = Y2(215) + 40
    b.append(linha_div(y - 16))
    # 3 · de cima, separadas (y original 300 a 373.6)
    b.append(t(20, y + 10, "De cima · peças separadas", 14.5, 600, GREEN, "start"))
    Y3 = lambda yy: y + 30 + s * (yy - 300)
    b.append(poly(tr_pts(ISH_F_PLANTA, s, 34, y + 30, 78, 300), FEM_TOP))
    b.append(poly(tr_pts(ISH_ASSENTO_PLANTA, s, 34, y + 30, 78, 300), FEM_DARK))
    b.append(poly(tr_pts(ISH_M_PLANTA_SEP, s, 34, y + 30, 78, 300), MACHO_TOP))
    b.append(p(f"M{X(116.4):.1f} {Y3(311.2):.1f} L{X(116.4):.1f} {Y3(362.4):.1f}", stroke=GOLD, sw=3))
    b.append(p(f"M{X(161.2):.1f} {Y3(322.4):.1f} L{X(161.2):.1f} {Y3(351.2):.1f}", stroke=GOLD, sw=3))
    b.append(t(X(116.4), Y3(300) - 8, "larga", 12, fill=GOLD))
    b.append(t(X(150), Y3(373.6) + 18, "boca estreita", 12, fill=GOLD))
    y = Y3(373.6) + 50
    b.append(linha_div(y - 16))
    # 4 · de cima, montado
    b.append(t(20, y + 10, "De cima · montado", 14.5, 600, GREEN, "start"))
    Y4 = lambda yy: y + 26 + s * (yy - 300)
    b.append(poly(tr_pts(ISH_F_PLANTA, s, 34, y + 26, 78, 300), FEM_TOP))
    b.append(poly(tr_pts(ISH_ASSENTO_PLANTA, s, 34, y + 26, 78, 300), FEM_DARK))
    b.append(poly(tr_pts(ISH_M_PLANTA_MONT, s, 34, y + 26, 78, 300), MACHO_TOP, extra=' fill-opacity="0.85"'))
    y = Y4(373.6) + 30
    for ln in textwrap.wrap("Fêmea em bege, macho em verde-claro. Na planta, o retângulo escuro é o assento; o macho cobre o assento e a cauda.", 48):
        y += 19
        b.append(t(20, y, ln, 13, fill=GREEN, anchor="start", italic=True))
    H = round(H_(y + 26, title))
    return frame(title, H, "".join(b))[0]


# montagem: peças do desenho original, já sem o deslocamento de cada etapa
ISH_MONT_F = "76.5,200 150,200 150,168.5 131.1,168.5 131.1,137 76.5,137"
ISH_MONT_M = "150,{a} 223.5,{a} 223.5,{c} 101.6,{c} 101.6,{b} 150,{b}"  # a = base, c = topo, b = meio


def l8_ishitani_montagem():
    title = "A montagem em três tempos"
    s = 1.3
    X = lambda x: 200 + s * (x - 150)
    b = []
    y = 102
    for n, (rot, topo) in enumerate([("1. O macho chega por cima", 63.5),
                                      ("2. A cauda entra no encaixe", 107.6),
                                      ("3. A aba senta no assento", 137.0)], 1):
        b.append(t(20, y, rot, 14.5, 600, anchor="start"))
        top_desenho = min(topo - 16, 137) if n < 3 else 137
        oy = top_desenho
        y0 = y + 18
        Y = lambda yy: y0 + s * (yy - oy)
        b.append(poly(tr_pts(ISH_MONT_F, s, 200, y0, 150, oy), FEM))
        b.append(r(X(101.6), Y(137), s * 29.4, s * 31.5, fill="none", stroke=INK, sw=1.3, rx=0, extra=' stroke-dasharray="5 4"'))
        mpts = ISH_MONT_M.format(a=topo + 63, b=topo + 31.5, c=topo)
        b.append(poly(tr_pts(mpts, s, 200, y0, 150, oy), MACHO))
        b.append(tracejado(X(131.1), Y(topo), X(131.1), Y(topo + 31.5)))
        if n < 3:
            b.append(seta(X(207.7), Y(topo - 16), X(207.7), Y(topo + 2), color=GOLD, sw=2.5))
        y = Y(200) + 44
        if n < 3:
            b.append(linha_div(y - 20))
    for ln in textwrap.wrap("Nenhuma força lateral: o encaixe se fecha com a gravidade e um ou dois golpes de macete.", 48):
        b.append(t(20, y, ln, 13, fill=GREEN, anchor="start", italic=True))
        y += 19
    H = round(H_(y + 12, title))
    return frame(title, H, "".join(b))[0]


ISH_PESO_F = "95.5,190 190,190 190,149.5 165.7,149.5 165.7,109 95.5,109"
ISH_PESO_M = "190,190 284.5,190 284.5,109 127.9,109 127.9,149.5 190,149.5"
ISH_TRACAO_F = "425,95 503,95 503,116 461,105.5 461,153.5 503,143 503,164 425,164"
ISH_TRACAO_ASS = "503,95 530,95 530,164 503,164"
ISH_TRACAO_M = "635,95 635,164 503,164 503,143 461,153.5 461,105.5 503,116 503,95"


def l8_ishitani_forcas():
    title = "Peso e tração"
    b = []
    # peso: vista de lado
    s = 1.4
    X = lambda x: 200 + s * (x - 190)
    b.append(t(20, 102, "Peso: quem carrega é o assento", 14.5, 600, GREEN, "start"))
    y0 = 186; oy = 109
    Y = lambda yy: y0 + s * (yy - oy)
    b.append(poly(tr_pts(ISH_PESO_F, s, 200, y0, 190, oy), FEM))
    b.append(r(X(127.9), Y(109), s * 37.8, s * 40.5, fill="none", stroke=INK, sw=1.3, rx=0, extra=' stroke-dasharray="5 4"'))
    b.append(poly(tr_pts(ISH_PESO_M, s, 200, y0, 190, oy), MACHO))
    b.append(tracejado(X(165.7), Y(109), X(165.7), Y(149.5)))
    b.append(seta(X(246.7), 124, X(246.7), Y(109) - 4, color=GOLD, sw=3))
    b.append(t(X(246.7) + 12, 140, "carga", 13, anchor="start"))
    b.append(seta(X(177.8), Y(190) + 62, X(177.8), Y(152), color=GOLD, sw=3))
    b.append(t(X(177.8) + 12, Y(190) + 56, "apoio no assento", 13, anchor="start"))
    y = Y(190) + 92
    b.append(linha_div(y - 18))
    # tração: vista de cima
    s2 = 1.2
    X2 = lambda x: 200 + s2 * (x - 530)
    b.append(t(20, y + 10, "Tração: quem segura é a cauda", 14.5, 600, GREEN, "start"))
    y0 = y + 36; oy = 95
    Y2 = lambda yy: y0 + s2 * (yy - oy)
    b.append(poly(tr_pts(ISH_TRACAO_F, s2, 200, y0, 530, oy), FEM_TOP))
    b.append(poly(tr_pts(ISH_TRACAO_ASS, s2, 200, y0, 530, oy), FEM_DARK))
    b.append(poly(tr_pts(ISH_TRACAO_M, s2, 200, y0, 530, oy), MACHO_TOP, extra=' fill-opacity="0.8"'))
    b.append(seta(X2(615), Y2(129.5), X2(645), Y2(129.5), color=GOLD, sw=3))
    b.append(t(X2(650) + 6, Y2(129.5) + 5, "puxão", 13, anchor="start"))
    b.append(seta(X2(501.9), Y2(100.2), X2(482.9), Y2(109.2), color=INK, sw=1.6, head=6))
    b.append(seta(X2(501.9), Y2(158.7), X2(482.9), Y2(149.7), color=INK, sw=1.6, head=6))
    y = Y2(164) + 34
    for ln in ("as faces inclinadas travam a cauda", "como uma cunha"):
        b.append(t(200, y, ln, 13.5, fill=GREEN, italic=True))
        y += 19
    H = round(H_(y + 12, title))
    return frame(title, H, "".join(b))[0]


ISH_FAMILIA = [
    ("蟻継ぎ ari tsugi", "cauda simples, sem assento",
     "222.5,84 222.5,141.5 140,141.5 140,124 105,132.8 105,92.8 140,101.5 140,84",
     "105,250 222.5,250 222.5,175 105,175", "a mais rápida; pede apoio por baixo"),
    ("腰掛け蟻継ぎ koshikake ari tsugi", "cauda + assento",
     "462.5,84 462.5,141.5 357.5,141.5 357.5,124 322.5,132.8 322.5,92.8 357.5,101.5 357.5,84",
     "380,250 462.5,250 462.5,175 322.5,175 322.5,212.5 380,212.5", "soleiras, vigas e a cama do Ishitani"),
    ("腰掛け鎌継ぎ koshikake kama tsugi", "cabeça de \"foice\" + assento",
     "702.5,84 702.5,141.5 597.5,141.5 597.5,120.2 570,120.2 567.5,131.5 542.5,126.5 542.5,99 567.5,94 570,105.2 597.5,105.2 597.5,84",
     "620,250 702.5,250 702.5,175 562.5,175 562.5,212.5 620,212.5", "segura mais tração; mais trabalhosa"),
]


def _bbox(pts):
    xs = [float(pr.split(",")[0]) for pr in pts.split()]
    ys = [float(pr.split(",")[1]) for pr in pts.split()]
    return min(xs), min(ys), max(xs), max(ys)


def l8_ishitani_familia():
    title = "A família do encaixe"
    b = []
    y = 100
    s = 1.05
    for i, (nome, sub, planta, lado, nota) in enumerate(ISH_FAMILIA):
        b.append(t(20, y, nome, 15, 600, anchor="start"))
        b.append(t(20, y + 19, sub, 13, fill=GREEN, anchor="start"))
        yl = y + 42
        b.append(t(40, yl, "de cima", 11.5, fill=GREEN, anchor="start"))
        b.append(t(236, yl, "de lado", 11.5, fill=GREEN, anchor="start"))
        x0, y0p, x1, y1p = _bbox(planta)
        b.append(poly(tr_pts(planta, s, 196 - s * (x1 - x0), yl + 12 + (79 - s * (y1p - y0p)) / 2, x0, y0p), MACHO_TOP))
        x0, y0l, x1, y1l = _bbox(lado)
        b.append(poly(tr_pts(lado, s, 380 - s * (x1 - x0), yl + 12, x0, y0l), MACHO))
        b.append(t(20, yl + 112, nota, 13, anchor="start", italic=True))
        y = yl + 150
        if i < 2:
            b.append(linha_div(y - 22))
    H = round(H_(y - 10, title))
    return frame(title, H, "".join(b))[0]


ISH_CORTE_M_LADO = "150,170 290,170 290,50 58,50 58,110 150,110"
ISH_CORTE_M_PLANTA = "290,215 290,307 114,307 114,279 58,293 58,229 114,243 114,215"


def l8_ishitani_corte():
    title = "Como se corta a peça macho"
    s = 1.2
    X = lambda x: 30 + s * (x - 36)
    Y = lambda y: 128 + s * (y - 44)
    b = []
    b.append(t(20, 100, "De lado (em cima) e de cima (embaixo).", 13.5, anchor="start"))
    b.append(t(20, 118, "Em dourado, os cortes de serra.", 13.5, fill=GOLD, anchor="start"))
    b.append(r(X(58), Y(50), s * 232, s * 120, fill="none", stroke="#8a7a5a", sw=1.3, rx=0, extra=' stroke-dasharray="5 4"'))
    b.append(poly(tr_pts(ISH_CORTE_M_LADO, s, 30, 128, 36, 44), MACHO))
    b.append(p(f"M{X(58):.1f} {Y(110):.1f} L{X(150):.1f} {Y(110):.1f} L{X(150):.1f} {Y(170):.1f}", stroke=GOLD, sw=3.5))
    b.append(r(X(58), Y(215), s * 232, s * 92, fill="none", stroke="#8a7a5a", sw=1.3, rx=0, extra=' stroke-dasharray="5 4"'))
    b.append(poly(tr_pts(ISH_CORTE_M_PLANTA, s, 30, 128, 36, 44), MACHO_TOP))
    for (x1, y1, x2, y2) in ((114, 279, 58, 293), (114, 243, 58, 229), (114, 215, 114, 243), (114, 279, 114, 307)):
        b.append(p(f"M{X(x1):.1f} {Y(y1):.1f} L{X(x2):.1f} {Y(y2):.1f}", stroke=GOLD, sw=3.5))
    for n, (cx, cy) in enumerate([(312, 56), (36, 261), (86, 128), (130, 201), (90, 327)], 1):
        b.append(num(X(cx) if n != 2 else X(cx) + 6, Y(cy), n))
    passos = ["Riscar com graminho e esquadro em todas as faces.",
              "De cima: serrar os flancos da cauda, a favor do fio, até a linha do assento.",
              "De lado: serrar na horizontal e no ombro, e tirar o bloco de baixo.",
              "De cima: serrar os ombros ao lado da cauda e limpar com formão.",
              "Provar na fêmea: entra firme, com o macete."]
    y = Y(338) + 34
    for n, txt in enumerate(passos, 1):
        b.append(num(32, y - 5, n, rr=10))
        for k, ln in enumerate(textwrap.wrap(txt, 42)):
            b.append(t(52, y + 19 * k, ln, 13.5, anchor="start"))
        y += 19 * len(textwrap.wrap(txt, 42)) + 14
    H = round(H_(y + 10, title))
    return frame(title, H, "".join(b))[0]


# ----- Nick Engler -----
ENGLER_VOLUMES = [("Wood and Woodworking Materials", "#1d3a2c"), ("Using Hand Tools", "#7f9a86"),
                  ("Joining Wood", "#a8743a"), ("Routing and Shaping", "#c9a07a"), ("Advanced Routing", "#6b4a2a"),
                  ("Making Jigs and Fixtures", "#1d3a2c"), ("Workbenches and Shop Furniture", "#7f9a86"),
                  ("Making Tables and Chairs", "#a8743a"), ("Making Desks and Bookcases", "#c9a07a"),
                  ("Making Boxes and Chests", "#6b4a2a"), ("Gluing and Clamping", "#1d3a2c"), ("Finishing", "#7f9a86"),
                  ("Finish Carpentry", "#a8743a"), ("Using the Scroll Saw", "#c9a07a"),
                  ("Complete Index & Shop Manual", "#6b4a2a"), (None, "#1d3a2c"), (None, "#7f9a86"),
                  (None, "#a8743a"), (None, "#c9a07a"), (None, "#6b4a2a"), (None, "#1d3a2c")]


def l8_engler_estante():
    title = "A coleção inteira na estante"
    b = []
    y = 96
    claros = ("#c9a07a", "#7f9a86")
    for i, (nome, cor) in enumerate(ENGLER_VOLUMES):
        w = 300 + (17 * i) % 44
        x = (400 - w) / 2
        b.append(r(x, y, w, 21, fill=cor, stroke=INK, sw=1.2, rx=2))
        if nome:
            b.append(t(200, y + 15, nome, 12.5, 600, INK if cor in claros else BG))
        y += 23
    b.append(r(30, y + 2, 340, 8, fill=WOOD_LINE, stroke=INK, sw=1.2, rx=1))
    y += 36
    b.append(t(200, y, "The Workshop Companion · Rodale Press", 13.5, 600, GREEN))
    b.append(t(200, y + 19, "21 volumes, mais de 2.600 páginas", 13, fill=GREEN, italic=True))
    H = round(H_(y + 44, title))
    return frame(title, H, "".join(b))[0]


def l8_engler_linha():
    return linha_tempo("Linha do tempo dos livros e do canal", [
        ("1990", "American Country Furniture", ""),
        ("anos 1990", "Workshop Companion", "21 volumes, Rodale"),
        ("1997", "Woodworking Wisdom", "o livro único"),
        ("1998", "Weekend Projects Plus", "40 projetos"),
        ("out/2018", "Canal no YouTube", "mais de 1 milhão de inscritos (dez/2026)")])


# ----- O artífice -----
def l8_sennett_partes():
    title = "As três partes do livro"
    partes = [("Parte I", "O artífice como pessoa", "guildas, Stradivari, Diderot, Ruskin"),
              ("Parte II", "O ofício como habilidade", "mão, repetição, ferramentas, material"),
              ("Parte III", "O trabalho bem feito", "um valor ao alcance de quase todos")]
    b = []
    y = 96
    for i, (parte, nome, sub) in enumerate(partes):
        b.append(r(28, y, 344, 84, fill=PALE if i == 1 else CREAM, stroke=INK, rx=10))
        b.append(t(46, y + 26, parte, 13, 700, GREEN, "start"))
        b.append(t(46, y + 50, nome, 17, 600, anchor="start"))
        b.append(t(46, y + 70, sub, 13, anchor="start"))
        y += 96
    y += 14
    for ln in ("a Parte II é a que mais interessa", "a quem trabalha com madeira"):
        b.append(t(20, y, ln, 13.5, fill=GREEN, anchor="start", italic=True))
        y += 19
    H = round(H_(y + 12, title))
    return frame(title, H, "".join(b))[0]


def l8_sennett_arendt():
    title = "Fazer e pensar"
    b = []
    b.append(t(20, 104, "Hannah Arendt", 16, 600, anchor="start"))
    b.append(r(40, 122, 130, 50, fill=CREAM, stroke=INK, rx=9))
    b.append(t(105, 153, "fazer", 16, 600))
    b.append(seta(176, 147, 222, 147, color=INK, sw=2))
    b.append(r(230, 122, 130, 50, fill=CREAM, stroke=INK, rx=9))
    b.append(t(295, 153, "pensar", 16, 600))
    b.append(t(200, 198, "primeiro executa, depois discute", 13.5, fill=GREEN, italic=True))
    b.append(linha_div(222))
    b.append(t(20, 256, "Richard Sennett", 16, 600, anchor="start"))
    b.append(r(40, 274, 130, 50, fill=PALE, stroke=INK, rx=9))
    b.append(t(105, 305, "mão", 16, 600))
    b.append(seta(178, 290, 222, 290, color=GREEN, sw=2))
    b.append(seta(222, 308, 178, 308, color=GREEN, sw=2))
    b.append(r(230, 274, 130, 50, fill=PALE, stroke=INK, rx=9))
    b.append(t(295, 305, "cabeça", 16, 600))
    b.append(t(200, 350, "fazer é pensar: as duas trabalham juntas", 13.5, fill=GREEN, italic=True))
    H = round(H_(376, title))
    return frame(title, H, "".join(b))[0]


def l8_sennett_trilogia():
    title = "A trilogia do Homo faber"
    livros = [("O artífice", "o fazer"), ("Juntos", "a cooperação"), ("Construir e habitar", "a cidade")]
    b = []
    y = 96
    for i, (nome, tema) in enumerate(livros):
        b.append(r(60, y, 280, 62, fill=CREAM if i else PALE, stroke=INK, rx=10))
        b.append(t(200, y + 28, nome, 17, 600))
        b.append(t(200, y + 48, tema, 13.5, fill=GREEN))
        if i < 2:
            b.append(seta(200, y + 64, 200, y + 82, color=INK, sw=2, head=6))
        y += 86
    y += 6
    for ln in ("trilogia do Homo faber · todos publicados", "no Brasil pela Record"):
        b.append(t(200, y, ln, 13, fill=GREEN, italic=True))
        y += 19
    H = round(H_(y + 12, title))
    return frame(title, H, "".join(b))[0]


# ----- Sites pelo mundo -----
def l8_sites_linguas():
    title = "Quantidade de sites por língua"
    dados = [("Inglês · EUA", 18), ("Francês", 11), ("Espanhol", 11), ("Inglês · Reino Unido", 10),
             ("Português", 10), ("Inglês · Canadá", 3)]
    b = []
    y = 104
    for nome, v in dados:
        b.append(t(24, y, nome, 14.5, 600, anchor="start"))
        w = 300 * v / 18
        b.append(r(24, y + 9, w, 24, fill=GREEN if v == 18 else WOOD, stroke="none", rx=4))
        b.append(t(24 + w + 8, y + 27, str(v), 14, 600, anchor="start"))
        y += 62
    for ln in ("número de sites, revistas e canais", "por língua neste artigo"):
        b.append(t(24, y, ln, 13, fill=GREEN, anchor="start", italic=True))
        y += 19
    H = round(H_(y + 12, title))
    return frame(title, H, "".join(b))[0]


def l8_sites_comecar():
    title = "Três sites para começar pelos Estados Unidos"
    sites = [("Lost Art Press", "editora de Schwarz e Hoffman"), ("Mortise & Tenon", "revista de trabalho manual"),
             ("Wood and Shop", "ferramentas manuais")]
    b = []
    y = 96
    for i, (nome, sub) in enumerate(sites):
        b.append(r(40, y, 320, 64, fill=CREAM, stroke=INK, rx=10))
        b.append(c(66, y + 32, 13, fill=GREEN, stroke=BG))
        b.append(t(66, y + 37, str(i + 1), 13, 700, BG))
        b.append(t(92, y + 28, nome, 16, 600, anchor="start"))
        b.append(t(92, y + 48, sub, 13, anchor="start"))
        y += 76
    y += 10
    for ln in ("para quem se interessa por trabalho à mão,", "os três primeiros endereços nos EUA"):
        b.append(t(200, y, ln, 13, fill=GREEN, italic=True))
        y += 19
    H = round(H_(y + 12, title))
    return frame(title, H, "".join(b))[0]


DIAGRAMAS_L8 = {
    "l8-maloof-linha": l8_maloof_linha,
    "l8-maloof-balanco": l8_maloof_balanco,
    "l8-maloof-junta": l8_maloof_junta,
    "l8-cadeira-etapas": l8_cadeira_etapas,
    "l8-stopa-linha": l8_stopa_linha,
    "l8-stopa-episodios": l8_stopa_episodios,
    "l8-ishitani-explodida": l8_ishitani_explodida,
    "l8-ishitani-vistas": l8_ishitani_vistas,
    "l8-ishitani-montagem": l8_ishitani_montagem,
    "l8-ishitani-forcas": l8_ishitani_forcas,
    "l8-ishitani-familia": l8_ishitani_familia,
    "l8-ishitani-corte": l8_ishitani_corte,
    "l8-engler-estante": l8_engler_estante,
    "l8-engler-linha": l8_engler_linha,
    "l8-sennett-partes": l8_sennett_partes,
    "l8-sennett-arendt": l8_sennett_arendt,
    "l8-sennett-trilogia": l8_sennett_trilogia,
    "l8-sites-linguas": l8_sites_linguas,
    "l8-sites-comecar": l8_sites_comecar,
}


# ---------- Madeiras (7/12/2026): "Como escolher madeira" (md-) e
# "Como secar e armazenar madeira" (ma-). Em pé, 400 px, uma etapa por linha.
AGUA = "#5c7f8f"; SOL = "#d9ad52"; CASCA = "#7d6045"


def md_veios(x, y, w, h):
    """Dois veios longos dentro de uma tábua vista de lado ou de cima."""
    return (p(f"M{x+6} {y+h*0.38:.1f} Q{x+w*0.45:.1f} {y+h*0.12:.1f} {x+w-6} {y+h*0.45:.1f}", stroke=WOOD_LINE, sw=1) +
            p(f"M{x+6} {y+h*0.72:.1f} Q{x+w*0.6:.1f} {y+h*0.95:.1f} {x+w-6} {y+h*0.66:.1f}", stroke=WOOD_LINE, sw=1))


def md_tabua(x, y, w, h=14, fill=WOOD):
    return r(x, y, w, h, fill=fill, stroke=WOOD_LINE, sw=1.5, rx=1) + md_veios(x, y, w, h)


def md_equilibrio():
    title = "Umidade de equilíbrio a cerca de 21 °C"
    b = []
    b.append(t(20, 100, "1 · A madeira acompanha o ar", 16, 600, anchor="start"))
    X0, X1, Y0, K = 64, 372, 380, 10.6

    def xr(rh):
        return X0 + (rh - 10) / 80 * (X1 - X0)

    def ym(mc):
        return Y0 - mc * K
    top = ym(22)
    b.append(r(xr(70), top, xr(90) - xr(70), Y0 - top, fill=PALE, stroke="none", sw=0, rx=0, extra=' opacity=".6"'))
    b.append(t((xr(70) + xr(90)) / 2, ym(3.2), "ar úmido", 11.5, 600, "#8a6a2a"))
    b.append(t((xr(70) + xr(90)) / 2, ym(1.9), "da serra", 11.5, 600, "#8a6a2a"))
    for v in (0, 5, 10, 15, 20):
        b.append(p(f"M{X0} {ym(v):.1f} L{X1} {ym(v):.1f}", stroke=RULE, sw=1))
        b.append(t(X0 - 8, ym(v) + 4, f"{v}%", 11.5, fill=INK, anchor="end"))
    for rh in (10, 30, 50, 70, 90):
        b.append(t(xr(rh), Y0 + 18, f"{rh}%", 11.5))
    b.append(p(f"M{X0} {Y0} L{X1} {Y0}", stroke=INK, sw=1.5))
    pts = [(10, 2.5), (20, 4.5), (30, 6.2), (40, 7.7), (50, 9.2), (60, 11.0), (70, 13.1), (80, 16.0), (90, 20.5)]
    b.append(p("M" + " L".join(f"{xr(a):.1f} {ym(m):.1f}" for a, m in pts), stroke=GREEN, sw=3))
    for a, m in pts:
        b.append(c(xr(a), ym(m), 3.5, fill=GREEN, stroke=GREEN, sw=1))
    b.append(t(xr(50) - 4, ym(9.2) - 12, "9%", 13, 600, GREEN))
    b.append(t(xr(80) - 16, ym(16) - 8, "16%", 13, 600, GREEN))
    b.append(t(20, 132, "madeira (%)", 12, 600, anchor="start"))
    b.append(t((X0 + X1) / 2, Y0 + 40, "umidade relativa do ar (%)", 12.5, 600))
    b.append(linha_div(446))
    b.append(t(20, 480, "2 · Dois exemplos", 16, 600, anchor="start"))
    for i, (ar, mad) in enumerate((("ar a 50%", "madeira perto de 9%"), ("ar a 80%", "madeira perto de 16%"))):
        y = 514 + i * 34
        b.append(t(20, y, ar, 14, 600, anchor="start"))
        b.append(seta(104, y - 5, 146, y - 5, color=GREEN, sw=2.5, head=7))
        b.append(t(158, y, mad, 14, fill=GREEN, anchor="start"))
    b.append(t(20, 590, "Valores do Wood Handbook (Serviço Florestal dos EUA).", 11.5, fill=GREEN, anchor="start", italic=True))
    H = H_(612, title)
    return frame(title, H, "".join(b))[0]


def md_cortes():
    title = "Tangencial e radial: o que o topo revela"
    b = []
    b.append(t(20, 100, "1 · Duas tábuas da mesma tora", 16, 600, anchor="start"))
    cx, cy = 200, 226
    b.append(c(cx, cy, 102, fill=CASCA, stroke=INK, sw=2))
    b.append(c(cx, cy, 95, fill=CREAM, stroke=WOOD_LINE, sw=1.5))
    for rr in (20, 40, 59, 78):
        b.append(c(cx, cy, rr, fill="none", stroke=WOOD_LINE, sw=1.4))
    b.append(c(cx, cy, 3.5, fill=WOOD_LINE, stroke=WOOD_LINE, sw=1))
    b.append(r(142, 144, 116, 20, fill=PALE, stroke=INK, sw=2, rx=1, extra=' fill-opacity=".92"'))
    b.append(r(190, 240, 20, 78, fill=PALE, stroke=INK, sw=2, rx=1, extra=' fill-opacity=".92"'))
    b.append(p("M96 154 L142 154", stroke=INK, sw=1.2))
    b.append(t(92, 158, "tangencial", 13, 600, anchor="end"))
    b.append(p("M210 300 L308 300", stroke=INK, sw=1.2))
    b.append(t(312, 304, "radial", 13, 600, anchor="start"))
    b.append(t(cx + 10, cy - 6, "medula", 11, fill=INK, anchor="start", italic=True))
    b.append(t(20, 356, "deitadas, vistas pelo topo:", 12.5, fill=GREEN, anchor="start", italic=True))
    b.append(r(30, 368, 150, 28, fill=PALE, stroke=INK, sw=1.8, rx=1))
    for dy in (0, 9):
        b.append(p(f"M36 {393 - dy} Q105 {370 - dy} 174 {393 - dy}", stroke=WOOD_LINE, sw=1.3))
    b.append(r(220, 368, 150, 28, fill=PALE, stroke=INK, sw=1.8, rx=1))
    for xx in range(236, 370, 20):
        b.append(p(f"M{xx} 371 L{xx - 3} 393", stroke=WOOD_LINE, sw=1.3))
    b.append(t(105, 418, "anéis deitados", 13, 600))
    b.append(t(295, 418, "anéis de pé", 13, 600))
    b.append(linha_div(440))
    b.append(t(20, 474, "2 · Quanto a madeira encolhe", 16, 600, anchor="start"))
    for i, (nome, val, w, cor) in enumerate((("tangencial (ao longo dos anéis)", "≈ 8%", 300, "#a8802f"),
                                             ("radial (do centro para fora)", "≈ 4%", 150, GREEN),
                                             ("no comprimento", "0,1 a 0,2%", 4, INK))):
        y = 502 + i * 44
        b.append(t(20, y, nome, 13, anchor="start"))
        b.append(t(380, y, val, 13, 600, cor, anchor="end"))
        b.append(r(20, y + 8, w, 12, fill=cor, stroke="none", sw=0, rx=2))
    b.append(t(20, 640, "médias típicas, da madeira verde até seca", 12, fill=GREEN, anchor="start", italic=True))
    b.append(linha_div(662))
    b.append(t(20, 696, "3 · Por que a tangencial encanoa", 16, 600, anchor="start"))
    b.append(t(100, 724, "antes", 12.5, 600))
    b.append(t(300, 724, "depois de secar", 12.5, 600))
    b.append(t(100, 740, "casca em cima", 11.5, fill=GREEN, italic=True))
    b.append(t(300, 740, "casca em cima", 11.5, fill=GREEN, italic=True))
    b.append(r(30, 752, 140, 28, fill=PALE, stroke=INK, sw=1.8, rx=1))
    for dy in (0, 9):
        b.append(p(f"M36 {777 - dy} Q100 {756 - dy} 164 {777 - dy}", stroke=WOOD_LINE, sw=1.3))
    b.append(seta(180, 768, 218, 768, color=GREEN, sw=2.5, head=7))
    b.append(p("M230 752 Q300 772 370 752 L370 780 Q300 800 230 780 Z", fill=PALE, stroke=INK, sw=1.8))
    b.append(t(200, 826, "a face do lado da casca encolhe mais", 13, 600, GREEN))
    b.append(t(200, 844, "e fica côncava", 13, fill=GREEN))
    H = H_(866, title)
    return frame(title, H, "".join(b))[0]


def md_empenos():
    title = "Os quatro empenos"
    b = []
    rows = (("Encanoamento", "cup", "empeno na largura", "visto pelo topo"),
            ("Arqueamento", "bow", "ao longo da face", "visto pela borda"),
            ("Encurvamento", "crook", "ao longo da borda", "visto pela face"),
            ("Torção", "twist", "em hélice: os cantos", "réguas de torção"))
    for i, (nome, en, desc, vista) in enumerate(rows):
        y = 78 + i * 128
        if i == 0:
            b.append(p(f"M40 {y+34} Q120 {y+66} 200 {y+34} L200 {y+54} Q120 {y+86} 40 {y+54} Z", fill=WOOD, stroke=WOOD_LINE))
            for dy in (0, 8):
                b.append(p(f"M70 {y+60-dy} Q120 {y+70-dy} 170 {y+60-dy}", stroke=WOOD_LINE, sw=1))
        elif i == 1:
            b.append(p(f"M24 {y+80} L216 {y+80}", stroke=RULE, sw=1.5, extra=' stroke-dasharray="5 4"'))
            b.append(p(f"M24 {y+66} Q120 {y+26} 216 {y+66} L216 {y+78} Q120 {y+38} 24 {y+78} Z", fill=WOOD, stroke=WOOD_LINE))
        elif i == 2:
            b.append(p(f"M24 {y+30} L216 {y+30}", stroke=RULE, sw=1.5, extra=' stroke-dasharray="5 4"'))
            b.append(p(f"M24 {y+30} Q120 {y+62} 216 {y+30} L216 {y+64} Q120 {y+96} 24 {y+64} Z", fill=WOOD, stroke=WOOD_LINE))
            b.append(p(f"M34 {y+44} Q120 {y+74} 206 {y+44}", stroke=WOOD_LINE, sw=1))
            b.append(p(f"M34 {y+54} Q120 {y+84} 206 {y+54}", stroke=WOOD_LINE, sw=1))
        else:
            b.append(p(f"M50 {y+84} L190 {y+84} L168 {y+44} L82 {y+36} Z", fill=WOOD, stroke=WOOD_LINE))
            b.append(p(f"M62 {y+40} L188 {y+40}", stroke=GREEN, sw=1.5, extra=' stroke-dasharray="5 4"'))
            b.append(p(f"M30 {y+84} L210 {y+84}", stroke=GREEN, sw=4))
            b.append(p(f"M62 {y+38} L188 {y+46}", stroke=RED, sw=4))
        b.append(t(120, y + 112, vista, 11.5, fill=GREEN, italic=True))
        b.append(t(236, y + 44, nome, 15.5, 600, anchor="start"))
        b.append(t(236, y + 64, "em inglês, " + en, 12.5, fill=GREEN, anchor="start", italic=True))
        b.append(t(236, y + 84, desc, 12.5, anchor="start"))
        if i == 3:
            b.append(t(236, y + 102, "saem do plano", 12.5, anchor="start"))
        if i < 3:
            b.append(linha_div(y + 124))
    H = H_(598, title)
    return frame(title, H, "".join(b))[0]


def md_medir():
    title = "Onde medir a umidade"
    b = []
    b.append(t(20, 100, "1 · Longe das pontas", 16, 600, anchor="start"))
    b.append(r(20, 124, 360, 64, fill=WOOD, stroke=WOOD_LINE, sw=1.5, rx=1))
    b.append(md_veios(20, 124, 360, 64))
    for x0 in (20, 324):
        b.append(r(x0, 124, 56, 64, fill=RED, stroke="none", sw=0, rx=1, extra=' opacity=".28"'))
    for xx in (140, 200, 260):
        b.append(c(xx, 156, 10, fill=GREEN, stroke="#ffffff", sw=2))
        b.append(p(f"M{xx-5} 156 l4 4 l7 -8", stroke="#ffffff", sw=2))
    b.append(t(48, 208, "ponta", 12, 600, RED))
    b.append(t(352, 208, "ponta", 12, 600, RED))
    b.append(t(200, 232, "pelo menos 30 cm da ponta,", 13, 600, GREEN))
    b.append(t(200, 250, "no meio da largura", 13, fill=GREEN))
    b.append(linha_div(272))
    b.append(t(20, 306, "2 · Peça grossa: fora e dentro", 16, 600, anchor="start"))
    b.append(r(90, 334, 220, 80, fill=PALE, stroke=WOOD_LINE, sw=1.5, rx=1))
    b.append(r(112, 354, 176, 40, fill=AGUA, stroke="none", sw=0, rx=12, extra=' opacity=".35"'))
    b.append(t(200, 348, "superfície seca", 11, fill="#8a6a2a"))
    b.append(t(200, 379, "miolo úmido", 12, 600, AGUA))
    for xx in (118, 132):
        b.append(p(f"M{xx} 318 L{xx} 346", stroke=INK, sw=3))
    for xx in (266, 280):
        b.append(p(f"M{xx} 314 L{xx} 336", stroke=STEEL, sw=6))
        b.append(p(f"M{xx} 318 L{xx} 374", stroke=INK, sw=2.5))
    b.append(t(110, 436, "pinos curtos:", 12.5, 600))
    b.append(t(110, 452, "leem a superfície", 12.5))
    b.append(t(290, 436, "eletrodos longos:", 12.5, 600))
    b.append(t(290, 452, "chegam ao miolo", 12.5))
    b.append(linha_div(474))
    b.append(t(20, 508, "3 · Várias leituras", 16, 600, anchor="start"))
    for x0 in (20, 150, 280):
        b.append(r(x0, 528, 100, 26, fill=WOOD, stroke=WOOD_LINE, sw=1.5, rx=1))
        for dx in (34, 66):
            b.append(c(x0 + dx, 541, 6, fill=GREEN, stroke="#ffffff", sw=1.5))
    b.append(t(200, 584, "várias pranchas, vários pontos:", 13, 600, GREEN))
    b.append(t(200, 602, "uma leitura só não diz como está o lote", 13, fill=GREEN))
    b.append(t(200, 632, "perto de 30% ou acima, a leitura perde a precisão", 12.5, fill=RED, italic=True))
    H = H_(654, title)
    return frame(title, H, "".join(b))[0]


def ma_pilha():
    title = "Uma pilha que respira"
    b = []
    b.append(t(20, 100, "1 · Vista de lado", 16, 600, anchor="start"))
    b.append(p("M24 146 L200 124 L376 146 L376 154 L200 132 L24 154 Z", fill=GREEN, stroke=INK, sw=1.5))
    b.append(t(380, 120, "cobertura", 12, 600, GREEN, anchor="end"))
    xs = (34, 140, 246, 352)
    camadas = (172, 196, 220, 244, 268)
    for xx in xs:
        b.append(p(f"M{xx+7} 166 L{xx+7} 322", stroke=GREEN, sw=1, extra=' stroke-dasharray="4 4"'))
    for k, yb in enumerate(camadas):
        b.append(md_tabua(34, yb, 332, 14))
        if k < 4:
            for xx in xs:
                b.append(r(xx, yb + 14, 14, 10, fill=INK, stroke=INK, sw=1, rx=1))
            b.append(seta(4, yb + 19, 28, yb + 19, color=AGUA, sw=2, head=6))
            b.append(seta(372, yb + 19, 396, yb + 19, color=AGUA, sw=2, head=6))
    for xx in xs:
        b.append(r(xx - 5, 282, 24, 40, fill=STEEL, stroke=INK, sw=1.5, rx=2))
    b.append(seta(60, 304, 120, 304, color=AGUA, sw=2, head=6))
    b.append(p("M16 322 L384 322", stroke=INK, sw=2))
    b.append(t(200, 346, "tabiques na mesma vertical dos apoios:", 12.5, 600, GREEN))
    b.append(t(200, 364, "o ar atravessa as camadas e o peso desce reto", 12.5))
    b.append(linha_div(386))
    b.append(t(20, 420, "2 · Medidas de referência", 16, 600, anchor="start"))
    itens = (("ao ar livre", "pelo menos 30 cm de vão sob a pilha"),
             ("na oficina", "apoios de 10 a 15 cm, piso seco"),
             ("tabiques", "20 a 25 mm de espessura"),
             ("espaçamento", "30 a 60 cm; tábua fina, mais perto"),
             ("cobertura", "uns 15 cm acima da última camada"),
             ("parede", "longe, para o ar e a inspeção"))
    for i, (k, v) in enumerate(itens):
        y = 452 + i * 26
        b.append(t(20, y, k, 13, 600, GREEN, anchor="start"))
        b.append(t(126, y, v, 13, anchor="start"))
    H = H_(612, title)
    return frame(title, H, "".join(b))[0]


def ma_tabiques():
    title = "Tabiques alinhados ou desencontrados"
    b = []
    xs = (36, 193, 350)

    def apoios(y):
        g = ""
        for xx in xs:
            g += r(xx - 5, y, 24, 24, fill=STEEL, stroke=INK, sw=1.5, rx=2)
        return g + p(f"M16 {y+24} L384 {y+24}", stroke=INK, sw=2)
    # 1 · alinhados
    b.append(t(20, 100, "1 · Alinhados: o peso desce reto", 16, 600, anchor="start"))
    y0 = 124
    for xx in xs:
        b.append(p(f"M{xx+7} {y0-6} L{xx+7} {y0+80}", stroke=GREEN, sw=1, extra=' stroke-dasharray="4 4"'))
    for k in range(3):
        yb = y0 + k * 22
        b.append(md_tabua(26, yb, 348, 12))
        if k < 2:
            for xx in xs:
                b.append(r(xx, yb + 12, 14, 10, fill=INK, stroke=INK, sw=1, rx=1))
    b.append(apoios(y0 + 56))
    b.append(t(200, y0 + 112, "cada tabique em cima de um apoio", 13, 600, GREEN))
    b.append(linha_div(y0 + 134))
    # 2 · desencontrados
    b.append(t(20, 300, "2 · Desencontrados: a tábua cede", 16, 600, anchor="start"))
    y0 = 324
    b.append(md_tabua(26, y0 + 44, 348, 12))
    for xx in xs:
        b.append(r(xx, y0 + 34, 14, 10, fill=INK, stroke=INK, sw=1, rx=1))
    yt = y0 + 22
    b.append(p(f"M26 {yt} L43 {yt} Q114 {yt+14} 200 {yt} Q271 {yt+14} 357 {yt} L374 {yt} L374 {yt+12} L357 {yt+12} "
               f"Q271 {yt+26} 200 {yt+12} Q114 {yt+26} 43 {yt+12} L26 {yt+12} Z", fill=WOOD, stroke=WOOD_LINE, sw=1.5))
    for xx in (112, 270):
        b.append(r(xx, yt - 3, 14, 10, fill=INK, stroke=INK, sw=1, rx=1))
        b.append(seta(xx + 7, y0 - 13, xx + 7, y0 - 1, color=RED, sw=2.5, head=6))
    b.append(p(f"M26 {y0-3} Q60 {y0+3} 112 {y0+4} L284 {y0+4} Q340 {y0+3} 374 {y0-3} L374 {y0+9} Q340 {y0+15} 284 {y0+16} "
               f"L112 {y0+16} Q60 {y0+15} 26 {y0+9} Z", fill=WOOD, stroke=WOOD_LINE, sw=1.5))
    b.append(apoios(y0 + 56))
    b.append(t(200, y0 + 112, "fora da vertical dos apoios, o peso", 13, 600, RED))
    b.append(t(200, y0 + 130, "faz a tábua ceder e secar torta", 13, fill=RED))
    b.append(linha_div(y0 + 150))
    # 3 · o tabique certo
    b.append(t(20, 510, "3 · O tabique certo", 16, 600, anchor="start"))
    b.append(r(66, 542, 40, 26, fill=CREAM, stroke=INK, sw=1.8, rx=1))
    b.append(p("M54 542 L54 568", stroke=GREEN, sw=2) + p("M48 542 L60 542", stroke=GREEN, sw=2) + p("M48 568 L60 568", stroke=GREEN, sw=2))
    b.append(t(46, 552, "20 a", 11.5, 600, GREEN, anchor="end"))
    b.append(t(46, 566, "25 mm", 11.5, 600, GREEN, anchor="end"))
    b.append(t(86, 590, "mais largo", 12, fill=INK))
    b.append(t(86, 605, "que alto", 12, fill=INK))
    b.append(md_tabua(170, 546, 200, 12))
    for xx in (170, 262, 356):
        b.append(r(xx, 558, 14, 10, fill=INK, stroke=INK, sw=1, rx=1))
    b.append(t(270, 590, "um tabique rente", 12, fill=INK))
    b.append(t(270, 605, "a cada ponta", 12, fill=INK))
    b.append(t(200, 636, "secos e todos da mesma espessura", 13, 600, GREEN))
    H = H_(658, title)
    return frame(title, H, "".join(b))[0]


def ma_agentes():
    title = "Vento, sol, chuva e umidade do ar"
    b = []
    textos = (("Vento", "renova o ar junto às faces;", "rajada forte racha a madeira verde"),
              ("Sol", "aquece uma face só;", "a secagem desigual abre fendas"),
              ("Chuva", "molha, mancha e traz fungo;", "lona cobre, não embrulha"),
              ("Umidade do ar", "freia a secagem natural;", "meça com um termo-higrômetro"))
    for i, (nome, l1, l2) in enumerate(textos):
        y = 92 + i * 116
        if i == 0:
            for dy in (26, 44, 62):
                b.append(seta(26, y + dy, 92, y + dy, color=AGUA, sw=2.5, head=7))
        elif i == 1:
            b.append(c(60, y + 44, 16, fill=SOL, stroke="#b68c37", sw=1.5))
            for k in range(8):
                a = math.radians(k * 45)
                b.append(p(f"M{60+21*math.cos(a):.1f} {y+44+21*math.sin(a):.1f} L{60+29*math.cos(a):.1f} {y+44+29*math.sin(a):.1f}",
                           stroke="#b68c37", sw=2))
        elif i == 2:
            for k in range(5):
                xx = 30 + k * 14
                b.append(p(f"M{xx+8} {y+22} L{xx} {y+66}", stroke=AGUA, sw=2))
        else:
            b.append(r(24, y + 26, 72, 38, fill="#e0e9e1", stroke=GREEN, sw=1.8, rx=4))
            b.append(t(60, y + 51, "80%", 15, 600, GREEN))
        b.append(t(118, y + 30, nome, 15.5, 600, anchor="start"))
        b.append(t(118, y + 52, l1, 13, anchor="start"))
        b.append(t(118, y + 70, l2, 13, fill=GREEN if i in (2, 3) else RED, anchor="start"))
        if i < 3:
            b.append(linha_div(y + 100))
    H = H_(560, title)
    return frame(title, H, "".join(b))[0]


def ma_topo_tabua(y, selado):
    g = p(f"M30 {y+20} L300 {y+20} L300 {y+50} L30 {y+50} Z", fill=WOOD, stroke=WOOD_LINE, sw=1.5)
    g += md_veios(30, y + 20, 270, 30)
    g += p(f"M30 {y+20} L60 {y} L330 {y} L300 {y+20} Z", fill=PALE, stroke=WOOD_LINE, sw=1.5)
    g += p(f"M300 {y+20} L330 {y} L330 {y+30} L300 {y+50} Z", fill=GREEN if selado else CREAM, stroke=WOOD_LINE, sw=1.5)
    if not selado:
        g += p(f"M306 {y+38} Q315 {y+30} 324 {y+26}", stroke=WOOD_LINE, sw=1)
        g += p(f"M306 {y+28} Q315 {y+20} 324 {y+16}", stroke=WOOD_LINE, sw=1)
        for (x1, y1, x2, y2, x3, y3) in ((318, y + 6, 296, y + 8, 278, y + 6), (312, y + 13, 288, y + 15, 272, y + 13)):
            g += p(f"M{x1} {y1} L{x2} {y2} L{x3} {y3}", stroke=RED, sw=1.8)
        g += p(f"M316 {y+24} L308 {y+36}", stroke=RED, sw=1.8)
    return g


def ma_topos():
    title = "Por que selar os topos"
    b = []
    b.append(t(20, 100, "1 · Topo aberto", 16, 600, anchor="start"))
    b.append(ma_topo_tabua(132, False))
    for dy in (6, 22, 38):
        b.append(seta(340, 132 + dy, 378, 132 + dy, color=AGUA, sw=2.2, head=6))
    b.append(t(200, 216, "a água foge pelo topo muito mais depressa", 13, 600, RED))
    b.append(t(200, 234, "que pelas faces, e as pontas racham", 13, fill=RED))
    b.append(linha_div(256))
    b.append(t(20, 290, "2 · Topo selado", 16, 600, anchor="start"))
    b.append(ma_topo_tabua(330, True))
    for xx in (110, 180, 250):
        b.append(seta(xx, 324, xx, 306, color=AGUA, sw=2, head=5))
    b.append(t(352, 346, "selador", 12, 600, GREEN, anchor="start"))
    b.append(t(200, 414, "selado logo depois do corte, o topo seca", 13, 600, GREEN))
    b.append(t(200, 432, "no ritmo do resto da prancha", 13, fill=GREEN))
    H = H_(456, title)
    return frame(title, H, "".join(b))[0]


def ma_leituras():
    title = "Acompanhe a tendência, não o calendário"
    b = []
    b.append(t(20, 100, "1 · Um exemplo de leituras", 16, 600, anchor="start"))

    def yv(v):
        return 300 - (v - 10) * 16
    for v in (10, 15, 20):
        b.append(p(f"M56 {yv(v)} L380 {yv(v)}", stroke=RULE, sw=1))
        b.append(t(50, yv(v) + 4, f"{v}%", 11.5, anchor="end"))
    b.append(p(f"M56 {yv(12)} L380 {yv(12)}", stroke=GREEN, sw=1.5, extra=' stroke-dasharray="6 5"'))
    b.append(t(378, yv(12) + 18, "estável", 12, 600, GREEN, anchor="end"))
    xs = (80, 150, 220, 290, 360)
    vals = (18, 15, 13, 12, 12)
    nomes = ("chegada", "1ª sem.", "2ª sem.", "3ª sem.", "4ª sem.")
    b.append(p("M" + " L".join(f"{x} {yv(v)}" for x, v in zip(xs, vals)), stroke=GREEN, sw=3))
    for x, v, n in zip(xs, vals, nomes):
        b.append(c(x, yv(v), 4.5, fill=GREEN, stroke=GREEN, sw=1))
        b.append(t(x, yv(v) - 12, f"{v}%", 12.5, 600, GREEN))
        b.append(t(x, 320, n, 11.5))
    b.append(p("M56 300 L380 300", stroke=INK, sw=1.5))
    b.append(t(200, 348, "exemplo ilustrativo, não é uma curva de secagem", 12, fill=GREEN, italic=True))
    b.append(linha_div(370))
    b.append(t(20, 404, "2 · A rotina", 16, 600, anchor="start"))
    passos = ("meça na chegada, em várias pranchas",
              "repita a cada semana, nos mesmos pontos",
              "leituras estáveis e perto do destino",
              "aplaine, espere 1 ou 2 dias, corte na medida")
    for i, s in enumerate(passos):
        y = 424 + i * 52
        b.append(r(20, y, 360, 34, fill=CREAM, stroke=RULE, sw=1.2, rx=4))
        b.append(t(36, y + 22, f"{i+1}.  {s}", 13.5, 600 if i == 3 else 400, anchor="start"))
        if i < 3:
            b.append(seta(200, y + 36, 200, y + 50, color=GREEN, sw=2, head=5))
    H = H_(642, title)
    return frame(title, H, "".join(b))[0]


DIAGRAMAS_MD = {
    "md-equilibrio": md_equilibrio,
    "md-cortes": md_cortes,
    "md-empenos": md_empenos,
    "md-medir": md_medir,
    "ma-pilha": ma_pilha,
    "ma-tabiques": ma_tabiques,
    "ma-agentes": ma_agentes,
    "ma-topos": ma_topos,
    "ma-leituras": ma_leituras,
}



# ---------- Martelo de madeira inspirado no Zen-Wu F-4 (Projetos, 9/12/2026) ----------
# Identidade Carvalho e Papel (10/12/2026): ipê em Nogueira, guatambu em Madeira clara, cunhas de roxinho em Grafite;
# veios em Carvalho (sobre o ipê) e Nogueira (sobre o guatambu), translúcidos. Terracota só em cotas e pontos críticos.
IPE = NOGUEIRA; IPE_VEIO = CARVALHO; GUA = MADEIRA_CLARA; GUA_LINE = NOGUEIRA; ROX = GRAFITE
VEIO = ' stroke-opacity=".6"'; VEIO_GUA = ' stroke-opacity=".9"'  # fibras e anéis do cabo são informação técnica: mais visíveis


def mt_veios_h(x, y, w, h, n=5, cor=None, sw=1):
    """Veios horizontais, levemente ondulados, dentro de um retângulo."""
    cor = cor or IPE_VEIO
    g = ""
    for i in range(n):
        yy = y + h * (i + 0.5) / n
        a = 1.6 if i % 2 else -1.4
        g += p(f"M{x+3:.1f} {yy:.1f} Q{x+w*0.3:.1f} {yy+a:.1f} {x+w*0.5:.1f} {yy:.1f} T{x+w-3:.1f} {yy:.1f}", stroke=cor, sw=sw, extra=VEIO)
    return g


def mt_cabeca_lado(x, y, w, h, ch=4, abaulada=True, veios=5):
    """Cabeça vista de lado (eixo na horizontal): faces nas pontas, chanfros nos cantos."""
    bul = 3 if abaulada else 0
    d = (f"M{x+ch} {y} L{x+w-ch} {y} L{x+w} {y+ch} L{x+w} {y+h-ch} L{x+w-ch} {y+h} L{x+ch} {y+h} "
         f"L{x} {y+h-ch} Q{x-bul} {y+h/2} {x} {y+ch} Z")
    return p(d, fill=IPE, stroke=INK, sw=2) + mt_veios_h(x + 2, y + 2, w - 4, h - 4, veios, IPE_VEIO)


def mt_largura(u, tab):
    for (u0, w0), (u1, w1) in zip(tab, tab[1:]):
        if u0 <= u <= u1:
            return w0 + (w1 - w0) * (u - u0) / (u1 - u0)
    return tab[-1][1]


def mt_cabo_vertical(cx, y0, y1, tab, desvio):
    """Cabo pendurado, de y0 (pescoço) a y1 (ponta); a ponta se afasta 'desvio' px para a esquerda."""
    pts_e, pts_d = [], []
    for i in range(51):
        u = i / 50
        yy = y0 + (y1 - y0) * u
        xc = cx - desvio * u * u
        wd = mt_largura(u, tab)
        pts_e.append((xc - wd / 2, yy)); pts_d.append((xc + wd / 2, yy))
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts_e + pts_d[::-1]) + " Z"
    return d, pts_e, pts_d


def mt_cabo_horizontal(x0, yc, x1, tab, desvio):
    """Cabo deitado, do pescoço (x0) à ponta (x1); a ponta sobe 'desvio' px."""
    pts_c, pts_b = [], []
    for i in range(51):
        u = i / 50
        xx = x0 + (x1 - x0) * u
        y = yc - desvio * u * u
        wd = mt_largura(u, tab)
        pts_c.append((xx, y - wd / 2)); pts_b.append((xx, y + wd / 2))
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts_c + pts_b[::-1]) + " Z"
    return d, pts_c, pts_b


def mt_cunha_perfil(x, ytop, comp, esp, fill=ROX):
    """Cunha vista de lado: grossa em cima, ponta embaixo."""
    return p(f"M{x-esp/2:.1f} {ytop} L{x+esp/2:.1f} {ytop} L{x+0.6:.1f} {ytop+comp} L{x-0.6:.1f} {ytop+comp} Z", fill=fill, stroke=INK, sw=1.5)


def mt_octogono(cx, cy, lado, fill=GUA, stroke=INK, sw=2, rot=0):
    a = lado / (1 + math.sqrt(2))  # lado do octógono inscrito no quadrado
    R = a / (2 * math.sin(math.pi / 8))
    pts = []
    for k in range(8):
        ang = math.pi / 8 + k * math.pi / 4 + rot
        pts.append((cx + R * math.cos(ang), cy + R * math.sin(ang)))
    return p("M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + " Z", fill=fill, stroke=stroke, sw=sw)


def mt_poligono(cx, cy, R, n, fill=IPE, stroke=INK, sw=2, rot=0):
    pts = [(cx + R * math.cos(rot + 2 * math.pi * k / n), cy + R * math.sin(rot + 2 * math.pi * k / n)) for k in range(n)]
    return p("M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + " Z", fill=fill, stroke=stroke, sw=sw)


def mt_pecas():
    title = "As quatro peças do martelo"
    s = 1.15
    cx = 118
    b = [t(20, 100, "Vista de lado, peças separadas", 13, fill=GREEN, anchor="start", italic=True)]
    # cunhas
    for dx in (-11, 11):
        b.append(mt_cunha_perfil(cx + dx, 122, 36 * s, 8))
    b.append(p(f"M{cx+20} 140 L208 140", stroke=RULE, sw=1.2))
    b.append(t(214, 136, "2 cunhas · roxinho", 14, 600, anchor="start"))
    b.append(t(214, 153, "(Peltogyne spp.), 36 mm", 12, anchor="start", italic=True))
    # cabeça
    hy = 182; hw = 80 * s; hh = 50 * s
    b.append(mt_cabeca_lado(cx - hw / 2, hy, hw, hh))
    b.append(p(f"M{cx-14:.1f} {hy} L{cx+14:.1f} {hy} L{cx+12:.1f} {hy+hh:.1f} L{cx-12:.1f} {hy+hh:.1f} Z", fill="none", stroke=CREAM, sw=1.6, extra=' stroke-dasharray="4 3"'))
    b.append(t(cx - hw / 2 - 6, hy + hh + 16, "abaulada", 11, fill=GREEN))
    b.append(t(cx + hw / 2 + 2, hy + hh + 16, "plana", 11, fill=GREEN))
    b.append(p(f"M{cx+hw/2+4:.1f} {hy+20} L208 {hy+20}", stroke=RULE, sw=1.2))
    b.append(t(214, hy + 16, "cabeça · ipê", 14, 600, anchor="start"))
    b.append(t(214, hy + 33, "(Handroanthus spp.)", 12, anchor="start", italic=True))
    b.append(t(214, hy + 50, "Ø 50 × 80 mm", 12, anchor="start"))
    # cabo: espiga + corpo
    ey = 270; ecomp = 54 * s; ew = 24 * s
    b.append(r(cx - ew / 2, ey, ew, ecomp, fill=GUA, stroke=INK, sw=2, rx=1))
    for dx in (-4.6, 4.6):
        b.append(p(f"M{cx+dx:.1f} {ey} L{cx+dx:.1f} {ey+33*s:.1f}", stroke=INK, sw=1.4))
    b.append(p(f"M{cx+ew/2+4:.1f} {ey+24} L208 {ey+24}", stroke=RULE, sw=1.2))
    b.append(t(214, ey + 20, "espiga 24 × 12 mm", 14, 600, anchor="start"))
    b.append(t(214, ey + 37, "com dois cortes de serra", 12, anchor="start", italic=True))
    y0 = ey + ecomp; y1 = y0 + 246 * s
    tab = [(0, 26 * s), (0.04, 25.5 * s), (0.17, 22 * s), (0.62, 28 * s), (0.8, 30 * s), (1, 30 * s)]
    d, pe, pd = mt_cabo_vertical(cx, y0, y1, tab, 20 * s)
    b.append(p(d, fill=GUA, stroke=INK, sw=2))
    # oito faces na ponta: três faces à vista
    i0 = 41
    for (k, frac0, frac1, cor) in ((0, 0, 0.293, CARVALHO), (1, 0.293, 0.707, AREIA), (2, 0.707, 1, MADEIRA_CLARA)):
        pts = [(pe[i][0] + (pd[i][0] - pe[i][0]) * frac0, pe[i][1]) for i in range(i0, 51)]
        pts2 = [(pe[i][0] + (pd[i][0] - pe[i][0]) * frac1, pe[i][1]) for i in range(i0, 51)][::-1]
        b.append(p("M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts + pts2) + " Z", fill=cor, stroke=GUA_LINE, sw=1, extra=VEIO))
    b.append(p(d, fill="none", stroke=INK, sw=2))
    b.append(p(f"M{cx:.1f} {y0} L{cx:.1f} {y1:.1f}", stroke=GREEN, sw=1, extra=' stroke-dasharray="3 5"'))
    ym = y0 + 0.55 * (y1 - y0)
    b.append(p(f"M{cx+22:.1f} {ym:.1f} L208 {ym:.1f}", stroke=RULE, sw=1.2))
    b.append(t(214, ym - 4, "cabo · guatambu", 14, 600, anchor="start"))
    b.append(t(214, ym + 13, "(Balfourodendron riedelianum)", 12, anchor="start", italic=True))
    b.append(t(214, ym + 30, "levemente curvo", 12, anchor="start"))
    yb = y1 - 26
    b.append(p(f"M{pd[46][0]+4:.1f} {yb:.1f} L208 {yb:.1f}", stroke=RULE, sw=1.2))
    b.append(t(214, yb + 4, "ponta em oito faces", 14, 600, anchor="start"))
    b.append(linha_div(y1 + 18))
    b.append(t(200, y1 + 44, "montado: 300 mm do pé à ponta do cabo", 13, 600, GREEN))
    H = H_(int(y1 + 64), title)
    return frame_cp(title, H, "".join(b))[0]


def mt_cabeca():
    title = "A cabeça, de um bloco de ipê"
    b = [t(20, 100, "1 · A fibra corre de face a face", 16, 600, anchor="start")]
    s = 2.4
    hw, hh = 80 * s, 50 * s
    x0 = 200 - hw / 2; y0 = 136
    b.append(mt_cabeca_lado(x0, y0, hw, hh, ch=7, veios=7))
    # olho em leque: 24 mm embaixo, 28 mm em cima (só as paredes de topo abrem)
    eb, et = 24 * s / 2, 28 * s / 2
    b.append(p(f"M{200-et:.1f} {y0} L{200+et:.1f} {y0} L{200+eb:.1f} {y0+hh:.1f} L{200-eb:.1f} {y0+hh:.1f} Z", fill=BG, stroke=INK, sw=2))
    b.append(t(200, y0 + hh / 2 + 4, "olho", 13, 600))
    b.append(seta(200 - et - 34, y0 + 14, 200 - et - 4, y0 + 14, color=RED, sw=2, head=6))
    b.append(seta(200 + et + 34, y0 + 14, 200 + et + 4, y0 + 14, color=RED, sw=2, head=6))
    b.append(t(200, y0 + hh + 22, "o olho abre em leque: 24 mm embaixo, 28 em cima", 12.5, fill=RED))
    b.append(t(x0 - 2, y0 - 8, "face abaulada", 12, 600, GREEN, anchor="start"))
    b.append(t(x0 + hw + 2, y0 - 8, "face plana", 12, 600, GREEN, anchor="end"))
    b.append(t(200, y0 + hh + 42, "as duas faces são topo de fibra: duras e fáceis de refazer", 12.5))
    b.append(linha_div(y0 + hh + 60))
    y2 = y0 + hh + 94
    b.append(t(20, y2, "2 · Do quadrado ao redondo", 16, 600, anchor="start"))
    yc = y2 + 62; R = 30
    xs = (56, 152, 248, 344)
    b.append(r(xs[0] - R, yc - R, 2 * R, 2 * R, fill=IPE, rx=1))
    k = 2 * R * 0.2929
    for (xa, ya, xb, yb) in ((xs[0] - R + k, yc - R, xs[0] - R, yc - R + k), (xs[0] + R - k, yc - R, xs[0] + R, yc - R + k),
                             (xs[0] - R + k, yc + R, xs[0] - R, yc + R - k), (xs[0] + R - k, yc + R, xs[0] + R, yc + R - k)):
        b.append(p(f"M{xa:.1f} {ya:.1f} L{xb:.1f} {yb:.1f}", stroke=PALE, sw=1.6, extra=' stroke-dasharray="3 3"'))
    b.append(mt_octogono(xs[1], yc, 2 * R, fill=IPE))
    b.append(mt_poligono(xs[2], yc, R * 1.012, 16, rot=math.pi / 16))
    b.append(c(xs[3], yc, R, fill=IPE))
    for xa in xs[:3]:
        b.append(seta(xa + R + 6, yc, xa + 96 - R - 6, yc, color=GREEN, sw=2, head=5))
    for xa, n in zip(xs, ("quadrado", "8 faces", "16 faces", "redondo")):
        b.append(t(xa, yc + R + 20, n, 12.5, 600))
    b.append(t(200, yc + R + 50, "marque a 14,6 mm de cada canto (29% do lado)", 12.5, fill=GREEN))
    b.append(t(200, yc + R + 68, "e aplaine as quinas; depois, as quinas das quinas", 12.5, fill=GREEN))
    b.append(linha_div(yc + R + 88))
    y3 = yc + R + 108
    b.append(r(20, y3, 360, 52, fill=CREAM, stroke=RULE, sw=1.2, rx=4))
    b.append(t(200, y3 + 21, "abra o olho com o bloco ainda quadrado:", 13.5, 600))
    b.append(t(200, y3 + 39, "fica fácil de prender, medir e esquadrejar", 13))
    H = H_(int(y3 + 76), title)
    return frame_cp(title, H, "".join(b))[0]


def mt_cabo():
    title = "O cabo: curva, anéis e oito faces"
    b = [t(20, 100, "1 · A curva e a fibra", 16, 600, anchor="start")]
    s = 1.06
    # cabeça em uso: face plana para baixo
    hx, hy = 28, 112
    hw, hh = 50 * s, 80 * s
    b.append(p(f"M{hx+3} {hy} L{hx+hw-3} {hy} L{hx+hw} {hy+3} L{hx+hw} {hy+hh-3} L{hx+hw-3} {hy+hh} L{hx+3} {hy+hh} L{hx} {hy+hh-3} L{hx} {hy+3} Z", fill=IPE, stroke=INK, sw=2))
    for i in range(4):
        xx = hx + hw * (i + 0.5) / 4
        b.append(p(f"M{xx:.1f} {hy+4} L{xx:.1f} {hy+hh-4}", stroke=IPE_VEIO, sw=1))
    yc = hy + hh / 2
    x0 = hx + hw; x1 = x0 + 246 * s
    tab = [(0, 26 * s), (0.04, 25.5 * s), (0.17, 22 * s), (0.62, 28 * s), (1, 30 * s)]
    d, pc, pb = mt_cabo_horizontal(x0, yc, x1, tab, 20 * s)
    b.append(p(d, fill=GUA, stroke=INK, sw=2))
    # fibra reta, paralela ao pescoço: some pela borda de baixo perto da ponta
    for j, off in enumerate((-7, -2.5, 2, 6.5)):
        yy = yc + off
        pts = []
        for i in range(51):
            xx, ytop = pc[i]; ybot = pb[i][1]
            if ytop + 1 < yy < ybot - 1:
                pts.append((xx, yy))
            elif pts:
                break
        if len(pts) > 1:
            b.append(p(f"M{pts[0][0]:.1f} {yy:.1f} L{pts[-1][0]:.1f} {yy:.1f}", stroke=GUA_LINE, sw=1.2, extra=VEIO_GUA))
    b.append(p(f"M{x0} {yc} L{x1+6:.1f} {yc}", stroke=GREEN, sw=1, extra=' stroke-dasharray="3 5"'))
    b.append(seta(x1 - 4, yc - 2, x1 - 4, yc - 20 * s + 3, color=RED, sw=1.8, head=5))
    b.append(t(x1 - 10, yc + 18, "≈ 20 mm", 12, 600, RED, anchor="end"))
    b.append(seta(hx + hw / 2, hy + hh + 6, hx + hw / 2, hy + hh + 26, color=GREEN, sw=2.2, head=6))
    b.append(t(hx + hw / 2 + 10, hy + hh + 22, "golpe", 12, 600, GREEN, anchor="start"))
    b.append(t(200, hy + hh + 50, "fibra paralela ao pescoço, onde o cabo quebra;", 12.5))
    b.append(t(200, hy + hh + 68, "ela sai pela borda só na ponta, grossa e folgada", 12.5))
    b.append(linha_div(hy + hh + 88))
    y2 = hy + hh + 122
    b.append(t(20, y2, "2 · Os anéis no sentido do golpe", 16, 600, anchor="start"))
    yo = y2 + 70
    for (xo, certo) in ((110, True), (290, False)):
        b.append(f'<ellipse cx="{xo}" cy="{yo}" rx="34" ry="46" fill="{GUA}" stroke="{INK}" stroke-width="2"/>')
        for k in range(-3, 4):
            if certo:
                xx = xo + k * 9
                hlf = 46 * math.sqrt(max(0, 1 - ((xx - xo) / 34) ** 2)) - 2
                b.append(p(f"M{xx:.1f} {yo-hlf:.1f} Q{xx+3:.1f} {yo} {xx:.1f} {yo+hlf:.1f}", stroke=GUA_LINE, sw=1.3, extra=VEIO_GUA))
            else:
                yy = yo + k * 11
                hlf = 34 * math.sqrt(max(0, 1 - ((yy - yo) / 46) ** 2)) - 2
                b.append(p(f"M{xo-hlf:.1f} {yy:.1f} Q{xo} {yy+3:.1f} {xo+hlf:.1f} {yy:.1f}", stroke=GUA_LINE, sw=1.3, extra=VEIO_GUA))
        b.append(seta(xo + 52, yo - 30, xo + 52, yo + 30, color=GREEN, sw=2, head=6))
        b.append(t(xo, yo + 70, "certo" if certo else "evite", 14, 600, GRAFITE))
    b.append(t(200, yo + 94, "a seta é o golpe; os anéis correm com ele", 12.5))
    b.append(linha_div(yo + 114))
    y3 = yo + 148
    b.append(t(20, y3, "3 · Oito faces na ponta", 16, 600, anchor="start"))
    yq = y3 + 66; L = 84
    b.append(r(110 - L / 2, yq - L / 2, L, L, fill=GUA, rx=1))
    k = L * 0.2929
    for (xa, ya, xb, yb) in ((110 - L / 2 + k, yq - L / 2, 110 - L / 2, yq - L / 2 + k), (110 + L / 2 - k, yq - L / 2, 110 + L / 2, yq - L / 2 + k),
                             (110 - L / 2 + k, yq + L / 2, 110 - L / 2, yq + L / 2 - k), (110 + L / 2 - k, yq + L / 2, 110 + L / 2, yq + L / 2 - k)):
        b.append(p(f"M{xa:.1f} {ya:.1f} L{xb:.1f} {yb:.1f}", stroke=RED, sw=1.8, extra=' stroke-dasharray="4 3"'))
    b.append(t(110 - L / 2 + k / 2, yq - L / 2 - 8, "8,8", 11.5, 600, RED))
    b.append(t(110, yq - L / 2 - 8, "12,4", 11.5, 600, INK))
    b.append(t(110 + L / 2 - k / 2, yq - L / 2 - 8, "8,8", 11.5, 600, RED))
    b.append(seta(166, yq, 222, yq, color=GREEN, sw=2, head=6))
    b.append(mt_octogono(290, yq, L))
    b.append(p(f"M{290-L*0.207:.1f} {yq+L/2:.1f} L{290+L*0.207:.1f} {yq+L/2:.1f}", stroke=RED, sw=4))
    b.append(t(290, yq + L / 2 + 20, "esta face segue a face plana", 12, 600, RED))
    b.append(t(200, yq + L / 2 + 48, "num quadrado de 30 mm, marque 8,8 mm a partir", 12.5))
    b.append(t(200, yq + L / 2 + 66, "de cada canto: a mão acha a face sem olhar", 12.5))
    H = H_(int(yq + L / 2 + 88), title)
    return frame_cp(title, H, "".join(b))[0]


def mt_cunhas():
    title = "Duas cunhas e um pé"
    b = [t(20, 100, "1 · Vista de cima: abrir contra o topo", 16, 600, anchor="start")]
    s = 1.85
    hw, hh = 80 * s, 50 * s
    yv = 126
    for (x0, certo) in ((22, True), (378 - hw, False)):
        b.append(r(x0, yv, hw, hh, fill=IPE, rx=3))
        b.append(mt_veios_h(x0, yv, hw, hh, 6, IPE_VEIO))
        xc = x0 + hw / 2; yc = yv + hh / 2
        ew, et = 28 * s, 12 * s
        b.append(r(xc - ew / 2, yc - et / 2, ew, et, fill=GUA, rx=1, sw=1.6))
        if certo:
            for dx in (-ew / 6, ew / 6):
                b.append(r(xc + dx - 3, yc - et / 2, 6, et, fill=ROX, rx=0, sw=1.2))
            b.append(seta(xc - ew / 2 - 2, yc, xc - ew / 2 - 22, yc, color=PALE, sw=2.4, head=6))
            b.append(seta(xc + ew / 2 + 2, yc, xc + ew / 2 + 22, yc, color=PALE, sw=2.4, head=6))
        else:
            b.append(r(xc - ew / 2, yc - 3, ew, 6, fill=ROX, rx=0, sw=1.2))
            b.append(seta(xc, yc - et / 2 - 1, xc, yc - et / 2 - 18, color=PALE, sw=2.4, head=6))
            b.append(seta(xc, yc + et / 2 + 1, xc, yc + et / 2 + 18, color=PALE, sw=2.4, head=6))
            b.append(p(f"M{x0+4:.1f} {yc-1:.1f} L{xc-ew/2-4:.1f} {yc+1:.1f} M{xc+ew/2+4:.1f} {yc+1:.1f} L{x0+hw-4:.1f} {yc-1:.1f}", stroke=RED, sw=2.4))
        b.append(t(xc, yv + hh + 22, "certo" if certo else "errado", 14, 600, GRAFITE))
        b.append(t(xc, yv + hh + 40, "abre contra o topo" if certo else "abre contra o fio", 12, fill=NOGUEIRA))
        b.append(t(xc, yv + hh + 56, "e trava" if certo else "e racha a cabeça", 12, fill=NOGUEIRA))
    b.append(linha_div(yv + hh + 76))
    y2 = yv + hh + 110
    b.append(t(20, y2, "2 · Em corte: a espiga vira rabo de andorinha", 16, 600, anchor="start"))
    s2 = 2.6
    ytop = y2 + 40; hh2 = 50 * s2
    eb, et = 24 * s2 / 2, 28 * s2 / 2
    xc = 200; ext = 24 * s2
    # paredes da cabeça (corte)
    b.append(p(f"M{xc-et-ext:.1f} {ytop} L{xc-et:.1f} {ytop} L{xc-eb:.1f} {ytop+hh2:.1f} L{xc-et-ext:.1f} {ytop+hh2:.1f} Z", fill=IPE, stroke=INK, sw=2))
    b.append(p(f"M{xc+et+ext:.1f} {ytop} L{xc+et:.1f} {ytop} L{xc+eb:.1f} {ytop+hh2:.1f} L{xc+et+ext:.1f} {ytop+hh2:.1f} Z", fill=IPE, stroke=INK, sw=2))
    for k in range(5):
        yy = ytop + hh2 * (k + 0.5) / 5
        b.append(p(f"M{xc-et-ext+4:.1f} {yy:.1f} L{xc-et-6+(et-eb)*(yy-ytop)/hh2:.1f} {yy:.1f}", stroke=IPE_VEIO, sw=1))
        b.append(p(f"M{xc+et+6-(et-eb)*(yy-ytop)/hh2:.1f} {yy:.1f} L{xc+et+ext-4:.1f} {yy:.1f}", stroke=IPE_VEIO, sw=1))
    # espiga aberta, saliente 4 mm, com o cabo continuando para baixo
    sal = 4 * s2; prof = 33 * s2
    b.append(p(f"M{xc-et:.1f} {ytop-sal:.1f} L{xc+et:.1f} {ytop-sal:.1f} L{xc+et:.1f} {ytop} L{xc+eb:.1f} {ytop+hh2:.1f} "
               f"L{xc+eb+3:.1f} {ytop+hh2+4:.1f} L{xc+eb+3:.1f} {ytop+hh2+30:.1f} L{xc-eb-3:.1f} {ytop+hh2+30:.1f} "
               f"L{xc-eb-3:.1f} {ytop+hh2+4:.1f} L{xc-eb:.1f} {ytop+hh2:.1f} L{xc-et:.1f} {ytop} Z", fill=GUA, stroke=INK, sw=2))
    b.append(p(f"M{xc-eb-14:.1f} {ytop+hh2+30:.1f} L{xc+eb+14:.1f} {ytop+hh2+30:.1f}", stroke=BG, sw=6))
    b.append(p(f"M{xc-eb-6:.1f} {ytop+hh2+27:.1f} q6 -4 12 0 t12 0 t12 0 t12 0 t12 0 t12 0", stroke=INK, sw=1.4))
    for dx in (-et / 3, et / 3):
        b.append(p(f"M{xc+dx-4.5:.1f} {ytop-sal:.1f} L{xc+dx+4.5:.1f} {ytop-sal:.1f} L{xc+dx*0.8+0.8:.1f} {ytop-sal+prof:.1f} L{xc+dx*0.8-0.8:.1f} {ytop-sal+prof:.1f} Z", fill=ROX, stroke=INK, sw=1.4))
    b.append(p(f"M{xc+et+ext+4:.1f} {ytop-sal:.1f} L{xc+et+ext+4:.1f} {ytop:.1f}", stroke=RED, sw=1.5))
    b.append(t(xc + et + ext + 10, ytop - 1, "4 mm", 12, 600, RED, anchor="start"))
    b.append(t(xc + et + ext + 10, ytop + hh2 / 2 - 6, "cabeça", 12, fill=GREEN, anchor="start"))
    b.append(t(xc + et + ext + 10, ytop + hh2 / 2 + 10, "50 mm", 12, fill=GREEN, anchor="start"))
    b.append(t(xc - et - ext - 8, ytop + prof / 2 - 6, "cortes até", 12, fill=GREEN, anchor="end"))
    b.append(t(xc - et - ext - 8, ytop + prof / 2 + 10, "2/3 da altura", 12, fill=GREEN, anchor="end"))
    yt = ytop + hh2 + 54
    b.append(t(200, yt, "com as cunhas, a espiga fica mais larga em cima", 12.5))
    b.append(t(200, yt + 18, "que embaixo: a cabeça não tem por onde sair", 12.5))
    b.append(linha_div(yt + 38))
    y3 = yt + 72
    b.append(t(20, y3, "3 · O pé", 16, 600, anchor="start"))
    sb = 1.5
    hw3, hh3 = 80 * sb, 50 * sb
    yb = y3 + 205
    xh = 200 - hw3 / 2
    yhead = yb - 4 * sb - hh3
    ycut = yhead - 112
    # cabo para cima, cortado
    b.append(p(f"M{200-13*sb:.1f} {yhead:.1f} L{200-11*sb:.1f} {ycut+4:.1f} L{200+11*sb:.1f} {ycut-4:.1f} L{200+13*sb:.1f} {yhead:.1f} Z", fill=GUA, stroke=INK, sw=2))
    b.append(p(f"M{200-11*sb-6:.1f} {ycut+6:.1f} L{200+11*sb+6:.1f} {ycut-6:.1f}", stroke=BG, sw=7))
    b.append(p(f"M{200-11*sb-4:.1f} {ycut+3:.1f} L{200+11*sb+4:.1f} {ycut-7:.1f}", stroke=INK, sw=1.2, extra=' stroke-dasharray="3 3"'))
    b.append(r(xh, yhead, hw3, hh3, fill=IPE, rx=4))
    b.append(mt_veios_h(xh, yhead, hw3, hh3, 4, IPE_VEIO))
    b.append(r(200 - 14 * sb, yb - 4 * sb, 28 * sb, 4 * sb, fill=GUA, rx=0, sw=1.4))
    for dx in (-4.7 * sb, 4.7 * sb):
        b.append(r(200 + dx - 2.2, yb - 4 * sb, 4.4, 4 * sb, fill=ROX, rx=0, sw=1))
    b.append(p(f"M40 {yb} L360 {yb}", stroke=WOOD_LINE, sw=3))
    yg = yb - 84 * sb
    b.append(c(200, yg, 5, fill=RED, stroke=INK, sw=1.5))
    b.append(p(f"M200 {yg+6:.1f} L200 {yb-8:.1f}", stroke=RED, sw=1.5, extra=' stroke-dasharray="3 3"'))
    b.append(t(222, yg - 2, "centro de gravidade,", 12, 600, RED, anchor="start"))
    b.append(t(222, yg + 14, "uns 3 cm acima da cabeça", 12, fill=RED, anchor="start"))
    b.append(p(f"M{200+14*sb+6:.1f} {yb-3:.1f} L272 {yb-3:.1f} L280 {yb-16:.1f}", stroke=GREEN, sw=1.2))
    b.append(t(284, yb - 14, "pé de 4 mm", 12, 600, GREEN, anchor="start"))
    b.append(t(200, yb + 24, "pé plano e no esquadro com o cabo;", 12.5))
    b.append(t(200, yb + 42, "com a cabeça leve, o centro sobe", 12.5))
    b.append(t(200, yb + 60, "e um esbarrão de lado derruba", 12.5))
    H = H_(int(yb + 82), title)
    return frame_cp(title, H, "".join(b))[0]


# ---------- Martelo: fibra, anéis e o sentido do golpe (acréscimo de 12/12/2026) ----------
# Três esquemas que explicam a frase "sarrafo de fibra reta, anéis no sentido do golpe" (seção 2 do artigo).
# Mesma identidade Carvalho e Papel; Terracota só nas cotas, na linha de corte e nos pontos críticos.
ANEL = ' stroke-opacity=".9"'


def mt_aneis_rect(cx, cy, raios, x0, y0, x1, y1, cor=NOGUEIRA, sw=1.3):
    """Anéis (círculos de centro cx, cy, abaixo do retângulo) recortados no topo de uma tábua ou sarrafo."""
    g = []
    for R in raios:
        trechos, atual = [], []
        for k in range(241):
            a = math.pi + math.pi * k / 240
            x, y = cx + R * math.cos(a), cy + R * math.sin(a)
            if x0 + 1 <= x <= x1 - 1 and y0 + 1 <= y <= y1 - 1:
                atual.append((x, y))
            elif atual:
                trechos.append(atual); atual = []
        if atual:
            trechos.append(atual)
        for tr in trechos:
            if len(tr) > 1:
                g.append(p("M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in tr), stroke=cor, sw=sw, extra=ANEL))
    return "".join(g)


def mt_cota_h(x0, x1, y, texto):
    return (p(f"M{x0:g} {y:g} L{x1:g} {y:g} M{x0:g} {y-5:g} L{x0:g} {y+5:g} M{x1:g} {y-5:g} L{x1:g} {y+5:g}", stroke=TERRACOTA, sw=1.5)
            + t((x0 + x1) / 2, y - 7, texto, 12, 600, TERRACOTA))


def mt_cota_v(x, y0, y1, texto):
    return (p(f"M{x:g} {y0:g} L{x:g} {y1:g} M{x-5:g} {y0:g} L{x+5:g} {y0:g} M{x-5:g} {y1:g} L{x+5:g} {y1:g}", stroke=TERRACOTA, sw=1.5)
            + t(x + 9, (y0 + y1) / 2 + 4, texto, 12, 600, TERRACOTA, anchor="start"))


def mt_tabua():
    title = "Do tronco ao sarrafo do cabo"
    b = [t(20, 100, "1 · A tábua tangencial", 16, 600, anchor="start")]
    cx, cy = 104, 196
    b.append(c(cx, cy, 72, fill=NOGUEIRA, stroke=GRAFITE, sw=2))
    b.append(c(cx, cy, 65, fill=AREIA, stroke="none", sw=0))
    for rr in (11, 21, 31, 41, 51, 60):
        b.append(f'<circle cx="{cx}" cy="{cy}" r="{rr}" fill="none" stroke="{NOGUEIRA}" stroke-width="1.1" stroke-opacity=".7"/>')
    b.append(c(cx, cy, 3, fill=NOGUEIRA, stroke=NOGUEIRA, sw=1))
    b.append(r(cx - 42, cy - 48, 84, 16, fill=MADEIRA_CLARA, stroke=GRAFITE, sw=2, rx=1, extra=' fill-opacity=".9"'))
    b.append(p(f"M{cx+46} {cy-40} L190 {cy-40}", stroke=AREIA, sw=1.2))
    b.append(t(196, cy - 44, "tábua tangencial", 14, 600, anchor="start"))
    b.append(t(196, cy - 27, "serrada de lado no tronco", 12, fill=NOGUEIRA, anchor="start", italic=True))
    b.append(p(f"M{cx+5} {cy} L190 {cy}", stroke=AREIA, sw=1.2))
    b.append(t(196, cy + 4, "medula", 12, fill=NOGUEIRA, anchor="start", italic=True))
    b.append(p(f"M{cx+49.3:.1f} {cy+13.2:.1f} L190 {cy+24}", stroke=AREIA, sw=1.2))
    b.append(t(196, cy + 28, "anéis de crescimento", 12, fill=NOGUEIRA, anchor="start", italic=True))
    b.append(p(f"M{cx+52.1:.1f} {cy+43.7:.1f} L190 {cy+48}", stroke=AREIA, sw=1.2))
    b.append(t(196, cy + 52, "casca", 12, fill=NOGUEIRA, anchor="start", italic=True))
    # o topo da tábua, ampliado, com o sarrafo tirado do meio da largura
    b.append(t(20, 300, "o topo da tábua, ampliado", 12.5, fill=NOGUEIRA, anchor="start", italic=True))
    b.append(r(24, 312, 352, 56, fill=MADEIRA_CLARA, stroke=GRAFITE, sw=2, rx=1))
    b.append(mt_aneis_rect(200, 536, (180, 200, 220, 240, 260), 24, 312, 376, 368))
    b.append(r(161.5, 315.5, 77, 49, fill="none", stroke=TERRACOTA, sw=2, rx=0, extra=' stroke-dasharray="5 3"'))
    b.append(t(200, 390, "no meio da largura, os anéis quase não inclinam:", 12.5))
    b.append(t(200, 408, "é dali que sai o sarrafo do cabo", 12.5))
    b.append(linha_div(428))
    b.append(t(20, 462, "2 · O topo do sarrafo", 16, 600, anchor="start"))
    x0, y0, w, h = 117.5, 507.5, 165, 105
    b.append(r(x0, y0, w, h, fill=MADEIRA_CLARA, stroke=GRAFITE, sw=2, rx=1))
    b.append(mt_aneis_rect(200, 1012, (412, 428, 444, 460, 476, 492), x0, y0, x0 + w, y0 + h))
    b.append(f'<ellipse cx="200" cy="560" rx="42" ry="33" fill="none" stroke="{GRAFITE}" stroke-width="2" stroke-dasharray="6 4"/>')
    b.append(mt_cota_h(x0, x0 + w, 494, "55 mm"))
    b.append(mt_cota_v(296, y0, y0 + h, "35 mm"))
    b.append(seta(130, 634, 270, 634, color=NOGUEIRA, sw=2.4, head=7))
    b.append(t(200, 654, "golpe", 12.5, 600, NOGUEIRA))
    b.append(t(200, 684, "o lado maior do oval e os anéis", 12.5))
    b.append(t(200, 702, "correm no mesmo sentido do golpe", 12.5))
    H = H_(724, title)
    return frame_cp(title, H, "".join(b), nota="sem escala")[0]


def mt_golpe():
    title = "Os anéis seguem o golpe"
    b = [t(20, 100, "1 · O machado, visto de cima", 16, 600, anchor="start")]
    b.append(p("M36 134 L116 134 L356 154 L356 158 L116 178 L36 178 Z", fill=ACO, stroke=GRAFITE, sw=2))
    ex, ey = 76, 156
    b.append(f'<ellipse cx="{ex}" cy="{ey}" rx="26" ry="13" fill="{MADEIRA_CLARA}" stroke="{GRAFITE}" stroke-width="1.6"/>')
    for dy in (-8, -3, 2, 7):
        hw = 26 * math.sqrt(1 - (dy / 13) ** 2) - 2
        b.append(p(f"M{ex-hw:.1f} {ey+dy} Q{ex} {ey+dy-2} {ex+hw:.1f} {ey+dy}", stroke=NOGUEIRA, sw=1.3, extra=ANEL))
    b.append(t(ex, 122, "topo do cabo", 12, fill=NOGUEIRA, italic=True))
    b.append(p(f"M{ex} 126 L{ex} 141", stroke=NOGUEIRA, sw=1))
    b.append(t(346, 178, "gume", 12, 600, NOGUEIRA))
    b.append(seta(96, 198, 336, 198, color=NOGUEIRA, sw=2.4, head=7))
    b.append(t(216, 218, "golpe", 12.5, 600, NOGUEIRA))
    b.append(t(200, 244, "no topo do cabo, os anéis seguem o gume", 12.5))
    b.append(linha_div(264))
    b.append(t(20, 298, "2 · O martelo, visto de cima", 16, 600, anchor="start"))
    b.append(r(120, 322, 160, 100, fill=IPE, stroke=GRAFITE, sw=2, rx=4))
    b.append(r(176, 360, 48, 24, fill=GUA, stroke=GRAFITE, sw=1.6, rx=1))
    for yy in (364.5, 369.5, 374.5, 379.5):
        b.append(p(f"M179 {yy} Q200 {yy-1.5} 221 {yy}", stroke=NOGUEIRA, sw=1.3, extra=ANEL))
    b.append(t(120, 440, "face abaulada", 12, 600, NOGUEIRA, anchor="start"))
    b.append(t(280, 440, "face plana", 12, 600, NOGUEIRA, anchor="end"))
    b.append(seta(130, 462, 270, 462, color=NOGUEIRA, sw=2.4, head=7))
    b.append(t(200, 482, "golpe", 12.5, 600, NOGUEIRA))
    b.append(t(200, 508, "os anéis correm de uma face à outra", 12.5))
    b.append(linha_div(528))
    b.append(t(20, 562, "3 · Por quê: um maço de réguas", 16, 600, anchor="start"))
    # réguas deitadas: na flexão, escorregam e as pontas desencontram
    pontas_e, pontas_d = [], []
    for k in range(4):
        y0 = 600 + k * 9; s = (3 - k) * 4
        d = f"M{40+s} {y0+26} Q110 {y0-14} {180-s} {y0+26}"
        b.append(p(d, stroke=GRAFITE, sw=8, extra=' stroke-linecap="butt"'))
        b.append(p(d, stroke=MADEIRA_CLARA, sw=5.5, extra=' stroke-linecap="butt"'))
        pontas_e.append((40 + s, y0 + 26)); pontas_d.append((180 - s, y0 + 26))
    for pts in (pontas_e, pontas_d):
        b.append(p("M" + " L".join(f"{x:g} {y:g}" for x, y in pts), stroke=TERRACOTA, sw=1.5, extra=' stroke-dasharray="3 2"'))
    # réguas de cutelo: dobram juntas, pontas alinhadas
    for k in range(4):
        dx = (3 - k) * 4; dy = -dx; y0 = 604
        b.append(p(f"M{220+dx} {y0+22+dy} Q{290+dx} {y0-18+dy} {360+dx} {y0+22+dy} L{360+dx} {y0+48+dy} "
                   f"Q{290+dx} {y0+8+dy} {220+dx} {y0+48+dy} Z", fill=MADEIRA_CLARA, stroke=GRAFITE, sw=1.5))
    b.append(t(110, 684, "deitadas", 13.5, 600))
    b.append(t(110, 702, "escorregam e abrem", 12, fill=TERRACOTA))
    b.append(t(290, 684, "de cutelo", 13.5, 600))
    b.append(t(290, 702, "dobram juntas", 12, fill=NOGUEIRA))
    b.append(t(200, 734, "os anéis são as réguas: no sentido do golpe,", 12.5))
    b.append(t(200, 752, "ficam de cutelo e não descolam", 12.5))
    H = H_(774, title)
    return frame_cp(title, H, "".join(b), nota="sem escala")[0]


def mt_sarrafo():
    title = "Do sarrafo ao cabo"
    b = [t(20, 100, "1 · Risque a curva na face larga", 16, 600, anchor="start")]
    b.append(t(210, 126, "borda estreita: linhas retas", 12, fill=NOGUEIRA, italic=True))
    b.append(p("M210 130 L210 141", stroke=NOGUEIRA, sw=1))
    b.append(p("M44 150 L354 150 L376 134 L66 134 Z", fill=AREIA, stroke=GRAFITE, sw=2))
    for tt in (0.33, 0.67):
        b.append(p(f"M{44+22*tt:.1f} {150-16*tt:.1f} L{354+22*tt:.1f} {150-16*tt:.1f}", stroke=NOGUEIRA, sw=1, extra=ANEL))
    b.append(r(44, 150, 310, 54, fill=MADEIRA_CLARA, stroke=GRAFITE, sw=2, rx=0))
    b.append(p("M354 150 L376 134 L376 188 L354 204 Z", fill=CARVALHO, stroke=GRAFITE, sw=2))
    for tt in (0.25, 0.5, 0.75):
        xx = 354 + 22 * tt
        b.append(p(f"M{xx:.1f} {150-16*tt:.1f} Q{xx+2.5:.1f} {177-16*tt:.1f} {xx:.1f} {204-16*tt:.1f}", stroke=NOGUEIRA, sw=1.3, extra=ANEL))
    # perfil do cabo: espiga reta e cabo com a ponta 20 mm afastada da linha do olho
    tab = [(0, 26), (0.04, 25.5), (0.17, 22), (0.62, 28), (1, 30)]
    _, pc, pb = mt_cabo_horizontal(104, 167, 322, tab, -20)
    pts = [(56, 155), (104, 155)] + pc + pb[::-1] + [(104, 179), (56, 179)]
    b.append(p("M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + " Z", stroke=TERRACOTA, sw=1.8, extra=' stroke-dasharray="5 3"'))
    b.append(seta(24, 154, 24, 200, color=NOGUEIRA, sw=2.2, head=6))
    b.append(t(24, 218, "golpe", 12, 600, NOGUEIRA))
    b.append(p("M170 224 L170 185", stroke=NOGUEIRA, sw=1))
    b.append(t(170, 236, "face larga: risque e serre a curva", 12.5))
    b.append(p("M365 244 L365 176", stroke=NOGUEIRA, sw=1))
    b.append(t(380, 256, "topo: anéis no sentido do golpe", 12.5, anchor="end"))
    b.append(t(200, 286, "riscada na face dos anéis deitados, a curva", 12.5))
    b.append(t(200, 304, "deixa o topo com os anéis no sentido do golpe,", 12.5))
    b.append(t(200, 322, "e o mesmo anel corre pelo meio do cabo", 12.5))
    b.append(linha_div(342))
    b.append(t(20, 376, "2 · Confira a fibra antes de riscar", 16, 600, anchor="start"))
    b.append(r(30, 396, 340, 32, fill=MADEIRA_CLARA, stroke=GRAFITE, sw=2, rx=1))
    for yy in (404, 412, 420):
        b.append(p(f"M34 {yy} L366 {yy}", stroke=NOGUEIRA, sw=1.2, extra=ANEL))
    b.append(t(200, 448, "fibra reta: linhas paralelas às arestas", 12.5, 600))
    yt, yb = 468, 500
    b.append(r(30, yt, 340, yb - yt, fill=MADEIRA_CLARA, stroke=GRAFITE, sw=2, rx=1))
    for y0 in range(472, 537, 8):
        xa = max(31, 30 + (y0 - (yb - 1)) / 0.1)
        xb = min(369, 30 + (y0 - (yt + 1)) / 0.1)
        if xb > xa:
            b.append(p(f"M{xa:.1f} {y0-0.1*(xa-30):.1f} L{xb:.1f} {y0-0.1*(xb-30):.1f}", stroke=NOGUEIRA, sw=1.2, extra=ANEL))
    b.append(p(f"M230 {yt} L236 {yt+8} L231 {yt+14} L238 {yt+22}", stroke=TERRACOTA, sw=1.8))
    b.append(t(200, 520, "fibra que escapa: a linha sai pela borda", 12.5, 600))
    b.append(t(200, 538, "e é ali que o cabo racha", 12, fill=TERRACOTA))
    b.append(r(20, 556, 360, 52, fill=AREIA, stroke=AREIA, sw=1.2, rx=4))
    b.append(t(200, 577, "numa tora, rache o sarrafo com cunha:", 13, 600))
    b.append(t(200, 595, "a racha segue a fibra, que não escapa", 13))
    H = H_(630, title)
    return frame_cp(title, H, "".join(b), nota="sem escala")[0]


DIAGRAMAS_MT = {
    "mt-pecas": mt_pecas,
    "mt-cabeca": mt_cabeca,
    "mt-cabo": mt_cabo,
    "mt-cunhas": mt_cunhas,
    "mt-tabua": mt_tabua,
    "mt-golpe": mt_golpe,
    "mt-sarrafo": mt_sarrafo,
}


# ---------- Do sarrafo ao bastão: arredondar à mão no berço em V (Técnicas e encaixes, 12/12/2026) ----------
# Identidade Carvalho e Papel: peça em Madeira clara, gabarito em Carvalho, plaina em Aço; Terracota só em
# linhas de corte, cotas e pontos de contato. Geometria calculada (sulco de 90°, Ø 30 mm), esquemas sem escala.
SB_PECA = MADEIRA_CLARA; SB_GAB = CARVALHO


def sb_pts(pts):
    return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + " Z"


def sb_v(cx, vy, meia=45, base=25, larg=80):
    """Fatia do gabarito em corte: bloco com sulco de 90° de vértice (cx, vy) e meia abertura 'meia'."""
    top = vy - meia
    return p(sb_pts([(cx - larg, vy + base), (cx + larg, vy + base), (cx + larg, top), (cx + meia, top),
                     (cx, vy), (cx - meia, top), (cx - larg, top)]), fill=SB_GAB, stroke=GRAFITE, sw=2)


def sb_quadrado_no_v(cx, vy, a):
    """Quadrado de lado a apoiado nas duas faces do V, quina para cima."""
    h = a / math.sqrt(2)
    return [(cx, vy - 2 * h), (cx + h, vy - h), (cx, vy), (cx - h, vy - h)]


def sb_gabarito():
    title = "O gabarito: um V e um batente"
    b = [t(20, 100, "1 · Em corte: dois sulcos na mesma tábua", 16, 600, anchor="start")]
    # tábua de cutelo: sulco fundo em cima, sulco raso embaixo
    x0, x1, y0, y1 = 150, 250, 160, 340
    b.append(p(sb_pts([(x0, y0), (165, y0), (200, y0 + 35), (235, y0), (x1, y0), (x1, y1), (220, y1),
                       (200, y1 - 20), (180, y1), (x0, y1)]), fill=SB_GAB, stroke=GRAFITE, sw=2))
    for xx in (163, 177, 223, 237):
        b.append(p(f"M{xx} {y0 + 40} L{xx} {y1 - 26}", stroke=NOGUEIRA, sw=1, extra=' stroke-opacity=".5"'))
    b.append(p(sb_pts(sb_quadrado_no_v(200, y0 + 35, 44)), fill=SB_PECA, stroke=GRAFITE, sw=2))
    b.append(c(200, y0 + 35, 3.5, fill=TERRACOTA, stroke=TERRACOTA, sw=1))
    b.append(p(f"M{x1 + 4} {y0 + 12} L272 {y0 + 12}", stroke=NOGUEIRA, sw=1))
    b.append(t(278, y0 + 8, "sulco fundo:", 12.5, 600, anchor="start"))
    b.append(t(278, y0 + 25, "sarrafos grossos", 12.5, anchor="start"))
    b.append(p(f"M{x1 + 4} {y1 - 24} L272 {y1 - 24}", stroke=NOGUEIRA, sw=1))
    b.append(t(278, y1 - 28, "sulco raso:", 12.5, 600, anchor="start"))
    b.append(t(278, y1 - 11, "sarrafos finos", 12.5, anchor="start"))
    b.append(p(f"M{x0 - 4} {y0 + 90} L126 {y0 + 90}", stroke=NOGUEIRA, sw=1))
    b.append(t(120, y0 + 86, "tábua", 12.5, 600, anchor="end"))
    b.append(t(120, y0 + 103, "de cutelo", 12.5, anchor="end"))
    b.append(p(f"M20 {y1 + 2} L380 {y1 + 2}", stroke=NOGUEIRA, sw=1.5))
    b.append(t(200, y1 + 34, "use o sulco que combina com a espessura", 12.5))
    b.append(t(200, y1 + 52, "da peça; para trocar, vire a tábua", 12.5))
    b.append(linha_div(446))
    b.append(t(20, 480, "2 · De lado: a peça encosta no batente", 16, 600, anchor="start"))
    yb = 640  # topo da bancada
    b.append(r(10, yb, 380, 16, fill=AREIA, stroke=NOGUEIRA, sw=1.5, rx=0))
    b.append(r(56, 566, 290, 44, fill=SB_PECA, stroke=GRAFITE, sw=2, rx=0))      # peça: a parte de baixo fica no sulco
    b.append(r(30, 590, 316, 50, fill=SB_GAB, stroke=GRAFITE, sw=2, rx=0))       # gabarito, visto de lado, na frente
    b.append(p("M56 610 L346 610", stroke=GRAFITE, sw=1.2, extra=' stroke-dasharray="5 4" stroke-opacity=".7"'))
    b.append(r(346, 556, 26, 84, fill=SB_GAB, stroke=GRAFITE, sw=2, rx=0))      # batente parafusado na ponta
    for yy in (572, 612):
        b.append(c(359, yy, 3.5, fill=ACO, stroke=GRAFITE, sw=1.2))
    b.append(plaina_bancada(170, 566, 120))
    b.append(seta(176, 512, 316, 512, color=NOGUEIRA, sw=2.4, head=7))
    b.append(t(246, 503, "avanço da plaina", 12.5, 600, NOGUEIRA))
    b.append(p("M364 552 L364 534", stroke=NOGUEIRA, sw=1))
    b.append(t(372, 528, "batente", 12.5, 600, anchor="end"))
    b.append(t(42, 690, "a linha tracejada é o fundo do sulco:", 12.5, anchor="start"))
    b.append(t(42, 708, "a peça fica meio embutida no gabarito", 12.5, anchor="start"))
    b.append(t(42, 736, "o gabarito fica preso à bancada; a plaina", 12.5, anchor="start"))
    b.append(t(42, 754, "empurra a peça contra o batente", 12.5, anchor="start"))
    H = H_(780, title)
    return frame_cp(title, H, "".join(b), nota="sem escala")[0]


def sb_octogono():
    title = "Risque o octógono no topo"
    b = [t(20, 100, "1 · Pelas diagonais (sarrafo de 30 mm)", 16, 600, anchor="start")]
    k = 6                     # px por mm
    cx, cy, m = 200, 230, 15 * k
    x0, y0, x1, y1 = cx - m, cy - m, cx + m, cy + m
    b.append(r(x0, y0, 2 * m, 2 * m, fill=SB_PECA, stroke=GRAFITE, sw=2, rx=0))
    # aneis do topo, discretos
    b.append(p(f"M{x0} {y0} L{x1} {y1} M{x1} {y0} L{x0} {y1}", stroke=NOGUEIRA, sw=1.2, extra=' stroke-dasharray="5 4"'))
    b.append(f'<circle cx="{cx}" cy="{cy}" r="{m}" fill="none" stroke="{CARVALHO}" stroke-width="1.6" stroke-dasharray="3 3"/>')
    # octógono: retas a 45° tangentes ao círculo, cortando os quatro cantos
    rc = m / math.cos(math.pi / 8)
    octo = [(cx + rc * math.cos(math.pi / 8 + i * math.pi / 4), cy + rc * math.sin(math.pi / 8 + i * math.pi / 4)) for i in range(8)]
    b.append(p(sb_pts(octo), stroke=GRAFITE, sw=2))
    d = m / math.sqrt(2)
    for sx, sy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        b.append(c(cx + sx * d, cy + sy * d, 4, fill=TERRACOTA, stroke=TERRACOTA, sw=1))
    b.append(c(cx, cy, 3, fill=GRAFITE, stroke=GRAFITE, sw=1))
    # cota de 15 mm ao longo da diagonal (sup. direita)
    b.append(p(f"M{cx + 7:.1f} {cy - 7 - 10:.1f} L{cx + d + 7:.1f} {cy - d - 7 - 10:.1f}", stroke=TERRACOTA, sw=1.5))
    b.append(t(cx + 20, cy - 52, "15 mm", 12, 600, TERRACOTA, anchor="end"))
    b.append(mt_cota_h(x0, x1, y0 - 14, "30 mm"))
    b.append(t(200, 356, "do centro, meça metade da espessura em cada", 12.5))
    b.append(t(200, 374, "diagonal; por esses pontos, risque a 45°", 12.5))
    b.append(linha_div(396))
    b.append(t(20, 430, "2 · Ou pela regra 7–10–7, na face", 16, 600, anchor="start"))
    # a face de 30 mm vista de frente, com as duas linhas ao longo do comprimento
    fx0, fx1, fy0, fy1 = 110, 290, 470, 560
    b.append(r(fx0, fy0, fx1 - fx0, fy1 - fy0, fill=SB_PECA, stroke=GRAFITE, sw=2, rx=0))
    for xx in (fx0 + 8.75 * k, fx1 - 8.75 * k):
        b.append(p(f"M{xx:.1f} {fy0} L{xx:.1f} {fy1}", stroke=GRAFITE, sw=2))
    b.append(p(f"M{fx0} {fy1 + 14} L{fx1} {fy1 + 14}", stroke=TERRACOTA, sw=1.5))
    for xx in (fx0, fx0 + 8.75 * k, fx1 - 8.75 * k, fx1):
        b.append(p(f"M{xx:.1f} {fy1 + 8} L{xx:.1f} {fy1 + 20}", stroke=TERRACOTA, sw=1.5))
    b.append(t(fx0 + 8.75 * k / 2, fy1 + 36, "8,75", 12, 600, TERRACOTA))
    b.append(t(200, fy1 + 36, "12,5", 12, 600, TERRACOTA))
    b.append(t(fx1 - 8.75 * k / 2, fy1 + 36, "8,75", 12, 600, TERRACOTA))
    b.append(t(fx1 + 8, fy1 + 36, "mm", 12, 600, TERRACOTA, anchor="start"))
    b.append(t(fx0 + 8.75 * k / 2, fy0 - 10, "7", 13, 600, NOGUEIRA))
    b.append(t(200, fy0 - 10, "10", 13, 600, NOGUEIRA))
    b.append(t(fx1 - 8.75 * k / 2, fy0 - 10, "7", 13, 600, NOGUEIRA))
    b.append(t(200, 626, "7 + 10 + 7 = 24 partes; 30 mm ÷ 24 = 1,25 mm", 12.5))
    b.append(t(200, 644, "a conta exata dá 8,8 · 12,4 · 8,8 mm", 12, fill=NOGUEIRA, italic=True))
    b.append(t(200, 672, "risque as duas linhas nas quatro faces", 12.5))
    H = H_(700, title)
    return frame_cp(title, H, "".join(b), nota="sem escala")[0]


def sb_sequencia():
    title = "Quina para cima, sempre"
    a = 60                                     # lado do quadrado (Ø 30 mm a 2 px/mm)
    rr = a / 2                                 # raio do círculo inscrito
    b = []
    paineis = [(105, 250, "1 · O quadrado no V"), (295, 250, "2 · Aplaine a quina"),
               (105, 470, "3 · Gire 90°, 4 vezes"), (295, 470, "4 · Para 16: gire 22,5°")]
    for cx, vy, rot in paineis:
        b.append(t(cx, vy - 130, rot, 13.5, 600))
        b.append(sb_v(cx, vy))
    # 1: quadrado, quina para cima; linha de corte até o octógono
    cx, vy = paineis[0][:2]
    b.append(p(sb_pts(sb_quadrado_no_v(cx, vy, a)), fill=SB_PECA, stroke=GRAFITE, sw=2))
    yc = vy - rr * math.sqrt(2)                  # centro da peça
    yt = yc - rr                                 # altura da nova face
    hw = rr * math.tan(math.pi / 8)
    b.append(p(f"M{cx - hw - 18:.1f} {yt:.1f} L{cx + hw + 18:.1f} {yt:.1f}", stroke=TERRACOTA, sw=1.8, extra=' stroke-dasharray="5 3"'))
    b.append(c(cx - a / math.sqrt(2) / 2, vy - a / math.sqrt(2) / 2, 3.5, fill=TERRACOTA, stroke=TERRACOTA, sw=1))
    b.append(c(cx + a / math.sqrt(2) / 2, vy - a / math.sqrt(2) / 2, 3.5, fill=TERRACOTA, stroke=TERRACOTA, sw=1))
    b.append(t(cx, vy + 46, "apoio em duas faces", 12, fill=NOGUEIRA, italic=True))
    # 2: a quina de cima vira face; plaina por cima
    cx, vy = paineis[1][:2]
    yc = vy - rr * math.sqrt(2); h = a / math.sqrt(2)
    # quadrado com a quina de cima cortada na reta y = yc - rr
    dy = (yc - rr) - (vy - 2 * h)
    pts = [(cx - dy, yc - rr), (cx + dy, yc - rr), (cx + h, vy - h), (cx, vy), (cx - h, vy - h)]
    b.append(p(sb_pts(pts), fill=SB_PECA, stroke=GRAFITE, sw=2))
    b.append(r(cx - 50, yc - rr - 16, 100, 16, fill=ACO, stroke=GRAFITE, sw=2, rx=3))
    b.append(t(cx, yc - rr - 22, "sola da plaina", 11.5, fill=NOGUEIRA, italic=True))
    b.append(t(cx, vy + 46, "até as duas linhas", 12, fill=NOGUEIRA, italic=True))
    # 3: octógono apoiado em duas faces; seta de giro
    cx, vy = paineis[2][:2]
    yc = vy - rr * math.sqrt(2)
    b.append(mt_poligono(cx, yc, rr / math.cos(math.pi / 8), 8, fill=SB_PECA, stroke=GRAFITE, sw=2, rot=math.pi / 8))
    b.append(p(f"M{cx + 42:.1f} {yc - 22:.1f} A 46 46 0 0 0 {cx - 30:.1f} {yc - 36:.1f}", stroke=NOGUEIRA, sw=2))
    b.append(p(f"M{cx - 22:.1f} {yc - 42:.1f} L{cx - 30:.1f} {yc - 36:.1f} L{cx - 24:.1f} {yc - 28:.1f}", stroke=NOGUEIRA, sw=2))
    b.append(t(cx, vy + 46, "oito faces iguais", 12, fill=NOGUEIRA, italic=True))
    # 4: octógono girado 22,5°, apoiado em duas quinas; nova linha de corte
    cx, vy = paineis[3][:2]
    R8 = rr / math.cos(math.pi / 8)
    yc = vy - R8 * math.sqrt(2)
    b.append(mt_poligono(cx, yc, R8, 8, fill=SB_PECA, stroke=GRAFITE, sw=2, rot=-math.pi / 2))
    for s in (-1, 1):
        b.append(c(cx + s * R8 / math.sqrt(2), yc + R8 / math.sqrt(2), 3.5, fill=TERRACOTA, stroke=TERRACOTA, sw=1))
    y16 = yc - rr                                # a nova face fica a um raio do centro
    b.append(p(f"M{cx - 16:.1f} {y16:.1f} L{cx + 16:.1f} {y16:.1f}", stroke=TERRACOTA, sw=1.8, extra=' stroke-dasharray="5 3"'))
    b.append(t(cx, vy + 46, "apoio em duas quinas", 12, fill=TERRACOTA, italic=True))
    b.append(linha_div(548))
    b.append(t(200, 580, "num V de 90°, o quadrado e o octógono", 12.5))
    b.append(t(200, 598, "se apoiam em duas faces, firmes; a partir", 12.5))
    b.append(t(200, 616, "dos 16 lados, a peça toca o V pelas quinas:", 12.5))
    b.append(t(200, 634, "segure contra o batente e tire aparas finas", 12.5))
    H = H_(664, title)
    return frame_cp(title, H, "".join(b), nota="sem escala")[0]


def sb_fibra_peca(y, sobe):
    """Sarrafo de lado com a fibra inclinada: 'sobe' = a fibra sobe no sentido do avanço (contra a fibra)."""
    g = [r(30, y, 340, 44, fill=SB_PECA, stroke=GRAFITE, sw=2, rx=0)]
    inc = -0.16 if sobe else 0.16
    x = -260
    while x < 420:
        # reta de inclinação 'inc' (positiva desce para a direita), recortada no retângulo
        pts = []
        for i in range(0, 341, 4):
            xx = 30 + i
            yy = y + 22 + (xx - (x + 200)) * inc
            if y + 2 < yy < y + 42:
                pts.append((xx, yy))
        if len(pts) > 1:
            g.append(p("M" + " L".join(f"{a:.1f} {b_:.1f}" for a, b_ in pts), stroke=NOGUEIRA, sw=1.2, extra=' stroke-opacity=".9"'))
        x += 26
    return "".join(g)


def sb_fibra():
    title = "Quando a fibra vira, vire a peça"
    b = [t(20, 100, "1 · A favor da fibra", 16, 600, anchor="start")]
    b.append(sb_fibra_peca(170, False))
    b.append(plaina_bancada(150, 170, 120))
    b.append(seta(40, 236, 360, 236, color=NOGUEIRA, sw=2.2, head=7))
    b.append(t(200, 256, "avanço", 12, 600, NOGUEIRA))
    b.append(t(200, 282, "a fibra desce no sentido do avanço:", 12.5))
    b.append(t(200, 300, "a lâmina corta e a apara sai lisa", 12.5))
    b.append(linha_div(322))
    b.append(t(20, 356, "2 · Contra a fibra", 16, 600, anchor="start"))
    b.append(sb_fibra_peca(426, True))
    # arrancamento à frente da lâmina
    b.append(p("M232 426 L238 432 L244 427 L250 434 L257 428 L263 433 L270 426", stroke=TERRACOTA, sw=2, fill=PAPEL))
    b.append(plaina_bancada(150, 426, 120))
    b.append(seta(40, 492, 360, 492, color=NOGUEIRA, sw=2.2, head=7))
    b.append(t(200, 512, "avanço", 12, 600, NOGUEIRA))
    b.append(t(200, 538, "a fibra sobe à frente da lâmina, racha", 12.5))
    b.append(t(200, 556, "adiante do corte e arranca lascas", 12.5, fill=TERRACOTA))
    b.append(linha_div(578))
    b.append(t(20, 612, "3 · Vire de ponta a ponta", 16, 600, anchor="start"))
    b.append(r(40, 640, 250, 26, fill=SB_PECA, stroke=GRAFITE, sw=2, rx=0))
    b.append(t(56, 658, "A", 13, 600, NOGUEIRA)); b.append(t(274, 658, "B", 13, 600, NOGUEIRA))
    b.append(r(294, 630, 16, 46, fill=SB_GAB, stroke=GRAFITE, sw=2, rx=0))
    b.append(r(40, 712, 250, 26, fill=SB_PECA, stroke=GRAFITE, sw=2, rx=0))
    b.append(t(56, 730, "B", 13, 600, NOGUEIRA)); b.append(t(274, 730, "A", 13, 600, NOGUEIRA))
    b.append(r(294, 702, 16, 46, fill=SB_GAB, stroke=GRAFITE, sw=2, rx=0))
    b.append(p("M330 653 Q366 689 330 725", stroke=NOGUEIRA, sw=2))
    b.append(p("M338 721 L330 725 L333 716", stroke=NOGUEIRA, sw=2))
    b.append(t(302, 624, "batente", 11.5, fill=NOGUEIRA, italic=True))
    b.append(t(200, 770, "a plaina e o batente não mudam de lado:", 12.5))
    b.append(t(200, 788, "quem troca de ponta é a peça", 12.5))
    H = H_(812, title)
    return frame_cp(title, H, "".join(b), nota="sem escala")[0]


def sb_lados():
    title = "Quantos lados até o redondo?"
    b = [t(20, 100, "Sarrafo de Ø 30 mm: quanto a quina passa do círculo", 12.5, fill=NOGUEIRA, anchor="start", italic=True)]
    rr = 60                                     # 15 mm a 4 px/mm
    casos = [(105, 215, 4), (295, 215, 8), (105, 445, 16), (295, 445, 32)]
    for cx, cy, n in casos:
        Rn = rr / math.cos(math.pi / n)
        rot = -math.pi / 2 + math.pi / n
        b.append(mt_poligono(cx, cy, Rn, n, fill=SB_PECA, stroke=GRAFITE, sw=1.8, rot=rot))
        b.append(f'<circle cx="{cx}" cy="{cy}" r="{rr}" fill="none" stroke="{TERRACOTA}" stroke-width="1.4" stroke-dasharray="4 3"/>')
        exc = 15 * (1 / math.cos(math.pi / n) - 1)
        txt = f"{exc:.2f}".replace(".", ",") if exc < 0.1 else f"{exc:.1f}".replace(".", ",")
        b.append(t(cx, cy + 112, f"{n} lados", 14, 600))
        b.append(t(cx, cy + 130, f"quina a {txt} mm do círculo", 12, 600, TERRACOTA))
    b.append(linha_div(600))
    b.append(t(200, 632, "cada volta dobra o número de lados e tira", 12.5))
    b.append(t(200, 650, "quinas cada vez menores; com 32 lados, o", 12.5))
    b.append(t(200, 668, "excesso é menor que uma apara de plaina", 12.5))
    b.append(t(200, 698, "excesso = r × (1 / cos(180° ÷ n) − 1)", 12, fill=NOGUEIRA, italic=True))
    H = H_(724, title)
    return frame_cp(title, H, "".join(b), nota="sem escala")[0]


def sb_berco():
    title = "Peças longas: berço com pontas"
    b = [t(20, 100, "1 · De lado", 16, 600, anchor="start")]
    # base e cabeceiras do berço; a peça gira entre duas pontas de parafuso
    b.append(r(20, 236, 360, 16, fill=SB_GAB, stroke=GRAFITE, sw=2, rx=0))
    b.append(r(20, 150, 360, 86, fill=AREIA, stroke=GRAFITE, sw=1.5, rx=0, extra=' fill-opacity=".55"'))
    b.append(r(20, 150, 22, 86, fill=SB_GAB, stroke=GRAFITE, sw=2, rx=0))
    b.append(r(358, 150, 22, 86, fill=SB_GAB, stroke=GRAFITE, sw=2, rx=0))
    b.append(r(46, 178, 308, 36, fill=SB_PECA, stroke=GRAFITE, sw=2, rx=0))
    for x0, s in ((42, 1), (358, -1)):
        b.append(p(f"M{x0} 192 L{x0 + s * 10} 196 L{x0} 200 Z", fill=ACO, stroke=GRAFITE, sw=1.5))
    b.append(p("M30 196 L370 196", stroke=TERRACOTA, sw=1.2, extra=' stroke-dasharray="6 4"'))
    b.append(plaina_bancada(140, 150, 120))
    b.append(t(200, 276, "a lateral do berço (ao fundo) fica um raio", 12.5))
    b.append(t(200, 294, "acima do eixo das pontas", 12.5))
    b.append(linha_div(316))
    b.append(t(20, 350, "2 · Em corte", 16, 600, anchor="start"))
    cx, cy, rr = 200, 470, 50
    b.append(p(sb_pts([(100, 560), (300, 560), (300, cy - rr), (276, cy - rr), (276, 536), (124, 536), (124, cy - rr), (100, cy - rr)]),
               fill=SB_GAB, stroke=GRAFITE, sw=2))
    b.append(mt_poligono(cx, cy, rr / math.cos(math.pi / 16), 16, fill=AREIA, stroke=NOGUEIRA, sw=1.2, rot=math.pi / 16))
    b.append(f'<circle cx="{cx}" cy="{cy}" r="{rr}" fill="{SB_PECA}" stroke="{GRAFITE}" stroke-width="2"/>')
    b.append(c(cx, cy, 4, fill=ACO, stroke=GRAFITE, sw=1.5))
    b.append(r(80, cy - rr - 16, 240, 16, fill=ACO, stroke=GRAFITE, sw=2, rx=3))
    b.append(t(200, cy - rr - 24, "sola da plaina, apoiada nas laterais", 12, fill=NOGUEIRA, italic=True))
    b.append(mt_cota_v(cx + 6, cy - rr, cy, "r"))
    b.append(t(cx, cy + 22, "eixo", 11.5, 600, NOGUEIRA))
    b.append(t(200, 594, "as últimas passadas correm sobre as", 12.5))
    b.append(t(200, 612, "laterais: quando a sola encosta, a peça", 12.5))
    b.append(t(200, 630, "chegou ao diâmetro de ponta a ponta", 12.5))
    H = H_(656, title)
    return frame_cp(title, H, "".join(b), nota="sem escala")[0]


DIAGRAMAS_SB = {
    "sb-gabarito": sb_gabarito,
    "sb-octogono": sb_octogono,
    "sb-sequencia": sb_sequencia,
    "sb-fibra": sb_fibra,
    "sb-lados": sb_lados,
    "sb-berco": sb_berco,
}

def eua_rotulos(x, y, nome, data, ideia1, ideia2=None):
    g = [t(x, y, nome, 15, 600, GRAFITE, "start"), t(x, y + 18, data, 12, 400, NOGUEIRA, "start", italic=True),
         t(x, y + 40, ideia1, 12.5, 400, GRAFITE, "start")]
    if ideia2:
        g.append(t(x, y + 57, ideia2, 12.5, 400, GRAFITE, "start"))
    return "".join(g)


def eua_shaker(x0, y0):
    """Cadeira de travessas, de frente."""
    g = []
    for xp in (x0 + 28, x0 + 102):
        g.append(r(xp - 3.5, y0 + 6, 7, 144, fill=MADEIRA_CLARA, stroke=GRAFITE, sw=1.4, rx=3))
        g.append(c(xp, y0 + 3, 4.5, fill=MADEIRA_CLARA, stroke=GRAFITE, sw=1.4))
    for yy, alt in ((y0 + 20, 10), (y0 + 40, 9), (y0 + 59, 8)):
        g.append(p(f"M{x0+28} {yy+2} Q{x0+65} {yy-3} {x0+102} {yy+2} L{x0+102} {yy+alt} Q{x0+65} {yy+alt-3} {x0+28} {yy+alt} Z",
                   fill=MADEIRA_CLARA, stroke=GRAFITE, sw=1.3))
    # assento de fita: xadrez na borda da frente
    g.append(r(x0 + 14, y0 + 86, 102, 9, fill=PAPEL, stroke=GRAFITE, sw=1.3, rx=1))
    for i in range(12):
        if i % 2 == 0:
            g.append(r(x0 + 14 + i * 8.5, y0 + 86, 8.5, 4.5, fill=ACO, stroke="none", sw=0, rx=0))
        else:
            g.append(r(x0 + 14 + i * 8.5, y0 + 90.5, 8.5, 4.5, fill=ACO, stroke="none", sw=0, rx=0))
    g.append(r(x0 + 14, y0 + 86, 102, 9, fill="none", stroke=GRAFITE, sw=1.3, rx=1))
    for xp in (x0 + 14, x0 + 116):
        g.append(r(xp - 3.5, y0 + 80, 7, 70, fill=MADEIRA_CLARA, stroke=GRAFITE, sw=1.4, rx=3))
    for yy in (y0 + 116, y0 + 134):
        g.append(r(x0 + 14, yy, 102, 4, fill=MADEIRA_CLARA, stroke=GRAFITE, sw=1.1, rx=2))
    return "".join(g)


def eua_morris(x0, y0):
    """Poltrona Morris à maneira de Stickley, de lado: encosto reclinado, braço largo e espigas passantes."""
    g = []
    # encosto reclinado com almofada
    g.append(p(f"M{x0+100} {y0+100} L{x0+114} {y0+100} L{x0+140} {y0+14} L{x0+126} {y0+10} Z", fill=MADEIRA_CLARA, stroke=GRAFITE, sw=1.4))
    g.append(p(f"M{x0+92} {y0+96} L{x0+112} {y0+22} Q{x0+118} {y0+16} {x0+122} {y0+24} L{x0+104} {y0+98} Z", fill=NOGUEIRA, stroke=GRAFITE, sw=1.3))
    # pernas quadradas
    for xp in (x0 + 18, x0 + 98):
        g.append(r(xp, y0 + 62, 15, 88, fill=MADEIRA_CLARA, stroke=GRAFITE, sw=1.4, rx=1))
    # ripas sob o braço e travessa de baixo
    for xs in (x0 + 41, x0 + 53, x0 + 65, x0 + 77):
        g.append(r(xs, y0 + 72, 8, 36, fill=MADEIRA_CLARA, stroke=GRAFITE, sw=1.1, rx=0))
    g.append(r(x0 + 33, y0 + 106, 65, 10, fill=MADEIRA_CLARA, stroke=GRAFITE, sw=1.3, rx=0))
    # almofada do assento
    g.append(r(x0 + 30, y0 + 92, 74, 14, fill=NOGUEIRA, stroke=GRAFITE, sw=1.3, rx=4))
    # braço largo, em balanço na frente, com a mísula
    g.append(r(x0 + 6, y0 + 56, 120, 8, fill=MADEIRA_CLARA, stroke=GRAFITE, sw=1.4, rx=1))
    g.append(p(f"M{x0+33} {y0+64} L{x0+33} {y0+84} Q{x0+37} {y0+70} {x0+46} {y0+64} Z", fill=MADEIRA_CLARA, stroke=GRAFITE, sw=1.2))
    # pinos de regulagem do encosto, no fundo do braço
    for xx in (x0 + 108, x0 + 115, x0 + 122):
        g.append(c(xx, y0 + 52, 2.2, fill=GRAFITE, stroke=GRAFITE, sw=1))
    # pontas das espigas passantes na face das pernas
    for xp in (x0 + 18, x0 + 98):
        for yy in (y0 + 108, y0 + 136):
            g.append(r(xp + 4.5, yy, 6, 7, fill=CARVALHO, stroke=GRAFITE, sw=1, rx=0))
    return "".join(g)


def eua_greene(x0, y0):
    """Cadeira à maneira dos Greene, de frente: cloud lift no encosto e tampões de ébano."""
    g = []
    for xp in (x0 + 24, x0 + 106):
        g.append(r(xp - 5, y0 + 18, 10, 132, fill=MADEIRA_CLARA, stroke=GRAFITE, sw=1.4, rx=1))
    # travessa de cima com o cloud lift (degraus em curva que sobem no meio)
    d = (f"M{x0+14} {y0+30} L{x0+14} {y0+20} L{x0+38} {y0+20} Q{x0+42} {y0+20} {x0+43} {y0+16} Q{x0+44} {y0+12} {x0+49} {y0+12} "
         f"L{x0+81} {y0+12} Q{x0+86} {y0+12} {x0+87} {y0+16} Q{x0+88} {y0+20} {x0+92} {y0+20} L{x0+116} {y0+20} L{x0+116} {y0+30} Z")
    g.append(p(d, fill=MADEIRA_CLARA, stroke=GRAFITE, sw=1.4))
    # tábua central do encosto
    g.append(r(x0 + 52, y0 + 30, 26, 56, fill=MADEIRA_CLARA, stroke=GRAFITE, sw=1.3, rx=1))
    g.append(p(f"M{x0+65} {y0+40} L{x0+65} {y0+74}", stroke=CARVALHO, sw=1.4))
    # assento e travessas
    g.append(r(x0 + 14, y0 + 86, 102, 10, fill=MADEIRA_CLARA, stroke=GRAFITE, sw=1.4, rx=1))
    g.append(r(x0 + 29, y0 + 124, 72, 6, fill=MADEIRA_CLARA, stroke=GRAFITE, sw=1.2, rx=0))
    # tampões de ébano
    for (xx, yy) in ((x0 + 21, y0 + 23), (x0 + 106, y0 + 23), (x0 + 21, y0 + 89), (x0 + 106, y0 + 89),
                     (x0 + 24, y0 + 125), (x0 + 106, y0 + 125)):
        g.append(r(xx - 2.5, yy - 2, 5, 5, fill=GRAFITE, stroke=GRAFITE, sw=0.6, rx=0.5))
    return "".join(g)


def eua_nakashima(x0, y0):
    """Cadeira de espaldar de varetas à maneira da Straight Chair, de frente."""
    g = []
    # pernas abertas
    for (xa, xb, cor) in ((x0 + 40, x0 + 33, CARVALHO), (x0 + 90, x0 + 97, CARVALHO), (x0 + 26, x0 + 10, NOGUEIRA), (x0 + 104, x0 + 120, NOGUEIRA)):
        g.append(p(f"M{xa-3.5} {y0+100} L{xa+3.5} {y0+100} L{xb+2.5} {y0+150} L{xb-2.5} {y0+150} Z", fill=cor, stroke=GRAFITE, sw=1.2))
    g.append(p(f"M{x0+22} {y0+128} L{x0+108} {y0+128}", stroke=GRAFITE, sw=3.4))
    g.append(p(f"M{x0+22} {y0+128} L{x0+108} {y0+128}", stroke=MADEIRA_CLARA, sw=1.8))
    # varetas de hicória
    for i in range(8):
        xb = x0 + 30 + i * 10
        xt = x0 + 22 + i * 12.3
        g.append(p(f"M{xb} {y0+92} L{xt:.1f} {y0+22}", stroke=GRAFITE, sw=3.6))
        g.append(p(f"M{xb} {y0+92} L{xt:.1f} {y0+22}", stroke=MADEIRA_CLARA, sw=2))
    # travessa de cima, curva, de nogueira
    g.append(p(f"M{x0+12} {y0+20} Q{x0+65} {y0+8} {x0+118} {y0+20} L{x0+118} {y0+30} Q{x0+65} {y0+18} {x0+12} {y0+30} Z", fill=NOGUEIRA, stroke=GRAFITE, sw=1.4))
    # assento esculpido, de nogueira, visto de frente
    g.append(p(f"M{x0+8} {y0+92} Q{x0+65} {y0+86} {x0+122} {y0+92} L{x0+120} {y0+102} Q{x0+65} {y0+108} {x0+10} {y0+102} Z", fill=NOGUEIRA, stroke=GRAFITE, sw=1.4))
    return "".join(g)


def eua_cadeiras():
    title = "Quatro cadeiras, quatro ideias"
    b = [t(20, 100, "Silhuetas simplificadas, em ordem de data", 12.5, 400, NOGUEIRA, "start", italic=True)]
    linhas = (
        (eua_shaker, "Shakers", "c. 1830–1860 · bordo e fita de lã", "leveza: tirar madeira de onde", "ela não trabalha"),
        (eua_morris, "Gustav Stickley", "c. 1901–1916 · carvalho e couro", "a estrutura à mostra: espigas", "e cavilhas viram ornamento"),
        (eua_greene, "Greene & Greene", "1906–1909 · mogno e ébano", "o detalhe: o cloud lift e", "os tampões de ébano"),
        (eua_nakashima, "George Nakashima", "1946 · nogueira e hicória", "a madeira conduz: varetas", "leves, assento esculpido"),
    )
    y = 118
    for i, (desenho, nome, data, i1, i2) in enumerate(linhas):
        b.append(desenho(24, y))
        b.append(p(f"M18 {y+151} L162 {y+151}", stroke=AREIA, sw=1.5))
        b.append(eua_rotulos(184, y + 52, nome, data, i1, i2))
        if i < 3:
            b.append(linha_div(y + 168))
        y += 182
    b.append(t(200, y + 6, "da leveza à estrutura, do detalhe à árvore", 13, 600, NOGUEIRA))
    H = H_(y + 30, title)
    return frame_cp(title, H, "".join(b), nota="sem escala")[0]


def eua_carvalho():
    title = "De onde vem o espelhado do carvalho"
    b = [t(20, 100, "1 · O topo da tora: anéis e raios", 16, 600, GRAFITE, "start")]
    cx, cy, R = 168, 226, 96
    b.append(c(cx, cy, R + 7, fill=NOGUEIRA, stroke=GRAFITE, sw=2))
    b.append(c(cx, cy, R, fill=MADEIRA_CLARA, stroke=GRAFITE, sw=1.2))
    for rr in (18, 34, 50, 66, 82):
        b.append(f'<circle cx="{cx}" cy="{cy}" r="{rr}" fill="none" stroke="{CARVALHO}" stroke-width="1.4"/>')
    for k in range(28):
        a = 2 * math.pi * k / 28 + 0.05
        b.append(p(f"M{cx+6*math.cos(a):.1f} {cy+6*math.sin(a):.1f} L{cx+(R-2)*math.cos(a):.1f} {cy+(R-2)*math.sin(a):.1f}",
                   stroke=NOGUEIRA, sw=0.9, extra=VEIO_EUA))
    # tábua radial (face ao longo do raio) e tábua tangencial (face ao longo dos anéis)
    b.append(r(cx - 9, cy - 90, 18, 78, fill=PAPEL, stroke=GRAFITE, sw=2, rx=1, extra=' fill-opacity=".55"'))
    b.append(r(cx - 52, cy + 56, 104, 16, fill=PAPEL, stroke=GRAFITE, sw=2, rx=1, extra=' fill-opacity=".55"'))
    b.append(p(f"M{cx+11} {cy-60} L288 {cy-60}", stroke=AREIA, sw=1.2))
    b.append(t(294, cy - 64, "tábua radial", 14, 600, GRAFITE, "start"))
    b.append(t(294, cy - 47, "corta ao longo", 12, 400, NOGUEIRA, "start", italic=True))
    b.append(t(294, cy - 32, "dos raios", 12, 400, NOGUEIRA, "start", italic=True))
    b.append(p(f"M{cx+54} {cy+64} L288 {cy+64}", stroke=AREIA, sw=1.2))
    b.append(t(294, cy + 60, "tábua", 14, 600, GRAFITE, "start"))
    b.append(t(294, cy + 76, "tangencial", 14, 600, GRAFITE, "start"))
    b.append(t(294, cy + 93, "corta os raios", 12, 400, NOGUEIRA, "start", italic=True))
    b.append(p(f"M{cx+70} {cy+4} L288 {cy+12}", stroke=AREIA, sw=1.2))
    b.append(t(294, cy + 16, "raios", 12, 400, NOGUEIRA, "start", italic=True))
    b.append(linha_div(350))
    b.append(t(20, 384, "2 · O que aparece na face", 16, 600, GRAFITE, "start"))
    # face radial: fibra reta e manchas dos raios
    fx, fy, fw, fh = 30, 400, 160, 150
    b.append(r(fx, fy, fw, fh, fill=MADEIRA_CLARA, stroke=GRAFITE, sw=2, rx=1))
    for xx in range(fx + 10, fx + fw, 13):
        b.append(p(f"M{xx} {fy+3} L{xx+2} {fy+fh-3}", stroke=CARVALHO, sw=1.3))
    rnd = [(52, 425, 26), (118, 440, 34), (70, 470, 30), (150, 482, 22), (48, 512, 28), (112, 520, 36), (160, 535, 16)]
    for (ex, ey, ew) in rnd:
        b.append(f'<ellipse cx="{ex}" cy="{ey}" rx="{ew/2}" ry="4.2" transform="rotate(-14 {ex} {ey})" fill="{PAPEL}" stroke="{NOGUEIRA}" stroke-width="1" fill-opacity=".85"/>')
    b.append(t(fx + fw / 2, fy + fh + 22, "radial", 14, 600))
    b.append(t(fx + fw / 2, fy + fh + 39, "o espelhado: os raios", 12))
    b.append(t(fx + fw / 2, fy + fh + 55, "deitados na face", 12))
    # face tangencial: catedrais e raios como riscos curtos
    gx = 210
    b.append(r(gx, fy, fw, fh, fill=MADEIRA_CLARA, stroke=GRAFITE, sw=2, rx=1))
    for k in range(5):  # catedrais encaixadas: as mais estreitas sobem mais
        w, py, cxm = 12 + 15 * k, fy + 16 + 19 * k, gx + 80
        b.append(p(f"M{cxm-w} {fy+fh-3} C{cxm-w} {py+30} {cxm-7} {py} {cxm} {py} C{cxm+7} {py} {cxm+w} {py+30} {cxm+w} {fy+fh-3}",
                   stroke=CARVALHO, sw=1.4))
    for (ex, ey) in ((228, 420), (262, 430), (330, 418), (348, 470), (226, 500), (300, 520), (350, 528), (240, 538)):
        b.append(p(f"M{ex} {ey} L{ex} {ey+7}", stroke=NOGUEIRA, sw=1.6))
    b.append(t(gx + fw / 2, fy + fh + 22, "tangencial", 14, 600))
    b.append(t(gx + fw / 2, fy + fh + 39, "a catedral dos anéis;", 12))
    b.append(t(gx + fw / 2, fy + fh + 55, "raios em riscos curtos", 12))
    b.append(r(20, 632, 360, 70, fill=AREIA, stroke=AREIA, sw=1.2, rx=4))
    b.append(t(200, 656, "a tábua radial também empena e encolhe", 13, 600))
    b.append(t(200, 674, "menos na largura; a defumação com amônia", 13))
    b.append(t(200, 692, "escurece a madeira e realça o espelhado", 13))
    H = H_(724, title)
    return frame_cp(title, H, "".join(b), nota="sem escala")[0]


def eua_borboleta_chave(xc, yc, a, b_, cint, fill=NOGUEIRA):
    """Chave borboleta de cima: comprimento 2a (atravessa a fenda), asas 2b, cintura 2·cint; fibra no comprimento."""
    d = f"M{xc-b_} {yc-a} L{xc+b_} {yc-a} L{xc+cint} {yc} L{xc+b_} {yc+a} L{xc-b_} {yc+a} L{xc-cint} {yc} Z"
    g = [p(d, fill=fill, stroke=GRAFITE, sw=1.6)]
    for dx in (-0.6, -0.2, 0.2, 0.6):
        g.append(p(f"M{xc+dx*b_*0.9:.1f} {yc-a+4} Q{xc+dx*cint*1.2:.1f} {yc} {xc+dx*b_*0.9:.1f} {yc+a-4}", stroke=MADEIRA_CLARA, sw=1, extra=VEIO_EUA))
    return "".join(g)


def eua_borboleta():
    title = "A chave borboleta"
    b = [t(20, 100, "1 · Vista de cima", 16, 600, GRAFITE, "start")]
    x0, y0, x1, y1 = 30, 118, 370, 288
    b.append(r(x0, y0, x1 - x0, y1 - y0, fill=MADEIRA_CLARA, stroke=GRAFITE, sw=2, rx=1))
    for k in range(9):
        yy = y0 + 10 + k * 19
        b.append(p(f"M{x0+3} {yy} Q{x0+120} {yy+3} {x0+200} {yy} T{x1-3} {yy}", stroke=CARVALHO, sw=1.2))
    # a fenda, vinda da ponta direita, seguindo o veio
    pts = [(x1, 203), (340, 199), (318, 205), (292, 200), (262, 206), (232, 201), (204, 205), (176, 202), (152, 204)]
    sup = [(x, y - 3.2 * (1 - i / len(pts)) - 0.3) for i, (x, y) in enumerate(pts)]
    inf = [(x, y + 3.2 * (1 - i / len(pts)) + 0.3) for i, (x, y) in enumerate(pts)]
    b.append(p("M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in sup + inf[::-1]) + " Z", fill=GRAFITE, stroke=GRAFITE, sw=0.8))
    for xc in (300, 205):
        b.append(eua_borboleta_chave(xc, 203, 46, 26, 9))
    b.append(c(152, 204, 9, fill="none", stroke=TERRACOTA, sw=2))
    b.append(p("M146 211 L104 250", stroke=TERRACOTA, sw=1.3))
    b.append(t(42, 266, "ponta da fenda", 12, 600, TERRACOTA, "start"))
    b.append(seta(60, 140, 120, 140, color=NOGUEIRA, sw=2, head=6))
    b.append(t(60, 132, "veio da tábua", 11.5, 600, NOGUEIRA, "start"))
    b.append(t(200, 310, "a chave atravessa a fenda; a fibra dela", 12.5))
    b.append(t(200, 328, "corre no comprimento da própria chave", 12.5))
    b.append(t(200, 346, "a última chave fica perto da ponta da fenda", 12, 400, TERRACOTA))
    b.append(linha_div(366))
    b.append(t(20, 400, "2 · Em corte, atravessando a fenda", 16, 600, GRAFITE, "start"))
    sx0, sy0, sx1, sy1 = 40, 444, 360, 504
    b.append(r(sx0, sy0, sx1 - sx0, sy1 - sy0, fill=MADEIRA_CLARA, stroke=GRAFITE, sw=2, rx=1))
    b.append(p(f"M198 {sy0+26} L201 {sy1-4} L203 {sy0+26} Z", fill=GRAFITE, stroke=GRAFITE, sw=1))
    b.append(r(130, sy0, 140, 26, fill=NOGUEIRA, stroke=GRAFITE, sw=2, rx=0))
    for yy in (sy0 + 8, sy0 + 17):
        b.append(p(f"M134 {yy} L266 {yy}", stroke=MADEIRA_CLARA, sw=1, extra=VEIO_EUA))
    b.append(p(f"M258 {sy0+6} L274 {sy0-9}", stroke=AREIA, sw=1.2))
    b.append(t(380, sy0 - 13, "chave no rebaixo", 12.5, 600, GRAFITE, "end"))
    b.append(p(f"M206 {sy1-14} L300 {sy1+18}", stroke=AREIA, sw=1.2))
    b.append(t(302, sy1 + 32, "fenda", 12, 400, NOGUEIRA, "start", italic=True))
    b.append(p(f"M150 {sy0+44} L110 {sy1+18}", stroke=AREIA, sw=1.2))
    b.append(t(100, sy1 + 32, "fundo inteiro", 12, 400, NOGUEIRA, "end", italic=True))
    b.append(r(20, 562, 360, 88, fill=AREIA, stroke=AREIA, sw=1.2, rx=4))
    b.append(t(200, 586, "com a fibra de través, a chave quebra na cintura;", 12.5))
    b.append(t(200, 604, "grande demais, prende a tábua de través", 12.5))
    b.append(t(200, 622, "e pode abrir trincas nas pontas", 12.5))
    b.append(t(200, 640, "a chave segura a fenda; não a fecha à força", 12.5, 600))
    H = H_(672, title)
    return frame_cp(title, H, "".join(b), nota="sem escala")[0]


DIAGRAMAS_EUA = {
    "eua-cadeiras": eua_cadeiras,
    "eua-carvalho": eua_carvalho,
    "eua-borboleta": eua_borboleta,
}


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
DIAGRAMAS.update(DIAGRAMAS_L5)
DIAGRAMAS.update(DIAGRAMAS_L6)
DIAGRAMAS.update(DIAGRAMAS_FV)
DIAGRAMAS.update(DIAGRAMAS_TB)
DIAGRAMAS.update(DIAGRAMAS_L7)
DIAGRAMAS.update(DIAGRAMAS_L8)
DIAGRAMAS.update(DIAGRAMAS_MD)
DIAGRAMAS.update(DIAGRAMAS_MT)
DIAGRAMAS.update(DIAGRAMAS_EUA)
DIAGRAMAS.update(DIAGRAMAS_SB)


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
