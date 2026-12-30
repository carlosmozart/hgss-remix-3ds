// HGSS Remix: 19 treinadores novos na Rota 28, no Monte Prata e na Caverna Cerulean (gancho 9586; opcao veterans, desligada).
// Esperam o jogador falar com eles e aceitam uma luta por dia. Equipes, falas e lugares: veteranos.py.
// Nao gravam nada alem da marca do dia, que o jogo apaga sozinho; por isso ligar e desligar nao mexe no save.
#include "global.h"

#include "battle/battle_setup.h"
#include "constants/charcode.h"
#include "constants/events.h"
#include "constants/field/map_load.h"
#include "constants/flags.h"
#include "constants/items.h"
#include "constants/maps.h"
#include "constants/movements.h"
#include "constants/moves.h"
#include "constants/player_avatar.h"
#include "constants/scrcmd.h"
#include "constants/pokemon.h"
#include "constants/sndseq.h"
#include "constants/species.h"
#include "constants/sprites.h"
#include "constants/trainer_class.h"
#include "constants/trainers.h"

#include "blackout.h"
#include "dialog_box.h"
#include "encounter.h"
#include "field_system.h"
#include "launch_application.h"
#include "list_menu_2d.h"
#include "map_events_internal.h"
#include "map_object.h"
extern void sub_02060F78(LocalMapObject *object); // acerta a altura pelo chao
#include "math_util.h"
#include "party.h"
#include "player_data.h"
#include "pm_string.h"
#include "pokemon.h"
#include "render_window.h"
#include "save_arrays.h"
#include "save_vars_flags.h"
#include "system.h"
#include "task.h"
#include "text.h"
#include "unk_02005D10.h"
#include "unk_02054648.h"

extern int P3DS_CfgInt(const char *key, int def);
extern void PSPNativeMemLog(const char *fmt, ...);

typedef struct {
    u16 especie, item;
    u8 nivel, nature, ev[6]; // PS, Ataque, Defesa, Velocidade, Ataque Esp., Defesa Esp.
    u16 golpes[4];
} VetMon;
typedef struct {
    u16 mapa, x, z, sprite, base; // base: treinador da ROM que da a musica e o premio
    u8 classe, objeto, dir, n;
    const char *nome;
    const char *fala[3]; // desafio, derrota, depois
    VetMon mon[4];
} Veterano;

#include "remix_veteranos.inc"

#define QTD       ((int)(sizeof(sVeterano) / sizeof(sVeterano[0])))
#define OBJ_ID(i) (0xE8 + sVeterano[i].objeto) // por mapa; 0xC0 a 0xEF nao vao para o save (9585), e as missoes usam ate 0xE2
#define MARCA(i)  (0xB10 + (i))                // marcas do dia sem uso no jogo; 0xB00 e das missoes

enum { V_ABRE, V_ESPERA, V_SIMNAO, V_FECHA, V_LUTA, V_LUTOU, V_FIM };
typedef struct {
    int estado, depois;
    u8 quem, impressora, pergunta;
    u32 resposta;
    Window janela;
    String *fala;
    struct ListMenu2D *menu;
    u16 texto[256];
} VetConversa;

static const WindowTemplate sSimNao = { .bgId = GF_BG_LYR_MAIN_3, .left = 25, .top = 13, .width = 6, .height = 4, .palette = 13, .baseTile = 0x021F };
static u8 sOcupado, sEspera;
static u8 sEmLuta; // 1 + veterano, da montagem da batalha ate a volta ao mapa
static u16 sMapa;

