// HGSS Remix: funcoes novas (gancho 9561). Decisoes em docs/MUDANCAS.md. Cada uma e uma opcao do menu L + R + Y.
#include "global.h"

#include "constants/charcode.h"
#include "constants/items.h"
#include "constants/moves.h"

#include "bag.h"
#include "field_system.h"
#include "field/draw_map_name.h"
#include "screen_fade.h"
#include "item.h"
#include "move.h"
#include "party.h"
#include "math_util.h"
#include "player_data.h"
#include "pokedex.h"
#include "save_arrays.h"
#include "pm_string.h"
#include "pokemon.h"
#include "pokemon_storage_system.h"
#include "save.h"
#include "save_vars_flags.h"
#include "sys_flags.h"

extern int P3DS_CfgInt(const char *key, int def);
extern void P3DS_Toast(const char *text);
extern void PSPNativeMemLog(const char *fmt, ...);
int RemixNumero(char *out, int v);

// Texto do jogo -> Latin-1, para os avisos do port.
int RemixTexto(const u16 *c, char *out, int max) {
    int n = 0;
    while (*c != 0xFFFF && n < max - 1) {
        u16 ch = *c++;
        if (ch >= CHAR_A && ch <= CHAR_A + 25) out[n++] = 'A' + (ch - CHAR_A);
        else if (ch >= CHAR_a && ch <= CHAR_a + 25) out[n++] = 'a' + (ch - CHAR_a);
        else if (ch >= CHAR_0 && ch <= CHAR_0 + 9) out[n++] = '0' + (ch - CHAR_0);
        else if (ch >= 0x15F && ch <= 0x19E) out[n++] = (char)(ch - 0x15F + 0xC0);
        else if (ch == CHAR_PERIOD) out[n++] = '.';
        else if (ch == CHAR_HYPHEN) out[n++] = '-';
        else out[n++] = ' ';
    }
    out[n] = 0;
    return n;
}

static int Junta(char *out, int n, int max, const char *t) {
    while (*t && n < max - 1) out[n++] = *t++;
    out[n] = 0;
    return n;
}

int RemixNomeItem(u16 item, char *out, int max, enum HeapID heapID) {
    String *s = String_New(40, heapID);
    GetItemNameIntoString(s, item, heapID);
    int n = RemixTexto(String_cstr(s), out, max);
    String_Delete(s);
    return n;
}

// Aviso da Habilidade Pegar (e Coleta de Mel), como no emerald3ds: de volta ao mapa, uma etiqueta no alto a esquerda diz
// "ZIGZAGOON achou Pocao!", um Pokemon de cada vez. Nao espera botao. Com conversa, menu, transicao ou a placa do lugar na
// tela ela sai, e depois volta inteira. A plataforma desenha P3DS_PegarTexto.
#define PEGAR_ESPERA 8 // quadros de mapa livre antes de aparecer (30 por segundo)
#define PEGAR_TEMPO  90

extern volatile char P3DS_PegarTexto[64];
static u16 sAchou[PARTY_SIZE]; // o que cada um achou e ainda falta contar
static u8 sPegarTempo;

void RemixAvisoPegar(Pokemon *mon, int lugar) {
    if (lugar >= 0 && lugar < PARTY_SIZE && P3DS_CfgInt("pickup_note", 0)) sAchou[lugar] = GetMonData(mon, MON_DATA_HELD_ITEM, NULL);
}

static BOOL MapaLivre(FieldSystem *fs) {
    return FieldSystem_IsPlayerMovementAllowed(fs) && IsPaletteFadeFinished()
        && !(fs->unk4 && fs->unk4->drawMapNameInfo && fs->unk4->drawMapNameInfo->onScreen);
}

