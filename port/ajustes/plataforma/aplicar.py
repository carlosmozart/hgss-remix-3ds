#!/usr/bin/env python3
"""Remix: base limpa na plataforma 3DS do port (soulsilver3ds/platform).

    python3 aplicar.py PASTA_DO_PORT

Parte sempre do arquivo do commit do port (git show HEAD:...), entao rodar de novo da o mesmo
resultado. Para com erro se um trecho esperado nao aparecer exatamente uma vez."""
import json
import posixpath
import re
import subprocess
import sys
from pathlib import Path

port = Path(sys.argv[1])
# 'pspoke' (SoulSilver) ou 'pspoke-hg' (HeartGold). O port monta a HeartGold com os mesmos arquivos de soulsilver3ds/, passados
# por scripts/hg_rename.py; aqui muda so o que esse filtro nao alcanca: imagens, nome e o pspoke dela.
pspoke = sys.argv[2] if len(sys.argv) > 2 else 'pspoke'
HG = pspoke == 'pspoke-hg'
aqui = Path(__file__).resolve().parent
rel = 'soulsilver3ds/platform/'
textos = {}
sys.path.insert(0, str(aqui))
import avisos_pt  # noqa: E402
import comum_3ds  # noqa: E402
import interface  # noqa: E402
import menu_pt  # noqa: E402
import painel_pt  # noqa: E402


def carrega(nome):
    if nome not in textos:
        textos[nome] = subprocess.run(['git', '-C', str(port), 'show', 'HEAD:' + posixpath.normpath(rel + nome)], check=True, capture_output=True).stdout.decode()


def troca(nome, velho, novo):
    carrega(nome)
    if textos[nome].count(velho) != 1:
        sys.exit(f'base limpa: {nome}: esperava uma vez, achei {textos[nome].count(velho)}: {velho[:90]!r}')
    textos[nome] = textos[nome].replace(velho, novo)


# --- configuracoes: fixas, depois config.txt, depois o inicio do remix, depois o do port
c = 'psp_ctru.c'
troca(c, 'int P3DS_CfgDefault(const char *key, int def) { for (',
      '#include "remix_cfg.h"\nint P3DS_CfgDefault(const char *key, int def) { int rv; if (RemixCfgFixed(key, &rv) || RemixCfgStart(key, &rv)) return rv; for (')
troca(c, 'int P3DS_CfgInt(const char *key, int def) {\n', 'int P3DS_CfgInt(const char *key, int def) {\n    { int rv; if (RemixCfgFixed(key, &rv)) return rv; }\n')
troca(c, 'int tbl = 0; if (!found) for (', 'int tbl = 0; if (!found && RemixCfgStart(key, &v)) tbl = 1; else if (!found) for (')
# gravacao em segundo plano: trocar uma opcao parava o jogo enquanto o cartao era lido e gravado
carrega(c)
ini = textos[c].find('void P3DS_CfgWrite(const char *key, int val) {\n')
fim = textos[c].find('(setting lost on restart)", key, val); }\n', ini)
if ini < 0 or fim < 0:
    sys.exit('base limpa: psp_ctru.c: P3DS_CfgWrite nao encontrado')
troca(c, textos[c][ini:textos[c].index('\n', fim) + 1], '#include "remix_grava.h"\n')
troca('main3ds.c', 'PSPNative_SyncBackupIdle(why); P3DS_TaskFlush(1);', 'PSPNative_SyncBackupIdle(why); P3DS_TaskFlush(1); { extern int P3DS_CfgFlush(void); P3DS_CfgFlush(); }')
troca('main3ds.c', '    PSPNative_CloseBackup();\n', '    PSPNative_CloseBackup();\n    { extern int P3DS_CfgEnd(void); if (!P3DS_CfgEnd()) PSPNativeMemLog("[3DS] exit: settings writer did not stop in time"); } /* remix */\n')
troca('main3ds.c', 'void saveScale(void) {\n', 'void saveScale(void) {\n    { extern int P3DS_CfgFlush(void); P3DS_CfgFlush(); } /* remix */\n')

# --- Fronteira de Batalha: a biblioteca grafica corta o bloco de desenhos da camada BG2 (blockID % 8), o que o DS nao faz.
#     As salas pedem o bloco 8 (0x20000), os desenhos iam para o 0 e cobriam a camada de texto: fundo embaralhado, sem moldura.
troca(c, 'extern int GX_GetBankForBGExtPltt(void);\n', '''/* remix: BG2 character blocks 8-15 */
extern unsigned char PSPNative_GfxRegisters[];
extern void *__real_G2_GetBG2CharPtr(void);
void *__wrap_G2_GetBG2CharPtr(void)
{
    unsigned char *p = __real_G2_GetBG2CharPtr();
    const unsigned bloco = (*(volatile unsigned short *)(PSPNative_GfxRegisters + 0xC) >> 2) & 15;
    return p && bloco >= 8 ? p + 0x20000 : p;
}
extern int GX_GetBankForBGExtPltt(void);
''')
# banner parado do menu HOME: o nosso logo e o som tirado da ROM; sem ROM ou com erro, fica o toque do port
for nome in ('remix_banner.png', 'remix_som.py', 'remix_comum.py', 'remix_icon.png'):
    destino = port / ('heartgold3ds' if HG else 'soulsilver3ds') / 'full/cia' / nome
    origem = aqui / (nome.replace('.png', '_hg.png') if HG else nome)
    if not destino.exists() or destino.read_bytes() != origem.read_bytes():
        destino.write_bytes(origem.read_bytes())
troca('../full/Makefile', 'cia/art/banner.png $(ROOT)/tools/banner3d/make_banner.py', 'cia/art/banner.png cia/remix_banner.png cia/remix_som.py cia/remix_comum.py cia/remix_icon.png $(ROOT)/tools/banner3d/make_banner.py')
troca('../full/Makefile', '\telse $(BT) makebanner -i build/cia/banner.png',
      '\telse cp cia/remix_banner.png build/cia/banner.png; python3 cia/remix_som.py "$(SSROM)" build/cia/remix.wav '
      '$(ROOT)/pspoke/port/soulsilver-native-data/python $(ROOT)/tools/banner3d && mv build/cia/remix.wav build/cia/banner.wav '
      '|| echo "[BANNER] AVISO: som do remix falhou; fica o toque do port"; $(BT) makebanner -i build/cia/banner.png')
# laterais da tela larga: o port segurava o ultimo escurecimento por mais 2 quadros. O centro ja tinha clareado, e as bordas
# piscavam como listras escuras nas entradas de batalha e nas trocas de mapa. Centro e laterais usam os mesmos registros.
troca('gpuscale.c', 'hLeft = 3; } else if (hLeft) { hLeft--; if (!hLeft) hAmt = 0; } }', '} else hAmt = 0; }')
troca('gpuscale.c', 'static unsigned hAmt, hLeft;', 'static unsigned hAmt;')
# menus largos (resumo, equipe, Bolsa, Pokedex, PC): widecomp deixava o escurecimento das laterais para gpuscale, e gpuscale
# achava que ja estava feito. So o centro escurecia: um quadrado preto ao abrir e fechar o resumo (video do autor, 28/12/2026).
troca('widecomp.c', '&& !(side && (bgBld & 1))) {', '&& !(side && objMark && (bgBld & 1))) {')
troca('widecomp.c', '            if (side) strip[y * 64 + (X < 32 ? X : X - 256)] = ',
      '            if (side && !objMark && mm) { if (mm == 1) { r += (255 - r) * mf / 16; g += (255 - g) * mf / 16; b += (255 - b) * mf / 16; } else { r -= r * mf / 16; g -= g * mf / 16; b -= b * mf / 16; } } /* remix */\n'
      '            if (side) strip[y * 64 + (X < 32 ? X : X - 256)] = ')
# 60 quadros por segundo: todos os personagens sao o mesmo quadrado, e um que nao foi desenhado no quadro anterior podia ser
# casado com o vizinho a um bloco de distancia (16 pixels; o limite era 19) e aparecer no meio do caminho entre os dois, por um
# instante. Agora ate 10 pixels de onde a camera o levaria, ou 6 parado na tela (o jogador). Video do autor na escola de Violet.
troca('g3soft.cpp', ' if(bestA&&bsA<bs){best=bestA;bs=bsA;}\n if(best&&bs<lim*wr){',
      ' if(J.n<24&&bs>=0.08f*wr&&!(bestA&&bsA<0.05f*wr))best=bestA=nullptr; /* remix */\n'
      ' if(bestA&&bsA<bs){best=bestA;bs=bsA;}\n if(best&&bs<lim*wr){')
# o mesmo com objetos maiores, como as luzes de Ecruteak a noite (video do autor, 30/12/2026): a identidade era o endereco da
# lista de desenho, que muda quando o port a regrava. A primeira copia saia sem endereco e a segunda com um novo; no quadro
# seguinte so havia um par possivel, com limite de um terco da tela, e a luz aparecia no meio do caminho ate a vizinha. O passo
# da camera (mdG) tambem podia sair errado e deslocar quem estivesse sem par, como personagens. Agora a identidade e a forma
# (primeiro e ultimo vertice), e o que apareceu repetido nos ultimos 600 quadros nunca usa o limite largo nem mede a camera.
troca('g3soft.cpp', 'const void*key=J.replay?(J.xfKey?J.xfKey:(const void*)J.v):nullptr;u32 sig=0;\n if(!J.replay){const GuVertex&a=',
      'const void*key=nullptr;u32 sig=0; /* remix */\n {const GuVertex&a=')
troca('g3soft.cpp', ' mdTot++;\n const MDraw *best=nullptr,',
      ' static struct{u32 id;unsigned tick,rep;}mdRep[1024];static unsigned mdTick;if(!mdTot)mdTick++; /* remix */\n'
      ' auto&R=mdRep[sig>>22];if(R.id!=sig){R.id=sig;R.rep=0;}else if(R.tick==mdTick)R.rep=mdTick;R.tick=mdTick;\n'
      ' const bool repet=R.rep&&mdTick-R.rep<600;\n'
      ' mdTot++;\n const MDraw *best=nullptr,')
troca('g3soft.cpp', 'const float lim=J.n<24?0.15f:(cand>1?0.1f:0.6f);', 'const float lim=J.n<24?0.15f:(cand>1||repet?0.1f:0.6f);')
troca('g3soft.cpp', 'if(cand==1&&rigid&&J.n>=24){mdG[0]=', 'if(cand==1&&!repet&&rigid&&J.n>=24){mdG[0]=')
# ilustracao de entrada (Torre do Sino, cavernas, florestas): e o BG2 na frente do 3D, e as laterais mostravam o cenario ou uma
# neblina calculada por engano (barras cinza). Agora ficam pretas com ela e o cenario surge junto com o centro (map_preview_graphic.c).
troca('render3ds.cpp', '/* Extend each covered DS edge pixel outwards, including all four corners.',
      '/* remix: a ilustracao de entrada cobre a tela? devolve quanto do 3D ja aparece (0..16), ou -1 */\n'
      'static int rxPreview(){const u32 dc=*(volatile u32*)PSPNative_GfxRegisters;if(!P3DS_InField||!(dc&0x400)||reg16(0x50)!=0x2144)return -1;\n'
      ' const unsigned a=reg16(0x52)&31,b=(reg16(0x52)>>8)&31;if(a+b!=16||(reg16(12)&3)>=(reg16(8)&3))return -1;return (int)b;}\n'
      '/* Extend each covered DS edge pixel outwards, including all four corners.')
