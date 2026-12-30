#!/usr/bin/env python3
"""Remix 9570: equipes mais dificeis dos lideres, da Elite Four, de Lance, de Blue, do rival, de Red
da Equipe Rocket, de Eusine, das Kimono Girls, dos recrutas e dos treinadores de ginasio e de rota (docs/CHEFES.md).
Opcao boss_teams (desligada; 0 = equipes da ROM). Os dados vem de chefes_remix.json, que o compilar.sh copia
com o nome 9570_remix_chefes.json. A opcao e lida uma vez, quando a batalha comeca: mudar o menu no meio dela
nao mistura as duas equipes. As revanches dos lideres no Dojo (712 a 727) sobem de 10 a 16 niveis (REVANCHE), e a ultima
revanche por telefone de cada treinador vai a 66 a 72 (telefone.py).
Roda na decompilacao preparada ($C). Pode rodar de novo."""
import json
import re
import sys
from pathlib import Path

eq = json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))
eq = {k: v for k, v in eq.items() if k[0] != '_'}
# O rival tem tres versoes de cada equipe, conforme o inicial dele; Red tem uma (rival_remix.json, copiado do mesmo jeito).
for k, v in json.loads(Path(__file__).with_name('9570_remix_rival.json').read_text(encoding='utf-8')).items():
    if k[0] != '_':
        for i, id_ in enumerate(v['ids']):
            eq[f'{k}{i}'] = {'id': id_, 'iv': v['iv'], 'equipe': v['comum'] + v['inicial'][i:i + 1]}
eq.update({k: v for f in ('rocket', 'restantes', 'recrutas', 'telefone') for k, v in json.loads(Path(__file__).with_name(f'9570_remix_{f}.json').read_text(encoding='utf-8')).items() if k[0] != '_' and 'equipe' in v})
h = ['// Gerado por 9570_remix_chefes.py. Nao editar.', '#include "constants/items.h"', '#include "constants/moves.h"', '#include "constants/pokemon.h"', '#include "constants/species.h"', '']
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
# Niveis a mais nas revanches do Dojo, de Falkner (712) a Blue (727): os lideres chegam a 72 a 75, e Blue fica no 82.
REVANCHE = [16, 16, 15, 15, 14, 13, 14, 14, 13, 14, 14, 14, 15, 14, 13, 10]
h += [f'static const u8 sRemixRevanche[16] = {{ {", ".join(map(str, REVANCHE))} }};', '']
# Nature e EVs (PS, Ataque, Defesa, Velocidade, Ataque Esp., Defesa Esp.) de todos os chefes: treino_chefes.py.
tr = json.loads(Path(__file__).with_name('9570_remix_treino.json').read_text(encoding='utf-8'))
h += ['static const struct { u16 id; struct { u8 nature, ev[6]; } m[6]; } sRemixTreino[] = {']
h += [f'    {{ {k}, {{ {", ".join("{ NATURE_%s, { %s } }" % (n, ", ".join(map(str, ev))) for n, *ev in v)} }} }},' for k, v in tr.items()]
h += ['};', '']
for v in eq.values():
    if len(tr.get(str(v['id']), v['equipe'])) != len(v['equipe']):  # os recrutas nao tem treino
        sys.exit(f'9570: treino_remix.json nao combina com o treinador {v["id"]}; rode treino_chefes.py')
Path('src/remix_chefes.h').write_text('\n'.join(h))

p = Path('src/trainer_data.c')
s = p.read_text()


def troca(velho, novo):
    global s
    if s.count(velho) != 1:
        sys.exit(f'9570: esperava uma vez, achei {s.count(velho)}: {velho[:80]!r}')
    s = s.replace(velho, novo)


