#!/usr/bin/env python3
"""Remix: base limpa na plataforma 3DS do port (soulsilver3ds/platform).

    python3 aplicar.py PASTA_DO_PORT

Parte sempre do arquivo do commit do port (git show HEAD:...), entao rodar de novo da o mesmo
resultado. Para com erro se um trecho esperado nao aparecer exatamente uma vez."""
import json
import re
import subprocess
import sys
from pathlib import Path

port = Path(sys.argv[1])
aqui = Path(__file__).resolve().parent
rel = 'soulsilver3ds/platform/'
textos = {}


def troca(nome, velho, novo):
    if nome not in textos:
        textos[nome] = subprocess.run(['git', '-C', str(port), 'show', 'HEAD:' + rel + nome], check=True, capture_output=True).stdout.decode()
    if textos[nome].count(velho) != 1:
        sys.exit(f'base limpa: {nome}: esperava uma vez, achei {textos[nome].count(velho)}: {velho[:90]!r}')
    textos[nome] = textos[nome].replace(velho, novo)


# --- configuracoes: fixas, depois config.txt, depois o inicio do remix, depois o do port
c = 'psp_ctru.c'
troca(c, 'int P3DS_CfgDefault(const char *key, int def) { for (',
      '#include "remix_cfg.h"\nint P3DS_CfgDefault(const char *key, int def) { int rv; if (RemixCfgFixed(key, &rv) || RemixCfgStart(key, &rv)) return rv; for (')
troca(c, 'int P3DS_CfgInt(const char *key, int def) {\n', 'int P3DS_CfgInt(const char *key, int def) {\n    { int rv; if (RemixCfgFixed(key, &rv)) return rv; }\n')
troca(c, 'int tbl = 0; if (!found) for (', 'int tbl = 0; if (!found && RemixCfgStart(key, &v)) tbl = 1; else if (!found) for (')
troca(c, 'void P3DS_CfgWrite(const char *key, int val) {\n', 'void P3DS_CfgWrite(const char *key, int val) {\n    { int rv; if (RemixCfgFixed(key, &rv)) return; }\n')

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

# --- town_life: 0 nada, 1 parceiro e festivais, 2 parceiro, 3 festivais (gancho 9520)
troca(r, '"town_life",5,{"OFF","ALL","SHOPS","PARTNER","FESTIVALS"}', '"town_life",4,{"OFF","ALL","PARTNER","FESTIVALS"}')
troca(r, 'townLifeV=v<0?0:v>4?4:v;PSPNativeMemLog("[TOWNLIFE] town_life=%d (0 off, 1 all, 2 shops, 3 partner, 4 festivals)"',
      'townLifeV=v<0?0:v>3?0:v;PSPNativeMemLog("[TOWNLIFE] town_life=%d (0 off, 1 all, 2 partner, 3 festivals)"')

# --- tela de titulo: logotipo largo desenhado com menos trabalho (mesma imagem)
troca(r, '#include "title_layers.h"\n', '#include "title_layers.h"\n#include "remix_titulo.h"\n')
troca(r, 'return SS3DS_Title2D(', 'return RemixTitle2D(')
troca(r, 'static void drawEngineB(){\n', 'static void drawEngineB(){\n if(!P3DS_InTitle)RemixTitleFree();\n')
troca(r, 'if(++n%300==0)PSPNativeMemLog("[TITLE2D]', 'if(++n%60==0)PSPNativeMemLog("[TITLE2D] camadas refeitas=%u reaproveitadas=%u",remixTitleFull,remixTitlePart),PSPNativeMemLog("[TITLE2D]')

# --- caixas do resumo (IVs e fitas): o texto nitido do port saia por cima delas; com uma aberta, ele fica embaixo
troca(r, 'const unsigned gtNow=(topOk?1u:0u)|', 'const unsigned gtNow=(topOk&&!sumShow&&!P3DS_RibbonShown()?1u:0u)|')
troca('ribbons.c', 'void P3DS_RibbonDraw(unsigned *img) {\n', 'int P3DS_RibbonShown(void) { return sec >= 0 && onV && P3DS_SumOpen && haveValid; } /* remix */\nvoid P3DS_RibbonDraw(unsigned *img) {\n')
troca('ribbons.h', 'void P3DS_RibbonDraw(unsigned *img);\n', 'void P3DS_RibbonDraw(unsigned *img);\nint P3DS_RibbonShown(void); /* remix */\n')