troca('render3ds.cpp', 'if(P3DS_WideHazeCfg()&&(!wideFxCfg()', 'if(rxPreview()<0&&P3DS_WideHazeCfg()&&(!wideFxCfg()')
troca('render3ds.cpp', '  if(!P3DS_WideStrip[0]&&fillReady&&gpuOk==1){',
      '  {const int pv=act&&P3DS_WideStrip[0]?rxPreview():-1;if(pv>=0){static u32 pvb[2][64*192];for(int e=0;e<2;e++)if(P3DS_WideStrip[e]){const u32*o=P3DS_WideStrip[e];\n'
      '   for(int i=0;i<64*192;i++){const u32 c=o[i];pvb[e][i]=((((c>>24)*pv)>>4)<<24)|((((c>>16&255)*pv)>>4)<<16)|((((c>>8&255)*pv)>>4)<<8)|255;}P3DS_WideStrip[e]=pvb[e];}}} /* remix */\n'
      '  if(!P3DS_WideStrip[0]&&fillReady&&gpuOk==1){')
# loja: a faixa da descricao (BG1, linhas 141 a 191) vai de uma borda a outra do DS, e as laterais mostravam so o cenario. Ela
# continua nas laterais, linha a linha; no modo NATIVE tambem embaixo. Reconhecida pelo desenho: as duas bordas iguais em
# todas essas linhas e nada nas cinco de cima (shop_menu.c, narc a/0/6/0, telas 2 e 3).
troca('render3ds.cpp', '/* Extend each covered DS edge pixel outwards, including all four corners.',
      '/* remix: faixa da loja; cor de cada linha (0xRRGGBBAA) em cor[141..191] */\n'
      'static bool rxLoja(u32*cor){const u32 dc=reg32(0);const unsigned c=reg16(10);if(!P3DS_InField||(dc&0x208)!=0x208||(c&0x80)||(c&3)>=(reg16(8)&3))return false;\n'
      ' const unsigned w=(c>>14)&1?64:32,h=(c>>14)&2?64:32,charb=((c>>2)&15)*0x4000+((dc>>24)&7)*0x10000,mapb=((c>>8)&31)*0x800+((dc>>27)&7)*0x10000;\n'
      ' auto px=[&](unsigned x,unsigned y)->int{x=(x+reg16(0x14))&(w*8-1);y=(y+reg16(0x16))&(h*8-1);const unsigned tx=x>>3,ty=y>>3;\n'
      '  const u16 me=*(const u16*)(GPU::VRAMFlat_ABG+((mapb+((tx>>5)+(ty>>5)*(w>>5))*0x800+((ty&31)*32+(tx&31))*2)&0x7FFFF));\n'
      '  unsigned fx=x&7,fy=y&7;if(me&0x400)fx=7-fx;if(me&0x800)fy=7-fy;const u8 q=GPU::VRAMFlat_ABG[(charb+(me&0x3FF)*32+fy*4+(fx>>1))&0x7FFFF];\n'
      '  const unsigned ci=(fx&1)?q>>4:q&15;return ci?(int)(((const u16*)GPU::Palette)[(me>>12)*16+ci]&0x7FFF):-1;};\n'
      ' for(int y=191;y>=136;y--){const int a=px(0,y),b=px(255,y);if(y<141){if(a>=0||b>=0)return false;continue;}if(a<0||a!=b)return false;\n'
      '  const u32 r=a&31,g=(a>>5)&31,l=(a>>10)&31;cor[y]=(((r<<3)|(r>>2))<<24)|(((g<<3)|(g>>2))<<16)|(((l<<3)|(l>>2))<<8)|255;}\n'
      ' return true;}\n'
      '/* Extend each covered DS edge pixel outwards, including all four corners.')
troca('render3ds.cpp', '  if(!P3DS_WideStrip[0]&&fillReady&&gpuOk==1){',
      '  {static u32 ljc[192],ljb[2][64*192];const bool lj=act&&P3DS_WideStrip[0]&&rxLoja(ljc);\n'
      '   {static bool lp;if(lj!=lp){lp=lj;PSPNativeMemLog("[WIDE] remix: faixa da loja nas laterais %s",lj?"ligada":"desligada");}}\n'
      '   if(lj)for(int e=0;e<2;e++)if(P3DS_WideStrip[e]){memcpy(ljb[e],P3DS_WideStrip[e],sizeof ljb[e]);for(int y=141;y<192;y++)for(int x=0;x<64;x++)ljb[e][y*64+x]=ljc[y];P3DS_WideStrip[e]=ljb[e];}} /* remix */\n'
      '  if(!P3DS_WideStrip[0]&&fillReady&&gpuOk==1){')
troca('render3ds.cpp', ' return out.dirty;\n}\n/* battle_area (gpucomp.c) */',
      ' {static u32 cor[192];if(rxLoja(cor)){const unsigned mb=reg16(0x6C),md=mb>>14;unsigned mf=mb&31;if(mf>16)mf=16; /* remix: esta parte nao recebe o escurecimento da tela */\n'
      '  for(int y=141;y<216;y++){u32 c=cor[y<192?y:191];if(mf&&(md==1||md==2)){u32 o=255;for(int k=8;k<32;k+=8){u32 v=(c>>k)&255;v=md==1?v+(255-v)*mf/16:v-v*mf/16;o|=v<<k;}c=o;}\n'
      '   for(int x=-72;x<328;x++)if(y>=192||x<0||x>=256)out.put(x,y,c);}}}\n'
      ' return out.dirty;\n}\n/* battle_area (gpucomp.c) */')
# o botao CAIXAS da equipe e desenhado por cima da tela pronta: ficava aceso com a tela ja escura
troca('render3ds.cpp', 'const bool chip=P3DS_MobilePcChipFooterShown();',
      'const unsigned rmb=reg16((power&0x8000)?0x106C:0x6C);const bool chip=P3DS_MobilePcChipFooterShown()&&!((rmb>>14)&&(rmb&31));')
# versao do .cia: o menu HOME guarda o icone junto com ela e so o troca quando ela muda. O port usa o numero de commits, que
# aqui e sempre 1 (baixamos um commit so); vale a data da montagem, em meias horas desde 28/12/2026.
troca('../full/Makefile', 'CIA_RUN   ?= $(SSGIT_N)\nCIA_MAJOR ?= $(shell echo $$(($(CIA_RUN) / 64)))\nCIA_MINOR ?= $(shell echo $$(($(CIA_RUN) % 64)))\n',
      'REMIX_V := $(shell v=$$((($$(date +%s) - 1798416000) / 1800)); [ $$v -ge 17 ] || v=17; [ $$v -le 65535 ] || v=65535; echo $$v)\n'
      'CIA_MAJOR := $(shell echo $$(($(REMIX_V) / 1024)))\nCIA_MINOR := $(shell echo $$(($(REMIX_V) / 16 % 64)))\nCIA_MICRO := $(shell echo $$(($(REMIX_V) % 16)))\n')
troca('../full/Makefile', '-minor $(CIA_MINOR) -micro 0', '-minor $(CIA_MINOR) -micro $(CIA_MICRO)')
# versao do remix: o numero fica so em versao.txt e sai na tela de titulo, no menu HOME, no log e nos relatorios de erro
versao = 'v' + (aqui / 'versao.txt').read_text().strip()
troca('../full/Makefile', 'SSVER  := run $(SSGIT_N) ($(SSGIT_H))\n', f'SSVER  := {versao}\n')
troca('ss3ds_settings_ui.h', '"run %d (%15[^)])"', '"v%d (%15[^)])"')  # o menu lia so o formato "run N" do port
# icone e nome, no menu HOME e no Homebrew Launcher
troca('../full/Makefile', '\t$(BT) makesmdh -s "SoulSilver 3DS" -l "Pokemon SoulSilver native New 3DS port" -p "$(SSVER)" -i build/cia/icon.png',
      '\t$(BT) makesmdh -s "SoulSilver Remix" -l "Pokemon SoulSilver Remix" -p "HGSS Remix, $(SSVER)" -i cia/remix_icon.png')
troca('../full/Makefile', 'soulsilver3ds.smdh: build/ss3ds_buildid.h cia/art/icon.png', 'soulsilver3ds.smdh: build/ss3ds_buildid.h cia/remix_icon.png')
troca('../full/Makefile', '"SoulSilver 3DS ($(SSVER))" "native New 3DS port" "local build" cia/art/icon.png $@',
      '"SoulSilver Remix" "Pokemon SoulSilver Remix" "HGSS Remix, $(SSVER)" cia/remix_icon.png $@')
troca('../full/Makefile', '-Wl,--wrap=GX_BeginLoadBGExtPltt,', '-Wl,--wrap=G2_GetBG2CharPtr,--wrap=GX_BeginLoadBGExtPltt,')

# --- 3DS comum
comum_3ds.aplicar(troca)

# --- conquistas: nada e registrado, avisado nem gravado
troca('achievements.c', 'static void save(void) {\n', 'static void save(void) { return; /* remix: sem conquistas */\n')
troca('achievements.c', 'static int unlockLocked(int id, int silent) {\n', 'static int unlockLocked(int id, int silent) { return 0; /* remix: sem conquistas */\n')

# --- painel: sem o botao da lista de conquistas e tarefas; o do Natal so responde se aparecer
m = 'ss3ds_pgmap.h'
troca(m, 'p.achX1 = p.dotsX0 - 4; p.achX0 = p.achX1 - 16;', 'p.achX1 = p.achX0 = p.dotsX0; /* remix: sem lista de conquistas */')
i = '  /* achievements: a gold folder on a chip'
f = '  /* overview: three dots */\n'
t = textos[m]
if t.count(i) != 1 or t.count(f) != 1 or t.index(i) > t.index(f):
    sys.exit('base limpa: ss3ds_pgmap.h: desenho do botao de conquistas nao encontrado')
textos[m] = t[:t.index(i)] + t[t.index(f):]
r = 'render3ds.cpp'
alvo = 'pgIn(tX0,tY0,gPg.%s,gPg.%s,gPg.%s,gPg.%s,2,4)){gPg.%s=!gPg.%s;'
ach = alvo % ('achX0', 'achY0', 'achX1', 'achY1', 'achOpen', 'achOpen')
xt = alvo % ('xtX0', 'xtY0', 'xtX1', 'xtY1', 'xtOpen', 'xtOpen')
troca(r, ach, 'false&&' + ach)
troca(r, xt, 'gXtOn&&' + xt)

# --- opcoes novas nas linhas das trapacas e funcoes removidas
troca(r, '{"INFINITE MONEY","cheat_money",', '{"FRIENDSHIP ANY TIME","friend_anytime",')
troca(r, '{"ALWAYS CATCH","cheat_catch",', '{"FORGET HM MOVES","forget_hms",')
troca(r, '{"SHINY WILD","cheat_shiny",', '{"POKEWALKER SHINY","walker_shiny",')
troca(r, '{"NO WILD ENCOUNTERS","cheat_no_encounters",', '{"PREMIER BALL PER 10","premier_10",')
troca(r, '{"TEXT_AUTO","text_auto",', '{"EVERSTONE ALWAYS","everstone_sure",')
#     O port le o texto automatico pela posicao da linha, nao pelo nome: com a Everstone ali, ligada, as falas avancavam sozinhas
troca(r, 'int P3DS_TextAutoCfg(void){return genGet(kTextAutoItem-33);}', 'int P3DS_TextAutoCfg(void){return 0;} /* remix */')
troca(r, '{"SELECT RESET","select_reset",', '{"FAST POKEMON CENTER","center_fast",')
troca(r, '{"AUTO RUN","auto_run",', '{"VITAMINS TO 252","vitamin_max",')
troca(r, '{"ACHIEVEMENT TOASTS","ach_toasts",', '{"DESTINY KNOT","destiny_knot",')
troca(r, '{"POKEMON MENU X/Y","pm_shortcuts",', '{"FIX ORIGINAL BUGS","bug_fixes",')
troca(r, '{"WILD MIX","wild_mix",', '{"HARDER BOSSES","boss_teams",')
troca(r, '{"B2 SPRITES","b2_sprites",2,{"OFF","ON"}}', '{"EARLY JOHTO POKEMON","early_johto",3,{"OFF","LEGAL ONLY","ALL"}}')
troca(r, ' if(i==kB2Item)return P3DS_B2Cfg();', ' if(i==kB2Item){const int v=P3DS_CfgInt("early_johto",0);return v<0||v>2?0:v;} /* remix */')
troca(r, ' if(i==kB2Item){P3DS_B2SetCfg(v);BLINV;return;}', ' if(i==kB2Item){P3DS_CfgWrite("early_johto",v);return;} /* remix */')
troca(r, 'static int menuGet(int i){\n', '#define REMIX_LINHA(i) (((i)>=27&&(i)<=29)||(i)==24||(i)==113||(i)==70||(i)==78||(i)==114||(i)==118||(i)==83) /* remix */\nstatic int menuGet(int i){\n if(REMIX_LINHA(i))return P3DS_CfgInt(mItems[i].key,0)!=0; /* remix */\n')
troca(r, 'static void menuSet(int i,int v){\n', 'static void menuSet(int i,int v){\n if(REMIX_LINHA(i)){P3DS_CfgWrite(mItems[i].key,v!=0);return;} /* remix */\n')

