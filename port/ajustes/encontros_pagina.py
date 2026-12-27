#!/usr/bin/env python3
"""Gera docs/roteiro/encontros.html e docs/ENCONTROS.md a partir de encontros_remix.json e das tabelas do jogo."""
import json
from pathlib import Path
import confere_encontros as c
R, A = c.R, Path(__file__).parent
enc, res = c.analisa([])
LUGAR = dict(R38='Rota 38', R39='Rota 39', R42='Rota 42', D18R0102='Burned Tower, subsolo', D39R0102='Ice Path, B1F', D39R0103='Ice Path, B2F', D39R0104='Ice Path, B3F',
             D42R0101='Dark Cave, lado da Rota 45', D42R0102='Dark Cave, lado da Rota 31', R35='Rota 35', D38R0101='Mt. Mortar, entrada', W41='Rota 41', R45='Rota 45')
HORA = {'mdn': 'o dia todo', 'n': 'à noite'}
# de/para: insignias (9,6 = Liga; 11,4 = Kanto ou Mt. Silver)
INFO = {
 'slugma': (11.4, 2.6, 'Rotas 16 a 18, em Kanto', 'Desde Ecruteak', 'Um tipo Fogo cedo, na torre que pegou fogo. No nível 16 é fraco e não resolve o Morty.'),
 'murkrow': (11.4, 3, 'Rota 7, à noite, e o Safári', 'Desde Ecruteak', 'Só à noite, como em Kanto. No nível 16 ajuda contra o Morty (28) sem decidir a luta.'),
 'houndour': (11.4, 3, 'Rota 7, à noite, e o Safári', 'Desde Ecruteak', 'Fogo e Noturno, útil contra Jasmine e Pryce. Evolui no 24.'),
 'misdreavus': (5, None, 'Cliff Cave, à noite', 'Já aparece em Johto', 'Corrigindo o que eu tinha anotado: não é só do pós-jogo. Recomendo não mexer.'),
 'sneasel': (11.4, 7, 'Mt. Silver e Rota 28', '7 insígnias', 'Gelo e Noturno na caverna de gelo, antes da Clair. Os Swinub continuam comuns.'),
 'larvitar': (11.4, 7, 'Mt. Silver e o Safári', '7 insígnias', 'Raro de propósito. Só vira Tyranitar no nível 55, então não quebra a Liga.'),
 'dunsparce': (None, None, 'Dark Cave, 1%', 'Desde o início', 'Hoje a chance é de 1%, fora dos dias de aparição em massa.'),
 'yanma': (None, None, 'Rota 35, 1%', '2 insígnias', 'Hoje a chance é de 1%, e ele depende da aparição em massa.'),
 'snubbull': (None, None, 'Rota 38, 1%', 'Desde Ecruteak', 'Hoje a chance é de 1%, e ele depende da aparição em massa.'),
 'marill': (None, None, 'Mt. Mortar, 1%', 'Desde Ecruteak', 'Hoje a chance é de 1%, e ele depende da aparição em massa ou do Safári.'),
 'mantine': (None, None, 'não existe na SoulSilver', 'Com Surfe', 'Na HeartGold fica na mesma rota.'),
 'phanpy': (None, None, 'não existe na SoulSilver', '7 insígnias', 'Na HeartGold fica na mesma rota. O Teddiursa cai para 5%.'),
 'gligar': (None, None, 'não existe na SoulSilver', '7 insígnias', 'Na HeartGold fica na mesma rota.')}
NOME = {'SLUGMA': 'Slugma'}
cap = lambda s: {'NIDORAN_M': 'Nidoran♂', 'NIDORAN_F': 'Nidoran♀'}.get(s, s.capitalize())


def item(k):
    de, para, hoje, quando, nota = INFO[k]; linhas = []
    for m, tp, hs, pos in enc[k]['trocas']:
        x = next(l for l in res[k] if l['mapa'] == m); a, b = x['nv']
        sai = ', '.join(f"{cap(s)} de {v[0]}% para {v[1]}%" for s, v in x['sai'].items())
        linhas.append([LUGAR[m], f"{x['depois']}%", f"{HORA[hs]}, nível {a if a == b else f'{a} a {b}'}{', surfando' if tp == 's' else ''}. {sai}"])
    if not linhas: linhas = [['Cliff Cave', '5%', 'à noite, nível 20. Sem mudança']]
    legal = 'loc' in enc[k] or not enc[k]['trocas']
    return dict(id=k, nome=cap(k.upper()), de=de, para=para, hoje=hoje, quando=quando, linhas=linhas, nota=('' if not enc[k]['trocas'] or 'loc' in enc[k] else f'Hoje: {hoje}. ') + nota,
                leal=['s', 'Continua legal no PKHeX'] if legal else ['x', 'O PKHeX acusa quem for pego aqui'], sem=not enc[k]['trocas'])


