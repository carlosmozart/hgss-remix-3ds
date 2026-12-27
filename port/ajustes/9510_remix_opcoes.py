#!/usr/bin/env python3
"""Remix 9510: mudancas embutidas do port viram opcoes, desligadas no inicio.
 - forget_hms: esquecer golpes de MO sem o Move Deleter (item.c);
 - friend_anytime: Budew, Riolu e Chingling evoluem por amizade a qualquer hora (pokemon.c);
 - walker_shiny: shiny no Pokewalker, gancho 0308 do port (pokemon.c).
Roda na decompilacao preparada ($C). Pode rodar de novo."""
import sys

DECL = 'extern int P3DS_CfgInt(const char *key, int def); // REMIX 9510\n'


def aplicar(caminho, trocas):
    s = open(caminho).read()
    if 'REMIX 9510' in s:
        return
    for velho, novo in trocas:
        if s.count(velho) != 1:
            sys.exit(f'9510: {caminho}: esperava uma vez, achei {s.count(velho)}: {velho[:80]!r}')
        s = s.replace(velho, novo)
    q = '#include "pspoke_qol.h"\n'
    if s.count(q) != 1:
        sys.exit(f'9510: {caminho}: include nao encontrado')
    open(caminho, 'w').write(s.replace(q, q + DECL))
    print('9510: alterado', caminho)


aplicar('src/item.c', [('    (void)i; (void)moveId;\n    return FALSE;\n',
                        '    if (P3DS_CfgInt("forget_hms", 0)) {\n        return FALSE;\n    }\n')])
aplicar('src/pokemon.c', [
    ('(species != SPECIES_EEVEE || IsNighttime() == 0)', '((species != SPECIES_EEVEE && P3DS_CfgInt("friend_anytime", 0)) || IsNighttime() == 0)'),
    ('(species != SPECIES_EEVEE || IsNighttime() == 1)', '((species != SPECIES_EEVEE && P3DS_CfgInt("friend_anytime", 0)) || IsNighttime() == 1)'),
    ('if (!gen_mode && species != 172) {', 'if (!gen_mode && species != 172 && P3DS_CfgInt("walker_shiny", 0)) {'),
])