if 'REMIX 9570' not in s:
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
            if ((&dest->species_item_moves)[i].species == SPECIES_DRAGONAIR && (&dest->species_item_moves)[i].level >= 55) {
                (&dest->species_item_moves)[i].species = SPECIES_DRAGONITE;
            }
            if ((&dest->species_item_moves)[i].species == SPECIES_ONIX) { // regra do 36: evolui por troca
                (&dest->species_item_moves)[i].species = SPECIES_STEELIX;
            }
        }
    }
''')
if 'SPECIES_DRAGONITE' not in s:  # arvore de uma compilacao anterior, sem a evolucao da revanche da Clair
    troca('            (&dest->species_item_moves)[i].level += 10;\n', '''            (&dest->species_item_moves)[i].level += 10;
            if ((&dest->species_item_moves)[i].species == SPECIES_DRAGONAIR && (&dest->species_item_moves)[i].level >= 55) {
                (&dest->species_item_moves)[i].species = SPECIES_DRAGONITE;
            }
            if ((&dest->species_item_moves)[i].species == SPECIES_ONIX) { // regra do 36: evolui por troca
                (&dest->species_item_moves)[i].species = SPECIES_STEELIX;
            }
''')
if 'SPECIES_STEELIX' not in s:  # idem, sem a do Onix da revanche do Brock
    troca('            (&dest->species_item_moves)[i].level += 10;\n', '''            (&dest->species_item_moves)[i].level += 10;
            if ((&dest->species_item_moves)[i].species == SPECIES_ONIX) { // regra do 36: evolui por troca
                (&dest->species_item_moves)[i].species = SPECIES_STEELIX;
            }
''')
if 'RemixCriar' not in s:  # separado: a arvore pode vir de uma compilacao anterior
    # Nature, EVs e IVs dos chefes. A personalidade muda de 256 em 256: o sexo e a Habilidade (byte baixo) ficam.
    antes = s.count('            CreateMon(mon, species, ')
    s = re.sub(r'            CreateMon\(mon, species, (\w+)\[i\]\.level, iv, TRUE, \(s32\)personality, OT_ID_RANDOM_NO_SHINY, 0\);\n',
               r'            RemixCriar(mon, species, \1[i].level, iv, personality, enemies->trainerId[partyIndex], i);\n', s)
    if antes != 4 or s.count('            RemixCriar(') != 4:
        sys.exit(f'9570: esperava 4 CreateMon, achei {antes}')
    troca('void CreateNPCTrainerParty(BattleSetup *enemies, int partyIndex, enum HeapID heapID) {\n', """static void RemixCriar(Pokemon *mon, int species, int level, int iv, u32 personality, u32 trainerId, int pos) {
    int t, j;
    for (t = 0; sRemixLigado && t < (int)NELEMS(sRemixTreino); t++) {
        if (sRemixTreino[t].id == trainerId) {
            while (personality % 25 != sRemixTreino[t].m[pos].nature) {
                personality += 0x100;
            }
            CreateMon(mon, species, level, 31, TRUE, (s32)personality, OT_ID_RANDOM_NO_SHINY, 0);
            for (j = 0; j < 6; j++) {
                SetMonData(mon, MON_DATA_HP_EV + j, (void *)&sRemixTreino[t].m[pos].ev[j]);
            }
            if (trainerId == 712 && species == SPECIES_PELIPPER) { // Hidden Power do tipo Eletrico, poder 70
                u8 par = 30;
                SetMonData(mon, MON_DATA_SPATK_IV, &par);
            }
            CalcMonLevelAndStats(mon);
            return;
        }
    }
    CreateMon(mon, species, level, iv, TRUE, (s32)personality, OT_ID_RANDOM_NO_SHINY, 0);
}

void CreateNPCTrainerParty(BattleSetup *enemies, int partyIndex, enum HeapID heapID) {
""")
if s.count('.level += 10;') == 1:  # arvore nova ou de uma compilacao anterior, com 10 niveis para todos
    troca('.level += 10;', '.level += sRemixRevanche[idx - 712];')
p.write_text(s)
print(f'9570: {len(eq)} equipes')
