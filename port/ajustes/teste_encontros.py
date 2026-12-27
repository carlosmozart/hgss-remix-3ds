#!/usr/bin/env python3
"""Confere, em C no computador, o ajuste 9580 com os arquivos ja alterados: as tabelas da SoulSilver com a opcao em 0, 1 e 2,
em todos os mapas, e a lista da loja de Goldenrod de 0 a 16 insignias. Rodar no Ubuntu, depois de compilar."""
import json, re, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
import confere_encontros as c
C = Path.home() / 'hgss/port/pspoke/.work/tree/test_out/soulsilver-native-core'
erros = []; enc, _ = c.analisa(erros)
if erros: sys.exit('\n'.join(erros))
me, mart = (C / 'src/map_events.c').read_text(), (C / 'src/scrcmd_mart.c').read_text()
fn = lambda s, a: s[s.index(a + ' {'):s.index('\n}\n', s.index(a + ' {')) + 3]
terra = [m for m, e in c.E.items() if e.get('land', {}).get('mons')]; mar = [m for m, e in c.E.items() if e.get('surf', {}).get('mons')]


def quer(modo):  # {(mapa, tabela, hora): especies}
    t = {(m, 'g', h): [x[0] for x in c.tabela(m, 'g', h)] for m in terra for h in 'mdn'} | {(m, 's', 'd'): [x[0] for x in c.tabela(m, 's', 'd')] for m in mar}
    for k, v in enc.items():
        if modo >= (1 if 'loc' in v else 2):
            for m, tp, hs, pos in v['trocas']:
                for h in (hs if tp == 'g' else 'd'):
                    for p in pos: t[m, tp, h][p] = k.upper()
    return t


mapas = sorted({*terra, *mar}); T = [quer(i) for i in range(3)]
def linha(t, m):
    L = lambda l, n: '{' + ','.join('SPECIES_' + x for x in l or ['NONE'] * n) + '}'
    return '{ENCDATA_%s,{%s},%s}' % (m, ','.join(L(t.get((m, 'g', h)), 12) for h in 'mdn'), L(t.get((m, 's', 'd')), 5))
pedras = {4: ['FIRE_STONE', 'WATER_STONE', 'THUNDERSTONE', 'LEAF_STONE'], 5: ['MOON_STONE', 'SUN_STONE'], 7: ['SHINY_STONE', 'DUSK_STONE', 'DAWN_STONE']}
loja = lambda b: ['PROTEIN', 'IRON', 'CALCIUM', 'ZINC', 'CARBOS', 'HP_UP', *(p for n, l in pedras.items() if b >= n for p in l)]
we = (C / 'game-include/wild_encounter.h').read_text()
# banco = posicao na lista do jogo (encounter_tables_narc.h -> s_enc_data.naix)
naix = ''.join(p.read_text() for p in C.rglob('s_enc_data.naix'))
num = {}
for d in re.finditer(r'NARC_s_enc_data_s_enc_data(_\w+?)(?:_bin)?\s+(\d+)', naix): num[d[1]] = d[2]
nh = (C / 'game-include/encounter_tables_narc.h').read_text()
bancos = ''.join(f'#define {a} {num[b]}\n' for a, b in re.findall(r'#define (ENCDATA_\w+)\s+ENCDATA\((\w+?)(?:_bin)?\)', nh) if b in num)
# Pokedex: posicao de cada lugar e as listas das especies, por periodo e opcao
ger = (c.R / 'port/ajustes/9580_remix_encontros.py').read_text(encoding='utf-8')
AREA, MASM = (eval(re.search(rf'^{n} = (.*)', ger, re.M)[1]) for n in ('AREA', 'MASMORRA'))
dex = (c.R / 'src/application/pokedex/pokedex_screen_setup.c').read_text(encoding='utf-8')
nomes = {b: a for a, b in re.findall(r'#define (MAP_\w+)\s+\d+\s+// MAP_(\w+)', (c.R / 'include/constants/maps.h').read_text(encoding='utf-8'))}
base = lambda n: re.sub(r'_(B?\dF.*|ROUTE_\d+_SIDE)$', '', n)
for tab, arr in ((AREA, 'sOverworldMapIDs'), (MASM, 'sDungeonMapIDs')):
    corpo = re.search(arr + r'\[[^]]*\] = \{(.*?)\n\};', dex, re.S)[1]
    ordem = [x.strip() for x in re.sub(r'//.*', '', corpo).split(',') if x.strip()]
    for m, i in tab.items():
        if base(ordem[i]) != base(nomes[m]): sys.exit(f'ERRO Pokedex: {m} aponta para {ordem[i]}')
zk = json.loads((c.R / 'files/application/zukanlist/zkn_data/zukan_enc.json').read_text(encoding='utf-8'))['encounters']
casos = []
for k, v in enc.items():
    for t, met in ((0, 0), (1, 1), (2, 2), (4, 3), (5, 4), (6, 5)):
        l = next(x for n, x in zk[f'method_{met}'].items() if n.endswith('_' + k)); l = l['SILVER'] if isinstance(l, dict) else l
        for md in range(3):
            q, onde = set(l), MASM if t < 3 else AREA
            if md >= (1 if 'loc' in v else 2):
                q |= {onde[m] for m, tp, hs, _ in v['trocas'] if m in onde and (tp == 's' or 'mdn'[t % 4] in hs)}
            casos.append('{SPECIES_%s,%d,%d,%d,{%s},%d,{%s}}' % (k.upper(), t, md, len(l), ','.join(map(str, l)), len(q), ','.join(map(str, sorted(q)))))
