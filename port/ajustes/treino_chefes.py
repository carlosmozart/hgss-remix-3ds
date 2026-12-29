#!/usr/bin/env python3
"""Gera treino_remix.json: Nature e EVs de cada Pokemon dos chefes (opcao boss_teams), pelos golpes, item e atributos
dele. Os IVs sao 31 em tudo. Casos especiais em FORA. Rodar de novo ao mudar uma equipe; com --ver, mostra a tabela."""
import json, re, struct, sys
from pathlib import Path
A = Path(__file__).resolve().parent; R = A.parents[1]
le = lambda p: (R / p).read_text(encoding='utf-8', errors='replace')
enum = lambda p, pre: {m[1]: int(m[2]) for m in re.finditer(rf'#define\s+{pre}(\w+)\s+(\d+)\b', le(p))}
esp, mov = enum('include/constants/species.h', 'SPECIES_'), enum('include/constants/moves.h', 'MOVE_')
base = {x['species']: x for x in json.loads(le('files/poketool/personal/personal.json'))['baseStats']}
TR = json.loads(le('files/poketool/trainer/trainers.json'))['trainers']
def narc(p):
    b = (R / p).read_bytes(); n, = struct.unpack_from('<H', b, 24); fim = b.index(b'GMIF') + 8
    return [b[fim + s:fim + e] for s, e in struct.iter_unpack('<II', b[28:28 + 8 * n])]
golpe, aprende = narc('files/poketool/waza/waza_tbl.narc'), narc('files/poketool/personal/wotbl.narc')
inv = {v: k for k, v in mov.items() if not k.startswith('ATTRIBUTE_')}
TIPOS = 'NORMAL FIGHTING FLYING POISON GROUND ROCK BUG GHOST STEEL MYSTERY FIRE WATER GRASS ELECTRIC PSYCHIC ICE DRAGON DARK'.split()
# Chefes da ROM que nao tem equipe nova: Lance e Clair em dupla, revanches.
ROM = [*range(712, 728), 733, 734]


def do_nivel(s, lv):
    """Os quatro ultimos golpes que a especie aprende ate o nivel, como o jogo faz."""
    g = []
    for v, in struct.iter_unpack('<H', aprende[esp[s]]):
        if v == 0xFFFF or v >> 9 > lv: break
        if inv[v & 511] not in g: g = (g + [inv[v & 511]])[-4:]
    return g


def recrutas():
    """id -> {'id', 'iv', 'equipe'} dos recrutas e cientistas: sem item e sem treino, com o IV da ROM."""
    d = {k: v for f in ('restantes', 'treinadores') for k, v in json.loads((A / f'{f}_remix.json').read_text(encoding='utf-8')).items()}
    return {i: {'id': i, 'iv': max(m['difficulty'] for m in TR[i]['party']), 'equipe': [[s, lv, '', g[0] if g else do_nivel(s, lv)] for s, lv, *g in time]}
            for k, v in d.items() if k[0] != '_' for i, _, time in v.get('recrutas', [])}


def equipes():
    """id do treinador -> [(especie, nivel, item, golpes)], na ordem do jogo."""
    r = {}
    for f in ('chefes_remix.json', 'rocket_remix.json', 'restantes_remix.json'):
        for k, v in json.loads((A / f).read_text(encoding='utf-8')).items():
            if k[0] != '_' and 'equipe' in v: r[v['id']] = [m[:4] for m in v['equipe']]
    for k, v in json.loads((A / 'rival_remix.json').read_text(encoding='utf-8')).items():
        if k[0] != '_':
            for i, id_ in enumerate(v['ids']): r[id_] = [m[:4] for m in v['comum'] + v['inicial'][i:i + 1]]
    for id_ in ROM:
        r[id_] = []
        for m in TR[id_]['party']:
            s, lv = m['species'][8:], m['level']; g = [x[5:] for x in m.get('moves', []) if x != 'MOVE_NONE']
            g = g or do_nivel(s, lv)
            if id_ == 719 and s == 'DRAGONAIR': s = 'DRAGONITE'  # evolui no 55; na revanche, chega ao 62
            if id_ == 720 and s == 'ONIX': s = 'STEELIX'  # regra do 36
            r[id_].append((s, lv, m.get('item', 'ITEM_NONE')[5:].replace('NONE', ''), g))
    return r