// Todo quadro no mapa (field_system.c).
void RemixPegarPasso(FieldSystem *fs) {
    int i = PARTY_SIZE;
    Party *equipe = SaveArray_Party_Get(fs->saveData);
    // Na batalha esta funcao tambem roda, e a equipe do save ainda e a de antes dela: so olha os itens com o mapa livre.
    if (MapaLivre(fs)) for (i = 0; i < PARTY_SIZE; i++) {
        // Entregue ou trocado depois da batalha: ja nao e novidade.
        if (sAchou[i] && (i >= Party_GetCount(equipe) || GetMonData(Party_GetMonByIndex(equipe, i), MON_DATA_HELD_ITEM, NULL) != sAchou[i])) sAchou[i] = 0;
        if (sAchou[i]) break;
    }
    if (i == PARTY_SIZE) {
        P3DS_PegarTexto[0] = 0;
        sPegarTempo = 0;
        return;
    }
    if (++sPegarTempo < PEGAR_ESPERA) return;
    if (sPegarTempo >= PEGAR_ESPERA + PEGAR_TEMPO) {
        P3DS_PegarTexto[0] = 0;
        sPegarTempo = 0;
        sAchou[i] = 0;
    } else if (!P3DS_PegarTexto[0]) {
        u16 apelido[12];
        char t[64];
        GetMonData(Party_GetMonByIndex(equipe, i), MON_DATA_NICKNAME, apelido);
        apelido[11] = 0xFFFF;
        int n = RemixTexto(apelido, t, sizeof(t));
        n = Junta(t, n, sizeof(t), " achou ");
        n += RemixNomeItem(sAchou[i], t + n, sizeof(t) - n - 1, HEAP_ID_DEFAULT);
        n = Junta(t, n, sizeof(t), "!");
        for (; n >= 0; n--) P3DS_PegarTexto[n] = t[n]; // a primeira letra por ultimo: ela liga o desenho
        PSPNativeMemLog("[PEGAR] %s", t);
    }
}

// Soltar no PC (ov14_021EC150): guarda antes o item na Bolsa. r0 = tela do PC: +4 Caixas, +8 equipe; posicao 30 em diante = equipe.
void RemixSoltar(u32 *tela, u32 caixa, u32 posicao) {
    PCStorage *pc = (PCStorage *)tela[1];
    Party *equipe = (Party *)tela[2];
    BoxPokemon *mon = posicao < 30 ? PCStorage_GetMonByIndexPair(pc, caixa, posicao) : Mon_GetBoxMon(Party_GetMonByIndex(equipe, posicao - 30));
    u16 item = GetBoxMonData(mon, MON_DATA_HELD_ITEM, NULL);
    if (item != ITEM_NONE && P3DS_CfgInt("release_item", 0)
        && Bag_AddItem(Save_Bag_Get(SaveData_Get()), item, 1, HEAP_ID_DEFAULT)) {
        char t[80];
        int n = RemixNomeItem(item, t, sizeof(t), HEAP_ID_DEFAULT);
        Junta(t, n, sizeof(t), " foi para a Bolsa");
        P3DS_Toast(t);
    }
    if (posicao < 30) PCStorage_DeleteBoxMonByIndexPair(pc, caixa, posicao);
    else Party_RemoveMon(equipe, posicao - 30);
}

// --- experiencia
// Nivel mais alto da equipe do proximo lider, em ordem crescente (chefes_remix.json e trainers.json).
// Oito de Johto, o Campeao e os oito de Kanto. Confere: teste_funcoes.py.
static const u8 sNivelOriginal[17] = { 13, 17, 19, 25, 31, 34, 35, 41, 50, 50, 53, 54, 54, 55, 56, 59, 60 };
static const u8 sNivelRemix[17] = { 15, 19, 23, 28, 35, 36, 39, 46, 58, 58, 58, 60, 61, 64, 65, 68, 70 };

int RemixNivelMaximo(void) {
    if (!P3DS_CfgInt("level_cap", 0)) return MAX_LEVEL;
    SaveData *save = SaveData_Get();
    int n = PlayerProfile_CountBadges(Save_PlayerData_GetProfile(save));
    if (n >= 8 && CheckGameClearFlag(Save_VarsFlags_Get(save))) n++;
    if (n > 16) return MAX_LEVEL;
    return (P3DS_CfgInt("boss_teams", 0) ? sNivelRemix : sNivelOriginal)[n];
}

// EXP que o Pokemon recebe de verdade: bonus da opcao e limite de nivel.
u32 RemixExp(Pokemon *mon, u32 exp) {
    static const u8 bonus[4] = { 100, 125, 150, 200 };
    static u8 avisado;
    int m = P3DS_CfgInt("exp_mult", 0);
    if (m > 0 && m < 4) exp = exp * bonus[m] / 100;
    int maximo = RemixNivelMaximo();
    if (maximo >= MAX_LEVEL || !exp) return exp;
    u32 teto = GetMonExpBySpeciesAndLevel(GetMonData(mon, MON_DATA_SPECIES, NULL), maximo);
    u32 tem = GetMonData(mon, MON_DATA_EXPERIENCE, NULL);
    if (tem + exp <= teto) return exp;
    if (avisado != maximo) {
        char t[32];
        int n = Junta(t, 0, sizeof(t), "Limite: n\355vel ");
        t[n++] = '0' + maximo / 10;
        t[n++] = '0' + maximo % 10;
        t[n] = 0;
        P3DS_Toast(t);
        avisado = maximo;
    }
    return tem >= teto ? 0 : teto - tem;
}

