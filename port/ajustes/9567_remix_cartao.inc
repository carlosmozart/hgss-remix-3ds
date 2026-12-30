// REMIX 9567: Cartao de Treinador na tela de cima do menu inicial, que ficava preta. Incluido em main_menu.c.
// O menu usa o motor principal; o Cartao, o secundario, com os mesmos graficos e camadas do Cartao do jogo:
// SUB_1 fundo que anda, SUB_2 cartao, SUB_3 personagem e textos, SUB_0 insignias e icones dos Pokemon.
// O cartao vai ate o pe da tela, com as 16 insignias dentro; no do jogo cabe uma fila.
// As opcoes card_* sao lidas quando o menu abre; desligadas, o cartao fica como o do jogo.
#include "field_system.h"
#include "game_stats.h"
#include "igt.h"
#include "map_header.h"
#include "msgdata/msg/msg_0727.h"
#include "party.h"
#include "pokemon_icon_idx.h"
#include "save_local_field_data.h"
#include "save_vars_flags.h"
#include "sys_flags.h"
#include "unk_02030A98.h"

extern int P3DS_RemixCartao; // psp_ctru.c: o port repete o fundo nas laterais da tela larga
extern int P3DS_RemixFoto;   // psp_ctru.c: 1 pede ao port a imagem da tela de cima (remix_telas.h)
extern int P3DS_CfgInt(const char *chave, int padrao);

extern int sub_020691E8(FieldSystem *fieldSystem); // estrelas do Cartao, que mudam a cor; so usa o save

enum { CARTAO_ID, CARTAO_NOME, CARTAO_SALDO, CARTAO_POKEDEX, CARTAO_TEMPO, CARTAO_TEXTOS, CARTAO_JOHTO = CARTAO_TEXTOS, CARTAO_KANTO, CARTAO_LOCAL, CARTAO_JANELAS };

static Window sCartao[CARTAO_JANELAS];
static BOOL sCartaoLigado;
static u32 sCartaoFundo;

// --- opcoes card_* ---
enum { CARTAO_TROCA = 240 }; // quadros entre as insignias e a equipe (4 s)
static Window sCartaoEquipe[PARTY_SIZE], sCartaoParceiro, sCartaoVerso;
static u8 sCartaoNaEquipe, sCartaoTemParceiro, sCartaoTemVerso, sCartaoTemFoto; // quantos na equipe; o que foi criado
static u8 sCartaoMostraEquipe, sCartaoMostraVerso;
static u16 sCartaoRelogio;

static void RemixCartao_Texto(Window *janela, String *texto, int direita) {
    u32 x = direita ? direita - FontID_String_GetWidth(0, texto, 0) : 0;
    AddTextPrinterParameterizedWithColor(janela, 0, texto, x, 0, TEXT_SPEED_NOTRANSFER, MAKE_TEXT_COLOR(1, 2, 0), NULL);
}

// Letras comuns do C para as do jogo; so os sinais usados aqui.
static void RemixCartao_Letras(String *saida, const char *t) {
    u16 letras[32];
    int n = 0;
    for (; *t && n < 31; t++) {
        u8 c = (u8)*t;
        letras[n++] = c >= 'A' && c <= 'Z' ? CHAR_A + c - 'A' : c >= 'a' && c <= 'z' ? CHAR_a + c - 'a' : c >= '0' && c <= '9' ? CHAR_0 + c - '0'
            : c == 0xD3 ? 0x172 : c == 0xE9 ? 0x188 : CHAR_SPACE; // O e e com acento agudo
    }
    letras[n] = EOS;
    CopyU16ArrayToString(saida, letras);
}

