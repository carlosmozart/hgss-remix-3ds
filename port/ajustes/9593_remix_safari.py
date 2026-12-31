#!/usr/bin/env python3
"""Remix 9593: Safari sem espera (opcao safari_now, desligada). Os objetos colocados numa area valem como depois de 250 dias.
O jogo soma dias a cada area e, com eles, multiplica os pontos dos objetos por ate 7. Com a opcao ligada o multiplicador e 7
desde o inicio. O contador do save nao muda, entao desligar volta ao ponto em que cada area estava.
PKHeX: todas as especies e niveis que os objetos trazem ja estao na tabela dele, que nao pede dias (docs/MUDANCAS.md).
Roda na decompilacao preparada ($C). Pode rodar de novo."""
import sys
from pathlib import Path

p = Path('src/unk_02097268.c')
s = p.read_text()
if 'REMIX 9593' not in s:
    for velho, novo in (
        ('static u8 getObjectLevelBoost(u8 days, u8 objectType) {\n', 'extern int P3DS_CfgInt(const char *key, int def); // REMIX 9593\nstatic u8 getObjectLevelBoost(u8 days, u8 objectType) {\n'),
        ('    areaLevel = areaSet->areaLevels[szArea->area_no] / 10;\n', '    areaLevel = P3DS_CfgInt("safari_now", 0) ? 25 : areaSet->areaLevels[szArea->area_no] / 10; // 25 = o maximo do jogo (250 dias)\n')):
        if s.count(velho) != 1:
            sys.exit(f'9593: esperava uma vez, achei {s.count(velho)}: {velho[:80]!r}')
        s = s.replace(velho, novo)
    p.write_text(s)
    print('9593: Safari sem espera')
