#!/usr/bin/env python3
"""Remix 9570: equipes mais dificeis dos lideres, da Elite Four, de Lance, de Blue, do rival e de Red (docs/CHEFES.md).
Opcao boss_teams (desligada; 0 = equipes da ROM). Os dados vem de chefes_remix.json, que o compilar.sh copia
com o nome 9570_remix_chefes.json. A opcao e lida uma vez, quando a batalha comeca: mudar o menu no meio dela
nao mistura as duas equipes. As revanches dos lideres (712 a 727) sobem 10 niveis.
Roda na decompilacao preparada ($C). Pode rodar de novo."""
import json
import sys
from pathlib import Path

eq = json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))
eq = {k: v for k, v in eq.items() if k[0] != '_'}
# O rival tem tres versoes de cada equipe, conforme o inicial dele; Red tem uma (rival_remix.json, copiado do mesmo jeito).
for k, v in json.loads(Path(__file__).with_name('9570_remix_rival.json').read_text(encoding='utf-8')).items():
    if k[0] != '_':
        for i, id_ in enumerate(v['ids']):
            eq[f'{k}{i}'] = {'id': id_, 'iv': v['iv'], 'equipe': v['comum'] + v['inicial'][i:i + 1]}
h = ['// Gerado por 9570_remix_chefes.py. Nao editar.', '#include "constants/items.h"', '#include "constants/moves.h"', '#include "constants/species.h"', '']
for k, v in eq.items():
    if not 1 <= len(v['equipe']) <= 6 or v['iv'] > 255:
        sys.exit(f'9570: {k}: equipe invalida')
    h.append(f'static const TRPOKE_ITEM_CUSTMOVES sRemix_{k}[] = {{')
    for esp, nivel, item, golpes, *hab in v['equipe']:
        # A Habilidade vai sempre escrita: sem isso, o jogo repete a do Pokemon anterior da equipe.
        h.append(f'    {{ {v["iv"]}, {0x20 if hab else 0x10:#x}, {nivel}, SPECIES_{esp}, ITEM_{item or "NONE"}, {{ {", ".join("MOVE_" + g for g in golpes)} }}, 0 }},')
    h.append('};')
h += ['', 'static const struct { u16 id; u8 npoke; u8 ia; const TRPOKE_ITEM_CUSTMOVES *mons; } sRemixChefes[] = {']
h += [f'    {{ {v["id"]}, {len(v["equipe"])}, {v.get("ia", 0)}, sRemix_{k} }},' for k, v in eq.items()]
h += ['};', '']
Path('src/remix_chefes.h').write_text('\n'.join(h))

p = Path('src/trainer_data.c')
s = p.read_text()
if 'REMIX 9570' not in s:
    def troca(velho, novo):
        global s
        if s.count(velho) != 1:
            sys.exit(f'9570: esperava uma vez, achei {s.count(velho)}: {velho[:80]!r}')
        s = s.replace(velho, novo)
    troca('#include "save_misc_data.h"\n', '''#include "save_misc_data.h"
#include "remix_chefes.h" // REMIX 9570
extern int P3DS_CfgInt(const char *key, int def);
static int sRemixLigado;
static int RemixChefe(u32 idx) {
    int i;
    if (sRemixLigado) {
        for (i = 0; i < (int)NELEMS(sRemixChefes); i++) {
            if (sRemixChefes[i].id == idx) {
                return i;
            }
        }
    }
    return -1;
}
''')
    troca('    String *string;\n\n    msgData = NewMsgDataFromNarc(', '    String *string;\n\n    sRemixLigado = P3DS_CfgInt("boss_teams", 0) != 0;\n    msgData = NewMsgDataFromNarc(')
    troca('    ReadWholeNarcMemberByIdPair(dest, NARC_poketool_trainer_trdata, (s32)idx);\n', '''    int c = RemixChefe(idx);
    ReadWholeNarcMemberByIdPair(dest, NARC_poketool_trainer_trdata, (s32)idx);
    if (c >= 0) {
        dest->data.trainerType = TRTYPE_MON_ITEM_MOVES;
        dest->data.npoke = sRemixChefes[c].npoke;
        if (sRemixChefes[c].ia) {
            dest->data.aiFlags = sRemixChefes[c].ia;
        }
    }
''')
    troca('    ReadWholeNarcMemberByIdPair(dest, NARC_poketool_trainer_trpoke, (s32)idx);\n', '''    int c = RemixChefe(idx);
    int i;
    if (c >= 0) {
        for (i = 0; i < sRemixChefes[c].npoke; i++) {
            (&dest->species_item_moves)[i] = sRemixChefes[c].mons[i];
        }
        return;
    }
    ReadWholeNarcMemberByIdPair(dest, NARC_poketool_trainer_trpoke, (s32)idx);
    if (sRemixLigado && idx >= 712 && idx <= 727) { // revanches dos lideres, todas com 6
        for (i = 0; i < PARTY_SIZE; i++) {
            (&dest->species_item_moves)[i].level += 10;
        }
    }
''')
    p.write_text(s)
print(f'9570: {len(eq)} equipes')