// Um numero do save no lugar do SALDO (card_line1) ou do LOCAL (card_line2). FALSE: a linha fica como no jogo.
static BOOL RemixCartao_Dado(MainMenuAppData *data, Window *janela, const char *chave, String *texto) {
    static const char *const nomes[4] = { "PASSOS", "OVOS CHOCADOS", "CAPTURAS", "VIT\323RIAS NA LIGA" };
    static const u8 dados[4] = { GAME_STAT_STEPS_WALKED, GAME_STAT_EGGS_HATCHED, GAME_STAT_CAUGHT_MON, GAME_STAT_LEAGUE_WINS };
    int qual = P3DS_CfgInt(chave, 0);
    if (qual < 1 || qual > 4) {
        return FALSE;
    }
    RemixCartao_Letras(texto, nomes[qual - 1]);
    RemixCartao_Texto(janela, texto, 0);
    String16_FormatInteger(texto, GameStats_GetCapped(Save_GameStats_Get(data->saveData), dados[qual - 1]), 9, PRINTING_MODE_LEFT_ALIGN, TRUE);
    RemixCartao_Texto(janela, texto, 136);
    return TRUE;
}

// Icone de um Pokemon (32x32, o primeiro dos dois quadros) numa janela 4x4 da camada das insignias.
static void RemixCartao_Icone(MainMenuAppData *data, Window *janela, Pokemon *mon, int x, int y, int bloco, void *imagem) {
    WindowTemplate modelo = { GF_BG_LYR_SUB_0, 0, 0, 4, 4, 10, 0 }; // cores nas faixas 10 a 12
    modelo.left = x;
    modelo.top = y;
    modelo.palette = 10 + Pokemon_GetIconPalette(mon) % 3;
    modelo.baseTile = bloco;
    AddWindow(data->bgConfig, janela, &modelo);
    FillWindowPixelBuffer(janela, 0);
    ReadFromNarcMemberByIdPair(imagem, NARC_poketool_icongra_poke_icon, Pokemon_GetIconNaix(mon), 48, 512);
    BlitBitmapRectToWindow(janela, imagem, 0, 0, 32, 32, 0, 0, 32, 32);
    CopyWindowPixelsToVram_TextMode(janela);
}

// Verso: as cinco estrelas e o que falta para cada uma, com as mesmas contas de sub_020691E8.
static void RemixCartao_Estrelas(MainMenuAppData *data, String *texto) {
    static const WindowTemplate modelo = { GF_BG_LYR_SUB_3, 2, 6, 18, 10, 15, 317 };
    static const char *const nomes[5] = { "Liga Pok\351mon", "Pok\351dex", "Fronteira", "Pok\351athlon", "Folha Brilhante" };
    SaveVarsFlags *marcas = Save_VarsFlags_Get(data->saveData);
    FrontierSave *fronteira = Save_Frontier_GetStatic(data->saveData);
    int i, falta = NATIONAL_DEX_COUNT - 9 - Pokedex_CountNationalOwned_ExcludeMythical(data->pokedex), melhor = 0; // 9 miticos fora da conta
    char linha[24];

    for (i = 0; i <= 8; i += 2) {
        int v = FrontierSave_GetStat(fronteira, i, 0xff);
        if (v > melhor) {
            melhor = v;
        }
    }
    AddWindow(data->bgConfig, &sCartaoVerso, &modelo);
    FillWindowPixelBuffer(&sCartaoVerso, 0);
    for (i = 0; i < 5; i++) {
        BOOL feita = i == 0 ? CheckGameClearFlag(marcas) : i == 1 ? falta <= 0 : i == 2 ? melhor >= 100 : Save_VarsFlags_CheckFlagInArray(marcas, i == 3 ? FLAG_UNK_0F1 : FLAG_UNK_184);
        const char *resto = "OK";
        u32 largura;
        if (!feita) {
            int n = i == 1 ? falta : melhor, p = 0;
            resto = i == 0 ? "falta vencer" : i == 3 ? "faltam provas" : "sem coroa";
            if (i == 1 || i == 2) { // "faltam 239" ou "64 de 100"
                const char *t = i == 1 ? "faltam " : "";
                while (*t) {
                    linha[p++] = *t++;
                }
                if (n >= 100) {
                    linha[p++] = '0' + n / 100 % 10;
                }
                if (n >= 10) {
                    linha[p++] = '0' + n / 10 % 10;
                }
                linha[p++] = '0' + n % 10;
                for (t = i == 2 ? " de 100" : ""; *t;) {
                    linha[p++] = *t++;
                }
                linha[p] = 0;
                resto = linha;
            }
        }
        RemixCartao_Letras(texto, nomes[i]);
        AddTextPrinterParameterizedWithColor(&sCartaoVerso, 0, texto, 0, i * 15, TEXT_SPEED_NOTRANSFER, MAKE_TEXT_COLOR(1, 2, 0), NULL);
        RemixCartao_Letras(texto, resto);
        largura = FontID_String_GetWidth(0, texto, 0);
        AddTextPrinterParameterizedWithColor(&sCartaoVerso, 0, texto, 144 - largura, i * 15, TEXT_SPEED_NOTRANSFER, MAKE_TEXT_COLOR(1, 2, 0), NULL);
    }
    // So os desenhos vao para a memoria de video; o R poe o verso na tela.
    BG_LoadCharTilesData(data->bgConfig, GF_BG_LYR_SUB_3, sCartaoVerso.pixelBuffer, 18 * 10 * 64, 317);
}

