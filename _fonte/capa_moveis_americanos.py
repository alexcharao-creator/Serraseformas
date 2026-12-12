# Capa do artigo "O móvel americano: dos Shakers a Nakashima", na identidade Carvalho e Papel
# (Manual de Identidade Visual e Editorial v1.0). Desenhada por código em 12/12/2026.
#
# É UMA ILUSTRAÇÃO, NÃO FOTO: não reproduz nenhuma peça de acervo. A legenda da capa diz isso
# (ORIGEM_CAPA, em gerar.py).
# A cena junta as duas pontas do artigo: na parede, uma cadeira de travessas à maneira dos Shakers,
# pendurada pelo encosto no cabideiro de pinos (os Shakers penduravam as cadeiras para varrer o chão);
# no chão, um banco de prancha com borda viva e duas chaves borboleta atravessando a fenda, à maneira
# de Nakashima. Linguagem contemplativa: luz natural lateral, da esquerda, fundo claro e calmo.
# Sem texto dentro da imagem (ela vira miniatura na página inicial, na seção e no "Leia também").
# Enquadramento pensado para os recortes do site: a imagem inteira (3:2), a abertura do artigo no
# computador (~1,9:1, presa a 45% da altura) e o cartão de "Novos no acervo" (~3,2:1, centrado: y de
# ~282 a ~785), onde o meio da cadeira e o tampo do banco precisam caber.
#
# Uso, na raiz do repositório:  python3 _fonte/capa_moveis_americanos.py
# Gera media/moveis-americanos-capa.webp (1600 × 1067, 3:2). Precisa de Playwright (com Chromium ou
# Chrome) e Pillow.
import math, os, random

W, H = 1600, 1067
R = random.Random(11)

# madeiras ao natural (a capa é imagem, não diagrama), sem saturação alaranjada
BORDO = "#b8946a"; BORDO_CLARO = "#d6b88f"; BORDO_ESC = "#8c6d48"          # cadeira (bordo com óleo)
FITA_A = "#6f7f8a"; FITA_B = "#e4dac6"                                     # fita de lã do assento
NOG = "#664a37"; NOG_CLARA = "#86684f"; NOG_ESC = "#3f2c20"; ALBURNO = "#cdb48f"  # nogueira-preta e alburno
CHAVE = "#d9c19a"; CHAVE_VEIO = "#b79a6e"                                  # chaves borboleta
PAREDE = "#f3eee3"; PISO = "#dacdb6"; RODAPE = "#e6dccb"
TRILHO = "#a98a63"; TRILHO_ESC = "#7f6446"
GRAFITE = "#292923"


def f(v):
    return f"{v:.1f}"


def caminho(pts, fechar=True):
    return "M" + " L".join(f"{f(x)} {f(y)}" for x, y in pts) + (" Z" if fechar else "")


# ---------------- fundo ----------------
Y_PISO = 800


def fundo():
    g = [f'<rect width="{W}" height="{H}" fill="{PAREDE}"/>']
    # luz da janela, à esquerda, caindo em diagonal na parede
    g.append(f'<path d="M-40 -20 L520 -20 L1080 {Y_PISO} L360 {Y_PISO} Z" fill="#fffdf8" opacity=".55" filter="url(#borra40)"/>')
    g.append(f'<rect x="{W-520}" y="0" width="520" height="{Y_PISO}" fill="url(#sombraDir)"/>')
    # piso de tábuas largas
    g.append(f'<rect x="0" y="{Y_PISO}" width="{W}" height="{H-Y_PISO}" fill="url(#piso)"/>')
    y, passo = Y_PISO + 22, 24
    while y < H:
        g.append(f'<path d="M0 {f(y)} L{W} {f(y)}" stroke="#bfae92" stroke-width="1.2" opacity=".35"/>')
        passo *= 1.32; y += passo
    # rodapé
    g.append(f'<rect x="0" y="{Y_PISO-30}" width="{W}" height="30" fill="{RODAPE}"/>')
    g.append(f'<path d="M0 {Y_PISO-30} L{W} {Y_PISO-30}" stroke="#cdbfa6" stroke-width="1.5"/>')
    g.append(f'<path d="M0 {Y_PISO} L{W} {Y_PISO}" stroke="#b9a988" stroke-width="1.5"/>')
    return "".join(g)


