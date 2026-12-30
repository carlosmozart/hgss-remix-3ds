#!/usr/bin/env python3
"""Gera docs/CHEFES.md com a comparacao entre as equipes originais e a proposta (chefes_remix.json)."""
import json, re, sys
from pathlib import Path
A = Path(__file__).resolve().parent; R = A.parents[1]
mov = {m[1]: int(m[2]) for m in re.finditer(r'#define\s+MOVE_(\w+)\s+(\d+)\b', (R / 'include/constants/moves.h').read_text(encoding='utf-8'))}
pt, i = {}, None
for l in (R / 'tools/locales/pt_br/msg/0750.txt').read_text(encoding='utf-8').splitlines():
    m = re.match(r'\[(\d+)\]', l)
    if m: i = int(m[1])
    elif i is not None and l.strip() and not l.startswith('#'): pt.setdefault(i, l.strip())
g = lambda x: pt.get(mov[x], x.replace('_', ' ').title())
n = lambda x: {'MR_MIME': 'Mr. Mime'}.get(x, x.title())
IT = {m[1]: int(m[2]) for m in re.finditer(r'#define\s+ITEM_(\w+)\s+(\d+)\b', (R / 'include/constants/items.h').read_text(encoding='utf-8'))}
itpt, i = {}, None
for l in (R / 'tools/locales/pt_br/msg/0222.txt').read_text(encoding='utf-8').splitlines():
    m = re.match(r'\[(\d+)\]', l)
    if m: i = int(m[1])
    elif i is not None and l.strip() and not l.startswith('#'): itpt.setdefault(i, l.strip())
NAT, i = {}, None  # Natures em portugues, na ordem do jogo
for l in (R / 'tools/locales/pt_br/msg/0034.txt').read_text(encoding='utf-8').splitlines():
    m = re.match(r'\[(\d+)\]', l)
    if m: i = int(m[1])
    elif i is not None and l.strip() and not l.startswith('#'): NAT.setdefault(i, l.strip())
NN = {m[1]: int(m[2]) for m in re.finditer(r'#define\s+NATURE_(\w+)\s+(\d+)\b', (R / 'include/constants/pokemon.h').read_text(encoding='utf-8'))}
REVANCHE = json.loads(re.search(r'^REVANCHE = (.*)$', (A / '9570_remix_chefes.py').read_text(encoding='utf-8'), re.M)[1])
TREINO = json.loads((A / 'treino_remix.json').read_text(encoding='utf-8'))
def tre(id_, pos):
    n, *ev = TREINO[str(id_)][pos]
    return NAT[NN[n]] + ' | ' + ' / '.join(f'{v} {a}' for a, v in zip(('PS', 'Atq', 'Def', 'Vel', 'AtE', 'DfE'), ev) if v)
