#!/usr/bin/env python3
"""Remix 9573: acentos no teclado de nomes (jogador, rival, apelidos, Caixas e grupos). A quarta fila das paginas de
maiusculas e de minusculas esta vazia no jogo e tem 13 teclas; aqui recebe as 13 letras acentuadas do portugues, que ja
existem nas fontes do jogo. Nenhuma outra tecla muda. Roda na decompilacao preparada ($C). Pode rodar de novo."""
import sys

LETRAS = ['Aacute', 'Agrave', 'Acarat', 'Atilde', 'Eacute', 'Ecarat', 'Iacute',
          'Oacute', 'Ocarat', 'Otilde', 'Uacute', 'Ccedilla', 'Uumlaut']
p = 'src/naming_screen.c'
s = open(p).read()
if 'REMIX 9573' in s:
    sys.exit(0)
for fila, letras in (('Upper', LETRAS), ('Lower', [n[0].lower() + n[1:] for n in LETRAS])):
    inicio = f'static const u16 sKeyboardRow_{fila}_4[] = {{ '
    velho = inicio + 'CHAR_SPACE, ' * 13 + 'EOS };'
    if s.count(velho) != 1:
        sys.exit(f'9573: {p}: esperava 1, achei {s.count(velho)}: fila {fila}_4')
    s = s.replace(velho, inicio + ''.join(f'CHAR_{n}, ' for n in letras) + 'EOS }; // REMIX 9573')
open(p, 'w').write(s)
print('9573: alterado', p)
