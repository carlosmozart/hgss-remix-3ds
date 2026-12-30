"""Remix: a interface que veio do port em branco, prata e dourado, com letras legiveis. Usado por aplicar.py.

Papeis: branco = fundo de linhas e cartoes; prata = fundo da tela e botoes; grafite (prata escuro) = faixas de titulo, com letra
branca; dourado = o que esta escolhido ou ligado, com letra escura. Vermelho, azul e verde ficam so onde sao informacao: PS, tipos,
clima, vantagem de tipo, pinos do mapa."""
import re

GRAFITE, GRAFITE2, OURO, OURO2, TINTA_OURO = '92, 99, 120', '62, 68, 86', '255, 212, 92', '206, 148, 32', '64, 40, 0'

# menu L + R + Y (kSa) e telas de escolha do port (kSui)
CORES = {
    'kSaInk': '74, 80, 98', 'kSaText': '20, 24, 36', 'kSaPaper': '255, 255, 255', 'kSaPaperLo': '238, 241, 247', 'kSaEdge': '172, 180, 196',
    'kSaGreen': OURO, 'kSaGreenD': OURO2, 'kSaGreenO': TINTA_OURO, 'kSaBandA': GRAFITE, 'kSaBandB': GRAFITE2,
    'kSaMintA': '240, 243, 248', 'kSaMintB': '196, 203, 217', 'kSaSelFill': '255, 246, 214', 'kSaOffFill': '222, 226, 234', 'kSaDim': '70, 76, 92',
    'kSaGold': '255, 222, 130', 'kSaMint': '236, 239, 245',
    'kSuiBgTop': '240, 243, 248', 'kSuiBgBot': '196, 203, 217', 'kSuiStripe': '250, 251, 254', 'kSuiHead': GRAFITE, 'kSuiHeadLine': OURO2,
    'kSuiTabTx': '236, 239, 245', 'kSuiTabTxSh': '40, 44, 58', 'kSuiTabOn': '255, 246, 214', 'kSuiTabOnEdge': OURO2, 'kSuiTabOnTx': TINTA_OURO,
    'kSuiTabOnSh': '244, 226, 176', 'kSuiCell': '255, 255, 255', 'kSuiCellLo': '232, 236, 243', 'kSuiEdge': '130, 138, 158', 'kSuiSelEdge': OURO2,
    'kSuiSelCell': '255, 246, 214', 'kSuiSelLo': '255, 230, 160', 'kSuiName': '20, 24, 36', 'kSuiNameSh': '214, 218, 228', 'kSuiVal': '120, 76, 0',
    'kSuiValSh': '240, 222, 176', 'kSuiArrow': '130, 138, 158', 'kSuiNote': '58, 64, 80', 'kSuiNoteSh': '222, 226, 234',
}
# painel de Johto: nomes do port (ss3ds_minimap.h e ss3ds_pgmap.h)
PAINEL = {
    'ss3ds_minimap.h': {'kBlNavy': '74, 80, 98', 'kBlBlue': OURO2, 'kBlPress': OURO, 'kBlSelO': TINTA_OURO, 'kBlIcInk': '92, 72, 30', 'kBlIcAcc': '244, 196, 72',
                        'kBlBg0': '222, 226, 234', 'kBlBg1': '196, 203, 217', 'kBlText': '20, 24, 36'},
    'ss3ds_pgmap.h': {'kPgInk': '40, 45, 60', 'kPgText': '20, 24, 36', 'kPgPaper': '255, 255, 255', 'kPgMint': '228, 232, 240', 'kPgDone': '138, 88, 0',
                      'kPgDim': '84, 90, 106'},
}
# cores soltas do port: (arquivo, macro) -> cor antiga: cor nova. Todas as ocorrencias; a cor precisa existir
SOLTAS = {
    ('ss3ds_minimap.h', 'SUI_RGB'): {'40, 190, 142': '255, 226, 140', '26, 108, 95': '176, 122, 20', '77, 100, 114': '110, 117, 138'},
    ('ss3ds_blnative.h', 'bnRGB'): {
        '46, 208, 155': OURO, '24, 153, 115': OURO2, '40, 190, 142': '255, 226, 140', '26, 108, 95': '176, 122, 20', '24, 120, 72': '92, 72, 30',
        '104, 200, 140': '244, 196, 72', '0, 84, 64': TINTA_OURO, '7, 33, 54': '74, 80, 98', '200, 208, 211': '222, 226, 234', '77, 100, 114': '110, 117, 138',
        '60, 80, 94': '88, 94, 114', '246, 93, 77': OURO, '212, 59, 60': OURO2, '150, 160, 170': '100, 106, 122'},
    ('ss3ds_pgmap.h', 'SUI_RGB'): {
        '176, 214, 196': '196, 203, 217', '214, 240, 230': '240, 243, 248', '168, 218, 196': '196, 203, 217', '200, 232, 218': '220, 225, 235',
        '190, 214, 206': '172, 180, 196', '40, 130, 100': '110, 117, 138', '14, 120, 90': GRAFITE, '12, 110, 84': '84, 90, 110', '140, 170, 160': '176, 182, 196',
        '206, 222, 216': '222, 226, 234', '70, 110, 100': '84, 90, 106', '100, 116, 112': '84, 90, 106', '40, 170, 128': GRAFITE, '20, 140, 104': GRAFITE2,
        '12, 90, 70': OURO2, '218, 240, 232': '236, 239, 245', '190, 226, 212': '212, 218, 229', '206, 232, 222': '224, 229, 238', '90, 110, 104': '70, 76, 92',
        '196, 214, 208': '208, 214, 225', '40, 128, 92': '168, 116, 20', '64, 176, 124': '236, 182, 60', '236, 244, 240': '246, 248, 252'},
    ('ss3ds_pgextra.h', 'SUI_RGB'): {
        '214, 240, 230': '240, 243, 248', '150, 210, 186': '196, 203, 217', '220, 238, 232': '224, 229, 238', '236, 246, 242': '240, 243, 248',
        '70, 150, 120': '130, 138, 158', '24, 153, 115': OURO2, '200, 236, 222': '255, 222, 130', '244, 250, 246': '255, 255, 255', '218, 238, 228': '228, 232, 240',
        '25, 112, 76': '138, 88, 0', '33, 137, 102': GRAFITE, '17, 93, 74': GRAFITE2},
}
# paginas de batalha: letra clara sobre grafite, com dourado no titulo e na aba escolhida
BATALHA = {
    'kBg0': '74, 80, 98', 'kBg1': '34, 38, 50', 'kBar0': '156, 102, 10', 'kBar1': '112, 72, 4', 'kBarSh': '60, 38, 0', 'kSh': '20, 23, 32', 'kDim': '214, 219, 230',
    'kCard0': '84, 90, 110', 'kCard1': '58, 63, 80', 'kCardEdge': '196, 203, 217', 'kTrack': '34, 38, 50',
}


