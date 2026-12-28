#!/usr/bin/env python3
"""Remix 9564: Bolsa, Creche, Frutas, revanche dos lideres e bonus da Pokedex. Cada parte e uma opcao do menu L + R + Y.
Roda na decompilacao preparada ($C). Pode rodar de novo."""
import sys

CFG = 'extern int P3DS_CfgInt(const char *key, int def);\n'


def aplicar(caminho, trocas):
    s = open(caminho).read()
    if 'REMIX 9564' in s:
        return
    for velho, novo in trocas:
        if s.count(velho) != 1:
            sys.exit(f'9564: {caminho}: esperava 1, achei {s.count(velho)}: {velho[:90]!r}')
        s = s.replace(velho, novo)
    open(caminho, 'w').write(s)
    print('9564: alterado', caminho)


# --- Bolsa: ordem automatica (bag_sort: 1 tipo, 2 nome) e quatro itens registrados (more_reg)
aplicar('src/bag.c', [
    ('#include "bag_view.h"\n', '''#include "bag_view.h"
// REMIX 9564
#include "item.h"
#include "pm_string.h"
extern int P3DS_CfgInt(const char *key, int def);
extern void P3DS_CfgWrite(const char *key, int val);
extern void P3DS_Toast(const char *text);

// Itens registrados 3 (R + Y) e 4 (L + Y). O save so tem lugar para dois: estes ficam no config.txt.
static const char *const sRemixReg[2] = { "reg_item3", "reg_item4" };
u16 RemixRegistrado(Bag *bag, int i, enum HeapID heapID) {
    int item = P3DS_CfgInt("more_reg", 0) ? P3DS_CfgInt(sRemixReg[i], 0) : 0;
    return item > 0 && item < 0x10000 && Bag_HasItem(bag, item, 1, heapID) ? item : ITEM_NONE;
}
'''),
    ('        bag->registeredItems[1] = itemId;\n        result = REG_ITEM_SLOT2;\n    }\n', '''        bag->registeredItems[1] = itemId;
        result = REG_ITEM_SLOT2;
    } else if (P3DS_CfgInt("more_reg", 0)) {
        for (int i = 0; i < 2; i++) { // de novo no mesmo item: tira
            if (RemixRegistrado(bag, i, HEAP_ID_DEFAULT) == itemId) {
                P3DS_CfgWrite(sRemixReg[i], 0);
                P3DS_Toast(i ? "Saiu do L + Y" : "Saiu do R + Y");
                return REG_ITEM_SLOT2;
            }
        }
        for (int i = 0; i < 2; i++) {
            if (!RemixRegistrado(bag, i, HEAP_ID_DEFAULT)) {
                P3DS_CfgWrite(sRemixReg[i], itemId);
                P3DS_Toast(i ? "Para usar: L + Y" : "Para usar: R + Y");
                return REG_ITEM_SLOT2;
            }
        }
    }
'''),
    ('BagView *Bag_CreateView(Bag *bag, const u8 *pockets, enum HeapID heapID) {\n    BagView *ret = BagView_New(heapID);\n', '''static void RemixPorNome(ItemSlot *slots, u32 count, enum HeapID heapID) {
    enum { LETRAS = 6 };
    u32 n = 0, i;
    int j, k;
    while (n < count && slots[n].quantity) n++;
    if (n < 2) return;
    u16 *chave = Heap_AllocAtEnd(heapID, n * LETRAS * sizeof(u16));
    String *nome = String_New(40, heapID);
    if (!chave || !nome) return;
    for (i = 0; i < n; i++) {
        GetItemNameIntoString(nome, slots[i].id, heapID);
        const u16 *c = String_cstr(nome);
        BOOL fim = FALSE;
        for (k = 0; k < LETRAS; k++) {
            if (!fim && c[k] == 0xFFFF) fim = TRUE;
            chave[i * LETRAS + k] = fim ? 0 : c[k];
        }
    }
    for (i = 1; i < n; i++) { // insercao: poucos itens, quase sempre ja em ordem
        ItemSlot s = slots[i];
        u16 c[LETRAS];
        for (k = 0; k < LETRAS; k++) c[k] = chave[i * LETRAS + k];
        for (j = i - 1; j >= 0; j--) {
            for (k = 0; k < LETRAS - 1 && c[k] == chave[j * LETRAS + k]; k++) {}
            if (chave[j * LETRAS + k] <= c[k]) break;
            slots[j + 1] = slots[j];
            for (k = 0; k < LETRAS; k++) chave[(j + 1) * LETRAS + k] = chave[j * LETRAS + k];
        }
        slots[j + 1] = s;
        for (k = 0; k < LETRAS; k++) chave[(j + 1) * LETRAS + k] = c[k];
    }
    String_Delete(nome);
    Heap_Free(chave);
}

// MTs e Frutas ja ficam em ordem no jogo original.
static void RemixOrganizar(Bag *bag, enum HeapID heapID) {
    int modo = P3DS_CfgInt("bag_sort", 0);
    if (modo != 1 && modo != 2) return;
    struct { ItemSlot *slots; u32 n; } b[] = {
        { bag->items, NUM_BAG_ITEMS }, { bag->medicine, NUM_BAG_MEDICINE }, { bag->balls, NUM_BAG_BALLS },
        { bag->battleItems, NUM_BAG_BATTLE_ITEMS }, { bag->keyItems, NUM_BAG_KEY_ITEMS }, { bag->mail, NUM_BAG_MAIL },
    };
    for (int i = 0; i < 6; i++) {
        if (modo == 1) SortPocket(b[i].slots, b[i].n);
        else RemixPorNome(b[i].slots, b[i].n, heapID);
    }
}

BagView *Bag_CreateView(Bag *bag, const u8 *pockets, enum HeapID heapID) {
    RemixOrganizar(bag, heapID);
    BagView *ret = BagView_New(heapID);
'''),
])
aplicar('src/field_use_item.c', [
    ('int UseRegisteredItemButtonInField(FieldSystem *fieldSystem, u16 slot) {\n', '// REMIX 9564\nextern u16 RemixRegistrado(Bag *bag, int i, enum HeapID heapID);\n\nint UseRegisteredItemButtonInField(FieldSystem *fieldSystem, u16 slot) {\n'),
    ('    GF_ASSERT(slot == 1 || slot == 2);\n', ''),
    ('    if (slot == 1) {\n        itemId = Bag_GetRegisteredItem1(', '    if (slot >= 3) {\n        itemId = RemixRegistrado(Save_Bag_Get(fieldSystem->saveData), slot - 3, HEAP_ID_FIELD2);\n        if (itemId == ITEM_NONE) {\n            return 0;\n        }\n    } else if (slot == 1) {\n        itemId = Bag_GetRegisteredItem1('),
])
s = open('src/field/field_control.c').read()
if 'REMIX 9564' not in s:
    a = '            if (ov01_021E690C(fieldSystem) == TRUE) {\n                fieldInput->registeredItem = 1;\n'
    if s.count(a) != 1 or s.count('            ov01_021F6B64_thunk(fieldSystem, fieldInput->registeredItem);\n') != 2:
        sys.exit('9564: field_control.c: item registrado nao encontrado')
    s = s.replace(a, '''            if (ov01_021E690C(fieldSystem) == TRUE) {
                fieldInput->registeredItem = 1;
                { // REMIX 9564: R + Y e L + Y, itens registrados 3 e 4
                    extern int P3DS_CfgInt(const char *key, int def);
                    if ((newKeys & PAD_BUTTON_Y) && P3DS_CfgInt("more_reg", 0)) {
                        if (gSystem.heldKeys & PAD_BUTTON_R) fieldInput->registeredItem = 3;
                        else if (gSystem.heldKeys & PAD_BUTTON_L) fieldInput->registeredItem = 4;
                    }
                }
''')
    s = s.replace('            ov01_021F6B64_thunk(fieldSystem, fieldInput->registeredItem);\n', '            if (fieldInput->registeredItem < 3) ov01_021F6B64_thunk(fieldSystem, fieldInput->registeredItem);\n')
    open('src/field/field_control.c', 'w').write(s)
    print('9564: alterado src/field/field_control.c')

