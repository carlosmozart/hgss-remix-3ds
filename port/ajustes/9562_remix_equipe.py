#!/usr/bin/env python3
"""Remix 9562: tela da equipe. RELEMBRAR e APELIDO no menu do Pokemon, TROCAR no menu do item, Y para curar a equipe e
escolha de quantos Doces Raros ou vitaminas usar. O port ja tinha a volta do Relembrador (gancho 0123, saida 0xA0).
O codigo comum fica em 9562_remix_equipe.c. Roda na decompilacao preparada ($C). Pode rodar de novo."""
import shutil
import sys
from pathlib import Path

shutil.copyfile(Path(__file__).with_name('9562_remix_equipe.c'), 'src/remix_equipe.c')
CFG = 'extern int P3DS_CfgInt(const char *key, int def);\n'


def aplicar(caminho, include, decl, trocas):
    s = open(caminho).read()
    if 'REMIX 9562' in s:
        return
    for t in [(include, include + '// REMIX 9562\n' + decl)] + trocas:
        velho, novo, vezes = (*t, 1)[:3]
        if s.count(velho) != vezes:
            sys.exit(f'9562: {caminho}: esperava {vezes}, achei {s.count(velho)}: {velho[:90]!r}')
        s = s.replace(velho, novo)
    open(caminho, 'w').write(s)
    print('9562: alterado', caminho)