BLOCOS = [('Johto: Ginásios', 'falkner bugsy whitney morty chuck jasmine pryce clair'), ('Liga Pokémon', 'will koga bruno karen lance'), ('Kanto: Ginásios', 'surge sabrina misty erika janine brock blaine blue')]
sys.path.insert(0, str(A)); import nivel_jogador as nj
NOTA = {
 'falkner': 'Noctowl no 15 é o mais forte da equipe; Hipnose dele e do Hoothoot atrasa quem chega com Quilava.',
 'bugsy': 'Pó do Sono e Butterfree e Beedrill evoluídos preparam a entrada de Pinsir e Scyther, os dois no 19.',
 'whitney': 'Sono, paralisia e golpes de Terra e Noturno antes da Miltank.',
 'morty': 'Quatro fantasmas que dormem, queimam e batem; Gengar cobre Noturno só com Relâmpago.',
 'chuck': 'Cinco Pokémon. O Hitmonchan é a surpresa: soco de gelo e de trovão contra Voadores.',
 'jasmine': 'Armadilhas de entrada, Explosão e um Steelix com Terremoto contra Fogo.',
 'pryce': 'Jynx faz dormir com Beijo Adorável; Cloyster e Sneasel atacam; Piloswine responde a Fogo, Pedra e Aço.',
 'clair': 'Chuva para acelerar a Kingdra, e Raio Congelante contra outros dragões.',
 'will': 'Seis Psíquicos com respostas para Noturno, Fantasma e Inseto.',
 'koga': 'Espinhos Tóxicos, Pedra Oculta e Explosão desgastam a equipe toda.',
 'bruno': 'Machamp com No Guard: Soco Dinâmico não erra e confunde.',
 'karen': 'Umbreon resiste e envenena; Houndoom com Trama Maldosa fecha.',
 'lance': 'Um campeão de verdade: seis espécies, cada uma com quatro golpes que cobrem as fraquezas das outras. Aerodactyl arma Pedra Oculta, a areia do Tyranitar desgasta, e as frutas de Dragonite, Gyarados, Charizard e Tyranitar seguram o primeiro golpe supereficaz.',
 'surge': 'Ampharos é o sexto, resistente e com Paralisia. Raichu é o mais forte, com Trama Maldosa.',
 'sabrina': 'Slowbro e Slowking seguram os golpes; Alakazam só ataca, com quatro tipos de golpe.',
 'misty': 'Gyarados com Dança do Dragão: não teme Planta e a fruta segura um golpe Elétrico. Starmie fecha com cobertura completa.',
 'erika': 'Quatro fontes de sono; Venusaur e Victreebel atacam.',
 'janine': 'Seis Pokémon. Muk aguenta e cresce com Maldição. Deixa de ser a mais fraca de Kanto.',
 'brock': 'Tyranitar traz a areia, que aumenta a Defesa Especial de todos os tipo Pedra. Onix vira Steelix.',
 'blaine': 'Charizard é o sexto: não teme Terra, e a fruta segura um golpe de Pedra.',
 'blue': 'Seis Pokémon de tipos variados, todos no ataque. É o mais forte de Kanto, antes de Red.'}
nivel, total = {}, 0
orig = json.loads((R / 'files/poketool/trainer/trainers.json').read_text(encoding='utf-8'))['trainers']
eq = json.loads((A / 'chefes_remix.json').read_text(encoding='utf-8'))
for k, v in eq.items():
    if k[0] != '_': nj.T[v['id']] = {**nj.T[v['id']], 'party': [{'species': 'SPECIES_' + m[0], 'level': m[1]} for m in v['equipe']]}
faixa = lambda: f'{nj.nivel(total, 6)} a {nj.nivel(total, 4)}'
for k, a, b in nj.CAMINHO:
    total += nj.soma(a, b)
    if k != 'will': nivel[k] = faixa()