# --- Creche: Pokemon e Ovo para o PC com a equipe cheia. A conversa pergunta quantos ha na equipe; com lugar no PC, diz 5
aplicar('src/scrcmd_party.c', [
    ('BOOL ScrCmd_GetPartyCount(ScriptContext *ctx) {\n', '// REMIX 9564\nextern BOOL RemixCrecheLugar(void);\n\nBOOL ScrCmd_GetPartyCount(ScriptContext *ctx) {\n'),
    ('    *count = Party_GetCount(SaveArray_Party_Get(fieldSystem->saveData));\n    return FALSE;\n}\n\nBOOL ScrCmd_PartyCountNotEgg(',
     '''    *count = Party_GetCount(SaveArray_Party_Get(fieldSystem->saveData));
    if (*count == PARTY_SIZE && (fieldSystem->location->mapId == MAP_ROUTE_34 || fieldSystem->location->mapId == MAP_ROUTE_34_DAYCARE) && RemixCrecheLugar()) {
        *count = PARTY_SIZE - 1;
    }
    return FALSE;
}

BOOL ScrCmd_PartyCountNotEgg('''),
    ('#include "constants/balls.h"\n', '#include "constants/balls.h"\n#include "constants/maps.h"\n'),
])
s = open('src/get_egg.c').read()
if 'REMIX 9564' not in s:
    if s.count('    Party_AddMon(party, mon);\n') != 2:
        sys.exit('9564: get_egg.c: Party_AddMon')
    s = s.replace('    Party_AddMon(party, mon);\n', '    RemixGuardaPokemon(party, mon);\n')
    for velho, novo in [
        ('extern int P3DS_CfgInt(const char *key, int def); // REMIX 9550\n', 'extern int P3DS_CfgInt(const char *key, int def); // REMIX 9550\n// REMIX 9564\nextern BOOL RemixGuardaPokemon(Party *equipe, Pokemon *mon);\nextern BOOL RemixBonusDex(void);\nextern u32 RemixOvoShiny(int natureza);\n'),
        ('            if (compat > (LCRandom() * 100 / 0xFFFFu)) {\n', '            if (compat && RemixBonusDex()) compat = compat >= 70 ? 88 : compat >= 50 ? 80 : 40; // como o Oval Charm\n            if (compat > (LCRandom() * 100 / 0xFFFFu)) {\n'),
        ('        Save_Daycare_SetEggPID(dayCare, MTRandom());\n', '        pid = RemixOvoShiny(-1);\n        Save_Daycare_SetEggPID(dayCare, pid ? pid : MTRandom());\n'),
        ('        Save_Daycare_SetEggPID(dayCare, pid);\n', '        {\n            u32 sorte = RemixOvoShiny(nature);\n            if (sorte) pid = sorte;\n        }\n        Save_Daycare_SetEggPID(dayCare, pid);\n'),
    ]:
        if s.count(velho) != 1:
            sys.exit(f'9564: get_egg.c: {velho[:80]!r}')
        s = s.replace(velho, novo)
    open('src/get_egg.c', 'w').write(s)
    print('9564: alterado src/get_egg.c')
