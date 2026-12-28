// HGSS Remix: funcoes da tela da equipe (gancho 9562): apelido, trocar itens, usar varios, curar a equipe e formas anteriores.
#include "global.h"

#include "constants/items.h"

#include "bag.h"
#include "item.h"
#include "mail.h"
#include "party.h"
#include "player_data.h"
#include "pokemon.h"
#include "save.h"
#include "use_item_on_mon.h"

extern int P3DS_CfgInt(const char *key, int def);
extern void P3DS_Toast(const char *text);
extern int RemixNumero(char *out, int v);

static BOOL EhOvo(Pokemon *mon) {
    return GetMonData(mon, MON_DATA_IS_EGG, NULL) != 0;
}

// O jogo so deixa mudar o apelido de quem tem este Treinador como TO (Avaliador de Nomes).
BOOL RemixPodeApelido(Pokemon *mon) {
    if (!P3DS_CfgInt("party_rename", 0) || EhOvo(mon)) return FALSE;
    PlayerProfile *perfil = Save_PlayerData_GetProfile(SaveData_Get());
    u16 nome[12];
    GetMonData(mon, MON_DATA_OT_NAME, nome);
    if (GetMonData(mon, MON_DATA_OT_ID, NULL) != PlayerProfile_GetTrainerID(perfil)) return FALSE;
    const u16 *meu = PlayerProfile_GetNamePtr(perfil);
    for (int i = 0; i < 8; i++) {
        if (nome[i] != meu[i]) return FALSE;
        if (nome[i] == 0xFFFF) break;
    }
    return TRUE;
}

// Troca os itens de dois Pokemon da equipe. Cartas e a Esfera Distorcida ficam de fora: mexem em outros dados.
BOOL RemixTrocaItens(Party *equipe, int a, int b) {
    Pokemon *ma = Party_GetMonByIndex(equipe, a), *mb = Party_GetMonByIndex(equipe, b);
    u16 ia = GetMonData(ma, MON_DATA_HELD_ITEM, NULL), ib = GetMonData(mb, MON_DATA_HELD_ITEM, NULL);
    if (EhOvo(ma) || EhOvo(mb)) {
        P3DS_Toast("Ovos n\343o seguram itens");
        return FALSE;
    }
    if (ItemIdIsMail(ia) || ItemIdIsMail(ib) || ia == ITEM_GRISEOUS_ORB || ib == ITEM_GRISEOUS_ORB) {
        P3DS_Toast("N\343o d\341 para trocar isso");
        return FALSE;
    }
    if (ia == ib) return FALSE;
    SetMonData(ma, MON_DATA_HELD_ITEM, &ib);
    SetMonData(mb, MON_DATA_HELD_ITEM, &ia);
    Pokemon_UpdateArceusForm(ma);
    Pokemon_UpdateArceusForm(mb);
    P3DS_Toast(ia && ib ? "Itens trocados" : "Item passado");
    return TRUE;
}

// Quantos destes itens dao para usar de uma vez: testa numa copia do Pokemon.
int RemixQuantosPode(Bag *bag, Pokemon *mon, u16 item, enum HeapID heapID) {
    if (!P3DS_CfgInt("use_many", 1)) return 1;
    if (item != ITEM_RARE_CANDY && !(item >= ITEM_HP_UP && item <= ITEM_CALCIUM) && item != ITEM_ZINC) return 1;
    int tem = Bag_GetQuantity(bag, item, heapID), n = 0;
    if (tem > 99) tem = 99;
    if (tem < 2) return 1;
    Pokemon *copia = AllocMonZeroed(heapID);
    CopyPokemonToPokemon(mon, copia);
    while (n < tem && CanUseItemOnPokemon(copia, item, 0, heapID)) {
        UseItemOnPokemon(copia, item, 0, 0, heapID);
        n++;
    }
    Heap_Free(copia);
    return n;
}

// --- Curar a equipe: gasta os remedios da Bolsa, sempre o menor que resolve
static BOOL Gasta(Bag *bag, Party *equipe, int i, u16 item, int *usados) {
    if (!Bag_HasItem(bag, item, 1, HEAP_ID_FIELD2) || !CanUseItemOnMonInParty(equipe, item, i, 0, HEAP_ID_FIELD2)) return FALSE;
    UseItemOnMonInParty(equipe, item, i, 0, 0, HEAP_ID_FIELD2);
    Bag_TakeItem(bag, item, 1, HEAP_ID_FIELD2);
    (*usados)++;
    return TRUE;
}

