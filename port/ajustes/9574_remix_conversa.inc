// HGSS Remix: parte comum das missoes do ramo ideias (9574 a 9576): letras, conversa, personagem no mapa e equipe do adversario.
// Incluido no meio de cada arquivo; tudo aqui e static. Mesmo metodo do 9585 e do 9586.
#define COMUM static __attribute__((unused))
extern int P3DS_CfgInt(const char *key, int def);
extern void PSPNativeMemLog(const char *fmt, ...);

typedef struct {
    u16 especie, item;
    u8 nivel, nature, ev[6]; // PS, Ataque, Defesa, Velocidade, Ataque Esp., Defesa Esp.
    u16 golpes[4];
} MisMon;

enum { C_ABRE, C_ESPERA, C_SIMNAO, C_FECHA, C_FIM, C_LIVRE }; // cada missao comeca os estados dela em C_LIVRE
typedef struct {
    int estado, depois;
    const char *nao; // com texto: a fala termina em pergunta, e esta e a resposta ao "Nao"
    u8 impressora, quem, passo, total;
    s16 pausa;
    u32 resposta;
    Window janela;
    String *fala;
    struct ListMenu2D *menu;
    EventObjectMovementMan *anda;
    u8 *foto;
    u16 texto[512];
} Missao;

static const WindowTemplate sSimNao = { .bgId = GF_BG_LYR_MAIN_3, .left = 25, .top = 13, .width = 6, .height = 4, .palette = 13, .baseTile = 0x021F };
static u8 sOcupado, sEspera;
static u16 sMapa;

COMUM BOOL Marca(FieldSystem *fs, u16 m) {
    return Save_VarsFlags_CheckFlagInArray(Save_VarsFlags_Get(fs->saveData), m);
}
COMUM void PoeMarca(FieldSystem *fs, u16 m) {
    Save_VarsFlags_SetFlagInArray(Save_VarsFlags_Get(fs->saveData), m);
}

// UTF-8 daqui para as letras do jogo; %s = nome do jogador. Continua em out[n] e devolve o fim.
COMUM int Escreve(const char *texto, u16 *out, int n, int max) {
    const u8 *t = (const u8 *)texto;
    while (*t && n < max - 1) {
        u8 x = *t++;
        int r = CHAR_SPACE;
        if (x == '%' && *t == 's') {
            const u16 *nome = PlayerProfile_GetNamePtr(Save_PlayerData_GetProfile(SaveData_Get()));
            for (int i = 0; i < PLAYER_NAME_LENGTH && nome[i] != EOS && n < max - 1; i++) out[n++] = nome[i];
            t++;
            continue;
        }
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
        else if (x == ':') r = CHAR_COLON;
        out[n++] = (u16)r;
    }
    out[n] = EOS;
    return n;
}

COMUM void Diz(Missao *e, const char *texto, int depois) {
    Escreve(texto, e->texto, 0, 512);
    e->estado = C_ABRE;
    e->depois = depois;
    e->nao = NULL;
}
COMUM void Pergunta(Missao *e, const char *texto, int sim, const char *nao) {
    Diz(e, texto, sim);
    e->nao = nao;
}

COMUM void Para(FieldSystem *fs) {
    fs->textbox_open = TRUE;
    MapObjectManager_PauseAllMovement(fs->mapObjectManager);
}