# ---------------- cabideiro de pinos ----------------
Y_TRILHO = 168; A_TRILHO = 34
PINOS = [140, 330, 520, 710, 900, 1090, 1280, 1470]
CX_CAD = 520


def trilho():
    g = [f'<rect x="0" y="{Y_TRILHO+6}" width="{W}" height="{A_TRILHO}" fill="#000" opacity=".10" filter="url(#borra6)"/>',
         f'<rect x="0" y="{Y_TRILHO}" width="{W}" height="{A_TRILHO}" fill="url(#trilho)"/>',
         f'<path d="M0 {Y_TRILHO+3} L{W} {Y_TRILHO+3}" stroke="#c9ab82" stroke-width="2" opacity=".7"/>',
         f'<path d="M0 {Y_TRILHO+A_TRILHO} L{W} {Y_TRILHO+A_TRILHO}" stroke="{TRILHO_ESC}" stroke-width="2"/>']
    for x in PINOS:
        cy = Y_TRILHO + A_TRILHO / 2
        g.append(f'<ellipse cx="{x+5}" cy="{cy+8}" rx="15" ry="10" fill="#000" opacity=".16" filter="url(#borra4)"/>')
        g.append(f'<ellipse cx="{x}" cy="{cy}" rx="13" ry="13" fill="url(#pino)" stroke="{TRILHO_ESC}" stroke-width="1.5"/>')
        g.append(f'<ellipse cx="{x-4}" cy="{cy-4}" rx="4" ry="3.5" fill="#e6cfa8" opacity=".8"/>')
    return "".join(g)


# ---------------- cadeira de travessas (vista de frente), pendurada pela travessa de cima ----------------
S = 0.5                       # px por mm
Y_TOPO = Y_TRILHO + A_TRILHO / 2 + 11 - 52   # a travessa de cima apoia logo abaixo do pino; o pomo sobe acima dela
X_TRAS = 95                   # metade da distância entre os montantes de trás (380 mm)
X_FRENTE = 118                # metade da distância entre os pés da frente (470 mm)
Y_PES = Y_TOPO + 1040 * S
Y_ASSENTO = Y_TOPO + (1040 - 430) * S


def montante(x, y0, y1, w0, w1, pomo=False):
    """Peça torneada vertical, com luz da esquerda (degradê 'torneado')."""
    pts = [(x - w0 / 2, y0), (x + w0 / 2, y0), (x + w1 / 2, y1), (x - w1 / 2, y1)]
    g = [f'<path d="{caminho(pts)}" fill="url(#torneado)" stroke="{BORDO_ESC}" stroke-width="1.2"/>']
    if pomo:  # pomo em forma de bolota, com pescoço
        g.append(f'<path d="M{f(x-5)} {f(y0+1)} L{f(x+5)} {f(y0+1)} L{f(x+4)} {f(y0-6)} L{f(x-4)} {f(y0-6)} Z" fill="url(#torneado)" stroke="{BORDO_ESC}" stroke-width="1"/>')
        g.append(f'<path d="M{f(x-10)} {f(y0-8)} Q{f(x-11)} {f(y0-26)} {f(x)} {f(y0-33)} Q{f(x+11)} {f(y0-26)} {f(x+10)} {f(y0-8)} Z" fill="url(#torneado)" stroke="{BORDO_ESC}" stroke-width="1.2"/>')
        g.append(f'<rect x="{f(x-11)}" y="{f(y0-10)}" width="22" height="5" rx="2" fill="{BORDO_ESC}" opacity=".85"/>')
    # anéis de torno discretos
    for yy in (y0 + 0.30 * (y1 - y0), y0 + 0.62 * (y1 - y0)):
        g.append(f'<path d="M{f(x-w0/2+1)} {f(yy)} L{f(x+w0/2-1)} {f(yy)}" stroke="{BORDO_ESC}" stroke-width="1" opacity=".45"/>')
    return "".join(g)