FIXO = {'NIGHT_SHADE', 'SEISMIC_TOSS', 'SONIC_BOOM', 'DRAGON_RAGE', 'SUPER_FANG', 'COUNTER', 'MIRROR_COAT', 'METAL_BURST', 'ENDEAVOR', 'FAKE_OUT', 'RAPID_SPIN'}
CURA = {'RECOVER', 'ROOST', 'SYNTHESIS', 'MOONLIGHT', 'MORNING_SUN', 'SOFT_BOILED', 'MILK_DRINK', 'SLACK_OFF', 'REST', 'LEECH_SEED', 'WISH', 'AQUA_RING', 'INGRAIN'}
SOBE = {'SWORDS_DANCE': 'atk', 'DRAGON_DANCE': 'atk', 'BULK_UP': 'atk', 'CURSE': 'atk', 'BELLY_DRUM': 'atk', 'NASTY_PLOT': 'spatk', 'CALM_MIND': 'spatk', 'GROWTH': 'spatk', 'CHARGE_BEAM': 'spatk', 'TAIL_GLOW': 'spatk'}
FISICA = {'atk>': dict(spatk='ADAMANT', defn='LONELY', spdef='NAUGHTY', speed='BRAVE'), 'spatk>': dict(atk='MODEST', defn='MILD', spdef='RASH', speed='QUIET'),
          'speed>': dict(spatk='JOLLY', atk='TIMID', defn='HASTY', spdef='NAIVE'), 'def>': dict(spatk='IMPISH', atk='BOLD', speed='RELAXED'), 'spdef>': dict(spatk='CAREFUL', atk='CALM', speed='SASSY')}
# (treinador, especie[, posicao na equipe]): onde a conta erra (suporte rapido, Explosion, Flame Orb, Lock-On...).
FORA = {
    (20, 'PIDGEOTTO'): ('NAIVE', {'atk': 4, 'spatk': 252, 'speed': 252}),
    (31, 'HAUNTER', 2): ('TIMID', {'hp': 252, 'speed': 252, 'spdef': 4}),
    (1, 'GASTLY'): ('TIMID', {'hp': 252, 'speed': 252, 'spdef': 4}),
    (263, 'HAUNTER'): ('JOLLY', {'hp': 252, 'atk': 4, 'speed': 252}),
    (255, 'ELECTRODE'): ('HASTY', {'atk': 4, 'spatk': 252, 'speed': 252}),
    (722, 'ELECTRODE'): ('HASTY', {'atk': 4, 'spatk': 252, 'speed': 252}),
    (257, 'WEEZING'): ('QUIET', {'hp': 252, 'atk': 4, 'spatk': 252}),
    (724, 'WEEZING'): ('QUIET', {'hp': 252, 'atk': 4, 'spatk': 252}),
    (285, 'MEGANIUM'): ('RELAXED', {'hp': 252, 'def': 252, 'spatk': 4}),
    (489, 'MEGANIUM'): ('RELAXED', {'hp': 252, 'def': 252, 'spatk': 4}),
    (705, 'UMBREON'): ('CAREFUL', {'hp': 252, 'def': 4, 'spdef': 252}),
    (712, 'SWELLOW'): ('JOLLY', {'hp': 4, 'atk': 252, 'speed': 252}),
    (713, 'SHEDINJA'): ('ADAMANT', {'atk': 252, 'speed': 252}),
    (715, 'MISMAGIUS'): ('TIMID', {'hp': 252, 'def': 4, 'speed': 252}),
    (717, 'MAGNEZONE'): ('MODEST', {'hp': 252, 'spatk': 252, 'spdef': 4}),
    (717, 'SKARMORY'): ('RELAXED', {'hp': 252, 'atk': 4, 'def': 252}),
    (721, 'LANTURN'): ('MODEST', {'hp': 252, 'spatk': 252, 'spdef': 4}),
    (721, 'MILOTIC'): ('BOLD', {'hp': 252, 'def': 252, 'spatk': 4}),
    (725, 'WOBBUFFET'): ('BOLD', {'hp': 4, 'def': 252, 'spdef': 252}),
    (726, 'MAGCARGO'): ('QUIET', {'hp': 252, 'atk': 4, 'spatk': 252}),
}


