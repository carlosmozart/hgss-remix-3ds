// HGSS Remix: O outro lado do mito, a missao do Kyogre (gancho 9576; opcao kyogre_quest, desligada). Falas e equipe aprovadas em 30/12/2026.
// Oak (com o Groudon ja capturado) > Sr. Pokemon > Dalva no porto de Olivine > batalha na Torre Enterrada > Kyogre da HeartGold.
// Com os dois na equipe, o roteiro original do Oak entrega o Orbe Verde. So na SoulSilver: na HeartGold a missao sera a inversa.
#include "global.h"


#include "battle/battle_setup.h"
#include "constants/balls.h"
#include "constants/charcode.h"
#include "constants/events.h"
#include "constants/field/map_load.h"
#include "constants/flags.h"
#include "constants/items.h"
#include "constants/map_sections.h"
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
#include "map_section.h"
#include "pokemon_storage_system.h"
#include "trainer_memo.h"
#include "unk_02055244.h"
#include "unk_020552A4.h"
#include "unk_02055418.h"
#include "unk_02054648.h"
#include "update_dex_received.h"

#include "remix_kyogre.inc"
#include "remix_conversa.inc"

// Marcas do save sem uso em roteiro nem no codigo (0x59 e do Silver).
#define MARCA_OAK    0x5A
#define MARCA_SR     0x5B
#define MARCA_PORTO  0x5C
#define MARCA_VENCEU 0x5D
#define MARCA_DADO   0x911 // 0x5E esconde um personagem de Olivine; 0x900 a 0x910 sao do 9577
#define OBJ_ID       0xE4 // 0xC0 a 0xEF nao vao para o save (9585)
#define OBJ_PRIMEIRO 0    // o Oak no laboratorio e o Sr. Pokemon em casa sao o objeto 0
#define TREINADORA   TRAINER_ACE_TRAINER_F_SALMA // da a musica, a classe, o retrato e o premio

enum { K_LUTA = C_LIVRE, K_LUTOU, K_ENTREGA, K_DA, K_SOME, K_SUMIU };

#define FISICO   { 4, 252, 0, 252, 0, 0 }
#define ESPECIAL { 4, 0, 0, 252, 252, 0 }
#define TANQUE   { 252, 0, 4, 0, 252, 0 }
static const MisMon sTime[6] = {
    { SPECIES_POLITOED, ITEM_DAMP_ROCK, 0, NATURE_CALM, TANQUE, { MOVE_RAIN_DANCE, MOVE_SURF, MOVE_ICE_BEAM, MOVE_HYPNOSIS } },
    { SPECIES_LUDICOLO, ITEM_LEFTOVERS, 0, NATURE_MODEST, ESPECIAL, { MOVE_SURF, MOVE_GIGA_DRAIN, MOVE_ICE_BEAM, MOVE_FAKE_OUT } },
    { SPECIES_STARMIE, ITEM_EXPERT_BELT, 0, NATURE_TIMID, ESPECIAL, { MOVE_HYDRO_PUMP, MOVE_THUNDER, MOVE_PSYCHIC, MOVE_RECOVER } },
    { SPECIES_SWAMPERT, ITEM_RINDO_BERRY, 0, NATURE_ADAMANT, FISICO, { MOVE_WATERFALL, MOVE_EARTHQUAKE, MOVE_ICE_PUNCH, MOVE_STONE_EDGE } },
    { SPECIES_KINGDRA, ITEM_LIFE_ORB, 0, NATURE_MODEST, ESPECIAL, { MOVE_HYDRO_PUMP, MOVE_DRAGON_PULSE, MOVE_ICE_BEAM, MOVE_RAIN_DANCE } },
    { SPECIES_KYOGRE, ITEM_MYSTIC_WATER, 0, NATURE_MODEST, ESPECIAL, { MOVE_SURF, MOVE_THUNDER, MOVE_ICE_BEAM, MOVE_CALM_MIND } },
};