def travessa_encosto(y, alt):
    """Travessa do encosto, de borda de cima arqueada (graduadas: a maior em cima)."""
    x0, x1 = CX_CAD - X_TRAS, CX_CAD + X_TRAS
    d = (f"M{x0} {f(y+5)} Q{CX_CAD} {f(y-6)} {x1} {f(y+5)} L{x1} {f(y+alt)} "
         f"Q{CX_CAD} {f(y+alt-5)} {x0} {f(y+alt)} Z")
    return (f'<path d="{d}" fill="url(#travessa)" stroke="{BORDO_ESC}" stroke-width="1.2"/>'
            f'<path d="M{x0+8} {f(y+6)} Q{CX_CAD} {f(y-3)} {x1-8} {f(y+6)}" stroke="#e8d3b0" stroke-width="1.6" fill="none" opacity=".7"/>')


def degrau(y, meia):
    return (f'<rect x="{f(CX_CAD-meia)}" y="{f(y-4.5)}" width="{f(2*meia)}" height="9" rx="4.5" fill="url(#travessa)" stroke="{BORDO_ESC}" stroke-width="1"/>')


def assento():
    """Frente do assento: a fita de lã tecida em xadrez sobre a travessa da frente."""
    x0, x1 = CX_CAD - X_FRENTE, CX_CAD + X_FRENTE
    y0, alt = Y_ASSENTO - 10, 24
    g = [f'<path d="M{x0+4} {f(y0-14)} L{x1-4} {f(y0-14)} L{x1} {f(y0)} L{x0} {f(y0)} Z" fill="{FITA_B}" stroke="{BORDO_ESC}" stroke-width="1" opacity=".95"/>']
    # o tampo de fita, visto quase de lado: faixas alternadas
    n = 18
    for i in range(n):
        xa = x0 + 4 + (x1 - x0 - 8) * i / n
        xb = x0 + 4 + (x1 - x0 - 8) * (i + 1) / n
        if i % 2 == 0:
            g.append(f'<path d="M{f(xa)} {f(y0-14)} L{f(xb)} {f(y0-14)} L{f(xb+ (xb-CX_CAD)*0.03)} {f(y0)} L{f(xa+(xa-CX_CAD)*0.03)} {f(y0)} Z" fill="{FITA_A}" opacity=".85"/>')
    # a borda da frente, com a trama em xadrez
    g.append(f'<rect x="{x0}" y="{f(y0)}" width="{x1-x0}" height="{alt}" fill="{FITA_B}" stroke="{BORDO_ESC}" stroke-width="1.2"/>')
    cols, rows = 22, 3
    for i in range(cols):
        for j in range(rows):
            if (i + j) % 2 == 0:
                xa = x0 + (x1 - x0) * i / cols
                g.append(f'<rect x="{f(xa)}" y="{f(y0 + alt*j/rows)}" width="{f((x1-x0)/cols)}" height="{f(alt/rows)}" fill="{FITA_A}"/>')
    g.append(f'<rect x="{x0}" y="{f(y0)}" width="{x1-x0}" height="{alt}" fill="url(#luzAssento)"/>')
    return "".join(g)


