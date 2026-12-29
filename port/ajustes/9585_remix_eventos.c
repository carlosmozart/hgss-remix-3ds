// HGSS Remix: Pokemon de evento por missoes, e os Regis por batalha e troca (gancho 9585; opcao event_mons, desligada).
// Decisoes em docs/MUDANCAS.md. Os presentes sao copias fieis de distribuicoes oficiais (dono, numero, golpes, item, fita).
// O progresso fica em marcas do save que o jogo original nao usa, entao vai junto com o Pokemon quando o jogador salva.
#include "global.h"

#include "battle/battle_setup.h"
#include "constants/balls.h"
#include "constants/scrcmd.h"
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
#include "constants/pokemon.h"
#include "constants/ribbon.h"
#include "constants/sndseq.h"
#include "constants/species.h"
#include "constants/sprites.h"
#include "constants/trainers.h"
#include "constants/vars.h"

#include "bag.h"
#include "blackout.h"
#include "dialog_box.h"
#include "encounter.h"
#include "field_system.h"
#include "get_egg.h"
#include "item.h"
#include "launch_application.h"
#include "list_menu_2d.h"
#include "map_events_internal.h"
#include "map_object.h"
extern void sub_02060F78(LocalMapObject *object); // acerta a altura pelo chao
#include "map_section.h"
#include "math_util.h"
#include "party.h"
#include "party_menu.h"
#include "player_data.h"
#include "pm_string.h"
#include "pokedex.h"
#include "pokemon.h"
#include "pokemon_storage_system.h"
#include "render_window.h"
#include "ribbon.h"
#include "save_arrays.h"
#include "save_special_ribbons.h"
#include "save_vars_flags.h"
#include "script_manager.h"
#include "sound_chatot.h"
#include "sys_vars.h"
#include "system.h"
#include "task.h"
#include "text.h"
#include "trade_anim.h"
#include "trainer_memo.h"
#include "unk_02005D10.h"
#include "unk_02054648.h"
#include "overlay_71.h"
#include "unk_02055244.h"
#include "unk_020552A4.h"
#include "unk_02055418.h"
#include "update_dex_received.h"


#include "remix_eventos.inc"

extern int P3DS_CfgInt(const char *key, int def);
extern void PSPNativeMemLog(const char *fmt, ...);
extern BOOL RemixUnicoComMO(Party *equipe, int quem); // 9565
FS_EXTERN_OVERLAY(OVY_71);

// --- Presentes
enum { G_CELEBI, G_ARCEUS, G_PICHU, G_MEW, G_JIRACHI, G_DEOXYS, G_SHAYMIN, G_DARKRAI, G_RAIKOU, G_ENTEI, G_SUICUNE, G_PIKACHU, G_HEATRAN, G_REGIGIGAS, G_QTD };

typedef struct {
    u16 especie, item, tid, sid;
    u32 pid; // 0 = ao acaso, nunca shiny
    u16 golpes[4];
    char dono[8];
    u8 nivel, versao, bola, local, premier, mulher, amizade;
} Presente;

// Numeros das distribuicoes, na ordem da lista do PKHeX (wc4): 41, 18, 22, 33, 28, 56, 59, 24, 35, 37, 39, 44, 58 e 13
static const Presente sPresente[G_QTD] = {
    { SPECIES_CELEBI, ITEM_JABOCA_BERRY, 2271, 10415, 0x0, { MOVE_LEAF_STORM, MOVE_RECOVER, MOVE_NASTY_PLOT, MOVE_HEALING_WISH }, "GAMESTP", 50, 7, 16, 60, 0, 1, 100 },
    { SPECIES_ARCEUS, ITEM_ROWAP_BERRY, 11059, 29950, 0x0, { MOVE_JUDGMENT, MOVE_ROAR_OF_TIME, MOVE_SPACIAL_REND, MOVE_SHADOW_FORCE }, "Michina", 100, 10, 16, 60, 0, 0, 0 },
    { SPECIES_PICHU, ITEM_EVERSTONE, 3050, 56955, 0x2812fd84, { MOVE_CHARGE, MOVE_VOLT_TACKLE, MOVE_ENDEAVOR, MOVE_ENDURE }, "SPR2010", 30, 10, 16, 60, 0, 1, 70 },
    { SPECIES_MEW, ITEM_NONE, 10160, 39598, 0x0, { MOVE_POUND, MOVE_NONE, MOVE_NONE, MOVE_NONE }, "FAL2010", 5, 7, 16, 73, 1, 1, 100 },
    { SPECIES_JIRACHI, ITEM_LIECHI_BERRY, 6030, 36733, 0x0, { MOVE_WISH, MOVE_CONFUSION, MOVE_REST, MOVE_DRACO_METEOR }, "SMR2010", 5, 7, 16, 60, 0, 1, 100 },
    { SPECIES_DEOXYS, ITEM_NONE, 3060, 31003, 0x0, { MOVE_PSYCHO_BOOST, MOVE_LEER, MOVE_WRAP, MOVE_NIGHT_SHADE }, "Oblivia", 50, 7, 4, 1, 0, 0, 0 },
    { SPECIES_SHAYMIN, ITEM_NONE, 3060, 15911, 0x0, { MOVE_GROWTH, MOVE_MAGICAL_LEAF, MOVE_LEECH_SEED, MOVE_SYNTHESIS }, "Oblivia", 30, 7, 4, 1, 0, 0, 100 },
    { SPECIES_DARKRAI, ITEM_NONE, 3208, 46999, 0x0, { MOVE_DARK_VOID, MOVE_DARK_PULSE, MOVE_SHADOW_BALL, MOVE_DOUBLE_TEAM }, "Almia", 50, 10, 4, 1, 0, 0, 0 },
    { SPECIES_RAIKOU, ITEM_MICLE_BERRY, 1031, 21889, 0x36d46750, { MOVE_ZAP_CANNON, MOVE_AURA_SPHERE, MOVE_EXTREME_SPEED, MOVE_WEATHER_BALL }, "GAMESTP", 30, 7, 16, 60, 0, 0, 35 },
    { SPECIES_ENTEI, ITEM_CUSTAP_BERRY, 1171, 52447, 0x7d5bb510, { MOVE_FLARE_BLITZ, MOVE_HOWL, MOVE_EXTREME_SPEED, MOVE_CRUSH_CLAW }, "GAMESTP", 30, 7, 16, 60, 0, 0, 35 },
    { SPECIES_SUICUNE, ITEM_ROWAP_BERRY, 1311, 64410, 0x42fcbc7e, { MOVE_SHEER_COLD, MOVE_AIR_SLASH, MOVE_EXTREME_SPEED, MOVE_AQUA_RING }, "GAMESTP", 30, 7, 16, 60, 0, 0, 35 },
    { SPECIES_PIKACHU, ITEM_LIGHT_BALL, 1301, 35254, 0x37a47a8a, { MOVE_VOLT_TACKLE, MOVE_IRON_TAIL, MOVE_QUICK_ATTACK, MOVE_THUNDERBOLT }, "Ash", 50, 7, 16, 60, 0, 0, 70 },
    { SPECIES_HEATRAN, ITEM_NONE, 3060, 4100, 0x3f89b3e4, { MOVE_ERUPTION, MOVE_MAGMA_STORM, MOVE_EARTH_POWER, MOVE_ANCIENT_POWER }, "Oblivia", 50, 7, 4, 1, 0, 0, 100 },
    { SPECIES_REGIGIGAS, ITEM_CUSTAP_BERRY, 3089, 29347, 0x0, { MOVE_IRON_HEAD, MOVE_ROCK_SLIDE, MOVE_ICY_WIND, MOVE_CRUSH_GRIP }, "TRU", 100, 10, 16, 60, 0, 0, 0 },
};