# --- opcoes novas (menu_pt.NOVAS): entram depois da ultima linha. MENU_N continua o numero de linhas do port, porque ele
#     conta varias a partir do fim; MENU_T e o total
troca(r, '#define MENU_N ((int)(sizeof mItems/sizeof mItems[0]))', '#define MENU_T ((int)(sizeof mItems/sizeof mItems[0]))\n#define MENU_N (MENU_T-%d) /* remix */\nenum{%s};'
      % (len(menu_pt.NOVAS), ','.join('%s=MENU_N+%d' % (x[0], i) for i, x in enumerate(menu_pt.NOVAS))))
troca(r, ' {"CHRISTMAS","xmas",2,{"OFF","ON"}},\n', ' {"CHRISTMAS","xmas",2,{"OFF","ON"}},\n' + ''.join(
      ' {"%s","%s",%d,{%s}}, /* remix */\n' % (x[1], x[2], len(x[3]), ','.join('"%s"' % v for v in x[3])) for x in menu_pt.NOVAS))
troca(r, 'enum{N=MENU_N};int val[N];', 'enum{N=MENU_T};int val[N];')
troca(r, ' if(REMIX_LINHA(i))return', ' if(i>=MENU_N){const int v=P3DS_CfgInt(mItems[i].key,0);return v<0||v>=mItems[i].n?0:v;} /* remix */\n if(REMIX_LINHA(i))return')
troca(r, ' if(REMIX_LINHA(i)){P3DS', ' if(i>=MENU_N){P3DS_CfgWrite(mItems[i].key,v);return;} /* remix */\n if(REMIX_LINHA(i)){P3DS')
troca(r, 'enum { kPlayerTabs = 4, kTotalTabs = 5 };', 'enum { kPlayerTabs = %d, kTotalTabs = %d };' % (menu_pt.ABAS_JOGADOR, len(menu_pt.ABAS)))
troca(r, 'enum { kMaxTabRows = 26 };', 'enum { kMaxTabRows = 40 };')

# --- resumo: tipo e poder do Poder Oculto do Pokemon na tela, para GetMoveAttr (gancho 9561)
troca('ss3ds_glue.c', '    if (P3DS_SummaryIvsCfg()) {\n        for', '    { extern int RemixPoderOculto(int, int, int, int, int, int); /* remix */\n'
      '      remixPO = RemixPoderOculto((int)GetMonData(mon, 70, 0), (int)GetMonData(mon, 71, 0), (int)GetMonData(mon, 72, 0), (int)GetMonData(mon, 73, 0), (int)GetMonData(mon, 74, 0), (int)GetMonData(mon, 75, 0)); }\n'
      '    if (P3DS_SummaryIvsCfg()) {\n        for')
troca('ss3ds_glue.c', 'unsigned int SS3DS_SummaryRelease(unsigned int mon', '''static int remixPO; /* remix */
int P3DS_RemixPO(void) { extern int P3DS_CfgInt(const char *, int); return P3DS_SumAlive > 0 && P3DS_CfgInt("hp_type", 0) ? remixPO : 0; }
unsigned int SS3DS_SummaryRelease(unsigned int mon''')

# --- town_life: 0 nada, 1 parceiro e festivais, 2 parceiro, 3 festivais (gancho 9520)
troca(r, '"town_life",5,{"OFF","ALL","SHOPS","PARTNER","FESTIVALS"}', '"town_life",4,{"OFF","ALL","PARTNER","FESTIVALS"}')
troca(r, 'townLifeV=v<0?0:v>4?4:v;PSPNativeMemLog("[TOWNLIFE] town_life=%d (0 off, 1 all, 2 shops, 3 partner, 4 festivals)"',
      'townLifeV=v<0?0:v>3?0:v;PSPNativeMemLog("[TOWNLIFE] town_life=%d (0 off, 1 all, 2 partner, 3 festivals)"')

# --- tela de titulo: logotipo largo desenhado com menos trabalho (mesma imagem)
troca(r, '#include "title_layers.h"\n', '#include "title_layers.h"\n#include "remix_titulo.h"\n')
troca(r, 'return SS3DS_Title2D(', 'return RemixTitle2D(')
troca(r, 'static void drawEngineB(){\n', 'static void drawEngineB(){\n if(!P3DS_InTitle)RemixTitleFree();\n')
troca(r, 'if(++n%300==0)PSPNativeMemLog("[TITLE2D]', 'if(++n%60==0)PSPNativeMemLog("[TITLE2D] camadas refeitas=%u reaproveitadas=%u",remixTitleFull,remixTitlePart),PSPNativeMemLog("[TITLE2D]')

# --- IVs e EVs no resumo: o Y troca os numeros da propria pagina, como no emerald3ds, em vez de abrir uma caixa
troca('ss3ds_glue.c', 'extern unsigned int sub_0208B278(unsigned int data);\n', 'extern unsigned int sub_0208B278(unsigned int data);\n#include "remix_ivs.h"\n')
troca('ss3ds_glue.c', '    P3DS_SumAlive = 4;\n', '    RemixIvs((unsigned char *)data, P3DS_SumAlive <= 0);\n    P3DS_SumAlive = 4;\n')
troca(r, 'static void drawSumIV(u32*img,int eye=0){', 'extern "C" {extern volatile int P3DS_SumPress;volatile int P3DS_SumPress;}static void drawSumIV(u32*img,int eye=0){')
troca(r, '{sumShow^=1;PSPNativeMemLog("[UI] summary IV/EV box %d",sumShow);}', 'P3DS_SumPress++;')
# --- caixas do resumo (IVs e fitas): o texto nitido do port saia por cima delas; com uma aberta, ele fica embaixo
troca(r, 'const unsigned gtNow=(topOk?1u:0u)|', 'const unsigned gtNow=(topOk&&!sumShow&&!P3DS_RibbonShown()?1u:0u)|')
troca('ribbons.c', 'void P3DS_RibbonDraw(unsigned *img) {\n', 'int P3DS_RibbonShown(void) { return sec >= 0 && onV && P3DS_SumOpen && haveValid; } /* remix */\nvoid P3DS_RibbonDraw(unsigned *img) {\n')
troca('ribbons.h', 'void P3DS_RibbonDraw(unsigned *img);\n', 'void P3DS_RibbonDraw(unsigned *img);\nint P3DS_RibbonShown(void); /* remix */\n')

# --- texto nitido: palavras separadas numa mesma linha (as opcoes LENTA, MEDIA e RAPIDA) viravam um bloco so quando
#     ficavam a ate 24 px, e as da direita saiam do lugar; dentro de uma frase, a distancia nao passa de uns 12 (com 16,
#     TERRESTRE puxava VOADOR no Palco de Batalha)
troca('ss3ds_gametext.c', 'g2->y != prev->y || g2->x - prev->x > 24 || nameGap', 'g2->y != prev->y || g2->x - prev->x > 14 || nameGap')

# --- abas do menu: so o que foi aprovado, em portugues (menu_pt.py)
ini = 'static const SAppTab kTabs[kTotalTabs]={\n'
if textos[r].count(ini) != 1:
    sys.exit('base limpa: kTabs nao encontrado')
a = textos[r].index(ini) + len(ini)
b = textos[r].index('\n};', a)
port_linhas = {x[0]: x for x in re.findall(r'\{(\w+),"((?:[^"\\]|\\.)*)","((?:[^"\\]|\\.)*)"\}', textos[r][a:b])}
fora = {'58', '129', 'kXmasItem', 'kTasksItem'}
usadas = {x[0] for aba in menu_pt.LINHAS for x in aba}
if set(port_linhas) - usadas != fora:
    sys.exit(f'base limpa: linhas do menu sem decisao: {sorted((set(port_linhas) - usadas) ^ fora)}')
saida = []
for aba in menu_pt.LINHAS:
    saida.append(' {%d,{%s}}' % (len(aba), ',\n     '.join('{%s,"%s","%s"}' % (it, menu_pt.em_c(nome), menu_pt.em_c(dica)) for it, nome, dica in aba)))
textos[r] = textos[r][:a] + ',\n'.join(saida) + textos[r][b:]
troca(r, '{"LOOK","BATTLE","PLAY","SYSTEM","DEBUG"}', '{%s}' % ','.join('"%s"' % menu_pt.em_c(x) for x in menu_pt.ABAS))
#     os valores: so o desenho muda; as chaves do config.txt e o log ficam como no port
troca(r, 'static void runApp(const u32*top,int mode,bool gpu){\n',
      'static const char*remixValor(const char*v){/* remix */\n static const char*const t[][2]={%s};\n for(auto&k:t)if(!strcmp(k[0],v))return k[1];return v;}\nstatic void runApp(const u32*top,int mode,bool gpu){\n'
      % ','.join('{"%s","%s"}' % (x, menu_pt.em_c(y)) for x, y in menu_pt.VALORES.items()))
troca(r, 'prettyLab(labs[i],mItems[it].lab[val[it]],sizeof labs[i]);', 'snprintf(labs[i],sizeof labs[i],"%s",remixValor(mItems[it].lab[val[it]]));')
u = 'ss3ds_settings_ui.h'
troca(u, '!strcmp(v, "Off")', '!strcmp(v, "N\\343o")')
troca(u, '!strcmp(v, "On")', '!strcmp(v, "Sim")')
troca(u, 'n == 1 ? "1 setting" : "%d settings"', 'n == 1 ? "1 op\\347\\343o" : "%d op\\347\\365es"')
troca(u, '{ "L R", "tab" }, { "A", "change" }, { "B", "close" }', '{ "L R", "aba" }, { "A", "mudar" }, { "B", "fechar" }')
troca(u, '"SETTINGS"', '"CONFIGURA\\307\\325ES"')
troca(u, 'suiSWidth(T, "GAME PAUSED"), Y0 + 3, "GAME PAUSED"', 'suiSWidth(T, "JOGO PAUSADO"), Y0 + 3, "JOGO PAUSADO"')
troca(u, '"Pok\\xe9mon SoulSilver for New 3DS"', '"Pok\\351mon SoulSilver no New 3DS"')
troca(u, '"Build %d", run); snprintf(c2, sizeof c2, "%s %d, %s", mon, day, yr);',
      '"Vers\\343o %d", run); { const char *const mm = "JanFebMarAprMayJunJulAugSepOctNovDec", *q = mon[0] ? strstr(mm, mon) : 0; snprintf(c2, sizeof c2, "%02d/%02d/%s", day, q ? (int)(q - mm) / 3 + 1 : 0, yr); }')
