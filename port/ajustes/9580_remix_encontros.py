#!/usr/bin/env python3
"""Remix 9580: encontros otimizados e pedras de evolucao em Goldenrod (docs/ENCONTROS.md).
early_johto: 0 = tabelas da ROM; 1 = so as trocas que o PKHeX aceita; 2 = todas. As trocas entram logo depois da
leitura da tabela do mapa, antes da aparicao em massa e dos sons de Hoenn e Sinnoh, que continuam valendo por cima.
Por isso batalha, Doce Aroma, Pokemon visiveis, DexNav, radio e localizador veem a mesma tabela.
Pokedex: a pagina de area usa listas prontas (zukan_enc); os lugares novos entram quando ela le a lista.
Pedras: a loja 6 (4o andar de Goldenrod) ganha as pedras conforme as insignias; nao depende de opcao.
Os dados vem de encontros_remix.json, que o compilar.sh copia com o nome 9580_remix_encontros.json. So SoulSilver.
Roda na decompilacao preparada ($C). Pode rodar de novo."""
import json
import sys
from pathlib import Path

enc = json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))
linhas, lugares = [], []
# Posicao de cada lugar nas listas da Pokedex (sOverworldMapIDs e sDungeonMapIDs em pokedex_screen_setup.c); o teste_encontros.py confere.
AREA = {'R35': 10, 'R38': 14, 'R39': 15, 'W41': 18, 'R42': 20, 'R45': 25}
MASMORRA = {'D18R0102': 7, 'D38R0101': 10, 'D39R0102': 11, 'D39R0103': 11, 'D39R0104': 11, 'D42R0101': 13, 'D42R0102': 13}
for esp, v in enc.items():
    if esp[0] == '_':
        continue
    for mapa, tipo, horas, pos in v['trocas']:
        l = (f'    {{ {(MASMORRA | AREA)[mapa]}, {int(mapa in MASMORRA)}, {7 if tipo == "s" else sum(1 << "mdn".index(h) for h in horas)}, '
             f'{1 if "loc" in v else 2}, SPECIES_{esp.upper()} }},')
        if l not in lugares:
            lugares.append(l)
        for p in pos:
            if tipo not in 'gs' or not 0 <= p < (12 if tipo == 'g' else 5):
                sys.exit(f'9580: {esp}: posicao invalida')
            hora = 8 if tipo == 's' else sum(1 << 'mdn'.index(h) for h in horas)
            linhas.append(f'    {{ ENCDATA_{mapa}, {p}, {hora}, {1 if "loc" in v else 2}, SPECIES_{esp.upper()} }},')
Path('src/remix_encontros.h').write_text('\n'.join([
    '// Gerado por 9580_remix_encontros.py. Nao editar.', '#include "constants/species.h"',
    '// hora: 1 manha, 2 dia, 4 noite; 8 = surfe. modo: a menor opcao em que a troca vale.',
    'static const struct { u8 bank, slot, hora, modo; u16 species; } sRemixEncontros[] = {', *linhas, '};', '']))
Path('src/remix_lugares.h').write_text('\n'.join([
    '// Gerado por 9580_remix_encontros.py. Nao editar.', '#include "constants/species.h"',
    'static const struct { u8 lugar, masmorra, hora, modo; u16 species; } sRemixLugares[] = {', *lugares, '};', '']))


def edita(arq, *trocas):
    p = Path(arq)
    s = p.read_text()
    if 'REMIX 9580' in s:
        return
    for velho, novo in trocas:
        if s.count(velho) != 1:
            sys.exit(f'9580: {arq}: esperava uma vez, achei {s.count(velho)}: {velho[:80]!r}')
        s = s.replace(velho, novo)
    p.write_text(s)


edita('src/map_events.c',
('#include "map_object.h"\n', '#include "map_object.h"\n#include "remix_encontros.h" // REMIX 9580\n'),
('void WildEncounters_ReadFromNarc(EncounterData *encData, u32 mapno) {\n', '''extern int P3DS_CfgInt(const char *key, int def);
void RemixEncontros(EncounterData *encData, int bank) {
    int i;
    int modo = -1;
    for (i = 0; i < (int)NELEMS(sRemixEncontros); i++) {
        int s = sRemixEncontros[i].slot;
        int h = sRemixEncontros[i].hora;
        if (sRemixEncontros[i].bank != bank) {
            continue;
        }
        if (modo < 0) {
            modo = P3DS_CfgInt("early_johto", 0);
        }
        if (modo < sRemixEncontros[i].modo) {
            continue;
        }
        if (h & 1) {
            encData->landSlots.species_morn[s] = sRemixEncontros[i].species;
        }
        if (h & 2) {
            encData->landSlots.species_day[s] = sRemixEncontros[i].species;
        }
        if (h & 4) {
            encData->landSlots.species_nite[s] = sRemixEncontros[i].species;
        }
        if (h & 8) {
            encData->surfSlots[s].species = sRemixEncontros[i].species;
        }
    }
}

void WildEncounters_ReadFromNarc(EncounterData *encData, u32 mapno) {
'''),
('        ReadWholeNarcMemberByIdPair(encData, ENCDATA_NARC, bank);\n', '        ReadWholeNarcMemberByIdPair(encData, ENCDATA_NARC, bank);\n        RemixEncontros(encData, bank);\n'))