# saidas novas da tela da equipe (o port usa 0xA0 e 0xA1): 0xA2 apelido, 0xA3 curar
aplicar('src/party_menu_list_items.c', '#include "unk_02005D10.h"\n', '''extern int P3DS_CfgInt(const char *key, int def);
extern void RemixParaJogo(const char *t, String *saida);
BOOL gRemixTrocaItem; // a escolha do segundo Pokemon e para trocar o item, nao a posicao
static void PartyMonContextMenuAction_Switch(PartyMenu *partyMenu, int *pState);

static void RemixSair(PartyMenu *partyMenu, int *pState, int acao) {
    PartyMenu_DeleteContextMenuAndList(partyMenu);
    PartyMenu_DisableMainScreenBlend_AfterYesNo();
    partyMenu->args->selectedAction = acao;
    *pState = PARTY_MENU_STATE_BEGIN_EXIT;
}

static void RemixAcaoRelembrar(PartyMenu *partyMenu, int *pState) {
    RemixSair(partyMenu, pState, 0xA0);
}

static void RemixAcaoApelido(PartyMenu *partyMenu, int *pState) {
    RemixSair(partyMenu, pState, 0xA2);
}

static void RemixAcaoTrocar(PartyMenu *partyMenu, int *pState) {
    sub_0200E5D4(&partyMenu->windows[PARTY_MENU_WINDOW_ID_35], TRUE);
    ClearWindowTilemapAndScheduleTransfer(&partyMenu->windows[PARTY_MENU_WINDOW_ID_35]);
    PartyMonContextMenuAction_Switch(partyMenu, pState);
    gRemixTrocaItem = TRUE;
}
''', [
    ('    [PARTY_MON_CONTEXT_MENU_MAX] = LIST_CANCEL,\n',
     '    [PARTY_MON_CONTEXT_MENU_MAX] = LIST_CANCEL,\n    [PARTY_MON_CONTEXT_MENU_MAX + 1] = (u32)RemixAcaoRelembrar,\n    [PARTY_MON_CONTEXT_MENU_MAX + 2] = (u32)RemixAcaoApelido,\n'),
    ('    partyMenu->secondCursorActive = 1;\n    partyMenu->softboiledDonorSlot = partyMenu->partyMonIndex;\n    thunk_Sprite_SetPaletteOverride(partyMenu->sprites[PARTY_MENU_SPRITE_ID_CURSOR], 0);\n\n    s16 x, y;\n',
     '    gRemixTrocaItem = FALSE;\n    partyMenu->secondCursorActive = 1;\n    partyMenu->softboiledDonorSlot = partyMenu->partyMonIndex;\n    thunk_Sprite_SetPaletteOverride(partyMenu->sprites[PARTY_MENU_SPRITE_ID_CURSOR], 0);\n\n    s16 x, y;\n'),
    ('    partyMenu->listMenuItems = ListMenuItems_New(3, HEAP_ID_PARTY_MENU);\n    ListMenuItems_AddItem(partyMenu->listMenuItems, partyMenu->contextMenuStrings[PARTY_MON_CONTEXT_MENU_GIVE], GetPartyMenuContextMenuActionFunc(PARTY_MON_CONTEXT_MENU_GIVE));\n    ListMenuItems_AddItem(partyMenu->listMenuItems, partyMenu->contextMenuStrings[PARTY_MON_CONTEXT_MENU_TAKE], GetPartyMenuContextMenuActionFunc(PARTY_MON_CONTEXT_MENU_TAKE));\n',
     '    BOOL trocar = P3DS_CfgInt("swap_items", 0) && Party_GetCount(partyMenu->args->party) > 1;\n'
     '    partyMenu->listMenuItems = ListMenuItems_New(3 + trocar, HEAP_ID_PARTY_MENU);\n    ListMenuItems_AddItem(partyMenu->listMenuItems, partyMenu->contextMenuStrings[PARTY_MON_CONTEXT_MENU_GIVE], GetPartyMenuContextMenuActionFunc(PARTY_MON_CONTEXT_MENU_GIVE));\n    ListMenuItems_AddItem(partyMenu->listMenuItems, partyMenu->contextMenuStrings[PARTY_MON_CONTEXT_MENU_TAKE], GetPartyMenuContextMenuActionFunc(PARTY_MON_CONTEXT_MENU_TAKE));\n'
     '    if (trocar) {\n        String *nome = partyMenu->contextMenuStrings[PARTY_MON_CONTEXT_MENU_NUM_STRINGS - 1]; // refeito a cada menu principal\n'
     '        RemixParaJogo("TROCAR", nome);\n        ListMenuItems_AddItem(partyMenu->listMenuItems, nome, (u32)RemixAcaoTrocar);\n    }\n'),
])
s = open('src/party_menu_list_items.c').read()
i = s.index('static void PartyMonContextMenuAction_Item(PartyMenu *partyMenu, int *pState) {')
if '3 + trocar;' not in s:
    f = s.index('\n}\n', i)
    corpo = s[i:f]
    if corpo.count('template.numItems = 3;') != 1:
        sys.exit('9562: menu do item: numero de linhas nao encontrado')
    s = s[:i] + corpo.replace('template.numItems = 3;', 'template.numItems = 3 + trocar;') + s[f:]
    open('src/party_menu_list_items.c', 'w').write(s)