troca(u, '"Changes are saved when you close."', '"As mudan\\347as s\\343o salvas ao fechar."')
#     letras com acento: Latin-1 e a fonte do jogo estao na mesma ordem a partir do A com crase
troca('p3ds_gamefont.c', "/* Latin-1 e acute: Pok\\xe9mon */ }\n  return 0; }", "/* Latin-1 e acute: Pok\\xe9mon */ }\n  if (c == 0x93 || c == 0x94) return 0x1b4 + c - 0x93;\n  if (c >= 0xC0 && c != 0xD7 && c != 0xF7) return 0x15F + c - 0xC0; /* remix */\n  return 0; }")

# --- leitura antecipada da batalha: o port so aprendia o que era lido ANTES do inicio dela, mas os arquivos da
#     propria batalha (180 ms de leitura no cartao) vem logo depois; aprende tambem os 4 s seguintes
z = 'romcache3ds.c'
troca(z, 'static void learnFill(u32 b, u32 k, u64 ticks) {\n',
      'static u64 remixBattleUntil; /* remix: ate quando as leituras contam como da entrada em batalha (thread do jogo) */\n'
      'static void learnFill(u32 b, u32 k, u64 ticks) {\n')
troca(z, 'mring[i].k = k; mring[i].t = now;\n',
      'mring[i].k = k; mring[i].t = now;\n    if (zt && now < remixBattleUntil) addRange(&zt[BZ], b, k);\n')
troca(z, 'const u64 now = svcGetSystemTick(); unsigned n = 0;\n',
      'const u64 now = svcGetSystemTick(); unsigned n = 0; remixBattleUntil = now + msT(4000);\n')

# --- textos em portugues do cartao (gancho 9540): entram depois do fim da ROM
troca(z, 'static void learnFill(u32 b, u32 k, u64 ticks);\n', 'static void learnFill(u32 b, u32 k, u64 ticks);\n#include "remix_textos.h"\n')
troca(z, 'u64 t0 = svcGetSystemTick(); clearerr(fp);\n    if (fseek(fp, (long)off, SEEK_SET) || fread(raBuf, 1, len, fp) != len) { clearerr(fp); return -1; }\n',
      'u64 t0 = svcGetSystemTick(); static FILE *pt[REMIX_ARQS];\n    if (!remixLer(fp, pt, off, raBuf, len)) return -1;\n')
troca(z, '        clearerr(fp);\n        if (fseek(fp, (long)off, SEEK_SET) || fread(stg[slot].buf, 1, len, fp) != len) {',
      '        static FILE *pt[REMIX_ARQS];\n        if (!remixLer(fp, pt, off, stg[slot].buf, len)) {')
troca(z, '    int r = rcRead(fp, romSize, pos, dst, len);\n',
      '    int r = rcRead(fp, romSize, pos, dst, len);\n    if (r < 0 && rtFim && pos >= rtRom) { static FILE *pt[REMIX_ARQS]; if (remixLer(fp, pt, pos, dst, len)) r = (int)len; }   /* cache desligado */\n')

# --- texto nitido: o jogo solta a janela e deixa a caixa na tela (HoldMsg: loja, menus de escolha); o port apagava o registro
#     sem devolver as letras a imagem, e a caixa ficava vazia. restoreVram so escreve se a memoria ainda for daquela janela
troca('ss3ds_gametext.c', '{ if (gWin[i].loose) snapLoose(&gWin[i]); freeWin(&gWin[i]); }\n    ulk();\n}\n/* the buffer to copy',
      '{ if (gWin[i].loose) snapLoose(&gWin[i]); else restoreVram(&gWin[i]); /* remix */ freeWin(&gWin[i]); }\n    ulk();\n}\n/* the buffer to copy')

#     Janelas de telas diferentes usam os mesmos blocos da memoria de video. Sem as letras, a janela nova fica tao vazia quanto a
#     velha: o registro velho achava que a memoria ainda era dele e devolvia as letras antigas (restos na busca da Pokedex).
#     A copia mais nova passa a ser a dona dos blocos
troca('ss3ds_gametext.c', '        if (w->shown != w->pend) gGen++;\n        w->shown = w->pend; w->pend = 0;\n    }\n',
      '        if (w->shown != w->pend) gGen++;\n        w->shown = w->pend; w->pend = 0;\n    }\n'
      '    for (int i = 0; vram && i < kWins; i++) { GtWin *o = &gWin[i];   /* remix */\n'
      '        if (o == w || !o->used || !o->vValid || !o->vram || o->vram >= (const u8 *)vram + size || (const u8 *)vram >= o->vram + o->vSize) continue;\n'
      '        o->vValid = 0; o->shown = 0; gGen++; }\n')

#     Tela do nome: ao trocar de pagina, o teclado que sai fica guardado por cima do campo do nome, e o jogo o esconde ali com uma
#     janela do DS. O texto nitido olhava so a prioridade e escondia as letras digitadas: quem esta escondido nao cobre
g = 'ss3ds_gametext.c'
troca(g, 'GtBg cov[3]; int nc = 0;', 'GtBg cov[3]; int covB[3]; int nc = 0;')
troca(g, '(o.prio == g.prio && ob < b)) cov[nc++] = o; }', '(o.prio == g.prio && ob < b)) { covB[nc] = ob; cov[nc++] = o; } }')
troca(g, 'covered = bgOpaque(V, vmask, &cov[k], sx, sy);', 'covered = winShows(R, dc, covB[k], sx, sy) && bgOpaque(V, vmask, &cov[k], sx, sy); /* remix */')
troca(g, 'g->prio < o->prio) covered = bgOpaque(V, vmask, g, X, Y); }', 'g->prio < o->prio) covered = winShows(R, dc, b, X, Y) && bgOpaque(V, vmask, g, X, Y); } /* remix */')
#     Nomes das caixas de batalha e outros textos feitos de sprites: cada bloco de 8x8 era reconhecido sozinho. Se so uma parte
#     do texto era reconhecida, ela saia em 1:1 e o resto ficava na imagem ampliada, com as letras cortadas. Cada bloco guarda
#     quais vizinhos dele tinham letras (1 esquerda, 2 direita, 4 cima, 8 baixo); faltando um, o texto todo fica na imagem
troca(g, 'u16 next; u8 used, x0, x1; } GtRec;', 'u16 next; u8 used, x0, x1, viz; } GtRec;')
troca(g, 'typedef struct { int16_t x, y; u16 rec; u8 eng, scr, pal, prio, semi, hf, vf; } GtOt;', 'typedef struct { int16_t x, y; u16 rec, gi; u8 eng, scr, pal, prio, semi, hf, vf, fora; } GtOt;')
troca(g, 'static void recAdd(const u8 *full, const u8 *ers) {', 'static void recAdd(const u8 *full, const u8 *ers, unsigned viz) {')
troca(g, 'if (r) { r->seen = gObjFrame; return; }', 'if (r) { r->seen = gObjFrame; r->viz &= (u8)viz; return; }')
troca(g, 'r->used = 1; r->x0 = 7; r->x1 = 0;', 'r->used = 1; r->viz = (u8)viz; r->x0 = 7; r->x1 = 0;')
troca(g, '/* a window on no BG: keep each of its tiles', '''/* remix: este bloco da janela tem letras? (o mesmo teste de snapLoose) */
static int temLetra(const GtWin *w, int tx, int ty) {
    const int W = w->wT, wpx = W * 8; if (tx < 0 || ty < 0 || tx >= W || ty >= w->hT) return 0;
    for (int py = 0; py < 8; py++) for (int px = 0; px < 8; px++) { const int X = tx * 8 + px, Y = ty * 8 + py, i = Y * wpx + X; const unsigned u = w->und[i];
        if (u != kNoInk && w->val[i] != u && nibAt((const u8 *)w->buf, W, X, Y) == w->val[i]) return 1; }
    return 0;
}
/* a window on no BG: keep each of its tiles''')
#     O port guarda os blocos com letras e, com a lista cheia, descarta os mais antigos um a um: um nome perdia so uma parte.
#     O dobro de lugares, e o log diz quantos blocos de cada nome (janela de 8x2) foram guardados e quantos ja sairam
troca(g, 'enum { kRec = 1024,', 'enum { kRec = 2048,')
troca(g, 'static unsigned gObjErased, gObjRecs, gObjBack;', 'static unsigned gObjErased, gObjRecs, gObjBack, gObjFora;')
troca(g, '        gRecN--; }\n', '        gRecN--; gObjFora++; }\n')
troca(g, 'void P3DS_GtRemove(const void *buf) {\n', 'static unsigned gRecN, gObjFora; /* remix: definidas adiante */\nvoid P3DS_GtRemove(const void *buf) {\n')
troca(g, 'if (gWin[i].loose) snapLoose(&gWin[i]); else restoreVram(&gWin[i]); /* remix */',
      'if (gWin[i].loose) { snapLoose(&gWin[i]); if (gWin[i].wT == 8 && gWin[i].hT == 2) { static unsigned lg; if (lg < 40) { lg++; '
      'PSPNativeMemLog("[GTEXT] remix: nome guardado, %u pontos; %u blocos na lista, %u descartados", gWin[i].nInk, gRecN, gObjFora); } } } else restoreVram(&gWin[i]); /* remix */')
troca(g, 'if (n) recAdd(full, ers); }', 'if (n) recAdd(full, ers, (unsigned)(temLetra(w, tx - 1, ty) | temLetra(w, tx + 1, ty) << 1 | temLetra(w, tx, ty - 1) << 2 | temLetra(w, tx, ty + 1) << 3)); }')
troca(g, "/* start of a present: find the text tiles visible sprites show", '''/* remix: tira da lista os blocos de um texto que nao foi reconhecido inteiro e devolve as letras deles a imagem */
static void soInteiros(unsigned *sig) {
    static u8 volta[kObjT0 + kObjT1]; static const s8 dx[4] = { -8, 8, 0, 0 }, dy[4] = { 0, 0, -8, 8 };
    if (gOtN > 256) return;                                              /* texto demais para comparar a cada quadro */
    int mudou = 1, tirou = 0;
    while (mudou) { mudou = 0;
        for (unsigned a = 0; a < gOtN; a++) { GtOt *o = &gOt[a]; if (o->fora) continue;
            if (volta[o->gi]) { o->fora = 1; mudou = 1; continue; }
            const unsigned viz = gRec[o->rec].viz;
            for (int k = 0; k < 4 && !o->fora; k++) { if (!(viz & (1u << k))) continue;
                const int x = o->x + (o->hf ? -dx[k] : dx[k]), y = o->y + (o->vf ? -dy[k] : dy[k]); int tem = 0;
                if (x <= -80 || x >= 328 || y <= -8 || y >= 192) continue;   /* fora da tela */
                for (unsigned b = 0; b < gOtN && !tem; b++) tem = !gOt[b].fora && gOt[b].eng == o->eng && gOt[b].x == x && gOt[b].y == y;
                if (!tem) { o->fora = 1; volta[o->gi] = 1; mudou = tirou = 1; } } } }
    if (!tirou) return;
    unsigned n = 0;
    for (unsigned k = 0; k < gErN; k++) { const unsigned gi = gErList[k], e = gi >= kObjT0; u8 *V = P3DS_GtObjVram((int)e);
        if (!volta[gi]) { gErList[n++] = (u16)gi; continue; }
        if (gEr[gi] && V) memcpy(V + (gi - (e ? kObjT0 : 0)) * 32, gRec[gEr[gi] - 1].full, 32);
        gEr[gi] = 0; volta[gi] = 0; }
    gErN = n; n = 0;
    for (unsigned a = 0; a < gOtN; a++) if (!gOt[a].fora) gOt[n++] = gOt[a];
    gOtN = n; sig[0] = fnv(sig[0], n + 1); sig[1] = fnv(sig[1], n + 1);
    static unsigned lg; if (lg < 12) { lg++; PSPNativeMemLog("[GTEXT] remix: texto de sprite incompleto ficou na imagem (%u blocos nitidos)", n); }
}
/* start of a present: find the text tiles visible sprites show''')
troca(g, 'o->rec = (u16)(ri - 1);\n', 'o->rec = (u16)(ri - 1); o->gi = (u16)gi; o->fora = 0;\n')
troca(g, '    gOtSig[0] = sig[0]; gOtSig[1] = sig[1];\n', '    soInteiros(sig);\n    gOtSig[0] = sig[0]; gOtSig[1] = sig[1];\n')

