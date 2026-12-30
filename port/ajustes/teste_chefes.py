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
eq.update({k: v for f in ('rocket', 'restantes', 'recrutas', 'telefone') for k, v in json.loads((R / f'port/ajustes/{f}_remix.json').read_text(encoding='utf-8')).items() if k[0] != '_' and 'equipe' in v})
assert len({v['id'] for v in eq.values()}) == len(eq)
rev = range(712, 728)
mais = json.loads(re.search(r'^REVANCHE = (.*)$', (R / 'port/ajustes/9570_remix_chefes.py').read_text(encoding='utf-8'), re.M)[1])  # niveis a mais no Dojo
ids = [v['id'] for v in eq.values()] + [*rev, 2, 265, 735]  # a 1a luta e a parceria com Silver nao mudam
assert all(tr[i]['type'] == 'TRTYPE_MON_ITEM_MOVES' and len(tr[i]['party']) == 6 for i in rev)


def mon(d, a, l, e, i, g): return f'{{{d},{a},{l},SPECIES_{e},ITEM_{i or "NONE"},{{{",".join("MOVE_" + x for x in g)}}},0}}'
def orig(i, mais=0): return [mon(m['difficulty'], 0, m['level'] + mais, m['species'][8:], m.get('item', 'ITEM_NONE')[5:], [x[5:] for x in m.get('moves', [])]) for m in tr[i]['party']]


treino = json.loads((R / 'port/ajustes/treino_remix.json').read_text(encoding='utf-8'))
assert all(len(treino.get(str(v['id']), v['equipe'])) == len(v['equipe']) for v in eq.values()) and all(len(treino[str(i)]) == len(tr[i]['party']) for i in rev)
assert all(sum(m[1:]) <= 510 and max(m[1:]) <= 252 for v in treino.values() for m in v)
novo = {v['id']: [mon(v['iv'], 0x20 if h else 0x10, l, e, i, g) for e, l, i, g, *h in v['equipe']] for v in eq.values()}
tab = lambda f: ',\n'.join('{%d,%d,{%s}}' % (i, len(f(i)), ','.join(f(i))) for i in ids)
lig = lambda i: novo.get(i) or [m.replace('SPECIES_DRAGONAIR', 'SPECIES_DRAGONITE') if i == 719 else m.replace('SPECIES_ONIX', 'SPECIES_STEELIX') if i == 720 else m for m in orig(i, mais[i - 712] if i in rev else 0)]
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
typedef struct{u32 pid;int iv,calc;u8 d[64];}Pokemon;
#define TRUE 1
#define OT_ID_RANDOM_NO_SHINY 2
void CreateMon(Pokemon*m,int s,int l,int iv,int t,s32 p,int o,int x){memset(m,0,sizeof*m);m->pid=p;m->iv=iv;}
void SetMonData(Pokemon*m,int a,void*v){m->d[a]=*(u8*)v;}
void CalcMonLevelAndStats(Pokemon*m){m->calc=1;}
''' + corpo('static void RemixCriar(Pokemon *mon, int species, int level, int iv, u32 personality, u32 trainerId, int pos)') + r'''
int main(void){int e=0;for(int o=0;o<2;o++){sRemixLigado=o;for(unsigned k=0;k<NELEMS(rom);k++){const Eq*c=o?&ligada[k]:&rom[k];
 Trainer t;struct{TRPOKE p[6];u32 fim;}b;memset(&b,0xEE,sizeof b);TrainerData_ReadTrData(c->id,&t);TrainerData_ReadTrPoke(c->id,b.p);
 int ruim=t.data.npoke!=c->n||t.data.trainerType!=3||memcmp(b.p,c->m,sizeof(c->m[0])*c->n)||b.fim!=0xEEEEEEEE||(o&&c->id==34&&t.data.aiFlags!=7)||(!o&&t.data.aiFlags!=5);
 if(ruim)printf("ERRO opcao=%d treinador %d\n",o,c->id);e+=ruim;}}
 // Nature, EVs e IVs: a Nature certa em qualquer sorteio, sem mexer no byte do sexo e da Habilidade.
 int n=0;for(unsigned k=0;k<NELEMS(sRemixTreino);k++)for(int i=0;i<6&&sRemixTreino[k].m[i].ev[0]+sRemixTreino[k].m[i].ev[1]+sRemixTreino[k].m[i].ev[3];i++){n++;for(u32 r=0;r<65536;r+=771){
  Pokemon m;u32 pid=(r<<8)+(r&255);sRemixLigado=1;RemixCriar(&m,1,50,7,pid,sRemixTreino[k].id,i);
  int ruim=m.pid%25!=sRemixTreino[k].m[i].nature||(m.pid&255)!=(pid&255)||m.iv!=31||!m.calc||memcmp(m.d+MON_DATA_HP_EV,sRemixTreino[k].m[i].ev,6);
  sRemixLigado=0;RemixCriar(&m,1,50,7,pid,sRemixTreino[k].id,i);ruim|=m.pid!=pid||m.iv!=7||m.calc;e+=ruim;}}
 sRemixLigado=1;Pokemon m;RemixCriar(&m,1,5,7,99,2,0);e+=m.pid!=99||m.iv!=7;
 printf("%d Pokemon com Nature, EVs e IVs conferidos\n",n);
 printf("%d treinadores, opcao 0 e 1: %d erros\n",(int)NELEMS(rom),e);return e!=0;}
'''
p = Path('/tmp/tchefes.c'); p.write_text(src)
r = subprocess.run(f'gcc -w -O1 -I{C}/src -I{C}/game-include {p} -o /tmp/tchefes && /tmp/tchefes', shell=True)
sys.exit(r.returncode)
