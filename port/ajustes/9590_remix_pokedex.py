#!/usr/bin/env python3
"""Remix 9590: a busca da Pokedex mostra metros e quilos quando os textos em portugues estao em uso.
As quatro funcoes originais sao codigo ARM traduzido; plataforma/aplicar.py poe no comeco delas a chamada para estas.
Roda na decompilacao preparada ($C). Pode rodar de novo."""
import sys
from pathlib import Path

p = Path('src/application/pokedex/ov18_021E5C40.c')
s = p.read_text()
if 'REMIX 9590' not in s:
    alvo = 'static void ov18_021E5FA4(void);\n'
    if s.count(alvo) != 1:
        sys.exit('9590: lugar das funcoes nao encontrado')
    s = s.replace(alvo, r'''// REMIX 9590: altura em 0,1 m (999 = fim da barra) e peso em 0,1 kg (9999 = fim da barra).
#include "message_format.h"
extern int P3DS_RemixPortugues(void);
void ov18_021EE3AC(PokedexAppData *pokedexApp, MsgData *msgData, u32 windowId, u32 msgNo, u32 x, u32 y, u32 font, u32 color, u32 align);
static int RemixDexTexto(PokedexAppData *pokedexApp, int valor, int windowId, int msgNo, int digitos) {
    u8 *app = (u8 *)pokedexApp;
    MessageFormat *fmt = *(MessageFormat **)(app + 0x660);
    Window *janela = (Window *)(app + 0xC) + windowId;
    if (!P3DS_RemixPortugues()) {
        return FALSE;
    }
    FillWindowPixelBuffer(janela, 0);
    BufferIntegerAsString(fmt, 0, valor / 10, digitos, PRINTING_MODE_LEFT_ALIGN, TRUE);
    BufferIntegerAsString(fmt, 1, valor % 10, 1, PRINTING_MODE_LEADING_ZEROS, TRUE);
    ov18_021EE3AC(pokedexApp, *(MsgData **)(app + 0x65C), windowId, msgNo, GetWindowWidth(janela) * 8 / 2, 0, 4, 0x00020100, 2);
    return TRUE;
}
int RemixDexAlturaTexto(PokedexAppData *pokedexApp, int altura, int windowId) {
    return RemixDexTexto(pokedexApp, altura, windowId, 175, 3);
}
int RemixDexPesoTexto(PokedexAppData *pokedexApp, int peso, int windowId) {
    return RemixDexTexto(pokedexApp, peso, windowId, 38, 4);
}
// Os algarismos do MAX/MIN: sprites seguidos, sem zeros a esquerda. O ultimo e a casa decimal.
static int RemixDexDigitos(PokedexAppData *pokedexApp, int index, int valor, int divisor, int total) {
    int i, visto = FALSE;
    if (!P3DS_RemixPortugues()) {
        return FALSE;
    }
    for (i = 0; i < 5; i++, divisor /= 10) {
        int d = divisor ? valor / divisor % 10 : 0;
        visto = visto || d || i >= total - 2;
        if (visto && i < total) {
            ov18_021F118C(pokedexApp, index + i, d + 43);
        }
        ov18_021F11C0(pokedexApp, index + i, visto && i < total);
    }
    return TRUE;
}
int RemixDexAlturaDigitos(PokedexAppData *pokedexApp, int index, int altura) {
    return RemixDexDigitos(pokedexApp, index, altura, 100, 3);
}
int RemixDexPesoDigitos(PokedexAppData *pokedexApp, int index, int peso) {
    return RemixDexDigitos(pokedexApp, index, peso, 10000, 5);
}

''' + alvo)
    p.write_text(s)
    print('9590: alterado', p)
