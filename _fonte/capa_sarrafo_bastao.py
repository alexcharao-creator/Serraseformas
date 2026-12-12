# Capa do artigo "Do sarrafo ao bastão: arredondar à mão no berço em V", na identidade Carvalho e Papel
# (Manual de Identidade Visual e Editorial v1.0). É um DESENHO ILUSTRATIVO, NÃO FOTO.
#
# A cena conta o método pelos topos das peças, à direita: atrás, o sarrafo quadrado com as linhas do
# octógono riscadas a lápis; no meio, o gabarito em V com o batente na ponta e a peça já oitavada no sulco;
# na frente, o bastão pronto. Aparas de plaina sobre a bancada. Sem texto dentro da imagem.
# Peças de Ø 30 mm (a do artigo); o gabarito é ilustrativo, sem medidas a conferir.
#
# Projeção ortográfica (câmera à frente, um pouco à direita e acima); faces sombreadas por uma luz alta à
# esquerda. Enquadramento pensado para os recortes do site: o essencial fica entre y ≈ 290 e 780.
#
# Uso, na raiz do repositório:  python3 _fonte/capa_sarrafo_bastao.py
# Gera media/sarrafo-bastao-capa.webp (1600 × 1067, 3:2). Precisa de Playwright (Chromium ou o Chrome
# instalado) e Pillow.
import math, os, random, sys

W, H = 1600, 1067
K = 2.3                      # px por mm
R = random.Random(11)
ALFA, ELEV = math.radians(21), math.radians(31)
# base da câmera: x da tela, "para cima" da tela, e o vetor que aponta para a câmera (s = comprimento, u = fundo, v = altura)
RX = (math.cos(ALFA), math.sin(ALFA), 0.0)
UP = (-math.sin(ELEV) * math.sin(ALFA), math.sin(ELEV) * math.cos(ALFA), math.cos(ELEV))
VIS = (math.cos(ELEV) * math.sin(ALFA), -math.cos(ELEV) * math.cos(ALFA), math.sin(ELEV))
LUZ = (-0.45, -0.35, 0.82)
_n = math.sqrt(sum(x * x for x in LUZ)); LUZ = tuple(x / _n for x in LUZ)
OX, OY = 560, 640            # onde o ponto (0, 0, 0) da bancada cai na tela

NOGUEIRA = "#806044"; PAPEL = "#fcfbf7"; AREIA = "#e7d8bf"; GRAFITE = "#292923"


def f(v):
    return f"{v:.1f}"


def tela(s, u, v):
    x = (s * RX[0] + u * RX[1] + v * RX[2]) * K
    y = (s * UP[0] + u * UP[1] + v * UP[2]) * K
    return OX + x, OY - y


def caminho(pts, fechar=True):
    return "M" + " L".join(f"{f(x)} {f(y)}" for x, y in pts) + (" Z" if fechar else "")


def mistura(c1, c2, t):
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b))


def tom(base, n):
    """Lambert suave: n = normal (s, u, v)."""
    d = sum(a * b for a, b in zip(n, LUZ))
    k = 0.62 + 0.42 * max(-0.3, d)
    if k >= 1:
        return mistura(base, "#fff6e6", min(1, (k - 1) * 2.2))
    return mistura(base, "#2a1f12", min(1, (1 - k) * 0.95))


def poligono_regular(n, raio, rot=0.0, cu=0.0, cv=0.0):
    return [(cu + raio * math.cos(rot + 2 * math.pi * k / n), cv + raio * math.sin(rot + 2 * math.pi * k / n)) for k in range(n)]


