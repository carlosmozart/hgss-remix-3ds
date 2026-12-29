#!/usr/bin/env python3
"""Remix 9571: o lado do jogo das telas trazidas do emerald3ds (docs/MUDANCAS.md): aviso de efetividade completo, botao da
Ultima Bola, lista de itens registrados e passos do Repelente. O desenho fica em plataforma/remix_telas.h.
Roda na decompilacao preparada ($C), depois do 9563 e do 9564. Pode rodar de novo."""
import sys


def aplicar(caminho, trocas):
    s = open(caminho).read()
    if 'REMIX 9571' in s:
        return
    for velho, novo in trocas:
        if s.count(velho) != 1:
            sys.exit(f'9571: {caminho}: esperava 1, achei {s.count(velho)}: {velho[:90]!r}')
        s = s.replace(velho, novo)
    open(caminho, 'w').write(s)
    print('9571: alterado', caminho)


# --- efetividade: a conta e a do jogo (ov12_02251D28), sem tocar em nada da batalha
p = 'src/battle/overlay_12_0224E4FC.c'
s = open(p).read()
if 'REMIX 9571' not in s:
    s = s.rstrip('\n') + '''

// REMIX 9571: efeito do golpe em quartos: 0 nenhum, 1 e 2 resiste, 4 efetivo, 8 e 16 eficaz; -1 nao da para dizer.
// A Habilidade do inimigo so conta quando o jogador a sabe: a especie so tem uma, ou ela mudou na batalha.
int RemixEfeito(BattleSystem *battleSystem, BattleContext *ctx, int atk, int def, int golpe) {
    extern int RemixNaoVista(u16 especie);
    BattleMon *alvo = &ctx->battleMons[def];
    int i, tipo, valor = 4, hab, aviso = P3DS_CfgInt("type_hint", 0);
    BOOL fixo = FALSE, quebra = GetBattlerAbility(ctx, atk) == ABILITY_MOLD_BREAKER;
    if (!golpe || !aviso || !alvo->hp || !ctx->trainerAIData.moveData[golpe].power) {
        return -1;
    }
    if (aviso == 1 && (def & 1) && RemixNaoVista(alvo->species)) {
        return -1;
    }
    switch (golpe) {
    case MOVE_STRUGGLE:
    case MOVE_BIDE:
    case MOVE_FUTURE_SIGHT:
    case MOVE_DOOM_DESIRE:
    case MOVE_BEAT_UP:
        return -1;
    case MOVE_HIDDEN_POWER:
        if (!P3DS_CfgInt("hp_type", 0)) {
            return -1; // o jogo nao diz o tipo
        }
        break;
    case MOVE_SONIC_BOOM: case MOVE_DRAGON_RAGE: case MOVE_SEISMIC_TOSS: case MOVE_NIGHT_SHADE: case MOVE_PSYWAVE:
    case MOVE_SUPER_FANG: case MOVE_ENDEAVOR: case MOVE_COUNTER: case MOVE_MIRROR_COAT: case MOVE_METAL_BURST:
    case MOVE_GUILLOTINE: case MOVE_HORN_DRILL: case MOVE_FISSURE: case MOVE_SHEER_COLD:
        fixo = TRUE; // o tipo so decide se acerta
        break;
    }
    tipo = GetBattlerAbility(ctx, atk) == ABILITY_NORMALIZE ? TYPE_NORMAL : GetDynamicMoveType(battleSystem, ctx, atk, golpe);
    if (!tipo && GetBattlerAbility(ctx, atk) != ABILITY_NORMALIZE) {
        tipo = ctx->trainerAIData.moveData[golpe].type;
    }

    hab = GetBattlerAbility(ctx, def);
    if (def & 1) {
        int h1 = GetMonBaseStat_HandleAlternateForm(alvo->species, alvo->form, BASE_ABILITY_1);
        int h2 = GetMonBaseStat_HandleAlternateForm(alvo->species, alvo->form, BASE_ABILITY_2);
        if (h2 && h1 != h2 && (hab == h1 || hab == h2)) {
            hab = ABILITY_NONE;
        }
    }
    if (quebra) {
        hab = ABILITY_NONE;
    }
    if (tipo == TYPE_GROUND && GetBattlerHeldItemEffect(ctx, def) != HOLD_EFFECT_SPEED_DOWN_GROUNDED
        && (hab == ABILITY_LEVITATE || (alvo->unk88.magnetRiseTurns && !(alvo->moveEffectFlags & MOVE_EFFECT_FLAG_INGRAIN)))) {
        return 0;
    }
    if ((tipo == TYPE_ELECTRIC && (hab == ABILITY_VOLT_ABSORB || hab == ABILITY_MOTOR_DRIVE))
        || (tipo == TYPE_WATER && (hab == ABILITY_WATER_ABSORB || hab == ABILITY_DRY_SKIN)) || (tipo == TYPE_FIRE && hab == ABILITY_FLASH_FIRE)) {
        return 0;
    }
    if (hab == ABILITY_SOUNDPROOF) {
        for (i = 0; i < NELEMS(sSoundMoves); i++) {
            if (sSoundMoves[i] == golpe) {
                return 0;
            }
        }
    }
    if (hab == ABILITY_STURDY && (golpe == MOVE_GUILLOTINE || golpe == MOVE_HORN_DRILL || golpe == MOVE_FISSURE || golpe == MOVE_SHEER_COLD)) {
        return 0;
    }
    int t1 = GetBattlerVar(ctx, def, BMON_DATA_TYPE_1, NULL), t2 = GetBattlerVar(ctx, def, BMON_DATA_TYPE_2, NULL);
    for (i = 0; sTypeEffectiveness[i][TYPETABLE_ATTACKER] != TYPE_ENDTABLE; i++) {
        const u8 *linha = sTypeEffectiveness[i];
        if (linha[TYPETABLE_ATTACKER] == TYPE_FORESIGHT) {
            if ((alvo->status2 & STATUS2_FORESIGHT) || GetBattlerAbility(ctx, atk) == ABILITY_SCRAPPY) {
                break;
            }
            continue;
        }
        if (linha[TYPETABLE_ATTACKER] == tipo && (linha[TYPETABLE_DEFENDER] == t1 || linha[TYPETABLE_DEFENDER] == t2) && ov12_02251C74(ctx, atk, def, i)) {
            valor = valor * linha[TYPETABLE_EFFECT] / 10; // 0, 5 ou 20
        }
    }
    if (hab == ABILITY_WONDER_GUARD && valor <= 4) {
        return 0;
    }
    return fixo && valor ? -1 : valor;
}
'''
    open(p, 'w').write(s)
    print('9571: alterado', p)

