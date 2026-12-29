// REMIX 9567: Cartao de Treinador na tela de cima do menu inicial, que ficava preta. Incluido em main_menu.c.
// O menu usa o motor principal; o Cartao, o secundario, com os mesmos graficos e camadas do Cartao do jogo:
// SUB_1 fundo que anda, SUB_2 cartao, SUB_3 personagem e textos, SUB_0 insignias.
#include "field_system.h"
#include "igt.h"
#include "map_header.h"
#include "msgdata/msg/msg_0727.h"
#include "save_local_field_data.h"

extern int P3DS_RemixCartao; // psp_ctru.c: o port repete o fundo nas laterais da tela larga

extern int sub_020691E8(FieldSystem *fieldSystem); // estrelas do Cartao, que mudam a cor; so usa o save

enum { CARTAO_ID, CARTAO_NOME, CARTAO_SALDO, CARTAO_POKEDEX, CARTAO_TEMPO, CARTAO_TEXTOS, CARTAO_JOHTO = CARTAO_TEXTOS, CARTAO_KANTO, CARTAO_LOCAL, CARTAO_JANELAS };

static Window sCartao[CARTAO_JANELAS];
static BOOL sCartaoLigado;
static u32 sCartaoFundo;

static void RemixCartao_Texto(Window *janela, String *texto, int direita) {
    u32 x = direita ? direita - FontID_String_GetWidth(0, texto, 0) : 0;
    AddTextPrinterParameterizedWithColor(janela, 0, texto, x, 0, TEXT_SPEED_NOTRANSFER, MAKE_TEXT_COLOR(1, 2, 0), NULL);
}