def cadeira():
    g = []
    # montantes de trás (inteiros, do pomo ao pé)
    for s_ in (-1, 1):
        g.append(montante(CX_CAD + s_ * X_TRAS, Y_TOPO, Y_PES, 15, 17, pomo=True))
    # três travessas graduadas: 32, 28 e 24 mm de altura relativa
    for y, alt in ((Y_TOPO + 44, 34), (Y_TOPO + 118, 30), (Y_TOPO + 190, 26)):
        g.append(travessa_encosto(y, alt))
    # degrau de trás, entre os pés de trás
    g.append(degrau(Y_ASSENTO + 128, X_TRAS))
    # repinta os montantes de trás sobre as travessas (as travessas entram neles)
    for s_ in (-1, 1):
        g.append(montante(CX_CAD + s_ * X_TRAS, Y_TOPO, Y_PES, 15, 17, pomo=True))
    g.append(assento())
    # pés da frente, com o topo arredondado acima do assento
    for s_ in (-1, 1):
        x = CX_CAD + s_ * X_FRENTE
        g.append(montante(x, Y_ASSENTO - 22, Y_PES + 4, 17, 13))
        g.append(f'<ellipse cx="{f(x)}" cy="{f(Y_ASSENTO-22)}" rx="8.5" ry="5" fill="{BORDO_CLARO}" stroke="{BORDO_ESC}" stroke-width="1"/>')
    # dois degraus na frente
    for y in (Y_ASSENTO + 92, Y_ASSENTO + 160):
        g.append(degrau(y, X_FRENTE))
    return "".join(g)


def sombra_cadeira():
    """A mesma cadeira, chapada e borrada, projetada na parede para a direita e para baixo."""
    return f'<g transform="translate(30 20)" filter="url(#sombra)" opacity=".17">{cadeira()}</g>'


# ---------------- banco de prancha com borda viva ----------------
X0B, X1B = 720, 1490          # pontas do tampo
Y_FUNDO_B = 688               # borda de trás (serrada, reta)
Y_FRENTE_B = 748              # borda da frente (viva), ondulada
ESP = 44                      # espessura vista


def borda_viva(n=60):
    pts = []
    for i in range(n + 1):
        u = i / n
        x = X0B + (X1B - X0B) * u
        y = (Y_FRENTE_B + 9 * math.sin(u * 7.1 + 0.6) + 5 * math.sin(u * 17.3 + 1.2) + 3 * math.sin(u * 31 + 2)
             - 10 * (u - 0.5) ** 2 * 4 * 0.6)
        pts.append((x, y))
    return pts