# --- especies vistas pela primeira vez nesta batalha: o aviso (Sim) espera a proxima
aplicar('src/battle/battle_system.c', [
    ('void BattleSystem_SetPokedexSeen(BattleSystem *battleSystem, int battlerId) {\n', '''// REMIX 9571
static u16 sRemixNovas[16];
static u8 sRemixNovasN;

void RemixNovasZera(void) {
    sRemixNovasN = 0;
}

int RemixNaoVista(u16 especie) {
    for (int i = 0; i < sRemixNovasN; i++) {
        if (sRemixNovas[i] == especie) return TRUE;
    }
    return FALSE;
}

static void RemixAnota(BattleSystem *battleSystem, u16 especie) {
    if (sRemixNovasN < NELEMS(sRemixNovas) && !Pokedex_CheckMonSeenFlag(battleSystem->pokedex, especie) && !RemixNaoVista(especie)) {
        sRemixNovas[sRemixNovasN++] = especie;
    }
}

void BattleSystem_SetPokedexSeen(BattleSystem *battleSystem, int battlerId) {
'''),
    ('            Pokedex_SetMonSeenFlag(battleSystem->pokedex, mon);\n        }\n    }\n    if (!(flag & 1)',
     '            if (flag & 1) RemixAnota(battleSystem, GetMonData(mon, MON_DATA_SPECIES, NULL));\n            Pokedex_SetMonSeenFlag(battleSystem->pokedex, mon);\n        }\n    }\n    if (!(flag & 1)'),
])
aplicar('src/battle/battle_controller_player.c', [
    ('BattleContext *BattleContext_New(BattleSystem *battleSystem) {\n', '// REMIX 9571\nextern void RemixNovasZera(void);\n\nBattleContext *BattleContext_New(BattleSystem *battleSystem) {\n    RemixNovasZera();\n'),
])

