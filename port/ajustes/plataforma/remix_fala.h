/* HGSS Remix: etiqueta com o nome de quem fala, com a moldura da caixa de dialogo (qualquer uma das 20 do jogo).
   As pecas sao as da caixa: 18 blocos de 8x8 em 4 bits, na ordem de DrawFrame2Tilemap, lidos da tela do jogo. */
#ifndef REMIX_FALA_H
#define REMIX_FALA_H
#include <stdint.h>
#include <string.h>
enum { RF_BORDA = 4, RF_LADO = 12 }; /* linhas de moldura em cima e embaixo; colunas de cada lado, sem as 2 vazias */

static uint32_t rfCor(uint16_t c) { return (c & 31u) << 3 | (c >> 5 & 31u) << 11 | (c >> 10 & 31u) << 19; }

/* A caixa aberta na camada 3 da tela de cima: canto na coluna 0, linha 18. Devolve 0 se nao houver uma caixa ali. */
static int RemixFalaMoldura(const uint8_t *regs, const uint8_t *vram, const uint16_t *paleta, uint8_t blocos[18 * 32], uint32_t cores[16]) {
    const unsigned dc = regs[0] | regs[1] << 8 | regs[2] << 16 | (unsigned)regs[3] << 24, cnt = regs[14] | regs[15] << 8;
    if (!(dc & 0x800) || (dc & 7) || (cnt & 0x80)) return 0;
    const unsigned letras = (dc >> 24 & 7) * 0x10000 + (cnt >> 2 & 15) * 0x4000, mapa = (dc >> 27 & 7) * 0x10000 + (cnt >> 8 & 31) * 0x800;
    unsigned e[3];
    static const uint8_t onde[3][2] = { { 0, 18 }, { 1, 18 }, { 0, 19 } };
    for (int i = 0; i < 3; i++) {
        const unsigned a = (mapa + (onde[i][1] * 32 + onde[i][0]) * 2) & 0x7FFFF;
        e[i] = vram[a] | vram[a + 1] << 8;
    }
    if (!(e[0] & 0x3FF) || e[1] != e[0] + 1 || e[2] != e[0] + 6) return 0;
    const unsigned ini = (letras + (e[0] & 0x3FF) * 32) & 0x7FFFF;
    if (ini + 18 * 32 > 0x80000) return 0;
    memcpy(blocos, vram + ini, 18 * 32);
    for (int i = 0; i < 16; i++) cores[i] = rfCor(paleta[(e[0] >> 12) * 16 + i]);
    return 1;
}

/* Ponto da moldura; x e y contados do canto da caixa. */
static int rfPonto(const uint8_t *blocos, int linha, int x, int y) {
    const uint8_t *b = blocos + (linha * 6 + (x >> 3)) * 32;
    return b[y * 4 + (x & 7) / 2] >> (x & 1) * 4 & 15;
}

/* meio: quantas linhas de texto. O lado direito e o esquerdo espelhado: o da caixa e largo, por causa da seta. */
static void RemixFalaCaixa(uint32_t *img, int x0, int y0, int w, int meio, const uint8_t *blocos, const uint32_t *cores) {
    const int h = meio + 2 * RF_BORDA;
    for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) {
        const int d = x < w - 1 - x ? x : w - 1 - x;
        const int linha = y < RF_BORDA ? 0 : y >= h - RF_BORDA ? 2 : 1;
        const int by = !linha ? y + 1 : linha == 2 ? 7 - (h - 1 - y) - 1 : (y - RF_BORDA) & 7;
        const int cor = rfPonto(blocos, linha, d < RF_LADO ? d + 2 : 16 + ((x + x0) & 7), by);
        const int X = x0 + x, Y = y0 + y;
        if (cor && X >= 0 && X < 256 && Y >= 0 && Y < 192) img[Y * 256 + X] = cores[cor];
    }
}
#endif
