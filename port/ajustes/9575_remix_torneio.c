// HGSS Remix: Torneio dos Lideres no Dojo de Saffron (gancho 9575; opcao leader_cup, desligada). Decidido pelo autor em 30/12/2026:
// o jogador escolhe 4 ou 8 batalhas, sem curar a equipe entre elas. Usa as revanches do Dojo (712 a 727), sempre com os
// niveis a mais do 9570, mesmo com as equipes dificeis desligadas. Nao grava nada no save.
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
#include "sound_chatot.h"
#include "unk_02062108.h"

#include "remix_torneio.inc"
#include "remix_conversa.inc"

enum { S_MENU = C_LIVRE, S_ESCOLHE, S_SORTEIA, S_LUTA, S_LUTOU };

// Do mais fraco ao mais forte, pela media dos niveis com o 9570. Blue e sempre a final.
#define LIDERES 15
static const struct { u16 id; const char *nome; } sLider[LIDERES + 1] = {
    { TRAINER_LEADER_FALKNER_FALKNER_2, "Falkner" },
    { TRAINER_LEADER_JASMINE_JASMINE_2, "Jasmine" },
    { TRAINER_LEADER_CLAIR_CLAIR_2, "Clair" },
    { TRAINER_LEADER_BUGSY_BUGSY_2, "Bugsy" },
    { TRAINER_LEADER_WHITNEY_2, "Whitney" },
    { TRAINER_LEADER_MORTY_MORTY_2, "Morty" },
    { TRAINER_LEADER_CHUCK_CHUCK_2, "Chuck" },
    { TRAINER_LEADER_LT_SURGE_LT__SURGE_2, "Lt. Surge" },
    { TRAINER_LEADER_PRYCE_PRYCE_2, "Pryce" },
    { TRAINER_LEADER_BROCK_BROCK_2, "Brock" },
    { TRAINER_LEADER_ERIKA_ERIKA_2, "Erika" },
    { TRAINER_LEADER_SABRINA_SABRINA_2, "Sabrina" },
    { TRAINER_LEADER_JANINE_JANINE_2, "Janine" },
    { TRAINER_LEADER_BLAINE_BLAINE_2, "Blaine" },
    { TRAINER_LEADER_MISTY_MISTY_2, "Misty" },
    { TRAINER_LEADER_BLUE_BLUE_2, "Blue" },
};

static u8 sEmLuta, sChave[8];

// Lido em EnemyTrainerSet_Init (trainer_data.c): no torneio, as equipes do 9570 valem sempre.
int RemixTorneioAtivo(void) {
    return sEmLuta;
}

// "Batalha 2 de 4: Morty!", com ou sem outra fala antes
static void Anuncia(Missao *e, const char *antes, const char *depois, int estado, const char *nao) {
    char n[2] = { 0, 0 };
    int k = 0;
    if (antes) k = Escreve(antes, e->texto, k, 512);
    k = Escreve("Batalha ", e->texto, k, 512);
    n[0] = '1' + e->passo;
    k = Escreve(n, e->texto, k, 512);
    k = Escreve(" de ", e->texto, k, 512);
    n[0] = '0' + e->total;
    k = Escreve(n, e->texto, k, 512);
    k = Escreve(": ", e->texto, k, 512);
    k = Escreve(sLider[sChave[e->passo]].nome, e->texto, k, 512);
    k = Escreve("!", e->texto, k, 512);
    if (depois) Escreve(depois, e->texto, k, 512);
    e->estado = C_ABRE;
    e->depois = estado;
    e->nao = nao;
}

