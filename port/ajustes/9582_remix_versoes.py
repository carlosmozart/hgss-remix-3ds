"""REMIX 9582: selvagens das duas versoes, opcao both_versions (docs/MUDANCAS.md).
Capturas com a opcao ligada ficam ILEGAIS no PKHeX. Roda depois do 9580 e do 9581, na raiz da decompilacao.
A tabela da outra versao e lida da propria ROM: cada vaga com um exclusivo dela vale metade do tempo para cada uma."""
import shutil
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
for nome in ('versoes', 'lugares'):
    shutil.copyfile(AQUI / f'9582_remix_{nome}.inc', f'src/remix_{nome}_9582.inc')

SORTEIO = '''// REMIX 9582
#include "remix_versoes_9582.inc"
#ifdef HEARTGOLD
#define REMIX_OUTRA_NARC NARC_fielddata_encountdata_s_enc_data
#else
#define REMIX_OUTRA_NARC NARC_fielddata_encountdata_g_enc_data
#endif
extern unsigned int sceKernelGetSystemTimeLow(void);
int RemixVersao; // 0 = sorteia, 1 = so a propria, 2 = so a outra (o localizador usa 1 e 2)

int RemixMoeda(void) { // sorteio proprio, para nao mexer no do jogo
    static u32 semente;
    semente = (semente ^ sceKernelGetSystemTimeLow()) * 1103515245u + 12345u;
    return (semente >> 16) & 1;
}

BOOL RemixTemOutra(int bank) {
    int i;
    for (i = 0; i < (int)NELEMS(sRemixDifere) && sRemixDifere[i] != bank; i++) {
    }
    return i < (int)NELEMS(sRemixDifere) && P3DS_CfgInt("both_versions", 0);
}

static void RemixTroca(u16 *minha, u16 outra, int troca) {
    int i;
    for (i = 0; troca && i < (int)NELEMS(sRemixOutra); i++) {
        if (sRemixOutra[i] == outra) {
            *minha = outra;
        }
    }
}

static void RemixDuasVersoes(EncounterData *encData, int bank) {
    EncounterData outra;
    int i, dia;
    if (RemixVersao == 1 || !RemixTemOutra(bank)) {
        return;
    }
    memset(&outra, 0, sizeof(outra));
    ReadWholeNarcMemberByIdPair(&outra, REMIX_OUTRA_NARC, bank);
#define REMIX_SORTE (RemixVersao == 2 || RemixMoeda())
    for (i = 0; i < NUM_ENCOUNTERS_LAND; i++) {
        RemixTroca(&encData->landSlots.species_morn[i], outra.landSlots.species_morn[i], REMIX_SORTE);
        RemixTroca(&encData->landSlots.species_day[i], outra.landSlots.species_day[i], REMIX_SORTE);
        RemixTroca(&encData->landSlots.species_nite[i], outra.landSlots.species_nite[i], REMIX_SORTE);
    }
    for (i = 0; i < NUM_ENCOUNTERS_SURF; i++) {
        RemixTroca(&encData->surfSlots[i].species, outra.surfSlots[i].species, REMIX_SORTE);
    }
    for (i = 0; i < 2; i++) { // com a radio de Hoenn ou de Sinnoh ligada
        RemixTroca(&encData->hoennSoundsSpecies[i], outra.hoennSoundsSpecies[i], REMIX_SORTE);
        RemixTroca(&encData->sinnohSoundsSpecies[i], outra.sinnohSoundsSpecies[i], REMIX_SORTE);
    }
#undef REMIX_SORTE
    // O enxame do dia sai de rand % 20; o resto da conta escolhe a versao, igual no radio e no mato o dia inteiro.
    dia = RemixVersao == 2 || ((Roamers_GetRand(Save_Roamers_Get(SaveData_Get()), 2) / 20) & 1);
    RemixTroca(&encData->landSwarm, outra.landSwarm, dia);
    RemixTroca(&encData->surfSwarm, outra.surfSwarm, dia);
    RemixTroca(&encData->nightFish, outra.nightFish, dia);
    RemixTroca(&encData->fishSwarm, outra.fishSwarm, dia);
}

'''

LUGARES = '''#include "remix_lugares_9582.inc" // REMIX 9582
static void RemixOutrosLugares(PokedexAppData_UnkSub18DC_0 *lista, u16 species, int table) {
    int i, j;
    s32 *novo;
    if (!P3DS_CfgInt("both_versions", 0)) {
        return;
    }
    for (i = 0; i < (int)NELEMS(sRemixOutroLugar); i++) {
        if (sRemixOutroLugar[i].species != species || sRemixOutroLugar[i].lista != table) {
            continue;
        }
        for (j = 0; j + 1 < lista->nMaps && lista->maps[j] != sRemixOutroLugar[i].lugar; j++) {
        }
        if (j + 1 < lista->nMaps) {
            continue; // ja esta na lista
        }
        novo = Heap_Alloc(HEAP_ID_POKEDEX_APP, (lista->nMaps + 1) * sizeof(s32));
        novo[0] = sRemixOutroLugar[i].lugar;
        for (j = 0; j < lista->nMaps; j++) {
            novo[j + 1] = lista->maps[j];
        }
        Heap_Free(lista->maps);
        lista->maps = novo;
        lista->nMaps++;
    }
}

'''

