#!/usr/bin/env python3
"""Refaz em português as palavras desenhadas na Pokédex, a partir da ROM do usuário.

    python tools/graficos_portugues.py JOGO.nds --saida zukan_pt.narc

O arquivo gerado contém gráficos da ROM: é só para uso próprio, não distribuir. O jogo o lê do cartão no lugar do
a/0/6/8 (port/ajustes/plataforma/remix_textos.h). Os títulos aproveitam as letras da própria ROM; as dos botões
são as deste arquivo. Só são trocados blocos que nenhuma outra tela usa, então o tamanho dos gráficos não muda.
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import localize_portuguese as base  # noqa: E402

NARC_POKEDEX, TOTAL = 'a/0/6/8', 123
# Letras de botão: 8 linhas; o acento fica duas linhas acima.
LETRAS = {
    'A': '.####. ###### ##..## ##..## ###### ###### ##..## ##..##', 'B': '#####. ###### ##..## #####. #####. ##..## ###### #####.',
    'C': '.##### ###### ##.... ##.... ##.... ##.... ###### .#####', 'D': '#####. ###### ##..## ##..## ##..## ##..## ###### #####.',
    'E': '.##### ###### ##.... #####. #####. ##.... ###### .#####', 'F': '.##### ###### ##.... #####. #####. ##.... ##.... ##....',
    'G': '.##### ###### ##.... ##.### ##.### ##..## ###### .####.', 'H': '##..## ##..## ##..## ###### ###### ##..## ##..## ##..##',
    'I': '#### #### .##. .##. .##. .##. #### ####', 'L': '##.... ##.... ##.... ##.... ##.... ##.... ###### .#####',
    'M': '##...## ###.### ####### ##.#.## ##...## ##...## ##...## ##...##', 'N': '#####. ###### ##..## ##..## ##..## ##..## ##..## ##..##',
    'O': '.####. ###### ##..## ##..## ##..## ##..## ###### .####.', 'R': '#####. ###### ##..## ##..## #####. ###### ##..## ##..##',
    'S': '.##### ###### ##.... #####. .##### ....## ###### #####.', 'T': '###### ###### ..##.. ..##.. ..##.. ..##.. ..##.. ..##..',
    'U': '##..## ##..## ##..## ##..## ##..## ##..## ###### .####.', 'V': '##..## ##..## ##..## ##..## ##..## ##..## .####. ..##..',
}


def expandir(d: bytes) -> bytes:
    tam, saida, p = int.from_bytes(d[1:4], 'little'), bytearray(), 4
    while len(saida) < tam:
        marca, p = d[p], p + 1
        for b in range(8):
            if len(saida) >= tam:
                break
            if marca & (0x80 >> b):
                v, p = d[p] << 8 | d[p + 1], p + 2
                for _ in range((v >> 12) + 3):
                    saida.append(saida[-(v & 0xFFF) - 1])
            else:
                saida.append(d[p])
                p += 1
    return bytes(saida)


def comprimir(d: bytes) -> bytes:
    saida, p = bytearray(b'\x10' + len(d).to_bytes(3, 'little')), 0
    while p < len(d):
        marca, bloco = 0, bytearray()
        for b in range(8):
            if p >= len(d):
                break
            n, onde = 0, 0
            for t in range(min(18, len(d) - p), 2, -1):  # distância mínima 2: o descompressor escreve de 16 em 16 bits
                q = d.rfind(d[p:p + t], max(0, p - 4096), p + t - 2)
                if q >= 0:
                    n, onde = t, p - q
                    break
            if n:
                marca |= 0x80 >> b
                bloco += struct.pack('>H', (n - 3) << 12 | onde - 1)
                p += n
            else:
                bloco.append(d[p])
                p += 1
        saida.append(marca)
        saida += bloco
    return bytes(saida + b'\0' * (-len(saida) % 4))


class Folha:
    """Os blocos 8x8 (16 cores) de um NCGR."""

    def __init__(self, dados: bytes):
        self.dados = bytearray(dados)
        s = self.dados.index(b'RAHC')
        self.total, onde = struct.unpack_from('<II', self.dados, s + 24)
        self.inicio = s + 8 + onde

    def ler(self, t: int) -> list[int]:
        b = self.dados[self.inicio + 32 * t:self.inicio + 32 * t + 32]
        return [v for x in b for v in (x & 15, x >> 4)]

    def gravar(self, t: int, px: list[int]) -> None:
        self.dados[self.inicio + 32 * t:self.inicio + 32 * t + 32] = bytes(px[i] | px[i + 1] << 4 for i in range(0, 64, 2))


class Tela:
    """Um NSCR como imagem de índices de cor."""

    def __init__(self, dados: bytes, folha: Folha):
        self.dados, self.folha = bytearray(dados), folha
        s = self.dados.index(b'NRCS')
        larg, alt = struct.unpack_from('<HH', self.dados, s + 8)
        self.w, self.h, self.mapa = larg // 8, alt // 8, s + 20
        self.px = [[0] * larg for _ in range(alt)]
        for y in range(self.h):
            for x in range(self.w):
                for q, c in enumerate(self.bloco(self.celula(x, y))):
                    self.px[y * 8 + q // 8][x * 8 + q % 8] = c
        self.antes = [l[:] for l in self.px]

    def onde(self, x: int, y: int) -> int:
        return self.mapa + 2 * (x // 32 * 32 * 32 + y * 32 + x % 32 if self.w == 64 else y * self.w + x)

    def celula(self, x: int, y: int) -> int:
        return struct.unpack_from('<H', self.dados, self.onde(x, y))[0]

    def bloco(self, e: int) -> list[int]:
        b = self.folha.ler(e & 1023)
        return [b[(7 - q // 8 if e & 2048 else q // 8) * 8 + (7 - q % 8 if e & 1024 else q % 8)] for q in range(64)]

    def mudadas(self):
        for y in range(self.h):
            for x in range(self.w):
                novo = [self.px[y * 8 + q // 8][x * 8 + q % 8] for q in range(64)]
                if novo != [self.antes[y * 8 + q // 8][x * 8 + q % 8] for q in range(64)]:
                    yield x, y, novo


def refazer(telas: list[Tela], livres: list[int]) -> None:
    """Grava os pixels mudados em blocos que ficaram sem uso (e nos `livres`), e aponta o mapa para eles."""
    folha, mudadas = telas[0].folha, [list(t.mudadas()) for t in telas]
    fora = [{(x, y) for x, y, _ in m} for m in mudadas]
    presos = {t.celula(x, y) & 1023 for t, f in zip(telas, fora) for y in range(t.h) for x in range(t.w) if (x, y) not in f}
    soltos = {t.celula(x, y) & 1023 for t, f in zip(telas, fora) for x, y in f} - presos
    vagas = sorted(soltos | set(livres) - presos)
    prontos = {tuple(folha.ler(t)): t for t in sorted(presos)}
    for tela, lista in zip(telas, mudadas):
        for x, y, novo in lista:
            chave = tuple(novo)
            if chave not in prontos:
                if not vagas:
                    sys.exit('faltaram blocos livres para os gráficos')
                prontos[chave] = vagas.pop(0)
                folha.gravar(prontos[chave], novo)
            struct.pack_into('<H', tela.dados, tela.onde(x, y), tela.celula(x, y) & 0xF000 | prontos[chave])


def botao(tela: Tela, x0: int, x1: int, y0: int, texto: str) -> None:
    """Apaga a palavra entre x0 e x1 (cores 3 e c, sobre a cor da linha) e escreve a nova no centro."""
    acento = texto.startswith('Á')
    texto = texto.replace('Á', 'A')
    for y in range(y0, y0 + 8):
        l = tela.px[y]
        fundo = l[x0]
        for x in range(x0, x1):
            if l[x] in (3, 12):
                l[x] = fundo
    letras = [LETRAS[c].split() for c in texto]
    if sum(len(l[0]) + 1 for l in letras) + 1 > x1 - x0:  # versão estreita, sem uma das colunas do meio
        letras = [l if c in 'TMI' else [x[:2] + x[3:] for x in l] for c, l in zip(texto, letras)]
    larg = sum(len(l[0]) + 1 for l in letras) - 1
    if larg > x1 - x0:
        sys.exit(f'{texto} não cabe no botão')
    x = (x0 + x1 - larg) // 2
    if acento:
        for dx, dy in ((3, -3), (4, -3), (2, -2), (3, -2)):
            tela.px[y0 + dy][x + dx] = 3
    for letra in letras:
        for dy, l in enumerate(letra):
            for dx, p in enumerate(l):
                if p == '#':
                    tela.px[y0 + dy][x + dx] = 3
        x += len(letra[0]) + 1


def letras_do_titulo(tela: Tela) -> list[list[list[int]]]:
    """As letras (colunas de 18 pixels) do título das telas 7 e 8, na ordem."""
    letras, atual = [], []
    for x in range(tela.w * 8):
        col = [tela.px[y][x] if tela.px[y][x] in (3, 4, 5, 11) else 0 for y in range(4, 22)]
        if any(col):
            atual.append(col)
        elif atual:
            letras.append(atual)
            atual = []
    return letras


def titulo(tela: Tela, x0: int, palavras: list[list[list[list[int]]]]) -> None:
    """Escreve as palavras no título (22x4 blocos a partir de x0), com o sublinhado e o contorno do original."""
    colunas = []
    for i, palavra in enumerate(palavras):
        colunas += [[0] * 18] * (7 if i else 0)
        for j, letra in enumerate(palavra):
            colunas += ([[0] * 18] if j else []) + letra
    x = x0 + (176 - len(colunas)) // 2
    if x < x0 + 4:
        sys.exit('o título não cabe')
    tinta = {(x + i, 4 + j): c for i, col in enumerate(colunas) for j, c in enumerate(col) if c}
    for i in range(-1, len(colunas) + 1):
        for y in (24, 25):
            tinta[x + i, y] = 11 if i in (-1, len(colunas)) else 5
    perto = {(a + i, b + j) for a, b in tinta for i in (-1, 0, 1) for j in (-1, 0, 1)}
    longe = {(a + i, b + j) for a, b in perto for i, j in ((-1, 0), (1, 0), (0, -1), (0, 1))}
    y0 = 24 if tela.h > 4 else 0
    for a in range(x0, x0 + 176):
        painel = x0 + 24 <= a < x0 + 152
        for b in range(2, 28):
            fundo = 1 if painel else 8 if a in (x0 + 23, x0 + 152) or (a, b) in longe else 7
            tela.px[y0 + b][a] = tinta.get((a, b), 1 if (a, b) in perto else fundo)


def letra_c(o: list[list[int]]) -> list[list[int]]:
    """O C sai do O: abre o lado direito."""
    c = [col[:] for col in o]
    for col in c[-4:]:
        for y in range(6, 12):
            col[y] = 0
    return c


def desenhar_medidas(sprites: Folha, busca: Folha) -> None:
    def ponto(folha, bloco, larg, x, y, cor):
        t = bloco + y // 8 * larg + x // 8
        px = folha.ler(t)
        px[y % 8 * 8 + x % 8] = cor
        folha.gravar(t, px)

    # MÁX/MÍN de altura: sai o ’ e o ”, entram a vírgula e o m.
    for y in (16, 17, 18):
        for x in list(range(24, 28)) + list(range(49, 56)):
            ponto(sprites, 390, 8, x, y, 3)
    for x, y in ((28, 22), (29, 22), (28, 23), (29, 23), (29, 24), (28, 25)):
        ponto(sprites, 390, 8, x, y, 15)
    for y, l in enumerate(('####.', '#.#.#', '#.#.#', '#.#.#', '#.#.#')):
        for x, p in enumerate(l):
            if p == '#':
                ponto(sprites, 390, 8, 44 + x, 19 + y, 15)
    # Peso: o ponto vira vírgula.
    ponto(sprites, 218, 8, 43, 24, 15)
    ponto(sprites, 218, 8, 42, 25, 15)
    # "lbs" vira "kg" (quatro blocos, 16x16).
    fundo, tinta = 5, 11
    onde = {(0, 0): 0x44, (1, 0): 0x45, (0, 1): 0x46, (1, 1): 0x47}
    kg = ('##.........', '##.........', '##..##.####', '##.##.##.##', '####..##.##', '###...##.##', '####..##.##', '##.##..####', '##..##...##', '......####.')
    for (bx, by), t in onde.items():
        px = busca.ler(t)
        for q in range(64):
            x, y = bx * 8 + q % 8 - 2, by * 8 + q // 8 - 4
            if (bx, q % 8) != (0, 0) and 3 <= by * 8 + q // 8 <= 14:
                px[q] = tinta if 0 <= y < 10 and 0 <= x < 11 and kg[y][x] == '#' else fundo
        busca.gravar(t, px)


SELOS = {36: 'NORMAL', 42: 'LUTADOR', 50: 'VOADOR', 46: 'VENENO', 44: 'TERRESTRE', 41: 'PEDRA', 47: 'INSETO', 43: 'FANTASMA', 45: 'AÇO',
         37: 'FOGO', 39: 'ÁGUA', 38: 'PLANTA', 40: 'ELÉTRICO', 51: 'PSÍQUICO', 49: 'GELO', 52: 'DRAGÃO', 48: 'SOMBRIO'}


def selo(ncer: bytes, folha: bytes, texto: str) -> bytes:
    """Um selo de tipo (48x16) com o nome em português; as cores e a plaquinha são as da ROM."""
    from imagens_nucleo import Blocos, celula  # imagens_portugues importa este arquivo
    from imagens_portugues import SEM_ACENTO, engorda, palavra
    blocos = Blocos(folha)
    q = celula(ncer, blocos, 0)
    if (q.w, q.h) != (48, 16):
        sys.exit('selo de tipo com tamanho inesperado')
    for y in range(3, 13):  # apaga o inglês com o fundo da própria linha (dois tipos têm duas cores)
        for x in range(5, 43):
            q.px[y][x] = q.px[y][2]
        q.px[y][43] = q.px[y][4]
    acento = any(c in 'ÁÉÍÓÚÃÇ' for c in texto)
    lins = (2, 1, 1, 1, 2) if acento else (2, 1, 2, 2, 2)
    for cols in ((2, 1, 2), (2, 1, 1), (1, 1, 1)):
        pontos, larg = set(), 0
        for c in texto:
            letra, w = palavra(SEM_ACENTO.get(c, c), cols, lins)
            if c == 'N' and cols[0] == 2:  # o N cheio parecia um M
                w = 6
                letra = {(x, y) for y, l in enumerate('##..## ##..## ###.## ###.## ###### ##.### ##.### ##..## ##..##'.split()) for x, p in enumerate(l) if p == '#'}
            meio = w // 2
            if c in 'ÁÉÍÓÚ':
                letra = letra | {(meio, -3), (meio + 1, -3), (meio - 1, -2), (meio, -2)}
            elif c == 'Ã':
                letra = letra | {(1, -3), (2, -3), (w - 1, -3), (0, -2), (w - 2, -2), (w - 3, -2)}
            elif c == 'Ç':
                letra = letra | {(meio, 7), (meio, 8), (meio - 1, 8)}
            pontos |= {(larg + x, y) for x, y in letra}
            larg += w + 1
        larg -= 1
        if larg <= 37:
            break
    topo = 3 if not acento else 4 if 'Ç' in texto else 5
    x0 = (48 - larg) // 2
    for cor, grupo in ((15, engorda(pontos, [(1, 0), (0, 1), (1, 1)])), (14, pontos)):
        for x, y in grupo:
            q.px[topo + y][x0 + x] = cor
    q.salvar()
    return bytes(blocos.dados)


def gerar(rom: bytes) -> bytes:
    original = base.arquivo_da_rom(rom, NARC_POKEDEX)
    crus = base.abrir_narc(original)
    if len(crus) != TOTAL or base.montar_narc(original, crus) != original:
        sys.exit('os gráficos da Pokédex desta ROM não têm o formato esperado')
    arqs = {i: expandir(crus[i]) for i in (0, 1, 4, 5, 6, 7, 8, 11, 12, 58, 71)}

    f = Folha(arqs[4])
    t = {i: Tela(arqs[i], f) for i in (5, 6, 11, 71)}
    botao(t[5], 6, 58, 22, 'BUSCAR')
    botao(t[5], 70, 186, 22, 'ABRIR')
    botao(t[5], 198, 250, 22, 'SAIR')
    for i in (6, 71):
        for x, palavra in ((4, 'BUSCAR'), (68, 'GRITO'), (132, 'DETALHES'), (196, 'SAIR')):
            botao(t[i], x, x + 56, 22, palavra)
    for x, palavra in ((8, 'ÁREA'), (72, 'TAMANHO'), (136, 'FORMAS'), (200, 'VOLTAR')):
        botao(t[11], x, x + 48, 12, palavra)
    refazer(list(t.values()), [])

    g = Folha(arqs[1])
    u = {i: Tela(arqs[i], g) for i in (0, 7, 8)}
    nac, joh = letras_do_titulo(u[8]), letras_do_titulo(u[7])
    if (len(nac), len(joh)) != (14, 12):
        sys.exit(f'letras do título: {len(nac)}, {len(joh)}')
    n, _, i, o, _, a, el = nac[:7]  # o primeiro A vem grudado no T
    pokedex, nacional, johto = nac[7:], [n, a, letra_c(o), i, o, n, a, el], joh[:5]
    titulo(u[0], 40, [pokedex, nacional])
    titulo(u[8], 0, [pokedex, nacional])
    titulo(u[7], 0, [pokedex, johto])
    # NATIONAL da chave: só o T vira C.
    for y, l in enumerate(('dffd', 'ff1f', 'ff11', 'ff11', 'ff1f', 'dffd')):
        for x, c in enumerate(l):
            u[0].px[125 + y][53 + x] = int(c, 16)
    refazer(list(u.values()), [])

    sprites, busca = Folha(arqs[12]), Folha(arqs[58])
    desenhar_medidas(sprites, busca)
    for i, x in {**t, **u, 1: g, 4: f, 12: sprites, 58: busca}.items():
        crus[i] = comprimir(bytes(x.dados)) if crus[i][0] == 0x10 else bytes(x.dados)
        if crus[i][0] == 0x10 and expandir(crus[i]) != x.dados:
            sys.exit('erro ao comprimir')
    ncer = expandir(crus[33])
    for i, texto in SELOS.items():
        novo = selo(ncer, expandir(crus[i]), texto)
        crus[i] = comprimir(novo)
        if expandir(crus[i]) != novo:
            sys.exit('erro ao comprimir')
    return base.montar_narc(original, crus)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('rom', type=Path)
    p.add_argument('--saida', type=Path, required=True)
    o = p.parse_args()
    novo = gerar(o.rom.read_bytes())
    o.saida.write_bytes(novo)
    print(f'{o.saida}: gráficos da Pokédex em português, {len(novo)} bytes')
