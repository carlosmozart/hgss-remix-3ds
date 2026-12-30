// HGSS Remix 9587: defeitos do jogo original no mapa, na musica e nas animacoes (docs/BUGS.md; opcao bug_fixes).
// Os trechos em C chamam estas funcoes por 9587_remix_defeitos.py; os traduzidos do ARM, por plataforma/aplicar.py.
#include "global.h"

#include "constants/maps.h"
#include "constants/vars.h"

#include "field_system.h"
#include "follow_mon.h"
#include "map_object.h"
#include "player_avatar.h"
#include "pokepic.h"
#include "script_manager.h"

extern int P3DS_CfgInt(const char *key, int def);
extern BOOL PlayBGM(u16 seqNo);
extern void sub_020059E0(int recarregar); // pede a musica do mapa de novo, com os instrumentos
extern void sub_02005FD8(void);           // para a musica e os sons
extern void ov01_021F9048(LocalMapObject *object);

#define LIGADO P3DS_CfgInt("bug_fixes", 1)

// --- Mapas: quadros com a marca errada. O mapa e reconhecido por uma conta feita com todas as marcas dele.
void RemixTerreno(u16 *quadros) {
    static const struct {
        u32 conta;
        u8 x, z, n;
        u16 antes, depois;
    } sTrocas[] = {
        { 0x6CBDF040, 8,  17, 6, 0x0002, 0x0000 }, // Rota 28: mato que nao aparece
        { 0x6CBDF040, 8,  23, 4, 0x0002, 0x0000 },
        { 0xC8AF44FF, 11, 16, 3, 0x0002, 0x0000 }, // Rota 43
        { 0x3D3A517D, 17, 12, 3, 0x0002, 0x0000 }, // Rota 44
        { 0xDF4CE177, 20, 19, 4, 0x0002, 0x0000 }, // Zona Safari
        { 0xE9359BA8, 12, 23, 5, 0x0002, 0x0000 }, // Mt. Silver, lado de fora
        { 0x72E559CF, 18, 24, 1, 0x0002, 0x0000 },
        { 0xFC5C4917, 29, 5,  1, 0x0015, 0x0A08 }, // Dark Cave, lado da Rota 45: pedra marcada como agua
    };
    u32 conta = 0x811C9DC5;
    int i, j;

    if (!LIGADO) {
        return;
    }
    for (i = 0; i < 32 * 32; i++) {
        conta = (conta ^ quadros[i]) * 0x01000193;
    }
    for (i = 0; i < (int)NELEMS(sTrocas); i++) {
        for (j = 0; sTrocas[i].conta == conta && j < sTrocas[i].n; j++) {
            u16 *q = &quadros[sTrocas[i].z * 32 + sTrocas[i].x + j];
            if (*q == sTrocas[i].antes) {
                *q = sTrocas[i].depois;
            }
        }
    }
}

// --- Roteiros. Os enderecos sao conferidos antes de mudar qualquer coisa; se nao baterem, vale o original.
static u8 *Roteiro(u8 *base, int n) { // endereco relativo guardado no comeco do arquivo
    u8 *p = base + n * 4;
    return p + 4 + (p[0] | p[1] << 8 | p[2] << 16 | p[3] << 24);
}

void RemixRoteiro(FieldSystem *fieldSystem, u8 *base, u16 scriptId) {
    if (scriptId != 9 || base == NULL || !LIGADO) {
        return;
    }
    if (fieldSystem->location->mapId == MAP_ROUTE_34 && *GetVarPointer(fieldSystem, VAR_UNK_4097) == 1) {
        // Kate: venceu as irmas e falou com ela de lado. Em vez da fala de quem ja perdeu, segue para a batalha.
        u8 *fala = Roteiro(base, 8), *luta = Roteiro(base, 5) + 18;
        if (fala[14] == 17 && fala[16] == 0x97 && fala[18] == 2 && fala[20] == 28 && fala[22] == 1 && luta[0] == 81 && luta[1] == 0) {
            int salto = luta - (fala + 27);
            fala[18] = 1;
            fala[23] = salto;
            fala[24] = salto >> 8;
            fala[25] = salto >> 16;
            fala[26] = salto >> 24;
        }
    } else if (fieldSystem->location->mapId == MAP_POKEMON_LEAGUE_ENTRANCE) {
        // Guarda: a lista da GS Cup o devolve ao lugar, mas o jogo ainda acha que ele ja saiu da frente.
        LocalMapObject *guarda = MapObjectManager_GetFirstActiveObjectByID(fieldSystem->mapObjectManager, 8);
        if (guarda != NULL && MapObject_GetXCoord(guarda) == 11 && MapObject_GetZCoord(guarda) == 8) {
            *GetVarPointer(fieldSystem, VAR_TEMP_x4005) = 0;
        }
    }
}

