#!/usr/bin/env python3
"""Remix 9563: batalha. Retrato dos atributos, do clima e dos turnos para a pagina CAMPO do painel Y (battle_field) e
Ultima Bola no botao L (last_ball). Roda na decompilacao preparada ($C). Pode rodar de novo."""
import sys


def aplicar(caminho, trocas):
    s = open(caminho).read()
    if 'REMIX 9563' in s:
        return
    for velho, novo in trocas:
        if s.count(velho) != 1:
            sys.exit(f'9563: {caminho}: esperava 1, achei {s.count(velho)}: {velho[:90]!r}')
        s = s.replace(velho, novo)
    open(caminho, 'w').write(s)
    print('9563: alterado', caminho)


# arvore de uma compilacao anterior: a ultima Bola ficava na memoria da batalha, que e zerada a cada luta
p = 'src/battle/battle_controller_player.c'
s = open(p).read()
if 'static u16 sRemixUltimaBola;\n' in s:
    open(p, 'w').write(s.replace('static u16 sRemixUltimaBola;\n', 'extern int P3DS_RemixUltimaBola; // psp_ctru.c: a memoria daqui e zerada a cada batalha\n#define sRemixUltimaBola P3DS_RemixUltimaBola\n'))
aplicar('src/battle/battle_controller_player.c', [
    ('#include "unk_02035900.h"\n', '''#include "unk_02035900.h"
// REMIX 9563
u16 gRemixBolaPedida; // o jogador apertou L: a escolha da Bolsa vira esta bola
extern int P3DS_RemixUltimaBola; // psp_ctru.c: a memoria daqui e zerada a cada batalha
#define sRemixUltimaBola P3DS_RemixUltimaBola
extern void P3DS_Toast(const char *text);
extern int RemixItemQuantia(u16 item, int quantia, char *out, int max, enum HeapID heapID);

// Bola que o L joga agora, ou 0. As mesmas recusas da Bolsa: so em batalha contra um selvagem e com lugar para guardar.
u16 RemixBola(BattleSystem *battleSystem, int *quantia) {
    Bag *bag = BattleSystem_GetBag(battleSystem);
    if (!P3DS_CfgInt("last_ball", 1) || (BattleSystem_GetBattleType(battleSystem) & ~(BATTLE_TYPE_ROAMER | BATTLE_TYPE_DEBUG))
        || (BattleSystem_GetBattleSpecial(battleSystem) & (BATTLE_SPECIAL_RECORDING | BATTLE_SPECIAL_RECORDED | BATTLE_SPECIAL_GIRATINA))) {
        return 0;
    }
    if (Party_GetCount(BattleSystem_GetParty(battleSystem, BATTLER_PLAYER)) == PARTY_SIZE && PCStorage_CountEmptySpotsInAllBoxes(BattleSystem_GetPcStorage(battleSystem)) == 0) {
        return 0;
    }
    if (!sRemixUltimaBola || !Bag_HasItem(bag, sRemixUltimaBola, 1, HEAP_ID_BATTLE)) {
        sRemixUltimaBola = 0;
        // nenhuma usada ainda: da mais simples para a mais forte
        static const u16 sBolas[] = { ITEM_POKE_BALL, ITEM_GREAT_BALL, ITEM_ULTRA_BALL };
        for (int i = 0; i < 3 && !sRemixUltimaBola; i++) {
            if (Bag_HasItem(bag, sBolas[i], 1, HEAP_ID_BATTLE)) sRemixUltimaBola = sBolas[i];
        }
    }
    *quantia = sRemixUltimaBola ? Bag_GetQuantity(bag, sRemixUltimaBola, HEAP_ID_BATTLE) : 0;
    return sRemixUltimaBola;
}

extern volatile int P3DS_CampoInfo[48]; // psp_ctru.c
/* 0 valido, 1 clima (0 nenhum, 1 chuva, 2 areia, 3 sol, 4 granizo, 5 neblina), 2 turnos (-1 = sem fim), 3 Gravidade, 4 Espaco Truque;
   por lado (8 + 8 * lado): Refletir, Tela de Luz, Salvaguarda, Neblina, Vento de Cauda, Espinhos, Esp. Toxicos, Pedras Ocultas;
   por lutador (24 + 1 * k), atributos -6 a 6 em 4 bits + 6: 24 + lutador; especie em 28 + lutador */
static void RemixRetratoCampo(BattleSystem *battleSystem, BattleContext *ctx) {
    volatile int *p = P3DS_CampoInfo;
    u32 f = ctx->fieldCondition;
    p[1] = f & FIELD_CONDITION_RAIN_ALL ? 1 : f & FIELD_CONDITION_SANDSTORM_ALL ? 2 : f & FIELD_CONDITION_SUN_ALL ? 3 : f & FIELD_CONDITION_HAIL_ALL ? 4 : f & FIELD_CONDITION_FOG ? 5 : 0;
    p[2] = f & (FIELD_CONDITION_RAIN | FIELD_CONDITION_SANDSTORM | FIELD_CONDITION_SUN | FIELD_CONDITION_HAIL)
            && !(f & (FIELD_CONDITION_RAIN_PERMANENT | FIELD_CONDITION_SANDSTORM_PERMANENT | FIELD_CONDITION_SUN_PERMANENT | FIELD_CONDITION_HAIL_PERMANENT))
        ? (int)ctx->fieldConditionData.weatherTurns
        : -1;
    p[3] = (f & FIELD_CONDITION_GRAVITY) >> FIELD_CONDITION_GRAVITY_SHIFT;
    p[4] = (f & FIELD_CONDITION_TRICK_ROOM) >> FIELD_CONDITION_TRICK_ROOM_SHIFT;
    for (int lado = 0; lado < 2; lado++) {
        u32 c = ctx->fieldSideConditionFlags[lado];
        SideConditionData *d = &ctx->fieldSideConditionData[lado];
        volatile int *q = p + 8 + 8 * lado;
        q[0] = c & SIDE_CONDITION_REFLECT ? d->reflectTurns : 0;
        q[1] = c & SIDE_CONDITION_LIGHT_SCREEN ? d->lightScreenTurns : 0;
        q[2] = c & SIDE_CONDITION_SAFEGUARD ? d->safeguardTurns : 0;
        q[3] = c & SIDE_CONDITION_MIST ? d->mistTurns : 0;
        q[4] = (c & SIDE_CONDITION_TAILWIND) >> SIDE_CONDITION_TAILWIND_SHIFT;
        q[5] = c & SIDE_CONDITION_SPIKES ? d->spikesLayers : 0;
        q[6] = c & SIDE_CONDITION_TOXIC_SPIKES ? d->toxicSpikesLayers : 0;
        q[7] = c & SIDE_CONDITION_STEALTH_ROCKS ? 1 : 0;
    }
    for (int b = 0; b < 4; b++) {
        int v = 0;
        BOOL ha = b < BattleSystem_GetMaxBattlers(battleSystem) && ctx->battleMons[b].hp;
        for (int i = 1; i < 8; i++) { // Ataque, Defesa, Velocidade, Atq. Esp., Def. Esp., Precisao, Evasao
            v |= (ha ? ctx->battleMons[b].statChanges[i] & 15 : 6) << (4 * (i - 1));
        }
        p[24 + b] = v;
        p[28 + b] = ha ? ctx->battleMons[b].species : 0;
    }
    p[0] = 1;
}
'''),
    ('    ov12_0223BB64(battleSystem, 0);\n    ov12_02237ED0(battleSystem, 1);\n\n    ctx->command = CONTROLLER_COMMAND_SELECTION_SCREEN_INPUT;\n',
     '    RemixRetratoCampo(battleSystem, ctx);\n    gRemixBolaPedida = 0;\n\n    ov12_0223BB64(battleSystem, 0);\n    ov12_02237ED0(battleSystem, 1);\n\n    ctx->command = CONTROLLER_COMMAND_SELECTION_SCREEN_INPUT;\n'),
    ('                        } else {\n                            ctx->playerActions[battlerId].command = CONTROLLER_COMMAND_ITEM_INPUT;\n                            ctx->unk_0[battlerId] = 7;\n                        }\n',
     '''                        } else if (gRemixBolaPedida && battlerId == BATTLER_PLAYER) {
                            BattleItem *bola = (BattleItem *)&ctx->playerActions[battlerId].unk8;
                            bola->id = gRemixBolaPedida;
                            bola->page = BTLPOCKETLIST_BALLS;
                            gRemixBolaPedida = 0;
                            ctx->playerActions[battlerId].command = CONTROLLER_COMMAND_ITEM_INPUT;
                            ctx->unk_0[battlerId] = SSI_STATE_13;
                        } else {
                            ctx->playerActions[battlerId].command = CONTROLLER_COMMAND_ITEM_INPUT;
                            ctx->unk_0[battlerId] = 7;
                        }
'''),
    ('                Bag_TakeItem(BattleSystem_GetBag(battleSystem), item->id, 1, HEAP_ID_BATTLE);\n                BagCursor_Battle_SetLastUsedItem(',
     '                Bag_TakeItem(BattleSystem_GetBag(battleSystem), item->id, 1, HEAP_ID_BATTLE);\n                sRemixUltimaBola = item->id;\n                BagCursor_Battle_SetLastUsedItem('),
])
aplicar('src/battle/battle_input.c', [
    ('int BattleInput_CheckTouch(BattleInput *battleInput) {\n', '''// REMIX 9563: L no menu principal mostra a bola; L de novo joga
extern u16 gRemixBolaPedida;
extern u16 RemixBola(BattleSystem *battleSystem, int *quantia);
extern int RemixItemQuantia(u16 item, int quantia, char *out, int max, enum HeapID heapID);
extern void P3DS_Toast(const char *text);
static u8 sRemixArmada;

static int RemixUltimaBola(BattleInput *battleInput, const BattleMenuTemplate *menu, int rectHit) {
    int quantia;
    if (menu->touchInput != sTouchArrayMainMenu) return rectHit;
    if (sRemixArmada) sRemixArmada--;
    if (rectHit != -1 || !(gSystem.newKeys & PAD_BUTTON_L) || (gSystem.heldKeys & PAD_BUTTON_R)) return rectHit;
    u16 bola = RemixBola(battleInput->battleSystem, &quantia);
    if (!bola) return rectHit;
    if (!sRemixArmada) {
        char t[64] = "L de novo: ";
        RemixItemQuantia(bola, quantia, t + 11, sizeof(t) - 11, HEAP_ID_BATTLE);
        P3DS_Toast(t);
        sRemixArmada = 150;
        return rectHit;
    }
    sRemixArmada = 0;
    gRemixBolaPedida = bola;
    return 1; // BATTLE_INPUT_BAG em sTouchArrayMainMenu
}

int BattleInput_CheckTouch(BattleInput *battleInput) {
'''),
    ('            rectHit = BattleInput_CheckCursorInput(battleInput);\n            keyPressed++;\n',
     '            rectHit = BattleInput_CheckCursorInput(battleInput);\n            rectHit = RemixUltimaBola(battleInput, menuTemplate, rectHit);\n            keyPressed++;\n'),
])