// --- Marcas do save. 0x40 a 0x56 e 0x58 nao aparecem em nenhum script nem no codigo; 0xB00 e apagada pelo jogo todo dia.
#define MARCA_DADO(g)    (0x40 + (g)) // 0x40 a 0x4D
#define MARCA_OVO        0x4E
#define MARCA_PEDRA      0x4F
#define MARCA_NOITE(n)   (0x50 + (n)) // duas
#define MARCA_VENCEU(r)  (0x52 + (r)) // tres
static const u16 sTrocou[3] = { 0x55, 0x56, 0x58 };
#define MARCA_NOITE_HOJE 0xB00

static BOOL Marca(FieldSystem *fs, u16 m) {
    return Save_VarsFlags_CheckFlagInArray(Save_VarsFlags_Get(fs->saveData), m);
}
static void PoeMarca(FieldSystem *fs, u16 m) {
    Save_VarsFlags_SetFlagInArray(Save_VarsFlags_Get(fs->saveData), m);
}
static BOOL Dado(FieldSystem *fs, int g) {
    return Marca(fs, MARCA_DADO(g));
}

// --- Os Regis: encontro fixo de Platinum (nivel 30, ruinas de cada um), com a personalidade e os IVs que aquele jogo sorteia
typedef struct {
    u16 especie, local, tid, sid, treinador;
    char dono[8];
    u8 mulher, bola;
} Regi;
static const Regi sRegi[3] = {
    { SPECIES_REGIROCK, 125, 27914, 10583, TRAINER_HIKER_DEVIN, "Bento", 0, BALL_ULTRA },
    { SPECIES_REGICE, 124, 41260, 52077, TRAINER_SKIER_CADY, "Clara", 1, BALL_ULTRA },
    { SPECIES_REGISTEEL, 123, 5838, 36491, TRAINER_SCIENTIST_GS_LOWELL, "Otto", 0, BALL_ULTRA },
};

typedef struct {
    u16 especie, item;
    u8 nature, ev[6]; // PS, Ataque, Defesa, Velocidade, Ataque Esp., Defesa Esp.
    u16 golpes[4];
} Inimigo;
#define FISICO    { 4, 252, 0, 252, 0, 0 }
#define ESPECIAL  { 4, 0, 0, 252, 252, 0 }
#define PESADO    { 252, 252, 4, 0, 0, 0 }
#define MURO      { 252, 0, 252, 0, 0, 4 }
#define TANQUE    { 252, 0, 4, 0, 252, 0 }
static const Inimigo sTime[3][5] = {
    { // Bento, montanhista
        { SPECIES_AERODACTYL, ITEM_FOCUS_SASH, NATURE_JOLLY, FISICO, { MOVE_STEALTH_ROCK, MOVE_ROCK_SLIDE, MOVE_EARTHQUAKE, MOVE_TAUNT } },
        { SPECIES_GOLEM, ITEM_LEFTOVERS, NATURE_ADAMANT, PESADO, { MOVE_EARTHQUAKE, MOVE_STONE_EDGE, MOVE_SUCKER_PUNCH, MOVE_EXPLOSION } },
        { SPECIES_OMASTAR, ITEM_LIFE_ORB, NATURE_MODEST, ESPECIAL, { MOVE_SURF, MOVE_ICE_BEAM, MOVE_ANCIENT_POWER, MOVE_HAZE } },
        { SPECIES_TYRANITAR, ITEM_CHOPLE_BERRY, NATURE_ADAMANT, PESADO, { MOVE_STONE_EDGE, MOVE_CRUNCH, MOVE_EARTHQUAKE, MOVE_DRAGON_DANCE } },
        { SPECIES_RHYPERIOR, ITEM_EXPERT_BELT, NATURE_ADAMANT, PESADO, { MOVE_EARTHQUAKE, MOVE_STONE_EDGE, MOVE_MEGAHORN, MOVE_AVALANCHE } },
    },
    { // Clara, esquiadora
        { SPECIES_FROSLASS, ITEM_FOCUS_SASH, NATURE_TIMID, ESPECIAL, { MOVE_ICE_BEAM, MOVE_SHADOW_BALL, MOVE_THUNDERBOLT, MOVE_CONFUSE_RAY } },
        { SPECIES_WEAVILE, ITEM_LIFE_ORB, NATURE_JOLLY, FISICO, { MOVE_ICE_PUNCH, MOVE_NIGHT_SLASH, MOVE_BRICK_BREAK, MOVE_ICE_SHARD } },
        { SPECIES_LAPRAS, ITEM_LEFTOVERS, NATURE_MODEST, TANQUE, { MOVE_SURF, MOVE_ICE_BEAM, MOVE_THUNDERBOLT, MOVE_CONFUSE_RAY } },
        { SPECIES_GLACEON, ITEM_WISE_GLASSES, NATURE_MODEST, ESPECIAL, { MOVE_ICE_BEAM, MOVE_SHADOW_BALL, MOVE_WATER_PULSE, MOVE_SIGNAL_BEAM } },
        { SPECIES_MAMOSWINE, ITEM_EXPERT_BELT, NATURE_ADAMANT, FISICO, { MOVE_EARTHQUAKE, MOVE_ICE_FANG, MOVE_STONE_EDGE, MOVE_ICE_SHARD } },
    },
    { // Otto, cientista
        { SPECIES_SKARMORY, ITEM_LEFTOVERS, NATURE_IMPISH, MURO, { MOVE_SPIKES, MOVE_DRILL_PECK, MOVE_WHIRLWIND, MOVE_ROOST } },
        { SPECIES_MAGNEZONE, ITEM_WISE_GLASSES, NATURE_MODEST, ESPECIAL, { MOVE_THUNDERBOLT, MOVE_FLASH_CANNON, MOVE_TRI_ATTACK, MOVE_THUNDER_WAVE } },
        { SPECIES_BRONZONG, ITEM_LUM_BERRY, NATURE_RELAXED, MURO, { MOVE_GYRO_BALL, MOVE_EARTHQUAKE, MOVE_PSYCHIC, MOVE_HYPNOSIS } },
        { SPECIES_SCIZOR, ITEM_LIFE_ORB, NATURE_ADAMANT, PESADO, { MOVE_BULLET_PUNCH, MOVE_X_SCISSOR, MOVE_SUPERPOWER, MOVE_SWORDS_DANCE } },
        { SPECIES_METAGROSS, ITEM_OCCA_BERRY, NATURE_ADAMANT, PESADO, { MOVE_METEOR_MASH, MOVE_EARTHQUAKE, MOVE_ZEN_HEADBUTT, MOVE_BULLET_PUNCH } },
    },
};

// --- Lugares e missoes
enum {
    M_CELEBI, M_ARCEUS, M_PICHU, M_MEW, M_JIRACHI, M_DEOXYS, M_SHAYMIN, M_DARKRAI, M_MANAPHY, M_TRIO, M_PIKACHU, M_HEATRAN,
    M_REGIROCK, M_REGICE, M_REGISTEEL, M_REGIGIGAS, M_ENIGMA, M_QTD, M_ENTREGADOR = M_QTD
}; // mesma ordem de T_DICA_

enum { NOVO, DO_JOGO, PLACA }; // personagem nosso; personagem do original (so atende com a missao pronta); objeto do mapa, idem
typedef struct {
    u16 mapa, x, z, sprite;
    u8 tipo, missao, dir; // dir: movimento parado do personagem
} Lugar;