// Compart. Exp.: 0 = como no original; 1 = Geracao 6; 2 = equilibrado. So vale com o item na Bolsa ou com alguem da equipe,
// ou desde o inicio do jogo com exp_share_start, que faz de conta que voce ja tem o item (sozinha, usa a Geracao 6).
int RemixCompartExp(Party *equipe, enum HeapID heapID) {
    int modo = P3DS_CfgInt("exp_share6", 0);
    if (P3DS_CfgInt("exp_share_start", 0)) return modo == 2 ? 2 : 1;
    if (modo < 1 || modo > 2) return 0;
    for (int i = 0; i < Party_GetCount(equipe); i++) {
        if (GetMonData(Party_GetMonByIndex(equipe, i), MON_DATA_HELD_ITEM, NULL) == ITEM_EXP__SHARE) return modo;
    }
    return Bag_HasItem(Save_Bag_Get(SaveData_Get()), ITEM_EXP__SHARE, 1, heapID) ? modo : 0;
}

BOOL RemixRecebeExp(Pokemon *mon) {
    return GetMonData(mon, MON_DATA_SPECIES, NULL) != 0 && !GetMonData(mon, MON_DATA_IS_EGG, NULL) && GetMonData(mon, MON_DATA_HP, NULL) != 0;
}

// --- Poder Oculto: tipo (bits 0-7) e poder (8-15) pelos IVs
int RemixPoderOculto(int ps, int atq, int def, int vel, int atqe, int defe) {
    int tipo = ((ps & 1) | (atq & 1) << 1 | (def & 1) << 2 | (vel & 1) << 3 | (atqe & 1) << 4 | (defe & 1) << 5) * 15 / 63 + 1;
    int poder = ((ps >> 1 & 1) | (atq >> 1 & 1) << 1 | (def >> 1 & 1) << 2 | (vel >> 1 & 1) << 3 | (atqe >> 1 & 1) << 4 | (defe >> 1 & 1) << 5) * 40 / 63 + 30;
    if (tipo >= 9) tipo++; // 9 e o tipo ???
    return tipo | poder << 8;
}

int RemixGolpeMon(Pokemon *mon, u16 golpe, int attr) {
    if (golpe == MOVE_HIDDEN_POWER && P3DS_CfgInt("hp_type", 0)) {
        int po = RemixPoderOculto(GetMonData(mon, MON_DATA_HP_IV, NULL), GetMonData(mon, MON_DATA_ATK_IV, NULL), GetMonData(mon, MON_DATA_DEF_IV, NULL),
            GetMonData(mon, MON_DATA_SPEED_IV, NULL), GetMonData(mon, MON_DATA_SPATK_IV, NULL), GetMonData(mon, MON_DATA_SPDEF_IV, NULL));
        return attr == MOVEATTR_TYPE ? po & 0xFF : po >> 8;
    }
    return GetMoveAttr(golpe, attr);
}

// Latin-1 -> texto do jogo, para as mensagens escritas aqui.
void RemixParaJogo(const char *t, String *saida) {
    u16 c[64];
    int n = 0;
    for (; *t && n < 63; t++) {
        u8 x = *t;
        if (x >= 'A' && x <= 'Z') c[n++] = CHAR_A + x - 'A';
        else if (x >= 'a' && x <= 'z') c[n++] = CHAR_a + x - 'a';
        else if (x >= '0' && x <= '9') c[n++] = CHAR_0 + x - '0';
        else if (x >= 0xC0) c[n++] = 0x15F + x - 0xC0;
        else if (x == '\n') c[n++] = 0xE000;
        else if (x == '?') c[n++] = CHAR_EXCL + 1;
        else if (x == '.') c[n++] = CHAR_PERIOD;
        else if (x == ',') c[n++] = CHAR_COMMA;
        else if (x == ':') c[n++] = CHAR_COLON;
        else c[n++] = CHAR_SPACE;
    }
    c[n] = 0xFFFF;
    CopyU16ArrayToString(saida, c);
}

int RemixNumero(char *out, int v) {
    int n = 0;
    if (v >= 100) out[n++] = '0' + v / 100;
    if (v >= 10) out[n++] = '0' + v / 10 % 10;
    out[n++] = '0' + v % 10;
    out[n] = 0;
    return n;
}

