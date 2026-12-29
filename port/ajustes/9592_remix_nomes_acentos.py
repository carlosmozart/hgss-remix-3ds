#!/usr/bin/env python3
"""Remix 9592: o painel de baixo mostra os nomes de lugares e itens com acento.
Tambem poe em portugues o aviso do PC em qualquer lugar (gancho 0293), que estava escrito no codigo.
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

if 'O PC agora abre' not in s:  # aviso do PC em qualquer lugar
    for velho, novo in (
        ("        if (p[0] == 0xC3 && p[1] == 0xA9) { String_AddChar(str, CHAR_eacute); p++; continue; }\n",
         "        if (p[0] == 0xC3 && p[1] >= 0x80 && p[1] <= 0xBF) { String_AddChar(str, (u16)(0x15F + p[1] - 0x80)); p++; continue; }\n"),
        (r'"The Pok\xc3\xa9mon Storage System can now\nbe used from the Touch Screen."',
         r'"O PC agora abre em qualquer lugar!\nToque em CAIXAS, no menu da equipe."'),
    ):
        if s.count(velho) != 1:
            sys.exit('9592: field_control.c: trecho nao encontrado: ' + velho.strip())
        s = s.replace(velho, novo)
    open(p, 'w').write(s)
    print('9592: aviso do PC em portugues')