# --- laterais da evolucao e da troca. Na evolucao, o port ainda se achava em batalha e repetia blocos soltos do fundo de um
#     lado, com preto do outro; na troca, cada lado passava da cor da borda para o preto conforme a animacao. Agora as duas
#     continuam a cor da borda da imagem, linha por linha, sem escolher de novo a cada quadro
troca(r, 'static void wideFill(const u32*C){', 'extern "C" {volatile int P3DS_RemixLados;} /* remix: quadros que faltam; RemixEvolucao renova */\nstatic bool ladosNow;\nstatic void wideFill(const u32*C){')
troca(r, 'const bool clamp=P3DS_WideEdgeClamp||clampOn[side];', 'const bool clamp=P3DS_WideEdgeClamp||ladosNow||clampOn[side];')
troca(r, 'const bool namingNow=P3DS_WideScreenName&&!strcmp(P3DS_WideScreenName,"naming");\n',
      'const bool namingNow=P3DS_WideScreenName&&!strcmp(P3DS_WideScreenName,"naming");\n'
      ' ladosNow=P3DS_RemixLados>0||(P3DS_WideScreenName&&!strcmp(P3DS_WideScreenName,"trade"));if(P3DS_RemixLados>0)P3DS_RemixLados--;if(ladosNow)P3DS_PlateOn=0; /* remix */\n')
troca(r, 'if(wideCfg>0&&!namingNow&&!P3DS_InIntroMovie', 'if(wideCfg>0&&!namingNow&&!ladosNow&&!P3DS_InIntroMovie')
troca(r, 'else if(wideCfg>0&&P3DS_ScaleMode()==1&&P3DS_InWideKind>0', 'else if(wideCfg>0&&!ladosNow&&P3DS_ScaleMode()==1&&P3DS_InWideKind>0')

#     Tela do nome: as letras soltas valem para o teclado e o campo (tela de baixo), nao para a pergunta da tela de cima
troca(g, 'const int nameGap = namingScr && prev', 'const int nameGap = namingScr && e == 0 && prev')

# --- tela larga: a caixa de golpes do PC (BG2, que desliza) ficava longe da borda direita, e a barra do item na tela da
#     equipe so chegava as bordas ate a linha 192 da figura; os lados esticam e o conteudo continua no centro
w = 'ss3ds_widelayouts.h'
troca(w, 'WL_MOVE(0x1, 0, 192, 0, 256, -32), WL_OBJS(0, 192, 0, 256, -32) };',
      'WL_MOVE(0x1, 0, 192, 0, 256, -32), WL_OBJS(0, 192, 0, 256, -32),\n    WL_MOVE(0x4 | WL_SCREEN, 0, 192, 0, 256, 32) };')
troca(w, 'WL_MOVE(0x1, 0, 192, 0, 16, -32), WL_FILL(0x1, 0, 192, -16, 48, 16), WL_MOVE(0x1, 0, 192, 16, 256, 32),',
      'WL_MOVE(0x1, 0, 256, 0, 16, -32), WL_FILL(0x1, 0, 256, -16, 16, 16), WL_FILL(0x1, 0, 256, 240, 272, 239), WL_MOVE(0x1, 0, 256, 240, 256, 32),')

# --- painel Y da batalha: pagina CAMPO (battle_field, gancho 9563) com atributos, clima e turnos
cat = 'ss3ds_catchui.h'
troca('psp_ctru.c', 'volatile int P3DS_DmgInfo[32];', 'volatile int P3DS_CampoInfo[48]; /* remix: gancho 9563 */\nvolatile int P3DS_DmgInfo[32];')
troca(cat, 'P_FOE, P_PARTY };', 'P_FOE, P_PARTY, P_CAMPO };')
troca(cat, 'kPageName[6] = {', 'kPageName[7] = {')
troca(cat, '"FOE", "PARTY" };', '"FOE", "PARTY", "CAMPO" };')
troca(cat, '/* ---- damage check ---- */\n', r"""/* ---- remix: CAMPO ---- */
static void campoPage(uint32_t *b, const SUiText &T, const int *p, const char *const *golpe, int nTab, const int *tabs, int cur) {
  static const char *const clima[6] = { "Sem clima", "Chuva", "Tempestade de areia", "Sol forte", "Granizo", "Neblina" };
  static const char *const atr[7] = { "Ataque", "Defesa", "Velocidade", "Atq. Esp.", "Def. Esp.", "Precis\343o", "Evas\343o" };
  static const uint8_t ordem[7] = { 0, 1, 3, 4, 2, 5, 6 };
  static const short nome[8] = { 115, 113, 219, 54, 366, 191, 390, 446 };
  char l[160]; frame(b, T, "CAMPO", "", 0, nTab, tabs, cur);
  card(b, 4, 25, 252, 42);
  if (p[2] > 0) snprintf(l, sizeof l, "%s: %d turno%s", clima[p[1] % 6], p[2], p[2] == 1 ? "" : "s"); else snprintf(l, sizeof l, "%s", clima[p[1] % 6]);
  T.draw(b, 12, 27, l, p[1] ? kGold : kDim, kSh);
  l[0] = 0; if (p[4]) snprintf(l, sizeof l, "%s %d", golpe[433], p[4]); else if (p[3]) snprintf(l, sizeof l, "%s %d", golpe[356], p[3]);
  if (l[0]) right(T, b, 244, 27, l, kTx, kSh);
  const bool dupla = p[30] || p[31]; card(b, 4, 45, 252, 113);
  for (int c = 0; c < 2; c++) { right(T, b, (dupla ? 98 : 88) + c * 122 - (dupla ? 14 : 0), 47, "Voc\352", kDim, kSh); right(T, b, 126 + c * 122, 47, "Rival", kDim, kSh); }
  for (int k = 0; k < 7; k++) { const int c = k / 4, x = 12 + c * 122, y = 59 + (k % 4) * 13; T.draw(b, x, y, atr[ordem[k]], kTx, kSh);
    for (int q = 0; q < 4; q++) { static const uint8_t lut[4] = { 0, 2, 1, 3 }; if (q % 2 && !dupla) continue; const int at = lut[q]; if (!p[28 + at]) continue;
      const int v = ((p[24 + at] >> (4 * ordem[k])) & 15) - 6; snprintf(l, sizeof l, v ? "%+d" : "0", v);
      right(T, b, (dupla ? x + 58 + q * 18 : x + 74 + (q / 2) * 34), y, l, v > 0 ? CC_RGB(84, 220, 120) : v < 0 ? CC_RGB(255, 140, 110) : kDim, kSh); } }
  card(b, 4, 116, 252, 169);
  for (int lado = 0; lado < 2; lado++) { const int *e = p + 8 + 8 * lado; int x = 52, y = 118 + lado * 25; bool tem = false; T.draw(b, 12, y, lado ? "Rival" : "Voc\352", kGold, kSh);
    for (int k = 0; k < 8; k++) if (e[k]) { if (k == 7) snprintf(l, sizeof l, "%s", golpe[nome[k]]); else snprintf(l, sizeof l, "%s %s%d", golpe[nome[k]], k == 5 || k == 6 ? "x" : "", e[k]);
      const int w = T.width(l); if (tem && x + w > 246) { if (y > 118 + lado * 25) break; x = 52; y += 12; } T.draw(b, x, y, l, kTx, kSh); x += w + 8; tem = true; }
    if (!tem) T.draw(b, 52, y, "Nenhum efeito", kDim, kSh); } }

/* ---- damage check ---- */
""")
troca(r, 'extern "C" volatile int P3DS_DmgInfo[32];\n', 'extern "C" volatile int P3DS_DmgInfo[32];\nextern "C" volatile int P3DS_CampoInfo[48]; /* remix */\n')
troca(r, 'int pg,n,kinds[4];u32 key;', 'int pg,n,kinds[6];u32 key;')
troca(r, 'char wn[24],wab[24],fn[24],fab[24],dn[24],hn[24];bool huntPg,dmgPg;', 'char wn[24],wab[24],fn[24],fab[24],dn[24],hn[24];bool huntPg,dmgPg,campoPg;int campo[48];')
troca(r, ' int k=0;if(tr){kinds[k++]=cc::P_FOE;', ' D.campoPg=P3DS_CfgInt("battle_field",0)&&P3DS_CampoInfo[0];for(int i=0;i<48;i++)D.campo[i]=P3DS_CampoInfo[i];\n'
      ' int k=0;if(D.campoPg&&!P3DS_CfgInt("catch_overlay",0)&&!P3DS_HuntOn()){}else if(tr){kinds[k++]=cc::P_FOE;')
troca(r, ' if(D.dmgPg)kinds[k++]=cc::P_DMG;*n=k;}', ' if(D.dmgPg)kinds[k++]=cc::P_DMG;if(D.campoPg)kinds[k++]=cc::P_CAMPO;*n=k;}')
troca(r, 'mx(D.dm.d,32);\n', 'mx(D.dm.d,32);if(D.campoPg)mx(D.campo,48);\n')
troca(r, 'cyGather(D,&tr,cy.kinds,&cy.n);cy.img=', 'cyGather(D,&tr,cy.kinds,&cy.n);if(!cy.n)return;cy.img=')
troca(r, 'static CyData D;bool tr;int kinds[4],n;cyGather(D,&tr,kinds,&n);', 'static CyData D;bool tr;int kinds[6],n;cyGather(D,&tr,kinds,&n);if(!n){cyClose("no page");return nullptr;}')
troca(r, 'case cc::P_FOE:cc::foePage(', 'case cc::P_CAMPO:cc::campoPage(cy.img,T,D.campo,kP3dsMove,cy.n,cy.kinds,cy.pg);break;\n   case cc::P_FOE:cc::foePage(')
troca(r, '(P3DS_CfgInt("catch_overlay",0)||P3DS_HuntOn()))cyOpen();', '(P3DS_CfgInt("catch_overlay",0)||P3DS_CfgInt("battle_field",0)||P3DS_HuntOn()))cyOpen();')

