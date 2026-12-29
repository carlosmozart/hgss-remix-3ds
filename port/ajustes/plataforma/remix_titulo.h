/* Remix: logotipo da tela de titulo, com o mesmo resultado de SS3DS_Title2D (title_layers.h do port) e bem menos
   trabalho. O original procura, em cada pixel, as duas camadas visiveis entre todas, a cada quadro. Aqui cada camada e
   pintada inteira, de tras para a frente, e o resultado fica guardado como numero de cor: enquanto blocos e posicoes
   nao mudam, o quadro so troca numeros por cores (o brilho do titulo muda a paleta quase sempre), e se nem a paleta
   mudou, so a parte com transparencia e refeita. Por isso `out` tem de ser um buffer que mais ninguem altera.
   Uma chamada por vez. Incluir depois de title_layers.h.
   Cada pixel guardado: bits 0-7 = numero da cor; bits 8-13 = camada de onde veio (bit 13 = fundo). */
#pragma once
#include <stdlib.h>
#include "remix_logo.h" /* gerado de remix_logo.png por aplicar.py: REMIX_LOGO_W, REMIX_LOGO_H, remixLogo[], remixLogoPal[] em 0xAABBGGRR */

typedef struct {
    uint16_t top[320 * 192], below[320 * 192];
    uint8_t bg[0x20000], regs[0x70];
    uint16_t pal[256];
    const uint32_t *out;
    int wide, valid;
} RemixTitleCache;
/* ~380 KB, reservados so enquanto o titulo esta na tela */
static RemixTitleCache *remixTitle;
static void RemixTitleFree(void) { if (remixTitle) { free(remixTitle); remixTitle = 0; } }
static unsigned remixTitleFull, remixTitlePart; /* para o log: quadros com camadas refeitas / reaproveitadas */

/* O logo do remix entra no lugar da camada 2, que no original e so o logo "Pokemon SoulSilver Version". Ele segue o que o
   jogo faz com essa camada: ligar e desligar, subir ao aparecer, transparencia da entrada, clarao e brilho geral. */
enum { REMIX_LOGO_Y = 3, REMIX_LOGO_VO = 15, REMIX_CREDITO_SOBE = 12 };
static void RemixLogo(const RemixTitleCache *t, const uint32_t *plain, const uint8_t *r, unsigned dc, unsigned eva, unsigned evy, unsigned mm, unsigned mf, uint32_t *out, int wide) {
    if (!(dc & 0x400)) return;
    const unsigned width = wide ? 320 : 256, bl = TitleR16(r, 0x50), eff = (bl & 4) ? (bl >> 6) & 3 : 0, forca = eff == 1 ? eva : 16;
    int vo = TitleR16(r, 0x1A) & 511;
    if (vo > 255) vo -= 512;
    const int x0 = ((int)width - REMIX_LOGO_W) / 2, y0 = REMIX_LOGO_Y + REMIX_LOGO_VO - vo;
    uint8_t v[256];
    for (unsigned c = 0; c < 256; c++) {
        unsigned q = c;
        if (eff == 2) q += ((255 - q) * evy) >> 4; else if (eff == 3) q -= (q * evy) >> 4;
        if (mm == 1) q += ((255 - q) * mf) >> 4; else if (mm == 2) q -= (q * mf) >> 4;
        v[c] = (uint8_t)q;
    }
    for (int y = 0; y < REMIX_LOGO_H; y++) {
        const int sy = y0 + y;
        if ((unsigned)sy >= 192) continue;
        const uint8_t *src = remixLogo + y * REMIX_LOGO_W;
        const uint16_t *top = t->top + sy * width + x0;
        uint32_t *o = out + sy * width + x0;
        for (int x = 0; x < REMIX_LOGO_W; x++) {
            const uint32_t c = remixLogoPal[src[x]], b = plain[top[x] & 255];
            const unsigned a = ((c >> 24) + (c >> 31)) * forca >> 4, n = 256 - a;
            if (!a) { o[x] = b; continue; }
            o[x] = 0xFF000000u | ((v[c & 255] * a + (b & 255) * n) >> 8) | (((v[(c >> 8) & 255] * a + ((b >> 8) & 255) * n) >> 8) << 8) |
                   (((v[(c >> 16) & 255] * a + ((b >> 16) & 255) * n) >> 8) << 16);
        }
    }
}

