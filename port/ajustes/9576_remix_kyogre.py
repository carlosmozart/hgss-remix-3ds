#!/usr/bin/env python3
"""Remix 9576: missao do Kyogre, com a Dalva (opcao kyogre_quest). Codigo em 9576_remix_kyogre.c, falas em
missoes_textos.py. Precisa do 9585 na mesma montagem (personagens fora do save). Roda na decompilacao preparada ($C)."""
import shutil
import sys
from pathlib import Path

AQUI = Path(__file__).resolve()


def aplicar(caminho, *trocas):
    s = open(caminho).read()
    if 'REMIX 9576' in s:
        return
    for a, novo in trocas:
        if s.count(a) != 1:
            sys.exit(f'9576: {caminho}: esperava 1, achei {s.count(a)}: {a!r}')
        s = s.replace(a, a + novo)
    open(caminho, 'w', newline='\n').write(s)
    print('9576: alterado', caminho)


if not AQUI.with_name('9585_remix_eventos.py').exists():
    sys.exit('9576: falta o 9585, que tira do save os personagens criados')
shutil.copyfile(AQUI.with_name('9574_remix_conversa.inc'), 'src/remix_conversa.inc')
for ext in ('.c', '.inc'):
    shutil.copyfile(AQUI.with_suffix(ext), 'src/remix_kyogre' + ext)

aplicar('src/field/field_control.c', ('    FieldInput_Clear(fieldInput);\n',
        '    { extern BOOL RemixKyogreFala(FieldSystem *fs, u16 teclas); if (RemixKyogreFala(fieldSystem, newKeys)) return; } // REMIX 9576\n'))
aplicar('src/field_system.c', ('        SS3DS_MobilePcStep(fieldSystem); /* SS3DS 0293 */\n',
        '        { extern void RemixKyogrePasso(FieldSystem *fs); RemixKyogrePasso(fieldSystem); } // REMIX 9576\n'))
aplicar('src/trainer_data.c',
        ('    battleSetup->battleType |= trainer.data.doubleBattle;\n    DestroyMsgData(msgData);\n',
         '    { extern void RemixLutaKyogre(BattleSetup *luta, enum HeapID heapID); RemixLutaKyogre(battleSetup, heapID); } // REMIX 9576\n'),
        ('    u16 rdbuf[3];\n    u32 trTblSize;\n    NARC *trTblNarc;\n',
         '    { extern BOOL RemixFalaKyogre(u32 qual, String *str); if (RemixFalaKyogre(msg_id, str)) return; } // REMIX 9576\n'))