// Depois do cartao pronto: parceiro, equipe, verso e imagem, conforme as opcoes.
static void RemixCartao_Extras(MainMenuAppData *data, String *texto) {
    Party *equipe = SaveArray_Party_Get(data->saveData);
    int i, total = Party_GetCount(equipe);

    sCartaoNaEquipe = 0;
    sCartaoTemParceiro = total > 0 && P3DS_CfgInt("card_mon", 0) != 0;
    sCartaoMostraEquipe = sCartaoMostraVerso = FALSE;
    sCartaoRelogio = 0;
    sCartaoTemFoto = P3DS_CfgInt("card_photo", 0) != 0;
    if (sCartaoTemParceiro || (total > 0 && P3DS_CfgInt("card_team", 0))) {
        NNSG2dPaletteData *cores;
        void *arquivo = GfGfxLoader_GetPlttData(NARC_poketool_icongra_poke_icon, sub_02074490(), &cores, HEAP_ID_MAIN_MENU);
        DC_FlushRange(cores->pRawData, 96);
        GXS_LoadBGPltt(cores->pRawData, 10 * 32, 96);
        Heap_Free(arquivo);
        u8 *imagem = Heap_AllocAtEnd(HEAP_ID_MAIN_MENU, 512);
        if (sCartaoTemParceiro) {
            RemixCartao_Icone(data, &sCartaoParceiro, Party_GetMonByIndex(equipe, 0), 21, 10, 385, imagem);
            PutWindowTilemap(&sCartaoParceiro);
            BgCommitTilemapBufferToVram(data->bgConfig, GF_BG_LYR_SUB_0);
        }
        if (P3DS_CfgInt("card_team", 0)) {
            for (i = 0; i < total && i < PARTY_SIZE; i++) {
                RemixCartao_Icone(data, &sCartaoEquipe[i], Party_GetMonByIndex(equipe, i), 1 + i * 5, 15, 401 + i * 16, imagem);
            }
            sCartaoNaEquipe = i;
        }
        Heap_Free(imagem);
    }
    sCartaoTemVerso = P3DS_CfgInt("card_stars", 0) != 0;
    if (sCartaoTemVerso) {
        RemixCartao_Estrelas(data, texto);
    }
}