static inline void RemixTitlePx(uint16_t *top, uint16_t *below, unsigned c) { *below = *top; *top = (uint16_t)c; }

/* Uma linha de uma camada de texto. Com below, pinta sobre top/below; sem below, so grava em top. */
static void RemixTitleRow(const uint8_t *bg, unsigned cnt, unsigned ho, unsigned vo, unsigned y, unsigned tag, uint16_t *top, uint16_t *below) {
    const unsigned bpp = !!(cnt & 128), sz = cnt >> 14, w = (sz & 1) ? 64 : 32, h = (sz & 2) ? 64 : 32;
    const unsigned wy = (y + vo) & (h * 8 - 1), ty = wy >> 3, map = ((cnt >> 8) & 31) * 2048, chars = ((cnt >> 2) & 15) * 0x4000;
    for (unsigned k = 0; k < 33; k++) {
        const unsigned tx = ((ho >> 3) + k) & (w - 1), ma = (map + ((tx >> 5) + (ty >> 5) * (w >> 5)) * 2048 + ((ty & 31) * 32 + (tx & 31)) * 2) & 0x1FFFF;
        const unsigned me = bg[ma] | ((unsigned)bg[(ma + 1) & 0x1FFFF] << 8), py = (me & 0x800) ? 7 - (wy & 7) : wy & 7;
        const unsigned addr = (chars + (me & 1023) * (bpp ? 64 : 32) + py * (bpp ? 8 : 4)) & 0x1FFFF;
        uint32_t px[2] = { 0, 0 };
        memcpy(px, bg + addr, bpp ? 8 : 4);
        if (!(px[0] | px[1])) continue;
        const unsigned base = tag | (bpp ? 0 : (me >> 12) * 16), flip = (me & 0x400) ? 7 : 0;
        const int x0 = (int)(k * 8) - (int)(ho & 7);
        for (unsigned p = 0; p < 8; p++) {
            const int sx = x0 + (int)p;
            if ((unsigned)sx >= 256) continue;
            const unsigned q = p ^ flip, c = bpp ? (px[q >> 2] >> ((q & 3) * 8)) & 255 : (px[0] >> (q * 4)) & 15;
            if (!c) continue;
            if (below) RemixTitlePx(top + sx, below + sx, base | c); else top[sx] = (uint16_t)(base | c);
        }
    }
}

/* Refaz top/below a partir da memoria de video. */
static void RemixTitleLayers(RemixTitleCache *t, const uint8_t *r, const uint8_t *bg, unsigned dc, const unsigned *cnt, int wide) {
    unsigned layers[4], n = 0;
    uint16_t tmp[256], sx3[320];
    const unsigned width = wide ? 320 : 256, off = wide ? 32 : 0;
    for (unsigned p = 0; p < 4; p++) for (unsigned i = 0; i < 4; i++) if (i != 2 && (dc & (0x100u << i)) && (cnt[i] & 3) == p) layers[n++] = i;
    for (unsigned x = 0; x < width; x++) sx3[x] = (uint16_t)((4 * x + 2) / 5);
    for (unsigned y = 0; y < 192; y++) {
        uint16_t *top = t->top + y * width, *below = t->below + y * width;
        for (unsigned x = 0; x < width; x++) top[x] = below[x] = 32u << 8;
        for (unsigned k = n; k-- > 0;) {
            const unsigned i = layers[k], ho = TitleR16(r, 0x10 + i * 4) & 511, vo = (TitleR16(r, 0x12 + i * 4) + (i == 1 ? REMIX_CREDITO_SOBE : 0)) & 511, tag = 0x100u << i;
            if (wide && i == 3) {
                memset(tmp, 0, sizeof tmp);
                RemixTitleRow(bg, cnt[i], ho, vo, y, tag, tmp, 0);
                for (unsigned x = 0; x < width; x++) { const unsigned c = tmp[sx3[x]]; if (c) RemixTitlePx(top + x, below + x, c); }
            } else RemixTitleRow(bg, cnt[i], ho, vo, y, tag, top + off, below + off);
        }
    }
}

static inline uint32_t RemixTitleOut(uint32_t c, const uint8_t *expand) {
    return 0xFF000000u | expand[c & 63] | ((uint32_t)expand[(c >> 8) & 63] << 8) | ((uint32_t)expand[(c >> 16) & 63] << 16);
}

