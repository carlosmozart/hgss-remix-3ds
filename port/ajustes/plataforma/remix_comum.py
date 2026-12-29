#!/usr/bin/env python3
"""Remix: descricao do .cia para o 3DS comum, a partir da do New 3DS: remix_comum.py ENTRADA.rsf SAIDA.rsf"""
import re
import sys

s = open(sys.argv[1]).read()
for chave, velho, novo in (('SystemMode', '64MB', '96MB'), ('SystemModeExt', '124MB', 'Legacy'), ('CpuSpeed', '804MHz', '268MHz'),
                           ('EnableL2Cache', 'true', 'false'), ('CanAccessCore2', 'true', 'false')):
    s, n = re.subn(rf'(?m)^(  {chave} *: ){velho}', rf'\g<1>{novo}', s)
    if n != 1:
        sys.exit(f'3DS comum: {chave}: esperava 1, achei {n}')
open(sys.argv[2], 'w').write(s)