def banco():
    g = []
    bv = borda_viva()
    tras_e, tras_d = (X0B + 30, Y_FUNDO_B), (X1B - 34, Y_FUNDO_B - 4)
    # sombra no piso
    g.append(f'<ellipse cx="1110" cy="912" rx="440" ry="24" fill="#3a2a1c" opacity=".28" filter="url(#borra12)"/>')
    # pernas de prancha e travessa, à sombra do tampo
    for xp in (840, 1360):
        g.append(f'<ellipse cx="{xp+8}" cy="906" rx="62" ry="8" fill="#2a1d14" opacity=".35" filter="url(#borra4)"/>')
    g.append(f'<path d="M870 812 L1340 812 L1340 838 L870 838 Z" fill="{NOG_ESC}"/>')
    for xp in (840, 1360):
        g.append(f'<path d="M{xp-34} {Y_FRENTE_B+ESP-6} L{xp+34} {Y_FRENTE_B+ESP-6} L{xp+44} 906 L{xp-44} 906 Z" fill="url(#perna)" stroke="{NOG_ESC}" stroke-width="1.2"/>')
        g.append(f'<path d="M{xp+34} {Y_FRENTE_B+ESP-6} L{xp+46} {Y_FRENTE_B+ESP-14} L{xp+56} 898 L{xp+44} 906 Z" fill="{NOG_ESC}"/>')
    # espessura da frente (segue a borda viva), um pouco mais escura e com o alburno claro no alto
    frente = bv + [(x, y + ESP - (x - X0B) * 0.004) for x, y in reversed(bv)]
    g.append(f'<path d="{caminho(frente)}" fill="url(#espessura)" stroke="{NOG_ESC}" stroke-width="1.3"/>')
    # ponta esquerda (topo serrado)
    g.append(f'<path d="M{X0B} {f(bv[0][1])} L{tras_e[0]} {tras_e[1]} L{tras_e[0]} {tras_e[1]+ESP-8} L{X0B} {f(bv[0][1]+ESP)} Z" fill="#7d5d43" stroke="{NOG_ESC}" stroke-width="1.2"/>')
    # tampo
    tampo = [tras_e, tras_d] + [(X1B, bv[-1][1] - 2)] + list(reversed(bv))
    g.append(f'<path d="{caminho(tampo)}" fill="url(#tampo)" stroke="{NOG_ESC}" stroke-width="1.3"/>')
    # veios, alburno e fenda ficam recortados pelo contorno do tampo
    g.append(f'<clipPath id="clipTampo"><path d="{caminho(tampo)}"/></clipPath><g clip-path="url(#clipTampo)">')
    # veios ao longo da prancha
    for k in range(11):
        v = (k + 0.6) / 11.5
        pts = []
        for i in range(41):
            u = i / 40
            x = tras_e[0] + (X1B - 8 - tras_e[0]) * u
            yb = Y_FUNDO_B + 2 + (bv[min(60, int(u * 60))][1] - Y_FUNDO_B - 14) * v
            pts.append((x, yb + 2.2 * math.sin(u * 9 + k) + 1.4 * math.sin(u * 23 + 2 * k)))
        cor = NOG_CLARA if k % 3 else NOG_ESC
        g.append(f'<path d="{caminho(pts, False)}" fill="none" stroke="{cor}" stroke-width="{1.6 if k % 3 else 1.1}" opacity=".55"/>')
    # alburno claro ao longo da borda viva, de largura variável
    alb = [(x, y - 4 - 6 * (0.5 + 0.5 * math.sin(x / 41.0))) for x, y in bv]
    g.append(f'<path d="{caminho(bv + list(reversed(alb)))}" fill="{ALBURNO}" opacity=".9"/>')
    g.append(f'<path d="{caminho(bv, False)}" fill="none" stroke="#5a4231" stroke-width="2.2"/>')
    # a fenda, vinda da ponta direita, seguindo o veio
    fenda = []
    for i in range(31):
        u = i / 30
        x = X1B - 2 - 330 * u
        fenda.append((x, 720 - 6 * u + 2.5 * math.sin(u * 13) + 1.2 * math.sin(u * 37)))
    larg = [2.8 * (1 - u) + 0.4 for u in [i / 30 for i in range(31)]]
    sup = [(x, y - w / 2) for (x, y), w in zip(fenda, larg)]
    inf = [(x, y + w / 2) for (x, y), w in zip(fenda, larg)]
    g.append(f'<path d="{caminho(sup + list(reversed(inf)))}" fill="#20150e"/>')
    g.append("</g>")
    # duas chaves borboleta atravessando a fenda (fibra da chave no comprimento dela)
    for xc in (1385, 1250):
        yc = [y for x, y in fenda if abs(x - xc) < 7][0]
        a, b, cint = 22, 19, 7      # meia-altura (vista em perspectiva), meia-largura das asas, meia-cintura
        d = (f"M{xc-b} {f(yc-a)} L{xc+b} {f(yc-a)} L{xc+cint} {f(yc)} L{xc+b} {f(yc+a)} "
             f"L{xc-b} {f(yc+a)} L{xc-cint} {f(yc)} Z")
        g.append(f'<path d="{d}" fill="{CHAVE}" stroke="#4a3526" stroke-width="1.4"/>')
        for dx in (-9, -3, 3, 9):
            g.append(f'<path d="M{xc+dx} {f(yc-a+3)} Q{xc+dx+1.5} {f(yc)} {xc+dx} {f(yc+a-3)}" stroke="{CHAVE_VEIO}" stroke-width="1" fill="none" opacity=".8"/>')
    # brilho da luz da esquerda no tampo
    g.append(f'<path d="{caminho(tampo)}" fill="url(#brilhoTampo)"/>')
    return "".join(g)