# --- nome de quem fala (speaker_name, gancho 9565): etiqueta encostada na caixa de texto
troca('psp_ctru.c', 'volatile int P3DS_CampoInfo[48];', 'volatile char P3DS_FalaNome[24]; /* remix: gancho 9565 */\nvolatile char P3DS_PegarTexto[64]; /* remix: gancho 9561 */\nvolatile int P3DS_CampoInfo[48];')
troca(r, 'static void drawToast(u32*img,u64 now){\n', r"""#include "remix_fala.h"
extern "C" volatile char P3DS_FalaNome[24];
static void drawFala(u32*img){ /* remix */
 char t[24];for(int i=0;i<24;i++)t[i]=P3DS_FalaNome[i];t[23]=0;
 if(!t[0]||!P3DS_InField||P3DS_InBattle||!useGF())return;
 static uint8_t blocos[18*32];static u32 cores[16];static bool tem; /* com a caixa ja sumindo, vale a ultima moldura */
 if(RemixFalaMoldura((const uint8_t*)PSPNative_GfxRegisters,GPU::VRAMFlat_ABG,(const uint16_t*)GPU::Palette,blocos,cores))tem=true;
 if(!tem)return;
 const int w=P3DS_GameFontWidth(1,t)+2*RF_LADO+2,x0=6,y0=125;topTouch(); /* letra inteira: a de 3/4 perde tracos na tela larga */
 RemixFalaCaixa(img,x0,y0,w,13,blocos,cores);
 P3DS_GameFontDraw(img,256,256,192,x0+RF_LADO+1,y0+3,t,kMsgFg,kMsgSh,1,1);}
static void drawToast(u32*img,u64 now){
""")
troca(r, 'static void drawToast(u32*img,u64 now){\n', r"""#include "ss3ds_version.h"
static void drawVersao(u32*img){ /* remix: versao no canto da tela de titulo */
 if(!P3DS_InTitle||!useGF())return;
 static const char t[]="HGSS Remix " SS3DS_VERSION;
 const int x=252-P3DS_GameFontWidth(1,t),y=2;topTouch();P3DS_GameFontDraw(img,256,256,192,x,y,t,0x00FFFFFFu,0x00602010u,1,1);
 if(titleWideValid&&!(reg16(0x106C)>>14&&(reg16(0x106C)&31))){static const char a[]="Remix por CARLOS MOZART";P3DS_GameFontDraw(img,256,256,192,252-P3DS_GameFontWidth(1,a),177,a,0x00FFFFFFu,0x00602010u,1,1);}}
static void drawToast(u32*img,u64 now){
""")
# --- quem achou item com a Habilidade Pegar (gancho 9561): etiqueta no alto, com o desenho da do emerald3ds
troca(r, 'static void drawToast(u32*img,u64 now){\n', r"""extern "C" volatile char P3DS_PegarTexto[64];
static void drawPegar(u32*img){ /* remix */
 char t[64];for(int i=0;i<64;i++)t[i]=P3DS_PegarTexto[i];t[63]=0;
 if(!t[0]||!P3DS_InField||P3DS_InBattle||!useGF())return;
 const int x0=8,y0=6;int w=P3DS_GameFontWidth(1,t)+13;const bool cabe=w<=240;if(!cabe)w=P3DS_GameFontWidth34(1,t)+13;if(w>240)w=240;topTouch(); /* a letra reduzida so fica se a inteira nao couber */
 for(int y=1;y<20;y++){const int c=y==1||y==19?2:y==2||y==18?1:0;
  for(int x=c;x<w-c;x++)img[(y0+y)*256+x0+x]=y>=3&&y<18&&x>=2&&x<w-2?0x00FFFFFFu:0x00948068u;}
 if(cabe)P3DS_GameFontDraw(img,256,256,192,x0+6,y0+3,t,kMsgFg,kMsgSh,1,1);
 else P3DS_GameFontDraw34(img,256,256,192,x0+6,y0+5,t,kMsgFg,1);}
static void drawToast(u32*img,u64 now){
""")
troca(r, 'drawToast(tt,nowT);if(stereo)drawToast((u32*)eyeR,nowT);', 'drawVersao(tt);if(stereo)drawVersao((u32*)eyeR);drawFala(tt);if(stereo)drawFala((u32*)eyeR);drawPegar(tt);if(stereo)drawPegar((u32*)eyeR);drawToast(tt,nowT);if(stereo)drawToast((u32*)eyeR,nowT);')

# --- painel da tela de baixo em portugues (painel_pt.py); por ultimo, porque as trocas acima procuram o ingles
golpes, habilidades, naturezas, artigos = {}, {}, {}, {}
ferramentas = aqui.parents[2] / 'tools'
if (ferramentas / 'localize_portuguese.py').exists():
    sys.path.insert(0, str(ferramentas))
    import localize_portuguese
    golpes, habilidades, naturezas, artigos = ({i: t[2] for i, t in localize_portuguese.ler_catalogo(localize_portuguese.CATALOGOS / n)[1].items()}
                                      for n in ('0750.txt', '0720.txt', '0034.txt', '0223.txt'))
painel_pt.aplicar(troca, carrega, textos, golpes, habilidades, naturezas)
avisos_pt.aplicar(troca, artigos)

# --- DexNav: quem aparece na busca e um dos Selvagens visiveis (wild_vis). Com eles desligados, a busca ficava em
#     "Procurando..." para sempre; agora o painel e o aviso dizem o que ligar.
carrega('ss3ds_dexnav.h')
carrega('ss3ds_pgmap.h')
troca('ss3ds_dexnav.h', '  dnToast("Procurando %s", dnName(sp));',
      '  if (P3DS_WildVisCfg(0)) dnToast("Procurando %s", dnName(sp)); else dnToast("Ligue os Selvagens vis\\355veis");')
troca('ss3ds_pgmap.h', '    case 1: snprintf(l1, sizeof l1, "Procurando...");',
      '    case 1: if (!P3DS_WildVisCfg(0)) { snprintf(l1, sizeof l1, "Ligue os Selvagens vis\\355veis"); snprintf(l2, sizeof l2, "Menu L + R + Y, aba BATALHA."); break; }\n'
      '      snprintf(l1, sizeof l1, "Procurando...");')
# --- Fala Facil: ao escolher a palavra, o jogo desloca a BG0 so nas 48 linhas de cima, linha a linha (HBlank). O port nao
#     roda essa funcao e a caixa de texto e o SAIR subiam 48 linhas, por cima da lista. O texto nitido usa um so
#     deslocamento por camada, entao nessa hora a BG0 mostra o texto do proprio DS.
troca('render3ds.cpp', 'static void hbSnap(){static unsigned lastSeq,idle,logN;',
      'extern "C" const char*P3DS_WideScreenName;\n'
      'static void hbSnap(){static unsigned lastSeq,idle,logN;\n'
      ' if(engineA.BGYPos[0]&&!strcmp(P3DS_WideScreenName,"easychat")){hbOn=true;hbReg=0x12;hbUnit=2;\n'
      '  for(unsigned y=0;y<192;y++)hbVal[y]=y<48?engineA.BGYPos[0]:0;return;}')
troca('ss3ds_gametext.c', 'unsigned cnt, hofs, vofs, W, H, cbase, sbase; };', 'unsigned cnt, hofs, vofs, W, H, cbase, sbase; int linha; };\n'
      'extern const char *P3DS_WideScreenName;')
troca('ss3ds_gametext.c', 'o->vofs = reg16(R + 0x12 + 4 * b) & 0x1FF;\n', 'o->vofs = reg16(R + 0x12 + 4 * b) & 0x1FF;\n'
      '    o->linha = !eng && !b && o->vofs && !strcmp(P3DS_WideScreenName, "easychat"); /* remix: so as 48 linhas de cima */\n')
troca('ss3ds_gametext.c', 'py = (unsigned)(sy + (int)g->vofs) & (g->H - 1);\n    const unsigned e',
      'py = (unsigned)(sy + (g->linha && sy >= 48 ? 0 : (int)g->vofs)) & (g->H - 1);\n    const unsigned e')
troca('ss3ds_gametext.c', '    return g.text && g.bpp8 == (int)w->bpp8', '    return !g.linha && g.text && g.bpp8 == (int)w->bpp8')
# --- aviso de efetividade em dupla: golpe que so mostra quem usa (Danca Petala) nao marca o proprio Pokemon
troca('render3ds.cpp', ' if(k<0)return;const int ty=P3DS_MoveHint[6+k];',
      ' if(k<0||(!P3DS_TargetHint[3]&&!P3DS_TargetHint[5]))return;const int ty=P3DS_MoveHint[6+k];')

# --- telas no jeito do emerald3ds (remix_telas.h, gancho 9571)
troca('psp_ctru.c', 'volatile int P3DS_CampoInfo[48];', """/* remix: gancho 9571 */
volatile int P3DS_RemixEfeito[16], P3DS_RemixMenu[8], P3DS_RemixLista[8], P3DS_RemixRepel; int P3DS_RemixCartao, P3DS_RemixFoto; int P3DS_RemixUltimaBola;
char P3DS_RemixBolaNome[32], P3DS_RemixListaNome[4][32]; volatile int P3DS_RemixBolas[56]; char P3DS_RemixBolasNome[24][32]; /* 9572 */
volatile int P3DS_RemixCaderno[24]; char P3DS_RemixCadernoNome[18][32], P3DS_RemixCadernoPista[18][200]; /* 9577 */
volatile int P3DS_CampoInfo[48];""")
#     efetividade: o resultado vem do jogo; "Efetivo" tambem aparece, e a opcao ganha "Sempre"
troca(r, '"type_hint",2,{"OFF","ON"}', '"type_hint",3,{"OFF","ON","ALWAYS"}')
troca(r, ' if(i>=MENU_N){const int v', ' if(i>=MENU_N||i==111){const int v')
troca(r, ' if(i>=MENU_N){P3DS_CfgWrite', ' if(i>=MENU_N||i==111){P3DS_CfgWrite')
troca(r, 'extern "C" volatile int P3DS_TargetHint[24];\n', 'extern "C" volatile int P3DS_TargetHint[24];\nextern "C" volatile int P3DS_RemixEfeito[16];\n')
troca(r, '  bm[i]=hintMult(ty,t1)*(t2<18&&t2!=t1?hintMult(ty,t2):2);}', '  bm[i]=P3DS_RemixEfeito[k*4+(P3DS_TargetHint[14+i]&3)];(void)t2;}')
troca(r, 'const int ty=P3DS_MoveHint[6+k];if(ty>=18||P3DS_MoveHint[10+k]<=0)return;', 'const int ty=P3DS_MoveHint[6+k];')
troca(r, 'if(bm[i]<0||bm[i]==4)continue;', 'if(bm[i]<0)continue;')
troca(r, 'const int mv=P3DS_MoveHint[2+k],ty=P3DS_MoveHint[6+k];if(mv<=0||mv>=468||ty>=18||P3DS_MoveHint[10+k]<=0)continue;', 'const int mv=P3DS_MoveHint[2+k];if(mv<=0||mv>=468)continue;')
troca(r, 'const int t1=P3DS_MoveHint[14+2*f],t2=P3DS_MoveHint[15+2*f];if(t1>=18)continue;', 'if(P3DS_MoveHint[14+2*f]>=18)continue;')
troca(r, '   int m=hintMult(ty,t1)*(t2<18&&t2!=t1?hintMult(ty,t2):2);/*', '   const int m=P3DS_RemixEfeito[k*4+1+2*f];/*')
troca(r, 'if(f==0||m>best)best=m;', 'if(m>best)best=m;')
troca(r, '  if(best<0||best==4)continue;\n', '  if(best<0)continue;\n')
textos[r] = textos[r].replace('m==8?"EFICAZ X2":', 'm==4?"EFETIVO":m==8?"EFICAZ X2":').replace('best==8?"EFICAZ X2":', 'best==4?"EFETIVO":best==8?"EFICAZ X2":')
troca(r, 'm==8?"Eficaz x2":"Eficaz x4";', 'm==4?"Efetivo":m==8?"Eficaz x2":"Eficaz x4";')
troca(r, 'm==8?SUI_RGB(48,168,84):SUI_RGB(30,192,70);', 'm==4?SUI_RGB(84,112,170):m==8?SUI_RGB(48,168,84):SUI_RGB(30,192,70);')
troca(r, 'else if(m<4)cc::triDn(img,px+5,py+3,SUI_RGB(255,255,255));else', 'else if(m<4)cc::triDn(img,px+5,py+3,SUI_RGB(255,255,255));else if(m==4)cc::rrect(img,px+6,py+3,px+12,py+7,2,SUI_RGB(255,255,255),SUI_RGB(255,255,255));else')
#     batalha, lista e Repelente
troca(r, 'static void hintSharpEnd(bool began){', 'static const SUiText kRtJogo={suiDraw,gw,suiDrawS,gwS};\nstatic void hintSharpEnd(bool began){')
troca(r, '#include "ss3ds_huntui.h"\n', '#include "ss3ds_huntui.h"\n#include "remix_telas.h"\n')
troca(r, ' drawTypeHint((u32*)bot);', ' drawMenuBatalha((u32*)bot);drawTypeHint((u32*)bot);')
troca(r, 'const u32*cyImg=cyFrame(txOk);', 'const u32*cyImg=cyFrame(txOk);if(!cyImg)cyImg=rtQuadro(txOk); /* remix */')
troca(r, '  if(cy.open)cyInput(kd,kh);\n', '  if(cy.open)cyInput(kd,kh);else if(rtL.aberta)rtTeclas(kd,kh);\n')
troca(r, 'if(cy.release&&!cy.open){const u32 m=', 'if(cy.release&&!cy.open){const u32 m=KEY_SELECT|KEY_CPAD_UP|KEY_CPAD_DOWN|KEY_CPAD_LEFT|KEY_CPAD_RIGHT|')
#     o SELECT que fecha o caderno (9577) nao pode chegar ao jogo e abrir de novo
troca('psp_ctru.c', 'if (P3DS_CatchMask) k &= ~(KEY_A | ', 'if (P3DS_CatchMask) k &= ~(KEY_SELECT | KEY_A | ')
troca(r, 'drawVersao(tt);if(stereo)drawVersao((u32*)eyeR);', 'drawVersao(tt);if(stereo)drawVersao((u32*)eyeR);drawRepel(tt);if(stereo)drawRepel((u32*)eyeR);')
#     foto do cartao: a tela de cima ja pronta, sem as laterais
troca(r, ' const u32 *top=(power&0x8000)?display[0]:display[1],*bot=(power&0x8000)?display[1]:display[0];\n',
      ' const u32 *top=(power&0x8000)?display[0]:display[1],*bot=(power&0x8000)?display[1]:display[0];\n if(P3DS_RemixFoto&&!bStale&&!(power&0x8000)){P3DS_RemixFoto=0;rtFoto(top);} /* remix */\n')
