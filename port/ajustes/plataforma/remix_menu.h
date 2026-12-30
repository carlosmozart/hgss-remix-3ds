/* remix: cartao da tela de cima do menu L + R + Y, desenhado ja no tamanho da tela (290 x 216 pontos de 400 x 240).
   Antes ele era feito em 256 x 192, com a letra reduzida a 3/4, e depois esticado: os tracos se partiam. Aqui cada ponto da
   fonte e um ponto da tela, com o traco reforcado de ss3ds_sharptext.h. Usado por render3ds.cpp; gpuscale.c mostra a camada. */
#pragma once
#include <stdint.h>
#include <stdio.h>
#include <string.h>
extern "C" int P3DS_GameFontGlyph(int, int, unsigned char (*)[16]);
enum { kRmX = 55, kRmY = 12, kRmW = 290, kRmH = 216, kRmLinha = 18, kRmLinhas = 6 };
static void rmFill(uint32_t *a, int x0, int y0, int x1, int y1, uint32_t c) {
  const uint32_t v = btxWord(c); if (x0 < 0) x0 = 0; if (y0 < 0) y0 = 0; if (x1 > kRmW) x1 = kRmW; if (y1 > kRmH) y1 = kRmH;
  for (int y = y0; y < y1; y++) for (int x = x0; x < x1; x++) a[y * 512 + x] = v; }
static void rmBox(uint32_t *a, int x0, int y0, int x1, int y1, uint32_t fill, uint32_t edge, int rim) {
  for (int y = y0; y < y1; y++) { const int dy = y - y0 < y1 - 1 - y ? y - y0 : y1 - 1 - y, cut = dy < 3 ? 3 - dy : 0;
    for (int x = x0 + cut; x < x1 - cut; x++) { const int dx = x - x0 < x1 - 1 - x ? x - x0 : x1 - 1 - x; rmFill(a, x, y, x + 1, y + 1, (dy < rim || dx < rim || dx + dy < 3 + rim) ? edge : fill); } } }
static int rmLarg(const char *t) { return btxRaster(t, false); }
static void rmText(uint32_t *a, int x, int y, const char *t, uint32_t c) {
  int w = btxRaster(t, true); const uint32_t v = btxWord(c); if (w > kBtxCanvasW) w = kBtxCanvasW;
  for (int r = 0; r < 16; r++) for (int k = 0; k < w; k++) if (gBtxCanvas[r][k] == 1 && x + k >= 0 && x + k < kRmW && y + r >= 0 && y + r < kRmH) a[(y + r) * 512 + x + k] = v; }
/* a = 512 x 256 palavras R<<24|G<<16|B<<8|A */
static void rmCartao(uint32_t *a, const char *ver, const char *date, const char *aba, const char *nome, const char *tip) {
  char ln[kRmLinhas][kSuiTipLen], t[48], mon[4] = "", ano[8] = ""; int run = 0, dia = 0;
  const bool era = gBtxForte; if (!gBtxGlyph) gBtxGlyph = P3DS_GameFontGlyph; gBtxForte = true;
  memset(a, 0, 512 * 256 * 4); if (!aba) aba = ""; if (!nome) nome = "";
  rmBox(a, 0, 0, kRmW, kRmH, kSaPaper, kSaInk, 2);
  for (int y = 0; y < 22; y++) { const int c = y < 1 ? 1 : 0; rmFill(a, 2 + c, 2 + y, kRmW - 2 - c, 3 + y, suiMix(kSaBandA, kSaBandB, y, 21)); }
  rmFill(a, 2, 24, kRmW - 2, 26, kSaGreenD);
  rmText(a, 10, 5, "CONFIGURA\307\325ES", kSaWhite); rmText(a, kRmW - 10 - rmLarg("JOGO PAUSADO"), 5, "JOGO PAUSADO", kSaGold);
  const int p = rmLarg(aba) + 14; rmBox(a, 10, 34, 10 + p, 52, kSaGreen, kSaGreenD, 1); rmText(a, 17, 35, aba, kSaGreenO); rmText(a, 18 + p, 35, nome, kSaText);
  rmFill(a, 10, 57, kRmW - 10, 58, kSaEdge);
  const SUiText L = { nullptr, rmLarg, nullptr, nullptr }; const int n = suiWrap(L, tip ? tip : "", kRmW - 20, ln, kRmLinhas);
  for (int i = 0; i < n; i++) rmText(a, 10, 63 + i * kRmLinha, ln[i], kSaText);
  rmFill(a, 2, kRmH - 31, kRmW - 2, kRmH - 30, kSaEdge); rmFill(a, 2, kRmH - 30, kRmW - 2, kRmH - 3, kSaMint);
  rmFill(a, 3, kRmH - 3, kRmW - 3, kRmH - 2, kSaMint); rmText(a, 10, kRmH - 26, "Salva ao fechar.", kSaDim);
  sscanf(ver ? ver : "", "v%d", &run); sscanf(date ? date : "", "%3s %d %7s", mon, &dia, ano);
  const char *const mm = "JanFebMarAprMayJunJulAugSepOctNovDec", *q = mon[0] ? strstr(mm, mon) : nullptr;
  snprintf(t, sizeof t, "Vers\343o %d  %02d/%02d/%s", run, dia, q ? (int)(q - mm) / 3 + 1 : 0, ano); rmText(a, kRmW - 10 - rmLarg(t), kRmH - 26, t, kSaDim); gBtxForte = era; }