static const Lugar sLugar[] = {
    { MAP_ILEX_FOREST, 16, 55, 0, PLACA, M_CELEBI },
    { MAP_RUINS_OF_ALPH, 443, 288, SPRITE_ASSISTANTM, NOVO, M_ARCEUS, MOVEMENT_FACE_DOWN },
    { MAP_NEW_BARK_ELMS_LAB_1F, 0, 0, SPRITE_DOCTOR, DO_JOGO, M_PICHU },
    { MAP_CINNABAR_ISLAND, 1037, 504, SPRITE_GSASSISTANTM, NOVO, M_MEW, MOVEMENT_FACE_DOWN },
    { MAP_MOUNT_MOON_SQUARE, 24, 12, SPRITE_GSGIRL1, NOVO, M_JIRACHI, MOVEMENT_FACE_DOWN },
    { MAP_ROUTE_3, 1093, 115, 0, PLACA, M_DEOXYS },
    { MAP_ROUTE_3, 1094, 121, 0, PLACA, M_DEOXYS },
    { MAP_ROUTE_3, 1102, 115, 0, PLACA, M_DEOXYS },
    { MAP_ROUTE_3, 1100, 122, 0, PLACA, M_DEOXYS },
    { MAP_GOLDENROD_FLOWER_SHOP, 0, 0, SPRITE_GSWOMAN1, DO_JOGO, M_SHAYMIN },
    { MAP_LAVENDER, 1429, 248, SPRITE_GSWOMAN2, NOVO, M_DARKRAI, MOVEMENT_FACE_DOWN },
    { MAP_SS_AQUA_OLIVINE_PORT_EXTERIOR, 10, 15, SPRITE_SEAMAN_2, DO_JOGO, M_MANAPHY },
    { MAP_BURNED_TOWER_1F, 20, 24, SPRITE_MINAKI, NOVO, M_TRIO, MOVEMENT_FACE_DOWN },
    { MAP_PALLET_TOWN_OAKS_LAB, 0, 0, SPRITE_OOKIDO, DO_JOGO, M_PIKACHU },
    { MAP_CINNABAR_ISLAND, 1033, 498, SPRITE_PICNICGIRL_2, NOVO, M_HEATRAN, MOVEMENT_FACE_DOWN },
    { MAP_ROCK_TUNNEL_1F, 44, 8, SPRITE_MOUNT_2, NOVO, M_REGIROCK, MOVEMENT_FACE_DOWN },
    { MAP_ICE_PATH_1F, 30, 7, SPRITE_SKIERW, NOVO, M_REGICE, MOVEMENT_FACE_DOWN },
    { MAP_ROUTE_10_POWER_PLANT_REPAIRED, 4, 19, SPRITE_GSASSISTANTM, NOVO, M_REGISTEEL, MOVEMENT_FACE_DOWN },
    { MAP_CLIFF_CAVE, 7, 26, SPRITE_GSOLDMAN1, NOVO, M_REGIGIGAS, MOVEMENT_FACE_DOWN },
    // o entregador de verde, no lugar em que o original o esconde
    { MAP_CHERRYGROVE_POKEMART, 2, 8, SPRITE_DELIVERY, NOVO, M_ENTREGADOR, 0 },
    { MAP_ECRUTEAK_POKEMART, 2, 8, SPRITE_DELIVERY, NOVO, M_ENTREGADOR, 0 },
    { MAP_VIOLET_POKEMART, 2, 8, SPRITE_DELIVERY, NOVO, M_ENTREGADOR, 0 },
    { MAP_AZALEA_POKEMART, 2, 8, SPRITE_DELIVERY, NOVO, M_ENTREGADOR, 0 },
    { MAP_GOLDENROD_DEPARTMENT_STORE_1F, 5, 9, SPRITE_DELIVERY, NOVO, M_ENTREGADOR, 0 },
    { MAP_OLIVINE_POKEMART, 2, 8, SPRITE_DELIVERY, NOVO, M_ENTREGADOR, 0 },
    { MAP_BLACKTHORN_POKEMART, 2, 8, SPRITE_DELIVERY, NOVO, M_ENTREGADOR, 0 },
    { MAP_VERMILION_POKEMART, 2, 8, SPRITE_DELIVERY, NOVO, M_ENTREGADOR, 0 },
    { MAP_CELADON_DEPARTMENT_STORE_1F, 19, 10, SPRITE_DELIVERY, NOVO, M_ENTREGADOR, 0 },
    { MAP_SAFFRON_POKEMART, 2, 8, SPRITE_DELIVERY, NOVO, M_ENTREGADOR, 0 },
    { MAP_CERULEAN_POKEMART, 2, 8, SPRITE_DELIVERY, NOVO, M_ENTREGADOR, 0 },
    { MAP_LAVENDER_POKEMART, 2, 8, SPRITE_DELIVERY, NOVO, M_ENTREGADOR, 0 },
    { MAP_PEWTER_POKEMART, 2, 8, SPRITE_DELIVERY, NOVO, M_ENTREGADOR, 0 },
    { MAP_FUCHSIA_POKEMART, 2, 8, SPRITE_DELIVERY, NOVO, M_ENTREGADOR, 0 },
    { MAP_VIRIDIAN_POKEMART, 2, 8, SPRITE_DELIVERY, NOVO, M_ENTREGADOR, 0 },
    { MAP_FRONTIER_ACCESS_POKEMART, 2, 8, SPRITE_DELIVERY, NOVO, M_ENTREGADOR, 0 },
};
#define QTD_LUGARES ((int)(sizeof(sLugar) / sizeof(sLugar[0])))
#define OBJ_ID(i)   (0xC0 + (i)) // o lugar decide o numero; map_object.c nao grava estes no save

// --- Texto: UTF-8 daqui para as letras do jogo. %s = nome
static int Letra(const u8 **t) {
    const u8 *p = *t;
    u8 x = *p++;
    int r = CHAR_SPACE;
    if (x >= 'A' && x <= 'Z') r = CHAR_A + x - 'A';
    else if (x >= 'a' && x <= 'z') r = CHAR_a + x - 'a';
    else if (x >= '0' && x <= '9') r = CHAR_0 + x - '0';
    else if (x == 0xC3) r = 0x15F + (*p++ & 0x3F);
    else if (x == 0xE2) { // so a reticencia
        p += 2;
        r = CHAR_ELLIPSIS;
    } else if (x == '\n') r = CHAR_LF;
    else if (x == '\r') r = 0x25BC; // pagina nova
    else if (x == '!') r = CHAR_EXCL;
    else if (x == '?') r = CHAR_QMARK;
    else if (x == '.') r = CHAR_PERIOD;
    else if (x == ',') r = CHAR_COMMA;
    else if (x == ':') r = CHAR_COLON;
    *t = p;
    return r;
}

static int Escreve(const char *texto, u16 *out, int n, int max) {
    const u8 *t = (const u8 *)texto;
    while (*t && n < max - 1) out[n++] = (u16)Letra(&t);
    out[n] = EOS;
    return n;
}

static void Monta(int texto, int antes, u16 especie, u16 *out, int max) {
    int n = antes >= 0 ? Escreve(sTexto[antes], out, 0, max) : 0;
    const u8 *t = (const u8 *)sTexto[texto];
    while (*t && n < max - 1) {
        if (t[0] == '%' && t[1] == 's') {
            u16 nome[16];
            GetSpeciesNameIntoArray(especie, HEAP_ID_FIELD2, nome);
            for (int i = 0; i < 15 && nome[i] != EOS && n < max - 1; i++) out[n++] = nome[i];
            t += 2;
        } else {
            out[n++] = (u16)Letra(&t);
        }
    }
    out[n] = EOS;
}

// --- Criar os Pokemon
static void Poe(Pokemon *mon, int campo, u32 valor) {
    SetMonData(mon, campo, &valor);
}

static void PoeDono(Pokemon *mon, const char *dono, u8 mulher) {
    u16 nome[8];
    String *s = String_New(16, HEAP_ID_FIELD2);
    Escreve(dono, nome, 0, 8);
    CopyU16ArrayToString(s, nome);
    SetMonData(mon, MON_DATA_OT_NAME_STRING, s);
    String_Delete(s);
    Poe(mon, MON_DATA_OT_GENDER, mulher);
}