def defs():
    return f"""<defs>
<filter id="borra4" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="4"/></filter>
<filter id="borra6" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="6"/></filter>
<filter id="sombra" x="-20%" y="-20%" width="140%" height="140%"><feColorMatrix type="matrix" values="0 0 0 0 .16  0 0 0 0 .13  0 0 0 0 .09  0 0 0 1 0"/><feGaussianBlur stdDeviation="8"/></filter>
<filter id="borra12" x="-30%" y="-200%" width="160%" height="500%"><feGaussianBlur stdDeviation="12"/></filter>
<filter id="borra40" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="40"/></filter>
<linearGradient id="sombraDir" x1="0" x2="1"><stop offset="0" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#3b2e1f" stop-opacity=".10"/></linearGradient>
<linearGradient id="piso" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d3c5ab"/><stop offset="1" stop-color="{PISO}"/></linearGradient>
<linearGradient id="trilho" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#c2a37a"/><stop offset=".55" stop-color="{TRILHO}"/><stop offset="1" stop-color="{TRILHO_ESC}"/></linearGradient>
<radialGradient id="pino" cx=".35" cy=".35" r=".8"><stop offset="0" stop-color="#d7ba8f"/><stop offset="1" stop-color="{TRILHO_ESC}"/></radialGradient>
<linearGradient id="torneado" x1="0" x2="1"><stop offset="0" stop-color="{BORDO_CLARO}"/><stop offset=".45" stop-color="{BORDO}"/><stop offset="1" stop-color="{BORDO_ESC}"/></linearGradient>
<linearGradient id="travessa" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BORDO_CLARO}"/><stop offset="1" stop-color="{BORDO}"/></linearGradient>
<linearGradient id="luzAssento" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity=".18"/><stop offset="1" stop-color="#000" stop-opacity=".12"/></linearGradient>
<linearGradient id="tampo" x1="0" y1="0" x2="1" y2=".3"><stop offset="0" stop-color="{NOG_CLARA}"/><stop offset=".5" stop-color="{NOG}"/><stop offset="1" stop-color="#57402f"/></linearGradient>
<linearGradient id="brilhoTampo" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity=".16"/><stop offset=".45" stop-color="#fff" stop-opacity=".04"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<linearGradient id="espessura" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6e5039"/><stop offset="1" stop-color="{NOG_ESC}"/></linearGradient>
<linearGradient id="perna" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3a281c"/><stop offset=".35" stop-color="#5a3f2c"/><stop offset="1" stop-color="#6a4b35"/></linearGradient>
</defs>"""


def svg():
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            + defs() + fundo() + trilho() + sombra_cadeira() + cadeira() + banco() + "</svg>")


if __name__ == "__main__":
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    destino = os.path.join(raiz, "media", "moveis-americanos-capa.webp")
    html = f'<!doctype html><html><body style="margin:0;background:#fff">{svg()}</body></html>'

    import asyncio, io, shutil
    from PIL import Image
    from playwright.async_api import async_playwright

    async def foto():
        async with async_playwright() as p:
            exe = next((c for c in ("/usr/bin/google-chrome", shutil.which("chromium") or "") if c and os.path.exists(c)), None)
            nav = await (p.chromium.launch(executable_path=exe) if exe else p.chromium.launch())
            pg = await nav.new_page(viewport={"width": W, "height": H})
            await pg.set_content(html)
            png = await pg.screenshot(clip={"x": 0, "y": 0, "width": W, "height": H})
            await nav.close()
            return png

    png = asyncio.run(foto())
    Image.open(io.BytesIO(png)).convert("RGB").save(destino, "WEBP", quality=86, method=6)
    print("ok:", destino)
