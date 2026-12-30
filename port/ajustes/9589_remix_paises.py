#!/usr/bin/env python3
"""HGSS Remix 9589: listas de paises e regioes (Geonet) em ordem alfabetica portuguesa, e nomes das caixas de batalha.

1. src/location_gmm_dat.c: cada lista ganha uma copia na ordem de 9589_remix_paises.json (tools/ordem_paises.py). O jogo
   usa a posicao na lista so para achar o numero do lugar, que nao muda. Sem os textos em portugues, vale a ordem original.
2. src/bg_window.c: AddTextWindowTopLeftCorner nao dizia a camada da janela, e o texto nitido do port lia o que estivesse
   na memoria; so uma parte do nome do Pokemon era reconhecida. Agora ela comeca "sem camada", como em InitWindow.
Roda na pasta da decompilacao preparada pelo port; pode repetir.
"""
import json
import re
import sys
from pathlib import Path

MARCA = '// HGSS Remix 9589'


def gravar(caminho, texto):
    Path(caminho).write_text(texto, encoding='utf-8', newline='\n')
    print('  alterado', caminho)


def paises():
    caminho = 'src/location_gmm_dat.c'
    s = Path(caminho).read_text(encoding='utf-8')
    if MARCA in s:
        return
    ordem = json.loads(Path(__file__).with_suffix('.json').read_text(encoding='ascii'))
    numeros = {n: int(v) for n, v in re.findall(r'#define\s+(\w+)\s+(\d+)', Path('game-include/constants/geonet_globe.h').read_text(encoding='utf-8'))}
    tabela = re.findall(r'\.gmm\s*=\s*NARC_msg_msg_(\d{4})_bin,\s*\.msgIds\s*=\s*(\w+),', s)
    if len(tabela) != 19 or {b for b, _ in tabela} != set(ordem):
        sys.exit('9589: tabela de paises diferente da esperada')
    novas, nomes = [], []
    for banco, lista in tabela:
        corpo = re.search(r'static const u8 ' + lista + r'\[(\d+)\] = \{(.*?)\};', s, re.S)
        if not corpo:
            sys.exit('9589: lista nao encontrada: ' + lista)
        itens = [numeros[x] for x in re.findall(r'\w+', corpo[2])]
        posicao = {n: i for i, n in enumerate(ordem[banco])}
        if len(set(itens)) != len(itens) or not set(itens) <= set(posicao):
            sys.exit('9589: lista inesperada: ' + lista)
        itens.sort(key=posicao.get)
        novas.append(f'static const u8 {lista}_Pt[{corpo[1]}] = {{ {", ".join(map(str, itens))} }};\n')
        nomes.append(lista + '_Pt')
    fim = 'const u8 *LocationGmmDatGetDistrictNameMsgIdsPtr(int index) {\n    GF_ASSERT(index < NELEMS(sLocationGmmDat));\n'
    if s.count(fim) != 1:
        sys.exit('9589: LocationGmmDatGetDistrictNameMsgIdsPtr nao encontrada')
    s = s.replace(fim, MARCA + '\n' + ''.join(novas) + 'static const u8 *const sRemixListas[19] = {\n    ' + ',\n    '.join(nomes) + ',\n};\n\n'
                  + 'extern int P3DS_RemixPortugues(void);\n\n' + fim
                  + '    if (P3DS_RemixPortugues()) {\n        return sRemixListas[index];\n    }\n')
    gravar(caminho, s)


def janela():
    caminho = 'src/bg_window.c'
    s = Path(caminho).read_text(encoding='utf-8')
    if MARCA in s:
        return
    ini = s.find('void AddTextWindowTopLeftCorner(')
    alvo = '        window->bgConfig = bgConfig;\n'
    onde = s.find(alvo, ini)
    if ini < 0 or not 0 < onde < s.find('\n}\n', ini):
        sys.exit('9589: AddTextWindowTopLeftCorner diferente da esperada')
    s = s[:onde] + f'        window->bgId = GF_BG_LYR_UNALLOC; {MARCA}\n' + s[onde:]
    gravar(caminho, s)


paises()
janela()
