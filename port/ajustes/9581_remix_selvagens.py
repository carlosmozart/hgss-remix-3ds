#!/usr/bin/env python3
"""Remix 9581: selvagens do nivel 60 ao 70 no Monte Prata e na Caverna Cerulean (opcao strong_wild, desligada).
ATENCAO: quem for capturado com a opcao ligada fica ILEGAL no PKHeX, porque esse nivel nao existe nesses lugares.
So os niveis mudam: +20, nunca abaixo de 60 nem acima de 70. As especies ficam. Entra depois do 9580, que le a mesma tabela.
Roda na decompilacao preparada ($C). Pode rodar de novo."""
import sys
from pathlib import Path

p = Path('src/map_events.c')
s = p.read_text()
if 'REMIX 9581' not in s:
    for velho, novo in (
        ('void WildEncounters_ReadFromNarc(EncounterData *encData, u32 mapno) {\n', '''// REMIX 9581
static u8 RemixNivelForte(int nivel) {
    return nivel == 0 ? 0 : nivel < 40 ? 60 : nivel > 50 ? 70 : nivel + 20;
}

static void RemixVagasFortes(EncounterDataSlot *vaga, int n) {
    for (; n > 0; n--, vaga++) {
        vaga->level_min = RemixNivelForte(vaga->level_min);
        vaga->level_max = RemixNivelForte(vaga->level_max);
    }
}

static void RemixSelvagensFortes(EncounterData *encData, int bank) {
    static const u8 lugares[] = {
        ENCDATA_T31, ENCDATA_D41R0101, ENCDATA_D41R0102, ENCDATA_D41R0103, ENCDATA_D41R0104, ENCDATA_D41R0105, ENCDATA_D41R0106, ENCDATA_D41R0107,
        ENCDATA_D03R0101, ENCDATA_D03R0102, ENCDATA_D03R0103,
    };
    int i;
    for (i = 0; i < (int)NELEMS(lugares) && lugares[i] != bank; i++) {
    }
    if (i == (int)NELEMS(lugares) || !P3DS_CfgInt("strong_wild", 0)) {
        return;
    }
    for (i = 0; i < NUM_ENCOUNTERS_LAND; i++) {
        encData->landSlots.levels[i] = RemixNivelForte(encData->landSlots.levels[i]);
    }
    RemixVagasFortes(encData->surfSlots, NUM_ENCOUNTERS_SURF);
    RemixVagasFortes(encData->rockSmashSlots, NUM_ENCOUNTERS_ROCKSMASH);
    RemixVagasFortes(encData->oldRodSlots, NUM_ENCOUNTERS_FISH);
    RemixVagasFortes(encData->goodRodSlots, NUM_ENCOUNTERS_FISH);
    RemixVagasFortes(encData->superRodSlots, NUM_ENCOUNTERS_FISH);
}

void WildEncounters_ReadFromNarc(EncounterData *encData, u32 mapno) {
'''),
        ('        RemixEncontros(encData, bank);\n', '        RemixEncontros(encData, bank);\n        RemixSelvagensFortes(encData, bank);\n')):
        if s.count(velho) != 1:
            sys.exit(f'9581: esperava uma vez, achei {s.count(velho)}: {velho!r}')
        s = s.replace(velho, novo)
    p.write_text(s)
    print('9581: niveis do Monte Prata e da Caverna Cerulean')