// "Ultra Bola: 12" (Ultima Bola): nome e quantidade de um item da Bolsa.
int RemixItemQuantia(u16 item, int quantia, char *out, int max, enum HeapID heapID) {
    int n = RemixNomeItem(item, out, max, heapID);
    n = Junta(out, n, max, ": ");
    if (n + 4 < max) n += RemixNumero(out + n, quantia > 999 ? 999 : quantia);
    return n;
}

// Pokedex: ao abrir os detalhes de uma especie capturada, diz que itens os selvagens trazem (dex_items; gancho 9566).
void RemixDexItens(u16 especie) {
    if (P3DS_CfgInt("dex_items", 0) && Pokedex_CheckMonCaughtFlag(Save_Pokedex_Get(SaveData_Get()), especie)) {
        u16 a = GetMonBaseStat(especie, BASE_ITEM_1), b = GetMonBaseStat(especie, BASE_ITEM_2);
        char t[96];
        int n = Junta(t, 0, sizeof(t), "Traz: ");
        if (!a && !b) {
            Junta(t, 0, sizeof(t), "N\343o traz itens");
        } else if (a == b) {
            RemixNomeItem(a, t + n, sizeof(t) - n, HEAP_ID_DEFAULT);
        } else {
            if (a) {
                n += RemixNomeItem(a, t + n, sizeof(t) - n, HEAP_ID_DEFAULT);
                n = Junta(t, n, sizeof(t), " (50%)");
            }
            if (b) {
                if (a) n = Junta(t, n, sizeof(t), ", ");
                n += RemixNomeItem(b, t + n, sizeof(t) - n, HEAP_ID_DEFAULT);
                Junta(t, n, sizeof(t), " (5%)");
            }
        }
        P3DS_Toast(t);
    }
}

// Bonus por completar a Pokedex Nacional: o Oval Charm e o Shiny Charm, sem item novo (dex_bonus).
BOOL RemixBonusDex(void) {
    return P3DS_CfgInt("dex_bonus", 0) && Pokedex_NationalDexIsComplete(Save_Pokedex_Get(SaveData_Get()));
}

// Dois sorteios a mais de 1 em 8192 para os selvagens.
BOOL RemixSorteShiny(void) {
    return RemixBonusDex() && MTRandom() % 8192 < 2;
}

// E para os ovos: natureza presa (Everstone) ou -1. Devolve o PID shiny sorteado, ou 0.
u32 RemixOvoShiny(int natureza) {
    if (!RemixBonusDex()) return 0;
    u32 id = PlayerProfile_GetTrainerID(Save_PlayerData_GetProfile(SaveData_Get()));
    for (int i = 0; i < 2; i++) {
        u32 pid;
        int k = 0;
        do {
            pid = MTRandom();
        } while (natureza >= 0 && GetNatureFromPersonality(pid) != natureza && ++k < 2400);
        if (pid && k < 2400 && CalcShininessByOtIdAndPersonality(id, pid)) return pid;
    }
    return 0;
}

// Creche com a equipe cheia: o Pokemon ou o Ovo vai para uma Caixa (daycare_pc).
BOOL RemixCrecheLugar(void) {
    return P3DS_CfgInt("daycare_pc", 0) && PCStorage_CountEmptySpotsInAllBoxes(SaveArray_PCStorage_Get(SaveData_Get())) > 0;
}

BOOL RemixGuardaPokemon(Party *equipe, Pokemon *mon) {
    if (Party_AddMon(equipe, mon)) return TRUE;
    u16 item = GetMonData(mon, MON_DATA_HELD_ITEM, NULL);
    if (ItemIdIsMail(item)) { // Caixas nao guardam cartas: o papel volta em branco para a Bolsa
        u16 nada = ITEM_NONE;
        Bag_AddItem(Save_Bag_Get(SaveData_Get()), item, 1, HEAP_ID_DEFAULT);
        SetMonData(mon, MON_DATA_HELD_ITEM, &nada);
    }
    if (!PCStorage_PlaceMonInFirstEmptySlotInAnyBox(SaveArray_PCStorage_Get(SaveData_Get()), Mon_GetBoxMon(mon))) return FALSE;
    P3DS_Toast(GetMonData(mon, MON_DATA_IS_EGG, NULL) ? "O Ovo foi para o PC" : "O Pok\351mon foi para o PC");
    return TRUE;
}
