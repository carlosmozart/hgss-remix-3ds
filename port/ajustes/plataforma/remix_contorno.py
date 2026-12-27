"""Remix: contorno preto e olho do Lugia no banner 3D do menu HOME (docs/MUDANCAS.md).

Uma casca preta, um pouco maior e virada do avesso, fica atras do corpo; o 3DS so desenha a frente dos triangulos,
entao dela aparece apenas a borda. Para caber, saem do corpo e da casca os triangulos que nenhum quadro do bater de asas
mostra (o banner cancela o giro do menu, e o Lugia fica sempre deste lado; ANGULOS da folga a isso). A casca usa o material do braco, cuja textura ja tem o preto da pupila: nao entra
material, textura nem parte nova. O corpo e a casca dividem o mesmo limite de triangulos do banner original, porque
um banner maior que isso ja travou o menu HOME (README.md do banner3d). So biblioteca padrao.
"""
import math

import decimate
import linalg

LARGURA = 0.24      # contorno em unidades do banner; 1 unidade ~ 10 pixels na tela de cima
CHEIA = 0.35        # inclinacao da normal, vista da tela, a partir da qual o contorno tem a largura toda
RECUO = 0.30        # a casca fica um pouco atras: em chapas finas (crista, cauda) ela cobriria o corpo
ANGULOS = (-20, -7, 7, 20)   # graus para os lados em que tudo que aparece e mantido (3D ligado e folga do giro)
PUPILA = (40.5, 14.5, 6.0, 9.0)   # centro e raios na textura de 64 pixels; o olho vai de x=26 a 57
ESTRELA = (28, 27)  # canto de cima a esquerda do logotipo; a fita comeca logo abaixo
CASCA = 900         # triangulos da casca antes de tirar os escondidos


def visiveis(corpo, casca, quadros, giro, escala):
    """Indices dos triangulos de cada lista que aparecem em algum quadro e angulo (z-buffer de 5 pontos por unidade)."""
    pontos = 5.0 * escala
    todos, n = [t for _, t in corpo] + [t for _, t in casca], len(corpo)
    achados = set()
    for m in quadros:
        base = [[linalg.apply(giro, linalg.point(m[v[0]], v[1])) for v in t] for t in todos]
        for ang in ANGULOS:
            co, se = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            tela = {}
            for i, t in enumerate(base):
                (ax, ay, az), (bx, by, bz), (cx, cy, cz) = [((co * x + se * z) * pontos, y * pontos, (co * z - se * x) * pontos) for x, y, z in t]
                ar = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
                if ar <= 1e-9:
                    continue                      # de costas
                for py in range(math.ceil(min(ay, by, cy)), math.floor(max(ay, by, cy)) + 1):
                    for px in range(math.ceil(min(ax, bx, cx)), math.floor(max(ax, bx, cx)) + 1):
                        u = ((bx - px) * (cy - py) - (cx - px) * (by - py)) / ar
                        w = ((cx - px) * (ay - py) - (ax - px) * (cy - py)) / ar
                        if u < 0 or w < 0 or u + w > 1:
                            continue
                        z = u * az + w * bz + (1 - u - w) * cz
                        if (px, py) not in tela or z > tela[px, py][0]:
                            tela[px, py] = (z, i)
            achados |= {i for _, i in tela.values()}
    return {i for i in achados if i < n}, {i - n for i in achados if i >= n}


def preto(rgba, w, h):
    """uv do centro de um bloco 3x3 todo preto."""
    p = lambda x, y: tuple(rgba[(y * w + x) * 4:(y * w + x) * 4 + 4])
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            if all(p(x + i, y + j) == (0, 0, 0, 255) for i in (-1, 0, 1) for j in (-1, 0, 1)):
                return ((x + 0.5) / w, (y + 0.5) / h)
    raise ValueError("contorno: a textura nao tem um bloco preto")