// Os estados da conversa. Devolve FALSE quando o estado e da missao.
COMUM BOOL Conversa(TaskManager *tm, Missao *e) {
    FieldSystem *fs = TaskManager_GetFieldSystem(tm);
    Options *opcoes = Save_PlayerData_GetOptionsAddr(fs->saveData);
    switch (e->estado) {
    case C_ABRE:
        Para(fs);
        InitWindow(&e->janela);
        DialogBox_AddWindowToLayer3(fs->bgConfig, &e->janela, GF_BG_LYR_MAIN_3);
        DialogBox_LoadFrame(&e->janela, opcoes);
        e->fala = String_New(512, HEAP_ID_FIELD2);
        CopyU16ArrayToString(e->fala, e->texto);
        e->impressora = DialogBox_PrintMessage(&e->janela, e->fala, opcoes, TRUE);
        e->estado = C_ESPERA;
        return TRUE;
    case C_ESPERA:
        if (!DialogBox_IsPrintFinished(e->impressora) || IsFanfarePlaying()) return TRUE;
        if (e->nao) {
            LoadUserFrameGfx1(fs->bgConfig, GF_BG_LYR_MAIN_3, 0x3D9, 11, 0, HEAP_ID_FIELD1);
            e->menu = Std_CreateYesNoMenu(fs->bgConfig, &sSimNao, 0x3D9, 11, HEAP_ID_FIELD1);
            e->estado = C_SIMNAO;
        } else if ((gSystem.newKeys & (PAD_BUTTON_A | PAD_BUTTON_B)) || (gSystem.simulatedInputs & PAD_BUTTON_A)) {
            e->estado = C_FECHA;
        }
        return TRUE;
    case C_SIMNAO: {
        int r = Handle2dMenuInput_DeleteOnFinish(e->menu, HEAP_ID_FIELD1);
        if (r == LIST_NOTHING_CHOSEN) return TRUE;
        e->menu = NULL;
        e->resposta = r;
        e->estado = C_FECHA;
        return TRUE;
    }
    case C_FECHA:
        ClearFrameAndWindow2(&e->janela, 0);
        RemoveWindow(&e->janela);
        String_Delete(e->fala);
        e->fala = NULL;
        e->estado = e->depois;
        if (e->nao && e->resposta) Diz(e, e->nao, C_FIM);
        return TRUE;
    }
    return FALSE;
}

COMUM void Termina(FieldSystem *fs, Missao *e) {
    fs->textbox_open = FALSE;
    MapObjectManager_UnpauseAllMovement(fs->mapObjectManager);
    sOcupado = FALSE;
    Heap_Free(e);
}

COMUM Missao *Comeca(FieldSystem *fs, TaskFunc tarefa) {
    Missao *e = Heap_Alloc(HEAP_ID_FIELD2, sizeof(Missao));
    memset(e, 0, sizeof(Missao));
    sOcupado = TRUE;
    PlaySE(SEQ_SE_DP_SELECT);
    FieldSystem_CreateTask(fs, tarefa, e);
    return e;
}

// Todo quadro no mapa: TRUE quando ja da para por os personagens. O jogo original os tira sozinho quando o mapa muda.
COMUM BOOL NoMapa(FieldSystem *fs) {
    if (!fs || !fs->location || !fs->mapObjectManager) return FALSE;
    if (sMapa != fs->location->mapId) {
        sMapa = fs->location->mapId;
        sEspera = 0;
    }
    if (!fs->runningFieldMap || fs->processManager->isPaused || sOcupado || !fs->saveData || !fs->playerAvatar) return FALSE;
    if (fs->mapLoadType != MAP_LOAD_TYPE_OVERWORLD) return FALSE;
    if (sEspera < 2) {
        sEspera++;
        return FALSE;
    }
    return TRUE;
}

COMUM void PoePersonagem(FieldSystem *fs, int id, int x, int z, int sprite, int dir) {
    int dx = (int)PlayerAvatar_GetXCoord(fs->playerAvatar) - x, dz = (int)PlayerAvatar_GetZCoord(fs->playerAvatar) - z;
    if (dx * dx + dz * dz > 24 * 24 || (!dx && !dz)) return;
    if (dx * dx + dz * dz <= 2 && (gSystem.heldKeys & (PAD_KEY_UP | PAD_KEY_DOWN | PAD_KEY_LEFT | PAD_KEY_RIGHT))) return; // pode estar entrando ali agora
    LocalMapObject *o = MapObjectManager_GetFirstActiveObjectByID(fs->mapObjectManager, id);
    if (o) {
        if (MapObject_GetFlagsBitsMask(o, MAPOBJECTFLAG_UNK12)) sub_02060F78(o); // o chao pode carregar depois
        return;
    }
    LocalMapObject *ali = MapObjectManager_GetFirstObjectWithXAndZ(fs->mapObjectManager, x, z, TRUE);
    if (ali && MapObject_GetID(ali) != obj_partner_poke) return;
    ObjectEvent ev;
    memset(&ev, 0, sizeof(ev));
    ev.id = id;
    ev.spriteId = sprite;
    ev.movement = dir;
    ev.facingDirection = dir;
    ev.x = x;
    ev.z = z;
    o = MapObject_CreateFromObjectEventWithId(fs->mapObjectManager, id, 1, fs->location->mapId, &ev);
    if (!o) return;
    VecFx32 lugar;
    MapObject_CopyPositionVector(o, &lugar);
    lugar.y = MapObject_GetPositionVectorYCoord(PlayerAvatar_GetMapObject(fs->playerAvatar));
    MapObject_SetPositionVector(o, &lugar);
    sub_02060F78(o);
    MapObject_SetVisible(o, FALSE); // nome trocado na decompilacao: FALSE mostra
    PSPNativeMemLog("[MISSOES] personagem %x no mapa %d em %d,%d", id, (int)fs->location->mapId, x, z);
}

