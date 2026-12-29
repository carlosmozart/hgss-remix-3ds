#!/usr/bin/env python3
"""Gera docs/roteiro/rival.html (equipes do Silver) com o modelo de chefes_pagina.html."""
import json
import chefes_pagina as c
d = c.d; P = json.loads((d.A / 'rival_remix.json').read_text(encoding='utf-8'))
NOME = dict(azalea='Azalea', ecruteak='Ecruteak', goldenrod='Goldenrod', vitoria='Estrada da Vitória', mtmoon='Mt. Moon', indigo='Planalto Índigo', red='Red')
INI = ['Se você começou com Totodile', 'Se você começou com Chikorita', 'Se você começou com Cyndaquil']
FINAL = {'BAYLEEF': 0, 'MEGANIUM': 0, 'QUILAVA': 1, 'TYPHLOSION': 1, 'CROCONAW': 2, 'FERALIGATR': 2}
out = []
for k, t in P.items():
    if k[0] == '_': continue
    time = []
    for s, lv, it, gs, *h in t['comum'] + t['inicial']:
        p = c.base[s]
        time.append(dict(nome=d.n(s), nv=lv, item=d.itpt[d.IT[it]] if it else '', hab=c.hab[c.AB[p['abilities'][1 if h else 0]]],
                         tipos=list(dict.fromkeys(c.TI[x[5:]] for x in p['types'])), golpes=[c.golpe(g) for g in gs], so=INI[FINAL[s]] if s in FINAL else ''))
    o = [d.orig[i]['party'] for i in t['ids']]
    for i, eq in enumerate(o if t['inicial'] else []):
        assert FINAL[eq[-1]['species'][8:]] == i, (k, i, eq[-1])
    lista = lambda e: ', '.join(f"{d.n(m['species'][8:])} {m['level']}" for m in e)
    out.append(dict(id=k, nome=NOME[k], onde=t['onde'], nota=t['nota'], jog=t['jog'], velho=max(m['level'] for m in o[0]), novo=max(p['nv'] for p in time),
                    orig=lista(o[0]) + ('. Nas outras versões, o último é ' + ' ou '.join(f"{d.n(e[-1]['species'][8:])} {e[-1]['level']}" for e in o[1:]) if o[1:] else '') + '.', time=time))
h = (d.A / 'chefes_pagina.html').read_text(encoding='utf-8')
def troca(a, b):
    global h
    assert a in h, a
    h = h.replace(a, b)
troca('<title>Equipes dos chefes</title>', '<title>Equipes do rival</title>')
i = h.index('content="Página'); h = h[:i] + 'content="Página para celular com a equipes das seis lutas contra o rival Silver e a do Red em um remix de HeartGold e SoulSilver. Dá para aprovar cada luta, anotar mudanças e copiar as respostas.">' + h[h.index('\n', i):]
troca('<h1>Equipes dos chefes</h1><p>Equipes aprovadas do modo difícil do HGSS Remix, uma opção que começa desligada. Toque em uma coluna ou em um nome para ver a equipe.</p>',
      '<h1>Equipes do rival e do Red</h1><p>As seis lutas do Silver, aprovadas, e a do Red, agora com o Espeon. Ficam na mesma opção dos líderes, que começa desligada.</p>')
troca('mais forte agora', 'mais forte no remix'); troca('<span>agora</span>', '<span>remix</span>'); troca('agora ${c.novo}', 'remix ${c.novo}')
troca('chefes-resp', 'rival-resp-3'); troca('MAX=76', 'MAX=96'); troca("['Equipes dos chefes']", "['Equipes do rival e do Red']")
troca("c.id==='lance'", "c.id==='azalea'"); troca('Ex.: trocar o Furret, subir 2 níveis', 'Ex.: trocar o Sneasel, subir 2 níveis')
troca('de cada chefe', 'em cada luta'); troca('aria-label="Treinadores"', 'aria-label="Lutas"')
troca('<div class="corpo"><p>${p.tipos', '<div class="corpo">${p.so?`<p class="so">${p.so}</p>`:\'\'}<p>${p.tipos')
troca('.gol{display:grid', '.corpo .so{font-weight:700;color:var(--ink)}\n.gol{display:grid')
troca('/*DADOS*/', json.dumps(out, ensure_ascii=False, separators=(',', ':')))
(d.R / 'docs/roteiro/rival.html').write_text(h, encoding='utf-8', newline='\n')
for o in out: print(o['nome'], o['velho'], '->', o['novo'], [p['nome'] + str(p['nv']) + ' ' + p['item'] for p in o['time']])
