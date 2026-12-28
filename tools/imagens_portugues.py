#!/usr/bin/env python3
"""Refaz em português as palavras desenhadas nas imagens do jogo (fora a Pokédex), a partir da ROM do usuário.

    python tools/imagens_portugues.py JOGO.nds --saida imagens_pt.bin

O arquivo gerado contém gráficos da ROM: é só para uso próprio, não distribuir. O jogo o lê do cartão no lugar dos
arquivos da ROM (port/ajustes/plataforma/remix_textos.h). As letras são as deste arquivo; as cores, as da ROM.
As peças da barra de PS ficam no código do jogo e são trocadas por port/ajustes/9598_remix_barra_ps.py.
"""
import argparse
import struct
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import localize_portuguese as base  # noqa: E402
from graficos_portugues import Tela, comprimir, expandir, refazer  # noqa: E402
from imagens_nucleo import Blocos, Quadro, celula, faixa  # noqa: E402

# Letras em 5 linhas; cada linha e coluna é repetida conforme o tamanho pedido.
LETRAS = {
    'A': '### #.# ### #.# #.#', 'B': '### #.# ##. #.# ###', 'C': '### #.. #.. #.. ###', 'D': '##. #.# #.# #.# ##.',
    'E': '### #.. ##. #.. ###', 'F': '### #.. ##. #.. #..', 'G': '### #.. #.# #.# ###', 'H': '#.# #.# ### #.# #.#',
    'I': '# # # # #', 'J': '..# ..# ..# #.# ###', 'L': '#.. #.. #.. #.. ###', 'M': '#...# ##.## #.#.# #...# #...#', 'N': '#..# ##.# #.## #..# #..#',
    'O': '### #.# #.# #.# ###', 'P': '### #.# ### #.. #..', 'Q': '### #.# #.# ### ..#', 'R': '### #.# ##. #.# #.#',
    'S': '### #.. ### ..# ###', 'T': '### .#. .#. .#. .#.', 'U': '#.# #.# #.# #.# ###', 'V': '#.# #.# #.# #.# .#.',
    'X': '#.# #.# .#. #.# #.#', 'Z': '### ..# .#. #.. ###', '!': '# # # . #', '?': '### ..# .## ... .#.', ':': '. # . # .', '.': '. . . . #', ' ': '. . . . .',
}
SEM_ACENTO = {'Á': 'A', 'É': 'E', 'Í': 'I', 'Ú': 'U', 'Ã': 'A', 'Ç': 'C'}