static u8 sEmLuta;

static BOOL Ligado(void) {
#ifdef HEARTGOLD
    return FALSE;
#else
    return P3DS_CfgInt("kyogre_quest", 0);
#endif
}
static int Cena(FieldSystem *fs) { // 4 = Groudon capturado; 5 ou mais = o Oak ja viu os dois
    return *GetVarPointer(fs, VAR_SCENE_EMBEDDED_TOWER);
}
static BOOL NaTorre(FieldSystem *fs) { // a porta leva a sala do Groudon e, depois do Orbe Verde, a do Rayquaza
    return fs->location->mapId == MAP_EMBEDDED_TOWER_GROUDON_ROOM || fs->location->mapId == MAP_EMBEDDED_TOWER_RAYQUAZA_ROOM;
}

static BOOL TemGroudon(FieldSystem *fs) { // o da Torre, como o roteiro do Oak pede
    Party *equipe = SaveArray_Party_Get(fs->saveData);
    for (int i = 0; i < Party_GetCount(equipe); i++) {
        Pokemon *mon = Party_GetMonByIndex(equipe, i);
        if (GetMonData(mon, MON_DATA_SPECIES, NULL) == SPECIES_GROUDON && GetMonData(mon, MON_DATA_MET_GAME, NULL) == VERSION_SOULSILVER) return TRUE;
    }
    return FALSE;
}

// Chamado no fim de EnemyTrainerSet_Init (trainer_data.c): dois niveis acima do mais forte do jogador, de 50 a 90.
void RemixLutaKyogre(BattleSetup *luta, enum HeapID heapID) {
    if (!sEmLuta) return;
    Party *minha = SaveArray_Party_Get(SaveData_Get());
    int nivel = 0;
    for (int i = 0; i < Party_GetCount(minha); i++) {
        int v = GetMonData(Party_GetMonByIndex(minha, i), MON_DATA_LEVEL, NULL);
        if (v > nivel) nivel = v;
    }
    Escreve("Dalva", luta->trainer[BATTLER_ENEMY].name, 0, 8);
    MontaEquipe(luta, sTime, 6, nivel < 48 ? 50 : nivel > 88 ? 90 : nivel + 2, heapID);
}

// Chamado no inicio de GetTrainerMessageByIdPair (trainer_data.c).
BOOL RemixFalaKyogre(u32 qual, String *str) {
    if (!sEmLuta || qual != TRMSG_LOSE) return FALSE;
    FalaNaLuta(sTexto[T_PERDEU], str);
    return TRUE;
}

static void Poe(Pokemon *mon, int campo, u32 valor) {
    SetMonData(mon, campo, &valor);
}

// O encontro da HeartGold, como se a Dalva o tivesse capturado: personalidade e IVs do mesmo sorteio (Method 1), nivel 50,
// Torre Enterrada, chao de caverna. Conferido no PKHeX: Encounters4HGSS.cs, Kyogre @ Embedded Tower.
static void CriaKyogre(Pokemon *mon) {
    const u32 dono = 40718 | (21593u << 16);
    u32 pid, s = MTRandom();
    u16 v[4], nome[8];
    do {
        for (int i = 0; i < 4; i++) {
            s = s * 0x41C64E6D + 0x6073;
            v[i] = s >> 16;
        }
        pid = v[0] | ((u32)v[1] << 16);
    } while (CalcShininessByOtIdAndPersonality(dono, pid));
    CreateMon(mon, SPECIES_KYOGRE, 50, 0, TRUE, pid, OT_ID_PRESET, dono);
    for (int i = 0; i < 3; i++) {
        Poe(mon, MON_DATA_HP_IV + i, (v[2] >> (5 * i)) & 31);
        Poe(mon, MON_DATA_SPEED_IV + i, (v[3] >> (5 * i)) & 31);
    }
    String *str = String_New(16, HEAP_ID_FIELD2);
    Escreve("Dalva", nome, 0, 8);
    CopyU16ArrayToString(str, nome);
    SetMonData(mon, MON_DATA_OT_NAME_STRING, str);
    String_Delete(str);
    Poe(mon, MON_DATA_OT_GENDER, 1);
    Poe(mon, MON_DATA_MET_GAME, VERSION_HEARTGOLD);
    Poe(mon, MON_DATA_POKEBALL, BALL_DIVE); // nos dois campos, como numa captura de HGSS
    MonSetTrainerMemo(mon, NULL, 7, MAPSEC_EMBEDDED_TOWER, HEAP_ID_FIELD2); // data de hoje, nivel e lugar; nao mexe no dono
    Poe(mon, MON_DATA_MET_TERRAIN, 5);
    CalcMonLevelAndStats(mon);
    Poe(mon, MON_DATA_HP, GetMonData(mon, MON_DATA_MAX_HP, NULL));
}