static void PoeIVs(Pokemon *mon, u16 a, u16 b) {
    for (int i = 0; i < 3; i++) {
        Poe(mon, MON_DATA_HP_IV + i, (a >> (5 * i)) & 31);
        Poe(mon, MON_DATA_SPEED_IV + i, (b >> (5 * i)) & 31);
    }
}

// As distribuicoes e o Platinum so gravam a Bola no campo antigo. SetMonData preenche tambem o de HGSS (0x86), e o PKHeX acusa.
static void PoeBola(Pokemon *mon, u8 bola) {
    Poe(mon, MON_DATA_POKEBALL, bola);
    BOOL aberto = AcquireMonLock(mon);
    u32 ordem = ((mon->box.personality & 0x3E000) >> 13) % 24;
    int d = ordem < 18 ? "\3\2\3\2\1\1"[ordem % 6] : 0; // lugar do bloco D
    ((u8 *)&mon->box.dataBlocks[d])[0x1E] = 0;
    ReleaseMonLock(mon, aberto);
}

// Como MGGive_Mon, com que o jogo entrega um presente de verdade.
static void CriaPresente(FieldSystem *fs, int g, Pokemon *mon) {
    const Presente *p = &sPresente[g];
    u32 dono = p->tid | ((u32)p->sid << 16), pid = p->pid;
    int i;
    while (!pid || (!p->pid && CalcShininessByOtIdAndPersonality(dono, pid))) pid = MTRandom();
    CreateMon(mon, p->especie, p->nivel, 0, TRUE, pid, OT_ID_PRESET, dono);
    PoeIVs(mon, LCRandom(), LCRandom());
    PoeDono(mon, p->dono, p->mulher);
    Poe(mon, MON_DATA_HELD_ITEM, p->item);
    Poe(mon, MON_DATA_FRIENDSHIP, p->amizade);
    Poe(mon, MON_DATA_MET_GAME, p->versao);
    PoeBola(mon, p->bola);
    for (i = 0; i < 4; i++) MonSetMoveInSlot(mon, p->golpes[i], i);
    if (g != G_REGIGIGAS) {
        Poe(mon, p->premier ? MON_DATA_PREMIER_RIBBON : MON_DATA_CLASSIC_RIBBON, 1);
        Save_SpecialRibbons_Get(fs->saveData)->ribbons[GetSpecialRibbonNo(p->premier ? RIBBON_PREMIER : RIBBON_CLASSIC)] = p->premier ? 0x3B : 0x40;
    }
    MonSetTrainerMemo(mon, Save_PlayerData_GetProfile(fs->saveData), 4, sub_02017FE4(MAPSECTYPE_EXTERNAL, p->local), HEAP_ID_FIELD2);
    CalcMonLevelAndStats(mon);
    Poe(mon, MON_DATA_HP, GetMonData(mon, MON_DATA_MAX_HP, NULL));
    if (g == G_ARCEUS) Save_VarsFlags_SetVar404C(Save_VarsFlags_Get(fs->saveData), TRUE); // o jogo original faz isso ao entregar este Arceus
}

static void CriaRegi(int r, Pokemon *mon) {
    const Regi *p = &sRegi[r];
    u32 dono = p->tid | ((u32)p->sid << 16), pid, s = MTRandom();
    u16 v[4];
    do {
        for (int i = 0; i < 4; i++) {
            s = s * 0x41C64E6D + 0x6073;
            v[i] = s >> 16;
        }
        pid = v[0] | ((u32)v[1] << 16);
    } while (CalcShininessByOtIdAndPersonality(dono, pid));
    CreateMon(mon, p->especie, 30, 0, TRUE, pid, OT_ID_PRESET, dono);
    PoeIVs(mon, v[2], v[3]);
    PoeDono(mon, p->dono, p->mulher);
    PoeBola(mon, p->bola);
    MonSetTrainerMemo(mon, NULL, 7, p->local, HEAP_ID_FIELD2); // data de hoje, nivel e lugar; nao mexe no dono
    Poe(mon, MON_DATA_MET_GAME, 12);                           // Platinum
    Poe(mon, MON_DATA_MET_TERRAIN, 5);                         // chao de caverna
    CalcMonLevelAndStats(mon);
    Poe(mon, MON_DATA_HP, GetMonData(mon, MON_DATA_MAX_HP, NULL));
}

// --- Entregar
static int Vagas(FieldSystem *fs) {
    return PARTY_SIZE - Party_GetCount(SaveArray_Party_Get(fs->saveData)) + PCStorage_CountEmptySpotsInAllBoxes(SaveArray_PCStorage_Get(fs->saveData));
}

// TRUE = foi para o PC
static BOOL Guarda(FieldSystem *fs, Pokemon *mon) {
    BOOL pc = !Party_AddMon(SaveArray_Party_Get(fs->saveData), mon);
    if (pc) PCStorage_PlaceMonInFirstEmptySlotInAnyBox(SaveArray_PCStorage_Get(fs->saveData), Mon_GetBoxMon(mon));
    UpdatePokedexWithReceivedSpecies(fs->saveData, mon);
    return pc;
}

// Como MGGive_ManaphyEgg: Ovo do Pokemon Ranger, no nome do jogador
static BOOL DaOvo(FieldSystem *fs) {
    Pokemon *mon = AllocMonZeroed(HEAP_ID_FIELD2);
    SetEggStats(mon, SPECIES_MANAPHY, MAPSEC_TWINLEAF_TOWN, Save_PlayerData_GetProfile(fs->saveData), 4, sub_02017FE4(MAPSECTYPE_EXTERNAL, MAPLOC(METLOC_POKEMON_RANGER)));
    BOOL pc = !Party_AddMon(SaveArray_Party_Get(fs->saveData), mon);
    if (pc) PCStorage_PlaceMonInFirstEmptySlotInAnyBox(SaveArray_PCStorage_Get(fs->saveData), Mon_GetBoxMon(mon));
    Heap_Free(mon);
    PoeMarca(fs, MARCA_OVO);
    return pc;
}

// --- Condicoes
static BOOL Noite(FieldSystem *fs) {
    int h = Field_GetTimeOfDay(fs);
    return h == RTC_TIMEOFDAY_NITE || h == RTC_TIMEOFDAY_LATE;
}

static Pokemon *NaEquipe(FieldSystem *fs, u16 especie, u16 golpe, BOOL chocado) {
    Party *equipe = SaveArray_Party_Get(fs->saveData);
    for (int i = 0; i < Party_GetCount(equipe); i++) {
        Pokemon *mon = Party_GetMonByIndex(equipe, i);
        if (GetMonData(mon, MON_DATA_IS_EGG, NULL)) continue;
        if (especie && GetMonData(mon, MON_DATA_SPECIES, NULL) != especie) continue;
        if (chocado && !GetMonData(mon, MON_DATA_EGG_LOCATION, NULL)) continue;
        if (golpe) {
            int k = 0;
            while (k < MAX_MON_MOVES && GetMonData(mon, MON_DATA_MOVE1 + k, NULL) != golpe) k++;
            if (k == MAX_MON_MOVES) continue;
        }
        return mon;
    }
    return NULL;
}

static BOOL Capturou(FieldSystem *fs, u16 especie) {
    return Pokedex_CheckMonCaughtFlag(Save_Pokedex_Get(fs->saveData), especie);
}

static BOOL TemItem(FieldSystem *fs, u16 item, int n) {
    return Bag_HasItem(Save_Bag_Get(fs->saveData), item, n, HEAP_ID_FIELD2);
}