// UTF-8 daqui para as letras do jogo
static void Escreve(const char *texto, u16 *out, int max) {
    const u8 *t = (const u8 *)texto;
    int n = 0;
    while (*t && n < max - 1) {
        u8 x = *t++;
        int r = CHAR_SPACE;
        if (x >= 'A' && x <= 'Z') r = CHAR_A + x - 'A';
        else if (x >= 'a' && x <= 'z') r = CHAR_a + x - 'a';
        else if (x >= '0' && x <= '9') r = CHAR_0 + x - '0';
        else if (x == 0xC3) r = 0x15F + (*t++ & 0x3F);
        else if (x == 0xE2) { // so a reticencia
            t += 2;
            r = CHAR_ELLIPSIS;
        } else if (x == '\n') r = CHAR_LF;
        else if (x == '\r') r = 0x25BC; // pagina nova
        else if (x == '!') r = CHAR_EXCL;
        else if (x == '?') r = CHAR_QMARK;
        else if (x == '.') r = CHAR_PERIOD;
        else if (x == ',') r = CHAR_COMMA;
        else if (x == '-') r = CHAR_HYPHEN;
        out[n++] = (u16)r;
    }
    out[n] = EOS;
}

static BOOL LutouHoje(FieldSystem *fs, int i) {
    return Save_VarsFlags_CheckFlagInArray(Save_VarsFlags_Get(fs->saveData), MARCA(i));
}

static BOOL Ligado(FieldSystem *fs) {
    return P3DS_CfgInt("veterans", 0) && Save_VarsFlags_CheckFlagInArray(Save_VarsFlags_Get(fs->saveData), FLAG_GAME_CLEAR);
}

// Chamado no fim de EnemyTrainerSet_Init (trainer_data.c).
void RemixLutaVeterano(BattleSetup *luta, enum HeapID heapID) {
    if (!sEmLuta) return;
    const Veterano *v = &sVeterano[sEmLuta - 1];
    Pokemon *mon = AllocMonZeroed(heapID);
    Escreve(v->nome, luta->trainer[BATTLER_ENEMY].name, 8);
    luta->trainer[BATTLER_ENEMY].data.trainerClass = v->classe;
    luta->trainer[BATTLER_ENEMY].data.npoke = v->n;
    luta->trainer[BATTLER_ENEMY].data.aiFlags = 7;
    for (int k = 0; k < 4; k++) luta->trainer[BATTLER_ENEMY].data.items[k] = ITEM_NONE;
    Party_InitWithMaxSize(luta->party[BATTLER_ENEMY], PARTY_SIZE);
    for (int i = 0; i < v->n; i++) {
        const VetMon *m = &v->mon[i];
        u32 pid, x;
        do pid = MTRandom();
        while (GetNatureFromPersonality(pid) != m->nature);
        CreateMon(mon, m->especie, m->nivel, 31, TRUE, pid, OT_ID_RANDOM_NO_SHINY, 0);
        for (int k = 0; k < 6; k++) {
            x = m->ev[k];
            SetMonData(mon, MON_DATA_HP_EV + k, &x);
        }
        for (int k = 0; k < 4; k++) MonSetMoveInSlot(mon, m->golpes[k], k);
        x = m->item;
        SetMonData(mon, MON_DATA_HELD_ITEM, &x);
        CalcMonLevelAndStats(mon);
        x = GetMonData(mon, MON_DATA_MAX_HP, NULL);
        SetMonData(mon, MON_DATA_HP, &x);
        Party_AddMon(luta->party[BATTLER_ENEMY], mon);
    }
    Heap_Free(mon);
}

// Chamado no inicio de GetTrainerMessageByIdPair (trainer_data.c): a fala da derrota e a do veterano, e nao a do treinador de base.
BOOL RemixFalaVeterano(u32 qual, String *str) {
    u16 t[128];
    if (!sEmLuta || qual != TRMSG_LOSE) return FALSE;
    Escreve(sVeterano[sEmLuta - 1].fala[1], t, 128);
    CopyU16ArrayToString(str, t);
    return TRUE;
}

static void Diz(VetConversa *e, const char *texto, int depois) {
    Escreve(texto, e->texto, 256);
    e->estado = V_ABRE;
    e->depois = depois;
    e->pergunta = FALSE;
}