static void RemixCartao_Criar(MainMenuAppData *data) {
    static const BgTemplate camadas[4] = {
        { 0, 0, 0x800, 0, GF_BG_SCR_SIZE_256x256, GX_BG_COLORMODE_16,  GX_BG_SCRBASE_0xd800, GX_BG_CHARBASE_0x00000, GX_BG_EXTPLTT_01, 0, GX_BG_AREAOVER_XLU, 0, 0 },
        { 0, 0, 0x800, 0, GF_BG_SCR_SIZE_256x256, GX_BG_COLORMODE_16,  GX_BG_SCRBASE_0xe000, GX_BG_CHARBASE_0x00000, GX_BG_EXTPLTT_01, 3, GX_BG_AREAOVER_XLU, 0, 0 },
        { 0, 0, 0x800, 0, GF_BG_SCR_SIZE_256x256, GX_BG_COLORMODE_256, GX_BG_SCRBASE_0xe800, GX_BG_CHARBASE_0x10000, GX_BG_EXTPLTT_01, 2, GX_BG_AREAOVER_XLU, 0, 0 },
        { 0, 0, 0x800, 0, GF_BG_SCR_SIZE_256x256, GX_BG_COLORMODE_256, GX_BG_SCRBASE_0xf000, GX_BG_CHARBASE_0x18000, GX_BG_EXTPLTT_01, 1, GX_BG_AREAOVER_XLU, 0, 0 },
    };
    // Lugar, largura e primeiro bloco; os textos usam as linhas do Cartao do jogo.
    static const WindowTemplate janelas[CARTAO_JANELAS] = {
        { GF_BG_LYR_SUB_3, 2,  3,  12, 2, 15, 129 },
        { GF_BG_LYR_SUB_3, 17, 3,  13, 2, 15, 153 },
        { GF_BG_LYR_SUB_3, 2,  6,  17, 2, 15, 179 },
        { GF_BG_LYR_SUB_3, 2,  9,  17, 2, 15, 213 },
        { GF_BG_LYR_SUB_3, 2,  13, 17, 2, 15, 247 },
        { GF_BG_LYR_SUB_0, 0,  15, 32, 4, 8,  129 },
        { GF_BG_LYR_SUB_0, 0,  20, 32, 4, 9,  257 },
        { GF_BG_LYR_SUB_3, 2,  11, 18, 2, 15, 281 },
    };
    static const u8 rotulos[CARTAO_TEXTOS] = { msg_0727_00000, msg_0727_00001, msg_0727_00002, msg_0727_00003, msg_0727_00005 };
    NNSG2dPaletteData *cores;
    NNSG2dScreenData *tela;
    MtxFx22 matriz;
    void *arquivo;
    int i;

    for (i = 0; i < 4; i++) {
        InitBgFromTemplate(data->bgConfig, GF_BG_LYR_SUB_0 + i, &camadas[i], i < 2 ? GF_BG_TYPE_TEXT : GF_BG_TYPE_256x16PLTT);
        BgClearTilemapBufferAndCommit(data->bgConfig, GF_BG_LYR_SUB_0 + i);
    }
    matriz._00 = matriz._11 = FX32_ONE;
    matriz._01 = matriz._10 = 0;
    G2S_SetBG2Affine(&matriz, 128, 96, 0, 0);
    G2S_SetBG3Affine(&matriz, 128, 96, 0, 0);

    // A cor do Cartao depende das estrelas; sem a Pokedex, e a do comeco do jogo.
    int cor = 6;
    if (data->hasPokedex) {
        FieldSystem *campo = Heap_AllocAtEnd(HEAP_ID_MAIN_MENU, sizeof(FieldSystem));
        memset(campo, 0, sizeof(FieldSystem));
        campo->saveData = data->saveData;
        cor = sub_020691E8(campo);
        Heap_Free(campo);
        if (cor > 5) {
            cor = 5;
        }
    }
    arquivo = GfGfxLoader_GetPlttData(NARC_a_0_4_9, cor, &cores, HEAP_ID_MAIN_MENU);
    DC_FlushRange(cores->pRawData, 512);
    GXS_LoadBGPltt(cores->pRawData, 0, 512);
    Heap_Free(arquivo);
    // As cores das insignias ocupam as faixas 8 e 9, livres.
    arquivo = GfGfxLoader_GetPlttData(NARC_a_0_4_9, 30, &cores, HEAP_ID_MAIN_MENU);
    DC_FlushRange(cores->pRawData, 64);
    GXS_LoadBGPltt(cores->pRawData, 8 * 32, 64);
    Heap_Free(arquivo);

    GfGfxLoader_LoadCharData(NARC_a_0_4_9, 42, data->bgConfig, GF_BG_LYR_SUB_1, 0, 0, FALSE, HEAP_ID_MAIN_MENU);
    GfGfxLoader_LoadScrnData(NARC_a_0_4_9, 49, data->bgConfig, GF_BG_LYR_SUB_1, 0, 0, FALSE, HEAP_ID_MAIN_MENU);
    GfGfxLoader_LoadCharData(NARC_a_0_4_9, 41, data->bgConfig, GF_BG_LYR_SUB_2, 0, 0, FALSE, HEAP_ID_MAIN_MENU);
    GfGfxLoader_LoadScrnData(NARC_a_0_4_9, 47, data->bgConfig, GF_BG_LYR_SUB_2, 0, 0, FALSE, HEAP_ID_MAIN_MENU);
    GfGfxLoader_LoadCharData(NARC_a_0_4_9, 44, data->bgConfig, GF_BG_LYR_SUB_3, 0, 0, FALSE, HEAP_ID_MAIN_MENU);
    int mulher = PlayerProfile_GetTrainerGender(data->profile) == PLAYER_GENDER_FEMALE;
    arquivo = GfGfxLoader_GetScrnData(NARC_a_0_4_9, mulher ? 55 : 54, FALSE, &tela, HEAP_ID_MAIN_MENU);
    CopyToBgTilemapRect(data->bgConfig, GF_BG_LYR_SUB_3, 21, 5, 10, 11, tela->rawData, 21, 5, tela->screenWidth >> 3, tela->screenHeight >> 3);
    BgCommitTilemapBufferToVram(data->bgConfig, GF_BG_LYR_SUB_3);
    Heap_Free(arquivo);
    BG_FillCharDataRange(data->bgConfig, GF_BG_LYR_SUB_3, 0, 1, 0);

    for (i = 0; i < CARTAO_JANELAS; i++) {
        AddWindow(data->bgConfig, &sCartao[i], &janelas[i]);
        FillWindowPixelBuffer(&sCartao[i], 0);
    }

    MsgData *msgs = NewMsgDataFromNarc(MSGDATA_LOAD_LAZY, NARC_msgdata_msg, 727, HEAP_ID_MAIN_MENU);
    MessageFormat *formato = MessageFormat_New_Custom(6, 32, HEAP_ID_MAIN_MENU);
    String *modelo = String_New(32, HEAP_ID_MAIN_MENU);
    String *texto = String_New(48, HEAP_ID_MAIN_MENU);
    for (i = 0; i < CARTAO_TEXTOS; i++) {
        if (i == CARTAO_POKEDEX && !data->hasPokedex) {
            continue;
        }
        ReadMsgDataIntoString(msgs, rotulos[i], texto);
        RemixCartao_Texto(&sCartao[i], texto, 0);
        int modeloId = -1;
        switch (i) {
        case CARTAO_ID:
            String16_FormatInteger(texto, PlayerProfile_GetTrainerID_VisibleHalf(data->profile), 5, PRINTING_MODE_LEADING_ZEROS, TRUE);
            break;
        case CARTAO_NOME:
            CopyU16ArrayToString(texto, PlayerProfile_GetNamePtr(data->profile));
            break;
        case CARTAO_SALDO:
            BufferIntegerAsString(formato, 5, PlayerProfile_GetMoney(data->profile), 6, PRINTING_MODE_LEFT_ALIGN, TRUE);
            modeloId = msg_0727_00019;
            break;
        case CARTAO_POKEDEX:
            BufferIntegerAsString(formato, 5, Pokedex_CountDexOwned(data->pokedex), 3, PRINTING_MODE_LEFT_ALIGN, TRUE);
            modeloId = msg_0727_00026;
            break;
        case CARTAO_TEMPO:
            BufferIntegerAsString(formato, 0, GetIGTHours(data->igt), 3, PRINTING_MODE_RIGHT_ALIGN, TRUE);
            BufferIntegerAsString(formato, 1, GetIGTMinutes(data->igt), 2, PRINTING_MODE_LEADING_ZEROS, TRUE);
            modeloId = msg_0727_00020;
            break;
        }
        if (modeloId >= 0) {
            ReadMsgDataIntoString(msgs, modeloId, modelo);
            StringExpandPlaceholders(formato, texto, modelo);
        }
        RemixCartao_Texto(&sCartao[i], texto, i == CARTAO_ID ? 96 : i == CARTAO_NOME ? 104 : 136);
    }
    // Lugar em que o jogo foi salvo; um nome comprido fica sem o rotulo.
    static const u16 rotulo[] = { CHAR_A + 11, CHAR_A + 14, CHAR_A + 2, CHAR_A, CHAR_A + 11, 0xFFFF }; // LOCAL
    MsgData *lugares = NewMsgDataFromNarc(MSGDATA_LOAD_LAZY, NARC_msgdata_msg, 279, HEAP_ID_MAIN_MENU);
    ReadMsgDataIntoString(lugares, MapHeader_GetMapSec(LocalFieldData_GetCurrentPosition(Save_LocalFieldData_Get(data->saveData))->mapId), texto);
    DestroyMsgData(lugares);
    RemixCartao_Texto(&sCartao[CARTAO_LOCAL], texto, 136);
    if (FontID_String_GetWidth(0, texto, 0) < 96) {
        CopyU16ArrayToString(texto, rotulo);
        RemixCartao_Texto(&sCartao[CARTAO_LOCAL], texto, 0);
    }
    String_Delete(texto);
    String_Delete(modelo);
    MessageFormat_Delete(formato);
    DestroyMsgData(msgs);

    // Insignias: 32x32 cada; a animacao de girar tem 12 imagens, e aqui vai so a de frente (48 = cabecalho do NCGR).
    u8 *imagem = Heap_AllocAtEnd(HEAP_ID_MAIN_MENU, 512);
    for (i = 0; i < 16; i++) {
        if (PlayerProfile_TestBadgeFlag(data->profile, i)) {
            ReadFromNarcMemberByIdPair(imagem, NARC_a_0_4_9, 46, 48 + i * 12 * 512, 512);
            BlitBitmapRectToWindow(&sCartao[CARTAO_JOHTO + i / 8], imagem, 0, 0, 32, 32, 8 + i % 8 * 30, 0, 32, 32);
        }
    }
    Heap_Free(imagem);
    for (i = 0; i < CARTAO_JANELAS; i++) {
        CopyWindowToVram(&sCartao[i]);
    }
    BgSetPosTextAndCommit(data->bgConfig, GF_BG_LYR_SUB_0, BG_POS_OP_SET_Y, -3);
    GfGfx_EngineBTogglePlanes(GX_PLANEMASK_BG0 | GX_PLANEMASK_BG1 | GX_PLANEMASK_BG2 | GX_PLANEMASK_BG3, GF_PLANE_TOGGLE_ON);
    sCartaoFundo = 0;
    sCartaoLigado = TRUE;
    P3DS_RemixCartao = 1;
}