def prisma(secao, s0, s1, base, topo_base, veios=True, aneis=None, riscos=None, tag=""):
    """Prisma de seção 'secao' [(u, v)] em sentido anti-horário (u para o fundo, v para cima), de s0 a s1.
    Desenha as faces laterais visíveis, do fundo para a frente, e o topo em s1."""
    out = []
    n = len(secao)
    faces = []
    for i in range(n):
        (u0, v0), (u1, v1) = secao[i], secao[(i + 1) % n]
        du, dv = u1 - u0, v1 - v0
        L = math.hypot(du, dv)
        nrm = (0.0, dv / L, -du / L)                   # normal para fora (seção anti-horária)
        vis = sum(a * b for a, b in zip(nrm, VIS))
        if vis <= 0.001:
            continue
        faces.append((vis, i, nrm, (u0, v0), (u1, v1)))
    faces.sort()
    for vis, i, nrm, (u0, v0), (u1, v1) in faces:
        quad = [tela(s0, u0, v0), tela(s1, u0, v0), tela(s1, u1, v1), tela(s0, u1, v1)]
        cor = tom(base, nrm)
        out.append(f'<path d="{caminho(quad)}" fill="{cor}" stroke="{cor}" stroke-width=".8" stroke-linejoin="round"/>')
        largura = math.hypot(u1 - u0, v1 - v0)
        if veios and largura > 4:
            m = max(1, int(largura / 5))
            for j in range(m):
                t = (j + R.uniform(0.25, 0.75)) / m
                uu, vv = u0 + (u1 - u0) * t, v0 + (v1 - v0) * t
                pts = []
                fase = R.uniform(0, 6)
                for k in range(41):
                    s = s0 + (s1 - s0) * k / 40
                    desl = 0.35 * math.sin(k * 0.33 + fase)
                    pts.append(tela(s, uu + desl * (u1 - u0) / largura, vv + desl * (v1 - v0) / largura))
                out.append(f'<path d="{caminho(pts, False)}" fill="none" stroke="{mistura(cor, "#5a4228", .45)}" '
                           f'stroke-width="{R.uniform(.7, 1.3):.2f}" opacity="{R.uniform(.25, .5):.2f}"/>')
    if riscos:
        for (ua, va), (ub, vb) in riscos:
            out.append(f'<path d="{caminho([tela(s0, ua, va), tela(s1, ub, vb)], False)}" stroke="{GRAFITE}" stroke-width="1.3" opacity=".55" fill="none"/>')
    # topo (em s1): visível porque a câmera está à direita
    topo = [tela(s1, u, v) for u, v in secao]
    cid = f"cl-topo-{tag}"
    out.append(f'<clipPath id="{cid}"><path d="{caminho(topo)}"/></clipPath>')
    out.append(f'<path d="{caminho(topo)}" fill="{topo_base}"/>')
    if aneis:
        cu, cv, r0, passo = aneis
        g = [f'<g clip-path="url(#{cid})">']
        rr = r0
        while rr < r0 + 80:
            pts = [tela(s1 + 0.2, cu + rr * math.cos(a), cv + rr * math.sin(a)) for a in [2 * math.pi * k / 120 for k in range(121)]]
            g.append(f'<path d="{caminho(pts, False)}" fill="none" stroke="{NOGUEIRA}" stroke-width="{R.uniform(.9, 1.6):.2f}" opacity="{R.uniform(.35, .6):.2f}"/>')
            rr += passo * R.uniform(0.8, 1.25)
        g.append("</g>")
        out += g
    # luz rasante no topo e aresta fina
    out.append(f'<path d="{caminho(topo)}" fill="#fff4dd" opacity=".10"/>')
    out.append(f'<path d="{caminho(topo)}" fill="none" stroke="{mistura(topo_base, "#3a2c1a", .5)}" stroke-width="1"/>')
    return "".join(out)


def sombra(s0, s1, ua, ub, alt, forca=.28, desfoque="b10"):
    """Sombra no plano da bancada, puxada para a direita e para o fundo (luz alta à esquerda, à frente)."""
    dx, du = alt * 0.55, alt * 0.42
    pts = [tela(s0, ua, 0), tela(s1, ua, 0), tela(s1 + dx, ub + du, 0), tela(s0 + dx, ub + du, 0)]
    return f'<path d="{caminho(pts)}" fill="#3a2a17" opacity="{forca}" filter="url(#{desfoque})"/>'


def apara(cx, cy, esc, rot, cor="#ead2a8"):
    """Apara de plaina enrolada: uma fita clara em espiral, vista de lado."""
    pts_ext, pts_int = [], []
    voltas = 1.7
    for k in range(91):
        t = k / 90
        a = rot + t * voltas * 2 * math.pi
        rr = esc * (1 - 0.55 * t)
        larg = esc * 0.42 * (1 - 0.3 * t)
        x, y = cx + rr * math.cos(a) * 1.25 + t * esc * 1.8, cy + rr * math.sin(a) * 0.62
        pts_ext.append((x, y - larg / 2)); pts_int.append((x, y + larg / 2))
    corpo = caminho(pts_ext + pts_int[::-1])
    return (f'<path d="{corpo}" fill="{cor}" stroke="#b38f5f" stroke-width="1.1" stroke-linejoin="round"/>'
            f'<path d="{caminho(pts_ext, False)}" fill="none" stroke="#fff6e4" stroke-width="1.2" opacity=".55"/>')


