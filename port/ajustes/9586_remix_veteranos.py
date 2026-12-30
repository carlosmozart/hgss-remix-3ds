#!/usr/bin/env python3
"""Remix 9586: treinadores novos na Rota 28, no Monte Prata e na Caverna Cerulean (opcao veterans). Codigo em
9586_remix_veteranos.c, equipes e falas em veteranos.py. Depende do 9585 (personagens fora do save). Roda na decompilacao
preparada ($C). Pode rodar de novo."""
import shutil
import sys
from pathlib import Path


def aplicar(caminho, *trocas):
    s = open(caminho).read()
    if 'REMIX 9586' in s:
        return
    for a, novo in trocas:
        if s.count(a) != 1:
            sys.exit(f'9586: {caminho}: esperava 1, achei {s.count(a)}: {a!r}')
        s = s.replace(a, a + novo)
    open(caminho, 'w').write(s)
    print('9586: alterado', caminho)


if 'REMIX 9585' not in open('src/map_object.c').read():
    sys.exit('9586: falta o 9585, que tira do save os personagens criados')
for ext in ('.c', '.inc'):
    shutil.copyfile(Path(__file__).with_suffix(ext), 'src/remix_veteranos' + ext)

aplicar('src/field/field_control.c', ('    FieldInput_Clear(fieldInput);\n',
        '    { extern BOOL RemixVeteranosFala(FieldSystem *fs, u16 teclas); if (RemixVeteranosFala(fieldSystem, newKeys)) return; } // REMIX 9586\n'))
aplicar('src/field_system.c', ('        SS3DS_MobilePcStep(fieldSystem); /* SS3DS 0293 */\n',
        '        { extern void RemixVeteranosPasso(FieldSystem *fs); RemixVeteranosPasso(fieldSystem); } // REMIX 9586\n'))
aplicar('src/trainer_data.c',
        ('    battleSetup->battleType |= trainer.data.doubleBattle;\n    DestroyMsgData(msgData);\n',
         '    { extern void RemixLutaVeterano(BattleSetup *luta, enum HeapID heapID); RemixLutaVeterano(battleSetup, heapID); } // REMIX 9586\n'),
        ('    u16 rdbuf[3];\n    u32 trTblSize;\n    NARC *trTblNarc;\n',
         '    { extern BOOL RemixFalaVeterano(u32 qual, String *str); if (RemixFalaVeterano(msg_id, str)) return; } // REMIX 9586\n'))
