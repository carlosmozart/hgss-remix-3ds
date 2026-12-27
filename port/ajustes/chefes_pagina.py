#!/usr/bin/env python3
"""Gera docs/roteiro/equipes.html (chefes_pagina.html + chefes_remix.json). Refaz tambem docs/CHEFES.md."""
import json, re, struct
import chefes_doc as d
R = d.R
TIPO = 'Normal Lutador Voador Venenoso Terra Pedra Inseto Fantasma Aço ??? Fogo Água Planta Elétrico Psíquico Gelo Dragão Noturno'.split()
TI = dict(zip('NORMAL FIGHTING FLYING POISON GROUND ROCK BUG GHOST STEEL MYSTERY FIRE WATER GRASS ELECTRIC PSYCHIC ICE DRAGON DARK'.split(), TIPO))
def cat(n):
    r, i = {}, None
    for l in (R / f'tools/locales/pt_br/msg/{n}.txt').read_text(encoding='utf-8').splitlines():
        m = re.match(r'\[(\d+)\]', l)
        if m: i = int(m[1])
        elif i is not None and l.strip() and not l.startswith('#'): r.setdefault(i, l.strip())
    return r
longo, hab = cat('0003'), cat('0720')
for curto, cheio in (('Força Inter.', 'Força Interior'), ('Abs.', 'Absorção '), ('Arm.', 'Armadura de'), ('Brilh.', 'Brilhante'), ('Gordura Esp.', 'Gordura Espessa'),
                     ('Aguç.', 'Aguçado'), ('Comp.', 'Compostos'), ('Verten.', 'Vertente')):
    hab = {i: t.replace(curto, cheio) for i, t in hab.items()}
AB = {m[1]: int(m[2]) for m in re.finditer(r'#define\s+(ABILITY_\w+)\s+(\d+)', (R / 'include/constants/abilities.h').read_text(encoding='utf-8'))}
base = {x['species']: x for x in json.loads((R / 'files/poketool/personal/personal.json').read_text(encoding='utf-8'))['baseStats']}
b = (R / 'files/poketool/waza/waza_tbl.narc').read_bytes(); ini = b.index(b'GMIF') + 8
def golpe(g):
    i = d.mov[g]; s, _ = struct.unpack_from('<II', b, 28 + 8 * i)
    _, _, forca, tipo = struct.unpack_from('<HBBB', b, ini + s)
    return [longo.get(i, d.pt[i]), TIPO[tipo], forca]
ONDE = dict(falkner='Violet', bugsy='Azalea', whitney='Goldenrod', morty='Ecruteak', chuck='Cianwood', jasmine='Olivine', pryce='Mahogany', clair='Blackthorn', will='Elite Four', koga='Elite Four', bruno='Elite Four', karen='Elite Four', lance='Campeão', surge='Vermilion', sabrina='Saffron', misty='Cerulean', erika='Celadon', janine='Fuchsia', brock='Pewter', blaine='Cinnabar (Seafoam Islands)', blue='Viridian')
out = []
for _, nomes in d.BLOCOS:
    for k in nomes.split():
        t = d.eq[k]; o = d.orig[t['id']]; time = []
        for s, lv, it, gs, *h in t['equipe']:
            p = base[s]
            time.append(dict(nome=d.n(s), nv=lv, item=d.itpt[d.IT[it]] if it else '', hab=hab[AB[p['abilities'][1 if h else 0]]],
                             tipos=list(dict.fromkeys(TI[x[5:]] for x in p['types'])), golpes=[golpe(g) for g in gs]))
        out.append(dict(id=k, nome=o['name'].split('}')[-1], onde=ONDE[k], nota=d.NOTA[k], jog=[int(x) for x in d.nivel[k].split(' a ')],
                        velho=max(m['level'] for m in o['party']), novo=max(p['nv'] for p in time),
                        orig=', '.join(f"{d.n(m['species'][8:])} {m['level']}" for m in o['party']) + '.', time=time))
html = (d.A / 'chefes_pagina.html').read_text(encoding='utf-8').replace('/*DADOS*/', json.dumps(out, ensure_ascii=False, separators=(',', ':')))
(R / 'docs/roteiro/equipes.html').write_text(html, encoding='utf-8', newline='\n')
print(len(out), 'treinadores;', json.dumps(out[12]['time'][:2], ensure_ascii=False))
