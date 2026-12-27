#!/usr/bin/env python3
"""Remix 9597: um jogo novo comeca com a velocidade do texto em "rapida" (o original comeca em "media").
Vale so para as opcoes criadas agora: um save que ja existe continua com a velocidade escolhida nele.
Roda na decompilacao preparada ($C). Pode rodar de novo."""
import sys

p = 'src/options.c'
s = open(p).read()
velho = '    options->textSpeed = 1;   // mid speed\n'
novo = '    options->textSpeed = 2;   // REMIX 9597: fast speed\n'
if novo not in s:
    if s.count(velho) != 1:
        sys.exit('9597: options.c: velocidade inicial nao encontrada')
    open(p, 'w').write(s.replace(velho, novo))
    print('9597: alterado', p)