for k in nj.LIGA: nivel[k] = faixa(); total += nj.exp(eq[k]['id'])
for k, a, b in nj.KANTO: total += nj.soma(a, b); nivel[k] = faixa()
out = """# Equipes dos líderes e da Elite Four

**Aprovadas pelo autor em 27/12/2026**, com as mudanças que ele pediu. No jogo, é a opção
`Harder bosses` da aba BATTLE (`boss_teams`), feita pelo ajuste
[`9570_remix_chefes.py`](../port/ajustes/9570_remix_chefes.py). Os dados estão em
[`chefes_remix.json`](../port/ajustes/chefes_remix.json), e esta página é gerada por
[`chefes_doc.py`](../port/ajustes/chefes_doc.py).

## Regras

- É uma **opção, desligada no início**: quem quer o jogo original não percebe nada.
- O Pokémon mais forte fica acima do nível estimado do jogador. Os golpes e itens são
  competitivos, dentro do que cada espécie aprende até aquele nível
  ([`confere_chefes.py`](../port/ajustes/confere_chefes.py)). As exceções são o Pidgeotto e o Noctowl do
  Falkner, abaixo do nível de evolução; no original, o Pidgeotto já era assim.
- Elite Four, Lance e os oito líderes de Kanto têm seis Pokémon. Só espécies de Kanto e Johto e as evoluções delas.
- **Evolução** (regras do autor, 29/12/2026): quem chega ao nível de evoluir, evolui; do nível 36 em diante, também por
  pedra, troca ou felicidade. A exceção é o Pikachu do Red.
- **Treino completo em todos** (pedido do autor em 28/12/2026): IVs 31, 508 a 510 EVs e a Nature certa para os golpes,
  do Falkner ao Red. Quem escolhe é [`treino_chefes.py`](../port/ajustes/treino_chefes.py), com as exceções escritas nele;
  o resultado está em [`treino_remix.json`](../port/ajustes/treino_remix.json). A única exceção nos IVs é o Pelipper da
  revanche do Falkner, com 30 em Ataque Especial, para o Poder Oculto ser Elétrico.
- Poções como no original. O Chuck recebe a mesma IA dos outros.
- Lance fica de 12 a 17 níveis acima da equipe: vai pedir preparo, tipos certos e itens.
- **Revanches:** as dos líderes ficariam mais fracas que estas, então sobem de 10 a 16 níveis com a
  opção ligada: chegam a 72 a 75, e o Blue, a 82. As últimas revanches por telefone vão a 66 a 72
  ([TELEFONE.md](TELEFONE.md)). A segunda rodada da Elite Four e do Lance tem equipes novas.
- **Rival e Red** entram na mesma opção (28/12/2026). A primeira luta com Silver, no nível 5, e a parceria com ele na Toca
  dos Dragões ficam como no original. Os dados estão em [`rival_remix.json`](../port/ajustes/rival_remix.json).
- **Equipe Rocket e Giovanni** também (29/12/2026). A Ariana de Mahogany tem só três Pokémon porque a luta é em dupla, ao lado
  do Lance.
- **Ginásios e rotas** (29/12/2026): 287 treinadores, de Olivine ao último ginásio de Kanto, sem item nem treino. Os dados estão em
  [`treinadores_remix.json`](../port/ajustes/treinadores_remix.json), gerado por [`rotas_remix.py`](../port/ajustes/rotas_remix.py).
  Regras do autor: quem chega ao nível de evoluir, evolui; do nível 36 em diante, também por pedra, troca ou felicidade.
- **Legalidade:** nenhum efeito; não dá para capturar Pokémon de treinadores.

## Como o nível do jogador foi estimado

[`nivel_jogador.py`](../port/ajustes/nivel_jogador.py) soma a experiência de todos os treinadores do
caminho, com a fórmula do jogo, e acrescenta 25% de batalhas selvagens (uma suposição). A
faixa vai de uma equipe de seis, treinada por igual, a uma de quatro. Quem usa só um ou dois
Pokémon fica bem acima; quem pula treinadores, abaixo. Em Kanto a ordem é livre, e a conta
usa a da lista.

""".splitlines() + ['']
for tit, nomes in BLOCOS:
    out += [f'## {tit}', '']
    for k in nomes.split():
        t = eq[k]; o = orig[t['id']]
        nome = o['name'].split('}')[-1]
        out += [f'### {nome}: {t.get("decisao", "a decidir")}', '', NOTA[k], '', f'**Jogador:** nível {nivel[k]}.', '', '**Original:** ' + ', '.join(f"{n(m['species'][8:])} {m['level']}" for m in o['party']) + '.', '', '| Equipe | Nível | Item | Golpes | Nature | EVs |', '|---|---|---|---|---|---|']
        out += [f"| {n(s)} | {lv} | {itpt.get(IT[it], it) if it else "—"} | {', '.join(map(g, gs))} | {tre(t['id'], i)} |" for i, (s, lv, it, gs, *_) in enumerate(t['equipe'])] + ['']
LUTA = dict(azalea='Azalea', ecruteak='Ecruteak', goldenrod='Goldenrod', vitoria='Estrada da Vitória', mtmoon='Mt. Moon', indigo='Planalto Índigo', red='Red')
out += ['## Rival e Red', '', 'O último Pokémon do Silver depende do seu inicial; as três opções estão no fim de cada tabela.', '']
for k, t in json.loads((A / 'rival_remix.json').read_text(encoding='utf-8')).items():
    if k[0] == '_': continue
    o = orig[t['ids'][0]]['party']
    out += [f"### {LUTA[k]}: {t['decisao']}", '', t['nota'], '', f"**Jogador:** nível {t['jog'][0]} a {t['jog'][1]}.", '', '**Original:** ' + ', '.join(f"{n(m['species'][8:])} {m['level']}" for m in o) + '.', '', '| Equipe | Nível | Item | Golpes | Nature | EVs |', '|---|---|---|---|---|---|']
    out += [f"| {n(s)}{' (um dos três)' if x else ''} | {lv} | {itpt.get(IT[it], it) if it else "—"} | {', '.join(map(g, gs))} | {tre(t['ids'][i if x else 0], len(t['comum']) if x else i)} |" for x, L in ((0, t['comum']), (1, t['inicial'])) for i, (s, lv, it, gs, *_) in enumerate(L)] + ['']