evo = json.loads((R / 'files/poketool/personal/evo.json').read_text(encoding='utf-8'))['evoTable']
def usa(*ps):
    r = []
    for p in ps:
        for e in evo:
            for v in e['evos']:
                if 'STONE' in v['method'] and v['param'] == 'ITEM_' + p and e['baseSpecies'][8:] not in ('PANSAGE',): r.append(cap(v['target'][8:]))
    return ', '.join(dict.fromkeys(r))
PED = [('pedras4', 'Pedras com 4 insígnias', 'Depois do Morty', [('Fire Stone', 'FIRE_STONE'), ('Water Stone', 'WATER_STONE'), ('Thunderstone', 'THUNDERSTONE'), ('Leaf Stone', 'LEAF_STONE')], 'As quatro básicas. Chuck (35) e Jasmine (36) seguram Pokémon já evoluídos.'),
       ('pedras5', 'Pedras com 5 insígnias', 'Metade de Johto', [('Moon Stone', 'MOON_STONE'), ('Sun Stone', 'SUN_STONE')], 'Nidoking e Nidoqueen aprendem golpes de quase todos os tipos, por isso vêm depois.'),
       ('pedras7', 'Pedras com 7 insígnias', 'Antes da Clair', [('Shiny Stone', 'SHINY_STONE'), ('Dusk Stone', 'DUSK_STONE'), ('Dawn Stone', 'DAWN_STONE')], 'Evoluções de Sinnoh, as mais fortes. Chegam para a Clair e a Liga.')]
G = [
 dict(nome='Antes de Kanto', texto='Os casos mais reclamados. O nível é o dos Pokémon que já vivem no lugar, e nenhuma espécie some da rota.', itens=[item(k) for k in ('slugma', 'murkrow', 'houndour', 'misdreavus', 'sneasel', 'larvitar')]),
 dict(nome='Os de 1%', texto='Quatro de Johto que quase ninguém encontra. A troca imita a aparição em massa que o jogo já tem, então o PKHeX aceita.', itens=[item(k) for k in ('dunsparce', 'yanma', 'snubbull', 'marill')]),
 dict(nome='Exclusivos da HeartGold', texto='Ideia extra: hoje, na SoulSilver, só vêm por troca. Recuse se quiser manter a diferença entre as versões.', itens=[item(k) for k in ('mantine', 'phanpy', 'gligar')]),
 dict(nome='A opção no menu', texto='Como o jogador escolhe.', itens=[dict(id='opcao', nome='Três posições', quando='Desligada no início', linhas=[['Desligada', '', 'o jogo original'], ['Só os legais', '', 'apenas os de 1%'], ['Todos', '', 'tudo o que você aprovar']], nota='Assim, quem leva Pokémon para o PKHeX ou para outros jogos também pode usar.', de=None, para=None, sem=True)]),
 dict(nome='Pedras em Goldenrod', texto='No 4º andar da loja de departamentos, no balcão que já vende vitaminas. O preço de 2.100 é o que o jogo já dá às pedras. A prateleira cresce sozinha com as insígnias.',
      itens=[dict(id=i, nome=n, quando=q, linhas=[[p, '2.100', 'vira ' + usa(x)] for p, x in ps], nota=t, leal=['s', 'Não afeta a legalidade'], de=None, para=None) for i, n, q, ps, t in PED])]
html = (A / 'encontros_pagina.html').read_text(encoding='utf-8').replace('/*DADOS*/', json.dumps(G, ensure_ascii=False, separators=(',', ':')))
(R / 'docs/roteiro/encontros.html').write_text(html, encoding='utf-8', newline='\n')
o = ['# Encontros otimizados e pedras em Goldenrod', '', '**Aprovado e programado em 27/12/2026** (ajuste 9580, opção `Early Johto Pokemon`); vistos no emulador a loja, o menu e a Pokédex com os lugares novos; falta ver uma captura de espécie nova. Os dados estão em',
     '[`encontros_remix.json`](../port/ajustes/encontros_remix.json); esta página sai de', '[`encontros_pagina.py`](../port/ajustes/encontros_pagina.py), e',
     '[`confere_encontros.py`](../port/ajustes/confere_encontros.py) confere que nenhuma espécie some.', '']
for g in G:
    o += ['## ' + g['nome'], '', g['texto'], '']
    for t in g['itens']:
        o += [f"### {t['nome']} ({t['quando'].lower()})", '', '| Onde ou o quê | Chance ou preço | Detalhe |', '|---|---|---|'] + [f'| {a} | {b} | {d} |' for a, b, d in t['linhas']] + ['', t['nota'] + (f" **{t['leal'][1]}.**" if t.get('leal') else ''), '']
(R / 'docs/ENCONTROS.md').write_text('\n'.join(o), encoding='utf-8', newline='\n')
for t in G[-1]['itens']: print(t['linhas'])