static BOOL Task_Veterano(TaskManager *tm) {
    FieldSystem *fs = TaskManager_GetFieldSystem(tm);
    VetConversa *e = TaskManager_GetEnvironment(tm);
    Options *opcoes = Save_PlayerData_GetOptionsAddr(fs->saveData);
    switch (e->estado) {
    case V_ABRE:
        fs->textbox_open = TRUE;
        MapObjectManager_PauseAllMovement(fs->mapObjectManager);
        InitWindow(&e->janela);
        DialogBox_AddWindowToLayer3(fs->bgConfig, &e->janela, GF_BG_LYR_MAIN_3);
        DialogBox_LoadFrame(&e->janela, opcoes);
        e->fala = String_New(256, HEAP_ID_FIELD2);
        CopyU16ArrayToString(e->fala, e->texto);
        e->impressora = DialogBox_PrintMessage(&e->janela, e->fala, opcoes, TRUE);
        e->estado = V_ESPERA;
        break;
    case V_ESPERA:
        if (!DialogBox_IsPrintFinished(e->impressora)) break;
        if (e->pergunta) {
            LoadUserFrameGfx1(fs->bgConfig, GF_BG_LYR_MAIN_3, 0x3D9, 11, 0, HEAP_ID_FIELD1);
            e->menu = Std_CreateYesNoMenu(fs->bgConfig, &sSimNao, 0x3D9, 11, HEAP_ID_FIELD1);
            e->estado = V_SIMNAO;
        } else if ((gSystem.newKeys & (PAD_BUTTON_A | PAD_BUTTON_B)) || (gSystem.simulatedInputs & PAD_BUTTON_A)) {
            e->estado = V_FECHA;
        }
        break;
    case V_SIMNAO: {
        int r = Handle2dMenuInput_DeleteOnFinish(e->menu, HEAP_ID_FIELD1);
        if (r == LIST_NOTHING_CHOSEN) break;
        e->menu = NULL;
        e->resposta = r;
        e->estado = V_FECHA;
        break;
    }
    case V_FECHA:
        ClearFrameAndWindow2(&e->janela, 0);
        RemoveWindow(&e->janela);
        String_Delete(e->fala);
        e->fala = NULL;
        e->estado = e->depois;
        if (e->pergunta && e->resposta) Diz(e, sRecusa, V_FIM);
        break;
    case V_LUTA:
        sEmLuta = e->quem + 1;
        e->estado = V_LUTOU;
        SetupAndStartTrainerBattle(tm, sVeterano[e->quem].base, 0, 0, 0, 0, HEAP_ID_FIELD2, &e->resposta);
        break;
    case V_LUTOU:
        sEmLuta = 0;
        if (!IsBattleResultWin(e->resposta)) { // derrota: o Centro Pokemon, como nas batalhas do original
            e->estado = V_FIM;
            CallTask_Blackout(tm);
            break;
        }
        Save_VarsFlags_SetFlagInArray(Save_VarsFlags_Get(fs->saveData), MARCA(e->quem));
        PSPNativeMemLog("[VETERANOS] %d vencido hoje", e->quem);
        Diz(e, sVeterano[e->quem].fala[2], V_FIM);
        break;
    case V_FIM:
        fs->textbox_open = FALSE;
        MapObjectManager_UnpauseAllMovement(fs->mapObjectManager);
        sOcupado = FALSE;
        Heap_Free(e);
        return TRUE;
    }
    return FALSE;
}

