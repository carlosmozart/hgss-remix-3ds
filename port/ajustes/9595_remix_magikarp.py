#!/usr/bin/env python3
"""Remix 9595: o Guru da Pesca mede o MAGIKARP em centimetros quando os textos em portugues estao em uso.
GetMonSize ja devolve milimetros; so muda o numero mostrado. A comparacao e o recorde salvo continuam iguais.
Roda na decompilacao preparada ($C). Pode rodar de novo."""
import sys
from pathlib import Path

p = Path('src/scrcmd_size_record.c')
s = p.read_text()
if 'REMIX 9595' not in s:
    inc = '#include "script_state_misc.h"\n'
    velho = '    r4 = LengthConvertToImperial(score);\n'
    if s.count(inc) != 1 or s.count(velho) != 1:
        sys.exit('9595: trecho nao encontrado')
    s = s.replace(inc, inc + 'extern int P3DS_RemixPortugues(void); // REMIX 9595\n')
    s = s.replace(velho, '    r4 = P3DS_RemixPortugues() ? score : LengthConvertToImperial(score);\n')
    p.write_text(s)
    print('9595: alterado', p)