# --- texto nitido: palavras separadas numa mesma linha (as opcoes LENTA, MEDIA e RAPIDA) viravam um bloco so quando
#     ficavam a ate 24 px, e as da direita saiam do lugar; dentro de uma frase, a distancia nao passa de uns 12
troca('ss3ds_gametext.c', 'g2->y != prev->y || g2->x - prev->x > 24 || nameGap', 'g2->y != prev->y || g2->x - prev->x > 16 || nameGap')

# --- abas do menu: so o que foi aprovado
PAINEL = ' Needs the Bottom menu.'
abas = [
    ['2', 'kBottomSizeItem', '9', 'kAmbientWeatherItem', 'kTownShowerItem', 'kSeasonalTreesItem', 'kWeatherFxItem', '10', 'kStereoLookItem', '20'],
    [('113', 'Fix original bugs', 'Fixes battle and AI mistakes of the original games, such as Heavy Ball and Fire Fang.'),
     ('kWildMixItem', 'Harder bosses', 'Gym Leaders, the Elite Four and the Champion get stronger teams, above your level. Works from the next battle.'),
     ('kB2Item', 'Early Johto Pokemon', 'Johto Pokemon that only show up late appear before the League, from the next area on. PKHeX flags most of them; LEGAL ONLY keeps the ones it accepts.'),
     ('111', 'Move type hint', 'Shows on the move menu whether each move is effective on the foe.'),
     ('122', 'Damage check', 'Y in battle: a page with the damage estimate of each of your moves.'),
     ('57', 'Foe and catch info', 'Y in battle: details of the foe and the chance to catch it.'),
     ('97', 'Visible wild Pokemon', 'Wild Pokemon walk around the map. Walk into one to battle it.'),
     ('98', 'Visible at once', 'How many can be on the map at the same time.'),
     ('128', 'Alive wild Pokemon', 'They are solid and follow their habits. ON + TOWNS also fills towns.'),
     '100', 'kDexNavItem', '104',
     ('103', 'Shiny alert', 'Sound and message when a shiny Pokemon shows up, with the hunt counters.'),
     ('63', 'Encounter counter', 'Counts how many times you met each species.'),
     '123',
     ('110', 'Roamer + egg tracker', 'Shows the roaming Pokemon and the Day-Care egg odds on the JOHTO map.' + PAINEL),
     ('kBattleAreaItem', 'Battle area', 'Experimental. Shows the place you are in behind the Pokemon. Works from the next battle.'),
     'kBattleCameraItem', 'kUnionGuardItem',
     'kFps60AreaItem', 'kBAlphaItem'],
    ['23', '50',
     ('69', 'Hold B skips text', 'Holding B prints text at once and moves on. It never picks a choice.'),
     ('4', 'ZL run button', 'ZL turns running on and off, like the shoes button on the touch screen.'),
     '79', '106',
     ('28', 'Forget HM moves', 'HM moves can be replaced like any other move, without the Move Deleter.'),
     ('27', 'Friendship any time', 'Budew, Riolu and Chingling evolve by friendship by day or by night.'),
     ('29', 'Pokewalker shiny', 'Pokemon caught on the Pokewalker can be shiny, at the Shiny odds setting.'),
     '25',
     ('78', 'Fast Pokemon Center', 'The nurse greets you with a short question and skips the closing lines.'),
     ('24', 'Premier Ball per 10', 'One free Premier Ball for every 10 Poke Balls bought at once.'),
     ('70', 'Everstone always works', 'A parent holding an Everstone always passes its nature to the Egg.'),
     ('118', 'Destiny Knot', 'A parent holding a Destiny Knot passes five IVs to the Egg instead of three.'),
     ('114', 'Vitamins up to 252', 'Vitamins raise EVs up to 252 instead of 100. PKHeX may flag Pokemon with little experience.'),
     ('26', 'IV/EV on summary', 'Shows the exact IVs and EVs on the summary screen.'),
     '22',
     ('kTownLifeItem', 'Town life', 'Your partner reacts to weather and places; festival days bring guests and fireworks. Needs Visible wild Pokemon and Alive wild Pokemon.'),
     ('133', 'Contest helper', 'Bug-Catching Contest details on the bottom screen.' + PAINEL),
     ('124', 'Pokedex finder', 'Tap a Pokemon on the JOHTO map to see where, when and how often it appears.' + PAINEL),
     ('125', 'Egg tab', 'Day-Care Pokemon, egg odds and steps left to hatch, on the touch panel.' + PAINEL),
     ('132', 'Tap to Fly', 'Tap a place on the JOHTO map to fly there.' + PAINEL),
     ('130', 'Steady music', 'Music no longer gets quieter near water, trees and waterfalls.'),
     ('131', 'Even loudness', 'Evens out the music volume between areas.')],
    ['76', 'kHandlesItem', 'kMobilePcItem',
     ('kSlot2Item', 'GBA SLOT', 'Continue menu: pick a GBA game from the SD card for Pal Park. It uses a copy of the save, never the original.'),
     ('105', 'Low battery notice', 'Shows a message when the console battery is low.'),
     '109'],
    ['0', '51', 'kGtsPickerItem'],
]
ini = 'static const SAppTab kTabs[kTotalTabs]={\n'
if textos[r].count(ini) != 1:
    sys.exit('base limpa: kTabs nao encontrado')
