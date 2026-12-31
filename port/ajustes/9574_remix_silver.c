// HGSS Remix: despedida do Silver, em New Bark (gancho 9574; opcao silver_farewell, desligada). Falas e equipe aprovadas em 30/12/2026.
// Depois da primeira vitoria sobre o Red, ele espera ao lado do laboratorio. Vencido, entra pela porta e nao volta.
// As revanches da semana, na Toca do Dragao e no Planalto, continuam como no original.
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
#include "constants/vars.h"
#include "sound_chatot.h"
#include "sys_vars.h"
#include "unk_02062108.h"

#include "remix_silver.inc"
#include "remix_conversa.inc"

// Marca do save sem uso em roteiro nem no codigo; 0x40 a 0x58 sao do 9585.
#define MARCA_FIM 0x59
#define OBJ_ID    0xE3 // 0xC0 a 0xEF nao vao para o save (9585); as missoes usam ate 0xE2, e os veteranos, de 0xE8 em diante
#define X         681  // saida do corredor da janela, a tres passos da porta (684,393)
#define Z         394

enum { S_CONTA = C_LIVRE, S_DESAFIA, S_LUTA, S_LUTOU, S_ADEUS, S_ANDA, S_ANDANDO, S_SUMIU };

#define FISICO   { 4, 252, 0, 252, 0, 0 }
#define ESPECIAL { 4, 0, 0, 252, 252, 0 }
#define TANQUE   { 252, 0, 4, 0, 252, 0 }
static const MisMon sTime[5] = {
    { SPECIES_WEAVILE, ITEM_FOCUS_SASH, 82, NATURE_JOLLY, FISICO, { MOVE_SWORDS_DANCE, MOVE_ICE_PUNCH, MOVE_NIGHT_SLASH, MOVE_ICE_SHARD } },
    { SPECIES_CROBAT, ITEM_SHARP_BEAK, 82, NATURE_JOLLY, FISICO, { MOVE_BRAVE_BIRD, MOVE_CROSS_POISON, MOVE_U_TURN, MOVE_HYPNOSIS } },
    { SPECIES_MAGNEZONE, ITEM_MAGNET, 82, NATURE_MODEST, TANQUE, { MOVE_THUNDERBOLT, MOVE_FLASH_CANNON, MOVE_THUNDER_WAVE, MOVE_TRI_ATTACK } },
    { SPECIES_GENGAR, ITEM_LIFE_ORB, 83, NATURE_TIMID, ESPECIAL, { MOVE_SHADOW_BALL, MOVE_SLUDGE_BOMB, MOVE_FOCUS_BLAST, MOVE_HYPNOSIS } },
    { SPECIES_ALAKAZAM, ITEM_WISE_GLASSES, 83, NATURE_TIMID, ESPECIAL, { MOVE_PSYCHIC, MOVE_FOCUS_BLAST, MOVE_ENERGY_BALL, MOVE_RECOVER } },
};
static const MisMon sInicial[3] = { // o que vence o do jogador, como nas lutas do original
    { SPECIES_TYPHLOSION, ITEM_CHARCOAL, 85, NATURE_TIMID, ESPECIAL, { MOVE_ERUPTION, MOVE_FLAMETHROWER, MOVE_THUNDER_PUNCH, MOVE_FOCUS_BLAST } },
    { SPECIES_FERALIGATR, ITEM_LIFE_ORB, 85, NATURE_ADAMANT, FISICO, { MOVE_WATERFALL, MOVE_ICE_PUNCH, MOVE_CRUNCH, MOVE_DRAGON_DANCE } },
    { SPECIES_MEGANIUM, ITEM_LEFTOVERS, 85, NATURE_MODEST, TANQUE, { MOVE_GIGA_DRAIN, MOVE_EARTHQUAKE, MOVE_LEECH_SEED, MOVE_SYNTHESIS } },
};
// Treinadores do Planalto Indigo, na mesma ordem: dao a musica, o nome e o premio.
static const u16 sBase[3] = { TRAINER_RIVAL_SILVER_20, TRAINER_RIVAL_SILVER_21, TRAINER_RIVAL_SILVER_19 };

static const MovementScriptCommand sReto[] = { { MOVEMENT_STEP_RIGHT, 3 }, { MOVEMENT_STEP_UP, 1 }, { MOVEMENT_STEP_END, 0 } };
static const MovementScriptCommand sVolta[] = { { MOVEMENT_STEP_DOWN, 2 }, { MOVEMENT_STEP_RIGHT, 3 }, { MOVEMENT_STEP_UP, 3 }, { MOVEMENT_STEP_END, 0 } };

static u8 sEmLuta, sContou; // sContou: nesta sessao ele ja contou a historia, e vai direto ao desafio

static int Inicial(SaveData *save) { // como ScrCmd_GetStarterChoice
    u16 meu = Save_VarsFlags_GetStarter(Save_VarsFlags_Get(save));
    return meu == SPECIES_CHIKORITA ? 0 : meu == SPECIES_CYNDAQUIL ? 1 : 2;
}