aplicar('src/party_menu.c', '#include "vram_transfer_manager.h"\n', '''extern int P3DS_CfgInt(const char *key, int def);
extern void RemixParaJogo(const char *t, String *saida);
extern int RemixNumero(char *out, int v);
extern BOOL gRemixTrocaItem;
extern int gRemixRestam;
extern u16 gRemixAntes[6];
extern BOOL RemixTrocaItens(Party *equipe, int a, int b);
extern BOOL RemixPodeApelido(Pokemon *mon);
extern BOOL RemixEquipePrecisaCura(Party *equipe);
extern int RemixQuantosPode(Bag *bag, Pokemon *mon, u16 item, enum HeapID heapID);
static int PartyMenu_HandleUseItemOnMon(PartyMenu *partyMenu);
''', [
    # RELEMBRAR e APELIDO ocupam os lugares dos golpes de campo (quatro)
    ('            { // SS3DS 0115 hm_free: HM field moves usable right now, even when this Pokemon does not know them.\n',
     '''            if (P3DS_CfgInt("relearn", 0) && fieldMoveIndex < MAX_MON_MOVES) {
                u16 *golpes = MoveRelearner_GetEligibleLevelUpMoves(pokemon, HEAP_ID_PARTY_MENU);
                if (MoveRelearner_IsValidMove(golpes)) {
                    RemixParaJogo("RELEMBRAR", partyMenu->contextMenuStrings[PARTY_MON_CONTEXT_MENU_FIELD_MOVES_BEGIN + fieldMoveIndex]);
                    buf[count++] = PARTY_MON_CONTEXT_MENU_MAX + 1;
                    ++fieldMoveIndex;
                }
                Heap_Free(golpes);
            }
            if (fieldMoveIndex < MAX_MON_MOVES && RemixPodeApelido(pokemon)) {
                RemixParaJogo("APELIDO", partyMenu->contextMenuStrings[PARTY_MON_CONTEXT_MENU_FIELD_MOVES_BEGIN + fieldMoveIndex]);
                buf[count++] = PARTY_MON_CONTEXT_MENU_MAX + 2;
                ++fieldMoveIndex;
            }
            { // SS3DS 0115 hm_free: HM field moves usable right now, even when this Pokemon does not know them.
'''),
    ('                sub_0207FC1C(partyMenu);\n                return 0;\n',
     '                if (RemixTrocar(partyMenu)) {\n                    return 3;\n                }\n                sub_0207FC1C(partyMenu);\n                return 0;\n', 2),
    ('static u8 sub_0207B600(PartyMenu *partyMenu) {\n', '''static BOOL RemixTrocar(PartyMenu *partyMenu) {
    if (!gRemixTrocaItem) {
        return FALSE;
    }
    int a = partyMenu->softboiledDonorSlot, b = partyMenu->partyMonIndex;
    if (RemixTrocaItens(partyMenu->args->party, a, b)) {
        PlaySE(SEQ_SE_DP_KON);
    }
    partyMenu->monsDrawState[a].heldItem = GetMonData(Party_GetMonByIndex(partyMenu->args->party, a), MON_DATA_HELD_ITEM, NULL);
    partyMenu->monsDrawState[b].heldItem = GetMonData(Party_GetMonByIndex(partyMenu->args->party, b), MON_DATA_HELD_ITEM, NULL);
    PartyMenu_DrawMonHeldItemIcon(partyMenu, a, partyMenu->monsDrawState[a].heldItem);
    PartyMenu_DrawMonHeldItemIcon(partyMenu, b, partyMenu->monsDrawState[b].heldItem);
    sub_0207FBC8(partyMenu);
    return TRUE;
}

static u8 sub_0207B600(PartyMenu *partyMenu) {
'''),
    # Y: curar a equipe
    ('        int ss3dsQol = SS3DS_PartyQol(partyMenu); // SS3DS 0123\n',
     '        int ss3dsQol = SS3DS_PartyQol(partyMenu); // SS3DS 0123\n        if (ss3dsQol == 0) ss3dsQol = RemixCura(partyMenu);\n'),
    ('static int PartyMenu_Subtask_MainNormal(PartyMenu *partyMenu) {\n', '''static int RemixCura(PartyMenu *partyMenu) {
    static u8 avisado, armado;
    if (partyMenu->args->context != PARTY_MENU_CONTEXT_0 || !P3DS_CfgInt("party_heal", 1)) {
        return 0;
    }
    if (!avisado && RemixEquipePrecisaCura(partyMenu->args->party)) {
        avisado = 1;
        P3DS_Toast("Y: curar a equipe");
    }
    if (armado) armado--;
    if (!(gSystem.newKeys & PAD_BUTTON_Y)) {
        return 0;
    }
    if (!RemixEquipePrecisaCura(partyMenu->args->party)) {
        P3DS_Toast("Ningu\\351m precisa de cura");
        return 0;
    }
    if (!armado) {
        armado = 120;
        P3DS_Toast("Y de novo: usar rem\\351dios");
        return 0;
    }
    armado = 0;
    avisado = 1;
    partyMenu->args->selectedAction = 0xA3;
    return PARTY_MENU_STATE_BEGIN_EXIT;
}

static int PartyMenu_Subtask_MainNormal(PartyMenu *partyMenu) {
'''),
    # usar varios de uma vez
    ('static int PartyMenu_HandleUseItemOnMon(PartyMenu *partyMenu) {\n', '''static BOOL sRemixEscolhido;
static u8 sRemixQuantos, sRemixMaximo;

static void RemixMostraQuantos(PartyMenu *partyMenu, BOOL moldura) {
    char t[64];
    const char *a = "Usar quantos? ", *b = " de ", *c = "\\nCima e baixo: 1. Lados: 10.";
    int n = 0;
    while (*a) t[n++] = *a++;
    n += RemixNumero(t + n, sRemixQuantos);
    while (*b) t[n++] = *b++;
    n += RemixNumero(t + n, sRemixMaximo);
    while (*c) t[n++] = *c++;
    t[n] = 0;
    RemixParaJogo(t, partyMenu->formattedStrBuf);
    Window *janela = &partyMenu->windows[PARTY_MENU_WINDOW_ID_34];
    if (moldura) DrawFrameAndWindow2(janela, TRUE, 0x02A, 15);
    FillWindowPixelBuffer(janela, 15);
    AddTextPrinterParameterized(janela, 1, partyMenu->formattedStrBuf, 0, 0, TEXT_SPEED_NOTRANSFER, NULL);
    ScheduleWindowCopyToVram(janela);
}

static int RemixEscolheQuantos(PartyMenu *partyMenu) {
    int n = sRemixQuantos, max = sRemixMaximo;
    if (gSystem.newAndRepeatedKeys & PAD_KEY_UP) n = n == max ? 1 : n + 1;
    else if (gSystem.newAndRepeatedKeys & PAD_KEY_DOWN) n = n == 1 ? max : n - 1;
    else if (gSystem.newAndRepeatedKeys & PAD_KEY_RIGHT) n = n + 10 > max ? max : n + 10;
    else if (gSystem.newAndRepeatedKeys & PAD_KEY_LEFT) n = n <= 10 ? 1 : n - 10;
    if (n != sRemixQuantos) {
        sRemixQuantos = n;
        PlaySE(SEQ_SE_DP_SELECT);
        RemixMostraQuantos(partyMenu, FALSE);
    } else if (gSystem.newKeys & PAD_BUTTON_B) {
        PlaySE(SEQ_SE_GS_GEARCANCEL);
        partyMenu->args->selectedAction = PARTY_MENU_ACTION_RETURN_0;
        return PARTY_MENU_STATE_BEGIN_EXIT;
    } else if ((gSystem.newKeys & PAD_BUTTON_A) || System_GetTouchNew()) {
        Pokemon *mon = Party_GetMonByIndex(partyMenu->args->party, partyMenu->partyMonIndex);
        PlaySE(SEQ_SE_DP_SELECT);
        if (partyMenu->args->itemId == ITEM_RARE_CANDY) {
            static const u8 dado[6] = { MON_DATA_MAX_HP, MON_DATA_ATK, MON_DATA_DEF, MON_DATA_SP_ATK, MON_DATA_SP_DEF, MON_DATA_SPEED };
            for (int i = 0; i < 6; i++) gRemixAntes[i] = GetMonData(mon, dado[i], NULL);
            gRemixRestam = n - 1;
        } else {
            for (int i = 1; i < n; i++) {
                UseItemOnMonInParty(partyMenu->args->party, partyMenu->args->itemId, partyMenu->partyMonIndex, 0, 0, HEAP_ID_PARTY_MENU);
            }
            if (n > 1) Bag_TakeItem(partyMenu->args->bag, partyMenu->args->itemId, n - 1, HEAP_ID_PARTY_MENU);
        }
        sRemixEscolhido = TRUE;
        return PartyMenu_HandleUseItemOnMon(partyMenu);
    }
    return PARTY_MENU_STATE_ITEM_USE_CB;
}

static int PartyMenu_HandleUseItemOnMon(PartyMenu *partyMenu) {
'''),
    ('        Bag_TakeItem(partyMenu->args->bag, partyMenu->args->itemId, 1, HEAP_ID_PARTY_MENU);\n        if (GetItemAttr_PreloadedItemData(itemData, ITEMATTR_EVOLVE)) {\n',
     '''        if (!sRemixEscolhido) {
            int pode = RemixQuantosPode(partyMenu->args->bag, Party_GetMonByIndex(partyMenu->args->party, partyMenu->partyMonIndex), partyMenu->args->itemId, HEAP_ID_PARTY_MENU);
            gRemixRestam = 0;
            gRemixAntes[0] = 0;
            if (pode > 1) {
                Heap_Free(itemData);
                sRemixQuantos = 1;
                sRemixMaximo = pode;
                RemixMostraQuantos(partyMenu, TRUE);
                partyMenu->itemUseCallback = RemixEscolheQuantos;
                return PARTY_MENU_STATE_ITEM_USE_CB;
            }
        }
        sRemixEscolhido = FALSE;
        Bag_TakeItem(partyMenu->args->bag, partyMenu->args->itemId, 1, HEAP_ID_PARTY_MENU);
        if (GetItemAttr_PreloadedItemData(itemData, ITEMATTR_EVOLVE)) {
'''),
])