aplicar('src/field/encounter_check.c', [
    ('    { extern int P3DS_ShinyRoll(void); if (!sSS3DS_Force && P3DS_ShinyRoll()) { // SS3DS 0113 shiny_rate\n',
     '    { extern int P3DS_ShinyRoll(void); extern BOOL RemixSorteShiny(void); if (!sSS3DS_Force && (P3DS_ShinyRoll() || RemixSorteShiny())) { // SS3DS 0113 shiny_rate; REMIX 9564\n'),
])

# --- Revanche: qualquer dia e hora, uma vez por dia para cada lider. O dia marcado no jogo original continua valendo
aplicar('src/application/pokegear/phone/scripts/phone_scripts_gym_leader.c', [
    ('static BOOL isDojoFull(PokegearPhoneCallContext *ctx, u8 callerID);\n', '''static BOOL isDojoFull(PokegearPhoneCallContext *ctx, u8 callerID);

// REMIX 9564
extern int P3DS_CfgInt(const char *key, int def);
extern void P3DS_CfgWrite(const char *key, int val);
extern void P3DS_Toast(const char *text);

static BOOL RemixRevanche(PokegearPhoneCallState *state) {
    if (!P3DS_CfgInt("daily_leaders", 0)) return FALSE;
    int dia = (state->date.year * 12 + state->date.month) * 31 + state->date.day;
    if (P3DS_CfgInt("leader_day", 0) == dia && (P3DS_CfgInt("leader_done", 0) & (1 << (state->callerID % 31)))) {
        P3DS_Toast("Uma revanche por dia");
        return FALSE;
    }
    return TRUE;
}

static void RemixRevancheFeita(PokegearPhoneCallState *state) {
    int dia = (state->date.year * 12 + state->date.month) * 31 + state->date.day;
    int feitos = P3DS_CfgInt("leader_day", 0) == dia ? P3DS_CfgInt("leader_done", 0) : 0;
    P3DS_CfgWrite("leader_done", feitos | 1 << (state->callerID % 31));
    P3DS_CfgWrite("leader_day", dia);
}
'''),
    ('        if (state->date.week != state->phoneBookEntry->rematchWeekday || state->timeOfDay != state->phoneBookEntry->rematchTimeOfDay) {\n',
     '        if ((state->date.week != state->phoneBookEntry->rematchWeekday || state->timeOfDay != state->phoneBookEntry->rematchTimeOfDay) && !RemixRevanche(state)) {\n'),
    ('state->callerID, TRUE);\n', 'state->callerID, TRUE);\n            RemixRevancheFeita(state);\n'),
])