#     cartao do menu inicial na tela larga
troca(r, ' if(titleWideValid){P3DS_WideStrip[0]', ' if(rtCartaoLados()){P3DS_WideStrip[0]=P3DS_WideStrip[1]=rtLado;P3DS_WideFxOn=1;} /* remix */\n if(titleWideValid){P3DS_WideStrip[0]')
#     IVs e EVs: tocar no botao da pagina aberta faz o mesmo que o Y
troca(r, 'P3DS_SumPress++;prevK=k;}', """P3DS_SumPress++;prevK=k;
  static bool tq=true;const bool tn=(k&KEY_TOUCH)!=0;if(tn&&!tq){touchPosition tp;hidTouchRead(&tp);int x,y;if(touchToDS(tp.px,tp.py,&x,&y)&&x>=RT_ATR_X0&&x<RT_ATR_X1&&y>=RT_ATR_Y0)P3DS_SumPress++;}tq=tn;}""")
troca(r, '/* summary_ivs=1 (default 0 in SoulSilver)', 'static int touchToDS(int px,int py,int*x,int*y);enum{RT_ATR_X0=50,RT_ATR_X1=93,RT_ATR_Y0=165}; /* remix: botao ATRIBUTOS */\n/* summary_ivs=1 (default 0 in SoulSilver)')
#     menu de opcoes: grupos na faixa, com ZL e ZR, toque ou passando do fim da lista
troca(r, 'struct SAppTab{int n;SAppRow r[kMaxTabRows];};', 'struct SAppTab{int n;SAppRow r[kMaxTabRows];};\nstruct RemixGrupo{const char*nm;int ini,n;};enum{kMaxGrupos=6};struct RemixGrupos{int n;RemixGrupo g[kMaxGrupos];};\n'
      'static const RemixGrupos kGrupos[]={%s};' % ','.join('{%d,{%s}}' % (len(g), ','.join('{"%s",%d,%d}' % (menu_pt.em_c(nm), i, n) for nm, i, n in g)) for g in menu_pt.grupos()))
troca(r, 'const SAppTab&T=kTabs[tab];const int cnt=T.n;\n', """const RemixGrupos&G=kGrupos[tab];static int grp,grpTab=-1;if(grpTab!=tab){grpTab=tab;grp=0;}
  if(G.n>1&&(kd&(KEY_ZL|KEY_ZR))){grp=(grp+(kd&KEY_ZR?1:G.n-1))%G.n;sel=0;}
  if(G.n>1&&(kd&KEY_DUP)&&!sel){grp=(grp+G.n-1)%G.n;sel=G.g[grp].n;}else if(G.n>1&&(kd&KEY_DDOWN)&&sel==G.g[grp].n-1){grp=(grp+1)%G.n;sel=-1;}
  struct{int n;const SAppRow*r;}T={G.n?G.g[grp].n:kTabs[tab].n,kTabs[tab].r+(G.n?G.g[grp].ini:0)};int cnt=T.n;
""")
troca(r, '    else{/* tap a row', """    else if(G.n>1&&y<kSaListY-1){const int g=remixGrupoToque(kSuiText,&G.g[0].nm,sizeof(RemixGrupo),G.n,x);if(g>=0&&g!=grp){grp=g;sel=0;T.n=cnt=G.g[g].n;T.r=kTabs[tab].r+G.g[g].ini;}}
    else{/* tap a row""")
troca(r, 'if(t>=0&&t<NT&&t!=tab){tab=t;sel=0;', 'if(t>=0&&t<NT&&t!=tab){tab=t;grpTab=t;grp=0;sel=0;T.n=cnt=kGrupos[t].n?kGrupos[t].g[0].n:kTabs[t].n;T.r=kTabs[t].r;')
troca(r, 'suiAppBottom(bimg,kSuiText,kTabNm,NT,tab,cells,cnt,ltop);', '{const RemixGrupos&H=kGrupos[tab];suiAppBottom(bimg,kSuiText,kTabNm,NT,tab,cells,cnt,ltop,H.n>1?&H.g[0].nm:nullptr,sizeof(RemixGrupo),H.n,grp);}')
u = 'ss3ds_settings_ui.h'
troca(u, 'static void suiAppBottom(uint32_t *b, const SUiText &T, const char *const *tabs, int nt, int tab, const SUiCell *c, int n, int top) {\n', """/* remix: grupos; os nomes ficam a `passo` bytes um do outro */
static const char *remixGrupoNome(const char *const *g, int passo, int i) { return *(const char *const *)((const char *)g + i * passo); }
static int remixGrupoX(const SUiText &T, const char *const *g, int passo, int ng, int i) { /* larguras pelo texto; a sobra vai para todos */
  int soma = 0, x = 0; for (int k = 0; k < ng; k++) { const int w = suiSWidth(T, remixGrupoNome(g, passo, k)) + 6; soma += w; if (k < i) x += w; }
  return 3 + x + (250 - soma) * i / ng; }
static int remixGrupoToque(const SUiText &T, const char *const *g, int passo, int ng, int x) { for (int i = 0; i < ng; i++) if (x < remixGrupoX(T, g, passo, ng, i + 1)) return i; return -1; }
static void suiAppBottom(uint32_t *b, const SUiText &T, const char *const *tabs, int nt, int tab, const SUiCell *c, int n, int top, const char *const *grupos = nullptr, int passo = 0, int ng = 0, int g = 0) {
""")
troca(u, '  suiSDraw(T, b, 7, kSaBandY, tabs[tab], kSaWhite, kSaGreenO);\n  {', """  if (grupos) for (int i = 0; i < ng; i++) { const int x0 = remixGrupoX(T, grupos, passo, ng, i), x1 = remixGrupoX(T, grupos, passo, ng, i + 1); const char *const t = remixGrupoNome(grupos, passo, i);
    if (i == g) saBox(b, x0 + 1, kSaBandY + 1, x1 - 1, kSaBandY + kSaBandH, kSaWhite, kSaWhite, 1);
    suiSDraw(T, b, (x0 + x1 - suiSWidth(T, t)) / 2, kSaBandY, t, i == g ? kSaGreenO : kSaWhite, i == g ? kSaWhite : kSaGreenO); }
  else suiSDraw(T, b, 7, kSaBandY, tabs[tab], kSaWhite, kSaGreenO);
  if (!grupos) {""")
troca(u, 'static const char *const kKey[3][2] = { { "L R", "aba" }, { "A", "mudar" }, { "B", "fechar" } };\n  for (auto &k : kKey) {',
      'static const char *const kKey[4][2] = { { "L R", "aba" }, { "ZL ZR", "grupo" }, { "A", "mudar" }, { "B", "fechar" } };\n  for (auto &k : kKey) { if (!grupos && k[0][0] == \'Z\') continue;')

# --- cores e letras da interface (por ultimo: conta com os textos e telas ja no lugar)
interface.aplica(troca, textos, carrega)

if HG:
    for nome, velho in (('../full/Makefile', 'SoulSilver Remix'), ('ss3ds_settings_ui.h', 'Pok\\351mon SoulSilver')):
        if velho not in textos[nome]:
            sys.exit(f'base limpa: {nome}: nome da HeartGold: nao achei {velho!r}')
        textos[nome] = textos[nome].replace(velho, velho.replace('SoulSilver', 'HeartGold'))
    # O hg_build.sh desfaz as mudancas em pspoke-hg antes de compilar; as nossas voltam logo depois.
    hg = port / 'scripts/hg_build.sh'
    s, linha = hg.read_text(encoding='utf-8'), '  python3 "$ROOT/scripts/hg_rename.py" tree "$HG"\n'
    if 'REMIX_APLICAR' not in s:
        if s.count(linha) != 1:
            sys.exit('base limpa: hg_build.sh: fim da preparacao nao encontrado')
        hg.write_text(s.replace(linha, linha + '  python3 "${REMIX_APLICAR:?}" "$ROOT" pspoke-hg   # remix\n'), encoding='utf-8', newline='\n')

for nome, texto in textos.items():
    destino = port / rel / nome
    if destino.read_bytes() != texto.encode():
        destino.write_bytes(texto.encode())
        print('base limpa: alterado', nome)
