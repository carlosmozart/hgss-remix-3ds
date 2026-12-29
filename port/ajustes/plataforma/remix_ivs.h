/* HGSS Remix: IVs e EVs no resumo, com a logica do emerald3ds: o Y troca os proprios numeros da pagina (atributos, IVs,
   EVs) e o titulo dela, sem caixa por cima. No emerald3ds o botao e o A, que aqui ja abre os golpes. Nada e gravado no
   Pokemon. Usa as funcoes de texto do jogo; as posicoes sao as de PokemonSummary (pokemon_summary_internal.h). Incluir em
   ss3ds_glue.c. */
#pragma once
#include <stdint.h>
extern void FillWindowPixelBuffer(void *janela, unsigned char valor);
extern void ScheduleWindowCopyToVram(void *janela);
extern unsigned char GetWindowWidth(void *janela);
extern unsigned int FontID_String_GetWidth(unsigned int fonte, void *texto, unsigned int espaco);
extern unsigned char AddTextPrinterParameterizedWithColor(void *janela, int fonte, void *texto, unsigned int x, unsigned int y, unsigned int vel, unsigned int cor, void *fim);
extern void CopyU16ArrayToString(void *texto, const uint16_t *origem);
extern void ReadMsgDataIntoString(void *msgs, unsigned int n, void *texto);
extern void PlaySE(uint16_t som);
extern volatile int P3DS_SumPress; /* render3ds.cpp: apertos do Y com o resumo aberto */

enum { RI_JANELAS = 4, RI_TITULO = 2, RI_PAGINA_JAN = 0x224, RI_PS = 0x254, RI_MSGS = 0x7A0, RI_TEXTO = 0x7AC, RI_PAGINA = 0x7BC, RI_TAM_JAN = 16, RI_MSG_TITULO = 109, RI_SOM = 1500 };

static void *riTexto(unsigned char *d) { return *(void **)(d + RI_TEXTO); }
static void riEscreve(unsigned char *d, void *jan, const char *t, int dir, int x, unsigned cor) {
    uint16_t c[24]; int n = 0;
    for (; *t && n < 23; t++)
        c[n++] = *t >= '0' && *t <= '9' ? 0x121 + *t - '0' : *t >= 'A' && *t <= 'Z' ? 0x12B + *t - 'A' : *t >= 'a' && *t <= 'z' ? 0x145 + *t - 'a'
               : *t == '(' ? 0x1B9 : *t == ')' ? 0x1BA : *t == '-' ? 0x1BE : *t == '/' ? 0x1B1 : 0x1DE;
    c[n] = 0xFFFF; CopyU16ArrayToString(riTexto(d), c);
    if (dir) x -= (int)FontID_String_GetWidth(0, riTexto(d), 0) >> (dir == 2);
    AddTextPrinterParameterizedWithColor(jan, 0, riTexto(d), x < 0 ? 0 : x, 0, 0xFF, cor, 0);
}
static void riNumero(char *t, int v) { int n = 0; if (v > 999) v = 999; if (v < 0) v = 0; if (v > 99) t[n++] = '0' + v / 100; if (v > 9) t[n++] = '0' + v / 10 % 10; t[n++] = '0' + v % 10; t[n] = 0; }

/* soma do que esta desenhado nas seis janelas: o jogo as reescreve ao trocar de Pokemon ou de pagina */
static unsigned riSoma(unsigned char *jan) {
    unsigned s = 2166136261u;
    for (int i = 0; i < 6; i++, jan += RI_TAM_JAN) { const uint32_t *p = *(const uint32_t **)(jan + 12); if (!p) continue; for (int k = jan[7] * jan[8] * 8; k-- > 0;) s = (s ^ *p++) * 16777619u; }
    return s;
}
static void riDesenha(unsigned char *d, int modo) {
    enum { COR = 1 << 16 | 2 << 8, COR_TITULO = 14 << 16 | 15 << 8 };
    unsigned char *jan = *(unsigned char **)(d + RI_PAGINA_JAN), *tit = d + RI_JANELAS + RI_TITULO * RI_TAM_JAN;
    const uint16_t *at = (const uint16_t *)(d + RI_PS); /* PS, PS maximo, Ataque, Defesa, At. Esp., Def. Esp., Velocidade */
    char t[12];
    for (int i = 0; i < 6; i++, jan += RI_TAM_JAN) {
        const int larg = GetWindowWidth(jan) * 8;
        FillWindowPixelBuffer(jan, 0);
        if (i || modo) { riNumero(t, modo == 1 ? P3DS_SumIV[i] : modo == 2 ? P3DS_SumEV[i] : at[i + 1]); riEscreve(d, jan, t, i ? 1 : 2, i ? larg : larg / 2, COR); }
        else { riNumero(t, at[0]); riEscreve(d, jan, t, 1, larg / 2 - 3, COR); riEscreve(d, jan, "/", 0, larg / 2 - 3, COR); riNumero(t, at[1]);
               riEscreve(d, jan, t, 0, larg / 2 - 3 + 6, COR); }
        ScheduleWindowCopyToVram(jan);
    }
    FillWindowPixelBuffer(tit, 0);
    if (modo) riEscreve(d, tit, modo == 1 ? "IVs (0-31)" : "EVs (0-255)", 0, 0, COR_TITULO);
    else { ReadMsgDataIntoString(*(void **)(d + RI_MSGS), RI_MSG_TITULO, riTexto(d)); AddTextPrinterParameterizedWithColor(tit, 0, riTexto(d), 0, 0, 0xFF, COR_TITULO, 0); }
    ScheduleWindowCopyToVram(tit);
}
static void RemixIvs(unsigned char *d, int abriu) { /* uma vez por quadro, com o resumo aberto */
    static int modo, vistos; static unsigned soma;
    if (abriu) { modo = 0; vistos = P3DS_SumPress; }
    const int apertou = P3DS_SumPress != vistos; vistos = P3DS_SumPress;
    if (!P3DS_SummaryIvsCfg() || (signed char)d[RI_PAGINA] != 1) return;
    unsigned char *jan = *(unsigned char **)(d + RI_PAGINA_JAN); if (!jan) return;
    if (apertou) { modo = (modo + 1) % 3; PlaySE(RI_SOM); }
    else if (!modo || riSoma(jan) == soma) return;
    riDesenha(d, modo); soma = riSoma(jan);
}