static BOOL Pronta(FieldSystem *fs, int m) {
    switch (m) {
    case M_CELEBI:
        return Field_GetTimeOfDay(fs) == RTC_TIMEOFDAY_MORN && GetMonData(Party_GetMonByIndex(SaveArray_Party_Get(fs->saveData), 0), MON_DATA_FRIENDSHIP, NULL) == 255
            && !GetMonData(Party_GetMonByIndex(SaveArray_Party_Get(fs->saveData), 0), MON_DATA_IS_EGG, NULL);
    case M_ARCEUS:
        return Pokedex_GetSeenFormNum_Unown(Save_Pokedex_Get(fs->saveData), TRUE) >= 26 && *GetVarPointer(fs, VAR_UNK_4131) != 0; // 0 ate vencer o Red
    case M_PICHU:
        return NaEquipe(fs, SPECIES_PICHU, 0, TRUE) != NULL;
    case M_MEW:
        return NaEquipe(fs, SPECIES_MEWTWO, 0, FALSE) != NULL;
    case M_JIRACHI:
    case M_DARKRAI:
        return Noite(fs) && (m == M_JIRACHI || NaEquipe(fs, 0, MOVE_HYPNOSIS, FALSE) != NULL);
    case M_DEOXYS:
        return TemItem(fs, ITEM_MOON_STONE, 1);
    case M_SHAYMIN:
        return TemItem(fs, ITEM_LUM_BERRY, 5);
    case M_MANAPHY:
        return NaEquipe(fs, SPECIES_LAPRAS, 0, FALSE) != NULL;
    case M_TRIO:
        return Capturou(fs, SPECIES_RAIKOU) && Capturou(fs, SPECIES_ENTEI) && Capturou(fs, SPECIES_SUICUNE);
    case M_PIKACHU:
        return PlayerProfile_CountBadges(Save_PlayerData_GetProfile(fs->saveData)) >= 16 && NaEquipe(fs, SPECIES_PIKACHU, 0, FALSE) != NULL;
    case M_HEATRAN:
        return NaEquipe(fs, SPECIES_MAGMAR, 0, FALSE) != NULL;
    case M_REGIGIGAS:
        return NaEquipe(fs, SPECIES_REGIROCK, 0, FALSE) && NaEquipe(fs, SPECIES_REGICE, 0, FALSE) && NaEquipe(fs, SPECIES_REGISTEEL, 0, FALSE);
    case M_ENIGMA:
        return Capturou(fs, SPECIES_LATIOS) || Capturou(fs, SPECIES_LATIAS); // em SoulSilver, Latios e quem corre por Kanto
    }
    return TRUE;
}

static const s8 sPremio[M_QTD] = { G_CELEBI, G_ARCEUS, G_PICHU, G_MEW, G_JIRACHI, G_DEOXYS, G_SHAYMIN, G_DARKRAI, -1, G_RAIKOU, G_PIKACHU, G_HEATRAN, -1, -1, -1, G_REGIGIGAS, -1 };

static BOOL Feita(FieldSystem *fs, int m) {
    if (sPremio[m] >= 0) return Dado(fs, sPremio[m]);
    if (m == M_MANAPHY) return Marca(fs, MARCA_OVO);
    if (m == M_ENIGMA) return Marca(fs, MARCA_PEDRA);
    return Marca(fs, sTrocou[m - M_REGIROCK]);
}

// --- Conversa
enum { E_ABRE, E_ESPERA, E_SIMNAO, E_FECHA, E_ENTREGA, E_FRUTAS, E_NOITE, E_PEDRA, E_LUTA, E_LUTOU, E_EQUIPE, E_EQUIPE2, E_EQUIPE3, E_EQUIPE4, E_EQUIPE5, E_ESCOLHEU, E_TROCA, E_TROCA2, E_TROCA3, E_TROCA4, E_TROCA5, E_TROCOU, E_FIM };

typedef struct {
    int estado, depois, nao; // nao >= 0: a fala termina em pergunta, e este e o caminho do "Nao"
    u8 missao, presente, resta, impressora, aberta, pausa;
    s8 quem;
    u32 lutou;
    u8 *foto;
    Window janela;
    String *fala;
    struct ListMenu2D *menu;
    PartyMenuArgs *equipe;
    TRADE_ANIM_WORK cena;
    Pokemon *meu, *dele;
    PlayerProfile *perfil;
    u16 texto[512];
} Conversa;

static const WindowTemplate sSimNao = { .bgId = GF_BG_LYR_MAIN_3, .left = 25, .top = 13, .width = 6, .height = 4, .palette = 13, .baseTile = 0x021F };
static const OverlayManagerTemplate sTroca = { TradeSequence_Init, TradeSequence_Main, TradeSequence_Exit, FS_OVERLAY_ID(OVY_71) };
static u8 sOcupado, sEspera, sDica;
static u8 sRegiEmLuta; // 1 a 3 durante a batalha; lido por RemixLutaRegi
static u16 sMapa;

static void Diz2(Conversa *e, int antes, int texto, u16 especie, int depois) {
    Monta(texto, antes, especie, e->texto, 512);
    e->estado = E_ABRE;
    e->depois = depois;
    e->nao = -1;
}
static void Diz(Conversa *e, int texto, int depois) {
    Diz2(e, -1, texto, 0, depois);
}
static void Pergunta(Conversa *e, int texto, u16 especie, int sim, int nao) {
    Diz2(e, -1, texto, especie, sim);
    e->nao = nao;
}

static void MostraFoto(FieldSystem *fs, Conversa *e, Pokemon *mon) {
    LoadUserFrameGfx1(fs->bgConfig, GF_BG_LYR_MAIN_3, 0x3D9, 11, 0, HEAP_ID_FIELD1);
    e->foto = (u8 *)DrawPokemonPicFromMon(fs->bgConfig, GF_BG_LYR_MAIN_3, 10, 5, 11, 0x3D9, mon, HEAP_ID_FIELD1);
}
static void EscondeFoto(Conversa *e) {
    if (e->foto) *e->foto = 1; // a janela some sozinha
    e->foto = NULL;
}

// Fala o texto e entrega "quantos" presentes seguidos, se houver espaco.
static void Entrega(FieldSystem *fs, Conversa *e, int texto, int presente, int quantos) {
    if (Vagas(fs) < quantos) {
        Diz(e, quantos > 1 ? T_CHEIO3 : T_CHEIO, E_FIM);
        return;
    }
    e->presente = presente;
    e->resta = quantos;
    Diz(e, texto, E_ENTREGA);
}

