#!/usr/bin/env python3
"""HGSS Remix 9596: "Online Settings", que o port poe no menu inicial (gancho 0269), em portugues.
Sem os textos em portugues no cartao, fica como no port. Roda na decompilacao preparada; pode repetir."""
from pathlib import Path
import sys

caminho = Path('src/application/main_menu/main_menu.c')
s = caminho.read_text(encoding='utf-8')
if 'REMIX 9596' not in s:
    fim = '            0x0157, 0xFFFF\n        };\n'
    copia = 'CopyU16ArrayToString(text, label);'
    novo = 'String_New(NELEMS(label), HEAP_ID_MAIN_MENU)'
    if any(s.count(x) != 1 for x in (fim, copia, novo)):
        sys.exit('9596: o rotulo do port mudou')
    s = s.replace(fim, fim + '''        extern int P3DS_RemixPortugues(void); // REMIX 9596
        static const u16 rotulo[] = { // AJUSTES DE CONEXAO, com til
            0x012B, 0x0134, 0x013F, 0x013D, 0x013E, 0x012F, 0x013D, 0x01DE, 0x012E, 0x012F, 0x01DE, 0x012D, 0x0139, 0x0138, 0x012F, 0x0142, 0x0162, 0x0139, 0xFFFF
        };
''')
    s = s.replace(copia, 'CopyU16ArrayToString(text, P3DS_RemixPortugues() ? rotulo : label);')
    s = s.replace(novo, 'String_New(NELEMS(rotulo), HEAP_ID_MAIN_MENU)')
    caminho.write_text(s, encoding='utf-8')
    print('9596: alterado', caminho)
