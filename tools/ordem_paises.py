#!/usr/bin/env python3
"""Põe em ordem alfabética portuguesa as listas de países e regiões (Geonet).

  python tools/ordem_paises.py            refaz port/ajustes/9589_remix_paises.json
  python tools/ordem_paises.py --check    só confere se o arquivo está em dia

O jogo guarda cada país e região como número, e a ordem fica no código: rode de novo e recompile sempre que mudar um
nome dos textos 0780 a 0798. Saves e trocas não mudam.
"""
import json
import sys

import localize_portuguese as loc
from ordem_fala_facil import chave

SAIDA = loc.RAIZ / 'port/ajustes/9589_remix_paises.json'


def montar() -> dict[str, list[int]]:
    """Por arquivo de texto, os números dos nomes na ordem em que devem aparecer (sem o 0, Nenhum)."""
    arquivos, ordem = loc.arquivos(), {}
    for banco in range(780, 799):
        nomes = loc.ler_ingles(arquivos[banco])
        for i, (_, _, texto) in loc.ler_catalogo(loc.CATALOGOS / f'{banco:04d}.txt')[1].items():
            nomes[i] = texto
        ordem[f'{banco:04d}'] = sorted(range(1, len(nomes)), key=lambda i: (chave(nomes[i]), i))
    return ordem


def main() -> int:
    sys.stdout.reconfigure(encoding='utf-8')
    if sys.argv[1:] not in ([], ['--check']):
        sys.exit(__doc__)
    texto = '{\n' + ',\n'.join(f' "{b}": {json.dumps(v)}' for b, v in montar().items()) + '\n}\n'
    if SAIDA.exists() and SAIDA.read_text(encoding='ascii') == texto:
        print('Países: ordem em dia')
        return 0
    if sys.argv[1:]:
        print('Países: a ordem mudou; rode python tools/ordem_paises.py')
        return 1
    SAIDA.write_text(texto, encoding='ascii', newline='\n')
    print('Países: ordem refeita em', SAIDA.relative_to(loc.RAIZ).as_posix())
    return 0


if __name__ == '__main__':
    sys.exit(main())
