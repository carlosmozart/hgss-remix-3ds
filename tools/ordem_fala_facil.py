#!/usr/bin/env python3
"""Põe em ordem alfabética portuguesa as listas da Fala Fácil (por grupo e por letra).

  python tools/ordem_fala_facil.py            refaz port/ajustes/9599_remix_fala_facil.inc
  python tools/ordem_fala_facil.py --check    só confere se o arquivo está em dia

O jogo guarda cada palavra como número, e a ordem fica no código, não nos textos: rode de novo e recompile sempre que
mudar um nome de golpe (0751), tipo (0735), Habilidade (0721) ou palavra (0285 a 0291). Saves e trocas não mudam.
"""
import sys
import unicodedata

import localize_portuguese as loc

SAIDA = loc.RAIZ / 'port/ajustes/9599_remix_fala_facil.inc'
# Arquivos de texto na ordem em que o jogo numera as palavras (src/easy_chat.c).
BANCOS = (237, 751, 735, 721, 285, 286, 287, 288, 289, 290, 291)
# Palavras que o jogo original não oferece: vazias, Ovo, golpes e Habilidades de evento e repetidas do inglês.
FORA = {0, 494, 495, 496, 945, 960, 961, 973, 982, 1103, 1105, 1145, 1165, 1175, 1176, 1179, 1191, 1200, 1264, 1280, 1285}
TOTAL = 1495
FIM, IGUAIS = 0xFFFF, 0xFFFE


def ler_palavras(portugues: bool = True) -> list[tuple[int, str]]:
    """(arquivo, texto) de cada palavra, pelo número dela; sem tradução, fica o inglês."""
    arquivos, palavras = loc.arquivos(), []
    for banco in BANCOS:
        catalogo = loc.CATALOGOS / f'{banco:04d}.txt'
        traduzidos = loc.ler_catalogo(catalogo)[1] if portugues and catalogo.exists() else {}
        for i, ingles in enumerate(loc.ler_ingles(arquivos[banco])):
            palavras.append((banco, traduzidos[i][2] if i in traduzidos else ingles))
    if len(palavras) != TOTAL:
        sys.exit(f'Fala Fácil: esperava {TOTAL} palavras, achei {len(palavras)}')
    return palavras


def chave(texto: str) -> str:
    """Sem acento e sem diferença entre maiúscula e minúscula."""
    return ''.join(c for c in unicodedata.normalize('NFD', texto.upper().replace('’', "'")) if not unicodedata.combining(c))


def montar(palavras: list[tuple[int, str]]) -> tuple[list[list[int]], list[list[list[int]]]]:
    """Os 12 grupos da tela e as 27 iniciais (A a Z e o resto); numa inicial, textos iguais viram uma entrada só."""
    ordem = sorted((n for n in range(TOTAL) if n not in FORA), key=lambda n: (chave(palavras[n][1]), n))
    grupos, iniciais = [[] for _ in range(12)], [[] for _ in range(27)]
    for n in ordem:
        banco, texto = palavras[n]
        letra = chave(texto)[:1]
        if banco in (237, 751):    # Pokémon e golpes: A a L e M a Z
            grupo = (0 if banco == 237 else 2) + ('M' <= letra <= 'Z')
        else:                      # tipos e Habilidades juntos; depois, um grupo por arquivo
            grupo = 4 if banco in (735, 721) else banco - 285 + 5
        grupos[grupo].append(n)
        lista = iniciais[ord(letra) - 65 if 'A' <= letra <= 'Z' else 26]
        igual = next((e for e in lista if palavras[e[0]][1] == texto), None)
        lista.append([n]) if igual is None else igual.append(n)
    return grupos, iniciais


def escrever(grupos: list[list[int]], iniciais: list[list[list[int]]]) -> str:
    linhas = ['/* Gerado por tools/ordem_fala_facil.py; nao edite. Numeros das palavras: 12 grupos e 27 iniciais.',
              '   0xFFFF fecha a lista; 0xFFFE, quantidade: palavras com o mesmo texto, das quais so uma aparece. */',
              'static const u16 kRemixFalaFacil[] = {']
    for lista in [[[n] for n in g] for g in grupos] + iniciais:
        v = [x for e in lista for x in (e if len(e) == 1 else [IGUAIS, len(e), *e])] + [FIM]
        linhas += ['    ' + ' '.join(f'{x},' for x in v[i:i + 20]) for i in range(0, len(v), 20)]
    return '\n'.join(linhas + ['};', ''])


def main() -> int:
    sys.stdout.reconfigure(encoding='utf-8')
    if sys.argv[1:] not in ([], ['--check']):
        sys.exit(__doc__)
    texto = escrever(*montar(ler_palavras()))
    if SAIDA.exists() and SAIDA.read_text(encoding='ascii') == texto:
        print('Fala Fácil: ordem em dia')
        return 0
    if sys.argv[1:]:
        print('Fala Fácil: a ordem mudou; rode python tools/ordem_fala_facil.py')
        return 1
    SAIDA.write_text(texto, encoding='ascii', newline='\n')
    print('Fala Fácil: ordem refeita em', SAIDA.relative_to(loc.RAIZ).as_posix())
    return 0


if __name__ == '__main__':
    sys.exit(main())
