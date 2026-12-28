#!/usr/bin/env python3
"""HGSS Remix 9598: PS no lugar de HP e os estados em portugues nas caixas da batalha.

Essas pecas ficam no codigo (gBattleHpBar_RawGraphicComponents), nao na ROM: 78 blocos de 8x8, 4 bits por ponto.
As demais imagens com palavras vem de tools/imagens_portugues.py. Roda na pasta da decompilacao preparada pelo port.
Pode rodar de novo sem efeito; falha se os desenhos originais nao forem os esperados.
"""
import re
import sys

ARQUIVO = 'src/battle/battle_hp_bar_data.h'
MARCA = '// HGSS Remix 9598\n'
LETRAS = {
    'C': '.4444 4.... 4.... 4.... 4.... .4444', 'O': '.444. 4...4 4...4 4...4 4...4 .444.',
    'N': '4...4 44..4 4.4.4 4..44 4...4 4...4', 'D': '4444. 4...4 4...4 4...4 4...4 4444.',
    'R': '4444. 4...4 4...4 4444. 4..4. 4...4', 'E': '44444 4.... 4444. 4.... 4.... 44444',
    'V': '4...4 4...4 4...4 4...4 .4.4. ..4..', 'Q': '.444. 4...4 4...4 4.4.4 4..4. .44.4',
    'U': '4...4 4...4 4...4 4...4 4...4 .444.',
}
H, P, S = '88.88 88.88 88888 88.88 88.88', '88888 88.88 88888 88... 88...', '88888 88... 88888 ...88 88888'
# bloco inicial: palavra, cor do corpo, cor da sombra (PAR ja serve)
ESTADOS = {44: ('CON', 0xc, 0xb), 47: ('DOR', 3, 1), 50: ('ENV', 0xd, 9), 53: ('QUE', 0xa, 9)}

codigo = open(ARQUIVO, encoding='utf-8', newline='').read()
if MARCA in codigo:
    sys.exit(0)
linhas = codigo.split('\n')
onde = [i for i, l in enumerate(linhas) if re.fullmatch(r'\s*(0x[0-9A-F]{2},\s*){32}', l)]
if len(onde) != 78:
    sys.exit(f'9598: esperava 78 blocos em {ARQUIVO}, achei {len(onde)}')
dados = [bytearray(int(x, 16) for x in re.findall('0x(..)', linhas[i])) for i in onde]


def ler(b, x, y):
    b, x = b + x // 8, x % 8
    return dados[b][y * 4 + x // 2] >> 4 * (x & 1) & 15


def por(b, x, y, cor):
    b, x = b + x // 8, x % 8
    v = dados[b][y * 4 + x // 2]
    dados[b][y * 4 + x // 2] = v & 0xF0 | cor if not x & 1 else v & 0x0F | cor << 4


def trocar(b, x0, antes, depois):
    """Uma letra de 5x5, cor 8 sobre e, a partir da linha 1."""
    for y, (a, d) in enumerate(zip(antes.split(), depois.split()), 1):
        for x in range(5):
            if (ler(b, x0 + x, y) == 8) != (a[x] == '8'):
                sys.exit(f'9598: o bloco {b} nao e o esperado')
            por(b, x0 + x, y, 8 if d[x] == '8' else 0xe)


for b in (0, 66):
    trocar(b, 2, H, P)
    trocar(b, 8, P, S)
trocar(70, 0, P, S)
for b, (palavra, corpo, sombra) in ESTADOS.items():
    if ler(b, 2, 0) != corpo or ler(b, 3, 1) not in (4, corpo, sombra):
        sys.exit(f'9598: o bloco {b} nao e o esperado')
    for y in range(1, 8):
        for x in range(3, 21):
            por(b, x, y, corpo)
    pontos = {(3 + 6 * n + x, 1 + y) for n, c in enumerate(palavra) for y, l in enumerate(LETRAS[c].split()) for x, v in enumerate(l) if v == '4'}
    for dx, dy in ((1, 0), (0, 1), (1, 1)):
        for x, y in pontos:
            por(b, x + dx, y + dy, sombra)
    for x, y in pontos:
        por(b, x, y, 4)
for i, d in zip(onde, dados):
    linhas[i] = '    ' + ', '.join(f'0x{v:02X}' for v in d) + ','
with open(ARQUIVO, 'w', encoding='utf-8', newline='') as f:
    f.write(MARCA + '\n'.join(linhas))
print('  alterado', ARQUIVO)
if '--ver' in sys.argv:
    for b in (0, 66, 70, 41, *ESTADOS):
        for y in range(8):
            print(''.join('.123456789abcdef'[ler(b, x, y)] for x in range(24 if 41 <= b < 56 else 16)))
        print()