static void Comeca(FieldSystem *fs, Conversa *e) {
    int m = e->missao;
    BOOL pronta = m < M_QTD && Pronta(fs, m), feita = m < M_QTD && Feita(fs, m);
    switch (m) {
    case M_CELEBI: Entrega(fs, e, T_CELEBI, G_CELEBI, 1); break;
    case M_ARCEUS:
        if (feita) Diz(e, T_ARCEUS_FIM, E_FIM);
        else if (pronta) Entrega(fs, e, T_ARCEUS, G_ARCEUS, 1);
        else Diz(e, T_ARCEUS_FALTA, E_FIM);
        break;
    case M_PICHU: Entrega(fs, e, T_PICHU, G_PICHU, 1); break;
    case M_MEW:
        if (feita) Diz(e, T_MEW_FIM, E_FIM);
        else if (pronta) Entrega(fs, e, T_MEW, G_MEW, 1);
        else Diz(e, T_MEW_FALTA, E_FIM);
        break;
    case M_JIRACHI:
        if (feita) Diz(e, T_JIRACHI_FIM, E_FIM);
        else if (!pronta) Diz(e, T_JIRACHI_DIA, E_FIM);
        else if (Marca(fs, MARCA_NOITE_HOJE)) Diz(e, T_JIRACHI_HOJE, E_FIM);
        else if (Marca(fs, MARCA_NOITE(1))) Entrega(fs, e, T_JIRACHI, G_JIRACHI, 1);
        else Diz(e, Marca(fs, MARCA_NOITE(0)) ? T_JIRACHI_2 : T_JIRACHI_1, E_NOITE);
        break;
    case M_DEOXYS: Entrega(fs, e, T_DEOXYS, G_DEOXYS, 1); break;
    case M_SHAYMIN: Pergunta(e, T_SHAYMIN, 0, E_FRUTAS, T_SHAYMIN_NAO); break;
    case M_DARKRAI:
        if (feita) Diz(e, T_DARKRAI_FIM, E_FIM);
        else if (pronta) Entrega(fs, e, T_DARKRAI, G_DARKRAI, 1);
        else Diz(e, Noite(fs) ? T_DARKRAI_FALTA : T_DARKRAI_DIA, E_FIM);
        break;
    case M_MANAPHY: Entrega(fs, e, T_MANAPHY, G_QTD, 1); break;
    case M_TRIO:
        if (feita) Diz(e, T_TRIO_FIM, E_FIM);
        else if (pronta) Entrega(fs, e, T_TRIO, G_RAIKOU, 3);
        else Diz(e, T_TRIO_FALTA, E_FIM);
        break;
    case M_PIKACHU: Entrega(fs, e, T_PIKACHU, G_PIKACHU, 1); break;
    case M_HEATRAN:
        if (feita) Diz(e, T_HEATRAN_FIM, E_FIM);
        else if (pronta) Entrega(fs, e, T_HEATRAN, G_HEATRAN, 1);
        else Diz(e, T_HEATRAN_FALTA, E_FIM);
        break;
    case M_REGIGIGAS:
        if (feita) Diz(e, T_GIGA_FIM, E_FIM);
        else if (pronta) Entrega(fs, e, T_GIGA, G_REGIGIGAS, 1);
        else Diz(e, T_GIGA_FALTA, E_FIM);
        break;
    case M_REGIROCK:
    case M_REGICE:
    case M_REGISTEEL:
        if (feita) Diz(e, T_REGI_FIM, E_FIM);
        else if (Marca(fs, MARCA_VENCEU(m - M_REGIROCK))) Pergunta(e, T_REGI_TROCA, sRegi[m - M_REGIROCK].especie, E_EQUIPE, T_REGI_NAO);
        else Pergunta(e, T_REGIROCK + m - M_REGIROCK, 0, E_LUTA, T_REGI_NAO);
        break;
    default: { // entregador: primeiro a Pedra Enigma, depois uma pista por conversa
        if (!Feita(fs, M_ENIGMA) && Pronta(fs, M_ENIGMA)) {
            BOOL cabe = Bag_HasSpaceForItem(Save_Bag_Get(fs->saveData), ITEM_ENIGMA_STONE, 1, HEAP_ID_FIELD2);
            Diz2(e, T_OLA, cabe ? T_PEDRA : T_PEDRA_CHEIA, 0, cabe ? E_PEDRA : E_FIM);
            break;
        }
        int i;
        for (i = 0; i < M_QTD && Feita(fs, sDica % M_QTD); i++) sDica++;
        if (i == M_QTD) Diz(e, T_SEM_DICA, E_FIM);
        else Diz2(e, T_OLA, T_DICA_CELEBI + sDica++ % M_QTD, 0, E_FIM);
        break;
    }
    }
}

// Entrega um presente e fala; o trio volta aqui tres vezes.
static void EntregaUm(FieldSystem *fs, Conversa *e) {
    EscondeFoto(e);
    if (!e->resta) {
        e->estado = E_FIM;
        return;
    }
    if (e->presente == G_QTD) {
        DaOvo(fs);
        Diz(e, T_OVO, E_ENTREGA);
    } else {
        Pokemon *mon = AllocMonZeroed(HEAP_ID_FIELD2);
        u16 especie = sPresente[e->presente].especie;
        CriaPresente(fs, e->presente, mon);
        BOOL pc = Guarda(fs, mon);
        PoeMarca(fs, MARCA_DADO(e->presente));
        PSPNativeMemLog("[EVENTOS] %s: entregue (%s)", sPresente[e->presente].dono, pc ? "PC" : "equipe");
        MostraFoto(fs, e, mon);
        Heap_Free(mon);
        Diz2(e, -1, T_RECEBEU, especie, E_ENTREGA);
        if (pc) {
            int n = 0;
            while (e->texto[n] != EOS) n++;
            e->texto[n++] = 0x25BC;
            Monta(T_PC, -1, especie, e->texto + n, 512 - n);
        }
        e->presente++;
    }
    e->resta--;
    PlayFanfare(SEQ_ME_ITEM);
}

// Diz por que o Pokemon escolhido nao serve, ou pede a confirmacao.
static void Escolheu(FieldSystem *fs, Conversa *e) {
    Party *equipe = SaveArray_Party_Get(fs->saveData);
    if (e->quem < 0) {
        Diz(e, T_REGI_NAO, E_FIM);
        return;
    }
    Pokemon *mon = Party_GetMonByIndex(equipe, e->quem);
    u16 item = GetMonData(mon, MON_DATA_HELD_ITEM, NULL);
    int outros = 0;
    for (int i = 0; i < Party_GetCount(equipe); i++) {
        Pokemon *o = Party_GetMonByIndex(equipe, i);
        if (i != e->quem && !GetMonData(o, MON_DATA_IS_EGG, NULL) && GetMonData(o, MON_DATA_HP, NULL)) outros++;
    }
    if (GetMonData(mon, MON_DATA_IS_EGG, NULL)) Diz(e, T_REGI_OVO, E_EQUIPE);
    else if (!outros) Diz(e, T_REGI_ULTIMO, E_EQUIPE);
    else if (RemixUnicoComMO(equipe, e->quem)) Diz(e, T_REGI_MO, E_EQUIPE);
    else if (item && !Bag_HasSpaceForItem(Save_Bag_Get(fs->saveData), item, 1, HEAP_ID_FIELD2)) Diz(e, T_REGI_BOLSA, E_EQUIPE);
    else Pergunta(e, T_REGI_CERTO, GetMonData(mon, MON_DATA_SPECIES, NULL), E_TROCA, T_REGI_NAO);
}

// Troca de verdade no save e prepara a animacao do jogo (a mesma das trocas com personagens).
static void Troca(FieldSystem *fs, Conversa *e) {
    Party *equipe = SaveArray_Party_Get(fs->saveData);
    Pokemon *mon = Party_GetMonByIndex(equipe, e->quem);
    int r = e->missao - M_REGIROCK, h = Field_GetTimeOfDay(fs);
    u16 item = GetMonData(mon, MON_DATA_HELD_ITEM, NULL), nome[8];
    if (item) {
        Bag_AddItem(Save_Bag_Get(fs->saveData), item, 1, HEAP_ID_FIELD2);
        Poe(mon, MON_DATA_HELD_ITEM, ITEM_NONE);
    }
    e->meu = AllocMonZeroed(HEAP_ID_FIELD2);
    e->dele = AllocMonZeroed(HEAP_ID_FIELD2);
    CopyPokemonToPokemon(mon, e->meu);
    CriaRegi(r, e->dele);
    Party_SafeCopyMonToSlot_ResetAprijuiceModifiers(equipe, e->quem, e->dele);
    UpdatePokedexWithReceivedSpecies(fs->saveData, e->dele);
    PoeMarca(fs, sTrocou[r]);
    e->perfil = PlayerProfile_New(HEAP_ID_FIELD2);
    PlayerProfile_Init(e->perfil);
    Escreve(sRegi[r].dono, nome, 0, 8);
    Save_Profile_PlayerName_Set(e->perfil, nome);
    PlayerProfile_SetTrainerGender(e->perfil, sRegi[r].mulher);
    e->cena.my_boxmon = Mon_GetBoxMon(e->meu);
    e->cena.trade_boxmon = Mon_GetBoxMon(e->dele);
    e->cena.trade_profile = e->perfil;
    e->cena.is_ingame = 1;
    e->cena.options = Save_PlayerData_GetOptionsAddr(fs->saveData);
    e->cena.time_of_day = h == RTC_TIMEOFDAY_MORN || h == RTC_TIMEOFDAY_DAY ? 0 : h == RTC_TIMEOFDAY_EVE ? 1 : 2;
}

