// HGSS Remix: troca na captura, nome de quem fala e estrela nos icones de shiny (gancho 9565). Decisoes em docs/MUDANCAS.md.
#include "global.h"

#include "constants/charcode.h"
#include "constants/items.h"

#include "bag.h"
#include "field_system.h"
#include "field_warp_tasks.h"
#include "item.h"
#include "launch_application.h"
#include "party.h"
#include "party_menu.h"
#include "player_data.h"
#include "pm_string.h"
#include "pokemon.h"
#include "pokemon_storage_system.h"
#include "save_arrays.h"
#include "task.h"
#include "unk_020552A4.h"

extern int P3DS_CfgInt(const char *key, int def);
extern void P3DS_Toast(const char *text);
extern int RemixTexto(const u16 *c, char *out, int max);
extern volatile char P3DS_FalaNome[24];
extern const OverlayManagerTemplate gOverlayTemplate_PartyMenu;

// --- Troca na captura (catch_swap). A batalha guarda o Pokemon na Caixa como no jogo original e anota o lugar;
// antes de voltar ao mapa, a tela da equipe pergunta quem sai. B deixa como esta.
static int sLugar; // 1 + caixa * 30 + posicao

void RemixCapturaGuardada(PCStorage *pc, int caixa) {
    sLugar = 0;
    if (!P3DS_CfgInt("catch_swap", 0)) return;
    for (int i = 0; i < 30; i++) {
        if (!PCStorage_GetMonDataByIndexPair(pc, caixa, i, MON_DATA_SPECIES_EXISTS, NULL)) {
            sLugar = 1 + caixa * 30 + i;
            return;
        }
    }
}

static void Apelido(BoxPokemon *mon, char *out) {
    u16 nome[12];
    GetBoxMonData(mon, MON_DATA_NICKNAME, nome);
    nome[11] = 0xFFFF;
    RemixTexto(nome, out, 24);
}

// O unico da equipe que sabe um golpe de MO nao sai: sem ele, daria para ficar preso (numa ilha, por exemplo).
BOOL RemixUnicoComMO(Party *equipe, int quem) {
    for (int g = 0; g < MAX_MON_MOVES; g++) {
        u16 golpe = GetMonData(Party_GetMonByIndex(equipe, quem), MON_DATA_MOVE1 + g, NULL);
        BOOL outro = FALSE;
        if (!golpe || !MoveIsHM(golpe)) continue;
        for (int i = 0; i < Party_GetCount(equipe); i++) {
            for (int k = 0; i != quem && k < MAX_MON_MOVES; k++) {
                if (GetMonData(Party_GetMonByIndex(equipe, i), MON_DATA_MOVE1 + k, NULL) == golpe) outro = TRUE;
            }
        }
        if (!outro) return TRUE;
    }
    return FALSE;
}

static void Troca(FieldSystem *fs, int quem) {
    Party *equipe = SaveArray_Party_Get(fs->saveData);
    PCStorage *pc = SaveArray_PCStorage_Get(fs->saveData);
    int caixa = (sLugar - 1) / 30, lugar = (sLugar - 1) % 30;
    char aviso[80], nome[24];
    int n = 0;
    if (quem >= Party_GetCount(equipe)) return;
    if (RemixUnicoComMO(equipe, quem)) {
        P3DS_Toast("S\363 ele sabe esse golpe de MO: ningu\351m saiu");
        return;
    }
    Pokemon *novo = AllocMonZeroed(HEAP_ID_FIELD2);
    Pokemon *velho = Party_GetMonByIndex(equipe, quem);
    CopyBoxPokemonToPokemon(PCStorage_GetMonByIndexPair(pc, caixa, lugar), novo);
    u16 item = GetMonData(velho, MON_DATA_HELD_ITEM, NULL);
    if (ItemIdIsMail(item)) { // Caixas nao guardam cartas: o papel volta em branco para a Bolsa
        u16 nada = ITEM_NONE;
        Bag_AddItem(Save_Bag_Get(fs->saveData), item, 1, HEAP_ID_FIELD2);
        SetMonData(velho, MON_DATA_HELD_ITEM, &nada);
    }
    for (int g = 0; g < MAX_MON_MOVES; g++) { // como o jogo faz ao guardar: PP cheios
        u32 pp = GetMonData(velho, MON_DATA_MOVE1_MAX_PP + g, NULL);
        SetMonData(velho, MON_DATA_MOVE1_PP + g, &pp);
    }
    Mon_UpdateGiratinaForm(velho);
    Apelido(Mon_GetBoxMon(velho), nome);
    PCStorage_DeleteBoxMonByIndexPair(pc, caixa, lugar);
    PCStorage_PlaceMonInBoxByIndexPair(pc, caixa, lugar, Mon_GetBoxMon(velho));
    Party_SafeCopyMonToSlot_ResetAprijuiceModifiers(equipe, quem, novo);
    Heap_Free(novo);
    for (const char *p = nome; *p; p++) aviso[n++] = *p;
    for (const char *p = " foi para o PC"; *p; p++) aviso[n++] = *p;
    aviso[n] = 0;
    P3DS_Toast(aviso);
}