out += ['## Equipe Rocket e Giovanni', '', 'Na ordem do jogo. Os recrutas estão mais abaixo. Os dados estão em [`rocket_remix.json`](../port/ajustes/rocket_remix.json).', '']
for k, t in json.loads((A / 'rocket_remix.json').read_text(encoding='utf-8')).items():
    if k[0] == '_': continue
    out += [f"### {t['nome']}: {t['decisao']}", '', f"{t['onde']}. {t['nota']}", '', f"**Jogador:** nível {t['jog'][0]} a {t['jog'][1]}.", '', '**Original:** ' + ', '.join(f"{n(m['species'][8:])} {m['level']}" for m in orig[t['id']]['party']) + '.', '', '| Equipe | Nível | Item | Golpes | Nature | EVs |', '|---|---|---|---|---|---|']
    out += [f"| {n(s)} | {lv} | {itpt.get(IT[it], it) if it else "—"} | {', '.join(map(g, gs))} | {tre(t['id'], i)} |" for i, (s, lv, it, gs, *_) in enumerate(t['equipe'])] + ['']
out += ['## Eusine, Kimono Girls e segunda Elite Four', '', 'Regra para todo time refeito: se o nível novo alcança o da evolução por nível, o Pokémon entra evoluído ([`confere_evolucao.py`](../port/ajustes/confere_evolucao.py)). Os dados estão em [`restantes_remix.json`](../port/ajustes/restantes_remix.json).', '']
for k, t in json.loads((A / 'restantes_remix.json').read_text(encoding='utf-8')).items():
    if k[0] == '_' or 'equipe' not in t: continue
    out += [f"### {t['nome']}: {t['decisao']}", '', f"{t['onde']}. {t['nota']}", '', f"**Jogador:** nível {t['jog'][0]} a {t['jog'][1]}.", '', '**Original:** ' + ', '.join(f"{n(m['species'][8:])} {m['level']}" for m in orig[t['id']]['party']) + '.', '', '| Equipe | Nível | Item | Golpes | Nature | EVs |', '|---|---|---|---|---|---|']
    out += [f"| {n(s)} | {lv} | {itpt.get(IT[it], it) if it else "—"} | {', '.join(map(g, gs))} | {tre(t['id'], i)} |" for i, (s, lv, it, gs, *_) in enumerate(t['equipe'])] + ['']
out += ['## Recrutas e cientistas da Rocket', '', 'Sem item e sem treino especial; os golpes são os últimos que a espécie aprende até o nível.', '', '| Lugar | Treinador | Original | Remix |', '|---|---|---|---|']
for k, t in json.loads((A / 'restantes_remix.json').read_text(encoding='utf-8')).items():
    for id_, quem, time in t.get('recrutas', []) if k[0] != '_' else []:
        out.append(f"| {t['nome']} | {quem} | {', '.join(n(m['species'][8:]) + ' ' + str(m['level']) for m in orig[id_]['party'])} | {', '.join(f'{n(s)} {lv}' for s, lv in time)} |")
out.append('')
out += ['## Só com o treino novo', '', 'Estes ficam com os Pokémon, golpes e itens do original, mas também recebem IVs 31, EVs e Nature: as revanches dos', 'líderes e a dupla Lance e Clair. Na revanche da Clair, o Dragonair chega ao 66 e entra como Dragonite; na do Brock, o Onix entra como Steelix.', '', '| Treinador | Pokémon | Nível | Nature | EVs |', '|---|---|---|---|---|']
import treino_chefes as tc
for id_ in tc.ROM:
    for i, m in enumerate(orig[id_]['party']):
        out.append(f"| {orig[id_]['name'].split('}')[-1] if not i else ''} | {'Dragonite' if id_ == 719 and m['species'] == 'SPECIES_DRAGONAIR' else 'Steelix' if id_ == 720 and m['species'] == 'SPECIES_ONIX' else n(m['species'][8:])} | {m['level'] + (REVANCHE[id_ - 712] if 712 <= id_ <= 727 else 0)} | {tre(id_, i)} |")
out.append('')
(R / 'docs/CHEFES.md').write_text('\n'.join(out), encoding='utf-8', newline='\n')