// Chamado no fim de EnemyTrainerSet_Init (trainer_data.c): poe o nome e a equipe do dono do Regi, dois niveis acima do mais forte do jogador.
void RemixLutaRegi(BattleSetup *luta, enum HeapID heapID) {
    if (!sRegiEmLuta) return;
    const Inimigo *t = sTime[sRegiEmLuta - 1];
    Party *minha = SaveArray_Party_Get(SaveData_Get());
    Pokemon *mon = AllocMonZeroed(heapID);
    u32 nivel = 0, v;
    for (int i = 0; i < Party_GetCount(minha); i++) {
        v = GetMonData(Party_GetMonByIndex(minha, i), MON_DATA_LEVEL, NULL);
        if (v > nivel) nivel = v;
    }
    nivel = nivel < 48 ? 50 : nivel > 88 ? 90 : nivel + 2;
    Escreve(sRegi[sRegiEmLuta - 1].dono, luta->trainer[BATTLER_ENEMY].name, 0, 8);
    luta->trainer[BATTLER_ENEMY].data.npoke = 5;
    luta->trainer[BATTLER_ENEMY].data.aiFlags = 7;
    Party_InitWithMaxSize(luta->party[BATTLER_ENEMY], PARTY_SIZE);
    for (int i = 0; i < 5; i++) {
        u32 pid;
        do pid = MTRandom();
        while (GetNatureFromPersonality(pid) != t[i].nature);
        CreateMon(mon, t[i].especie, i == 4 ? nivel : nivel - 1, 31, TRUE, pid, OT_ID_RANDOM_NO_SHINY, 0);
        for (int k = 0; k < 6; k++) Poe(mon, MON_DATA_HP_EV + k, t[i].ev[k]);
        for (int k = 0; k < 4; k++) MonSetMoveInSlot(mon, t[i].golpes[k], k);
        Poe(mon, MON_DATA_HELD_ITEM, t[i].item);
        CalcMonLevelAndStats(mon);
        Poe(mon, MON_DATA_HP, GetMonData(mon, MON_DATA_MAX_HP, NULL));
        Party_AddMon(luta->party[BATTLER_ENEMY], mon);
    }
    Heap_Free(mon);
}

static void Para(FieldSystem *fs) {
    fs->textbox_open = TRUE;
    MapObjectManager_PauseAllMovement(fs->mapObjectManager);
}

static BOOL Task_Conversa(TaskManager *tm) {
    FieldSystem *fs = TaskManager_GetFieldSystem(tm);
    Conversa *e = TaskManager_GetEnvironment(tm);
    Options *opcoes = Save_PlayerData_GetOptionsAddr(fs->saveData);
    switch (e->estado) {
    case E_ABRE:
        Para(fs);
        InitWindow(&e->janela);
        DialogBox_AddWindowToLayer3(fs->bgConfig, &e->janela, GF_BG_LYR_MAIN_3);
        DialogBox_LoadFrame(&e->janela, opcoes);
        e->fala = String_New(512, HEAP_ID_FIELD2);
        CopyU16ArrayToString(e->fala, e->texto);
        e->impressora = DialogBox_PrintMessage(&e->janela, e->fala, opcoes, TRUE);
        e->estado = E_ESPERA;
        break;
    case E_ESPERA:
        if (!DialogBox_IsPrintFinished(e->impressora) || IsFanfarePlaying()) break;
        if (e->nao >= 0) {
            LoadUserFrameGfx1(fs->bgConfig, GF_BG_LYR_MAIN_3, 0x3D9, 11, 0, HEAP_ID_FIELD1);
            e->menu = Std_CreateYesNoMenu(fs->bgConfig, &sSimNao, 0x3D9, 11, HEAP_ID_FIELD1);
            e->estado = E_SIMNAO;
        } else if ((gSystem.newKeys & (PAD_BUTTON_A | PAD_BUTTON_B)) || (gSystem.simulatedInputs & PAD_BUTTON_A)) {
            e->estado = E_FECHA;
        }
        break;
    case E_SIMNAO: {
        int r = Handle2dMenuInput_DeleteOnFinish(e->menu, HEAP_ID_FIELD1);
        if (r == LIST_NOTHING_CHOSEN) break;
        e->menu = NULL;
        e->lutou = r != 0;
        e->estado = E_FECHA;
        break;
    }
    case E_FECHA: {
        BOOL recusou = e->nao >= 0 && e->lutou;
        ClearFrameAndWindow2(&e->janela, 0);
        RemoveWindow(&e->janela);
        String_Delete(e->fala);
        e->fala = NULL;
        e->estado = e->depois;
        if (recusou) Diz(e, e->nao, E_FIM);
        break;
    }
    case E_ENTREGA:
        // Dois retratos usam os mesmos recursos: o proximo so abre depois que o anterior sumiu de vez, senao o jogo trava.
        if (e->foto) {
            EscondeFoto(e);
            e->pausa = 10;
        }
        if (e->pausa) {
            e->pausa--;
            break;
        }
        EntregaUm(fs, e);
        break;
    case E_FRUTAS:
        if (Vagas(fs)) Bag_TakeItem(Save_Bag_Get(fs->saveData), ITEM_LUM_BERRY, 5, HEAP_ID_FIELD2);
        Entrega(fs, e, T_SHAYMIN_OK, G_SHAYMIN, 1);
        break;
    case E_NOITE:
        PoeMarca(fs, MARCA_NOITE(Marca(fs, MARCA_NOITE(0)) ? 1 : 0));
        PoeMarca(fs, MARCA_NOITE_HOJE);
        e->estado = E_FIM;
        break;
    case E_PEDRA: // como MGGive_Item
        Bag_AddItem(Save_Bag_Get(fs->saveData), ITEM_ENIGMA_STONE, 1, HEAP_ID_FIELD2);
        sub_02066B9C(Save_VarsFlags_Get(fs->saveData), 0);
        PoeMarca(fs, MARCA_PEDRA);
        PlayFanfare(SEQ_ME_ITEM);
        Diz(e, T_PEDRA_OK, E_FIM);
        break;

    case E_LUTA:
        sRegiEmLuta = e->missao - M_REGIROCK + 1;
        e->estado = E_LUTOU;
        SetupAndStartTrainerBattle(tm, sRegi[e->missao - M_REGIROCK].treinador, 0, 0, 0, 0, HEAP_ID_FIELD2, &e->lutou);
        sRegiEmLuta = 0;
        break;
    case E_LUTOU:
        if (!IsBattleResultWin(e->lutou)) { // derrota: o Centro Pokemon, como nas batalhas do original
            e->estado = E_FIM;
            CallTask_Blackout(tm);
            break;
        }
        PoeMarca(fs, MARCA_VENCEU(e->missao - M_REGIROCK));
        Para(fs);
        Pergunta(e, T_REGI_TROCA, sRegi[e->missao - M_REGIROCK].especie, E_EQUIPE, T_REGI_NAO);
        {
            u16 *t = Heap_Alloc(HEAP_ID_FIELD2, sizeof(e->texto));
            Monta(T_REGI_GANHOU, -1, 0, t, 128);
            int n = 0;
            while (t[n] != EOS) n++;
            t[n++] = 0x25BC;
            for (int i = 0; n < 511 && e->texto[i] != EOS; i++) t[n++] = e->texto[i];
            t[n] = EOS;
            memcpy(e->texto, t, sizeof(e->texto));
            Heap_Free(t);
        }
        break;

    case E_EQUIPE:
        PaletteFadeUntilFinished(tm);
        e->estado++;
        break;
    case E_EQUIPE2:
        CallTask_LeaveOverworld(tm);
        e->estado++;
        break;
    case E_EQUIPE3:
        e->equipe = PartyMenu_LaunchApp_Unk2(HEAP_ID_FIELD2, fs);
        e->estado++;
        break;
    case E_EQUIPE4:
        if (FieldSystem_ApplicationIsRunning(fs)) break;
        e->quem = e->equipe->partySlot < Party_GetCount(SaveArray_Party_Get(fs->saveData)) ? (s8)e->equipe->partySlot : -1;
        Heap_Free(e->equipe);
        CallTask_RestoreOverworld(tm);
        e->estado++;
        break;
    case E_EQUIPE5:
        CallTask_FadeFromBlack(tm);
        e->estado++;
        break;
    case E_ESCOLHEU:
        Para(fs);
        Escolheu(fs, e);
        break;

    case E_TROCA:
        Troca(fs, e);
        PaletteFadeUntilFinished(tm);
        e->estado++;
        break;
    case E_TROCA2:
        CallTask_LeaveOverworld(tm);
        e->estado++;
        break;
    case E_TROCA3:
        CallApplicationAsTask(tm, &sTroca, &e->cena);
        e->estado++;
        break;
    case E_TROCA4:
        CallTask_RestoreOverworld(tm);
        e->estado++;
        break;
    case E_TROCA5:
        CallTask_FadeFromBlack(tm);
        e->estado++;
        break;
    case E_TROCOU:
        Heap_Free(e->meu);
        Heap_Free(e->dele);
        Heap_Free(e->perfil);
        Diz(e, T_REGI_FIM, E_FIM);
        break;

    case E_FIM:
        EscondeFoto(e);
        fs->textbox_open = FALSE;
        MapObjectManager_UnpauseAllMovement(fs->mapObjectManager);
        sOcupado = FALSE;
        Heap_Free(e);
        return TRUE;
    }
    return FALSE;
}

