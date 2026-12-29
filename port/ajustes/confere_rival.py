#!/usr/bin/env python3
"""Confere rival_remix.json com as mesmas regras de confere_chefes.py."""
import json
from pathlib import Path
import confere_chefes as c
erros = 0
for nome, t in json.loads((Path(__file__).parent / 'rival_remix.json').read_text(encoding='utf-8')).items():
    if nome[0] == '_': continue
    assert (len(t['ids']) == len(t['inicial']) == 3 and len(t['comum']) <= 5) or (nome == 'red' and len(t['comum']) == 6)
    for s, lv, it, golpes, *hab in t['comum'] + t['inicial']:
        for m in golpes:
            if not c.como(s, m, lv): print(f'{nome}: {s} {lv} nao aprende {m}'); erros += 1
        a = c.ant.get(s)
        if a and a[1] == 'EVO_LEVEL' and lv < a[2]: print(f'{nome}: {s} {lv} evolui no {a[2]}'); erros += 1
        if hab and c.base[s]['abilities'][1] == 'ABILITY_NONE': print(f'{nome}: {s} so tem uma Habilidade'); erros += 1
        if it and it not in c.item: print(f'{nome}: item {it}'); erros += 1
        assert len(golpes) == len(set(golpes)) == 4 and s in c.esp
print('rival, avisos:', erros)