def fundo():
    s = [f'<rect width="{W}" height="{H}" fill="url(#g-parede)"/>',
         '<ellipse cx="300" cy="200" rx="700" ry="380" fill="#fbf8f2" opacity=".7" filter="url(#b60)"/>',
         # prateleira e ferramentas fora de foco
         '<g filter="url(#b9)" opacity=".7">',
         '<rect x="980" y="150" width="680" height="14" fill="#cbbca3"/>',
         '<path d="M1080 150 L1086 118 Q1094 106 1116 106 L1250 106 Q1266 106 1268 120 L1272 150 Z" fill="#aaa08f"/>',
         '<rect x="1330" y="96" width="40" height="54" rx="5" fill="#d9ccb6"/>',
         '<rect x="1390" y="114" width="70" height="36" rx="4" fill="#c4b193"/>',
         '</g>']
    return "".join(s)


Y_BORDA = None


def bancada():
    s = [f'<rect width="{W}" height="{H}" fill="url(#g-bancada)"/>']
    g = ['<g>']
    u = 900
    while u > -900:
        fase = R.uniform(0, 6)
        pts = [tela(-1400 + k * 70, u + 2 * math.sin(k * 0.4 + fase), 0) for k in range(41)]
        g.append(f'<path d="{caminho(pts, False)}" fill="none" stroke="#9c7d52" stroke-width="{R.uniform(.6, 1.8):.2f}" opacity="{R.uniform(.10, .26):.2f}"/>')
        u -= R.uniform(8, 24)
    g.append("</g>")
    s += g
    s.append(f'<rect width="{W}" height="{H}" fill="url(#g-luz)"/>')
    return "".join(s)


MADEIRA = "#e8d3ad"; MADEIRA_TOPO = "#cfab78"
GABARITO = "#b98f5f"; GABARITO_TOPO = "#a37b4e"


def cena():
    out = []
    # 1 · sarrafo quadrado, ao fundo, com as linhas do octógono riscadas na face de cima
    uq, sq0, sq1 = 270, -900, 170
    quad = [(uq - 15, 0), (uq + 15, 0), (uq + 15, 30), (uq - 15, 30)]
    corte = 15 - 15 * math.tan(math.pi / 8)                        # 8,8 mm da aresta
    riscos = [((uq - 15 + corte, 30), (uq - 15 + corte, 30)), ((uq + 15 - corte, 30), (uq + 15 - corte, 30))]
    out.append(sombra(sq0, sq1, uq - 15, uq + 15, 30))
    out.append(prisma(quad, sq0, sq1, MADEIRA, MADEIRA_TOPO, aneis=(uq - 42, -26, 6, 4.2), riscos=riscos, tag="q"))
    # linhas do octógono também no topo, a lápis
    ap = 15 * math.tan(math.pi / 8)
    octo = [(uq + 15 * math.cos(math.pi / 8 + k * math.pi / 4) / math.cos(math.pi / 8), 15 + 15 * math.sin(math.pi / 8 + k * math.pi / 4) / math.cos(math.pi / 8)) for k in range(8)]
    out.append(f'<path d="{caminho([tela(sq1 + .3, u, v) for u, v in octo])}" fill="none" stroke="{GRAFITE}" stroke-width="1.2" opacity=".55"/>')
    out.append(f'<path d="{caminho([tela(sq1 + .3, uq - 15, 0), tela(sq1 + .3, uq + 15, 30)], False)}" stroke="{GRAFITE}" stroke-width=".9" opacity=".35"/>')
    out.append(f'<path d="{caminho([tela(sq1 + .3, uq + 15, 0), tela(sq1 + .3, uq - 15, 30)], False)}" stroke="{GRAFITE}" stroke-width=".9" opacity=".35"/>')

    # 2 · gabarito em V (tábua de 100 × 44 mm com sulco de 90°) e batente na ponta esquerda
    ug, gs0, gs1 = 115, -230, 300
    gl, ga, vab = 50, 44, 24                                       # meia largura, altura, meia abertura do V
    secao_gab = [(ug - gl, 0), (ug + gl, 0), (ug + gl, ga), (ug + vab, ga), (ug, ga - vab), (ug - vab, ga), (ug - gl, ga)]
    out.append(sombra(gs0, gs1, ug - gl, ug + gl, ga, forca=.3))
    out.append(prisma(secao_gab, gs0, gs1, GABARITO, GABARITO_TOPO, aneis=(ug + 70, -60, 20, 7), tag="g"))
    # 3 · peça oitavada no V (apoiada em duas faces; Ø 30 mm entre faces), encostada no batente
    rc = 15 / math.cos(math.pi / 8)
    cv = ga - vab + 15 * math.sqrt(2)
    octo = poligono_regular(8, rc, math.pi / 8, ug, cv)
    os0, os1 = -196, 170
    out.append(prisma(octo, os0, os1, MADEIRA, MADEIRA_TOPO, aneis=(ug + 18, cv - 40, 8, 4.4), tag="o"))
    # batente: bloco parafusado no topo da ponta, mais alto que o gabarito (desenhado depois, por cima)
    bat = [(ug - gl, ga), (ug + gl, ga), (ug + gl, ga + 36), (ug - gl, ga + 36)]
    out.append(prisma(bat, gs0, gs0 + 34, GABARITO, GABARITO_TOPO, veios=False, tag="b"))
    for du in (-28, 28):
        cx, cy = tela(gs0 + 17, ug + du, ga + 36)
        out.append(f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="5.5" ry="3.2" fill="#b6b9b4" stroke="#6e726d" stroke-width="1"/>'
                   f'<path d="M{f(cx - 3.5)} {f(cy)} L{f(cx + 3.5)} {f(cy)}" stroke="#6e726d" stroke-width="1"/>')

    # 4 · aparas entre o gabarito e o bastão
    for cx, cy, e, rt in ((1010, 728, 24, 0.4), (1105, 752, 20, 2.2), (955, 778, 17, 1.3), (1195, 716, 15, 3.6), (1070, 800, 13, 5.0)):
        sx, sy = cx + 10, cy + 14
        out.append(f'<ellipse cx="{sx}" cy="{sy}" rx="{e * 1.8:.0f}" ry="{e * .35:.0f}" fill="#3a2a17" opacity=".16" filter="url(#b6)"/>')
        out.append(apara(cx, cy, e, rt))

    # 5 · bastão pronto, na frente
    ub, bs0, bs1 = -75, -900, 150
    circ = poligono_regular(72, 15, 0, ub, 15)
    out.append(sombra(bs0, bs1, ub - 15, ub + 15, 30, forca=.32))
    out.append(prisma(circ, bs0, bs1, MADEIRA, MADEIRA_TOPO, veios=False, aneis=(ub - 30, -24, 6, 4.0), tag="r"))
    # fibras do bastão: linhas longas, fora da sombra
    for k in range(7):
        a = math.radians(75 + k * 17 + R.uniform(-4, 4))
        pts = [tela(bs0 + (bs1 - bs0) * j / 40, ub + 15.05 * math.cos(a), 15 + 15.05 * math.sin(a) + 0.25 * math.sin(j * 0.4 + k)) for j in range(41)]
        out.append(f'<path d="{caminho(pts, False)}" fill="none" stroke="#7a5e3c" stroke-width="{R.uniform(.7, 1.2):.2f}" opacity="{R.uniform(.18, .32):.2f}"/>')
    return "".join(out)


