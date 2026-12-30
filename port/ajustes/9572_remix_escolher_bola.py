#!/usr/bin/env python3
"""Remix 9572: escolher a Bola no menu da batalha (pick_ball; precisa de last_ball). Um botao ao lado da Ultima Bola, ou SELECT,
abre a lista das Bolas da Bolsa; a escolhida passa a ser a do botao. A Bola Mestra fica fora. O desenho e o toque da lista ficam em
plataforma/remix_telas.h. Roda na decompilacao preparada ($C), depois do 9568 e do 9571. Pode rodar de novo."""
import sys


def aplicar(caminho, trocas):
    s = open(caminho).read()
    if 'REMIX 9572' in s:
        return
    for velho, novo in trocas:
        if s.count(velho) != 1:
            sys.exit(f'9572: {caminho}: esperava 1, achei {s.count(velho)}: {velho[:90]!r}')
        s = s.replace(velho, novo)
    open(caminho, 'w').write(s)
    print('9572: alterado', caminho)


aplicar('src/battle/battle_controller_player.c', [
    ('// Bola que o L joga agora, ou 0.', '''// REMIX 9572: Bolas da Bolsa que podem ser escolhidas. Devolve quantas; anota ids e quantias se nao forem NULL.
// Ficam fora a Bola Mestra (so pela Bolsa) e as que so existem no Safari, no Concurso de Insetos e no Pal Park.
int RemixBolasDaBolsa(BattleSystem *battleSystem, u16 *ids, u16 *quantias) {
    Bag *bag = BattleSystem_GetBag(battleSystem);
    int n = 0;
    for (int i = 0; i < NUM_BAG_BALLS; i++) {
        ItemSlot *slot = Bag_GetPocketSlotN(bag, POCKET_BALLS, i);
        if (slot == NULL || slot->id == ITEM_NONE || slot->quantity == 0 || slot->id == ITEM_MASTER_BALL || slot->id == ITEM_SAFARI_BALL
            || slot->id == ITEM_SPORT_BALL || slot->id == ITEM_PARK_BALL) {
            continue;
        }
        if (ids != NULL) {
            ids[n] = slot->id;
            quantias[n] = slot->quantity;
        }
        n++;
    }
    return n;
}

// Bola que o L joga agora, ou 0.'''),
    ('            if (Bag_HasItem(bag, sBolas[i], 1, HEAP_ID_BATTLE)) sRemixUltimaBola = sBolas[i];\n        }\n',
     '''            if (Bag_HasItem(bag, sBolas[i], 1, HEAP_ID_BATTLE)) sRemixUltimaBola = sBolas[i];
        }
        if (!sRemixUltimaBola && P3DS_CfgInt("pick_ball", 0)) { // REMIX 9572: so ha outras Bolas; sem isto nao haveria botao
            u16 ids[NUM_BAG_BALLS], quantias[NUM_BAG_BALLS];
            if (RemixBolasDaBolsa(battleSystem, ids, quantias)) sRemixUltimaBola = ids[0];
        }
'''),
])
aplicar('src/battle/battle_input.c', [
    ('// Diz ao port o que mostrar no menu principal: 0 quadros que faltam, 1 bola, 2 quantidade, 3 quem escolhe.\n',
     '''// REMIX 9572: escolher a Bola. Lista: 0 pedida ou aberta, 1 resposta (id), 2 quantas, 8+ ids, 32+ quantias
extern volatile int P3DS_RemixBolas[56]; // psp_ctru.c
extern char P3DS_RemixBolasNome[24][32];
extern int P3DS_RemixUltimaBola;
extern int P3DS_CfgInt(const char *key, int def);
extern int RemixBolasDaBolsa(BattleSystem *battleSystem, u16 *ids, u16 *quantias);

static void RemixAbreBolas(BattleSystem *battleSystem) {
    u16 ids[24], quantias[24];
    int n = RemixBolasDaBolsa(battleSystem, ids, quantias);
    if (n < 2) return;
    for (int i = 0; i < n; i++) {
        P3DS_RemixBolas[8 + i] = ids[i];
        P3DS_RemixBolas[32 + i] = quantias[i];
        RemixNomeItem(ids[i], P3DS_RemixBolasNome[i], 32, HEAP_ID_BATTLE);
    }
    P3DS_RemixBolas[2] = n;
    P3DS_RemixBolas[1] = 0;
    P3DS_RemixBolas[0] = 1;
}

// Diz ao port o que mostrar no menu principal: 0 quadros que faltam, 1 bola, 2 quantidade, 3 ha mais de uma Bola para escolher.
// Devolve 1 para jogar a Bola e 2 se o toque foi no botao de escolher (LUTAR fica embaixo dele).
'''),
    ('static BOOL RemixMenuTela(', 'static int RemixMenuTela('),
    ('    static int sNome;\n', '    static const TouchscreenHitbox sEscolher = { .rect = { .top = 18, .bottom = 38, .left = 98, .right = 127 } };\n    static int sNome;\n'),
    ('    if (menu->touchInput != sTouchArrayMainMenu) return FALSE;\n    u16 bola = RemixBola(',
     '''    if (menu->touchInput != sTouchArrayMainMenu) return FALSE;
    if (P3DS_RemixBolas[1]) { // escolhida na lista; RemixBola confere se ela ainda esta na Bolsa
        P3DS_RemixUltimaBola = P3DS_RemixBolas[1];
        P3DS_RemixBolas[1] = 0;
    }
    u16 bola = RemixBola('''),
    ('    P3DS_RemixMenu[2] = quantia;\n    P3DS_RemixMenu[0] = 5;\n', '''    P3DS_RemixMenu[2] = quantia;
    P3DS_RemixMenu[3] = bola && P3DS_CfgInt("pick_ball", 0) && RemixBolasDaBolsa(battleInput->battleSystem, NULL, NULL) > 1;
    P3DS_RemixMenu[0] = 5;
    if (P3DS_RemixBolas[0]) return FALSE; // a lista esta aberta e fica com os botoes e o toque
    if (P3DS_RemixMenu[3]) {
        BOOL toque = TouchscreenHitbox_TouchNewIsIn(&sEscolher);
        if (toque || ((gSystem.newKeys & PAD_BUTTON_SELECT) && !(gSystem.heldKeys & (PAD_BUTTON_L | PAD_BUTTON_R | PAD_BUTTON_START)))) {
            RemixAbreBolas(battleInput->battleSystem);
            return toque ? 2 : FALSE;
        }
    }
'''),
    ('        rectHit = RemixMenuTela(battleInput, menuTemplate) ? 1 : TouchscreenHitbox_FindRectAtTouchNew(menuTemplate->touchscreenRect); // 1: BATTLE_INPUT_BAG\n',
     '''        rectHit = RemixMenuTela(battleInput, menuTemplate); // 1: BATTLE_INPUT_BAG
        rectHit = rectHit == 1 ? 1 : rectHit == 2 ? -1 : TouchscreenHitbox_FindRectAtTouchNew(menuTemplate->touchscreenRect);
'''),
])
