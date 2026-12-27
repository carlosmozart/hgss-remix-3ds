#!/usr/bin/env python3
"""Confere encontros_remix.json com as tabelas da SoulSilver: mostra chance e nivel de antes e depois, e para com erro se
a especie trocada sumir daquele mapa. Com o caminho de encounter_ss.pkl do PKHeX, confere tambem as que devem ser legais."""
import json, struct, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]
E = {e['map']: e for e in json.loads((R / 'files/fielddata/encountdata/gs_enc_data.json').read_text(encoding='utf-8'))['encounters']}
CHANCE = {'g': [20, 20, 10, 10, 10, 10, 5, 5, 4, 4, 1, 1], 's': [60, 30, 5, 4, 1]}
HORA = {'m': 'morn', 'd': 'day', 'n': 'nite'}
sv = lambda x: x['SOULSILVER'] if isinstance(x, dict) and 'SOULSILVER' in x else x


def tabela(mapa, tipo, h):  # [(especie, nivel minimo, maximo)]
    r = []
    for m in E[mapa]['land' if tipo == 'g' else 'surf']['mons']:
        s = sv(m['species']); s = sv(s[HORA[h]]) if isinstance(s, dict) else s
        n = sv(m['level']); n = (sv(n['min']), sv(n['max'])) if isinstance(n, dict) else (n, n)
        r.append((s[8:], *n))
    return r


def chance(t, tipo, esp): return sum(c for c, x in zip(CHANCE[tipo], t) if x[0] == esp)


def analisa(erros=None):
    enc = {k: v for k, v in json.loads(Path(__file__).with_name('encontros_remix.json').read_text(encoding='utf-8')).items() if k[0] != '_'}
    novas = {(m, tp, h): tabela(m, tp, h) for v in enc.values() for m, tp, hs, _ in v['trocas'] for h in hs}
    usadas, res = set(), {}
    for k, v in enc.items():
        for m, tp, hs, pos in v['trocas']:
            for h in hs:
                for p in pos:
                    if (m, tp, h, p) in usadas: erros.append(f'{k}: posicao {p} de {m} usada duas vezes')
                    usadas.add((m, tp, h, p)); t = novas[m, tp, h]; t[p] = (k.upper(), *t[p][1:])
    for k, v in enc.items():
        for m, tp, hs, pos in v['trocas']:
            for h in hs:
                a, n = tabela(m, tp, h), novas[m, tp, h]
                sai = {a[p][0]: (chance(a, tp, a[p][0]), chance(n, tp, a[p][0])) for p in pos}
                if erros is not None: erros += [f'{k}: {s} some de {m} ({h})' for s, (_, d) in sai.items() if not d]
                nv = [x for x in n if x[0] == k.upper()]
                res.setdefault(k, []).append(dict(mapa=m, tipo=tp, hora=h, antes=chance(a, tp, k.upper()), depois=chance(n, tp, k.upper()),
                                                  nv=(min(x[1] for x in nv), max(x[2] for x in nv)), sai=sai))
    return enc, res


if __name__ == '__main__':
    erros = []; enc, res = analisa(erros)
    for k, l in res.items():
        for x in l: print(k, x['mapa'], x['hora'], f"{x['antes']}% -> {x['depois']}%, nivel {x['nv']}, sai {x['sai']}")
    if len(sys.argv) > 1:
        b = Path(sys.argv[1]).read_bytes(); n = struct.unpack_from('<H', b, 2)[0]; off = struct.unpack_from(f'<{n + 1}I', b, 4); vale = set()
        for i in range(n):
            a = b[off[i]:off[i + 1]]
            vale |= {(a[0], struct.unpack_from('<H', a, q)[0], a[q + 3], lv) for q in range(6, len(a) - 9, 10) for lv in range(a[q + 4], a[q + 5] + 1)}
        esp = [x['species'] for x in json.loads((R / 'files/poketool/personal/personal.json').read_text(encoding='utf-8'))['baseStats']]
        for k, v in enc.items():
            if 'loc' in v:
                for m, tp, hs, pos in v['trocas']:
                    for p in pos:
                        ok = (v['loc'], esp.index(k.upper()), p, tabela(m, tp, hs[0])[p][1]) in vale
                        print(k, m, 'posicao', p, 'aceita pelo PKHeX' if ok else 'RECUSADA')
                        if not ok: erros.append(k + ' recusado pelo PKHeX')
    print('erros:', erros or 0); sys.exit(bool(erros))
