#!/usr/bin/env python3
"""Gera docs/roteiro/restantes.html (proposta de restantes_remix.json) com o modelo de chefes_pagina.html."""
import json, re
import chefes_pagina as c
d = c.d; P = json.loads((d.A / 'restantes_remix.json').read_text(encoding='utf-8'))
c.hab = {i: t.replace('Ponto Venen.', 'Ponto Venenoso').replace('Cabeça Pedra', 'Cabeça de Pedra').replace('Isol. Acúst.', 'Isolamento Acústico').replace('Punho Ferro', 'Punho de Ferro') for i, t in c.hab.items()}
nome = lambda s: d.n(s)
tipos = lambda s: list(dict.fromkeys(c.TI[x[5:]] for x in c.base[s]['types']))
antes = lambda i: ', '.join(f"{nome(m['species'][8:])} {m['level']}" for m in d.orig[i]['party'])
out = []
for k, t in P.items():
    if k[0] == '_': continue
    o = dict(id=k, nome=t['nome'], onde=t['onde'], nota=t['nota'], jog=t['jog'])
    if 'recrutas' in t:
        o.update(velho=max(m['level'] for i, _, _ in t['recrutas'] for m in d.orig[i]['party']), novo=max(lv for *_, x in t['recrutas'] for _, lv in x),
                 rec=[dict(q=q, a=antes(i), t=[[nome(s), lv, tipos(s)] for s, lv in x]) for i, q, x in t['recrutas']])
    else:
        time = []
        for s, lv, it, gs, *h in t['equipe']:
            p = c.base[s]
            time.append(dict(nome=nome(s), nv=lv, item=d.itpt[d.IT[it]] if it else '', hab=c.hab[c.AB[p['abilities'][1 if h else 0]]], tipos=tipos(s), golpes=[c.golpe(g) for g in gs]))
        o.update(velho=max(m['level'] for m in d.orig[t['id']]['party']), novo=max(p['nv'] for p in time), orig=antes(t['id']) + '.', time=time)
    out.append(o)
h = (d.A / 'chefes_pagina.html').read_text(encoding='utf-8')
def troca(a, b):
    global h
    assert a in h, a
    h = h.replace(a, b)
troca('<title>Equipes dos chefes</title>', '<title>Treinadores que faltam</title>')
h = re.sub(r'content="Página[^"]*"', 'content="Página para celular com a proposta de equipes para Eusine, recrutas da Rocket, Kimono Girls e a segunda rodada da Elite Four em um remix de HeartGold e SoulSilver. Dá para aprovar cada grupo, anotar mudanças e copiar as respostas."', h)
troca('<h1>Equipes dos chefes</h1><p>Equipes aprovadas do modo difícil do HGSS Remix, uma opção que começa desligada. Toque em uma coluna ou em um nome para ver a equipe.</p>',
      '<h1>Treinadores que faltam</h1><p>Proposta para Eusine, recrutas da Rocket, Kimono Girls e a segunda Elite Four, na ordem do jogo. Nada mudou no jogo ainda. As equipes entrariam na opção Chefes mais difíceis.</p>')
troca('mais forte agora', 'mais forte na proposta'); troca('<span>agora</span>', '<span>proposta</span>'); troca('agora ${c.novo}', 'proposta ${c.novo}')
troca('chefes-resp', 'restantes-resp-1'); troca('MAX=76', 'MAX=86'); troca("['Equipes dos chefes']", "['Treinadores que faltam']")
troca("c.id==='lance'", "c.id==='eusine'"); troca('Ex.: trocar o Furret, subir 2 níveis', 'Ex.: subir 2 níveis, trocar a Jynx')
troca('de cada chefe', 'de cada grupo')
troca('</style>', '''.rec{list-style:none;margin:20px 0;padding:0}
.rec li{padding:12px 0;border-top:1px solid var(--line)}.rec p{font-size:15px;color:var(--soft)}
.rec div{display:flex;flex-wrap:wrap;gap:6px;margin-top:7px}
.rec div span{background:var(--pane);border-radius:7px;padding:5px 10px}
</style>''')
troca('<ul class="time">${c.time.map(', '${c.rec?`<ul class="rec">${c.rec.map(q=>`<li><h3>${q.q}</h3><p>Original: ${q.a}</p><div>${q.t.map(p=>`<span>${p[2].map(t=>`<i class="pt" style="background:${COR[t]}"></i>`).join(\'\')}${p[0]} <b>${p[1]}</b></span>`).join(\'\')}</div></li>`).join(\'\')}</ul><p>Os golpes são os que cada Pokémon aprende até o nível dele, sem item.</p><br>`:`<ul class="time">${c.time.map(')
troca('''<details><summary>Equipe original</summary><p>${c.orig}</p></details>''', '''<details><summary>Equipe original</summary><p>${c.orig}</p></details>`}''')
troca('/*DADOS*/', json.dumps(out, ensure_ascii=False, separators=(',', ':')))
(d.R / 'docs/roteiro/restantes.html').write_text(h, encoding='utf-8', newline='\n')
for o in out: print(o['nome'], o['jog'], o['velho'], '->', o['novo'], [f"{p['nome']} {p['nv']} {p['item']} | {p['hab']} | {', '.join(g[0] for g in p['golpes'])}" for p in o.get('time', [])] or [(r['q'], r['a'], [(x[0], x[1]) for x in r['t']]) for r in o['rec']])