// --- GB Sounds: em outra regiao do mapa os instrumentos da musica ainda nao foram carregados, e ela nao tocava.
BOOL RemixTocarBGM(u16 seqNo) {
    BOOL tocou = PlayBGM(seqNo);
    if (!tocou && LIGADO) {
        sub_02005FD8();
        sub_020059E0(1);
        tocou = PlayBGM(seqNo);
    }
    return tocou;
}

// --- Parceiro
void RemixParceiroPara(LocalMapObject *object) { // interrompido no meio do pulo, ficava no ar
    MapObject_ClearEndMovement(object);
    if (LIGADO) {
        VecFx32 zero = { 0, 0, 0 };
        u8 *estado = sub_0205F394(object);
        MapObject_SetFacingVector(object, &zero);
        estado[2] = 0; // pulos feitos
        estado[3] = 0; // quadro do pulo
        *(u16 *)(estado + 10) &= ~6; // velocidade do pulo
    }
}

void RemixParceiroAltura(LocalMapObject *object) { // criado no quadro do jogador, mas na altura zero
    ov01_021F9048(object);
    if (LIGADO) {
        FieldSystem *fieldSystem = MapObject_GetFieldSystem(object);
        VecFx32 pos;
        PlayerAvatar_CopyPositionVector(fieldSystem->playerAvatar, &pos);
        MapObject_SetPositionVector(object, &pos);
        MapObject_SetCurrentY(object, MapObject_GetYCoord(PlayerAvatar_GetMapObject(fieldSystem->playerAvatar)));
    }
}

// --- Cachoeira: a descida e sempre para o sul, mesmo comecando de lado.
void RemixCachoeira(void **trabalho) {
    if (LIGADO) {
        trabalho[1] = (void *)1; // sul
        MapObject_SetFacingDirectionDirect(trabalho[15], 1);
    }
}

// --- Tela larga: a cena de evolucao avisa a cada quadro que esta na tela, e as laterais continuam a borda da imagem.
void RemixEvolucao(void) {
    extern volatile int P3DS_RemixLados; // render3ds.cpp
    P3DS_RemixLados = 10;
}

// --- Animacoes dos golpes: algumas deixam o Pokemon um ou dois pixels fora do lugar. Guarda so o byte de baixo.
static u8 sLugar[4][2];

void RemixAnimComeco(void *arranjo) {
    Pokepic **pics = (Pokepic **)((u8 *)arranjo + 0xC);
    int i;
    for (i = 0; i < 4; i++) {
        if (pics[i] != NULL) {
            sLugar[i][0] = Pokepic_GetAttr(pics[i], POKEPIC_X);
            sLugar[i][1] = Pokepic_GetAttr(pics[i], POKEPIC_Y);
        }
    }
}

void RemixAnimFim(void **sistema) {
    Pokepic **pics = (Pokepic **)((u8 *)sistema[0xC0 / 4] + 0xB0);
    int i, eixo;
    for (i = 0; i < 4 && LIGADO; i++) {
        for (eixo = POKEPIC_X; pics[i] != NULL && eixo <= POKEPIC_Y; eixo++) {
            int agora = Pokepic_GetAttr(pics[i], eixo), sobra = (s8)(agora - sLugar[i][eixo]);
            if (sobra != 0 && sobra >= -4 && sobra <= 4) {
                Pokepic_SetAttr(pics[i], eixo, agora - sobra);
            }
        }
    }
}