static int RemixTitle2D(const uint8_t *r, const uint8_t *bg, const uint16_t *palette, uint32_t *out, int wide) {
    const unsigned dc = (unsigned)TitleR16(r, 0) | ((unsigned)TitleR16(r, 2) << 16);
    if (((dc >> 16) & 3) != 1 || (dc & 7) || (dc & 0xF080) || ((dc >> 30) & 1)) return 0;
    unsigned cnt[4];
    for (unsigned i = 0; i < 4; i++) { cnt[i] = TitleR16(r, 8 + i * 2); if ((dc & (0x100u << i)) && (cnt[i] & 64) && (TitleR16(r, 0x4C) & 255)) return 0; }
    const unsigned bl = TitleR16(r, 0x50), eff = (bl >> 6) & 3;
    unsigned eva = TitleR16(r, 0x52) & 31, evb = (TitleR16(r, 0x52) >> 8) & 31, evy = TitleR16(r, 0x54) & 31;
    if (eva > 16) eva = 16;
    if (evb > 16) evb = 16;
    if (evy > 16) evy = 16;
    const unsigned mb = TitleR16(r, 0x6C), mm = mb >> 14;
    unsigned mf = mb & 31;
    if (mf > 16) mf = 16;

    if (!remixTitle && !(remixTitle = (RemixTitleCache *)calloc(1, sizeof *remixTitle))) return SS3DS_Title2D(r, bg, palette, out, wide);
    RemixTitleCache *const t = remixTitle;
    /* 0x00-0x1F: controle e posicao das camadas; 0x50 e 0x6C: quais camadas tem efeito e o brilho geral */
    const int same = t->valid && t->wide == wide && !memcmp(t->regs, r, 0x20) && !memcmp(t->bg, bg, sizeof t->bg);
    const int part = same && t->out == out && !memcmp(t->pal, palette, sizeof t->pal) && !memcmp(t->regs + 0x50, r + 0x50, 2) && !memcmp(t->regs + 0x6C, r + 0x6C, 2);
    if (same) remixTitlePart++; else {
        remixTitleFull++;
        /* desenha a partir da copia, para que ela sempre corresponda ao que foi desenhado */
        memcpy(t->bg, bg, sizeof t->bg);
        RemixTitleLayers(t, r, t->bg, dc, cnt, wide);
        t->wide = wide;
        t->valid = 1;
    }
    memcpy(t->regs, r, sizeof t->regs);
    memcpy(t->pal, palette, sizeof t->pal);
    t->out = out;

    const unsigned total = (wide ? 320 : 256) * 192, fx = eff ? (bl & 63) << 8 : 0, second = bl & 0x3F00;
    if (part && !fx) return 1;
    uint8_t expand[64];
    uint32_t pal[256], plain[256], bright[256];
    for (unsigned c = 0; c < 64; c++) { unsigned v = c; if (mm == 1) v += ((63 - v) * mf) >> 4; else if (mm == 2) v -= (v * mf + 15) >> 4; expand[c] = (uint8_t)((v << 2) | (v >> 4)); }
    for (unsigned i = 0; i < 256; i++) {
        pal[i] = TitlePal6(t->pal[i]);
        plain[i] = RemixTitleOut(pal[i], expand);
        bright[i] = eff >= 2 ? RemixTitleOut(TitleBright(pal[i], eff, evy, eff == 2 ? 8 : 7), expand) : plain[i];
    }
    unsigned lp = ~0u;
    uint32_t lo = 0;
    for (unsigned x = 0; x < total; x++) {
        const unsigned a = t->top[x];
        if (!(fx & a)) { if (!part) out[x] = plain[a & 255]; continue; }
        const unsigned b = t->below[x];
        if (eff == 1 && (second & b)) { /* pixels vizinhos costumam repetir o par de cores */
            const unsigned pr = (a & 255) | (b << 8);
            if (pr != lp) { lp = pr; lo = RemixTitleOut(TitleBlend(pal[a & 255], pal[b & 255], eva, evb), expand); }
            out[x] = lo;
        } else out[x] = bright[a & 255];
    }
    RemixLogo(t, plain, r, dc, eva, evy, mm, mf, out, wide);
    return 1;
}