static BOOL PrecisaCura(Pokemon *mon) {
    return !EhOvo(mon) && (GetMonData(mon, MON_DATA_HP, NULL) < GetMonData(mon, MON_DATA_MAX_HP, NULL) || GetMonData(mon, MON_DATA_STATUS, NULL));
}

BOOL RemixEquipePrecisaCura(Party *equipe) {
    for (int i = 0; i < Party_GetCount(equipe); i++) {
        if (PrecisaCura(Party_GetMonByIndex(equipe, i))) return TRUE;
    }
    return FALSE;
}

void RemixCurarEquipe(Party *equipe) {
    static const struct { u16 item, ps; } sPocoes[] = {
        { ITEM_POTION, 20 }, { ITEM_FRESH_WATER, 50 }, { ITEM_SUPER_POTION, 50 }, { ITEM_SODA_POP, 60 }, { ITEM_LEMONADE, 80 },
        { ITEM_MOOMOO_MILK, 100 }, { ITEM_HYPER_POTION, 200 }, { ITEM_MAX_POTION, 999 },
    };
    Bag *bag = Save_Bag_Get(SaveData_Get());
    int usados = 0, i, k;
    for (i = 0; i < Party_GetCount(equipe); i++) {
        Pokemon *mon = Party_GetMonByIndex(equipe, i);
        if (!PrecisaCura(mon)) continue;
        if (GetMonData(mon, MON_DATA_HP, NULL) == 0 && !Gasta(bag, equipe, i, ITEM_REVIVE, &usados) && !Gasta(bag, equipe, i, ITEM_MAX_REVIVE, &usados)) continue;
        if (GetMonData(mon, MON_DATA_STATUS, NULL)) {
            for (k = ITEM_ANTIDOTE; k <= ITEM_PARLYZ_HEAL; k++) {
                if (Gasta(bag, equipe, i, k, &usados)) break;
            }
            if (GetMonData(mon, MON_DATA_STATUS, NULL)) Gasta(bag, equipe, i, ITEM_FULL_HEAL, &usados);
        }
        for (;;) {
            int falta = GetMonData(mon, MON_DATA_MAX_HP, NULL) - GetMonData(mon, MON_DATA_HP, NULL), melhor = -1;
            if (falta <= 0) break;
            for (k = 0; k < (int)(sizeof(sPocoes) / sizeof(sPocoes[0])); k++) {
                if (!Bag_HasItem(bag, sPocoes[k].item, 1, HEAP_ID_FIELD2)) continue;
                melhor = k;
                if (sPocoes[k].ps >= falta) break;
            }
            if (melhor < 0 || !Gasta(bag, equipe, i, sPocoes[melhor].item, &usados)) break;
        }
        if (PrecisaCura(mon)) Gasta(bag, equipe, i, ITEM_FULL_RESTORE, &usados);
    }
    if (!usados) {
        P3DS_Toast("Faltam rem\351dios na Bolsa");
        return;
    }
    char t[48];
    int n = 0;
    const char *a = RemixEquipePrecisaCura(equipe) ? "Curou parte: " : "Equipe curada: ", *b = usados == 1 ? " item" : " itens";
    while (*a) t[n++] = *a++;
    n += RemixNumero(t + n, usados);
    while (*b) t[n++] = *b++;
    t[n] = 0;
    P3DS_Toast(t);
}

// --- Relembrar: linha evolutiva da primeira forma ate a especie (saida sem a propria especie)
static BOOL Caminho(u16 atual, u16 alvo, int prof, u16 *saida, int *n, enum HeapID heapID) {
    if (atual == alvo) return TRUE;
    if (prof == 2) return FALSE;
    struct Evolution *evo = Heap_AllocAtEnd(heapID, MAX_EVOS_PER_POKE * sizeof(struct Evolution));
    BOOL achou = FALSE;
    LoadMonEvolutionTable(atual, evo);
    for (int i = 0; i < MAX_EVOS_PER_POKE && !achou; i++) {
        if (evo[i].target) achou = Caminho(evo[i].target, alvo, prof + 1, saida, n, heapID);
    }
    Heap_Free(evo);
    if (achou) saida[(*n)++] = atual;
    return achou;
}

int RemixFormasAnteriores(u16 especie, u16 *saida, enum HeapID heapID) {
    int n = 0;
    if (P3DS_CfgInt("relearn", 0) == 2) Caminho(ReadFromPersonalPmsNarc(especie), especie, 0, saida, &n, heapID);
    return n;
}