def olho(rgba, w, h):
    """Pupila maior: a original tem 2 pixels na textura e some na tela. So muda a area que o olho usa."""
    for y in range(0, 26):
        for x in range(24, 58):
            i = (y * w + x) * 4
            d = max(0.0, min(1.0, (math.hypot((x + 0.5 - PUPILA[0]) / PUPILA[2], (y + 0.5 - PUPILA[1]) / PUPILA[3]) - 1) * 4))
            rgba[i:i + 3] = bytes([round(255 * d)] * 3)


def sem_estrela(rgba, w):
    """Apaga do logotipo a estrela da esquerda, que passava na frente do rosto."""
    for y in range(ESTRELA[1]):
        for x in range(ESTRELA[0]):
            rgba[(y * w + x) * 4 + 3] = 0


def aplicar(tris, inst, frames, mats, keep, images, limite, escala, giro):
    """Triangulos do corpo + casca. `escala`: unidades do banner por unidade do modelo; `giro`: matriz da pose."""
    mat = next(i for i, m in enumerate(mats) if m["name"] in keep and m["name"].endswith("lug_arm"))
    w, h, rgba = images[mats[mat]["texture"]]
    rgba = bytearray(rgba)
    olho(rgba, w, h)
    images[mats[mat]["texture"]] = (w, h, rgba)
    uv = preto(rgba, w, h)
    # um material, um uv e uma normal so: sem costuras de textura, a reducao pode mexer na casca inteira
    lisa, _ = decimate.decimate([(mat, [(v[0], v[1], uv, v[3], [0.0, 0.0, 1.0]) for v in t]) for _, t in tris], CASCA)
    chave = lambda p: tuple(round(x, 3) for x in p)
    mundo = lambda v, m=inst: linalg.point(m[v[0]], v[1])
    dif = lambda a, b: [x - y for x, y in zip(a, b)]
    cruz = lambda a, b: [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
    tam = lambda a: math.sqrt(sum(x * x for x in a))
    normal, area, fora = {}, {}, {}
    for _, t in lisa:                             # normal de cada ponto = soma das faces, mesmo entre articulacoes
        p = [mundo(v) for v in t]
        c = cruz(dif(p[1], p[0]), dif(p[2], p[0]))
        meio = [sum(x) / 3 for x in zip(*p)]
        for x in p:
            k = chave(x)
            d = dif(x, meio)
            normal[k] = [a + b for a, b in zip(normal.get(k, [0.0] * 3), c)]
            area[k] = area.get(k, 0.0) + tam(c)
            fora[k] = [a + b * tam(c) / (tam(d) or 1.0) for a, b in zip(fora.get(k, [0.0] * 3), d)]
    frente = linalg.apply(linalg.transpose(giro), [0.0, 0.0, 1.0])
    atras = [-x * RECUO / escala for x in frente]
    casca = []
    for _, t in lisa:
        novo = []
        for v in t:
            m = mundo(v)
            k = chave(m)
            c = normal[k] if tam(normal[k]) > 0.3 * area[k] else fora[k]      # chapa fina: cresce para os lados
            # cresce so no plano da tela: na normal 3D, a borda reduzida saia fina no dorso e grossa embaixo
            total, prof = tam(c) or 1.0, sum(a * b for a, b in zip(c, frente))
            c = [a - prof * b for a, b in zip(c, frente)]
            d = max(tam(c), CHEIA * total)
            q = [x + (LARGURA / escala) * y / d + z for x, y, z in zip(m, c, atras)]
            novo.append((v[0], linalg.point(linalg.inverse(inst[v[0]]), q), uv, v[3], v[4]))
        casca.append((mat, [novo[0], novo[2], novo[1]]))
    vc, vk = visiveis(tris, casca, frames, giro, escala)
    casca = [t for i, t in enumerate(casca) if i in vk]
    visto = [t for i, t in enumerate(tris) if i in vc]
    corpo, n = decimate.decimate(visto, limite - len(casca))
    print(f"[BANNER] contorno: corpo com {n} triangulos ({len(visto)} visiveis de {len(tris)}), casca com {len(casca)} de {len(lisa)}")
    return corpo + casca
