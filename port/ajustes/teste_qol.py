#!/usr/bin/env python3
"""Compara, em C no computador, as funcoes alteradas pelo ajuste 9550 com as originais."""
import re,subprocess,sys
from pathlib import Path
C=Path.home()/'hgss/port/pspoke/.work/tree/test_out/soulsilver-native-core'
def f(src,ass):
    s=(C/src).read_text(); i=s.index(ass+' {') ; d=0
    for j in range(i,len(s)):
        d+=(s[j]=='{')-(s[j]=='}')
        if s[j]=='}' and d==0: return s[i:j+1]+'\n'
e='src/get_egg.c'; u='src/use_item_on_mon.c'
t=(C/e).read_text(); i=t.index('                friendship = GetMonData(mon, MON_DATA_FRIENDSHIP, NULL);'); corpo=t[i:t.index('\n            }\n',i)+1]
c=r'''
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned u32; typedef int s32; typedef int BOOL;
#define TRUE 1
#define FALSE 0
#define GF_ASSERT(x) do{if(!(x)){printf("ASSERT %s\n",#x);exit(1);}}while(0)
#define NUM_INHERITED_IVS 3
#define NUM_DAYCARE_MONS 2
enum{STAT_HP,STAT_ATK,STAT_DEF,STAT_SPEED,STAT_SPATK,STAT_SPDEF,NUM_STATS};
enum{MON_DATA_HP_IV,MON_DATA_ATK_IV,MON_DATA_DEF_IV,MON_DATA_SPEED_IV,MON_DATA_SPATK_IV,MON_DATA_SPDEF_IV,MON_DATA_HELD_ITEM,MON_DATA_FRIENDSHIP=0};
enum{ITEM_EVERSTONE=229,ITEM_DESTINY_KNOT=280,ITEM_POWER_WEIGHT=289,ITEM_POWER_BRACER,ITEM_POWER_BELT,ITEM_POWER_LENS,ITEM_POWER_BAND,ITEM_POWER_ANKLET};
#define MAX_EV_VITAMINS 100
#define MAX_EV_SUM 510
typedef struct{int d[7];}BoxPokemon; typedef BoxPokemon Pokemon; typedef struct{BoxPokemon m[2];}Daycare;
int sure,knot,vit,egg; static u32 sd=1; u16 LCRandom(void){sd=sd*0x41C64E6D+0x6073;return sd>>16;}
int P3DS_CfgInt(const char*k,int d){return !strcmp(k,"everstone_sure")?sure:!strcmp(k,"destiny_knot")?knot:!strcmp(k,"vitamin_max")?vit:!strcmp(k,"egg_one_cycle")?egg:d;}
int GetMonData(Pokemon*b,int a,void*p){return b->d[a];}
int GetBoxMonData(BoxPokemon*b,int a,void*p){return b->d[a];}
void SetMonData(Pokemon*b,int a,void*p){b->d[a]=*(u8*)p;}
BoxPokemon*Daycare_GetBoxMonI(Daycare*d,int i){return &d->m[i];}
void Daycare_GetBothBoxMonsPtr(Daycare*d,BoxPokemon**b){b[0]=&d->m[0];b[1]=&d->m[1];}
'''+f(e,'static BOOL SetStatIdToPowerItemStat(u16 itemId, u8 *statId)')+f(e,'static BOOL Daycare_TryGetForcedInheritedIV(Daycare *dayCare, u8 *powerItemStat, u8 *daycareSlot)')+f(e,'static int Daycare_EverstoneCheck(Daycare *dayCare)')+f(e,'static void _IVList_Remove(u8 *list, int statID)')+'#define REMIX_KNOT_IVS 5\n'+f(e,'static int RemixInheritedIVs(Daycare *dayCare)')+f(e,'static void InheritIVs(Pokemon *egg, Daycare *dayCare)')+f(u,'static int RemixVitaminMax(void)')+f(u,'s32 TryModEV(s32 ev, s32 evSum, s32 by)')+'static BOOL ciclo(int *f, u8 to_sub) {Pokemon m={{*f}},*mon=&m; u32 friendship;\n'+corpo+'*f=m.d[0]; return FALSE;}\n'+r'''
int main(){
 for(sure=0;sure<2;sure++)for(int n=0;n<3;n++){Daycare d={0};for(int i=0;i<n;i++)d.m[i].d[MON_DATA_HELD_ITEM]=ITEM_EVERSTONE;int h=0;for(int i=0;i<100000;i++)h+=Daycare_EverstoneCheck(&d)>=0;printf("everstone opcao=%d itens=%d passa=%.1f%%\n",sure,n,h/1000.);}
 for(knot=0;knot<2;knot++)for(int k=0;k<4;k++){Daycare d;int mi=9,ma=0,forc=0;for(int p=0;p<2;p++)for(int s=0;s<6;s++)d.m[p].d[s]=20+p;d.m[0].d[6]=k==1||k==3?ITEM_DESTINY_KNOT:0;d.m[1].d[6]=k==2?ITEM_DESTINY_KNOT:k==3?ITEM_POWER_BRACER:0;
  for(int i=0;i<100000;i++){Pokemon e;memset(&e,0,sizeof e);InheritIVs(&e,&d);int c=0;for(int s=0;s<6;s++)c+=e.d[s]>=20;if(c<mi)mi=c;if(c>ma)ma=c;forc+=e.d[1]==21;}
  printf("knot opcao=%d caso=%d herda %d..%d, ataque do pai 2 em %.0f%%\n",knot,k,mi,ma,forc/1000.);}
 for(int o=0;o<2;o++)for(int t=1;t<3;t++)for(int c=1;c<=120;c+=119){int f=c,p=0;for(;;){p+=255;egg=o;if(ciclo(&f,t))break;}printf("ovo opcao=%d ciclos=%d desconto=%d nasce em %d passos\n",o,c,t,p);if(o&&p!=510)return 1;}
 for(vit=0;vit<2;vit++){int e=0,n=0,r;while((r=TryModEV(e,0,10))>=0&&n<99){e=r;n++;}printf("vitamina opcao=%d para em %d com %d itens; total 505: %d; fruta em 150: %d; 252+10: %d\n",vit,e,n,TryModEV(95,410,10),TryModEV(150,0,-10),TryModEV(252,0,10));}
}'''
Path('/tmp/tq.c').write_text(c); sys.exit(subprocess.run('gcc -w -O1 -fsanitize=address,undefined /tmp/tq.c -o /tmp/tq && /tmp/tq',shell=True).returncode)
