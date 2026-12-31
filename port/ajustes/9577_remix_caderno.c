// HGSS Remix: caderno de missoes (gancho 9577; opcao quest_notes, desligada). SELECT no mapa abre, na tela de baixo, as pistas
// que o jogador ja ouviu das missoes de Pokemon de evento (9585) e da missao do Kyogre (9576). O desenho fica em
// plataforma/remix_telas.h. Sem premio e sem contagem: as missoes nao ouvidas nem aparecem.
#include "global.h"
#include "constants/vars.h"
#include "field_system.h"
#include "save_arrays.h"
#include "save_vars_flags.h"
#include "system.h"

// Marcas do save no fim da faixa dos Treinadores (0x550 + numero; o jogo tem 738, ate 0x831). Nenhum roteiro as usa.
#define MARCA_OUVIU(m) (0x900 + (m)) // 0x900 a 0x910; 0x911 e do 9576
#define EVENTOS 17 // M_QTD do 9585
#define LINHAS  18 // o mesmo tamanho em psp_ctru.c

extern int P3DS_CfgInt(const char *key, int def);
extern void PSPNativeMemLog(const char *fmt, ...);
extern volatile int P3DS_RemixCaderno[24]; // psp_ctru.c. 0 pedido ou aberto, 1 quantas, 2+ ja feita
extern char P3DS_RemixCadernoNome[LINHAS][32], P3DS_RemixCadernoPista[LINHAS][200];
extern const char *RemixEventosPista(int m); // 9585, acrescentados pelo 9577
extern BOOL RemixEventosFeita(FieldSystem *fs, int m);

static const char *const sLugar[EVENTOS] = { // na ordem de M_CELEBI a M_ENIGMA (9585)
    "Floresta Ilex", "Ruínas de Alph", "Professor Elm", "Ilha Cinnabar: o cientista", "Monte da Lua", "Rota 3", "Goldenrod", "Lavender",
    "Porto de Olivine", "Torre Queimada", "Professor Oak", "Ilha Cinnabar: o vulcão", "Túnel de Pedra", "Trilha de Gelo", "Usina de Força",
    "Caverna Penhasco", "Uma encomenda",
};

static BOOL Marca(FieldSystem *fs, u16 m) {
    return Save_VarsFlags_CheckFlagInArray(Save_VarsFlags_Get(fs->saveData), m);
}

// Anota sempre, mesmo com a opcao desligada: quem ligar depois encontra o que ja ouviu.
void RemixCadernoOuviu(FieldSystem *fs, int m) {
    if (m >= 0 && m < EVENTOS) Save_VarsFlags_SetFlagInArray(Save_VarsFlags_Get(fs->saveData), MARCA_OUVIU(m));
}

// UTF-8 para as letras da plataforma (Latin-1); quebra de linha e de pagina viram espaco.
static void Copia(const char *de, char *para, int max) {
    int n = 0;
    while (*de && n < max - 1) {
        u8 c = *de++;
        if (c == '\n' || c == '\r') c = ' ';
        else if ((c & 0xE0) == 0xC0) c = (c << 6) | (*de++ & 0x3F);
        para[n++] = c;
    }
    para[n] = 0;
}

static void Anota(const char *nome, const char *pista, BOOL feita) {
    int n = P3DS_RemixCaderno[1];
    if (n >= LINHAS) return;
    Copia(nome, P3DS_RemixCadernoNome[n], 32);
    Copia(pista, P3DS_RemixCadernoPista[n], 200);
    P3DS_RemixCaderno[2 + n] = feita;
    P3DS_RemixCaderno[1] = n + 1;
}

static const char *PistaKyogre(FieldSystem *fs) { // marcas do 9576: 0x5A Oak, 0x5B Sr. Pokemon, 0x5C porto, 0x5D venceu, 0x911 recebeu
    if (Marca(fs, 0x911)) {
        return *GetVarPointer(fs, VAR_SCENE_EMBEDDED_TOWER) >= 5 ? "O Professor Oak viu GROUDON e KYOGRE juntos." : "Mostre GROUDON e KYOGRE juntos ao Professor Oak.";
    }
    if (Marca(fs, 0x5D)) return "Abra um lugar na equipe ou no PC e fale com a Dalva na Torre Enterrada.";
    if (Marca(fs, 0x5C)) return "A Dalva espera você na Torre Enterrada para uma batalha.";
    if (Marca(fs, 0x5B)) return "O Orbe Azul ficou com a Dalva. Ela passa o dia olhando as ondas no porto de Olivine.";
    return "O Orbe Azul também veio de Hoenn. Pergunte ao Sr. Pokémon com quem ele ficou.";
}

// Todo quadro em que o jogador pode agir. TRUE = abriu, e o jogo nao recebe o botao.
BOOL RemixCadernoAbre(FieldSystem *fs, u16 teclas) {
    if (!(teclas & PAD_BUTTON_SELECT) || (gSystem.heldKeys & (PAD_BUTTON_START | PAD_BUTTON_L | PAD_BUTTON_R)) || !P3DS_CfgInt("quest_notes", 0)
        || !fs || !fs->saveData || P3DS_RemixCaderno[0]) {
        return FALSE;
    }
    P3DS_RemixCaderno[1] = 0;
    for (int feita = 0; feita < 2; feita++) { // as que faltam vem primeiro
        if (P3DS_CfgInt("kyogre_quest", 0) && Marca(fs, 0x5A)
            && (Marca(fs, 0x911) && *GetVarPointer(fs, VAR_SCENE_EMBEDDED_TOWER) >= 5) == feita) {
            Anota("O outro lado do mito", PistaKyogre(fs), feita);
        }
        for (int m = 0; m < EVENTOS && P3DS_CfgInt("event_mons", 0); m++) {
            BOOL fez = RemixEventosFeita(fs, m) != 0;
            if (fez == feita && (fez || Marca(fs, MARCA_OUVIU(m)))) Anota(sLugar[m], RemixEventosPista(m), fez);
        }
    }
    P3DS_RemixCaderno[0] = 1;
    PSPNativeMemLog("[CADERNO] %d pistas", P3DS_RemixCaderno[1]);
    return TRUE;
}
