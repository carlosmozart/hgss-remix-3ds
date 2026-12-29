#!/usr/bin/env python3
"""Proposta para os treinadores de ginasio e de rota: gera treinadores_remix.json (no formato de 'recrutas').
Ginasios: escritos a mao em GIN. Rotas: a especie e a quantidade sao as da ROM; os niveis de cada trecho vao para a faixa
dada, do treinador mais fraco ao mais forte, e ninguem fica a mais de 4 niveis do mais forte da equipe nem perde nivel.
Regras do autor: quem chega ao nivel de evoluir, evolui; do 36 em diante, tambem por pedra, troca ou felicidade."""
import json, re
from pathlib import Path
import nivel_jogador as nj
A = Path(__file__).resolve().parent; R = A.parents[1]
evo = json.loads((R / 'files/poketool/personal/evo.json').read_text(encoding='utf-8'))['evoTable']
UNICA = {'WURMPLE': 'SILCOON', 'BURMY': 'MOTHIM'}  # evolucoes que dependem do acaso ou do sexo
sobe = {}
for x in evo:
    s = x['baseSpecies'][8:]
    for e in x['evos']:
        if e['method'].startswith('EVO_LEVEL') and e['param'] > 1 and e['target'][8:] == UNICA.get(s, e['target'][8:]): sobe.setdefault(s, (e['param'], e['target'][8:]))
# do 36 em diante, tambem por pedra, troca ou felicidade (regra do autor); com dois caminhos, vale o primeiro
PEDRA = {}
for x in evo:
    for e in x['evos']:
        if e['method'].startswith(('EVO_STONE', 'EVO_TRADE', 'EVO_FRIENDSHIP')): PEDRA.setdefault(x['baseSpecies'][8:], []).append(e['target'][8:])
def evolui(s, lv):
    while True:
        if s in sobe and lv >= sobe[s][0]: s = sobe[s][1]
        elif s in PEDRA and lv >= 36: s = PEDRA[s][0]
        else: return s
