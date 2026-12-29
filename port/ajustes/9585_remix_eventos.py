#!/usr/bin/env python3
"""Remix 9585: Pokemon de evento por missoes e os Regis por troca (opcao event_mons). Codigo em 9585_remix_eventos.c, falas em
eventos_textos.py. Roda na decompilacao preparada ($C). Pode rodar de novo."""
import shutil
import sys
from pathlib import Path


def aplicar(caminho, velho, novo):
    s = open(caminho).read()
    if 'REMIX 9585' in s:
        return
    if s.count(velho) != 1 or 'REMIX 9585' not in novo:
        sys.exit(f'9585: {caminho}: esperava 1, achei {s.count(velho)}: {velho!r}')
    open(caminho, 'w').write(s.replace(velho, novo))
    print('9585: alterado', caminho)


for ext in ('.c', '.inc'):
    shutil.copyfile(Path(__file__).with_suffix(ext), 'src/remix_eventos' + ext)

a = '    FieldInput_Clear(fieldInput);\n'
aplicar('src/field/field_control.c', a, a + '    { extern BOOL RemixEventosFala(FieldSystem *fs, u16 teclas); if (RemixEventosFala(fieldSystem, newKeys)) return; } // REMIX 9585\n')
a = '        SS3DS_MobilePcStep(fieldSystem); /* SS3DS 0293 */\n'
aplicar('src/field_system.c', a, a + '        { extern void RemixEventosPasso(FieldSystem *fs); RemixEventosPasso(fieldSystem); } // REMIX 9585\n')
a = '        if (MapObject_GetID(object) == 0xF1 ||'
aplicar('src/map_object.c', a, '        if (MapObject_GetID(object) >= 0xC0 && MapObject_GetID(object) < 0xF0) continue; // REMIX 9585: personagens das missoes\n' + a)
a = '    battleSetup->battleType |= trainer.data.doubleBattle;\n    DestroyMsgData(msgData);\n'
aplicar('src/trainer_data.c', a, a + '    { extern void RemixLutaRegi(BattleSetup *luta, enum HeapID heapID); RemixLutaRegi(battleSetup, heapID); } // REMIX 9585\n')
