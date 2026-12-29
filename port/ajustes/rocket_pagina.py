#!/usr/bin/env python3
"""Gera docs/roteiro/rocket.html (equipes da Equipe Rocket e de Giovanni) com o modelo de chefes_pagina.html."""
import json, re
import chefes_pagina as c
d = c.d; P = json.loads((d.A / 'rocket_remix.json').read_text(encoding='utf-8'))
c.hab = {i: t.replace('Ponto Venen.', 'Ponto Venenoso').replace('Cabeça Pedra', 'Cabeça de Pedra') for i, t in c.hab.items()}
out = []
for k, t in P.items():
    if k[0] == '_': continue
    o = d.orig[t['id']]['party']; time = []
    for s, lv, it, gs, *h in t['equipe']:
        p = c.base[s]
        time.append(dict(nome=d.n(s), nv=lv, item=d.itpt[d.IT[it]] if it else '', hab=c.hab[c.AB[p['abilities'][1 if h else 0]]],
                         tipos=list(dict.fromkeys(c.TI[x[5:]] for x in p['types'])), golpes=[c.golpe(g) for g in gs]))
    out.append(dict(id=k, nome=t['nome'], onde=t['onde'], nota=t['nota'], jog=t['jog'], velho=max(m['level'] for m in o), novo=max(p['nv'] for p in time),
                    orig=', '.join(f"{d.n(m['species'][8:])} {m['level']}" for m in o) + '.', time=time))
h = (d.A / 'chefes_pagina.html').read_text(encoding='utf-8')
def troca(a, b):
    global h
    assert a in h, a
    h = h.replace(a, b)
troca('<title>Equipes dos chefes</title>', '<title>Equipes da Rocket</title>')
h = re.sub(r'content="Página[^"]*"', 'content="Página para celular com as equipes para os chefes da Equipe Rocket e para Giovanni em um remix de HeartGold e SoulSilver. Dá para aprovar cada luta, anotar mudanças e copiar as respostas."', h)
troca('<h1>Equipes dos chefes</h1><p>Equipes aprovadas do modo difícil do HGSS Remix, uma opção que começa desligada. Toque em uma coluna ou em um nome para ver a equipe.</p>',
      '<h1>Equipes da Rocket</h1><p>As sete lutas contra os chefes da Equipe Rocket e a do Giovanni, na ordem do jogo. Aprovadas, com as suas mudanças. Ficam na opção Chefes mais difíceis.</p>')
troca('mais forte agora', 'mais forte no remix'); troca('<span>agora</span>', '<span>remix</span>'); troca('agora ${c.novo}', 'remix ${c.novo}')
troca('chefes-resp', 'rocket-resp-2'); troca('MAX=76', 'MAX=58'); troca("['Equipes dos chefes']", "['Equipes da Rocket']")
troca("c.id==='lance'", "c.id==='poco'"); troca('Ex.: trocar o Furret, subir 2 níveis', 'Ex.: trocar o Hypno, subir 2 níveis')
troca('de cada chefe', 'em cada luta'); troca('aria-label="Treinadores"', 'aria-label="Lutas"')
troca('/*DADOS*/', json.dumps(out, ensure_ascii=False, separators=(',', ':')))
(d.R / 'docs/roteiro/rocket.html').write_text(h, encoding='utf-8', newline='\n')
for o in out: print(o['nome'], o['velho'], '->', o['novo'], [f"{p['nome']} {p['nv']} {p['item']} | {p['hab']} | {', '.join(g[0] for g in p['golpes'])}" for p in o['time']])
