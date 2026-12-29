#!/usr/bin/env python3
"""Gera docs/roteiro/treinadores.html (treinadores_remix.json) com o modelo de chefes_pagina.html."""
import json, re
import chefes_pagina as c
d = c.d; P = json.loads((d.A / 'treinadores_remix.json').read_text(encoding='utf-8'))
CL = {m[1]: int(m[2]) for m in re.finditer(r'#define\s+(TRAINERCLASS_\w+)\s+(\d+)', (d.R / 'include/constants/trainer_class.h').read_text(encoding='utf-8'))}
classe = c.cat('0730'); tipos = lambda s: list(dict.fromkeys(c.TI[x[5:]] for x in c.base[s]['types']))
quem = lambda t: classe[CL[t['class']]] + ' ' + t['name'].split('}')[-1].replace(' & ', ' e ')
nm = lambda s: "Farfetch'd" if s == 'FARFETCHD' else d.n(s)
out = []
for k, t in P.items():
    if k[0] == '_': continue
    rec, velho = [], 0
    for i, _, x in t['recrutas']:
        o = d.orig[i]['party']; velho = max(velho, *(m['level'] for m in o))
        rec.append(dict(q=quem(d.orig[i]), a=', '.join(f"{nm(m['species'][8:])} {m['level']}" for m in o), t=[[nm(m[0]), m[1], tipos(m[0])] for m in x]))
    n = len(rec); nota = t['nota'] or f'{n} treinadores. A quantidade de Pokémon não muda; sobem os níveis, e quem chega ao nível de evoluir entra evoluído. Do nível 36 em diante, também evoluem os de pedra, troca e felicidade. Onde a equipe ficaria repetida, troquei um deles.'
    nota += {'lago': ' O Pescador Raymond fica com os quatro Magikarp, que são a piada dele.', 'r11': ' Os três Magikarp do Kyler e o Magikarp nível 65 do Alex ficam como piada do original.', 'r3': ' Os três Metapod da Stacey ficam como piada do original.', 'r45': ' A Rota 46 não entra, porque os níveis dela são de começo de jogo.'}.get(k, '')
    out.append(dict(id=k, nome=t['nome'], onde=t['onde'], nota=nota, jog=t['jog'], velho=velho, novo=max(m[1] for r in t['recrutas'] for m in r[2]), rec=rec))
h = (d.A / 'chefes_pagina.html').read_text(encoding='utf-8')
def troca(a, b):
    global h
    assert a in h, a
    h = h.replace(a, b)
troca('<title>Equipes dos chefes</title>', '<title>Ginásios e rotas</title>')
h = re.sub(r'content="Página[^"]*"', 'content="Página para celular com os níveis e as equipes dos treinadores dos ginásios e das rotas em um remix de HeartGold e SoulSilver. Dá para aprovar cada trecho, anotar mudanças e copiar as respostas."', h)
troca('<h1>Equipes dos chefes</h1><p>Equipes aprovadas do modo difícil do HGSS Remix, uma opção que começa desligada. Toque em uma coluna ou em um nome para ver a equipe.</p>',
      f'<h1>Ginásios e rotas</h1><p>Equipes aprovadas para {sum(len(o["rec"]) for o in out)} treinadores, de Olivine até o último ginásio de Kanto. Estão no jogo desde a versão 24, na opção Chefes mais difíceis.</p><p>Rotas mais fortes também dão mais EXP: em Kanto, você chega de 2 a 7 níveis acima de antes, se vencer todos. A faixa azul já conta com isso, com uma equipe de seis e uma de quatro.</p>')
troca('mais forte agora', 'mais forte agora'); troca('<span>agora</span>', '<span>agora</span>'); troca('agora ${c.novo}', 'agora ${c.novo}')
troca('de cada chefe', 'de cada trecho'); troca('chefes-resp', 'treinadores-resp-2'); troca('MAX=76', 'MAX=80'); troca("['Equipes dos chefes']", "['Ginásios e rotas']")
troca("c.id==='lance'", "c.id==='olivine'"); troca('Ex.: trocar o Furret, subir 2 níveis', 'Ex.: subir 2 níveis, trocar o Muk do Sam')
troca('</style>', '''.rec{list-style:none;margin:20px 0;padding:0}
.rec li{padding:12px 0;border-top:1px solid var(--line)}.rec p{font-size:15px;color:var(--soft)}
.rec div{display:flex;flex-wrap:wrap;gap:6px;margin-top:7px}
.rec div span{background:var(--pane);border-radius:7px;padding:5px 10px}
</style>''')
i = h.index('<ul class="time">${c.time.map('); f = '<details><summary>Equipe original</summary><p>${c.orig}</p></details>'; j = h.index(f) + len(f)
h = h[:i] + '''<ul class="rec">${c.rec.map(q=>`<li><h3>${q.q}</h3><p>Original: ${q.a}</p><div>${q.t.map(p=>`<span>${p[2].map(t=>`<i class="pt" style="background:${COR[t]}"></i>`).join('')}${p[0]} <b>${p[1]}</b></span>`).join('')}</div></li>`).join('')}</ul><p>Os golpes são os que cada Pokémon aprende até o nível dele, sem item. Quem evoluiu por pedra usa os da forma anterior quando são mais fortes.${['g_surge','g_misty','g_brock','g_blue'].includes(c.id)?' Escolhi à mão só os de quem ficaria sem ataque do próprio tipo.':''}</p><br>''' + h[j:]
troca('/*DADOS*/', json.dumps(out, ensure_ascii=False, separators=(',', ':')))
(d.R / 'docs/roteiro/treinadores.html').write_text(h, encoding='utf-8', newline='\n')
print(len(out), 'trechos', sum(len(o['rec']) for o in out)); print(out[2], out[14]['rec'][:3])