# --- Frutas: no aparelho, diz quanto falta para a Fruta do vaso escolhido
aplicar('src/berry_pots_app.c', [
    ('static u32 ov17_02201EFC(BerryPotsAppData *data) {\n', '''// REMIX 9564
extern int P3DS_CfgInt(const char *key, int def);
extern void P3DS_Toast(const char *text);
extern int RemixNumero(char *out, int v);
extern int RemixNomeItem(u16 item, char *out, int max, enum HeapID heapID);

static int RemixPoe(char *t, int n, const char *s) {
    while (*s) t[n++] = *s++;
    t[n] = 0;
    return n;
}

static void RemixFruta(BerryPotsAppData *data) {
    static int ultimo = -1;
    int v = data->unk7C;
    if (!P3DS_CfgInt("berry_time", 0)) return;
    BerryPot *vaso = &data->berryPots[v];
    int agora = v | vaso->berryId << 8 | vaso->growthStage << 16;
    if (agora == ultimo) return;
    ultimo = agora;
    if (!vaso->berryId || !vaso->growthStage) return;
    char t[96];
    int n = RemixNomeItem(BerryIdToItemId(vaso->berryId), t, 40, data->heapID);
    if (vaso->growthStage >= BERRY_POT_GROWTH_STAGE_BERRIES) {
        n = RemixPoe(t, n, ": pronta para colher");
    } else {
        int fase = data->berryGrowthProperties[vaso->berryId - 1].defaultGrowthTimeInHours * 60;
        if (vaso->mulch == ItemIdToMulchId(ITEM_GROWTH_MULCH)) fase = fase * 3 / 4;
        else if (vaso->mulch == ItemIdToMulchId(ITEM_DAMP_MULCH)) fase += fase / 2;
        int min = vaso->unk_2 + (BERRY_POT_GROWTH_STAGE_BLOOM - vaso->growthStage) * fase;
        n = RemixPoe(t, n, ": pronta em ");
        if (min >= 60) {
            n += RemixNumero(t + n, min / 60);
            n = RemixPoe(t, n, " h");
        }
        if (min % 60 || min < 60) {
            if (min >= 60) n = RemixPoe(t, n, " ");
            n += RemixNumero(t + n, min % 60);
            n = RemixPoe(t, n, " min");
        }
        if (vaso->moisture == 0) RemixPoe(t, n, ", terra seca");
    }
    P3DS_Toast(t);
}

static u32 ov17_02201EFC(BerryPotsAppData *data) {
    RemixFruta(data);
'''),
])