rl = (C / 'src/application/pokedex/ov18_021E5C40.c').read_text()
rl = rl[rl.index('#include "remix_lugares.h"'):]; rl = rl[:rl.index('\n}\n') + 3].replace('extern int P3DS_CfgInt(const char *key, int def);', '')
src = r'''
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned u32;
#define NELEMS(a) (sizeof(a)/sizeof(*(a)))
#include "constants/items.h"
''' + bancos + re.sub(r'#.*', '', we[we.index('typedef struct EncounterSlot'):we.index('// size=0xC4')]).replace('NUM_ENCOUNTERS_LAND', '12').replace('NUM_ENCOUNTERS_SURF', '5').replace('NUM_ENCOUNTERS_FISH', '5').replace('NUM_ENCOUNTERS_SOUNDS', '2').replace('NUM_ENCOUNTERS_ROCKSMASH', '2') + r'''
#include "remix_encontros.h"
static int modo; int P3DS_CfgInt(const char*k,int d){return strcmp(k,"early_johto")?d:modo;}
''' + fn(me, 'void RemixEncontros(EncounterData *encData, int bank)') + 'struct BadgeMartItems {u16 item_id,tier;};\n' + re.search(r'const u16 _020FBAFA\[\].*\n', mart)[0] + mart[mart.index('static const struct BadgeMartItems sRemixPedras'):mart.index('BOOL ScrCmd_SpecialMartBuy')] + '''
typedef struct{int*maps;int nMaps;}PokedexAppData_UnkSub18DC_0;
#define HEAP_ID_POKEDEX_APP 0
#define Heap_Alloc(h,n) malloc(n)
#define Heap_Free free
''' + rl + '''
static const struct{int sp,t,md,n;int l[40];int nq;int q[40];}casos[]={''' + ',\n'.join(casos) + '''};
static int cmp(const void*a,const void*b){return *(int*)a-*(int*)b;}
typedef struct{int bank;u16 g[3][12],s[5];}T;
static const T quer[3][%d]={%s};
static const u16 loja[17][16]={%s};
''' % (len(mapas), ',\n'.join('{' + ',\n'.join(linha(t, m) for m in mapas) + '}' for t in T), ',\n'.join('{' + ','.join('ITEM_' + x for x in loja(b)) + ',0xFFFF}' for b in range(17))) + r'''
int main(void){int e=0,n=0;for(modo=0;modo<3;modo++)for(unsigned i=0;i<NELEMS(quer[0]);i++){const T*o=&quer[0][i],*q=&quer[modo][i];
 EncounterData d,z;memset(&d,0xEE,sizeof d);memcpy(d.landSlots.species_morn,o->g[0],24);memcpy(d.landSlots.species_day,o->g[1],24);memcpy(d.landSlots.species_nite,o->g[2],24);
 for(int k=0;k<5;k++)d.surfSlots[k].species=o->s[k];
 z=d;memcpy(z.landSlots.species_morn,q->g[0],24);memcpy(z.landSlots.species_day,q->g[1],24);memcpy(z.landSlots.species_nite,q->g[2],24);for(int k=0;k<5;k++)z.surfSlots[k].species=q->s[k];
 n+=modo&&memcmp(&d,&z,sizeof d);RemixEncontros(&d,o->bank);if(memcmp(&d,&z,sizeof d)){e++;printf("ERRO opcao %d banco %d\n",modo,o->bank);}}
 for(int b=0;b<=16;b++){u16 l[NELEMS(_020FBAFA)+NELEMS(sRemixPedras)+1];memset(l,0,sizeof l);RemixPedras(l,b);for(int k=0;;k++){if(l[k]!=loja[b][k]){e++;printf("ERRO loja %d insignias\n",b);break;}if(l[k]==0xFFFF)break;}if(l[NELEMS(l)-1]){e++;puts("ERRO lista passou do fim");}}
 for(unsigned i=0;i<NELEMS(casos);i++){PokedexAppData_UnkSub18DC_0 a;a.nMaps=casos[i].n;a.maps=malloc(4*a.nMaps);memcpy(a.maps,casos[i].l,4*a.nMaps);modo=casos[i].md;RemixLugares(&a,casos[i].sp,casos[i].t);
  int fim=a.maps[a.nMaps-1];qsort(a.maps,a.nMaps,4,cmp);if(fim||a.nMaps!=casos[i].nq||memcmp(a.maps,casos[i].q,4*a.nMaps)){e++;printf("ERRO Pokedex especie %d lista %d opcao %d\n",casos[i].sp,casos[i].t,modo);}}
 printf("Pokedex: %d listas; ",(int)NELEMS(casos));
 printf("%d mapas, 3 opcoes (%d tabelas mudam), loja de 0 a 16 insignias: %d erros\n",(int)NELEMS(quer[0]),n,e);return e!=0;}
'''
p = Path('/tmp/tenc.c'); p.write_text(src)
inc = ' '.join(f'-I{C}/{d}' for d in ('src', 'game-include', 'files', 'include'))
sys.exit(subprocess.run(f'gcc -w -O1 -DSOULSILVER {inc} -include stdio.h {p} -o /tmp/tenc && /tmp/tenc', shell=True).returncode)