def defs():
    blur = "".join(f'<filter id="b{n}" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="{n / 2 if n < 4 else n}"/></filter>'
                   for n in (2, 3, 6, 9, 10, 14, 60))
    return ("<defs>" + blur +
            f'<linearGradient id="g-bancada" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{W}" y2="{H}"><stop offset="0" stop-color="#dcc6a2"/><stop offset=".55" stop-color="#cfb084"/><stop offset="1" stop-color="#bf9d6e"/></linearGradient>'
            '<radialGradient id="g-luz" cx=".22" cy=".18" r=".95"><stop offset="0" stop-color="#fffaf0" stop-opacity=".42"/><stop offset=".55" stop-color="#fffaf0" stop-opacity=".06"/><stop offset="1" stop-color="#3a2c1a" stop-opacity=".18"/></radialGradient>'
            "</defs>")


def svg():
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">' + defs() +
            bancada() + cena() + "</svg>")


if __name__ == "__main__":
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    destino = os.path.join(raiz, "media", "sarrafo-bastao-capa.webp")
    if len(sys.argv) > 1:
        destino = sys.argv[1]
    import asyncio, io
    from PIL import Image
    from playwright.async_api import async_playwright

    async def render():
        async with async_playwright() as p:
            try:
                b = await p.chromium.launch()
            except Exception:
                b = await p.chromium.launch(executable_path="/usr/bin/google-chrome")
            pg = await b.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
            await pg.set_content(f'<html><body style="margin:0;background:#fff">{svg()}</body></html>')
            png = await pg.screenshot(clip={"x": 0, "y": 0, "width": W, "height": H})
            await b.close()
            return png
    png = asyncio.run(render())
    im = Image.open(io.BytesIO(png)).convert("RGB")
    if destino.endswith(".png"):
        im.save(destino)
    else:
        im.save(destino, "WEBP", quality=86, method=6)
    print(destino, os.path.getsize(destino), "bytes")