// Todo quadro no mapa: poe quem falta, como as missoes (9585). O jogo original os tira sozinho quando o mapa muda.
void RemixVeteranosPasso(FieldSystem *fs) {
    if (!fs || !fs->location || !fs->mapObjectManager) return;
    if (sMapa != fs->location->mapId) {
        sMapa = fs->location->mapId;
        sEspera = 0;
    }
    if (!fs->runningFieldMap || fs->processManager->isPaused || sOcupado || !fs->saveData || !fs->playerAvatar) return;
    if (fs->mapLoadType != MAP_LOAD_TYPE_OVERWORLD) return;
    if (sEspera < 2) {
        sEspera++;
        return;
    }
    for (int i = 0; i < QTD; i++) {
        const Veterano *v = &sVeterano[i];
        if (v->mapa != sMapa) continue;
        if (!Ligado(fs)) return;
        int dx = (int)PlayerAvatar_GetXCoord(fs->playerAvatar) - v->x, dz = (int)PlayerAvatar_GetZCoord(fs->playerAvatar) - v->z;
        if (dx * dx + dz * dz > 24 * 24 || (!dx && !dz)) continue;
        if (dx * dx + dz * dz <= 2 && (gSystem.heldKeys & (PAD_KEY_UP | PAD_KEY_DOWN | PAD_KEY_LEFT | PAD_KEY_RIGHT))) continue; // pode estar entrando ali agora
        LocalMapObject *o = MapObjectManager_GetFirstActiveObjectByID(fs->mapObjectManager, OBJ_ID(i));
        if (o) {
            if (MapObject_GetFlagsBitsMask(o, MAPOBJECTFLAG_UNK12)) sub_02060F78(o); // o chao pode carregar depois
            continue;
        }
        LocalMapObject *ali = MapObjectManager_GetFirstObjectWithXAndZ(fs->mapObjectManager, v->x, v->z, TRUE);
        if (ali && MapObject_GetID(ali) != obj_partner_poke) continue;
        ObjectEvent ev;
        memset(&ev, 0, sizeof(ev));
        ev.id = OBJ_ID(i);
        ev.spriteId = v->sprite;
        ev.movement = v->dir;
        ev.facingDirection = v->dir;
        ev.x = v->x;
        ev.z = v->z;
        o = MapObject_CreateFromObjectEventWithId(fs->mapObjectManager, OBJ_ID(i), 1, sMapa, &ev);
        if (o) {
            VecFx32 lugar;
            MapObject_CopyPositionVector(o, &lugar);
            lugar.y = MapObject_GetPositionVectorYCoord(PlayerAvatar_GetMapObject(fs->playerAvatar));
            MapObject_SetPositionVector(o, &lugar);
            sub_02060F78(o);
            MapObject_SetVisible(o, FALSE); // nome trocado na decompilacao: FALSE mostra
            PSPNativeMemLog("[VETERANOS] %d no mapa %d em %d,%d", i, (int)sMapa, (int)v->x, (int)v->z);
        }
    }
}

// A no mapa. TRUE = a conversa e nossa, e o jogo original nao recebe o botao.
BOOL RemixVeteranosFala(FieldSystem *fs, u16 teclas) {
    if (!(teclas & PAD_BUTTON_A) || !fs || !fs->saveData || !fs->location || !fs->playerAvatar || !fs->mapObjectManager || sOcupado) return FALSE;
    if (!FieldSystem_IsPlayerMovementAllowed(fs) || fs->mapLoadType != MAP_LOAD_TYPE_OVERWORLD) return FALSE;
    u32 ms = PlayerAvatar_GetPlayerMoveState(fs->playerAvatar);
    if (ms != PLAYER_MOVE_STATE_END && ms != PLAYER_MOVE_STATE_NONE) return FALSE;
    int dir = (int)PlayerAvatar_GetFacingDirection(fs->playerAvatar);
    int x = (int)PlayerAvatar_GetXCoord(fs->playerAvatar) + (dir == 3) - (dir == 2);
    int z = (int)PlayerAvatar_GetZCoord(fs->playerAvatar) + (dir == 1) - (dir == 0);
    for (int i = 0; i < QTD; i++) {
        if (sVeterano[i].mapa != fs->location->mapId || sVeterano[i].x != x || sVeterano[i].z != z || !Ligado(fs)) continue;
        LocalMapObject *o = MapObjectManager_GetFirstActiveObjectByID(fs->mapObjectManager, OBJ_ID(i));
        if (!o) continue;
        MapObject_SetFacingDirection(o, dir ^ 1);
        VetConversa *e = Heap_Alloc(HEAP_ID_FIELD2, sizeof(VetConversa));
        memset(e, 0, sizeof(VetConversa));
        e->quem = i;
        if (LutouHoje(fs, i)) {
            Diz(e, sVeterano[i].fala[2], V_FIM);
        } else {
            Diz(e, sVeterano[i].fala[0], V_LUTA);
            e->pergunta = TRUE;
        }
        sOcupado = TRUE;
        PlaySE(SEQ_SE_DP_SELECT);
        FieldSystem_CreateTask(fs, Task_Veterano, e);
        return TRUE;
    }
    return FALSE;
}
