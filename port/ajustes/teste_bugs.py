#!/usr/bin/env python3
"""Confere, em C no computador, as correcoes do ajuste 9560 com o codigo do jogo ja alterado.
Cada caso roda com bug_fixes desligado (como no original) e ligado."""
import re, subprocess, sys
from pathlib import Path
T = Path.home() / 'hgss/port/pspoke/.work/tree/test_out'
C = T / 'soulsilver-native-core/src'


def corpo(s, ass):  # as funcoes do jogo terminam com a chave na primeira coluna
    i = s.index(ass + ' {')
    return s[i:s.index('\n}\n', i) + 3]


def f(src, ass):
    return corpo((C / src).read_text(), ass)


def roda(nome, texto, extra=''):
    p = Path('/tmp') / nome
    p.with_suffix('.c').write_text(texto)
    r = subprocess.run(f'gcc -w -O1 {extra} {p}.c -o {p} && {p}', shell=True)
    if r.returncode:
        sys.exit(f'{nome}: falhou')


cmd, util = 'battle/battle_command.c', 'battle/overlay_12_0224E4FC.c'
s = (C / cmd).read_text()
i = s.index('case ITEM_HEAVY_BALL: {'); heavy = s[s.index('if (weight >= 4096)', i):s.index('            break;', i)]
s = (C / 'battle/battle_controller_player.c').read_text()
i = s.index('if ((ctx->battleMons[battlerId].status2 & STATUS2_RAGE) && GetBattlerSelectedMove'); i = s.index('{', i) + 1
rage = s[i:s.index('\n                }\n', i)]
roda('tb1', r'''
#include <stdio.h>
#include <stdlib.h>
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned u32; typedef int s32; typedef int BOOL;
#define TRUE 1
#define FALSE 0
#define GF_ASSERT(x) do{if(!(x)){printf("ASSERT %s\n",#x);exit(1);}}while(0)
static int lig, erros; int P3DS_CfgInt(const char*k,int d){return lig;}
#define V(nome, valor, certo) do{int v_=(valor),c_=(certo);printf("%-52s opcao=%d: %d%s\n",nome,lig,v_,v_==c_?"":"  <-- ERRADO");erros+=v_!=c_;}while(0)
struct IGT{u16 hours;u8 minutes,seconds;};
typedef struct{u16 v[2];}SaveVarsFlags; enum{VAR_LOTO_NUMBER_LO,VAR_LOTO_NUMBER_HI};
void SetScriptVar(SaveVarsFlags*s,int a,u16 x){s->v[a]=x;} u16 GetScriptVar(SaveVarsFlags*s,int a){return s->v[a];}
#define BUGFIX_IGT_MAX
#define BUGFIX_LOTO_NUMBER_HI
enum{ITEM_GROWTH_MULCH=95,ITEM_ROOT_FOSSIL=99};
#define STATUS2_RAGE (1<<23)
#define STATUS2_TRANSFORM (1<<21)
#define BATTLE_STATUS_CHARGE_MOVE_HIT 0x200
enum{OPCODE_SUB_TO_ZERO=18,BSCRIPT_VAR_FIELD_CONDITION=7,BATTLE_SUBSCRIPT_PURSUIT=153,BATTLE_SUBSCRIPT_ABILITY_FORBIDS_STATUS=221,BATTLE_SUBSCRIPT_USE_STATUS_RECOVERY=268};
enum{MOVE_EFFECT_BIDE=26,MOVE_EFFECT_CHARGE_TURN_HIGH_CRIT=39,MOVE_EFFECT_CHARGE_TURN_HIGH_CRIT_FLINCH=75,MOVE_EFFECT_CHARGE_TURN_DEF_UP=145,MOVE_EFFECT_151=151,MOVE_EFFECT_FLY=155,MOVE_EFFECT_DIVE=255,MOVE_EFFECT_DIG=256,MOVE_EFFECT_BOUNCE=263,MOVE_EFFECT_FLINCH_BURN_HIT=273};
typedef struct{struct{int status,status2;}battleMons[4];int scriptFileId,msgTemp,battleStatus,fieldCondition,tempData;struct{struct{int effect;}moveData[4];}trainerAIData;int prog[3],pos;}BattleContext; typedef void BattleSystem;
void BattleScriptIncrementPointer(BattleContext*c,int n){} int BattleScriptReadWord(BattleContext*c){return c->prog[c->pos++];}
void*BattleScriptGetVarPointer(BattleSystem*b,BattleContext*c,int v){return v==7?&c->fieldCondition:&c->tempData;}
u32 MaskOfFlagNo(int n){return 1u<<n;}
''' + f('igt.c', 'void AddIGTSeconds(struct IGT *igt, u32 seconds_to_add)') + f('sys_vars.c', 'void Save_VarsFlags_SetLotoId(SaveVarsFlags *state, u32 id)').replace('#else', '#else') + f('sys_vars.c', 'u32 Save_VarsFlags_GetLotoId(SaveVarsFlags *state)')
     + f('berry_pots_app.c', 'static BOOL ItemIdIsMulch(u16 itemId)') + f(util, 'static int ov12_02258440(BattleContext *ctx, int moveNo)') + f(cmd, 'static BOOL RemixKeepStatusIcon(BattleContext *ctx, int battlerId)')
     + f(cmd, 'BOOL BtlCmd_UpdateVar2(BattleSystem *battleSystem, BattleContext *ctx)') + r'''
int bola(int weight,int catchRate){''' + heavy + r'''return catchRate;}
int furia(int st){BattleContext c={0},*ctx=&c;int battlerId=0;c.battleMons[0].status2=st;''' + rage + r'''return c.battleMons[0].status2;}
int main(){
 struct IGT t={998,59,59};AddIGTSeconds(&t,1);V("tempo: 998:59:59 + 1 s, minutos",t.hours*100+t.minutes,99900);
 t=(struct IGT){999,59,58};AddIGTSeconds(&t,5);V("tempo: para em 999:59:59",t.hours*100+t.seconds,99959);
 SaveVarsFlags g={{0,0}};Save_VarsFlags_SetLotoId(&g,0x12345678);V("loteria: volta o numero inteiro",Save_VarsFlags_GetLotoId(&g),0x12345678);
 V("adubo: 95 a 98 sim, 99 (fossil) nao",ItemIdIsMulch(94)*100000+ItemIdIsMulch(95)*1000+ItemIdIsMulch(98)*10+ItemIdIsMulch(99),1010);
 for(lig=0;lig<2;lig++){BattleContext c={0};
  V("Heavy Ball: taxa 45, 50 kg",bola(500,45),25);V("Heavy Ball: taxa 45, 150 kg",bola(1500,45),lig?45:25);V("Heavy Ball: taxa 45, 460 kg",bola(4600,45),85);
  V("Rage + outro golpe: Transform fica, Rage sai",furia(STATUS2_RAGE|STATUS2_TRANSFORM|7),lig?STATUS2_TRANSFORM|7:STATUS2_RAGE);
  c.trainerAIData.moveData[1].effect=273;c.trainerAIData.moveData[2].effect=155;c.trainerAIData.moveData[3].effect=0;
  V("Wonder Guard age: Fire Fang",!!ov12_02258440(&c,1),lig);V("Wonder Guard age: Fly carregando",!!ov12_02258440(&c,2),0);V("Wonder Guard age: golpe comum",!!ov12_02258440(&c,3),1);
  c=(BattleContext){0};c.scriptFileId=153;c.fieldCondition=64;c.tempData=1;c.prog[0]=18;c.prog[1]=7;c.prog[2]=9;BtlCmd_UpdateVar2(0,&c);V("Pursuit: granizo (64) depois do nocaute",c.fieldCondition,lig?64:63);
  c.pos=0;c.scriptFileId=5;c.fieldCondition=64;BtlCmd_UpdateVar2(0,&c);V("a mesma conta em outro roteiro",c.fieldCondition,63);
  c.battleMons[0].status=8;c.scriptFileId=221;c.msgTemp=5;V("icone fica: veneno + Own Tempo",RemixKeepStatusIcon(&c,0),lig);c.msgTemp=1;V("icone fica: Immunity cura o veneno",RemixKeepStatusIcon(&c,0),0);
  c.scriptFileId=199;c.msgTemp=5;V("icone fica: fruta cura a condicao",RemixKeepStatusIcon(&c,0),0);c.scriptFileId=268;c.battleMons[0].status=0;V("icone fica: item cura a condicao",RemixKeepStatusIcon(&c,0),0);}
 return erros;}
''', '-fsanitize=address,undefined')