// Botao A no mapa: o personagem na frente do jogador, ou NULL se agora nao da para conversar.
COMUM LocalMapObject *NaFrente(FieldSystem *fs, u16 teclas) {
    if (!(teclas & PAD_BUTTON_A) || !fs || !fs->saveData || !fs->location || !fs->playerAvatar || !fs->mapObjectManager || sOcupado) return NULL;
    if (!FieldSystem_IsPlayerMovementAllowed(fs) || fs->mapLoadType != MAP_LOAD_TYPE_OVERWORLD) return NULL;
    u32 ms = PlayerAvatar_GetPlayerMoveState(fs->playerAvatar);
    if (ms != PLAYER_MOVE_STATE_END && ms != PLAYER_MOVE_STATE_NONE) return NULL;
    int dir = (int)PlayerAvatar_GetFacingDirection(fs->playerAvatar);
    int x = (int)PlayerAvatar_GetXCoord(fs->playerAvatar) + (dir == 3) - (dir == 2);
    int z = (int)PlayerAvatar_GetZCoord(fs->playerAvatar) + (dir == 1) - (dir == 0);
    return MapObjectManager_GetFirstObjectWithXAndZ(fs->mapObjectManager, x, z, FALSE);
}
COMUM void Vira(FieldSystem *fs, LocalMapObject *o) {
    MapObject_SetFacingDirection(o, (int)PlayerAvatar_GetFacingDirection(fs->playerAvatar) ^ 1);
}

// Troca a equipe que o jogo montou. "nivel": 0 = o de cada um; senao, o do ultimo, e os outros um abaixo.
COMUM void MontaEquipe(BattleSetup *luta, const MisMon *t, int n, int nivel, enum HeapID heapID) {
    Pokemon *mon = AllocMonZeroed(heapID);
    luta->trainer[BATTLER_ENEMY].data.npoke = n;
    luta->trainer[BATTLER_ENEMY].data.aiFlags = 7;
    for (int k = 0; k < 4; k++) luta->trainer[BATTLER_ENEMY].data.items[k] = ITEM_NONE;
    Party_InitWithMaxSize(luta->party[BATTLER_ENEMY], PARTY_SIZE);
    for (int i = 0; i < n; i++) {
        u32 pid, x;
        do pid = MTRandom();
        while (GetNatureFromPersonality(pid) != t[i].nature);
        CreateMon(mon, t[i].especie, nivel ? nivel - (i != n - 1) : t[i].nivel, 31, TRUE, pid, OT_ID_RANDOM_NO_SHINY, 0);
        for (int k = 0; k < 6; k++) {
            x = t[i].ev[k];
            SetMonData(mon, MON_DATA_HP_EV + k, &x);
        }
        for (int k = 0; k < 4; k++) MonSetMoveInSlot(mon, t[i].golpes[k], k);
        x = t[i].item;
        SetMonData(mon, MON_DATA_HELD_ITEM, &x);
        CalcMonLevelAndStats(mon);
        x = GetMonData(mon, MON_DATA_MAX_HP, NULL);
        SetMonData(mon, MON_DATA_HP, &x);
        Party_AddMon(luta->party[BATTLER_ENEMY], mon);
    }
    Heap_Free(mon);
}
COMUM void FalaNaLuta(const char *texto, String *str) {
    u16 t[128];
    Escreve(texto, t, 0, 128);
    CopyU16ArrayToString(str, t);
}
