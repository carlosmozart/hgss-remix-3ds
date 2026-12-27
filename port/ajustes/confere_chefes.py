#!/usr/bin/env python3
"""Confere chefes_remix.json: cada golpe existe para a especie ate aquele nivel (nivel, MT/MO, tutor, ovo ou forma
anterior), o nivel permite a evolucao, e ha uma segunda Habilidade quando pedida."""
import json, re, struct
from pathlib import Path
R = Path(__file__).resolve().parents[2]; P = R / 'files/poketool/personal'
le = lambda p: (R / p).read_text(encoding='utf-8', errors='replace')
def enum(p, pre):
    return {m[1]: int(m[2], 0) for m in re.finditer(rf'#define\s+{pre}(\w+)\s+(\d+|0x[0-9A-Fa-f]+)\b', le(p))}
esp, mov, item = enum('include/constants/species.h', 'SPECIES_'), enum('include/constants/moves.h', 'MOVE_'), enum('include/constants/items.h', 'ITEM_')
base = {x['species']: x for x in json.loads((P / 'personal.json').read_text(encoding='utf-8'))['baseStats']}
evo = json.loads((P / 'evo.json').read_text(encoding='utf-8'))['evoTable']
ant = {e['target'][8:]: (x['baseSpecies'][8:], e['method'], e['param']) for x in evo for e in x['evos']}
def narc(p):
    b = (R / p).read_bytes(); n, = struct.unpack_from('<H', b, 24); i = 28
    fim = b.index(b'GMIF') + 8
    return [b[fim + s:fim + e] for s, e in struct.iter_unpack('<II', b[i:i + 8 * n])]
nivel = narc('files/poketool/personal/wotbl.narc')
tm = re.findall(r'MOVE_(\w+)', le('src/item.c').split('sTMHMMoves[] = {')[1].split('};')[0])
ovo, atual = {}, None; inv = {v: k for k, v in esp.items()}; b = narc('files/data/kowaza.narc')[0]
for v, in struct.iter_unpack('<H', b[:len(b) & ~1]):
    if v == 0xFFFF: break
    if v > 20000: atual = inv.get(v - 20000); ovo[atual] = set()
    elif atual: ovo[atual].add(v)
tut = json.loads(le('files/fielddata/wazaoshie/waza_oshie.json'))
def tutor(s, m):
    return any(x['mon'] == 'SPECIES_' + s and 'TUTOR_' + m in x['moves'] for x in tut['tutor'])
def como(s, m, lv):
    while s:
        for v, in struct.iter_unpack('<H', nivel[esp[s]]):
            if v == 0xFFFF: break
            if v & 511 == mov[m] and v >> 9 <= lv: return f'nv {v >> 9}'
        x = base[s]
        if m in tm:
            i = tm.index(m)
            if (i < 92 and i + 1 in x['tms']) or (i >= 92 and i - 91 in x['hms']): return 'MT'
        if tutor(s, m): return 'tutor'
        if mov[m] in ovo.get(s, ()): return 'ovo'
        s = ant.get(s, (None,))[0]
erros = 0
for nome, t in json.loads((Path(__file__).parent / 'chefes_remix.json').read_text(encoding='utf-8')).items():
    if nome[0] == '_': continue
    for s, lv, it, golpes, *hab in t['equipe']:
        for m in golpes:
            if not como(s, m, lv): print(f'{nome}: {s} {lv} nao aprende {m}'); erros += 1
        a = ant.get(s)
        if a and a[1] == 'EVO_LEVEL' and lv < a[2]: print(f'{nome}: {s} {lv} evolui no {a[2]}'); erros += 1
        if hab and base[s]['abilities'][1] == 'ABILITY_NONE': print(f'{nome}: {s} so tem uma Habilidade'); erros += 1
        if it and it not in item: print(f'{nome}: item {it}'); erros += 1
        assert 1 <= len(golpes) <= 4 and s in esp
print('avisos:', erros)