static BOOL Task_RemixRestaura(TaskManager *man) {
    FieldSystem *fs = TaskManager_GetFieldSystem(man);
    PartyMenuArgs *args = TaskManager_GetEnvironment(man);
    u32 *estado = TaskManager_GetStatePtr(man);
    switch (*estado) {
    case 0:
        args->party = SaveArray_Party_Get(fs->saveData);
        args->bag = Save_Bag_Get(fs->saveData);
        args->mailbox = Save_Mailbox_Get(fs->saveData);
        args->options = Save_PlayerData_GetOptionsAddr(fs->saveData);
        args->context = PARTY_MENU_CONTEXT_3;
        args->fieldSystem = fs;
        args->menuInputStatePtr = &fs->menuInputState;
        CallApplicationAsTask(man, &gOverlayTemplate_PartyMenu, args);
        P3DS_Toast("Foi para o PC. Escolha quem sai da equipe, ou B para deixar assim");
        break;
    case 1:
        if (args->partySlot < PARTY_SIZE && args->selectedAction == PARTY_MENU_ACTION_RETURN_0) Troca(fs, args->partySlot);
        sLugar = 0;
        CallTask_RestoreOverworld(man);
        break;
    case 2:
        Heap_Free(args);
        return TRUE;
    }
    (*estado)++;
    return FALSE;
}

// No lugar de CallTask_RestoreOverworld, no fim dos encontros selvagens.
void RemixRestaura(TaskManager *man) {
    if (!sLugar) {
        CallTask_RestoreOverworld(man);
        return;
    }
    PartyMenuArgs *args = Heap_Alloc(HEAP_ID_FIELD2, sizeof(PartyMenuArgs));
    memset(args, 0, sizeof(PartyMenuArgs));
    TaskManager_Call(man, Task_RemixRestaura, args);
}

// --- Nome de quem fala (speaker_name). As falas ja comecam com "Nome: "; o nome sai do texto e vira uma etiqueta.
void RemixFala(String *fala) {
    static u16 t[1024];
    int n = 0;
    P3DS_FalaNome[0] = 0;
    if (!fala || !P3DS_CfgInt("speaker_name", 0) || String_GetLength(fala) >= 1023) return;
    CopyStringToU16Array(fala, t, 1024);
    for (; n < 19 && t[n] != CHAR_COLON; n++) {
        u16 c = t[n];
        BOOL letra = (c >= CHAR_A && c < CHAR_A + 26) || (c >= CHAR_a && c < CHAR_a + 26) || (c >= 0x15F && c <= 0x19E);
        if (!letra && (!n || (c != CHAR_SPACE && c != CHAR_PERIOD && c != CHAR_HYPHEN && c != 0x1B3 && !(c >= CHAR_0 && c < CHAR_0 + 10)))) return;
    }
    if (n < 2 || n >= 19 || t[n + 1] != CHAR_SPACE || (t[n + 2] >= CHAR_0 && t[n + 2] < CHAR_0 + 10) || t[n + 2] == 0xFFFF) return;
    char nome[24];
    t[n] = 0xFFFF;
    RemixTexto(t, nome, sizeof(nome));
    CopyU16ArrayToString(fala, t + n + 2);
    for (int i = 23; i >= 0; i--) P3DS_FalaNome[i] = i > n ? 0 : nome[i];
}

// --- Estrela no icone dos shiny (shiny_icon). Boxmon_GetIconNaix marca o numero do arquivo (0x4000 e a paleta em 0x3000).
void RemixEstrela(u8 *arquivo, u32 tamanho, s32 marca) {
    static const u8 amarelo[4] = { 5, 10, 9, 5 };
    static const char desenho[] = "...KK..."
                                  "..KYYK.."
                                  "KKKYYKKK"
                                  "KYYYYYYK"
                                  ".KYYYYK."
                                  ".KYYYYK."
                                  "KYYKKYYK"
                                  "KKK..KKK";
    if (!arquivo || tamanho < 0x30 + 1024) return;
    u8 y = amarelo[marca >> 12 & 3];
    for (int quadro = 0; quadro < 2; quadro++) { // ultimo bloco da primeira linha: livre nos 493 icones
        u8 *p = arquivo + 0x30 + quadro * 512 + 3 * 32;
        for (int i = 0; i < 64; i++) {
            if (desenho[i] == '.') continue;
            u8 cor = desenho[i] == 'Y' ? y : 15;
            p[i / 2] = i & 1 ? (p[i / 2] & 0x0F) | cor << 4 : (p[i / 2] & 0xF0) | cor;
        }
    }
}
