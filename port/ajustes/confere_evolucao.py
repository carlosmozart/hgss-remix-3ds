#!/usr/bin/env python3
"""Regra do autor (29/12/2026): em todo time refeito, quem alcancou o nivel de uma evolucao por nivel entra evoluido;
do 36 em diante, tambem por pedra, troca ou felicidade.
Confere lideres, Liga, rival, Red, Rocket, recrutas e as revanches, que sobem 10 niveis."""
import json
from pathlib import Path
import confere_chefes as c
import treino_chefes as t
import rotas_remix as r
sobe = {}
for x in c.evo:
    for e in x['evos']:
        if e['method'].startswith('EVO_LEVEL') and e['param'] > 1: sobe.setdefault(x['baseSpecies'][8:], []).append((e['param'], e['target'][8:], e['method']))
eq = {**t.equipes(), **{i: v['equipe'] for i, v in t.recrutas().items()}}; erros = 0
for i, time in eq.items():
    for s, lv, *_ in time:
        lv += 10 * (712 <= i <= 727)
        for p, alvo, m in sobe.get(s, []):
            if lv >= p: print(f'treinador {i}: {s} {lv} ja seria {alvo} ({p}, {m})'); erros += 1
        if lv >= 36 and s in r.PEDRA and s != 'PIKACHU':  # o Pikachu do Red fica, por decisao do autor
            print(f'treinador {i}: {s} {lv} ja seria {r.PEDRA[s]}'); erros += 1
print(len(eq), 'times, por evoluir:', erros)
