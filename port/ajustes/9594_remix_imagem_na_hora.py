#!/usr/bin/env python3
"""Remix 9594: a imagem de um personagem chega a memoria de video antes de ele ser desenhado.
No DS a tela so e montada depois do VBlank, entao mandar a imagem no VBlank bastava. O port desenha na hora: no
quadro em que o jogo troca ou cria um personagem, ele saia com a imagem ou as cores de antes (uma silhueta preta ao
colher uma Bolota). Aqui a copia e feita no momento do pedido. O envio do VBlank continua e repete os mesmos dados.
Roda na decompilacao preparada ($C). Pode rodar de novo."""
import sys
from pathlib import Path

TROCAS = {
    'src/unk_02025534.c': [(
        '    GF3dGfxRawResObj_AllocVramAndGetKeys(ret);\n    return ret;\n',
        '    GF3dGfxRawResObj_AllocVramAndGetKeys(ret);\n'
        '    if (ret->plttKey != 0 && !ret->hasLoadedFromHeader) { // REMIX 9594\n'
        '        GF3dGfxRawResObj_LoadTex(ret);\n    }\n    return ret;\n')],
    'src/unk_0202068C.c': [(
        '    GF_CreateNewVramTransferTask((NNS_GFD_DST_TYPE)0, (entry->charVram << 16) >> 13, pSrc, ((entry->charVram & 0x7FFF0000) >> 16) << 4);\n',
        '    GX_BeginLoadTex(); // REMIX 9594\n'
        '    GX_LoadTex(pSrc, (entry->charVram << 16) >> 13, ((entry->charVram & 0x7FFF0000) >> 16) << 4);\n'
        '    GX_EndLoadTex();\n'), (
        '    GF_CreateNewVramTransferTask((NNS_GFD_DST_TYPE)1, (entry->palVram << 16) >> 13, pSrc, ((entry->palVram & 0xFFFF0000) >> 16) << 3);\n',
        '    GX_BeginLoadTexPltt(); // REMIX 9594\n'
        '    GX_LoadTexPltt(pSrc, (entry->palVram << 16) >> 13, ((entry->palVram & 0xFFFF0000) >> 16) << 3);\n'
        '    GX_EndLoadTexPltt();\n')],
}
for nome, trocas in TROCAS.items():
    p = Path(nome)
    s = p.read_text()
    if 'REMIX 9594' in s:
        continue
    for velho, novo in trocas:
        if s.count(velho) != 1:
            sys.exit('9594: trecho nao encontrado em ' + nome)
        s = s.replace(velho, novo)
    p.write_text(s)
    print('9594: alterado', p)