def nomes(textos, troca, arq, macro, cores):
    for nome, cor in cores.items():
        achou = re.findall(r'\b%s = %s\([\d, ]+\)' % (nome, macro), textos[arq])
        if len(achou) != 1:
            raise SystemExit(f'base limpa: interface: {arq}: {nome}: {len(achou)} vezes')
        troca(arq, achou[0], f'{nome} = {macro}({cor})')


def aplica(troca, textos, carrega):
    u, s, r, g, m, x = 'ss3ds_settings_ui.h', 'ss3ds_sharptext.h', 'render3ds.cpp', 'gpuscale.c', 'ss3ds_pgmap.h', 'ss3ds_pgextra.h'
    for a in (u, s, r, g, m, x, 'ss3ds_minimap.h', 'ss3ds_blnative.h', 'ss3ds_catchui.h', 'ss3ds_slot2.c'):
        carrega(a)
    # antes das cores: as faixas verdes tinham letra branca; no dourado ela sumiria, entao elas viram grafite
    grafite = f'suiMix(SUI_RGB({GRAFITE}), SUI_RGB({GRAFITE2}), '
    troca(m, 'suiFill(b, x0, y, x1, y + 1, suiMix(kBlPress, kBlBlue, y - y0, y1 - y0));\n  suiFill(b, x0, y1, x1, y1 + 1, kBlNavy); }',
          f'suiFill(b, x0, y, x1, y + 1, {grafite}y - y0, y1 - y0));\n  suiFill(b, x0, y1, x1, y1 + 1, kBlBlue); }}')
    troca(x, 'suiPx(b, x, y, suiMix(kBlPress, kBlBlue, y - Y0, h));', f'suiPx(b, x, y, {grafite}y - Y0, h));')
    troca(x, 'const uint32_t c = suiMix(kBlPress, kBlBlue, y - y0, y1 - y0);', f'const uint32_t c = {grafite}y - y0, y1 - y0);')
    for a in ('pxBtn(b, left, top, right, top + 15, ', 'pxBtn(b, left, y, right, y + 13, '):
        troca(x, a + 'kBlPress, kBlBlue, kBlNavy);', a + f'SUI_RGB({GRAFITE}), SUI_RGB({GRAFITE2}), kBlNavy);')
    # letra branca sobre botao dourado vira letra escura
    for v, n in (('searching ? red : wh, searching ? kBlSilverHi : kBlBlue);', 'searching ? red : kBlSelO, searching ? kBlSilverHi : kBlPress);'),
                 ('"UP", wh, kBlSelO);', '"UP", kBlSelO, kBlPress);'), ('"DN", wh, kBlSelO);', '"DN", kBlSelO, kBlPress);'),
                 ('active ? SUI_RGB(255, 255, 255) : kBlNavy, active ? kBlBlue : kBlSilverHi);', 'active ? kBlSelO : kBlNavy, active ? kBlPress : kBlSilverHi);'),
                 ('by0 + 2, wb, wh, kBlBlue);', 'by0 + 2, wb, kBlSelO, kBlPress);'), ('by0 + 2, sbl, wh, kBlBlue);', 'by0 + 2, sbl, kBlSelO, kBlPress);')):
        troca(m, v, n)
    troca(x, 'cap, SUI_RGB(255, 255, 255), kBlSelO);', 'cap, kBlSelO, kBlPress);')
    q = 'ss3ds_minimap.h'
    troca(q, 't, pressed ? SUI_RGB(255, 255, 255) : on ? kBlText : SUI_RGB(150, 160, 170), pressed ? kBlSelO : kBlSilverHi);', 't, pressed ? kBlSelO : on ? kBlText : SUI_RGB(100, 106, 122), pressed ? kBlPress : kBlSilverHi);')
    troca(q, 't, pressed ? SUI_RGB(255, 255, 255) : kBlText, pressed ? kBlSelO : kBlSilverHi);', 't, pressed ? kBlSelO : kBlText, pressed ? kBlPress : kBlSilverHi);')
    n = 'ss3ds_blnative.h'
    troca(n, 'if (on) bnTextO(c, x, y, label, WHITE, SEL_INK);', 'if (on) bnText(c, x, y, label, SEL_INK);')
    troca(n, 'if (sel) bnTextO(c, tx, ty, t, SEL_TXT, SEL_TXT_O); else', 'if (sel) bnText(c, tx, ty, t, SEL_TXT_O); else')
    troca(n, 'static void bnTextO(', 'static inline void bnTextO(')
    # quadros das miniaturas: grafite. O verde do fundo do mapa e dos pinos fica: ali ele e do mapa ou diferencia
    troca(m, 'x == 33 || y == 33 ? edge : SUI_RGB(0, 60, 46)', 'x == 33 || y == 33 ? edge : SUI_RGB(46, 51, 66)')
    troca(m, '(d.state >= 3 ? SUI_RGB(0, 70, 54) : SUI_RGB(0, 60, 46))', '(d.state >= 3 ? SUI_RGB(62, 68, 86) : SUI_RGB(46, 51, 66))')
    troca(m, 'suiMix(SUI_RGB(0, 70, 54), SUI_RGB(250, 250, 255), brightness, 31)', 'suiMix(SUI_RGB(46, 51, 66), SUI_RGB(250, 250, 255), brightness, 31)')
    troca(x, 'suiPx(b, x, y, SUI_RGB(0, 60, 46)); /* dim the list behind */', 'suiPx(b, x, y, SUI_RGB(46, 51, 66)); /* dim the list behind */')
    # slot de GBA: selecao dourada e letra inteira; o fundo azul e o da tela Continuar do jogo
    l = 'ss3ds_slot2.c'
    troca(l, '#define kSel 0x00F0D890u', '#define kSel 0x0096E6FFu')
    for a in ('"EM USO"', 'sCarts[i - 1].note', '"A: INSERIR   B: FECHAR"'):
        troca(l, f'P3DS_GameFontWidth34(1, {a})', f'P3DS_GameFontWidth(1, {a})')
    troca(l, 'P3DS_GameFontDraw34(bot, 256, 256, 192, x + w - 16 - iw, ry + 2, "EM USO", kFg, 1)', 'P3DS_GameFontDraw(bot, 256, 256, 192, x + w - 16 - iw, ry, "EM USO", kFg, kSh, 1, 1)')
    troca(l, 'P3DS_GameFontDraw34(bot, 256, 256, 192, x + w - 16 - iw, ry + 2, sCarts[i - 1].note, kRed, 1)', 'P3DS_GameFontDraw(bot, 256, 256, 192, x + w - 16 - iw, ry, sCarts[i - 1].note, kRed, kSh, 1, 1)')
    troca(l, 'P3DS_GameFontDraw34(bot, 256, 256, 192, x + (w - tw) / 2, y + h - 18, "A: INSERIR   B: FECHAR", kFg, 1)', 'P3DS_GameFontDraw(bot, 256, 256, 192, x + (w - tw) / 2, y + h - 18, "A: INSERIR   B: FECHAR", kFg, kSh, 1, 1)')
    # a sombra das letras claras das faixas acompanha o grafite
    for a in (m, x):
        textos[a] = re.sub(r'(wh|SUI_RGB\(255, 255, 255\)|kPgGold), (?:kBlSelO|kBlBlue)\);', r'\1, SUI_RGB(40, 44, 58));', textos[a])
    for arq, cores in PAINEL.items():
        nomes(textos, troca, arq, 'SUI_RGB', cores)
    nomes(textos, troca, u, 'SUI_RGB', CORES)
    nomes(textos, troca, 'ss3ds_catchui.h', 'CC_RGB', BATALHA)
    for a, b in (('CC_RGB(64, 86, 148), CC_RGB(36, 50, 100)', 'CC_RGB(84, 90, 110), CC_RGB(62, 68, 86)'),
                 ('CC_RGB(255, 120, 120), CC_RGB(150, 24, 40)', 'CC_RGB(130, 138, 158), CC_RGB(62, 68, 86)')):
        troca('ss3ds_catchui.h', a, b)
    for (arq, macro), cores in SOLTAS.items():
        antes, n = textos[arq], {}

        def cor(k):
            v = k[1]
            if v not in cores:
                return k[0]
            n[v] = 1
            return f'{macro}({cores[v]})'
        textos[arq] = re.sub(macro + r'\((\d+, \d+, \d+)\)', cor, antes)
        falta = [c for c in cores if c not in n]
        if falta:
            raise SystemExit(f'base limpa: interface: {arq}: cores nao encontradas: {falta}')

    # --- letra reforcada: 1 ponto a mais de traco, so enquanto o menu L + R + Y esta aberto (o painel mede os textos sem ela)
    troca(u, 'struct SUiCell {', 'static bool gBtxForte; /* remix: traco reforcado (ss3ds_sharptext.h) */\nstruct SUiCell {')
    troca(s, 'static int btxRaster(const char *t, bool fill) {\n', """/* remix: letra reforcada; m, w, M e W tem 5 colunas e fechariam, entao alargam so os tracos (colunas pares) */
static inline bool btxLargo(unsigned char c) { return c == 'm' || c == 'w' || c == 'M' || c == 'W'; }
static int btxForte(int x, unsigned char ch, int w, bool fill) {
  const bool lg = btxLargo(ch);
  if (fill) for (int py = 0; py < 16; py++) for (int px = 0; px < w; px++) if (gBtxGV[ch][py][px] == 1) {
    const int d = x + (lg ? (3 * px + 1) / 2 : px), n = lg && (px & 1) ? 1 : 2;
    for (int k = 0; k < n; k++) if (d + k < kBtxCanvasW) gBtxCanvas[py][d + k] = 1; }
  return x + w + (lg ? 3 : 1); }
static int btxRaster(const char *t, bool fill) {
""")
    troca(s, "    if (ch == ' ') { x += w > 0 ? w : 3; continue; } /* space advances only */\n",
          "    if (ch == ' ') { x += (w > 0 ? w : 3) + gBtxForte; continue; } /* space advances only */\n    if (gBtxForte) { x = btxForte(x, ch, w, fill); continue; } /* remix */\n")
    troca(s, 'c.small = small; c.kept = 0; c.fg = fg;', 'c.small = (uint8_t)((small ? 1 : 0) | (gBtxForte ? 4 : 0)); c.kept = 0; c.fg = fg;')
    troca(s, '    const bool small = l.c[i].small != 0; const int nw = btxRaster(l.str + l.c[i].s, true);',
          '    const bool small = (l.c[i].small & 1) != 0, era = gBtxForte; gBtxForte = (l.c[i].small & 4) != 0; const int nw = btxRaster(l.str + l.c[i].s, true); gBtxForte = era; /* remix */')
    # reforcada, a letra nao leva sombra: ela ocupa a coluna do traco novo
    troca(s, 'btxText(SBtxRec &r, uint32_t *b, int x, int y, const char *t, uint32_t fg, uint32_t sh, bool small) {\n',
          'btxText(SBtxRec &r, uint32_t *b, int x, int y, const char *t, uint32_t fg, uint32_t sh, bool small) {\n  if (gBtxForte) sh = 0; /* remix */\n')

    # --- menu, tela de baixo
    # os grupos usam a letra fina: com sete deles, a reforcada nao cabe na faixa
    troca(u, '  int soma = 0, x = 0; for (int k = 0; k < ng; k++)', '  const bool era = gBtxForte; gBtxForte = false; int soma = 0, x = 0; for (int k = 0; k < ng; k++)')
    troca(u, '  return 3 + x + (250 - soma) * i / ng; }', '  gBtxForte = era; return 3 + x + (250 - soma) * i / ng; }')
    troca(u, '  if (grupos) for (int i = 0; i < ng; i++) {', '  suiFill(b, 2, kSaBandY + kSaBandH, 254, kSaBandY + kSaBandH + 1, kSaGreenD);\n  const bool forte = gBtxForte; if (grupos) gBtxForte = false;\n  if (grupos) for (int i = 0; i < ng; i++) {')
    troca(u, 'kSaBandY + kSaBandH, kSaWhite, kSaWhite, 1);', 'kSaBandY + kSaBandH, kSaGreen, kSaGreen, 1);')
    troca(u, 'i == g ? kSaGreenO : kSaWhite, i == g ? kSaWhite : kSaGreenO); }\n', 'i == g ? kSaGreenO : kSaWhite, i == g ? kSaGreen : kSaBandB); }\n')
    troca(u, '  else suiSDraw(T, b, 7, kSaBandY, tabs[tab], kSaWhite, kSaGreenO);\n', '  else suiSDraw(T, b, 7, kSaBandY, tabs[tab], kSaWhite, kSaBandB);\n  gBtxForte = forte;\n')
    troca(u, 'cn, SUI_RGB(225, 250, 240), kSaGreenO); }', 'cn, kSaGold, kSaBandB); }')
    troca(u, 'const int x0 = t * 256 / nt + 2, x1 = (t + 1) * 256 / nt - 2; const bool on = t == tab;\n    saBox(', 'const int x0 = t * 256 / nt + 1, x1 = (t + 1) * 256 / nt - 1; const bool on = t == tab;\n    saBox(')
    troca(u, 'on ? kSaGreen : SUI_RGB(252, 253, 255), kSaInk, 1);', 'on ? kSaGreen : kSaWhite, kSaInk, 1);')
    troca(u, 'tabs[t], on ? kSaGreenO : kSaInk,', 'tabs[t], on ? kSaGreenO : kSaText,')
    troca(u, 'e.sel ? kSaGreen : kSaEdge, e.sel ? 2 : 1);', 'e.sel ? kSaGreenD : kSaEdge, e.sel ? 2 : 1);')
    troca(u, 'on ? kSaGreenD : off ? kSaOffFill : kSaInk, off ? kSaDim : kSaWhite, 30);', 'on ? kSaGreen : off ? kSaOffFill : kSaInk, on ? kSaGreenO : off ? kSaDim : kSaWhite, 30);')
    troca(u, 'SUI_RGB(196, 226, 214), SUI_RGB(196, 226, 214), 1);', 'SUI_RGB(208, 214, 225), SUI_RGB(208, 214, 225), 1);')
    troca(u, '  saGrad(b, 0, kSaFootY, 256, 192, kSaBandB, kSaGreenO);\n', '  saGrad(b, 0, kSaFootY, 256, 192, kSaBandA, kSaBandB); suiFill(b, 0, kSaFootY, 256, kSaFootY + 1, kSaGreenD);\n')
    troca(u, 'k[0], kSaGreenO, kSaWhite); x += w + 3;', 'k[0], kSaText, kSaWhite); x += w + 3;')
    troca(u, 'k[1], SUI_RGB(230, 255, 245), kSaBandB); x += suiSWidth(T, k[1]) + 9; }', 'k[1], kSaWhite, kSaBandB); x += suiSWidth(T, k[1]) + 6; }')
    # tela de cima de reserva (sem memoria para a camada, ou tela de baixo em 1:1)
    troca(u, '"CONFIGURA\\307\\325ES", kSaWhite, kSaGreenO);', '"CONFIGURA\\307\\325ES", kSaWhite, kSaBandB);')
    troca(u, 'const uint32_t tipInk = SUI_RGB(60, 74, 80);', 'const uint32_t tipInk = kSaText;')

    # --- menu, tela de cima: camada propria no tamanho da tela (remix_menu.h)
    troca(r, '#include "ss3ds_sharptext.h"\n', '#include "ss3ds_sharptext.h"\n#include "remix_menu.h"\nextern "C" u32*P3DS_RemixTopoBuf(void);extern "C" volatile int P3DS_RemixTopoOn,P3DS_RemixTopoDirty;\n')
    troca(r, 'P3DS_MenuOpen=1;P3DS_OvN=0;P3DS_BmOn=0;P3DS_Toast("");toastAt=0; /* the JOHTO', 'gBtxForte=btxMode(); /* remix */ P3DS_MenuOpen=1;P3DS_OvN=0;P3DS_BmOn=0;P3DS_Toast("");toastAt=0; /* the JOHTO')
    troca(r, '  if(useGF()){static const SUiText kTopText={gtxt,gw,suiDrawS,gwS};suiAppTop(', """  bool rmTopo=false;if(mode&&gpu&&useGF()){static const char*rmNome;static int rmAba=-1;u32*a=P3DS_RemixTopoBuf(); /* remix */
   if(a){rmTopo=true;if(rmNome!=T.r[sel].nm||rmAba!=tab||rmNovo){rmNovo=false;rmNome=T.r[sel].nm;rmAba=tab;rmCartao(a,P3DS_VERSION,__DATE__,kTabNm[tab],T.r[sel].nm,T.r[sel].tip);P3DS_RemixTopoDirty=1;}}}
  P3DS_RemixTopoOn=rmTopo;
  if(rmTopo){}else if(useGF()){static const SUiText kTopText={gtxt,gw,suiDrawS,gwS};suiAppTop(""")
    troca(r, ' static int tab=0;static bool dbgOn=false;', ' bool rmNovo=true;static int tab=0;static bool dbgOn=false;')
    troca(r, ' free(base);P3DS_GpuInvalidateBot();int ch=0;', ' gBtxForte=false;P3DS_RemixTopoOn=0; /* remix */ free(base);P3DS_GpuInvalidateBot();int ch=0;')
    troca(g, '/* 2026-11-06: a second, small native top overlay (64x32)', """/* remix: cartao do menu L + R + Y no tamanho da tela (remix_menu.h). A memoria (1 MB) so existe com o menu aberto. */
static u32 *rtBuf; static C3D_Tex rtTex; static int rtOk, rtParado; volatile int P3DS_RemixTopoOn, P3DS_RemixTopoDirty;
u32 *P3DS_RemixTopoBuf(void) {
    if (rtOk < 0) return NULL;
    if (!rtOk) { rtBuf = linearAlloc(512 * 256 * 4); rtOk = rtBuf && C3D_TexInit(&rtTex, 512, 256, GPU_RGBA8) ? 1 : -1;
        if (rtOk > 0) { C3D_TexSetFilter(&rtTex, GPU_NEAREST, GPU_NEAREST); C3D_TexSetWrap(&rtTex, GPU_CLAMP_TO_EDGE, GPU_CLAMP_TO_EDGE); }
        else if (rtBuf) { linearFree(rtBuf); rtBuf = NULL; }
        PSPNativeMemLog("[REMIX] cartao do menu: %s", rtOk > 0 ? "camada pronta" : "sem memoria, fica a tela antiga"); }
    rtParado = 0; return rtOk > 0 ? rtBuf : NULL; }
/* depois de alguns quadros sem o menu a GPU ja terminou de ler a textura */
static void rtSolta(void) { if (P3DS_RemixTopoOn) rtParado = 0; else if (rtOk > 0 && ++rtParado > 8) { C3D_TexDelete(&rtTex); linearFree(rtBuf); rtBuf = NULL; rtOk = 0; } }
static void rtDraw(C3D_RenderTarget *t) {
    if (rtOk <= 0) return;
    if (P3DS_RemixTopoDirty) { P3DS_RemixTopoDirty = 0; P3DS_DcFlush(rtBuf, 512 * 256 * 4);
        C3D_SyncDisplayTransfer(rtBuf, GX_BUFFER_DIM(512, 256), rtTex.data, GX_BUFFER_DIM(512, 256), TEX_FLAGS); }
    C3D_FrameDrawOn(t);
    C3D_Mtx proj; Mtx_OrthoTilt(&proj, 0.0f, 400.0f, 240.0f, 0.0f, 1.0f, -1.0f, true);
    C3D_FVUnifMtx4x4(GPU_VERTEX_SHADER, uProj, &proj);
    C3D_TexBind(0, &rtTex);
    C3D_AlphaBlend(GPU_BLEND_ADD, GPU_BLEND_ADD, GPU_SRC_ALPHA, GPU_ONE_MINUS_SRC_ALPHA, GPU_ZERO, GPU_ONE);
    const float x0 = 55, y0 = 12, x1 = 55 + 290, y1 = 12 + 216, s1 = 290 / 512.0f, t1 = 216 / 256.0f; /* kRmX.. em remix_menu.h */
    C3D_ImmDrawBegin(GPU_TRIANGLE_STRIP);
    C3D_ImmSendAttrib(x0, y0, 0, 0); C3D_ImmSendAttrib(0, 0, 0, 0);
    C3D_ImmSendAttrib(x0, y1, 0, 0); C3D_ImmSendAttrib(0, t1, 0, 0);
    C3D_ImmSendAttrib(x1, y0, 0, 0); C3D_ImmSendAttrib(s1, 0, 0, 0);
    C3D_ImmSendAttrib(x1, y1, 0, 0); C3D_ImmSendAttrib(s1, t1, 0, 0);
    C3D_ImmDrawEnd();
    C3D_AlphaBlend(GPU_BLEND_ADD, GPU_BLEND_ADD, GPU_ONE, GPU_ZERO, GPU_ONE, GPU_ZERO);
}
/* 2026-11-06: a second, small native top overlay (64x32)""")
    troca(g, '    if (P3DS_AppBase && (fixed || showNative)) { appBox(tT); if (st) appBox(tTR); }\n',
          '    if (P3DS_AppBase && P3DS_RemixTopoOn) { rtDraw(tT); if (st) rtDraw(tTR); } /* remix */\n    else if (P3DS_AppBase && (fixed || showNative)) { appBox(tT); if (st) appBox(tTR); }\n    rtSolta(); /* remix */\n')