# As contas da IA sao codigo ARM traduzido: confere as funcoes em C e que a traducao as chama nos lugares certos.
s = (T / 'soulsilver-native-play/maploader/overworld_native.c').read_text()
for nome, chamada, vezes in (('ov12_02258800', 'RemixAiScore(', 3), ('ov10_0221CB80', 'RemixAiPartnerType2(', 1)):
    i = re.search(rf'^[^\n;]*\b\w*{nome}\([^;{{]*\)\s*\{{', s, re.M).start()
    achei = s[i:s.index('\n}\n', i)].count(chamada)
    print(f'IA: {nome} chama {chamada[:-1]}: {achei} de {vezes}')
    if achei != vezes:
        sys.exit('a traducao nao tem as correcoes da IA')
roda('tb2', '''
#include <stdio.h>
typedef unsigned char u8; typedef struct{int t1,t2;} BattleContext; enum{BMON_DATA_TYPE_1=27,BMON_DATA_TYPE_2};
static int lig; int P3DS_CfgInt(const char*k,int d){return lig;} int GetBattlerVar(BattleContext*c,int b,int v,void*p){return v==27?c->t1:c->t2;}
''' + f(util, 'int RemixAiScore(int score)') .split(' // a nota')[0] + '\n' + f(util, 'int RemixAiScore(int score)').split('\n', 1)[1]
     + f(util, 'int RemixAiPartnerType2(BattleContext *ctx, int battlerId)') + '''
int main(){BattleContext c={4,2};int e=0;for(lig=0;lig<2;lig++){int a=RemixAiScore(320),t=RemixAiPartnerType2(&c,1);
printf("IA: nota 320 vira %d; tipo 2 (2) lido como %d; opcao=%d\\n",a,t,lig);e+=a!=(lig?320:64)||t!=(lig?2:4);}return e;}
''')