# trechos: chave, nome, onde, mapas, faixa do Pokemon mais forte de cada treinador, nota
ROTAS = [
 ('olivine', 'Rotas 38 e 39', 'Caminho de Olivine e o Farol', 'R38 R39 S:T26PC0101 D27R0102 D27R0104 D27R0105 D27R0106', 21, 25, ''),
 ('mar', 'Rotas 40 e 41', 'Mar até Cianwood', 'W40 W41', 24, 27, ''),
 ('g_chuck', 'Ginásio de Cianwood', 'Alunos do Chuck', 'T24GYM0101', 0, 0, ''),
 ('mortar', 'Rotas 42 e 47', 'Mt. Mortar e penhasco de Cianwood', 'R42 D38R0102 R47', 25, 28, ''),
 ('lago', 'Rota 43', 'Caminho do Lago da Fúria', 'R43 T29', 27, 30, ''),
 ('g_pryce', 'Ginásio de Mahogany', 'Alunos do Pryce', 'T28GYM0101 T28GYM0102', 0, 0, ''),
 ('r44', 'Rota 44', 'E os ladrões do subterrâneo de Goldenrod', 'D37R0104 R44', 32, 35, ''),
 ('g_clair', 'Ginásio de Blackthorn', 'Alunos da Clair', 'T30GYM0101', 0, 0, ''),
 ('r45', 'Rota 45', "E a Toca do Dragão", 'R45 D44R0102', 36, 40, ''),
 ('r26', 'Rotas 26 e 27', 'Caminho da Liga', 'R27 R26', 38, 42, ''),
 ('aqua', 'S.S. Aqua', 'Navio e Rota 6', 'P01R0303 P01R0304 P01R0305 P01R0306 P01R0307 S:P01R0303 R06', 42, 46, ''),
 ('g_surge', 'Ginásio de Vermilion', 'Alunos do Lt. Surge', 'T06GYM0101', 0, 0, ''),
 ('r8', 'Rota 8', 'Entre Saffron e Lavender', 'R08', 45, 48, ''),
 ('g_sabrina', 'Ginásio de Saffron', 'Alunos da Sabrina', 'T11GYM0101', 0, 0, ''),
 ('r9', 'Rotas 9, 10 e 25', 'Caminho de Cerulean', 'R09 R10R0101 R25 S:R25', 46, 50, ''),
 ('g_misty', 'Ginásio de Cerulean', 'Alunos da Misty', 'T04GYM0101', 0, 0, ''),
 ('g_erika', 'Ginásio de Celadon', 'Alunas da Erika', 'T07GYM0101', 0, 0, ''),
 ('r11', 'Rotas 11 a 15', 'Caminho de Fuchsia pelo leste', 'R11 R12 R13 R14 R15', 48, 52, ''),
 ('r17', 'Rotas 17 e 18', 'Ciclovia', 'R17 R18', 50, 53, ''),
 ('g_janine', 'Ginásio de Fuchsia', 'Alunos da Janine', 'S:T08GYM0101', 0, 0, ''),
 ('r3', 'Rotas 2, 3 e 4', 'E a Floresta de Viridian', 'R02 R02R0101 R03 R04 D46R0101', 52, 56, ''),
 ('g_brock', 'Ginásio de Pewter', 'Alunos do Brock', 'T03GYM0101', 0, 0, ''),
 ('w20', 'Rotas 1, 19, 20 e 21', 'E as Ilhas Seafoam', 'R01 W19 W20 W21 D11R0103', 53, 58, ''),
 ('g_blaine', 'Ginásio de Cinnabar', 'Alunos do Blaine', 'S:D11R0106', 0, 0, ''),
 ('g_blue', 'Ginásio de Viridian', 'Alunos do Blue', 'T02GYM0101', 0, 0, ''),
]
NOTA = {
 'r3': 'Quem tinha um Pokémon passa a ter dois, e quem chega ao nível de evoluir entra evoluído.',
 'g_chuck': 'O Machop vira Machoke, e quem tinha um Pokémon passa a ter dois. Os Mankey ficam no 27, um antes de evoluir.',
 'g_pryce': 'Os Swinub viram Piloswine, e quem tinha um Pokémon passa a ter dois. Os Seel ficam no 33, um antes de evoluir.',
 'g_clair': 'Todo Seadra vira Kingdra pela regra do nível 36, e quem tinha um Pokémon passa a ter dois.',
 'g_surge': 'Voltorb, Magnemite, Pikachu, Flaaffy e Electrike entram evoluídos.',
 'g_sabrina': 'Bronzor, Slowpoke e Exeggcute entram evoluídos. Slowking e Chimecho evitam repetição.',
 'g_misty': 'Quem tinha um Pokémon passa a ter dois.',
 'g_erika': 'Hoppip, Skiploom e Paras evoluiriam e deixariam as equipes repetidas, então entram outras Plantas.',
 'g_janine': 'Eram quase só Venenosos comuns; entram Toxicroak, Drapion e Seviper.',
 'g_brock': 'Cada um ganha mais um do tipo Pedra que o Brock não usa.',
 'g_blaine': 'Cada um ganha um segundo Pokémon de Fogo. O Numel vira Camerupt.',
 'g_blue': 'Equipes de tipos variados, como a do Blue. É o último ginásio.'}
GIN = {
 156: 'HITMONTOP 29, HITMONLEE 31', 157: 'MACHOKE 29, HITMONCHAN 31', 159: 'MANKEY 27, MANKEY 27, PRIMEAPE 31', 251: 'MACHOKE 29, MACHOKE 30',
 481: 'SNEASEL 34, DEWGONG 35', 482: 'SEEL 33, DEWGONG 35, SEEL 33', 484: 'SHELLDER 33, CLOYSTER 35, SEEL 33', 480: 'DELIBIRD 34, JYNX 36', 483: 'PILOSWINE 34, PILOSWINE 35',
 110: 'DRAGONAIR 38, SEADRA 39, DRAGONAIR 38', 111: 'GYARADOS 39, DRAGONAIR 41', 112: 'DRAGONAIR 38, SEADRA 40', 117: 'DRAGONAIR 38, DRAGONAIR 40', 119: 'DRAGONAIR 39, SEADRA 41',
 232: 'MAGNETON 48, ELECTRODE 49, JOLTEON 50', 337: 'MANECTRIC 48, AMPHAROS 49, RAICHU 50', 396: 'ELECTRODE 49, ELECTRODE 49, ELECTRODE 50',
 230: 'KADABRA 50, GIRAFARIG 51', 368: 'BRONZONG 50, HYPNO 51', 369: 'SLOWKING 50, SLOWBRO 52', 415: 'MR_MIME 49, CHIMECHO 49, EXEGGUTOR 51',
 297: 'SEADRA 51, GOLDUCK 53', 298: 'SEAKING 51, SEAKING 52', 676: 'KINGLER 51, SEADRA 52', 677: 'POLIWRATH 52, AZUMARILL 53', 678: 'DEWGONG 52, CLOYSTER 53',
 326: 'VICTREEBEL 53, VILEPLUME 53', 336: 'SUNFLORA 52, EXEGGUTOR 54', 346: 'ROSELIA 52, CARNIVINE 53, PARASECT 54', 356: 'CHERRIM 52, BELLOSSOM 53, JUMPLUFF 54',
 83: 'SWALOT 55, NIDOQUEEN 57', 84: 'TOXICROAK 55, NIDOKING 57', 136: 'ROSELIA 54, SEVIPER 55, VENUSAUR 57', 183: 'VILEPLUME 55, DRAPION 55, ARBOK 57',
 308: 'SUDOWOODO 56, RHYDON 58', 685: 'MAGCARGO 56, GOLEM 58',
 689: 'HOUNDOOM 58, TORKOAL 60', 690: 'NINETALES 58, CAMERUPT 60', 691: 'ARCANINE 58, MAGCARGO 60', 692: 'MAGCARGO 57, ARCANINE 60', 693: 'TORKOAL 58, MAGMAR 60', 694: 'CAMERUPT 58, NINETALES 60',
 681: 'MILTANK 61, STANTLER 61, TAUROS 62', 682: 'SPINDA 61, SUDOWOODO 61, URSARING 63', 683: 'SLOWKING 62, LICKILICKY 63', 684: 'PORYGON2 63, AZUMARILL 62'}