static BOOL Ligado(FieldSystem *fs) {
    return P3DS_CfgInt("silver_farewell", 0) && Marca(fs, FLAG_GAME_CLEAR) && *GetVarPointer(fs, VAR_UNK_4131) != 0 // 0 ate vencer o Red
        && !Marca(fs, MARCA_FIM);
}

// Chamado no fim de EnemyTrainerSet_Init (trainer_data.c).
void RemixLutaSilver(BattleSetup *luta, enum HeapID heapID) {
    if (!sEmLuta) return;
    MisMon t[6];
    memcpy(t, sTime, sizeof(sTime));
    t[5] = sInicial[Inicial(SaveData_Get())];
    MontaEquipe(luta, t, 6, 0, heapID);
}

// Chamado no inicio de GetTrainerMessageByIdPair (trainer_data.c).
BOOL RemixFalaSilver(u32 qual, String *str) {
    if (!sEmLuta || qual != TRMSG_LOSE) return FALSE;
    FalaNaLuta(sTexto[T_PERDEU], str);
    return TRUE;
}

static BOOL Task_Silver(TaskManager *tm) {
    FieldSystem *fs = TaskManager_GetFieldSystem(tm);
    Missao *e = TaskManager_GetEnvironment(tm);
    if (Conversa(tm, e)) return FALSE;
    LocalMapObject *o = MapObjectManager_GetFirstActiveObjectByID(fs->mapObjectManager, OBJ_ID);
    switch (e->estado) {
    case S_CONTA: Diz(e, sTexto[T_CONTA], S_DESAFIA); break;
    case S_DESAFIA:
        sContou = TRUE;
        Pergunta(e, sTexto[T_DESAFIO], S_LUTA, sTexto[T_NAO]);
        break;
    case S_LUTA:
        sEmLuta = TRUE;
        e->estado = S_LUTOU;
        SetupAndStartTrainerBattle(tm, sBase[Inicial(fs->saveData)], 0, 0, 0, 0, HEAP_ID_FIELD2, &e->resposta);
        break;
    case S_LUTOU:
        sEmLuta = FALSE;
        if (!IsBattleResultWin(e->resposta)) { // derrota: o Centro Pokemon, como nas batalhas do original
            e->estado = C_FIM;
            CallTask_Blackout(tm);
            break;
        }
        PoeMarca(fs, MARCA_FIM); // ja aqui: se algo parar a cena, a luta nao se repete
        PSPNativeMemLog("[SILVER] vencido");
        Diz(e, sTexto[T_AMIZADE], S_ADEUS);
        break;
    case S_ADEUS: Diz(e, sTexto[T_ADEUS], S_ANDA); break;
    case S_ANDA: {
        Para(fs);
        if (!o) {
            e->estado = C_FIM;
            break;
        }
        BOOL aoLado = (int)PlayerAvatar_GetXCoord(fs->playerAvatar) == X + 1 && (int)PlayerAvatar_GetZCoord(fs->playerAvatar) == Z;
        e->anda = EventObjectMovementMan_Create(o, aoLado ? sVolta : sReto); // jogador entre ele e a porta: contorna
        e->estado = S_ANDANDO;
        break;
    }
    case S_ANDANDO:
        if (!EventObjectMovementMan_IsFinish(e->anda)) break;
        EventObjectMovementMan_Delete(e->anda);
        e->anda = NULL;
        PlaySE(SEQ_SE_DP_DOOR_OPEN);
        if (o) MapObject_Delete(o); // como ScrCmd_HidePerson
        e->pausa = 20;
        e->estado = S_SUMIU;
        break;
    case S_SUMIU:
        if (--e->pausa <= 0) e->estado = C_FIM;
        break;
    case C_FIM:
        Termina(fs, e);
        return TRUE;
    }
    return FALSE;
}

void RemixSilverPasso(FieldSystem *fs) {
    if (!NoMapa(fs) || sMapa != MAP_NEW_BARK || !Ligado(fs)) return;
    PoePersonagem(fs, OBJ_ID, X, Z, SPRITE_GSRIVEL, MOVEMENT_FACE_DOWN);
}

// A no mapa. TRUE = a conversa e nossa, e o jogo original nao recebe o botao.
BOOL RemixSilverFala(FieldSystem *fs, u16 teclas) {
    LocalMapObject *o = NaFrente(fs, teclas);
    if (!o || fs->location->mapId != MAP_NEW_BARK || MapObject_GetID(o) != OBJ_ID || !Ligado(fs)) return FALSE;
    Vira(fs, o);
    Missao *e = Comeca(fs, Task_Silver);
    if (sContou) e->estado = S_DESAFIA;
    else Diz(e, sTexto[T_CHEGOU], S_CONTA);
    return TRUE;
}
