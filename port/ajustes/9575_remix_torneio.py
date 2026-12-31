#!/usr/bin/env python3
"""Remix 9575: Torneio dos Lideres no Dojo de Saffron (opcao leader_cup). Codigo em 9575_remix_torneio.c, falas em
missoes_textos.py. Depende do 9570 (equipes e niveis das revanches). Roda na decompilacao preparada ($C)."""
import shutil
import sys
from pathlib import Path

AQUI = Path(__file__).resolve()


def aplicar(caminho, *trocas):
    s = open(caminho).read()
    if 'REMIX 9575' in s:
        return
    for a, novo in trocas:
        if s.count(a) != 1:
            sys.exit(f'9575: {caminho}: esperava 1, achei {s.count(a)}: {a!r}')
        s = s.replace(a, a + novo)
    open(caminho, 'w', newline='\n').write(s)
    print('9575: alterado', caminho)


if 'REMIX 9570' not in open('src/trainer_data.c').read():
    sys.exit('9575: falta o 9570, com as equipes das revanches')
shutil.copyfile(AQUI.with_name('9574_remix_conversa.inc'), 'src/remix_conversa.inc')
for ext in ('.c', '.inc'):
    shutil.copyfile(AQUI.with_suffix(ext), 'src/remix_torneio' + ext)

aplicar('src/field/field_control.c', ('    FieldInput_Clear(fieldInput);\n',
        '    { extern BOOL RemixTorneioFala(FieldSystem *fs, u16 teclas); if (RemixTorneioFala(fieldSystem, newKeys)) return; } // REMIX 9575\n'))
aplicar('src/trainer_data.c', ('    sRemixLigado = P3DS_CfgInt("boss_teams", 0) != 0;\n',
        '    { extern int RemixTorneioAtivo(void); if (RemixTorneioAtivo()) sRemixLigado = 1; } // REMIX 9575\n'))