# nos ginasios, golpes escolhidos quando os do nivel nao tem ataque do tipo do Pokemon
GOLPES = {'ELECTRODE': ['THUNDERBOLT', 'SWIFT', 'LIGHT_SCREEN', 'EXPLOSION'], 'GOLDUCK': ['SURF', 'ZEN_HEADBUTT', 'ICE_BEAM', 'SCREECH'],
          'SUDOWOODO': ['ROCK_SLIDE', 'HAMMER_ARM', 'SUCKER_PUNCH', 'DOUBLE_EDGE'], 'MILTANK': ['BODY_SLAM', 'GYRO_BALL', 'MILK_DRINK', 'WAKE_UP_SLAP'],
          'DELIBIRD': ['ICE_BEAM', 'AERIAL_ACE', 'PRESENT', 'ICE_PUNCH'], 'PRIMEAPE': ['BRICK_BREAK', 'SEISMIC_TOSS', 'SCREECH', 'ASSURANCE'],
          'PELIPPER': ['SURF', 'ROOST', 'WATER_PULSE', 'AERIAL_ACE'], 'LUVDISC': ['SURF', 'CAPTIVATE', 'FLAIL', 'SAFEGUARD'],
          'STANTLER': ['TAKE_DOWN', 'ZEN_HEADBUTT', 'HYPNOSIS', 'CONFUSE_RAY']}
# rotas em que a evolucao deixaria a equipe repetida, ou que precisam de ajuste
TROCA = {
 316: 'HYPNO 49, EXEGGUTOR 49, EXEGGUTOR 49', 358: 'SANDSLASH 44, STEELIX 44, GOLEM 48', 371: 'TENTACRUEL 52, CLOYSTER 56',
 548: 'MACHAMP 53, POLIWRATH 55', 152: 'WIGGLYTUFF 52, AMPHAROS 54', 696: 'VENOMOTH 54, ARIADOS 56',
 405: 'GIRAFARIG 32, KADABRA 34',
 398: 'SKIPLOOM 22, SUNFLORA 22', 217: 'PIDGEOTTO 22, FEAROW 24, FEAROW 22', 122: 'GOLDEEN 25, GYARADOS 27, POLIWHIRL 25', 403: 'SANDSLASH 25, RATICATE 25, GOLBAT 27',
 144: 'STEELIX 36, SANDSLASH 36, GOLEM 36', 146: 'SANDSLASH 37, DUGTRIO 37', 501: 'SEADRA 37, DRAGONAIR 37, SEADRA 39', 115: 'VILEPLUME 38, MEGANIUM 38, VENUSAUR 38',
 133: 'KANGASKHAN 44, RHYDON 44', 128: 'TENTACRUEL 39, OCTILLERY 43, QWILFISH 39, CLOYSTER 43', 238: 'HARIYAMA 43, MACHOKE 45, GOLDUCK 41', 364: 'WEEZING 47, MUK 47',
 355: 'PARASECT 43, VENOMOTH 43, PARASECT 47', 320: 'QWILFISH 46, OCTILLERY 50', 556: 'FEAROW 50, PIDGEOT 47', 135: 'VILEPLUME 47, TANGELA 48, VICTREEBEL 50',
 315: 'ARBOK 47, MAGMAR 49, WEEZING 51', 312: 'MUK 50, CHARIZARD 50, WEEZING 51', 301: 'DODRIO 48, FEAROW 46, DODRIO 50', 299: 'NOCTOWL 50, PIDGEOT 54',
 698: 'ARIADOS 50, PINSIR 50, BEEDRILL 54', 370: 'SEADRA 50, QWILFISH 52, TENTACRUEL 54, SEAKING 52', 296: 'LAPRAS 51, DEWGONG 55', 597: 'DODRIO 52, FEAROW 52, PIDGEOT 52, DODRIO 53'}