# logo do remix na tela de titulo: remix_logo.png vira 1 byte por ponto + paleta 0xAABBGGRR. Em cores cheias seriam 140 KB,
# e a memoria fixa abaixo de 0x02800000 nao tem essa folga (mkld_ss.py recusa a ligacao).
from PIL import Image
_logo = Image.open(aqui / ('remix_logo_hg.png' if HG else 'remix_logo.png')).convert('RGBA').quantize(256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
_pal = _logo.getpalette('RGBA')
_pal += [0] * (1024 - len(_pal))
_px = [str(p) for p in _logo.tobytes()]
LOGO_H = (f'enum {{ REMIX_LOGO_W = {_logo.width}, REMIX_LOGO_H = {_logo.height} }};\nstatic const uint32_t remixLogoPal[256] = {{\n'
          + ',\n'.join(f'0x{_pal[i + 3]:02X}{_pal[i + 2]:02X}{_pal[i + 1]:02X}{_pal[i]:02X}' for i in range(0, 1024, 4))
          + '\n};\nstatic const uint8_t remixLogo[] = {\n' + ',\n'.join(','.join(_px[i:i + 32]) for i in range(0, len(_px), 32)) + '\n};\n')

for cab, usa in (('remix_cfg.h', 'psp_ctru.c'), ('remix_logo.h', 'render3ds.cpp'), ('remix_grava.h', 'psp_ctru.c'), ('remix_textos.h', 'romcache3ds.c'), ('remix_titulo.h', 'render3ds.cpp'), ('remix_fala.h', 'render3ds.cpp'), ('remix_ivs.h', 'ss3ds_glue.c'), ('remix_telas.h', 'render3ds.cpp'), ('remix_menu.h', 'render3ds.cpp')):
    texto = LOGO_H.encode() if cab == 'remix_logo.h' else (aqui / cab).read_bytes().replace(b'\r\n', b'\n')
    destino = port / rel / cab
    if not destino.exists() or destino.read_bytes() != texto:
        destino.write_bytes(texto)
        (port / rel / usa).touch()
# --- IA das batalhas: e codigo ARM traduzido, entao a correcao entra antes da traducao. O script do port percebe que o
#     port.py mudou, traduz e recompila tudo uma vez. As funcoes RemixAi* ficam no gancho 9560.
tradutor = port / pspoke / 'port/soulsilver-native-play/maploader'
INI, FIM, ALVO = '# remix: inicio\n', '# remix: fim\n', '# This Thumb BL lands on the shared epilogue'
s = (tradutor / 'port.py').read_text()
if INI in s:
    s = s[:s.index(INI)] + s[s.index(FIM) + len(FIM):]
if s.count(ALVO) != 1:
    sys.exit('base limpa: port.py: lugar da correcao da IA nao encontrado')
s = s.replace(ALVO, INI + r'''def remix_troca(funcao, velho, novo):
    # o pre-processador do C troca tabulacoes por espacos em alguns arquivos
    corpo = '\n'.join('\t' + ' '.join(l.split()) if l[:1].isspace() else l for l in bodies[funcao].split('\n'))
    if corpo.count(velho) != 1:
        raise SystemExit('remix: trecho nao encontrado em ' + funcao + ': ' + velho)
    bodies[funcao] = corpo.replace(velho, novo)


U8 = '\tlsl r0, r0, #0x18\n\tlsr r0, r0, #0x18\n'
SCORE = '\tbl RemixAiScore\n'
# Escolha do proximo Pokemon: as notas eram cortadas em 8 bits.
remix_troca('ov12_02258800', '\tadd r0, r1, r0\n' + U8, '\tadd r0, r1, r0\n' + SCORE)
remix_troca('ov12_02258800', '\tbl CalcMoveDamage\n\tlsl r0, r0, #0x18\n\tlsr r1, r0, #0x18\n', '\tbl CalcMoveDamage\n' + SCORE + '\tadd r1, r0, #0\n')
remix_troca('ov12_02258800', '\tbl ov12_02251D28\n' + U8, '\tbl ov12_02251D28\n' + SCORE)
# Tipo 2 do parceiro do alvo.
COMECO = ('_0221CC84:\n\tmov r1, #0x3d\n\tlsl r1, r1, #4\n\tldrb r1, [r4, r1]\n\tadd r0, r5, #0\n\tbl BattleSystem_GetBattlerIdPartner\n'
          '\tadd r1, r0, #0\n\tadd r0, r4, #0\n')
remix_troca('ov10_0221CB80', COMECO + '\tmov r2, #0x1b\n\tmov r3, #0\n\tbl GetBattlerVar\n', COMECO + '\tbl RemixAiPartnerType2\n')
# Busca da Pokedex em metros e quilos: RemixDex* (gancho 9590) desenha e devolve 1, ou devolve 0 e segue o original.
for funcao, nome in (('ov18_021EFD00', 'AlturaTexto'), ('ov18_021EFDB4', 'PesoTexto'), ('ov18_021F38F0', 'AlturaDigitos'), ('ov18_021F39C4', 'PesoDigitos')):
    remix_troca(funcao, '\tpush {r3, r4, r5, r6, r7, lr}\n', '\tpush {r3, r4, r5, r6, r7, lr}\n\tadd r4, r0, #0\n\tadd r5, r1, #0\n\tadd r6, r2, #0\n'
                '\tbl RemixDex' + nome + '\n\tcmp r0, #0\n\tbeq _Remix' + nome + '\n\tpop {r3, r4, r5, r6, r7, pc}\n_Remix' + nome + ':\n'
                '\tadd r0, r4, #0\n\tadd r1, r5, #0\n\tadd r2, r6, #0\n')
# Soltar no PC: guarda o item (gancho 9561).
remix_troca('ov14_021EC150', '\tbl ov14_021E6100\n', '\tbl RemixSoltar\n')
# Defeitos do original no mapa, na musica e nas animacoes (gancho 9587).
remix_troca('SoundSys_ToggleGBSounds', '\tbl PlayBGM\n', '\tbl RemixTocarBGM\n')
remix_troca('ov01_021F4AE4', '\tbl NARC_ReadFile\n', '\tbl NARC_ReadFile\n\tadd r0, r4, #0\n\tbl RemixTerreno\n')
remix_troca('sub_020659CC', '\tbl MapObject_ClearEndMovement\n', '\tbl RemixParceiroPara\n')
remix_troca('ov01_022059AC', '\tbl ov01_021F9048\n', '\tbl RemixParceiroAltura\n')
remix_troca('ov01_021F2B80', '\tadd r4, r0, #0\n\tldr r0, [r4, #0x40]\n', '\tadd r4, r0, #0\n\tbl RemixCachoeira\n\tldr r0, [r4, #0x40]\n')
remix_troca('ov07_0221C01C', '\tstr r3, [sp, #4]\n\tbl ov07_0221C69C\n', '\tstr r3, [sp, #4]\n\tadd r0, r3, #0\n\tbl RemixAnimComeco\n\tadd r0, r4, #0\n\tbl ov07_0221C69C\n')
remix_troca('ov07_0221C3C0', '\tpush {r3, lr}\n', '\tpush {r3, r4, lr}\n\tadd r4, r0, #0\n\tbl RemixAnimFim\n\tadd r0, r4, #0\n')
bodies['ov07_0221C3C0'] = bodies['ov07_0221C3C0'].replace('pop {r3, pc}', 'pop {r3, r4, pc}')
# Mystery Gift: o atraso sorteado de cada brilho era apagado logo depois.
remix_troca('ov74_0222B5F8', '\tadd r1, #0xb8\n\tmov r0, #0\n\tstr r0, [r1]\n', '')
# Fala Facil: as listas do menu sao refeitas na ordem portuguesa (RemixFalaFacil, gancho 9599).
remix_troca('sub_02091880', '\tbl sub_02091B44\n\tadd r0, r4, #0\n', '\tbl sub_02091B44\n\tadd r0, r4, #0\n\tbl RemixFalaFacil\n\tadd r0, r4, #0\n')
# Pokeathlon, Corrida de Revezamento: a trombada cansava, no time atingido, o Pokemon com o numero do corredor do outro
# time; agora cansa quem esta correndo (other->current, em 0x8b).
remix_troca('ov96_021FF764', '_021FF94C:\n\tldr r0, [sp, #0x14]\n\tmov r1, #0x1c\n', '_021FF94C:\n\tadd r0, r5, #0\n\tadd r0, #0x8b\n\tldrb r0, [r0]\n\tmov r1, #0x1c\n')
# Pokeathlon, Quebra-bloco: a reserva sem folego recebia a animacao 26, que so existe para quem joga (as da reserva vao
# de 0 a 18), ou um valor qualquer. Usa a 17, as gotas de suor, a unica de cansaco que ela tem.
remix_troca('ov96_0220BD38', '\tmov r0, #0x11\n\tstr r0, [sp, #4]\n', '\tmov r0, #0x11\n\tstr r0, [sp, #4]\n\tstr r0, [sp, #8]\n')
# Evolucao: a tarefa que roda a cada quadro avisa a tela larga (RemixEvolucao, gancho 9587).
remix_troca('sub_02075D08', '\tbl sub_02075E14\n', '\tbl sub_02075E14\n\tbl RemixEvolucao\n')
''' + FIM + ALVO)
if (tradutor / 'port.py').read_text() != s:
    (tradutor / 'port.py').write_text(s)
    print('base limpa: alterado port.py do tradutor')
args = json.loads((tradutor / 'arg-overrides.json').read_text())
novos = {**args, 'RemixAiScore': 1, 'RemixAiPartnerType2': 2, 'RemixFalaFacil': 1, 'RemixSoltar': 3, 'RemixTocarBGM': 1, 'RemixTerreno': 1, 'RemixParceiroPara': 1, 'RemixParceiroAltura': 1, 'RemixCachoeira': 1, 'RemixEvolucao': 0, 'RemixAnimComeco': 1, 'RemixAnimFim': 1, **{'RemixDex' + n: 3 for n in ('AlturaTexto', 'PesoTexto', 'AlturaDigitos', 'PesoDigitos')}}
if novos != args:
    (tradutor / 'arg-overrides.json').write_text(json.dumps(novos, indent=1) + '\n')

# --- arquivos novos do remix (remix_*.o): sempre na memoria, fora dos overlays. Sem isto, remontar as bibliotecas para em
#     "Unclassified object".
#     Com a arvore ja preparada, altera a copia dela: a do port nao tem o caminho da ROM e seria copiada por cima.
reg = port / pspoke / '.work/tree/test_out/soulsilver-native-overlays/build_registry.py'
if not reg.exists():
    reg = port / pspoke / 'port/soulsilver-native-overlays/build_registry.py'
s = reg.read_text()
VELHO, NOVO = "re.match(r'unk_(?:data_)?020[0-9a-fA-F]+\\.o$',name)", "re.match(r'(?:remix_\\w+|unk_(?:data_)?020[0-9a-fA-F]+)\\.o$',name)"
if NOVO not in s:
    if s.count(VELHO) != 1:
        sys.exit('base limpa: build_registry.py: classificacao nao encontrada')
    reg.write_text(s.replace(VELHO, NOVO))
    print('base limpa: alterado build_registry.py')

# --- banner 3D do menu HOME: contorno preto e olho do Lugia
ban = port / 'tools/banner3d'
cena = subprocess.run(['git', '-C', str(port), 'show', 'HEAD:tools/banner3d/scene.py'], check=True, capture_output=True).stdout.decode()
for velho, novo in [
        ('import pngio\n', 'import pngio\nimport remix_contorno  # remix\n'),
        ('        if max_tris and len(tris) > budget:\n', '        if who != "Lugia" and max_tris and len(tris) > budget:  # remix: o contorno reduz o Lugia\n'),
        ('        tw, th = pow2(w), pow2(h)\n', '        if name == "logo" and who == "Lugia":  # remix\n            rgba = bytearray(rgba)\n            remix_contorno.sem_estrela(rgba, w)\n        tw, th = pow2(w), pow2(h)\n'),
        ('        rt = linalg.quat_matrix(q_turn)\n', '        rt = linalg.quat_matrix(q_turn)\n        if who == "Lugia":  # remix\n            tris = remix_contorno.aplicar(tris, inst, frames[:flap_frames:3], mats, keep, images, budget, scale, rt)\n')]:
    if cena.count(velho) != 1:
        sys.exit(f'base limpa: scene.py: esperava uma vez: {velho[:80]!r}')
    cena = cena.replace(velho, novo)
contorno = (aqui / 'remix_contorno.py').read_text(encoding='utf-8')
velho = ban / 'remix_contorno.py'
if not velho.exists() or velho.read_text(encoding='utf-8') != contorno or (ban / 'scene.py').read_text(encoding='utf-8') != cena:
    velho.write_text(contorno, encoding='utf-8')
    (ban / 'scene.py').write_text(cena, encoding='utf-8')  # data nova: o Makefile refaz o banner
    print('base limpa: alterado banner 3D')

print('base limpa: plataforma ok')