def letra(c: str, cols, lins) -> list[str]:
    """cols: larguras (haste, vão, haste); lins: alturas das 5 linhas."""
    a, v, b = cols
    linhas = LETRAS[c].split()
    n = len(linhas[0])
    larg = {1: (a,), 3: (a, v, b), 4: (a, max(1, v // 2), max(1, v - v // 2), b), 5: (a, a, 1, b, b)}[n]
    if c == ' ':
        larg = (max(1, a),)
    if c == 'M' and a == 1:
        larg = (1, 1, 1, 1, 1)
    if c in 'T':
        lado = max(1, v // 2 + (a - 1) // 2)
        larg = (lado, a, lado)
    saida = []
    for l, h in zip(linhas, lins):
        saida += [''.join(p * w for p, w in zip(l, larg))] * h
    return saida


def diagonal(c: str, cols, alt: int) -> list[str]:
    """N e V grandes, com o traço inclinado de verdade."""
    a, v, b = cols
    w = len(letra(c, cols, (1,) * 5)[0])
    linhas = []
    for y in range(alt):
        l = ['.'] * w
        if c == 'N':
            ini = round((w - a) * y / (alt - 1) * 0.9 + 0.05 * (w - a))
            tracos = ((0, a - 1), (ini, a + 1), (w - b + 1, b - 1))
        else:
            ini = round((w - a) / 2 * y / (alt - 1))
            tracos = ((ini, a), (w - a - ini, a))
        for i, n in tracos:
            for x in range(max(0, i), min(w, i + n)):
                l[x] = '#'
        linhas.append(''.join(l))
    return linhas


def palavra(texto: str, cols, lins, vao: int = 1, espaco: int = 0, inclina: float = 0, cantos: bool = False):
    """Os pontos (x, y) do texto e a largura. Acentos ficam em y negativo (ou abaixo, na cedilha)."""
    pontos, x = set(), 0
    alt, grosso = sum(lins), cols[0]
    for c in texto:
        if c == ' ':
            x += espaco or cols[1] + 1
            continue
        l = letra(SEM_ACENTO.get(c, c), cols, lins)
        w = len(l[0])
        if grosso > 2 and c in 'NV':
            l = diagonal(c, cols, alt)
        elif c == 'V':  # as duas últimas linhas fecham
            l = [l[0]] * (alt - 2) + ['.' * ((w - w // 2) // 2 or 1) + '#' * (w - 2 * ((w - w // 2) // 2 or 1)) + '.' * ((w - w // 2) // 2 or 1)] * 2
        # cantos arredondados: em cima à esquerda e à direita, embaixo à esquerda e à direita
        tira = {'A': '11..', 'C': '1111', 'G': '1111', 'O': '1111', 'Q': '1111', 'S': '1111', 'U': '..11', 'J': '..11'}.get(SEM_ACENTO.get(c, c), '....') if cantos else '....'
        for y, linha in enumerate(l):
            for i, p in enumerate(linha):
                canto = (y == 0) * (1 + (i == w - 1)) * (i in (0, w - 1)) or (y == alt - 1) * (3 + (i == w - 1)) * (i in (0, w - 1))
                if p == '#' and not (canto and tira[canto - 1] == '1'):
                    pontos.add((x + i, y))
        g = max(1, grosso - (grosso > 2))
        if c in 'ÁÉÍÚ':
            meio = x + w // 2
            pontos |= {(meio + i, -1 - j) for i in range(g) for j in range(g, 2 * g)} | {(meio - g + i, -1 - j) for i in range(g) for j in range(1, g + 1)}
        elif c == 'Ã':
            if g == 1:
                pontos |= {(x + i, -2) for i in range(w)}
            else:
                pontos |= {(x + i, -3) for i in range(1, w) if i != w - 2} | {(x + i, -2) for i in range(w - 1) if i != 1}
        elif c == 'Ç':
            pontos |= {(x + w // 2 - (g > 1) + i, alt + j) for i in range(g) for j in range(g + (g == 1))}
        x += w + vao
    if inclina:
        pontos = {(px + int((alt - 1 - y) * inclina), y) for px, y in pontos}
    return pontos, x - vao + (int((alt - 1) * inclina) if inclina else 0)


VIZINHOS = [(i, j) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j]


def engorda(pontos, viz=VIZINHOS):
    return pontos | {(x + i, y + j) for x, y in pontos for i, j in viz}


class Desenho:
    """Junta o que se escreve num quadro: apaga a região e pinta o texto por cima."""

    def __init__(self, px, x0: int, y0: int, x1: int, y1: int):
        self.px, self.x0, self.y0, self.x1, self.y1 = px, x0, y0, x1, y1

    def trocar(self, cores, por) -> None:
        """Apaga: as cores dadas viram `por` (uma cor, ou função da linha)."""
        for y in range(self.y0, self.y1):
            for x in range(self.x0, self.x1):
                if self.px[y][x] in cores:
                    self.px[y][x] = por(y) if callable(por) else por

    def por(self, pontos, x: int, y: int, cor, so=None) -> None:
        for a, b in sorted(pontos):
            a, b = a + x, b + y
            if not (0 <= b < len(self.px) and self.x0 <= a < self.x1):
                raise ValueError(f'texto fora da área: {a},{b} em {self.x0}-{self.x1}')
            if so is None or self.px[b][a] in so:
                self.px[b][a] = cor(b) if callable(cor) else cor

    def centro(self, larg: int) -> int:
        x = (self.x0 + self.x1 - larg) // 2
        if x < self.x0:
            raise ValueError(f'texto com {larg} pixels não cabe em {self.x1 - self.x0}')
        return x


def caixa(px, cores):
    """O retângulo que contém as cores dadas."""
    p = [(x, y) for y, l in enumerate(px) for x, c in enumerate(l) if c in cores]
    return min(x for x, _ in p), min(y for _, y in p), max(x for x, _ in p) + 1, max(y for _, y in p) + 1


def bytes_hex(px, y, x0, x1):
    return [px[y][x] for x in range(x0, x1)]


# ---------------------------------------------------------------- PS (HP)
def trocar_hp(px, cor: int, vazio=None) -> int:
    """HP vira PS: acha o H seguido do P (5x5, 1 de vão) e reescreve. Devolve quantos achou."""
    h, p = ('##.##', '##.##', '#####', '##.##', '##.##'), ('#####', '##.##', '#####', '##...', '##...')
    s = ('#####', '##...', '#####', '...##', '#####')
    velho, novo = [a + '.' + b for a, b in zip(h, p)], [a + '.' + b for a, b in zip(p, s)]
    n = 0
    for y in range(len(px) - 4):
        for x in range(len(px[0]) - 10):
            if all((px[y + j][x + i] == cor) == (velho[j][i] == '#') for j in range(5) for i in range(11)):
                fundo = px[y][x + 2] if vazio is None else vazio
                for j in range(5):
                    for i in range(11):
                        px[y + j][x + i] = cor if novo[j][i] == '#' else fundo
                n += 1
    return n


# ---------------------------------------------------------------- arquivos
class Arquivo:
    def __init__(self, rom: bytes, nome: str):
        self.nome, self.original = nome, base.arquivo_da_rom(rom, nome)
        self.crus = [bytes(c) for c in base.abrir_narc(self.original)]
        self.abertos = {}

    def dados(self, i: int) -> bytes:
        c = self.crus[i]
        return expandir(c) if c[:1] == b'\x10' else c

    def blocos(self, i: int) -> Blocos:
        if i not in self.abertos:
            self.abertos[i] = Blocos(self.dados(i))
        return self.abertos[i]

    def tela(self, i: int, folha: int) -> Tela:
        self.abertos[i] = Tela(self.dados(i), self.blocos(folha))
        return self.abertos[i]

    def celula(self, ncer: int, folha: int, qual: int, so=None) -> Quadro:
        return celula(self.dados(ncer), self.blocos(folha), qual, so)

    def trocar_dados(self, i: int, novo: bytes) -> None:
        self.crus[i] = comprimir(novo) if self.crus[i][:1] == b'\x10' else bytes(novo)

    def fechar(self) -> bytes:
        for i, x in self.abertos.items():
            novo = bytes(x.dados)
            if self.crus[i][:1] == b'\x10':
                if novo != expandir(self.crus[i]):
                    self.crus[i] = comprimir(novo)
                    if expandir(self.crus[i]) != novo:
                        sys.exit('erro ao comprimir')
            else:
                self.crus[i] = novo
        return base.montar_narc(self.original, self.crus)


TIPOS = {219: 'BELEZA', 220: 'FOFURA', 221: 'DRAGÃO', 222: 'ELÉTRICO', 223: 'PSÍQUICO', 224: 'SOMBRIO', 225: 'LUTADOR', 226: 'FOGO',
         227: 'VOADOR', 228: 'FANTASM', 229: 'TERREST', 230: 'GELO', 231: 'INSETO', 232: 'ESPERT', 233: 'PLANTA', 234: 'NORMAL',
         235: 'VENENO', 237: 'PEDRA', 238: 'AÇO', 239: 'FORÇA', 240: 'ESTILO', 241: 'ÁGUA'}


def batalha(a: Arquivo) -> None:
    for i, texto in TIPOS.items():
        q = faixa(a.blocos(i), 0, 4, 2)
        d = Desenho(q.px, 0, 4, 32, 12)
        corpo = q.px[12][16]
        d.trocar((14, 15), corpo)
        pontos, larg = palavra(texto, (1, 1, 1), (1, 2, 1, 3, 1))
        x = (32 - larg) // 2
        d.por({(p, y) for p, y in engorda(pontos, [(1, 0), (0, 1), (1, 1)]) if p + x < 32}, x, 4, 14)
        d.por(pontos, x, 4, 15)
        q.salvar()
    for c, f in ((187, 188), (190, 191), (193, 194), (196, 197), (199, 200), (202, 203)):
        q = a.celula(c, f, 0)
        if trocar_hp(q.px, 8) != 1:
            sys.exit(f'{a.nome}: HP não encontrado na folha {f}')
        q.salvar()


def resumo(a: Arquivo) -> None:
    f = a.blocos(64)
    for i, texto in enumerate(('PAR', 'CON', 'DOR', 'ENV', 'QUE', 'DES'), 1):
        q = faixa(f, i * 3, 3, 1)
        letra_ = 4 if i == 2 else 15
        letra_ = {1: 15}.get(i, 15)
        corpo = q.px[2][1]
        d = Desenho(q.px, 2, 1, 18, 7)
        d.trocar((letra_,), corpo)
        pontos, larg = palavra(texto, (1, 2, 1), (1, 1, 1, 2, 1), 2 if i != 3 else 2)
        d.por(pontos, d.centro(larg) - 0, 1, letra_)
        q.salvar()
    # HP da barra da página de atributos e as cinco categorias dos Concursos.
    t5, t7 = a.tela(5, 0), a.tela(7, 0)
    ps = ('aaaa4aaaa', '994949944', '999944499', 'aa444aaaa')
    achou = 0
    for y in range(t5.h * 8 - 4):
        for x in range(t5.w * 8 - 9):
            if ''.join('%x' % t5.px[y][x + i] for i in (0, 1, 3, 5, 6, 7, 8)) == 'aaaaaaa' and t5.px[y][x + 2] == 4 and t5.px[y + 1][x] == 9:
                for j, l in enumerate(ps):
                    for i, c in enumerate(l):
                        t5.px[y + j][x + i] = int(c, 16)
                achou += 1
    if achou != 1:
        sys.exit('resumo: HP não encontrado')
    estender(t7.px, 10, 124, 124, 152, 9, 7)
    for fundo, texto, onde in ((7, 'ESTILO', (150, 34, 210, 62)), (8, 'BELEZA', (208, 60, 256, 90)), (11, 'FOFURA', (198, 124, 252, 152)),
                               (10, 'ESPERTEZA', (106, 124, 180, 152)), (9, 'FORÇA', (106, 60, 150, 90))):
        regiao = [(x, y) for y in range(onde[1], onde[3]) for x in range(onde[0], onde[2]) if t7.px[y][x] == fundo]
        x0, x1 = min(x for x, _ in regiao), max(x for x, _ in regiao) + 1
        y0, y1 = min(y for _, y in regiao), max(y for _, y in regiao) + 1
        d = Desenho(t7.px, x0 + 1, y0 + 1, x1 - 1, y1 - 1)
        topo = min(y for y in range(y0, y1) for x in range(x0, x1) if t7.px[y][x] == 5)
        d.trocar((5, 6), fundo)
        pontos, larg = palavra(texto, (1, 2, 1), (1, 2, 1, 2, 1))
        x = d.centro(larg)
        d.por(engorda(pontos, [(1, 0), (0, 1), (1, 1)]), x, topo, 6)
        d.por(pontos, x, topo, 5)
    telas = [t5, t7] + [a.tela(i, 0) for i in (3, 4, 6, 8, 9, 10)]
    refazer(telas, [b for b in vazios(telas) if b])


def estender(px, cor, x0, y0, y1, esq, dir_):
    """Alarga para os lados a etiqueta de cor `cor` que passa por x0."""
    for y in range(y0, y1):
        xs = [x for x in range(105, 200) if px[y][x] == cor]
        if xs:
            for x in list(range(min(xs) - esq, min(xs))) + list(range(max(xs) + 1, max(xs) + 1 + dir_)):
                px[y][x] = cor


MINUSCULAS = {
    'm': '##### #.#.# #.#.# #.#.# #.#.#', 'i': '# # # # #', 'n': '###. #..# #..# #..# #..#', 'ú': '#..# #..# #..# #..# .###',
    's': '.## #.. ### ..# ##.', 'u': '#.# #.# #.# #.# ###', 't': '.#. ### .#. .#. .##', 'r': '#.# ##. #.. #.. #..', 'o': '.#. #.# #.# #.# .#.',
}


def texto_nome(texto: str):
    """MAIÚS, minús e Outros: 7 linhas."""
    if texto.isupper():
        return palavra(texto, (1, 2, 1), (1, 2, 1, 2, 1))
    pontos, x = set(), 0
    for c in texto:
        if c == 'O':
            l, dy = letra('O', (1, 2, 1), (1, 2, 1, 2, 1)), 0
            l = ['.##.'] + l[1:-1] + ['.##.']
        else:
            l, dy = MINUSCULAS[c].split(), 2
        pontos |= {(x + i, y + dy) for y, linha in enumerate(l) for i, p in enumerate(linha) if p == '#'}
        if c == 'i':
            pontos.add((x, 0))
        if c == 'ú':
            pontos |= {(x + 2, 0), (x + 1, 1)} - {(x + 1, 1)}
        x += len(l[0]) + 1
    return pontos, x - 1


def nome(a: Arquivo) -> None:
    f = a.blocos(10)
    antes = Blocos(a.dados(10))
    claros = {0: ('MAIÚS', 0), 4: ('minús', 0), 8: ('Outros', 0), 19: ('VOLTAR', 1)}
    botoes = []
    for c, (texto, largo) in claros.items():
        for qual, (letra_, borda, face, soma) in ((c, (12, 7, 9, ()) if largo else (7, 11, 6, ())), (c + 1 if largo else c + 2, (10, 5, 2, ()) if largo else (4, 5, 3, ()))):
            q = a.celula(12, 10, qual)
            velho = [l[:] for l in celula(a.dados(12), antes, qual).px]
            if largo and qual == c:
                letra_, borda = 7, 12
            x1 = 34 if largo else 28
            ys = [y for y in range(len(q.px)) if any(q.px[y][x] == borda for x in range(5, 24))]
            miolo = [y for y in ys if any(q.px[y][x] != borda for x in range(2, x1))]
            y0, y1 = min(miolo) - 1, max(miolo) + 2
            y0, y1 = max(y0, 10 if 0 else y0), y1
            d = Desenho(q.px, 3 if largo else 2, y0, x1, y1)
            linhas = [y for y in range(y0, y1) if y in ys]
            cheias = [y for y in range(q.h) if q.px[y][3 if largo else 2:x1].count(face) > 12]
            for y in range(min(cheias), max(cheias) + 1):
                for x in range(d.x0, d.x1):
                    q.px[y][x] = face
            pontos, larg = texto_nome(texto)
            topo = min(linhas) + 1
            x = d.centro(larg)
            d.por({(i, j) for i, j in engorda(pontos) if d.x0 <= i + x < d.x1}, x, topo, borda)
            d.por(pontos, x, topo, letra_)
            q.salvar()
            botoes.append((velho, [l[:] for l in q.px]))
    # Células da troca de página: pedaços dos mesmos botões, em outros blocos.
    for qual in (23, 25, 27, 29):
        q, velha = a.celula(12, 10, qual), celula(a.dados(12), antes, qual)
        for velho, novo in botoes[:6]:
            for dx in range(-28, q.w - 6):
                cols = [x for x in range(30) if 0 <= x + dx < q.w]
                if len(cols) < 6 or not all(velha.px[y][x + dx] == velho[y][x] for y in range(min(q.h, len(velho))) for x in cols):
                    continue
                for y in range(min(q.h, len(velho))):
                    for x in cols:
                        q.px[y][x + dx] = novo[y][x]
        q.salvar()
    so_o_botao(a)


def so_o_botao(a: Arquivo) -> None:
    """“Ⓑ BUTTON” vira só o Ⓑ, no meio da faixa."""
    q = a.celula(12, 10, 31)
    for y in range(10, 17):
        l = q.px[y]
        b = l[155:162]
        l[151:191] = [11] * 40
        l[167:174] = b
    q.salvar()


def cartao(a: Arquivo) -> None:
    f = a.blocos(41)
    t47, t48 = a.tela(47, 41), a.tela(48, 41)
    px = t47.px
    claro, amarelo, sombra = px[9][39], px[9][29], px[9][42]
    # O enfeite da direita anda para abrir espaço.
    x1, anda = 134, 18
    base_ = {y: [c for c in px[y]] for y in range(2, 24)}
    letras_ = {claro, amarelo, sombra}
    pedaco = {}
    fundos = {px[y][x] for y in range(3, 23) for x in (24, 25, 26, 27)} | {px[y][x] for y in range(3, 23) for x in range(136, 150)}
    fundos -= letras_
    for y in range(6, 23):
        for x in range(119, x1):
            if base_[y][x] not in fundos:
                pedaco[x, y] = base_[y][x]
    for y in range(5, 23):
        for x in range(25, x1):
            c = px[y][x]
            if c in letras_ or (x, y) in pedaco:
                # o fundo mais perto na mesma linha
                for k in range(1, 200):
                    viz = [base_[y][v] for v in (x - k, x + k) if 23 < v < 200 and base_[y][v] in fundos and (v, y) not in pedaco]
                    if viz:
                        px[y][x] = viz[0]
                        break
    d = Desenho(px, 27, 4, 140, 22)
    pontos, larg = palavra('CARTÃO DE TREINADOR', (2, 1, 2), (2, 3, 2, 3, 2), 1, 3)
    x = 28
    d.por(engorda(pontos, [(1, 0), (0, 1), (1, 1)]), x, 8, sombra)
    d.por(pontos, x, 8, claro)
    d.por({p for p in pontos if p[0] < 5}, x, 8, amarelo)
    for (i, y), c in pedaco.items():
        px[y][i + anda] = c
    usados = {t.celula(x, y) & 1023 for t in (t47, t48) for y in range(t.h) for x in range(t.w)}
    refazer([t47, t48], [t for t in range(f.n) if t not in usados])

    g = a.blocos(43)
    t51, t52 = a.tela(51, 43), a.tela(52, 43)
    for t, dy in ((t51, 8), (t52, 0)):
        px = t.px
        for y in range(2, 16):
            cor = 8 if y in (2, 3, 4, 5, 12, 13, 14, 15) else 4
            for x in range(10, 104):
                if y in (2, 3, 14, 15):
                    if px[y + dy - 0][x] == 0 or px[y + dy][x] in (8, 9, 0):
                        px[y + dy][x] = 8
                else:
                    px[y + dy][x] = cor
        d = Desenho(px, 5, 0, 108, 192)
        lins = [9, 9, 9, 9, 9, 11, 11, 10, 10, 9]
        x, cor = 13, lambda y, dy=dy: lins[min(9, max(0, y - 4 - dy))]
        for texto in ('INSÍGNIAS', 'DA', 'LIGA'):
            for c in texto:
                if c == 'Í':
                    p = {(i, j) for i in (0, 1) for j in range(10)} | {(1, -2), (2, -2), (0, -1), (1, -1)} - {(0, 0)}
                    w = 2
                else:
                    p, w = palavra(c, (2, 1, 2), (2, 2, 2, 2, 2), cantos=False)
                d.por({q for q in engorda(p)}, x, 4 + dy, 6, so=(4,))
                d.por(p, x, 4 + dy, cor)
                x += w + 1
            x += 3
    refazer([t51, t52], [])


def pokegear(a: Arquivo) -> None:
    longos = ('DOMINGO', 'SEGUNDA', 'TERÇA', 'QUARTA', 'QUINTA', 'SEXTA', 'SÁBADO')
    for folha in range(6, 12):
        cheio = caixa(a.celula(12, folha, 14).px, set(range(1, 16)))[2] > 45
        for i in range(7):
            q = a.celula(12, folha, 11 + i)
            x0, y0, x1, y1 = caixa(q.px, set(range(1, 16)))
            por_linha = []
            for y in range(y0, y1):
                c = Counter(v for v in q.px[y] if v)
                por_linha.append(c.most_common(1)[0][0])
            for l in q.px:
                l[:] = [0] * len(l)
            d = Desenho(q.px, 0, 0, 64, 16)
            texto = longos[i] if cheio else longos[i][:3]
            alt = min(8, y1 - y0) if folha not in (8, 9) else 8
            topo = y1 - alt if folha not in (8, 9) else y0 + (y1 - y0 - 8) // 2
            if 'Ç' in texto and topo + alt + 2 > 16:
                topo -= 1
            pontos, _ = palavra(texto, (2, 2, 2), (2, 1, 2, 1, 2), inclina=0.34 if folha in (8, 9) else 0, cantos=True)
            cor = lambda y, t=topo, p=por_linha: p[min(len(p) - 1, max(0, y - t))] if folha in (10, 11) else 14
            d.por(pontos, 1 if folha in (8, 9) else 0, topo, cor)
            q.salvar()


def celular(a: Arquivo) -> None:
    for qual in (8, 9):
        q = a.celula(2, 1, qual)
        x0, y0, x1, y1 = caixa(q.px, set(range(1, 16)))
        for l in q.px:
            l[:] = [0] * len(l)
        pontos, x = palavra('N', (2, 2, 2), (2, 2, 1, 2, 2))
        x += 1
        for c in 'ovo':
            l = ('.###. ##.## ##.## ##.## .###.' if c == 'o' else '##.## ##.## ##.## .###. ..#..').split()
            pontos |= {(x + i, y + 4) for y, linha in enumerate(l) for i, p in enumerate(linha) if p == '#'}
            x += 6
        d = Desenho(q.px, 0, 0, 32, 16)
        d.por(engorda(pontos), 2, y0 + 1, 14)
        d.por(pontos, 2, y0 + 1, lambda y: 13 if y >= y0 + 9 else 15)
        q.salvar()


def simnao(a: Arquivo) -> None:
    f = a.blocos(1)
    q = Quadro(f, [(i % 8 * 8, i // 8 * 8, 7 + i % 8 + i // 8 * 15, 0, 0) for i in range(32)])
    for y0 in (0, 16):
        for texto, x0, x1 in (('SIM', 4, 29), ('NÃO', 36, 61)):
            d = Desenho(q.px, x0, y0, x1, y0 + 16)
            for y in range(y0 + 1, y0 + 15):
                q.px[y][x0:x1] = [q.px[y][0]] * (x1 - x0)
            pontos, larg = palavra(texto, (2, 2, 2), (2, 1, 2, 2, 2), 2)
            x = d.centro(larg)
            d.por(engorda(pontos), x, y0 + 4 + (texto == 'NÃO'), 14)
            d.por(pontos, x, y0 + 4 + (texto == 'NÃO'), 2)
    q.salvar()


def atributos(a: Arquivo) -> None:
    q = faixa(a.blocos(2), 0x4F, 2, 1)
    if trocar_hp(q.px, 8) != 1:
        sys.exit('atributos: HP não encontrado')
    q.salvar()


def menu_equipe(a: Arquivo) -> None:
    q = faixa(a.blocos(15), 64, 2, 1)
    # H e P de 2 e 3 colunas, 4 linhas, cor f.
    if [c for c in q.px[2][2:12]].count(15) < 4:
        sys.exit('menu da equipe: HP não encontrado')
    linhas = {2: 'cffffdffff', 3: 'cffdfdffcc', 4: 'dfffdddfff', 5: 'dffdddffff'}
    for y, l in linhas.items():
        q.px[y][3:13] = [int(c, 16) for c in l]
    q.salvar()


def equipe_batalha(a: Arquivo) -> None:
    f = a.blocos(22)
    q = faixa(f, 0, 32, f.n // 32)
    hp = ('##.##.#####', '##.##.##.##', '#####.#####', '#####.#####', '##.##.##...', '##.##.##...')
    ps = ('#####.#####', '##.##.##...', '#####.#####', '#####.#####', '##.......##', '##....#####')
    n = 0
    for y in range(q.h - 5):
        for x in range(q.w - 10):
            c = q.px[y][x]
            if c and all((q.px[y + j][x + i] == c) == (hp[j][i] == '#') for j in range(6) for i in range(11)):
                fundo = q.px[y][x + 2]
                for j in range(6):
                    for i in range(11):
                        q.px[y + j][x + i] = c if ps[j][i] == '#' else fundo
                n += 1
    if not n:
        sys.exit('equipe na batalha: HP não encontrado')
    q.salvar()


# ---------------------------------------------------------------- Pokéathlon
def grande(px, texto, cols, lins, vao, inclina, corpo, escuro, claro, espaco=0, x=None, y=None) -> None:
    """Palavra grande: cor por linha tirada da original, contorno escuro e contorno claro por fora."""
    x0, y0, x1, y1 = caixa(px, corpo)
    cores = []
    for l in range(y0, y1):
        c = Counter(v for v in px[l] if v in corpo)
        cores.append(c.most_common(1)[0][0])
    for l in px:
        l[:] = [0] * len(l)
    pontos, larg = palavra(texto, cols, lins, vao, espaco, inclina)
    d = Desenho(px, 0, 0, len(px[0]), len(px))
    x = (len(px[0]) - larg) // 2 if x is None else x
    y = y0 if y is None else y
    alt = sum(lins)
    cor = lambda l: cores[min(len(cores) - 1, max(0, (l - y) * len(cores) // alt))]
    m = engorda(pontos)
    if escuro is not None:
        m2 = engorda(m)
        d.por(engorda(m2) if claro is not None else m2, x, y, claro if claro is not None else escuro)
        d.por(m2, x, y, escuro)
    else:
        d.por(m, x, y, claro)
    d.por(pontos, x, y, cor)


def provas(a: Arquivo) -> None:
    q = a.celula(2, 3, 3)
    grande(q.px, 'FIM!', (15, 12, 15), (10, 9, 10, 9, 10), 6, 0.22, (10, 11, 12, 13, 14), 1, 3)
    q.salvar()
    q = a.celula(18, 19, 0)
    grande(q.px, 'NOVO RECORDE!', (6, 4, 6), (6, 5, 6, 5, 6), 3, 0.22, (10, 11, 12, 13), 1, 3, espaco=4)
    q.salvar()


def ordinal(px, borda_x: int, grande_: bool, contorno: int, coroa: int) -> None:
    for y, l in enumerate(px):
        for x in range(borda_x + 1, len(l)):
            if not (coroa and y < coroa):
                l[x] = 0
        if l[borda_x] in (4, 9):
            l[borda_x] = contorno if l[borda_x - 1] else 0
    g = 3 if grande_ else 2
    w, h = (13, 13) if grande_ else (7, 7)
    y0 = coroa + 2 if coroa else (12 if grande_ else 5)
    x0 = borda_x + (4 if grande_ else 3)
    anel = {(x, y) for x in range(w) for y in range(h) if x < g or x >= w - g or y < g or y >= h - g} - {(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)}
    anel |= {(x, h + g - 1 + y) for x in range(w) for y in range(g - (not grande_))}
    fora = engorda(anel)
    if grande_:
        fora = engorda(fora)
    for x, y in fora:
        if px[y0 + y][x0 + x] == 0:
            px[y0 + y][x0 + x] = contorno
    for x, y in anel:
        px[y0 + y][x0 + x] = 9


def barreira(a: Arquivo) -> None:
    for i in range(1, 25):
        q = a.celula(27, 28, i)
        maior = i > 12
        n = i - 12 if maior else i
        contorno = 11 if n < 4 else 7
        meio = 10 if maior else 5
        if n == 1:
            borda = 25 if maior else 12
        else:
            y0 = caixa(q.px, set(range(1, 16)))[1]
            borda = max(x for l in q.px[y0 + 2:y0 + meio] for x, c in enumerate(l) if c)
        ordinal(q.px, borda, maior, contorno, (28 if maior else 16) if n == 1 else 0)
        q.salvar()


def ringue(a: Arquivo) -> None:
    t = a.tela(10, 9)
    px = [l for l in t.px]
    x0, y0, x1, y1 = caixa(px, (15,))
    fundo = px[0][0]
    cores = [Counter(v for v in l if 2 <= v <= 6).most_common(1)[0][0] for l in px[y0 + 1:y1 - 1]]
    for l in px[y0:y1]:
        l[x0:x1] = [fundo] * (x1 - x0)
    # inclinação de 1 pixel a cada 4 linhas, como a original, e letras a cada 32 pixels: os blocos se repetem
    pontos, x = set(), 0
    for c in 'PRONTO?':
        l = letra(c, (10, 9, 10) if c != 'N' else (9, 11, 9), (10, 10, 10, 10, 10))
        for y, linha in enumerate(l):
            for i, p in enumerate(linha):
                if p == '#':
                    pontos.add((x + i + (49 - y) // 4, y))
        x += 32
    d = Desenho(px, 0, 0, 256, 192)
    larg = max(p for p, _ in pontos) + 1
    x = (256 - larg) // 2
    d.por(engorda(pontos), x, y0 + 1, 15)
    d.por(pontos, x, y0 + 1, lambda y: cores[min(len(cores) - 1, y - y0 - 1)])
    refazer([t], [])

    q = a.celula(31, 32, 1)
    d = Desenho(q.px, 2, 1, 48, 15)
    linhas = [Counter(v for v in q.px[y] if v in (3, 4)).most_common(1)[0][0] for y in range(1, 15)]
    d.trocar((2, 3, 4), 1)
    pontos, larg = palavra('RODADA', (2, 2, 2), (3, 2, 3, 3, 3), 1, cantos=True)
    d.por(pontos, 3, 1, lambda y: linhas[y - 1])
    q.salvar()

    f = a.blocos(5)
    t6 = a.tela(6, 5)
    for px_, xa, xb, ya, yb, cor, fundo in ((t6.px, 113, 142, 18, 29, 2, 4),):
        for y in range(ya, yb):
            for x in range(xa - 1, xb + 1):
                if px_[y][x] == cor:
                    px_[y][x] = fundo
        d = Desenho(px_, 112, 16, 143, 31)
        for texto, y in (('GANHE', 18), ('PONTOS', 24)):
            pontos, larg = palavra(texto, (1, 2, 1), (1, 1, 1, 1, 1), 1)
            d.por(pontos, d.centro(larg), y, cor)
    refazer([t6], [])
    for texto, linha, y in (('GANHE', 9, 2), ('PONTOS', 10, 1)):  # a mesma placa, acesa
        q = faixa(f, linha * 32 + 2, 4, 1)
        d = Desenho(q.px, 1, y, 31, y + 5)
        d.trocar((7,), 13)
        pontos, larg = palavra(texto, (1, 2, 1), (1, 1, 1, 1, 1), 1)
        d.por(pontos, d.centro(larg), y, 7)
        q.salvar()


def revezamento(a: Arquivo) -> None:
    q = a.celula(16, 17, 23)
    x0, y0, x1, y1 = caixa(q.px, (1, 11))
    linhas = [Counter(v for v in q.px[y] if v in (1, 11)).most_common(1)[0][0] for y in range(y0, y1)]
    for l in q.px:
        l[:] = [0] * len(l)
    pontos, larg = palavra('VOLTAS:', (3, 2, 3), (4, 5, 4, 5, 4), 1, inclina=0.14)
    d = Desenho(q.px, 0, 0, q.w, q.h)
    x = (q.w - larg) // 2
    d.por(engorda(engorda(pontos, [(1, 0), (-1, 0), (0, 1), (0, -1)])), x, y0, 15)
    d.por(pontos, x, y0, lambda y: linhas[y - y0])
    q.salvar()
    for i in range(24, 28):
        q = a.celula(16, 17, i)
        corpo = Counter(q.px[9][5:59]).most_common()
        corpo = next(c for c, _ in corpo if c != 1)
        d = Desenho(q.px, 5, 8, 59, 24)
        d.trocar(set(range(16)), corpo)
        pontos, larg = palavra('TROCAR', (3, 2, 3), (3, 3, 4, 3, 3), 1, cantos=True)
        d.por(pontos, d.centro(larg), 8, 1)
        q.salvar()


def etiqueta(q, texto: str, dentro: int, fora: int, mantem=None, topo: int = 2, cols=(1, 2, 1), vao=1) -> None:
    """HIT! e FLAG!: letras com degradê por linha, contorno escuro e margem branca de um pixel."""
    linhas = {}
    for y in range(topo, topo + 11):
        c = Counter(v for x, v in enumerate(q.px[y][:32]) if v not in (0, dentro, fora) and (mantem is None or (x, y) not in mantem))
        linhas[y] = c.most_common(1)[0][0] if c else linhas[y - 1]
    for y in range(topo - 2, topo + 13):
        for x in range(32):
            if mantem is None or (x, y) not in mantem:
                q.px[y][x] = 0
    pontos, larg = palavra(texto, cols, (3, 2, 2, 2, 2), vao)
    x0 = (32 - larg) // 2
    m = engorda(pontos)
    for pts, cor in ((engorda(m, [(1, 0), (-1, 0), (0, 1), (0, -1)]), fora), (m, dentro), (pontos, None)):
        for x, y in pts:
            x, y = x + x0, y + topo
            if 0 <= x < 32 and (mantem is None or (x, y) not in mantem):
                q.px[y][x] = linhas[y] if cor is None else cor


def vazios(telas) -> list[int]:
    """Os blocos em branco da folha que nenhuma destas telas usa."""
    usados = {t.celula(x, y) & 1023 for t in telas for y in range(t.h) for x in range(t.w)}
    f = telas[0].folha
    return [b for b in range(min(f.n, 1024)) if b not in usados and not any(f.ler(b))]


def painel(px, x0, x1, y0, y1, texto, cores, fundo, cols, lins, contorno, por_linha, esq=False) -> None:
    d = Desenho(px, x0, y0, x1, y1)
    linhas = {y: Counter(v for v in px[y][x0:x1] if v in por_linha).most_common(1) for y in range(y0, y1)}
    d.trocar(cores, fundo)
    pontos, larg = palavra(texto, cols, lins)
    topo = min(y for y, c in linhas.items() if c)
    x = x0 + 1 if esq else d.centro(larg)
    d.por(engorda(pontos), x, topo, contorno)
    d.por(pontos, x, topo, lambda y: linhas[y][0][0] if linhas.get(y) else por_linha[0])


def neve(a: Arquivo) -> None:
    q = a.celula(16, 17, 9)  # as células seguintes são os mesmos blocos, subindo
    y0 = caixa(q.px, set(range(1, 16)))[1]
    etiqueta(q, 'PAF!', 14, 1, topo=y0 + 2, cols=(2, 2, 2), vao=2)
    q.salvar()
    t = a.tela(7, 5)
    painel(t.px, 33, 91, 141, 150, 'JOGADOR', (6, 7, 8), 2, (2, 2, 2), (1, 1, 2, 1, 1), 6, (8,))
    painel(t.px, 102, 149, 168, 178, 'PONTOS', (6, 7, 8), 2, (2, 2, 2), (1, 1, 2, 1, 1), 6, (8,))
    outras = [a.tela(8, 5), a.tela(9, 5)]
    refazer([t, *outras], vazios([t, *outras]))


def captura(a: Arquivo) -> None:
    q = a.celula(12, 13, 5)  # as células seguintes são os mesmos blocos, subindo
    etiqueta(q, 'PEGOU!', 1, 15, topo=caixa(q.px, set(range(1, 16)))[1] + 2)
    q.salvar()
    q = a.celula(16, 17, 7)
    etiqueta(q, 'PEGOU!', 11, 15, topo=caixa(q.px, set(range(1, 16)))[1] + 2)
    q.salvar()
    t = a.tela(8, 6)
    painel(t.px, 178, 226, 15, 24, 'PONTOS', (2, 6, 8, 10, 11), 5, (2, 2, 2), (1, 1, 2, 1, 1), 11, (8, 6))
    refazer([t], [])


def gol(a: Arquivo) -> None:
    q = a.celula(17, 18, 32)
    novo = []
    for l in q.px:
        letras_ = l[5:35] + l[50:75]
        margem = l[:5]
        novo.append(([0] * 7 + margem + letras_ + l[75:80] + [0] * 8)[:80])
    q.px = novo
    q.salvar()


# ---------------------------------------------------------------- funções de conexão
class Celula:
    """As peças (OAM) de uma célula de um NCER, para mudar de lugar ou de blocos."""

    def __init__(self, dados: bytearray, qual: int):
        s = dados.index(b'KBEC')
        total, atrib, onde, modo = struct.unpack_from('<HHII', dados, s + 8)
        ini, tam = s + 8 + onde, 16 if atrib & 1 else 8
        n, _, onde = struct.unpack_from('<HHI', dados, ini + qual * tam)
        self.dados, self.passo, self.n, self.ini = dados, 1 << modo if modo < 4 else 1, n, ini + total * tam + onde

    def x(self, j: int) -> int:
        b = struct.unpack_from('<H', self.dados, self.ini + 6 * j + 2)[0] & 511
        return b - 512 * (b >> 8)

    def bloco(self, j: int) -> int:
        return (struct.unpack_from('<H', self.dados, self.ini + 6 * j + 4)[0] & 1023) * self.passo

    def mudar(self, j: int, x: int, bloco: int | None = None) -> None:
        onde = self.ini + 6 * j + 2
        b, c = struct.unpack_from('<HH', self.dados, onde)
        if bloco is not None:
            if bloco % self.passo:
                raise ValueError('bloco fora do passo')
            c = c & ~1023 | bloco // self.passo
        struct.pack_into('<HH', self.dados, onde, b & ~511 | x & 511, c)


class Pontos:
    """O letreiro de pontos de luz dos jogos da Praça: cada ponto ocupa 4x4 pixels e muda com os vizinhos."""

    def __init__(self, quadros):
        self.vistos = [{}, {}, {}]
        for q in quadros:
            m = self.ler(q)
            for y in range(1, q.h // 4 - 1):
                for x in range(1, q.w // 4 - 1):
                    if 4 <= y < 12:
                        p = tuple(tuple(q.px[y * 4 + j][x * 4:x * 4 + 4]) for j in range(4))
                        for d, k in zip(self.vistos, self.chaves(m, x, y)):
                            d.setdefault(k, Counter())[p] += 1

    @staticmethod
    def ler(q) -> set:
        return {(x, y) for y in range(4, 12) for x in range(q.w // 4) if q.px[y * 4 + 1][x * 4 + 1] == 9}

    @staticmethod
    def chaves(m, x, y):
        v = tuple((x + i, y + j) in m for j in (-1, 0, 1) for i in (-1, 0, 1))
        return v, (v[1], v[3], v[4], v[5], v[7]), v[4]

    def pintar(self, q, m, dx: int = 0) -> None:
        """q: só as peças do letreiro; dx: a distância, em pixels, da esquerda do quadro inteiro."""
        for y in range(q.h // 4):
            for x in range(q.w // 4):
                gx, gy = x + (q.x0 - dx) // 4, y + (q.y0 + 32) // 4
                for d, k in zip(self.vistos, self.chaves(m, gx, gy)):
                    if k in d:
                        for j, l in enumerate(d[k].most_common(1)[0][0]):
                            q.px[y * 4 + j][x * 4:x * 4 + 4] = l
                        break


def luzes(texto: str) -> set:
    """O texto em pontos de luz, 8 linhas, no meio dos 64 pontos."""
    if texto == 'JÁ!':
        linhas = ('....##....##..##', '....##...##...##', '....##........##', '....##.######.##', '....##.##..##.##', '##..##.######...', '##..##.##..##.##',
                  '######.##..##.##')
        pontos, larg = {(x, y) for y, l in enumerate(linhas) for x, c in enumerate(l) if c == '#'}, 16
    else:
        pontos, larg = palavra(texto, (2, 2, 2), (2, 1, 2, 1, 2))
    return {(x + (64 - larg) // 2, y + 4) for x, y in pontos}


def letreiro(a: Arquivo, por_letra: bool) -> None:
    """READY?, START! e TIME UP!. por_letra: cada letra é uma peça de 32x32 (Gula do SWALOT); senão, peças da largura toda."""
    f = a.blocos(2)
    antes = {c: a.celula(1, 2, c) for c in range(1, 17)}
    pts = Pontos(antes.values())
    ncer = bytearray(a.dados(1))
    fundo = set(range(32))
    pecas = {c: [j for j in range(Celula(ncer, c).n) if Celula(ncer, c).bloco(j) not in fundo] for c in (*range(1, 9), 15, 16)}
    pronto, velho = luzes('PRONTO?'), Pontos.ler(antes[8])
    textos = {15: luzes('JÁ!'), 16: luzes('FIM!')}
    for c in range(1, 9):
        # O texto sobe por trás da borda: acha quanto falta para chegar ao lugar.
        m = Pontos.ler(antes[c])
        fim = max(y for _, y in m)
        achou = [s for s in range(9) if {(x, y + s) for x, y in velho if y + s <= fim} == m]
        if len(achou) != 1:
            sys.exit(f'{a.nome}: quadro {c} do letreiro inesperado')
        textos[c] = {(x, y + achou[0]) for x, y in pronto if y + achou[0] <= fim}
    if por_letra:
        livres = sorted({Celula(ncer, c).bloco(j) for c in (8, 15, 16) for j in pecas[c]})
        for c in range(1, 9):
            cel = Celula(ncer, c)
            colunas = sorted({cel.x(j) for j in pecas[c]})
            if len(colunas) != 6:
                sys.exit(f'{a.nome}: peças inesperadas no letreiro')
            for j in pecas[c]:
                cel.mudar(j, 32 * colunas.index(cel.x(j)) - 96, livres[colunas.index(cel.x(j))] if c == 8 else None)
        livres = livres[6:]
        for c in (15, 16):
            cel, usadas = Celula(ncer, c), sorted({x // 8 for x, _ in textos[c]})
            outras = [k for k in range(8) if k not in usadas]
            for j, k in zip(pecas[c], usadas + outras):
                cel.mudar(j, 32 * k - 128, livres.pop(0) if k in usadas else 8)  # 8: o miolo apagado do letreiro
        a.trocar_dados(1, bytes(ncer))
    for c, m in textos.items():
        so = [j for j in pecas[c] if Celula(ncer, c).bloco(j) not in fundo]
        q = a.celula(1, 2, c, so)
        pts.pintar(q, m, -128)
        q.salvar()
        if Pontos.ler(a.celula(1, 2, c)) != m:
            sys.exit(f'{a.nome}: o texto não coube no quadro {c}')


def gula(a: Arquivo) -> None:
    letreiro(a, True)


def estouro(a: Arquivo) -> None:
    letreiro(a, False)
    for qual, cheio in ((12, 13), (13, 7), (14, 9), (15, 3)):  # 1st, 2nd, 3rd, 4th
        q = a.celula(13, 12, qual)
        resto = {(x, y) for y, l in enumerate(q.px) for x, c in enumerate(l) if c}
        numero, fila = set(), [min(resto)]
        while fila:
            p = fila.pop()
            if p in resto:
                resto.remove(p)
                numero.add(p)
                fila += [(p[0] + i, p[1] + j) for i, j in VIZINHOS]
        if not resto:
            sys.exit(f'{a.nome}: número grudado nas letras')
        for x, y in resto:
            q.px[y][x] = 0
        x0, y0 = max(x for x, _ in numero) + (2 if qual < 15 else 1), min(y for _, y in numero) + 1
        anel = {(x, y) for x in range(7) for y in range(7) if x < 2 or x > 4 or y < 2 or y > 4} - {(0, 0), (6, 0), (0, 6), (6, 6)}
        anel |= {(x, 9 + y) for x in range(7) for y in range(2)}
        d = Desenho(q.px, 0, 0, q.w, q.h)
        fora = engorda(anel)
        d.por(engorda(fora, [(0, 1)]), x0 + 1, y0, 3, so=(0,))
        d.por(fora, x0 + 1, y0, 1)
        d.por(anel, x0 + 1, y0, cheio)
        q.salvar()


def resultado(a: Arquivo) -> None:
    for qual, texto, de, ate in ((0, 'VENCEU', 1, 2), (1, 'PERDEU', 4, 5), (2, 'EMPATE', 7, 8)):
        q = a.celula(6, 5, qual)
        if not any(de in l for l in q.px):
            sys.exit(f'{a.nome}: placa {qual} inesperada')
        for l in q.px:
            l[:] = [0] * len(l)
        pontos, larg = palavra(texto, (3, 3, 3) if q.w > 64 else (2, 2, 2), (3, 3, 4, 3, 3), 4, cantos=True)
        d = Desenho(q.px, 0, 0, q.w, q.h)
        x, m = d.centro(larg), engorda(pontos)
        d.por(engorda(m, [(1, 0), (1, 1), (0, 1), (0, 2), (1, 2)]), x, 7, 15)
        d.por(m, x, 7, 13)
        d.por(pontos, x, 7, lambda y: de if y < 15 else ate)
        q.salvar()


def voltar(a: Arquivo) -> None:
    # A palavra é uma peça transparente só (blocos 28 a 39), posta por cima dos quatro botões.
    f = a.blocos(30)
    q = Quadro(f, [(i % 4 * 8, i // 4 * 8, 28 + i, 0, 0) for i in range(8)] + [(32 + i % 2 * 8, i // 2 * 8, 36 + i, 0, 0) for i in range(4)])
    x0, y0, x1, y1 = caixa(q.px, (1, 2, 3))
    if {v for l in q.px for v in l} != {0, 1, 2, 3}:
        sys.exit(f'{a.nome}: palavra inesperada no botão')
    d = Desenho(q.px, x0, y0, x1, y1)
    d.trocar((1, 2, 3), 0)
    pontos, larg = palavra('VOLTAR', (2, 1, 2), (1, 2, 1, 3, 1), 2, cantos=True)
    x = d.centro(larg)
    d.por(engorda(pontos, [(1, 0), (0, 1), (1, 1)]), x, y0 + 1, 3)
    d.por(engorda(pontos, [(-1, 0), (0, -1), (-1, -1)]) - pontos, x, y0 + 1, 1)
    d.por(pontos, x, y0 + 1, 2)
    q.salvar()


def largada(a: Arquivo) -> None:
    q = a.celula(17, 16, 8)
    d = Desenho(q.px, 6, 4, 90, 28)
    d.trocar((7, 9, 11, 13), 1)
    x = d.centro(12 + 4 + 12 + 4 + 4)
    for c, cor in (('J', 7), ('Á', 13), ('!', 9)):
        pontos, larg = palavra(c, (4, 4, 4), (3, 3, 3, 3, 3), cantos=True)
        d.por(pontos, x, 11, cor)
        x += larg + 4
    q.salvar()


def registro(a: Arquivo) -> None:
    """Abertura do Registro de Batalhas: o nome e o modo, e o selo dos Pontos de Batalha."""
    for folha, modos in ((54, ((12, 'MODO GLOBAL'),)), (67, ((12, 'MODO GLOBAL'), (16, 'MODO CONSULTA')))):
        f = a.blocos(folha)
        q = faixa(f, 32 + 0, 32, 2)
        d = Desenho(q.px, 0, 0, 128, 16)
        d.trocar(set(range(16)), 1)
        pontos, larg = palavra('REG. BATALHAS', (2, 2, 2), (2, 2, 2, 2, 2), 2)
        x, m = d.centro(larg), pontos
        aneis = [m := engorda(m) for _ in range(3)]
        for p, cor in zip(reversed(aneis), (10, 11, 12)):
            d.por(p, x, 3, cor)
        d.por(pontos, x, 3, lambda y: 14 if y in (3, 12) else 15)
        q.salvar()
        for linha, texto in modos:
            q = faixa(f, linha * 8, 32, 1)
            d = Desenho(q.px, 31, 0, 96, 8) if linha == 12 else Desenho(q.px, 30, 0, 98, 8)
            if {q.px[y][x] for y in range(8) for x in (d.x0 - 1, d.x1 + 1)} - {1, 8, 10, 11, 13}:
                sys.exit(f'{a.nome}: enfeite inesperado')
            d.trocar(set(range(16)), 1)
            pontos, larg = palavra(texto, (1, 2, 1), (1, 1, 1, 2, 1))
            x = d.centro(larg)
            d.por({(i, j) for i, j in engorda(pontos) if 0 <= j + 1 < 8}, x, 1, 11)
            d.por(pontos, x, 1, 12)
            q.salvar()
    q = Quadro(a.blocos(62), [(i % 4 * 8, i // 4 * 8, 12 + i % 4 + i // 4 * 32, 0, 0) for i in range(16)])
    for texto, y, cols in (('PONTOS', 16, (1, 2, 1)), ('BATALHA', 24, (1, 1, 1))):
        d = Desenho(q.px, 0, y, 32, y + 8)
        d.trocar((1, 14), 6)
        pontos, larg = palavra(texto, cols, (1, 2, 1, 2, 1))
        x = d.centro(larg)
        d.por(engorda(pontos, [(0, 1)]), x, y, 14)
        d.por(pontos, x, y, 1)
    q.salvar()
    # BP ao lado do número grande vira PB: miolo vazado e três contornos, como no original
    q = a.celula(71, 66, 10)
    letras = ('######...#####.', '######...######', '##..##...##..##', '##..##...#####.', '######...#####.',
              '#####....##..##', '##.......##..##', '##.......######', '##.......#####.')
    miolo = {(x, y) for y, linha in enumerate(letras) for x, c in enumerate(linha) if c == '#'}
    if [q.px[8][x] for x in (1, 2, 3, 4)] != [11, 12, 15, 0]:
        sys.exit(f'{a.nome}: BP inesperado')
    reta = (0, 1), (0, -1), (1, 0), (-1, 0)
    perto = engorda(miolo)
    meio = engorda(perto, reta)
    d = Desenho(q.px, 0, 0, 32, 16)
    d.trocar(set(range(16)), 0)
    for pontos, cor in ((engorda(meio), 11), (meio, 12), (perto, 15), (miolo, 0)):
        d.por(pontos, 4, 4, cor)
    q.salvar()


# ---------------------------------------------------------------- Fronteira de Batalha
def manchas(px, cores, x0: int, y0: int, x1: int, y1: int, menor: int = 1) -> list[set]:
    """Os grupos de pontos vizinhos com as cores dadas, da esquerda para a direita."""
    resto = {(x, y) for y in range(y0, y1) for x in range(x0, x1) if px[y][x] in cores}
    saida = []
    while resto:
        fila, m = [resto.pop()], set()
        while fila:
            x, y = fila.pop()
            m.add((x, y))
            for v in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if v in resto:
                    resto.remove(v)
                    fila.append(v)
        if len(m) >= menor:
            saida.append(m)
    return sorted(saida, key=min)


def limites(m: set) -> tuple[int, int, int, int]:
    return min(x for x, _ in m), min(y for _, y in m), max(x for x, _ in m) + 1, max(y for _, y in m) + 1


def mover(m: set, dx: int) -> set:
    return {(x + dx, y) for x, y in m}


def trocadas(b: set, p: set) -> set:
    """BP vira PB: o P vai para o começo e o B para o fim, no mesmo espaço."""
    return mover(p, limites(b)[0] - limites(p)[0]) | mover(b, limites(p)[2] - limites(b)[2])


def amacia(m: set) -> set:
    """Tira os cantos salientes."""
    return {(x, y) for x, y in m if ((x - 1, y) in m or (x + 1, y) in m) and ((x, y - 1) in m or (x, y + 1) in m)
            and all((x + i, y) in m or (x, y + j) in m for i in (-1, 1) for j in (-1, 1))}


def roleta(a: Arquivo) -> None:
    """Telões do Arcade de Batalha (HP, Lv, BP, BP+) e etiquetas RANK do Palco de Batalha."""
    for folha, cores, regiao, qual in ((93, (0x35, 0x0d), (30, 8, 112, 38), 'PS'), (93, (0x35, 0x0d), (142, 8, 224, 38), 'PS'),
                                       (101, (2, 8), (34, 0, 122, 41), 'Nv'), (101, (2, 8), (130, 0, 222, 41), 'Nv'),
                                       (113, (0x0b, 2), (40, 8, 114, 36), 'PB'), (113, (0x0b, 2), (28, 86, 100, 112), 'PB'),
                                       (115, (9, 2), (38, 8, 98, 36), 'PB'), (115, (9, 2), (38, 88, 98, 116), 'PB')):
        q = faixa(a.blocos(folha), 0, 32, 16)
        letras = [m for m in manchas(q.px, cores, *regiao, 60) if limites(m)[2] - limites(m)[0] > 20]
        if len(letras) != 2:
            sys.exit(f'{a.nome}: palavra inesperada no telão {folha}')
        um, dois = letras
        x0, y0, x1, y1 = limites(um | dois)
        tinta = {y: next(q.px[y][x] for x in range(x0, x1) if (x, y) in um | dois) for y in range(y0, y1)}
        fundo = {y: q.px[y][x0 - 1] for y in range(y0, y1)}
        if qual == 'PB':
            novo = mover(trocadas(um, dois), -4 if folha == 115 else 0)  # longe do sinal de mais
        elif qual == 'PS':
            pontos, larg = palavra('PS', (11, 6, 11), (6, 3, 6, 3, 6), 9)
            novo = {((x0 + x1 - larg) // 2 + x, y0 + y) for x, y in amacia(amacia(pontos))}
        else:
            alt = y1 - y0
            pontos, larg = palavra('N', (12, 12, 12), (alt - 4, 1, 1, 1, 1))
            novo = {(x0 + x, y0 + y) for x, y in pontos}
            if x0 + larg > limites(dois)[0] - 3:
                sys.exit(f'{a.nome}: o N encosta no v')
            novo |= dois
        for x, y in um | dois:
            q.px[y][x] = fundo[y]
        for x, y in novo:
            q.px[y][x] = tinta[y]
        q.salvar()
    q = faixa(a.blocos(23), 0, 32, 12)
    # O bloco do meio da etiqueta se repete na tela: o texto só pode usar os três primeiros, e as mesmas 4 linhas.
    linhas = '### .#. ### ### ### .', '#.. #.# .#. ##. #.. .', '#.. ### .#. #.. #.# .', '### #.# .#. ### ### #'
    for y in (16, 75):
        d = Desenho(q.px, 51, y, 86, y + 4)
        d.trocar((15,), 13)
        if {v for l in q.px[y:y + 4] for v in l[51:86]} != {13}:
            sys.exit(f'{a.nome}: etiqueta inesperada')
        d.por({(i, j) for j, l in enumerate(linhas) for i, c in enumerate(l) if c == '#'}, 51, y, 15)
    q.salvar()


def quadradinhos(a: Arquivo) -> None:
    """Quadrados da roleta do Arcade de Batalha: -HP, +Lv e BP, em duas cores cada."""
    for qual, texto in ((0, 'PS'), (18, 'PS'), (16, 'Nv'), (34, 'Nv'), (56, 'PB')):
        q = a.celula(20, 18, qual)
        px = q.px
        tinta = {y: next((v for v in px[y] if v in (4, 5)), 0) for y in range(32)}
        cheio = {y: tinta[y] or 9 - tinta.get(y + 1, 0) or 9 - tinta[y - 1] for y in range(32)}
        if texto == 'PB':
            dentro = [m for m in manchas(px, (12, 15), 3, 5, 29, 26, 12) if not any(px[y + j][x + i] in (10, 11) for x, y in m for i, j in VIZINHOS)]
            if len(dentro) != 2:
                sys.exit(f'{a.nome}: quadrado {qual} inesperado')
            letras = trocadas(*dentro)
            borda = engorda(engorda(letras, [(1, 0), (-1, 0), (0, 1), (0, -1)]))
            m = borda - letras
        else:
            letras = manchas(px, (4, 5), 3, 8, 29, 23)
            if len(letras) != 3:
                sys.exit(f'{a.nome}: quadrado {qual} inesperado')
            pontos, _ = palavra(texto[0], (3, 2, 3), (3, 2, 3, 2, 3))
            x0, y0, _, _ = limites(letras[1])
            m = letras[0] | {(x0 + x, y0 + y) for x, y in pontos}
            if texto == 'PS':
                x0, y0, _, _ = limites(letras[2])
                m |= {(x0 + x, y0 + y) for x, y in amacia(palavra('S', (3, 2, 3), (3, 2, 3, 2, 3))[0])}
            else:
                m |= letras[2]
            letras, borda = set(), m
        for y in range(5, 26):
            for x in range(3, 29):
                if px[y][x] in (4, 5, 12, 15):
                    px[y][x] = 10 if y % 2 else 11
        for x, y in engorda(borda):
            px[y][x] = 12 if y % 2 else 15
        for x, y in m:
            px[y][x] = cheio[y]
        q.salvar()


GRAFICOS = {
    'a/0/0/8': batalha, 'a/0/3/9': resumo, 'a/1/6/2': atributos, 'a/0/3/1': nome, 'a/0/4/9': cartao, 'a/1/4/3': pokegear, 'a/1/4/5': celular,
    'a/1/5/2': simnao, 'a/0/2/1': menu_equipe, 'a/0/7/1': equipe_batalha, 'a/1/5/3': provas, 'a/1/5/6': barreira, 'a/1/6/7': ringue,
    'a/1/7/8': revezamento, 'a/2/1/7': neve, 'a/2/2/4': captura, 'a/2/3/4': gol, 'a/1/8/9': gula, 'a/1/9/8': estouro, 'a/1/0/4': resultado,
    'a/1/1/3': voltar, 'a/2/1/5': largada, 'a/1/9/1': registro, 'a/1/8/3': roleta, 'a/1/8/4': quadradinhos,
}


def gerar(rom: bytes, so=None) -> dict[str, tuple[int, int, bytes]]:
    saida = {}
    for nome_, funcao in GRAFICOS.items():
        if so and nome_ not in so:
            continue
        a = Arquivo(rom, nome_)
        if base.montar_narc(a.original, a.crus) != a.original:
            sys.exit(f'{nome_}: formato inesperado')
        funcao(a)
        saida[nome_] = (base.numero_na_rom(rom, nome_), len(a.original), a.fechar())
    return saida


def empacotar(arqs: dict[str, tuple[int, int, bytes]]) -> bytes:
    """'RMXI', quantidade, e por arquivo: número na ROM, tamanho na ROM, início (múltiplo de 512) e tamanho aqui."""
    inicio = (8 + 16 * len(arqs) + 511) // 512 * 512
    cab, corpo = bytearray(b'RMXI' + struct.pack('<I', len(arqs))), bytearray()
    for numero, tam, dados in arqs.values():
        cab += struct.pack('<IIII', numero, tam, inicio + len(corpo), len(dados))
        corpo += dados + b'\0' * (-len(dados) % 512)
    return bytes(cab).ljust(inicio, b'\0') + bytes(corpo)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('rom', type=Path)
    p.add_argument('--saida', type=Path, required=True)
    o = p.parse_args()
    arqs = gerar(o.rom.read_bytes())
    pacote = empacotar(arqs)
    o.saida.write_bytes(pacote)
    print(f'{o.saida}: imagens em português de {len(arqs)} arquivos, {len(pacote)} bytes')