// Alonga as duas faixas do pe do cartao: tres linhas de blocos novas, cada uma repetindo a linha de cima do bloco 17 ou 19.
// Le o desenho carregado, entao vale tambem para as imagens em portugues.
static void RemixCartao_Esticar(MainMenuAppData *data) {
    enum { LINHAS = 5, NOVA1 = 5, NOVA2 = 6 };                                 // linhas 16 a 20 do cartao original e as duas novas
    static const u8 ordem[8] = { 0, NOVA1, NOVA1, 1, 2, NOVA2, 3, 4 };         // o que vai nas linhas 16 a 23
    static const u8 origem[2] = { 1, 3 };                                      // de onde sai cada linha nova
    NNSG2dCharacterData *desenho;
    void *arquivo = GfGfxLoader_GetCharData(NARC_a_0_4_9, 41, FALSE, &desenho, HEAP_ID_MAIN_MENU);
    const u8 *blocos = desenho->pRawData;
    u32 livre = desenho->szByte / 64; // o primeiro bloco depois dos do cartao (416 de 512)
    u16 *mapa = GetBgTilemapBuffer(data->bgConfig, GF_BG_LYR_SUB_2);
    u16 *antes = Heap_AllocAtEnd(HEAP_ID_MAIN_MENU, LINHAS * 32 * 2);
    u8 *novos = Heap_AllocAtEnd(HEAP_ID_MAIN_MENU, 2 * 32 * 64);
    int i, x, y, k;

    if (livre + 64 <= 512) {
        for (i = 0; i < LINHAS * 32; i++) {
            antes[i] = mapa[16 * 32 + i];
        }
        for (i = 0; i < 2; i++) {
            for (x = 0; x < 32; x++) {
                u16 e = antes[origem[i] * 32 + x];
                const u8 *linha = blocos + (e & 0x3FF) * 64 + (e & 0x800 ? 56 : 0);
                for (y = 0; y < 8; y++) {
                    for (k = 0; k < 8; k++) {
                        novos[(i * 32 + x) * 64 + y * 8 + k] = linha[e & 0x400 ? 7 - k : k];
                    }
                }
            }
        }
        for (i = 0; i < 8; i++) {
            for (x = 0; x < 32; x++) {
                mapa[(16 + i) * 32 + x] = ordem[i] < LINHAS ? antes[ordem[i] * 32 + x] : livre + (ordem[i] - LINHAS) * 32 + x;
            }
        }
        DC_FlushRange(novos, 2 * 32 * 64);
        BG_LoadCharTilesData(data->bgConfig, GF_BG_LYR_SUB_2, novos, 2 * 32 * 64, livre);
        BgCommitTilemapBufferToVram(data->bgConfig, GF_BG_LYR_SUB_2);
    }
    Heap_Free(novos);
    Heap_Free(antes);
    Heap_Free(arquivo);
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
        { GF_BG_LYR_SUB_0, 0,  19, 32, 4, 9,  257 },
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
    RemixCartao_Esticar(data);
    GfGfxLoader_LoadCharData(NARC_a_0_4_9, 44, data->bgConfig, GF_BG_LYR_SUB_3, 0, 0, FALSE, HEAP_ID_MAIN_MENU);
    int mulher = PlayerProfile_GetTrainerGender(data->profile) == PLAYER_GENDER_FEMALE;
    arquivo = GfGfxLoader_GetScrnData(NARC_a_0_4_9, mulher ? 55 : 54, FALSE, &tela, HEAP_ID_MAIN_MENU);
    if (P3DS_CfgInt("card_mon", 0) && Party_GetCount(SaveArray_Party_Get(data->saveData)) > 0) { // 16 px para a direita, dando lugar ao parceiro
        CopyToBgTilemapRect(data->bgConfig, GF_BG_LYR_SUB_3, 23, 5, 8, 11, tela->rawData, 21, 5, tela->screenWidth >> 3, tela->screenHeight >> 3);
    } else {
        CopyToBgTilemapRect(data->bgConfig, GF_BG_LYR_SUB_3, 21, 5, 10, 11, tela->rawData, 21, 5, tela->screenWidth >> 3, tela->screenHeight >> 3);
    }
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
        if (i == CARTAO_SALDO && RemixCartao_Dado(data, &sCartao[i], "card_line1", texto)) {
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
    if (!RemixCartao_Dado(data, &sCartao[CARTAO_LOCAL], "card_line2", texto)) {
        MsgData *lugares = NewMsgDataFromNarc(MSGDATA_LOAD_LAZY, NARC_msgdata_msg, 279, HEAP_ID_MAIN_MENU);
        ReadMsgDataIntoString(lugares, MapHeader_GetMapSec(LocalFieldData_GetCurrentPosition(Save_LocalFieldData_Get(data->saveData))->mapId), texto);
        DestroyMsgData(lugares);
        RemixCartao_Texto(&sCartao[CARTAO_LOCAL], texto, 136);
        if (FontID_String_GetWidth(0, texto, 0) < 96) {
            CopyU16ArrayToString(texto, rotulo);
            RemixCartao_Texto(&sCartao[CARTAO_LOCAL], texto, 0);
        }
    }
    String_Delete(modelo);
    MessageFormat_Delete(formato);
    DestroyMsgData(msgs);

    // Insignias: 32x32 cada; a animacao de girar tem 12 imagens, e aqui vai so a de frente (48 = cabecalho do NCGR).
    u8 *imagem = Heap_AllocAtEnd(HEAP_ID_MAIN_MENU, 512);
    for (i = 0; i < 16; i++) {
        if (PlayerProfile_TestBadgeFlag(data->profile, i)) {
            ReadFromNarcMemberByIdPair(imagem, NARC_a_0_4_9, 46, 48 + i * 12 * 512, 512);
            BlitBitmapRectToWindow(&sCartao[CARTAO_JOHTO + i / 8], imagem, 0, 0, 32, 28, 8 + i % 8 * 30, i < 8 ? 4 : 0, 32, 28); // o desenho acaba na linha 27; as de Johto descem 4
        }
    }
    Heap_Free(imagem);
    for (i = 0; i < CARTAO_JANELAS; i++) {
        CopyWindowToVram(&sCartao[i]);
    }
    RemixCartao_Extras(data, texto);
    String_Delete(texto);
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
        if (sCartaoNaEquipe && ++sCartaoRelogio >= CARTAO_TROCA) {
            int i;
            sCartaoRelogio = 0;
            sCartaoMostraEquipe ^= 1;
            if (sCartaoMostraEquipe) {
                ClearWindowTilemap(&sCartao[CARTAO_JOHTO]);
            }
            for (i = 0; i < sCartaoNaEquipe; i++) {
                if (sCartaoMostraEquipe) {
                    PutWindowTilemap(&sCartaoEquipe[i]);
                } else {
                    ClearWindowTilemap(&sCartaoEquipe[i]);
                }
            }
            if (!sCartaoMostraEquipe) {
                PutWindowTilemap(&sCartao[CARTAO_JOHTO]);
            }
            ScheduleBgTilemapBufferTransfer(data->bgConfig, GF_BG_LYR_SUB_0);
        }
        if (sCartaoTemVerso && (gSystem.newKeysRaw & PAD_BUTTON_R)) { // com "L = A", newKeys esconde o R
            static const u8 frente[4] = { CARTAO_SALDO, CARTAO_POKEDEX, CARTAO_LOCAL, CARTAO_TEMPO };
            int i;
            sCartaoMostraVerso ^= 1;
            if (!sCartaoMostraVerso) {
                ClearWindowTilemap(&sCartaoVerso);
            }
            for (i = 0; i < 4; i++) {
                if (sCartaoMostraVerso) {
                    ClearWindowTilemap(&sCartao[frente[i]]);
                } else {
                    PutWindowTilemap(&sCartao[frente[i]]);
                }
            }
            if (sCartaoMostraVerso) {
                PutWindowTilemap(&sCartaoVerso);
            }
            ScheduleBgTilemapBufferTransfer(data->bgConfig, GF_BG_LYR_SUB_3);
            PlaySE(SEQ_SE_DP_SELECT);
        }
        if (sCartaoTemFoto && (gSystem.newKeys & PAD_BUTTON_SELECT)) {
            P3DS_RemixFoto = 1;
        }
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
    for (i = 0; i < sCartaoNaEquipe; i++) {
        RemoveWindow(&sCartaoEquipe[i]);
    }
    if (sCartaoTemParceiro) {
        RemoveWindow(&sCartaoParceiro);
    }
    if (sCartaoTemVerso) {
        RemoveWindow(&sCartaoVerso);
    }
    for (i = 0; i < 4; i++) {
        FreeBgTilemapBuffer(data->bgConfig, GF_BG_LYR_SUB_0 + i);
    }
}

