#!/usr/bin/env python3
"""Remix 9592: o painel de baixo mostra os nomes de lugares e itens com acento.
O port copia esses nomes do jogo (ganchos 0080, 0081, 0167 e 0287) e trocava toda letra acentuada por espaco. As letras
de A com crase a y com trema estao na mesma ordem no jogo (0x15F) e no Latin-1 (0xC0), que o painel ja sabe desenhar.
So leitura: nada vai para o save. Roda na decompilacao preparada ($C). Pode rodar de novo."""
import sys

p = 'src/field/field_control.c'
s = open(p).read()
if 'REMIX 9592' not in s:
    for velho, novo in (
        ("        else if (ch == CHAR_PERIOD) out[n++] = '.';\n",
         "        else if (ch >= 0x15F && ch <= 0x19E) out[n++] = (char)(ch - 0x15F + 0xC0); /* REMIX 9592 */\n"),
        ("        } else if (ch == CHAR_PERIOD) {\n            buf[n++] = '.';\n",
         "        } else if (ch >= 0x15F && ch <= 0x19E) {\n            buf[n++] = (char)(ch - 0x15F + 0xC0); /* REMIX 9592 */\n"),
    ):
        if s.count(velho) != 1:
            sys.exit('9592: field_control.c: trecho nao encontrado: ' + velho.strip())
        s = s.replace(velho, novo + velho)
    open(p, 'w').write(s)
    print('9592: alterado', p)