# piadas do original, que ficam como estao: Raymond (4 Magikarp), Kyler (3 Magikarp), Alex (Magikarp 65) e Stacey (3 Metapod)
PIADA = {127, 558, 492, 697}
FORA = {601} | PIADA
lista = lambda x: [[evolui(a, int(b)), int(b)] for a, b in (y.split() for y in x.split(', '))]
def feitos(x, r):
    if isinstance(x, dict):
        if isinstance(x.get('id'), int): r.add(x['id'])
        for v in x.values(): feitos(v, r)
    elif isinstance(x, list):
        if len(x) == 3 and isinstance(x[0], int) and isinstance(x[2], list): r.add(x[0])
        for v in x: feitos(v, r)
    return r
for f in ('chefes', 'rival', 'rocket', 'restantes'): FORA = feitos(json.loads((A / f'{f}_remix.json').read_text(encoding='utf-8')), FORA)
def rota(ids, lo, hi):
    topo = {i: max(m['level'] for m in nj.T[i]['party']) for i in ids}; ordem = sorted(set(topo.values())); r = {}
    for i in ids:
        p = nj.T[i]['party']; novo = max(topo[i], round(lo + (hi - lo) * ordem.index(topo[i]) / max(1, len(ordem) - 1)))
        r[i] = []
        for m in p:
            lv = max(m['level'], novo - min(4, topo[i] - m['level']))
            r[i].append([evolui(m['species'][8:], lv), lv])
    return r
ANTES = {b: a for a, bs in PEDRA.items() for b in bs}
def golpes(s, lv):
    """Golpes do nivel. Quem evolui por pedra quase nao aprende mais nada: usa os da forma anterior, se forem mais fortes."""
    import struct, confere_chefes as c, treino_chefes as tc
    def forca(g):
        d = [tc.golpe[tc.mov[m]] for m in g]
        return any('TYPE_' + tc.TIPOS[x[4]] in c.base[s]['types'] for x in d if x[2] != 2 and x[3] > 1), sum(x[3] * (1.5 if 'TYPE_' + tc.TIPOS[x[4]] in c.base[s]['types'] else 1) for x in d if x[2] != 2 and x[3] > 1)
    op = [tc.do_nivel(s, lv)] + ([tc.do_nivel(ANTES[s], lv)] if s in ANTES else [])
    return max(op, key=forca)
def monta():
    out = {}
    for k, nome, onde, mapas, lo, hi, _ in ROTAS:
        ids = []
        for m in mapas.split():
            ids += [i for i in sorted(nj.mapa[m]) if i not in FORA and i not in ids and not nj.T[i]['class'].endswith('RIVAL')]
        eq = {i: lista(GIN[i]) for i in ids} if k[0] == 'g' else rota(ids, lo, hi)
        eq = {i: lista(TROCA[i]) if i in TROCA else t for i, t in eq.items()}
        eq = {i: [[a, l, GOLPES[a] if a in GOLPES and (k[0] == 'g' or a in ('DELIBIRD', 'PELIPPER', 'LUVDISC')) else golpes(a, l)] for a, l in t] for i, t in eq.items()}
        out[k] = dict(nome=nome, onde=onde, nota=NOTA.get(k, ''), recrutas=[[i, '', t] for i, t in eq.items()])
    return out
