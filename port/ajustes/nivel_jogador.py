#!/usr/bin/env python3
"""Estima o nivel do jogador antes de cada chefe: soma a EXP de todos os treinadores do caminho (formula do jogo,
battle_command.c: base*nivel/7, x1,5 contra treinador), mais uma parte de selvagens, dividida pela equipe."""
import json, re, sys, collections
from pathlib import Path
R = Path(__file__).resolve().parents[2]
T = json.loads((R / 'files/poketool/trainer/trainers.json').read_text(encoding='utf-8'))['trainers']
ID = {m[1]: int(m[2]) for m in re.finditer(r'#define (TRAINER_\w+)\s+(\d+)', (R / 'include/constants/trainers.h').read_text(encoding='utf-8'))}
B = {x['species']: x['expYield'] for x in json.loads((R / 'files/poketool/personal/personal.json').read_text(encoding='utf-8'))['baseStats']}
mapa = collections.defaultdict(set)
for f in (R / 'files/fielddata/eventdata/zone_event').glob('*.json'):
    for t in re.findall(r'std_trainer\((TRAINER_\w+)\)', f.read_text(encoding='utf-8')): mapa[f.stem.split('_', 1)[1]].add(ID[t])
for f in (R / 'files/fielddata/script/scr_seq').glob('*.s'):
    for t in re.findall(r'(?i)trainer_?battle\w*\s+(?:VAR_\w+, *)?(TRAINER_\w+)', f.read_text(encoding='utf-8', errors='replace')): mapa['S:' + re.sub(r'^scr_seq_\d+_', '', f.stem)].add(ID.get(t, 0))
exp = lambda i: sum(B[m['species'][8:]] * m['level'] // 7 * 3 // 2 for m in T[i]['party'])
if __name__ == '__main__' and '--mapas' in sys.argv:
    for k in sorted(mapa): print(k, sum(map(exp, mapa[k])), ' '.join(f"{T[i]['name'].split('}')[-1]}({max([m['level'] for m in T[i]['party']] or [0])})" for i in sorted(mapa[k])))
# Caminho comum: (chefe, mapas com todos os treinadores vencidos antes dele, mapas em que so uma das 3 versoes de Silver conta)
CAMINHO = [
 ('falkner', 'R30 R31 D15R0101 D15R0102 D15R0103 S:D15R0103 T22GYM0101', 'S:T21'),
 ('bugsy', 'S:T22GYM0101 R32 D25R0101 R33 D26R0102 S:D26R0102 T23GYM0102', ''),
 ('whitney', 'S:T23GYM0102 D37R0102 R34 T25GYM0101', 'S:T23'),
 ('morty', 'S:T25GYM0101 R35 D22R0101 R36 R37 D18R0101 T27GYM0101', 'S:D18R0101'),
 ('chuck', 'S:T27GYM0101 S:T26PC0101 R38 R39 D27R0102 D27R0104 D27R0105 D27R0106 W40 W41 T24GYM0101 S:T24', ''),
 ('jasmine', 'S:T24GYM0101', ''),
 ('pryce', 'S:T26GYM0101 R47 R42 D38R0102 R43 T29 D35R0102 D35R0103 D35R0104 S:D35R0102 S:D35R0104 T28GYM0101 T28GYM0102', ''),
 ('clair', 'S:T28GYM0101 D37R0104 D37R0105 D23R0102 D23R0103 D23R0104 D23R0105 S:D23R0101 S:D23R0104 S:D23R0105 S:D23R0106 R44 T30GYM0101', 'S:D37R0104'),
 ('will', 'S:T30GYM0101 S:T27R0501 R45 R46 D44R0102 R27 R26', 'S:D43R0103'),
]
LIGA = ['will', 'koga', 'bruno', 'karen', 'lance']
KANTO = [
 ('surge', 'P01R0303 P01R0304 P01R0305 P01R0306 P01R0307 S:P01R0303 R06 T06GYM0101', ''),
 ('sabrina', 'S:T06GYM0101 T11GYM0101 R08', ''),
 ('misty', 'S:T11GYM0101 R09 R10R0101 S:R24 S:R25 R25 T04GYM0101', ''),
 ('erika', 'S:T04GYM0101 T07GYM0101', ''),
 ('janine', 'S:T07GYM0101 R11 R12 R13 R14 R15 R17 R18', ''),
 ('brock', 'S:T08GYM0101 R02 R02R0101 R03 R04 T03GYM0101 D46R0101', ''),
 ('blaine', 'S:T03GYM0101 R01 W19 W20 W21 D11R0103', ''),
 ('blue', 'S:D11R0106 T02GYM0101', 'S:D02R0101'),
]
CRESC = [int(x) for x in next(l for l in (R / 'files/poketool/personal/growtbl.csv').read_text().splitlines() if l.startswith('GROWTH_MEDIUM_SLOW')).split(',')[1:]]
SELVAGEM = 1.25  # hipotese: os selvagens rendem mais 25%
def nivel(total, n):
    e = CRESC[5] + total * SELVAGEM / n
    return max(i for i in range(101) if CRESC[i] <= e)
def soma(ms, tres):
    for m in (ms + ' ' + tres).split():
        if m not in mapa: sys.exit('mapa sem treinador: ' + m)
    return sum(exp(i) for m in ms.split() for i in mapa[m]) + sum(exp(i) for m in tres.split() for i in mapa[m]) // 3
if __name__ == '__main__' and '--mapas' not in sys.argv:
    total = 0
    ids = {k: v['id'] for k, v in json.loads((Path(__file__).parent / 'chefes_remix.json').read_text(encoding='utf-8')).items() if k[0] != '_'}
    if '--remix' in sys.argv:  # a EXP tambem sobe quando os chefes sao mais fortes
        for k, v in json.loads((Path(__file__).parent / 'chefes_remix.json').read_text(encoding='utf-8')).items():
            if k[0] != '_': T[v['id']]['party'] = [{'species': 'SPECIES_' + m[0], 'level': m[1]} for m in v['equipe']]
    print('chefe     EXP    equipe de 6 / 5 / 4 / 3   chefe')
    def linha(k): print(f"{k:9}{total:7}  {nivel(total, 6):3} {nivel(total, 5):3} {nivel(total, 4):3} {nivel(total, 3):3}      {max(m['level'] for m in T[ids[k]]['party'])}")
    for k, a, b in CAMINHO:
        total += soma(a, b)
        if k != 'will': linha(k)
    for k in LIGA: linha(k); total += exp(ids[k])
    for k, a, b in KANTO: total += soma(a, b); linha(k)
