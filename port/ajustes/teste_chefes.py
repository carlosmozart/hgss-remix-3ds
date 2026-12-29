#!/usr/bin/env python3
"""Confere, em C no computador, o ajuste 9570 com o trainer_data.c ja alterado: as equipes que o jogo le, com a
opcao desligada (iguais as da ROM) e ligada (iguais a chefes_remix.json), e as revanches. Rodar no Ubuntu."""
import json, re, subprocess, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]
C = Path.home() / 'hgss/port/pspoke/.work/tree/test_out/soulsilver-native-core'
s = (C / 'src/trainer_data.c').read_text()
corpo = lambda ass: s[s.index(ass + ' {'):s.index('\n}\n', s.index(ass + ' {')) + 3]
inc = s[s.index('static int sRemixLigado;'):s.index('void CreateNPCTrainerParty')]
assert s.index('sRemixLigado = P3DS_CfgInt("boss_teams", 0) != 0;') < s.index('TrainerData_ReadTrData(battleSetup->trainerId[i]')
h = (C / 'game-include/trainer_data.h').read_text()
tipos = h[h.index('typedef struct TrainerMonSpecies {'):h.index('typedef struct BattleSetup')]
tr = json.loads((R / 'files/poketool/trainer/trainers.json').read_text(encoding='utf-8'))['trainers']
eq = {k: v for k, v in json.loads((R / 'port/ajustes/chefes_remix.json').read_text(encoding='utf-8')).items() if k[0] != '_'}
for k, v in json.loads((R / 'port/ajustes/rival_remix.json').read_text(encoding='utf-8')).items():
    if k[0] != '_':
        for i, id_ in enumerate(v['ids']): eq[f'{k}{i}'] = {'id': id_, 'iv': v['iv'], 'equipe': v['comum'] + v['inicial'][i:i + 1]}
assert len({v['id'] for v in eq.values()}) == len(eq)
rev = range(712, 728)
ids = [v['id'] for v in eq.values()] + [*rev, 701, 2, 265, 735]  # a 1a luta e a parceria com Silver nao mudam
assert all(tr[i]['type'] == 'TRTYPE_MON_ITEM_MOVES' and len(tr[i]['party']) == 6 for i in rev)


def mon(d, a, l, e, i, g): return f'{{{d},{a},{l},SPECIES_{e},ITEM_{i or "NONE"},{{{",".join("MOVE_" + x for x in g)}}},0}}'
def orig(i, mais=0): return [mon(m['difficulty'], 0, m['level'] + mais, m['species'][8:], m.get('item', 'ITEM_NONE')[5:], [x[5:] for x in m.get('moves', [])]) for m in tr[i]['party']]


novo = {v['id']: [mon(v['iv'], 0x20 if h else 0x10, l, e, i, g) for e, l, i, g, *h in v['equipe']] for v in eq.values()}
tab = lambda f: ',\n'.join('{%d,%d,{%s}}' % (i, len(f(i)), ','.join(f(i))) for i in ids)
lig = lambda i: novo.get(i) or orig(i, 10 if i in rev else 0)
src = r'''
#include <stdio.h>
#include <string.h>
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned u32; typedef int s32;
#define MAX_MON_MOVES 4
#define PLAYER_NAME_LENGTH 7
#define PARTY_SIZE 6
#define TRTYPE_MON_ITEM_MOVES 3
#define NELEMS(a) (sizeof(a)/sizeof(*(a)))
#define NARC_poketool_trainer_trdata 1
#define NARC_poketool_trainer_trpoke 2
typedef struct{u16 a[4];}MailMessage;
''' + tipos + r'''
#include "remix_chefes.h"
typedef struct{int id,n;TRPOKE_ITEM_CUSTMOVES m[6];}Eq;
static const Eq rom[]={''' + tab(orig) + '},\nligada[]={' + tab(lig) + r'''};
static const Eq*acha(const Eq*t,int id){for(;t->id!=id;t++);return t;}
void ReadWholeNarcMemberByIdPair(void*d,int n,s32 id){const Eq*e=acha(rom,id);
 if(n==1){TrainerData*t=d;memset(t,0,sizeof*t);t->trainerType=3;t->npoke=e->n;t->aiFlags=5;}else memcpy(d,e->m,sizeof(e->m[0])*e->n);}
''' + inc.replace('#include', '//') + corpo('void TrainerData_ReadTrData(u32 idx, Trainer *dest)') + corpo('void TrainerData_ReadTrPoke(u32 idx, TRPOKE *dest)') + r'''
int main(void){int e=0;for(int o=0;o<2;o++){sRemixLigado=o;for(unsigned k=0;k<NELEMS(rom);k++){const Eq*c=o?&ligada[k]:&rom[k];
 Trainer t;struct{TRPOKE p[6];u32 fim;}b;memset(&b,0xEE,sizeof b);TrainerData_ReadTrData(c->id,&t);TrainerData_ReadTrPoke(c->id,b.p);
 int ruim=t.data.npoke!=c->n||t.data.trainerType!=3||memcmp(b.p,c->m,sizeof(c->m[0])*c->n)||b.fim!=0xEEEEEEEE||(o&&c->id==34&&t.data.aiFlags!=7)||(!o&&t.data.aiFlags!=5);
 if(ruim)printf("ERRO opcao=%d treinador %d\n",o,c->id);e+=ruim;}}
 printf("%d treinadores, opcao 0 e 1: %d erros\n",(int)NELEMS(rom),e);return e!=0;}
'''
p = Path('/tmp/tchefes.c'); p.write_text(src)
r = subprocess.run(f'gcc -w -O1 -I{C}/src -I{C}/game-include {p} -o /tmp/tchefes && /tmp/tchefes', shell=True)
sys.exit(r.returncode)
