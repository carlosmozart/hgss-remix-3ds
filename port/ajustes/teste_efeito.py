#!/usr/bin/env python3
"""Confere, em C no computador, o aviso de efetividade do gancho 9571 com casos de resposta conhecida."""
import re,subprocess,sys
from pathlib import Path
C=Path.home()/'hgss/port/pspoke/.work/tree/test_out/soulsilver-native-core'
s=(C/'src/battle/overlay_12_0224E4FC.c').read_text()
def bloco(ini,fim='\n}\n'):
    i=s.index(ini); return s[i:s.index(fim,i)+len(fim)]
tabela=bloco('static const u8 sTypeEffectiveness[][3] = {','};\n'); sons=bloco('static u16 sSoundMoves[] = {','};\n')
c=r'''
#include <stdio.h>
#include <string.h>
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned u32; typedef int BOOL;
#define TRUE 1
#define FALSE 0
#define NELEMS(a) (sizeof(a)/sizeof *(a))
#include "constants/moves.h"
#include "constants/abilities.h"
#include "constants/pokemon.h"
enum{HOLD_EFFECT_SPEED_DOWN_GROUNDED=106,MOVE_EFFECT_FLAG_INGRAIN=1<<10,MOVE_EFFECT_FLAG_MIRACLE_EYE=1<<22,FIELD_CONDITION_GRAVITY=7<<12,STATUS2_FORESIGHT=1<<29};
enum{TYPETABLE_ATTACKER,TYPETABLE_DEFENDER,TYPETABLE_EFFECT};
enum{BMON_DATA_TYPE_1,BMON_DATA_TYPE_2};
typedef struct{int hp,species,form,ability,type1,type2,status2,moveEffectFlags,item;struct{int magnetRiseTurns;}unk88;}BattleMon;
typedef struct{BattleMon battleMons[4];int fieldCondition;struct{int roostFlag;}turnData[4];struct{struct{int power,type;}moveData[500];}trainerAIData;}BattleContext; typedef int BattleSystem;
int aviso=2,ph,h1,h2,nova; int P3DS_CfgInt(const char*k,int d){return !strcmp(k,"hp_type")?ph:aviso;} int RemixNaoVista(u16 e){return nova;}
int GetBattlerAbility(BattleContext*c,int b){return c->battleMons[b].ability;} int GetBattlerHeldItemEffect(BattleContext*c,int b){return c->battleMons[b].item;}
int GetBattlerVar(BattleContext*c,int b,int v,void*p){return v?c->battleMons[b].type2:c->battleMons[b].type1;}
int GetMonBaseStat_HandleAlternateForm(int e,int f,int s){return s==BASE_ABILITY_1?h1:h2;} int GetDynamicMoveType(BattleSystem*b,BattleContext*c,int a,int g){return 0;}
'''+tabela+sons+bloco('BOOL ov12_02251C74(BattleContext *ctx')+s[s.index('int RemixEfeito('):]+r'''
int main(){int ruim=0,n=0;
#define T(nome,esp,golpe,tp,po,ab,a1,a2,t1,t2,mais) {BattleContext c;memset(&c,0,sizeof c);aviso=2;nova=0;h1=a1;h2=a2;BattleMon*eu=&c.battleMons[0],*al=&c.battleMons[1];(void)eu;al->hp=9;al->ability=ab;al->type1=TYPE_##t1;al->type2=TYPE_##t2;c.trainerAIData.moveData[golpe].power=po;c.trainerAIData.moveData[golpe].type=TYPE_##tp;mais;int r=RemixEfeito(0,&c,0,1,golpe);n++;if(r!=(esp)){ruim++;printf("ERRO %s: %d, esperava %d\n",nome,r,esp);}}
T("neutro",4,MOVE_SURF,WATER,95,0,0,0,NORMAL,NORMAL,)
T("x4",16,MOVE_SURF,WATER,95,0,0,0,ROCK,GROUND,)
T("x1/4",1,MOVE_SURF,WATER,95,0,0,0,WATER,DRAGON,)
T("x2 e x1/2",4,MOVE_SURF,WATER,95,0,0,0,FIRE,GRASS,)
T("sem efeito",0,MOVE_TACKLE,NORMAL,35,0,0,0,GHOST,POISON,)
T("Previsao",4,MOVE_TACKLE,NORMAL,35,0,0,0,GHOST,POISON,al->status2=STATUS2_FORESIGHT)
T("Scrappy",4,MOVE_TACKLE,NORMAL,35,0,0,0,GHOST,POISON,eu->ability=ABILITY_SCRAPPY)
T("golpe de estado",-1,MOVE_GROWL,NORMAL,0,0,0,0,NORMAL,NORMAL,)
T("Levitate sabida",0,MOVE_EARTHQUAKE,GROUND,100,ABILITY_LEVITATE,ABILITY_LEVITATE,0,GHOST,POISON,)
T("Levitate escondida",8,MOVE_EARTHQUAKE,GROUND,100,ABILITY_LEVITATE,ABILITY_LEVITATE,ABILITY_HEATPROOF,STEEL,PSYCHIC,)
T("Levitate trocada",0,MOVE_EARTHQUAKE,GROUND,100,ABILITY_LEVITATE,ABILITY_OVERGROW,ABILITY_BLAZE,STEEL,PSYCHIC,)
T("Mold Breaker",8,MOVE_EARTHQUAKE,GROUND,100,ABILITY_LEVITATE,ABILITY_LEVITATE,0,GHOST,POISON,eu->ability=ABILITY_MOLD_BREAKER)
T("Magnet Rise",0,MOVE_EARTHQUAKE,GROUND,100,0,1,0,STEEL,STEEL,al->unk88.magnetRiseTurns=3)
T("Gravidade em voador",4,MOVE_EARTHQUAKE,GROUND,100,0,0,0,NORMAL,FLYING,c.fieldCondition=1<<12)
T("Volt Absorb",0,MOVE_THUNDERBOLT,ELECTRIC,95,ABILITY_VOLT_ABSORB,ABILITY_VOLT_ABSORB,0,ELECTRIC,ELECTRIC,)
T("Flash Fire escondida",4,MOVE_FLAMETHROWER,FIRE,95,ABILITY_FLASH_FIRE,ABILITY_INTIMIDATE,ABILITY_FLASH_FIRE,NORMAL,NORMAL,)
T("Wonder Guard neutro",0,MOVE_SURF,WATER,95,ABILITY_WONDER_GUARD,ABILITY_WONDER_GUARD,0,BUG,GHOST,)
T("Wonder Guard x2",8,MOVE_FLAMETHROWER,FIRE,95,ABILITY_WONDER_GUARD,ABILITY_WONDER_GUARD,0,BUG,GHOST,)
T("dano fixo",-1,MOVE_SEISMIC_TOSS,FIGHTING,1,0,0,0,NORMAL,NORMAL,)
T("dano fixo sem efeito",0,MOVE_SEISMIC_TOSS,FIGHTING,1,0,0,0,GHOST,POISON,)
T("Sturdy",0,MOVE_FISSURE,GROUND,1,ABILITY_STURDY,ABILITY_STURDY,0,STEEL,STEEL,)
T("Soundproof",0,MOVE_HYPER_VOICE,NORMAL,90,ABILITY_SOUNDPROOF,ABILITY_SOUNDPROOF,0,NORMAL,NORMAL,)
T("Normalize",0,MOVE_SURF,WATER,95,0,0,0,GHOST,GHOST,eu->ability=ABILITY_NORMALIZE)
T("Poder Oculto sem a opcao",-1,MOVE_HIDDEN_POWER,NORMAL,1,0,0,0,NORMAL,NORMAL,)
T("Bide",-1,MOVE_BIDE,NORMAL,1,0,0,0,NORMAL,NORMAL,)
T("nunca vista",-1,MOVE_SURF,WATER,95,0,0,0,FIRE,FIRE,(aviso=1,nova=1))
T("ja vista",8,MOVE_SURF,WATER,95,0,0,0,FIRE,FIRE,aviso=1)
T("nunca vista, Sempre",8,MOVE_SURF,WATER,95,0,0,0,FIRE,FIRE,nova=1)
T("desligado",-1,MOVE_SURF,WATER,95,0,0,0,FIRE,FIRE,aviso=0)
T("desmaiado",-1,MOVE_SURF,WATER,95,0,0,0,FIRE,FIRE,al->hp=0)
printf("efeito: %d casos, %d erros\n",n,ruim);return ruim!=0;}'''
Path('/tmp/te.c').write_text(c); sys.exit(subprocess.run(f'gcc -w -O1 -fsanitize=address,undefined -I{C}/game-include /tmp/te.c -o /tmp/te && /tmp/te',shell=True).returncode)