static BOOL Task_Kyogre(TaskManager *tm) {
    FieldSystem *fs = TaskManager_GetFieldSystem(tm);
    Missao *e = TaskManager_GetEnvironment(tm);
    if (Conversa(tm, e)) return FALSE;
    switch (e->estado) {
    case K_LUTA:
        sEmLuta = TRUE;
        e->estado = K_LUTOU;
        SetupAndStartTrainerBattle(tm, TREINADORA, 0, 0, 0, 0, HEAP_ID_FIELD2, &e->resposta);
        break;
    case K_LUTOU:
        sEmLuta = FALSE;
        if (!IsBattleResultWin(e->resposta)) { // derrota: o Centro Pokemon, e ela continua na torre
            e->estado = C_FIM;
            CallTask_Blackout(tm);
            break;
        }
        PoeMarca(fs, MARCA_VENCEU);
        e->estado = K_ENTREGA;
        break;
    case K_ENTREGA: // sem lugar, a entrega fica para a proxima conversa
        if (Party_GetCount(SaveArray_Party_Get(fs->saveData)) == PARTY_SIZE && !PCStorage_CountEmptySpotsInAllBoxes(SaveArray_PCStorage_Get(fs->saveData))) {
            Diz(e, sTexto[T_CHEIO], C_FIM);
        } else {
            Diz(e, sTexto[T_ENTREGA], K_DA);
        }
        break;
    case K_DA: {
        Pokemon *mon = AllocMonZeroed(HEAP_ID_FIELD2);
        CriaKyogre(mon);
        BOOL pc = !Party_AddMon(SaveArray_Party_Get(fs->saveData), mon);
        if (pc) PCStorage_PlaceMonInFirstEmptySlotInAnyBox(SaveArray_PCStorage_Get(fs->saveData), Mon_GetBoxMon(mon));
        UpdatePokedexWithReceivedSpecies(fs->saveData, mon);
        PoeMarca(fs, MARCA_DADO);
        PSPNativeMemLog("[KYOGRE] entregue (%s)", pc ? "PC" : "equipe");
        LoadUserFrameGfx1(fs->bgConfig, GF_BG_LYR_MAIN_3, 0x3D9, 11, 0, HEAP_ID_FIELD1);
        e->foto = (u8 *)DrawPokemonPicFromMon(fs->bgConfig, GF_BG_LYR_MAIN_3, 10, 5, 11, 0x3D9, mon, HEAP_ID_FIELD1);
        Heap_Free(mon);
        Diz(e, sTexto[pc ? T_RECEBEU_PC : T_RECEBEU], K_SOME);
        PlayFanfare(SEQ_ME_ITEM);
        break;
    }
    case K_SOME:
        if (e->foto) *e->foto = 1; // a janela some sozinha
        e->foto = NULL;
        e->pausa = 10;
        e->estado = K_SUMIU;
        break;
    case K_SUMIU:
        if (--e->pausa <= 0) Diz(e, sTexto[T_MOSTRE], C_FIM);
        break;
    case C_FIM:
        Termina(fs, e);
        return TRUE;
    }
    return FALSE;
}