aplicar('src/battle/battle_input.c', [
    ('#include "unk_0208805C.h"\n', '''#include "unk_0208805C.h"
// REMIX 9571
extern volatile int P3DS_RemixEfeito[16], P3DS_RemixMenu[8]; // psp_ctru.c
extern char P3DS_RemixBolaNome[32];
extern int RemixEfeito(BattleSystem *battleSystem, BattleContext *ctx, int atk, int def, int golpe);
extern int RemixNomeItem(u16 item, char *out, int max, enum HeapID heapID);
'''),
    # efeito de cada golpe em cada lutador
    ('                P3DS_MoveHint[18 + hi] = fm->pp[hi];\n', '''                P3DS_MoveHint[18 + hi] = fm->pp[hi];
                { // REMIX 9571
                    int eu = battleInput->battlerType >= BATTLER_TYPE_PLAYER_SIDE_SLOT_1 ? battleInput->battlerType - BATTLER_TYPE_PLAYER_SIDE_SLOT_1 : battleInput->battlerType;
                    for (int alvo = 0; alvo < 4; alvo++) {
                        P3DS_RemixEfeito[hi * 4 + alvo] = alvo == eu || alvo >= BattleSystem_GetMaxBattlers(battleInput->battleSystem) ? -1 : RemixEfeito(battleInput->battleSystem, hctx, eu, alvo, mv);
                    }
                }
'''),
    ('            P3DS_TargetHint[2 + ti] = ok;\n', '            P3DS_TargetHint[2 + ti] = ok;\n            P3DS_TargetHint[14 + ti] = tb; // REMIX 9571\n'),
    # Ultima Bola: botao na tela de toque
    ('    if (sRemixArmada) sRemixArmada--;\n', '''    if (sRemixArmada) sRemixArmada--;
    if (gRemixBolaPedida) return rectHit;
'''),
    ('int BattleInput_CheckTouch(BattleInput *battleInput) {\n', '''// Diz ao port o que mostrar no menu principal: 0 quadros que faltam, 1 bola, 2 quantidade, 3 quem escolhe.
static BOOL RemixMenuTela(BattleInput *battleInput, const BattleMenuTemplate *menu) {
    static const TouchscreenHitbox sBotao = { .rect = { .top = 18, .bottom = 38, .left = 128, .right = 254 } };
    static int sNome;
    int quantia = 0;
    if (menu->touchInput != sTouchArrayMainMenu) return FALSE;
    u16 bola = RemixBola(battleInput->battleSystem, &quantia);
    if (bola && bola != sNome) RemixNomeItem(bola, P3DS_RemixBolaNome, 32, HEAP_ID_BATTLE);
    sNome = bola;
    P3DS_RemixMenu[1] = bola;
    P3DS_RemixMenu[2] = quantia;
    P3DS_RemixMenu[0] = 5;
    if (!bola || !TouchscreenHitbox_TouchNewIsIn(&sBotao)) return FALSE;
    gRemixBolaPedida = bola;
    return TRUE;
}

int BattleInput_CheckTouch(BattleInput *battleInput) {
'''),
    ('        rectHit = TouchscreenHitbox_FindRectAtTouchNew(menuTemplate->touchscreenRect);\n\n        if (rectHit == -1) {\n            rectHit = BattleInput_CheckCursorInput(battleInput);\n            rectHit = Remix',
     '        rectHit = RemixMenuTela(battleInput, menuTemplate) ? 1 : TouchscreenHitbox_FindRectAtTouchNew(menuTemplate->touchscreenRect); // 1: BATTLE_INPUT_BAG\n\n        if (rectHit == -1) {\n            rectHit = BattleInput_CheckCursorInput(battleInput);\n            rectHit = Remix'),
])

# --- itens registrados: com mais de um, Y abre a lista; e os passos do Repelente
aplicar('src/field/field_control.c', [
    ('void FieldInput_Update(FieldInput *fieldInput, FieldSystem *fieldSystem, u16 newKeys, u16 heldKeys) {\n', '''// REMIX 9571
extern volatile int P3DS_RemixLista[8], P3DS_RemixRepel; // psp_ctru.c. Lista: 0 pedida ou aberta, 1 resposta, 2+ itens
extern char P3DS_RemixListaNome[4][32];
extern int RemixNomeItem(u16 item, char *out, int max, enum HeapID heapID);
extern u16 RemixRegistrado(Bag *bag, int i, enum HeapID heapID);

static BOOL RemixAbreLista(FieldSystem *fieldSystem) {
    Bag *bag = Save_Bag_Get(fieldSystem->saveData);
    int n = 0;
    u16 itens[4] = { Bag_GetRegisteredItem1(bag), Bag_GetRegisteredItem2(bag), RemixRegistrado(bag, 0, HEAP_ID_FIELD2), RemixRegistrado(bag, 1, HEAP_ID_FIELD2) };
    for (int i = 0; i < 4; i++) {
        P3DS_RemixLista[2 + i] = itens[i];
        if (itens[i]) {
            RemixNomeItem(itens[i], P3DS_RemixListaNome[i], 32, HEAP_ID_FIELD2);
            n++;
        }
    }
    if (n < 2) return FALSE;
    P3DS_RemixLista[1] = 0;
    P3DS_RemixLista[0] = 1;
    return TRUE;
}

void FieldInput_Update(FieldInput *fieldInput, FieldSystem *fieldSystem, u16 newKeys, u16 heldKeys) {
    P3DS_RemixRepel = *RoamerSave_GetRepelAddr(Save_Roamers_Get(fieldSystem->saveData));
'''),
    ('    if (moveState == PLAYER_MOVE_STATE_END || moveState == PLAYER_MOVE_STATE_NONE) {\n        if (shouldDrawBagIcon && (newKeys & PAD_BUTTON_Y)', '''    const int daLista = P3DS_RemixLista[1]; // REMIX 9571
    P3DS_RemixLista[1] = 0;

    if (moveState == PLAYER_MOVE_STATE_END || moveState == PLAYER_MOVE_STATE_NONE) {
        if (daLista && shouldDrawBagIcon) {
            if (ov01_021E690C(fieldSystem) == TRUE) {
                fieldInput->registeredItem = daLista;
            }
        } else if (shouldDrawBagIcon && (newKeys & PAD_BUTTON_Y)'''),
    ('                        else if (gSystem.heldKeys & PAD_BUTTON_L) fieldInput->registeredItem = 4;\n',
     '                        else if (gSystem.heldKeys & PAD_BUTTON_L) fieldInput->registeredItem = 4;\n                        else if (RemixAbreLista(fieldSystem)) fieldInput->registeredItem = 0;\n'),
])