def treino(s, lv, item, golpes):
    b = base[s]; f = {'atk': 0, 'spatk': 0}
    for g in golpes:
        ef, classe, forca, tipo = struct.unpack_from('<HBBB', golpe[mov[g]])
        if classe == 2 or g in FIXO: continue
        forca = {'RETURN': 100, 'FACADE': 100, 'GYRO_BALL': 90, 'LOW_KICK': 80, 'GRASS_KNOT': 80, 'FLAIL': 60, 'REVERSAL': 60, 'HIDDEN_POWER': 70, 'MAGNITUDE': 70, 'FRUSTRATION': 100}.get(g, forca)
        f[('atk', 'spatk')[classe]] += max(forca, 40) * (1.5 if 'TYPE_' + TIPOS[tipo] in b['types'] else 1)
    p = {k: v * b[k] for k, v in f.items()}
    for g in golpes:
        if g in SOBE: p[SOBE[g]] *= 1.5
    forte = max(p, key=p.get); fraco = 'spatk' if forte == 'atk' else 'atk'; misto = f[fraco] > 0
    ev = dict(hp=0, atk=0, spatk=0, speed=0); ev['def'] = ev['spdef'] = 0
    ataques = sum(golpe[mov[g]][2] != 2 and g not in FIXO for g in golpes)
    solta = 'def' if b['def'] <= b['spdef'] else 'spdef'  # a defesa pior e a que se pode perder em Nature mista
    if ataques <= 1 or (ataques == 2 and b[forte] < 95 and (set(golpes) & CURA or item == 'LEFTOVERS')):
        # Defensivo: PS e a defesa melhor.
        d = 'def' if b['def'] >= b['spdef'] else 'spdef'
        ev['hp'] = ev[d] = 252; ev['spdef' if d == 'def' else 'def'] = 4
        menos = ('speed' if b['speed'] < 60 else fraco) if misto else ('atk' if f['atk'] == 0 else 'spatk')
        return FISICA[d + '>'][menos], ev
    ev[forte] = 252
    if misto and p[fraco] >= p[forte] * .3: menos = {'def': 'defn', 'spdef': 'spdef'}[solta]; resto = fraco
    elif misto: menos = {'def': 'defn', 'spdef': 'spdef'}[solta]; resto = 'hp'
    else: menos = fraco; resto = 'hp'
    if b['speed'] >= 65 and 'TRICK_ROOM' not in golpes and 'GYRO_BALL' not in golpes:
        ev['speed'] = 252; ev[resto] += 4
        return FISICA[('speed' if b['speed'] >= 95 else forte) + '>'][menos], ev
    ev['hp'] = 252; ev[fraco if misto else 'spdef'] += 4
    return FISICA[forte + '>']['speed' if misto or 'TRICK_ROOM' in golpes or 'GYRO_BALL' in golpes else fraco], ev


ORDEM = ['hp', 'atk', 'def', 'speed', 'spatk', 'spdef']  # a do jogo
# As tres versoes de cada luta do rival tem os mesmos Pokemon.
for a, b in ((1, 266), (1, 269), (263, 267), (263, 270)):
    FORA.update({(b, *k[1:]): v for k, v in list(FORA.items()) if k[0] == a})
if __name__ == '__main__':
    r, visto = {}, {}
    for id_, eq in equipes().items():
        r[id_] = []
        for i, (s, lv, item, g) in enumerate(eq):
            n, ev = FORA.get((id_, s, i)) or FORA.get((id_, s)) or treino(s, lv, item, g)
            ev = [ev.get(x, 0) for x in ORDEM]
            assert sum(ev) <= 510 and max(ev) <= 252
            r[id_].append([n, *ev])
            visto.setdefault((s, item, tuple(g), n, tuple(ev)), []).append(id_)
    (A / 'recrutas_remix.json').write_text('{\n' + ',\n'.join(f'"rec{k}": {json.dumps(v)}' for k, v in recrutas().items()) + '\n}\n', encoding='utf-8', newline='\n')
    (A / 'treino_remix.json').write_text('{\n' + ',\n'.join(f'"{k}": {json.dumps(v)}' for k, v in r.items()) + '\n}\n', encoding='utf-8', newline='\n')
    print(len(r), 'equipes,', sum(map(len, r.values())), 'Pokemon')
    if '--ver' in sys.argv:
        for (s, it, g, n, ev), ids in visto.items():
            print(ids[0], s, it, ' '.join(g).lower(), '|', n, '/'.join(f'{e}{x}' for x, e in zip(('hp', 'at', 'df', 'sp', 'sa', 'sd'), ev) if e))
