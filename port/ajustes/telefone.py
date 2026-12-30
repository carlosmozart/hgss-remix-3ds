#!/usr/bin/env python3
"""Ultima revanche por telefone de cada treinador (boss_teams; docs/CHEFES.md): niveis 66 a 72. Escreve telefone_remix.json e a
lista em docs/TELEFONE.md. Kyler fica de fora: os 6 Magikarp sao piada. Rodar: python port/ajustes/telefone.py"""
import json
import re
import sys
from pathlib import Path

import confere_chefes as c
import rotas_remix as rr
import treino_chefes as tc

A = Path(__file__).resolve().parent
IDS = [int(x) for x in '''602 603 518 507 509 512 510 503 604 605 606 522 523 607 608 609 527 530 505 610 520 517 611 612 515 525 513 528
615 618 621 624 627 630 633 636 639 642 645 648 651 654 657 660 663 674'''.split()]
# a evolucao deixaria dois iguais (docs/CHEFES.md): lugar na equipe -> outro Pokemon
TROCA = {605: {0: 'HARIYAMA'}, 523: {0: 'SUDOWOODO'}, 527: {0: 'MR_MIME', 1: 'WOBBUFFET'}, 530: {1: 'LICKILICKY'},
         610: {0: 'CLEFABLE', 1: 'SNORLAX'}, 520: {0: 'BELLOSSOM'}, 525: {0: 'STEELIX'}, 621: {0: 'ARCANINE', 1: 'RAPIDASH'}, 657: {1: 'SUDOWOODO'}}
ALVO = {53: 66, 55: 67, 57: 68, 58: 69, 60: 70, 61: 71, 63: 72}
if __name__ == '__main__':
    r, linhas, repetidos = {}, [], []
    outros = {v['id'] for v in json.loads((A / 'recrutas_remix.json').read_text(encoding='utf-8')).values()}
    outros |= {int(k) for k in json.loads((A / 'treino_remix.json').read_text(encoding='utf-8'))}
    assert not outros & set(IDS), outros & set(IDS)
    for i in IDS:
        t = tc.TR[i]; mons = t['party']
        topo = max(m['level'] for m in mons)
        alvo = next(v for k, v in ALVO.items() if topo <= k)
        eq = []
        for n, m in enumerate(mons):
            lv = alvo - min(4, topo - m['level'])
            s = TROCA.get(i, {}).get(n) or rr.evolui(m['species'][8:], lv)
            g = rr.GOLPES.get(s) or rr.golpes(s, lv)
            eq.append([s, lv, '', list(g)])
            for x in g:
                if not c.como(s, x, lv) and not (s in rr.ANTES and c.como(rr.ANTES[s], x, lv)): sys.exit(f'{i}: {s} nao aprende {x}')
        nomes = [e[0] for e in eq]
        antes = [m['species'] for m in mons]
        if len(set(nomes)) < len(nomes): repetidos.append((i, t['name'][8:], antes, nomes))
        r[f'tel{i}'] = {'id': i, 'iv': max(m['difficulty'] for m in mons), 'equipe': eq}
        f = lambda s: re.sub(r'_', ' ', s).title()
        linhas.append(f'| {t["name"][8:]} | {", ".join(f(m["species"][8:]) + " " + str(m["level"]) for m in mons)} | {", ".join(f(e[0]) + " " + str(e[1]) for e in eq)} |')
    (A / 'telefone_remix.json').write_text('{\n' + ',\n'.join(f'"{k}": {json.dumps(v)}' for k, v in r.items()) + '\n}\n', encoding='utf-8', newline='\n')
    (A.parents[1] / 'docs/TELEFONE.md').write_text(f'''# Revanches por telefone mais fortes

Gerado por `port/ajustes/telefone.py`; não editar à mão. Vale com a opção **Chefes mais fortes** ligada.

São {len(r)} treinadores, e só a última revanche de cada um muda. O mais forte da equipe vai a 66 a 72, e os outros ficam
até quatro níveis abaixo. Quem chega ao nível da evolução entra evoluído. O Kyler fica como está: os seis Magikarp são
piada do original. Os golpes são os que cada Pokémon aprende até aquele nível.

**PKHeX:** sem efeito. As equipes dos treinadores não entram no save.

| Treinador | Antes | Agora |
|---|---|---|
''' + '\n'.join(linhas) + '\n', encoding='utf-8', newline='\n')
    print(len(r), 'equipes'); [print('REPETIDO', x) for x in repetidos]