ARVORE = '''extern int P3DS_CfgInt(const char *key, int def); // REMIX 9582
extern int RemixMoeda(void);
static void RemixArvore(HeadbuttSlot *vagas) { // a ROM so traz a lista da propria versao; a troca e sempre a mesma
    static const u16 pares[][2] = {
        { SPECIES_LEDYBA, SPECIES_SPINARAK   },
        { SPECIES_LEDIAN, SPECIES_ARIADOS    },
        { SPECIES_WEEDLE, SPECIES_CATERPIE   },
        { SPECIES_KAKUNA, SPECIES_METAPOD    },
        { SPECIES_BEEDRILL, SPECIES_BUTTERFREE },
    };
#ifdef HEARTGOLD
    const int minha = 1;
#else
    const int minha = 0;
#endif
    int i, k;
    if (!P3DS_CfgInt("both_versions", 0)) {
        return;
    }
    for (i = 0; i < NUM_ENCOUNTERS_HEADBUTT; i++) {
        for (k = 0; k < (int)NELEMS(pares); k++) {
            if (vagas[i].species == pares[k][minha]) {
                if (RemixMoeda()) {
                    vagas[i].species = pares[k][!minha];
                }
                break;
            }
        }
    }
}

static BOOL Task_TryHeadbuttEncounter(TaskManager *taskManager) {
'''

RATES = 'static void SS3DS_PsRates(int loc) {\n'
CFG = 'P3DS_CfgInt("early_johto", 0)'
LISTA = '(P3DS_CfgInt("early_johto", 0) + (P3DS_CfgInt("both_versions", 0) ? 8 : 0))'
LE = '                RemixEncontros(&sPsEnc, MapHeader_GetWildEncounterBank(m));\n            } else WildEncounters_ReadFromNarc(&sPsEnc, m);\n'
FIM = '                SS3DS_PsRates(i); /* SS3DS 0286 */\n            }\n'

TROCAS = {
    'src/map_events.c': [
        ('#include "remix_encontros.h" // REMIX 9580\n', '#include "remix_encontros.h" // REMIX 9580\n#include "constants/species.h" // REMIX 9582\n#include "roamer.h"\n#include "save.h"\n'),
        ('void WildEncounters_ReadFromNarc(EncounterData *encData, u32 mapno) {\n', SORTEIO + 'void WildEncounters_ReadFromNarc(EncounterData *encData, u32 mapno) {\n'),
        ('        RemixEncontros(encData, bank);\n', '        RemixDuasVersoes(encData, bank);\n        RemixEncontros(encData, bank);\n'),
    ],
    # O localizador passa duas vezes pelos lugares que diferem, uma por versao, com metade da chance em cada.
    'src/field/field_control.c': [
        (RATES, '''extern int RemixVersao; // REMIX 9582
extern BOOL RemixTemOutra(int bank);
static int RemixParte(int pct, int vaga) {
    int minha = (pct + (vaga & 1 ? 0 : 1)) / 2;
    return RemixVersao == 0 ? pct : RemixVersao == 1 ? minha : pct - minha;
}
#define P3DS_PsRtAdd(loc, sp, mth, pct) P3DS_PsRtAdd(loc, sp, mth, RemixParte(pct, k))
''' + RATES),
        ('extern void RemixEncontros(EncounterData *encData, int bank); // REMIX 9580\n', '#undef P3DS_PsRtAdd\nextern void RemixEncontros(EncounterData *encData, int bank); // REMIX 9580\n'),
        ('        if (MapHeader_HasWildEncounters(m)) {\n            if (encounters) {\n', '''        if (MapHeader_HasWildEncounters(m)) {
            RemixVersao = RemixTemOutra(MapHeader_GetWildEncounterBank(m)); // REMIX 9582: 0, ou 1 e depois 2
          remixDeNovo:
            if (encounters && RemixVersao == 0) {
'''),
        (FIM, FIM + '''            if (RemixVersao == 1) {
                RemixVersao = 2;
                goto remixDeNovo;
            }
            RemixVersao = 0;
'''),
        ('sRemixLista != ' + CFG, 'sRemixLista != ' + LISTA),
        ('sRemixLista = ' + CFG, 'sRemixLista = ' + LISTA),
    ],
    'src/application/pokedex/ov18_021E5C40.c': [
        ('static void ov18_021E8698(PokedexAppData_UnkSub18DC_0 *a0, u16 species, int a2) {\n', LUGARES + 'static void ov18_021E8698(PokedexAppData_UnkSub18DC_0 *a0, u16 species, int a2) {\n'),
        ('    RemixLugares(a0, species, a2);\n', '    RemixLugares(a0, species, a2);\n    RemixOutrosLugares(a0, species, a2);\n'),
    ],
    'src/field/headbutt.c': [
        ('#include "global.h"\n', '#include "global.h"\n\n#include "constants/species.h" // REMIX 9582\n'),
        ('static BOOL Task_TryHeadbuttEncounter(TaskManager *taskManager) {\n', ARVORE),
        ('        if (FieldSystem_PerformHeadbuttEncounterCheck(fieldSystem, &setup, headbuttEncounterSlots)) {\n', '        RemixArvore(headbuttEncounterSlots);\n        if (FieldSystem_PerformHeadbuttEncounterCheck(fieldSystem, &setup, headbuttEncounterSlots)) {\n'),
    ],
}

for arq, trocas in TROCAS.items():
    p = Path(arq)
    s = p.read_text(encoding='utf-8')
    if 'REMIX 9582' in s:
        continue
    for velho, novo in trocas:
        if s.count(velho) != 1:
            sys.exit(f'9582: {arq}: esperava uma vez, achei {s.count(velho)}: {velho!r}')
        s = s.replace(velho, novo)
    p.write_text(s, encoding='utf-8')
    print('9582:', arq)