a = textos[r].index(ini) + len(ini)
b = textos[r].index('\n};', a)
port_linhas = {x[0]: x for x in re.findall(r'\{(\w+),"((?:[^"\\]|\\.)*)","((?:[^"\\]|\\.)*)"\}', textos[r][a:b])}
fora = {'58', '129', 'kXmasItem', 'kTasksItem'}
usadas = {x if isinstance(x, str) else x[0] for aba in abas for x in aba}
if set(port_linhas) - usadas != fora:
    sys.exit(f'base limpa: linhas do menu sem decisao: {sorted((set(port_linhas) - usadas) ^ fora)}')
saida = []
for aba in abas:
    ls = [port_linhas[x] if isinstance(x, str) else x for x in aba]
    saida.append(' {%d,{%s}}' % (len(ls), ',\n     '.join('{%s,"%s","%s"}' % x for x in ls)))
textos[r] = textos[r][:a] + ',\n'.join(saida) + textos[r][b:]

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
#     as letras soltas valem para o teclado e o campo (tela de baixo), nao para a pergunta da tela de cima
troca(g, 'const int nameGap = namingScr && prev', 'const int nameGap = namingScr && e == 0 && prev')

# --- tela larga: a caixa de golpes do PC (BG2, que desliza) ficava longe da borda direita, e a barra do item na tela da
#     equipe so chegava as bordas ate a linha 192 da figura; os lados esticam e o conteudo continua no centro
w = 'ss3ds_widelayouts.h'
troca(w, 'WL_MOVE(0x1, 0, 192, 0, 256, -32), WL_OBJS(0, 192, 0, 256, -32) };',
      'WL_MOVE(0x1, 0, 192, 0, 256, -32), WL_OBJS(0, 192, 0, 256, -32),\n    WL_MOVE(0x4 | WL_SCREEN, 0, 192, 0, 256, 32) };')
troca(w, 'WL_MOVE(0x1, 0, 192, 0, 16, -32), WL_FILL(0x1, 0, 192, -16, 48, 16), WL_MOVE(0x1, 0, 192, 16, 256, 32),',
      'WL_MOVE(0x1, 0, 256, 0, 16, -32), WL_FILL(0x1, 0, 256, -16, 16, 16), WL_FILL(0x1, 0, 256, 240, 272, 239), WL_MOVE(0x1, 0, 256, 240, 256, 32),')

for nome, texto in textos.items():
    destino = port / rel / nome
    if destino.read_bytes() != texto.encode():
        destino.write_bytes(texto.encode())
        print('base limpa: alterado', nome)
for cab, usa in (('remix_cfg.h', 'psp_ctru.c'), ('remix_textos.h', 'romcache3ds.c'), ('remix_titulo.h', 'render3ds.cpp')):
    texto = (aqui / cab).read_bytes().replace(b'\r\n', b'\n')
    destino = port / rel / cab
    if not destino.exists() or destino.read_bytes() != texto:
        destino.write_bytes(texto)
        (port / rel / usa).touch()
# --- IA das batalhas: e codigo ARM traduzido, entao a correcao entra antes da traducao. O script do port percebe que o
#     port.py mudou, traduz e recompila tudo uma vez. As funcoes RemixAi* ficam no gancho 9560.
tradutor = port / 'pspoke/port/soulsilver-native-play/maploader'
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
        raise SystemExit('remix: trecho da IA nao encontrado em ' + funcao + ': ' + velho)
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
''' + FIM + ALVO)
if (tradutor / 'port.py').read_text() != s:
    (tradutor / 'port.py').write_text(s)
    print('base limpa: alterado port.py do tradutor')
args = json.loads((tradutor / 'arg-overrides.json').read_text())
novos = {**args, 'RemixAiScore': 1, 'RemixAiPartnerType2': 2, **{'RemixDex' + n: 3 for n in ('AlturaTexto', 'PesoTexto', 'AlturaDigitos', 'PesoDigitos')}}
if novos != args:
    (tradutor / 'arg-overrides.json').write_text(json.dumps(novos, indent=1) + '\n')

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