// O fundo anda na diagonal, como no Cartao do jogo.
static void RemixCartao_Quadro(MainMenuAppData *data) {
    if (sCartaoLigado) {
        sCartaoFundo = (sCartaoFundo + 1) % 128;
        ScheduleSetBgPosText(data->bgConfig, GF_BG_LYR_SUB_1, BG_POS_OP_SET_X, -(int)sCartaoFundo);
        ScheduleSetBgPosText(data->bgConfig, GF_BG_LYR_SUB_1, BG_POS_OP_SET_Y, -(int)sCartaoFundo);
    }
}

static void RemixCartao_Apagar(MainMenuAppData *data) {
    int i;
    if (!sCartaoLigado) {
        return;
    }
    sCartaoLigado = FALSE;
    P3DS_RemixCartao = 0;
    GfGfx_EngineBTogglePlanes(GX_PLANEMASK_BG0 | GX_PLANEMASK_BG1 | GX_PLANEMASK_BG2 | GX_PLANEMASK_BG3, GF_PLANE_TOGGLE_OFF);
    BgSetPosTextAndCommit(data->bgConfig, GF_BG_LYR_SUB_0, BG_POS_OP_SET_Y, 0);
    BgSetPosTextAndCommit(data->bgConfig, GF_BG_LYR_SUB_1, BG_POS_OP_SET_X, 0);
    BgSetPosTextAndCommit(data->bgConfig, GF_BG_LYR_SUB_1, BG_POS_OP_SET_Y, 0);
    for (i = 0; i < CARTAO_JANELAS; i++) {
        RemoveWindow(&sCartao[i]);
    }
    for (i = 0; i < 4; i++) {
        FreeBgTilemapBuffer(data->bgConfig, GF_BG_LYR_SUB_0 + i);
    }
}