# Doces Raros em sequencia: um nivel de cada vez, para nao perder golpes; a tabela de atributos so aparece no ultimo
aplicar('src/party_menu_items.c', '#include "use_item_on_mon.h"\n', 'int gRemixRestam;\nu16 gRemixAntes[6];\n', [
    ('    String *string = NewString_ReadMsgData(partyMenu->msgData, msg_0300_00177);\n',
     '''    if (gRemixRestam > 0) {
        partyMenu->args->levelUpMoveSearchState = 0;
        partyMenu->itemUseCallback = PartyMenu_ItemUseFunc_LevelUpLearnMovesLoop;
        partyMenu->levelUpLearnMovesLoopState = 3;
        return PARTY_MENU_STATE_ITEM_USE_CB;
    }
    if (gRemixAntes[0]) {
        for (int i = 0; i < 6; i++) {
            partyMenu->levelUpStatsTmp[i] = gRemixAntes[i];
        }
        gRemixAntes[0] = 0;
    }
    String *string = NewString_ReadMsgData(partyMenu->msgData, msg_0300_00177);
'''),
    ('    case 6:\n        mon = Party_GetMonByIndex(partyMenu->args->party, partyMenu->partyMonIndex);\n',
     '''    case 6:
        mon = Party_GetMonByIndex(partyMenu->args->party, partyMenu->partyMonIndex);
        if (gRemixRestam > 0) {
            gRemixRestam--;
            if (CanUseItemOnPokemon(mon, ITEM_RARE_CANDY, 0, HEAP_ID_PARTY_MENU) && Bag_TakeItem(partyMenu->args->bag, ITEM_RARE_CANDY, 1, HEAP_ID_PARTY_MENU)) {
                partyMenu->args->itemId = ITEM_RARE_CANDY;
                partyMenu->itemUseCallback = PartyMenu_ItemUseFunc_LevelUp;
                break;
            }
            gRemixRestam = 0;
        }
'''),
])