// --- Encaixes no mapa
static BOOL Livre(FieldSystem *fs) {
    if (!fs || !fs->saveData || !fs->location || !fs->playerAvatar || !fs->mapObjectManager || sOcupado) return FALSE;
    if (!P3DS_CfgInt("event_mons", 0) || !Marca(fs, FLAG_GAME_CLEAR)) return FALSE;
    if (!FieldSystem_IsPlayerMovementAllowed(fs) || fs->mapLoadType != MAP_LOAD_TYPE_OVERWORLD) return FALSE;
    u32 ms = PlayerAvatar_GetPlayerMoveState(fs->playerAvatar);
    return ms == PLAYER_MOVE_STATE_END || ms == PLAYER_MOVE_STATE_NONE;
}

// Todo quadro no mapa: poe os personagens que faltam. O jogo original os tira sozinho quando o mapa muda.
void RemixEventosPasso(FieldSystem *fs) {
    if (!fs || !fs->location || !fs->mapObjectManager) return;
    if (sMapa != fs->location->mapId) {
        sMapa = fs->location->mapId;
        sEspera = 0;
    }
    // Antes de o jogador poder andar (ainda na transicao), como os personagens do original.
    if (!fs->runningFieldMap || fs->processManager->isPaused || sOcupado || !fs->saveData || !fs->playerAvatar) return;
    if (fs->mapLoadType != MAP_LOAD_TYPE_OVERWORLD || !P3DS_CfgInt("event_mons", 0) || !Marca(fs, FLAG_GAME_CLEAR)) return;
    if (sEspera < 2) {
        sEspera++;
        return;
    }
    for (int i = 0; i < QTD_LUGARES; i++) {
        const Lugar *l = &sLugar[i];
        int dx = (int)PlayerAvatar_GetXCoord(fs->playerAvatar) - l->x, dz = (int)PlayerAvatar_GetZCoord(fs->playerAvatar) - l->z;
        if (l->mapa != sMapa || l->tipo != NOVO || dx * dx + dz * dz > 24 * 24 || (!dx && !dz)) continue;
        if (dx * dx + dz * dz <= 2 && (gSystem.heldKeys & (PAD_KEY_UP | PAD_KEY_DOWN | PAD_KEY_LEFT | PAD_KEY_RIGHT))) continue; // pode estar entrando ali agora
        LocalMapObject *o = MapObjectManager_GetFirstActiveObjectByID(fs->mapObjectManager, OBJ_ID(i));
        if (o) {
            // O chao pode carregar depois do personagem: enquanto falta a altura, tenta de novo.
            if (MapObject_GetFlagsBitsMask(o, MAPOBJECTFLAG_UNK12)) sub_02060F78(o);
            continue;
        }
        LocalMapObject *ali = MapObjectManager_GetFirstObjectWithXAndZ(fs->mapObjectManager, l->x, l->z, TRUE);
        if (ali && MapObject_GetID(ali) != obj_partner_poke) continue; // o Pokemon que segue sai dali no primeiro passo
        ObjectEvent ev;
        memset(&ev, 0, sizeof(ev));
        ev.id = OBJ_ID(i);
        ev.spriteId = l->sprite;
        ev.movement = l->dir;
        ev.facingDirection = l->missao == M_ENTREGADOR ? 3 : 1;
        ev.x = l->x;
        ev.z = l->z;
        o = MapObject_CreateFromObjectEventWithId(fs->mapObjectManager, OBJ_ID(i), 1, sMapa, &ev);
        if (o) {
            // Onde ha dois andares no mesmo quadrado (Torre Queimada), fica no do jogador.
            VecFx32 lugar;
            MapObject_CopyPositionVector(o, &lugar);
            lugar.y = MapObject_GetPositionVectorYCoord(PlayerAvatar_GetMapObject(fs->playerAvatar));
            MapObject_SetPositionVector(o, &lugar);
            sub_02060F78(o);
            MapObject_SetVisible(o, FALSE); // nome trocado na decompilacao: FALSE mostra
            PSPNativeMemLog("[EVENTOS] personagem %d no mapa %d em %d,%d altura %d (jogador %d)", i, (int)sMapa, (int)l->x, (int)l->z, (int)MapObject_GetYCoord(o), (int)MapObject_GetYCoord(PlayerAvatar_GetMapObject(fs->playerAvatar)));
        }
    }
}

// A no mapa. TRUE = a conversa e nossa, e o jogo original nao recebe o botao.
BOOL RemixEventosFala(FieldSystem *fs, u16 teclas) {
    if (!(teclas & PAD_BUTTON_A) || !Livre(fs)) return FALSE;
    int dir = (int)PlayerAvatar_GetFacingDirection(fs->playerAvatar);
    int x = (int)PlayerAvatar_GetXCoord(fs->playerAvatar) + (dir == 3) - (dir == 2);
    int z = (int)PlayerAvatar_GetZCoord(fs->playerAvatar) + (dir == 1) - (dir == 0);
    LocalMapObject *o = MapObjectManager_GetFirstObjectWithXAndZ(fs->mapObjectManager, x, z, FALSE);
    for (int i = 0; i < QTD_LUGARES; i++) {
        const Lugar *l = &sLugar[i];
        if (l->mapa != fs->location->mapId) continue;
        if (l->tipo == NOVO) {
            if (!o || MapObject_GetID(o) != OBJ_ID(i)) continue;
        } else {
            if (l->x && (l->x != x || l->z != z)) continue;
            if (l->tipo == DO_JOGO && (!o || MapObject_GetSpriteID(o) != l->sprite)) continue;
            if (Feita(fs, l->missao) || !Pronta(fs, l->missao)) continue;
        }
        if (o) MapObject_SetFacingDirection(o, dir ^ 1);
        Conversa *e = Heap_Alloc(HEAP_ID_FIELD2, sizeof(Conversa));
        memset(e, 0, sizeof(Conversa));
        e->missao = l->missao;
        Comeca(fs, e);
        sOcupado = TRUE;
        PlaySE(SEQ_SE_DP_SELECT);
        FieldSystem_CreateTask(fs, Task_Conversa, e);
        return TRUE;
    }
    return FALSE;
}
