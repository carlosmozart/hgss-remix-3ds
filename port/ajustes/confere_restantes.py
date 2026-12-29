#!/usr/bin/env python3
"""Confere restantes_remix.json com as mesmas regras de confere_chefes.py. Nos recrutas, so especie e nivel de evolucao
(os golpes sao os do nivel); Muk e Weezing abaixo do nivel de evolucao ja existem assim nas equipes da ROM."""
import json
from pathlib import Path
import confere_chefes as c
TR = json.loads(c.le('files/poketool/trainer/trainers.json'))['trainers']
erros = 0; vistos = set()
def avisa(t):
    global erros
    print(t); erros += 1
def nivel(nome, s, lv, rom=()):
    a = c.ant.get(s)
    if a and a[1] == 'EVO_LEVEL' and lv < a[2] and s not in rom: avisa(f'{nome}: {s} {lv} evolui no {a[2]}')
for nome, t in json.loads((Path(__file__).parent / 'restantes_remix.json').read_text(encoding='utf-8')).items():
    if nome[0] == '_': continue
    for i, quem, time in t.get('recrutas', []):
        assert i not in vistos and len(time) == len(TR[i]['party']); vistos.add(i)
        for s, lv in time:
            assert s in c.esp; nivel(f'{nome} {i}', s, lv, ('MUK', 'WEEZING'))
    for s, lv, it, golpes, *hab in t.get('equipe', []):
        for m in golpes:
            if not c.como(s, m, lv): avisa(f'{nome}: {s} {lv} nao aprende {m}')
        nivel(nome, s, lv)
        if hab and c.base[s]['abilities'][1] == 'ABILITY_NONE': avisa(f'{nome}: {s} so tem uma Habilidade')
        if it and it not in c.item: avisa(f'{nome}: item {it}')
        assert len(golpes) == len(set(golpes)) == 4 and s in c.esp
print('restantes, avisos:', erros)