aplicar('src/start_menu.c', '#include "unk_02092BE8.h"\n', '''#include "naming_screen.h"
#include "party.h"
extern void RemixCurarEquipe(Party *equipe);
static u8 sRemixSlot;
static BOOL RemixVoltaApelido(TaskManager *taskManager);
''', [
    ('    case PARTY_MENU_ACTION_RETURN_10:\n', '''    case 0xA2: { // apelido
        Pokemon *mon = Party_GetMonByIndex(SaveArray_Party_Get(fieldSystem->saveData), partyMenuArgs->partySlot);
        NamingScreenArgs *nome = NamingScreen_CreateArgs(HEAP_ID_FIELD2, NAME_SCREEN_POKEMON, GetMonData(mon, MON_DATA_SPECIES, NULL), 10, Save_PlayerData_GetOptionsAddr(fieldSystem->saveData), &fieldSystem->menuInputState);
        nome->monGender = GetMonData(mon, MON_DATA_GENDER, NULL);
        nome->monForm = GetMonData(mon, MON_DATA_FORM, NULL);
        sRemixSlot = partyMenuArgs->partySlot;
        FieldSystem_LaunchApplication(fieldSystem, &gOverlayTemplate_NamingScreen, nome);
        startMenu->exitTaskEnvironment = nome;
        StartMenu_SetExitTaskFunc(startMenu, RemixVoltaApelido);
        break;
    }
    case 0xA3: // curar a equipe
        RemixCurarEquipe(SaveArray_Party_Get(fieldSystem->saveData));
        startMenu->exitTaskEnvironment = PartyMenu_LaunchApp_Unk1(fieldSystem, &startMenu->fieldMoveCheckData, partyMenuArgs->partySlot < 6 ? partyMenuArgs->partySlot : 0);
        StartMenu_SetExitTaskFunc(startMenu, Task_StartMenu_HandleReturn_Pokemon);
        break;
    case PARTY_MENU_ACTION_RETURN_10:
'''),
    ('/* SS3DS 0123: the Move Reminder / tutor app ended; reopen the Pokemon menu on the same slot. */\n', '''static BOOL RemixVoltaApelido(TaskManager *taskManager) {
    FieldSystem *fieldSystem = TaskManager_GetFieldSystem(taskManager);
    StartMenuTaskData *startMenu = (StartMenuTaskData *)TaskManager_GetEnvironment(taskManager);
    NamingScreenArgs *nome = (NamingScreenArgs *)startMenu->exitTaskEnvironment;
    if (!nome->noInput) {
        SetMonData(Party_GetMonByIndex(SaveArray_Party_Get(fieldSystem->saveData), sRemixSlot), MON_DATA_NICKNAME_STRING_AND_FLAG, nome->nameInputString);
    }
    NamingScreen_DeleteArgs(nome);
    startMenu->exitTaskEnvironment = PartyMenu_LaunchApp_Unk1(fieldSystem, &startMenu->fieldMoveCheckData, sRemixSlot);
    StartMenu_SetExitTaskFunc(startMenu, Task_StartMenu_HandleReturn_Pokemon);
    return FALSE;
}

/* SS3DS 0123: the Move Reminder / tutor app ended; reopen the Pokemon menu on the same slot. */
'''),
])