void RemixKyogrePasso(FieldSystem *fs) {
    if (!NoMapa(fs) || !Ligado() || !Marca(fs, MARCA_SR)) return;
    if (sMapa == MAP_SS_AQUA_OLIVINE_PORT_EXTERIOR && !Marca(fs, MARCA_PORTO)) {
        PoePersonagem(fs, OBJ_ID, 22, 25, SPRITE_GSWOMAN3, MOVEMENT_FACE_DOWN); // na beira do cais, de frente para o mar
    } else if (NaTorre(fs) && Marca(fs, MARCA_PORTO) && !(Marca(fs, MARCA_DADO) && Cena(fs) >= 5)) {
        PoePersonagem(fs, OBJ_ID, 16, 14, SPRITE_GSWOMAN3, MOVEMENT_FACE_DOWN);
    }
}

// Todo quadro em que o jogador pode agir. TRUE = a conversa e nossa, e o jogo original nao recebe o botao.
BOOL RemixKyogreFala(FieldSystem *fs, u16 teclas) {
    if (!Ligado() || !fs || !fs->saveData || !fs->location) return FALSE;
    u32 mapa = fs->location->mapId;
    // O Oak emenda sozinho, assim que a fala original sobre os dois lendarios acaba (FLAG_UNK_0BC).
    BOOL oak = mapa == MAP_PALLET_TOWN_OAKS_LAB && !Marca(fs, MARCA_OAK) && Marca(fs, FLAG_UNK_0BC) && Cena(fs) == 4;
    LocalMapObject *o = NaFrente(fs, oak ? PAD_BUTTON_A : teclas);
    if (!o) return FALSE;
    u32 id = MapObject_GetID(o);
    if (oak) {
        if (id != OBJ_PRIMEIRO) return FALSE;
        Vira(fs, o);
        Diz(Comeca(fs, Task_Kyogre), sTexto[T_OAK], C_FIM);
        PoeMarca(fs, MARCA_OAK);
        return TRUE;
    }
    if (mapa == MAP_ROUTE_30_MR_POKEMON_HOUSE && id == OBJ_PRIMEIRO && Marca(fs, MARCA_OAK) && !Marca(fs, MARCA_PORTO)) {
        // Repete a pista, menos quando ele ainda quer trocar a Escama Vermelha
        if (Marca(fs, MARCA_SR) && Marca(fs, FLAG_GOT_RED_SCALE) && !Marca(fs, FLAG_EXCHANGED_RED_SCALE)) return FALSE;
        Vira(fs, o);
        Diz(Comeca(fs, Task_Kyogre), sTexto[T_SR], C_FIM);
        PoeMarca(fs, MARCA_SR);
        return TRUE;
    }
    if (id != OBJ_ID) return FALSE;
    if (mapa == MAP_SS_AQUA_OLIVINE_PORT_EXTERIOR) {
        BOOL foi = Marca(fs, MARCA_PORTO), tem = TemGroudon(fs);
        Vira(fs, o);
        Diz(Comeca(fs, Task_Kyogre), sTexto[foi ? T_PORTO_FIM : tem ? T_PORTO : T_PORTO_SEM], C_FIM);
        if (tem) PoeMarca(fs, MARCA_PORTO);
        return TRUE;
    }
    if (!NaTorre(fs)) return FALSE;
    Vira(fs, o);
    Missao *e = Comeca(fs, Task_Kyogre);
    if (Marca(fs, MARCA_DADO)) Diz(e, sTexto[T_FIM], C_FIM);
    else if (Marca(fs, MARCA_VENCEU)) e->estado = K_ENTREGA;
    else Pergunta(e, sTexto[T_TORRE], K_LUTA, sTexto[T_NAO]);
    return TRUE;
}