static void AbreMenu(FieldSystem *fs, Missao *e) {
    static const WindowTemplate lugar = { .bgId = GF_BG_LYR_MAIN_3, .left = 20, .top = 11, .width = 11, .height = 6, .palette = 13, .baseTile = 0x01F5 }; // acaba antes da caixa de fala
    struct ListMenu2DTemplate t;
    u16 letras[24];
    LoadUserFrameGfx1(fs->bgConfig, GF_BG_LYR_MAIN_3, 0x3D9, 11, 0, HEAP_ID_FIELD1);
    memset(&t, 0, sizeof(t));
    t.items = ListMenuItems_New(3, HEAP_ID_FIELD1);
    for (int i = 0; i < 3; i++) {
        String *s = String_New(24, HEAP_ID_FIELD1);
        Escreve(sTexto[T_QUATRO + i], letras, 0, 24);
        CopyU16ArrayToString(s, letras);
        ListMenuItems_AddItem(t.items, s, i == 2 ? LIST_CANCEL : i);
        String_Delete(s);
    }
    t.window = AllocWindows(HEAP_ID_FIELD1, 1);
    t.itemsWide = 1;
    t.itemsHigh = 3;
    AddWindow(fs->bgConfig, t.window, &lugar);
    DrawFrameAndWindow1(t.window, TRUE, 0x3D9, 11);
    e->menu = Create2dMenu(&t, 0, HEAP_ID_FIELD1);
}

static BOOL Task_Torneio(TaskManager *tm) {
    FieldSystem *fs = TaskManager_GetFieldSystem(tm);
    Missao *e = TaskManager_GetEnvironment(tm);
    if (Conversa(tm, e)) return FALSE;
    switch (e->estado) {
    case S_MENU:
        Para(fs);
        AbreMenu(fs, e);
        e->estado = S_ESCOLHE;
        break;
    case S_ESCOLHE: {
        int r = Handle2dMenuInput_DeleteOnFinish(e->menu, HEAP_ID_FIELD1);
        if (r == LIST_NOTHING_CHOSEN) break;
        e->menu = NULL;
        if (r != 0 && r != 1) {
            Diz(e, sTexto[T_NAO], C_FIM);
            break;
        }
        e->total = r ? 8 : 4;
        e->estado = S_SORTEIA;
        break;
    }
    case S_SORTEIA: { // um de cada faixa, da mais fraca a mais forte, e Blue no fim
        int faixas = e->total - 1;
        for (int i = 0; i < faixas; i++) {
            int de = i * LIDERES / faixas, ate = (i + 1) * LIDERES / faixas;
            sChave[i] = de + MTRandom() % (u32)(ate - de);
        }
        sChave[faixas] = LIDERES;
        e->passo = 0;
        Anuncia(e, sTexto[T_COMECA], NULL, S_LUTA, NULL);
        break;
    }
    case S_LUTA:
        sEmLuta = TRUE;
        e->estado = S_LUTOU;
        SetupAndStartTrainerBattle(tm, sLider[sChave[e->passo]].id, 0, 0, 0, 0, HEAP_ID_FIELD2, &e->resposta);
        break;
    case S_LUTOU:
        sEmLuta = FALSE;
        if (!IsBattleResultWin(e->resposta)) { // derrota: o Centro Pokemon, como nas revanches do Dojo
            e->estado = C_FIM;
            CallTask_Blackout(tm);
            break;
        }
        PSPNativeMemLog("[TORNEIO] %d de %d", e->passo + 1, e->total);
        if (++e->passo == e->total) Diz(e, sTexto[T_CAMPEAO], C_FIM);
        else Anuncia(e, sTexto[T_VENCEU], sTexto[T_SEGUE], S_LUTA, sTexto[T_PAROU]);
        break;
    case C_FIM:
        Termina(fs, e);
        return TRUE;
    }
    return FALSE;
}

// A no mapa. TRUE = a conversa e nossa, e o jogo original nao recebe o botao.
BOOL RemixTorneioFala(FieldSystem *fs, u16 teclas) {
    LocalMapObject *o = NaFrente(fs, teclas);
    if (!o || fs->location->mapId != MAP_SAFFRON_FIGHTING_DOJO || MapObject_GetSpriteID(o) != SPRITE_GSFIGHTER) return FALSE;
    if (!P3DS_CfgInt("leader_cup", 0) || PlayerProfile_CountBadges(Save_PlayerData_GetProfile(fs->saveData)) < 16) return FALSE;
    Vira(fs, o);
    Diz(Comeca(fs, Task_Torneio), sTexto[T_OLA], S_MENU);
    return TRUE;
}