NOME = 'static void ov18_021E8698(PokedexAppData_UnkSub18DC_0 *a0, u16 species, int a2) {\n'  # PokedexApp_LoadEncounterMaps
# Listas 0 a 2 = masmorras de manha, de dia e de noite; 4 a 6 = rotas; a ultima posicao de cada lista e o fim (0).
edita('src/application/pokedex/ov18_021E5C40.c',
(NOME, '''#include "remix_lugares.h" // REMIX 9580
extern int P3DS_CfgInt(const char *key, int def);
static void RemixLugares(PokedexAppData_UnkSub18DC_0 *lista, u16 species, int table) {
    int modo = P3DS_CfgInt("early_johto", 0);
    int i;
    u32 j;
    u32 *novo;
    if (modo <= 0 || table == 3 || table == 7) {
        return;
    }
    for (i = 0; i < (int)NELEMS(sRemixLugares); i++) {
        if (sRemixLugares[i].species != species || sRemixLugares[i].modo > modo || sRemixLugares[i].masmorra != (table < 3) || !(sRemixLugares[i].hora & (1 << (table & 3)))) {
            continue;
        }
        for (j = 0; j + 1 < lista->nMaps && lista->maps[j] != sRemixLugares[i].lugar; j++) {
        }
        if (j + 1 < lista->nMaps) {
            continue; // ja esta na lista
        }
        novo = Heap_Alloc(HEAP_ID_POKEDEX_APP, (lista->nMaps + 1) * sizeof(u32));
        novo[0] = sRemixLugares[i].lugar;
        for (j = 0; j < lista->nMaps; j++) {
            novo[j + 1] = lista->maps[j];
        }
        Heap_Free(lista->maps);
        lista->maps = (void *)novo;
        lista->nMaps++;
    }
}

''' + NOME),
('    a0->nMaps = size / sizeof(u32);\n', '    a0->nMaps = size / sizeof(u32);\n    RemixLugares(a0, species, a2);\n'))

# O localizador le as tabelas direto do arquivo e guarda as listas; muda de opcao = le de novo.
edita('src/field/field_control.c',
('static void SS3DS_PsBuild(void) {\n', 'extern void RemixEncontros(EncounterData *encData, int bank); // REMIX 9580\nextern int P3DS_CfgInt(const char *key, int def);\nextern int P3DS_PsRtN;\nstatic int sRemixLista;\nstatic void SS3DS_PsBuild(void) {\n'),
('                NARC_ReadWholeMember(encounters, MapHeader_GetWildEncounterBank(m), &sPsEnc);\n', '                NARC_ReadWholeMember(encounters, MapHeader_GetWildEncounterBank(m), &sPsEnc);\n                RemixEncontros(&sPsEnc, MapHeader_GetWildEncounterBank(m));\n'),
('    if (!P3DS_PsKBuilt) {\n', '''    if (P3DS_PsKBuilt && sRemixLista != P3DS_CfgInt("early_johto", 0)) {
        memset(sPsSp, 0, sizeof(sPsSp));
        memset(P3DS_PsTm, 0, sizeof(P3DS_PsTm));
        P3DS_PsRtN = 0;
        sPsN = 0;
        sPsLastMap = -1;
        P3DS_PsKBuilt = 0;
    }
    if (!P3DS_PsKBuilt) {
        sRemixLista = P3DS_CfgInt("early_johto", 0);
'''))

edita('src/scrcmd_mart.c',
('BOOL ScrCmd_SpecialMartBuy(ScriptContext *ctx) {\n    u16 which;\n\n    which = ScriptGetVar(ctx);\n', '''// REMIX 9580: 4o andar da loja de Goldenrod
static const struct BadgeMartItems sRemixPedras[] = {
    { ITEM_FIRE_STONE,   4 },
    { ITEM_WATER_STONE,  4 },
    { ITEM_THUNDERSTONE, 4 },
    { ITEM_LEAF_STONE,   4 },
    { ITEM_MOON_STONE,   5 },
    { ITEM_SUN_STONE,    5 },
    { ITEM_SHINY_STONE,  7 },
    { ITEM_DUSK_STONE,   7 },
    { ITEM_DAWN_STONE,   7 },
};

static void RemixPedras(u16 *itens, int insignias) {
    int i;
    int n = 0;
    while (_020FBAFA[n] != 0xFFFF) {
        itens[n] = _020FBAFA[n];
        n++;
    }
    for (i = 0; i < (int)NELEMS(sRemixPedras); i++) {
        if (insignias >= sRemixPedras[i].tier) {
            itens[n++] = sRemixPedras[i].item_id;
        }
    }
    itens[n] = 0xFFFF;
}

BOOL ScrCmd_SpecialMartBuy(ScriptContext *ctx) {
    u16 which;

    which = ScriptGetVar(ctx);
    if (which == 6) {
        u16 itens[NELEMS(_020FBAFA) + NELEMS(sRemixPedras)]; // Mart_Init copia a lista
        int i;
        int insignias = 0;
        for (i = 0; i < 16; i++) {
            insignias += PlayerProfile_TestBadgeFlag(Save_PlayerData_GetProfile(ctx->fieldSystem->saveData), i) == TRUE;
        }
        RemixPedras(itens, insignias);
        Mart_Init(ctx->taskman, ctx->fieldSystem, itens, 0, 0, 0, NULL);
        return TRUE;
    }
'''))
print(f'9580: {len(linhas)} posicoes de encontro e 9 pedras')