# Relembrar com os golpes das formas anteriores (opcao em 2): a tabela junta as listas, sem repetir
aplicar('src/move_relearner.c', '#include "pokemon.h"\n', 'extern int RemixFormasAnteriores(u16 especie, u16 *saida, enum HeapID heapID);\n', [
    ('    u16 *returnTable = Heap_Alloc(heapID, LEVEL_UP_LEARNSET_MAX * 2);\n\n    LoadLevelUpLearnset_HandleAlternateForm(species, form, tableFromFile);\n\n    for (u8 i = 0, j, k = 0; i < LEVEL_UP_LEARNSET_MAX; i++) {\n',
     '    u16 *returnTable = Heap_Alloc(heapID, (LEVEL_UP_LEARNSET_MAX * 3 + 1) * 2);\n    u16 familia[3];\n    int formas = RemixFormasAnteriores(species, familia, heapID);\n    u8 k = 0;\n\n'
     '    // a propria especie primeiro; Caminho devolve a mais recente antes\n    for (int f = -1; f < formas; f++) {\n    LoadLevelUpLearnset_HandleAlternateForm(f < 0 ? species : familia[f], f < 0 ? form : 0, tableFromFile);\n\n    for (u8 i = 0, j; i < LEVEL_UP_LEARNSET_MAX; i++) {\n'),
    ('    Heap_Free(tableFromFile);\n    return returnTable;\n', '    }\n    Heap_Free(tableFromFile);\n    return returnTable;\n'),
])