def confere(out):
    """Sem perder nivel, sem Pokemon por evoluir nem jovem demais, e com golpe de ataque."""
    import struct, confere_chefes as c, treino_chefes as tc
    erros = 0; tab = tc.golpe
    for k, t in out.items():
        for i, _, x in t['recrutas']:
            rom = {m['species'][8:]: m['level'] for m in nj.T[i]['party']}
            if max(m[1] for m in x) < max(rom.values()) or len(x) < len(nj.T[i]['party']) or len(x) > 6: print(i, 'nivel ou quantidade'); erros += 1
            for s, lv, *gs in x:
                a = c.ant.get(s)
                if evolui(s, lv) != s: print(k, i, s, lv, 'por evoluir'); erros += 1
                if a and a[1].startswith('EVO_LEVEL') and a[2] > 1 and lv < a[2] and s not in rom: print(k, i, s, lv, 'jovem demais'); erros += 1
                g = gs[0] if gs else tc.do_nivel(s, lv); at = [m for m in g if tab[tc.mov[m]][3]]
                for m in gs[0] if gs else ():
                    if not c.como(s, m, lv) and not (s in ANTES and c.como(ANTES[s], m, lv)): print(k, i, s, lv, 'nao aprende', m); erros += 1
                if not at and s != 'DITTO': print(k, i, s, lv, 'sem ataque', g); erros += 1
                elif k[0] == 'g' and not any(m for m in at if 'TYPE_' + tc.TIPOS[tab[tc.mov[m]][4]] in c.base[s]['types']): print('  aviso', k, i, s, lv, 'sem golpe do proprio tipo', g)
    return erros
def jogador(out):
    """Nivel do jogador (equipe de 6 e de 4) ao chegar a cada trecho, com a EXP das equipes novas e dos chefes do remix."""
    for f in ('chefes', 'rocket', 'restantes', 'rival'):
        def troca(x):
            if isinstance(x, dict):
                if 'id' in x and 'equipe' in x: nj.T[x['id']]['party'] = [{'species': 'SPECIES_' + m[0], 'level': m[1]} for m in x['equipe']]
                for v in x.values(): troca(v)
            elif isinstance(x, list):
                if len(x) == 3 and isinstance(x[0], int) and isinstance(x[2], list): nj.T[x[0]]['party'] = [{'species': 'SPECIES_' + a, 'level': b} for a, b, *_ in x[2]]
                else: [troca(v) for v in x]
        troca(json.loads((A / f'{f}_remix.json').read_text(encoding='utf-8')))
    res = []
    for novo in (False, True):
        if novo:
            for t in out.values():
                for i, _, x in t['recrutas']: nj.T[i]['party'] = [{'species': 'SPECIES_' + a, 'level': b} for a, b, *_ in x]
        total, r, ch = 0, {}, {}; dono = {m: k for k, _, _, ms, *_ in ROTAS for m in ms.split()}
        for grupo in (nj.CAMINHO, None, nj.KANTO):
            if grupo is None: total += sum(nj.exp(nj.ID_LIGA[k]) for k in nj.LIGA); continue
            for chefe, a, b in grupo:
                for m in a.split():
                    if m in dono: r.setdefault(dono[m], [nj.nivel(total, 6), nj.nivel(total, 4)])
                    total += nj.soma(m, '')
                total += nj.soma('', b); ch[chefe] = [nj.nivel(total, 6), nj.nivel(total, 4)]
        res.append((r, ch))
    return res
if __name__ == '__main__':
    out = monta(); vistos = [i for t in out.values() for i, *_ in t['recrutas']]
    assert len(vistos) == len(set(vistos)) and set(GIN) | set(TROCA) <= set(vistos)
    erros = confere(out); nj.ID_LIGA = {k: v['id'] for k, v in json.loads((A / 'chefes_remix.json').read_text(encoding='utf-8')).items() if k[0] != '_'}
    (r0, c0), (r1, c1) = jogador(out)
    for k, t in out.items(): t['jog'] = r1[k]; print(k, len(t['recrutas']), 'jogador', r0[k], '->', r1[k], 'faixa', min(m[1] for *_, x in t['recrutas'] for m in x), max(m[1] for *_, x in t['recrutas'] for m in x))
    print('chefes', {k: (c0[k], c1[k]) for k in c1})
    (A / 'treinadores_remix.json').write_text(json.dumps({'_leia': 'Aprovadas em 29/12/2026. Gerado por rotas_remix.py.', **out}, ensure_ascii=False, indent=1), encoding='utf-8', newline='\n')
    print(len(vistos), 'treinadores; erros:', erros)
