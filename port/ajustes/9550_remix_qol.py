#!/usr/bin/env python3
"""Remix 9550: QoL pequenas dos jogos atuais (docs/MUDANCAS.md).
 - premier_10: uma Bola Premier a cada 10 Poke Bolas compradas (shop_menu.c);
 - everstone_sure: a Everstone sempre passa a natureza ao ovo (get_egg.c);
 - destiny_knot: segurado por um dos pais, passa cinco IVs em vez de tres (get_egg.c);
 - egg_one_cycle: o Ovo da equipe fica com um ciclo so e nasce na contagem seguinte (get_egg.c);
 - vitamin_max: vitaminas vao ate 252 em vez de 100 (use_item_on_mon.c);
 - pergunta do Repelente em portugues: "Usar outro Repelente?" (scrcmd_message.c);
 - center_fast: Centro Pokemon com menos falas (script_manager.c, scrcmd_message.c, scrcmd_c.c).
Com a opcao desligada, o jogo faz o mesmo que o original, inclusive na ordem dos sorteios.
Roda na decompilacao preparada ($C). Pode rodar de novo."""
import sys

DECL = 'extern int P3DS_CfgInt(const char *key, int def); // REMIX 9550\n'


def aplicar(caminho, include, trocas, extra=''):
    s = open(caminho).read()
    if 'REMIX 9550' in s:
        return
    for velho, novo, vezes in trocas:
        if s.count(velho) != vezes:
            sys.exit(f'9550: {caminho}: esperava {vezes}, achei {s.count(velho)}: {velho[:80]!r}')
        s = s.replace(velho, novo)
    if s.count(include) != 1:
        sys.exit(f'9550: {caminho}: include nao encontrado')
    open(caminho, 'w').write(s.replace(include, include + DECL + extra))
    print('9550: alterado', caminho)


# A Bolsa pode nao ter lugar para todas: entrega as que couberem.
aplicar('src/overlay_03/shop_menu.c', '#include "unk_02092B04.h"\n', [
    ('data->quantity >= 10 && Bag_AddItem(data->inventory, ITEM_PREMIER_BALL, 1, HEAP_ID_FIELD2) == TRUE) {',
     'data->quantity >= 10 && RemixPremier(data) > 0) {', 1),
    ('            GameStats_Inc(data->gameStats, GAME_STAT_PREMIER_BALLS_EARNED);\n', '', 1),
], '''static int RemixPremier(MartData *data) {
    int n = P3DS_CfgInt("premier_10", 1) ? data->quantity / 10 : 1;
    while (n > 0 && Bag_AddItem(data->inventory, ITEM_PREMIER_BALL, n, HEAP_ID_FIELD2) != TRUE) {
        n--;
    }
    if (n > 0) {
        GameStats_Add(data->gameStats, GAME_STAT_PREMIER_BALLS_EARNED, n);
    }
    return n;
}
''')

aplicar('src/get_egg.c', '#include "unk_02092BE8.h"\n', [
    ('if (LCRandom() >= 0x7FFF) {', 'if (!P3DS_CfgInt("everstone_sure", 1) && LCRandom() >= 0x7FFF) {', 2),
    ('static void InheritIVs(Pokemon *egg, Daycare *dayCare) {\n    u8 statsToInherit[NUM_INHERITED_IVS];\n',
     '#define REMIX_KNOT_IVS 5\n'
     'static int RemixInheritedIVs(Daycare *dayCare) {\n'
     '    if (P3DS_CfgInt("destiny_knot", 0)) {\n'
     '        for (int i = 0; i < NUM_DAYCARE_MONS; i++) {\n'
     '            if (GetBoxMonData(Daycare_GetBoxMonI(dayCare, i), MON_DATA_HELD_ITEM, NULL) == ITEM_DESTINY_KNOT) {\n'
     '                return REMIX_KNOT_IVS;\n'
     '            }\n        }\n    }\n'
     '    return NUM_INHERITED_IVS;\n}\n\n'
     'static void InheritIVs(Pokemon *egg, Daycare *dayCare) {\n    const int numIVs = RemixInheritedIVs(dayCare);\n'
     '    u8 statsToInherit[REMIX_KNOT_IVS];\n', 1),
    ('    u8 monToInheritFrom[NUM_INHERITED_IVS];\n', '    u8 monToInheritFrom[REMIX_KNOT_IVS];\n', 1),
    ('i < NUM_INHERITED_IVS; i++', 'i < numIVs; i++', 3),
])

# Ovos rapidos: na proxima contagem (a cada 255 passos), o Ovo vai para o ultimo ciclo, como se tivesse 1; na outra, nasce.
s = open('src/get_egg.c').read()
if 'egg_one_cycle' not in s:
    velho = '                if (friendship != 0) {\n                    if (friendship >= to_sub) {\n'
    if s.count(velho) != 1:
        sys.exit('9550: get_egg.c: ciclos')
    open('src/get_egg.c', 'w').write(s.replace(velho, '''                if (friendship != 0) {
                    if (P3DS_CfgInt("egg_one_cycle", 0)) {
                        friendship = 0;
                    } else if (friendship >= to_sub) {
'''))
    print('9550: ciclos dos ovos')

# As frutas que baixam EVs continuam como no original: acima de 100, caem para 100.
aplicar('src/use_item_on_mon.c', '#include "pokemon_mood.h"\n', [
    ('Ev < MAX_EV_VITAMINS && ', 'Ev < RemixVitaminMax() && ', 6),
    ('    if (ev >= MAX_EV_VITAMINS && by > 0) {', '    const s32 vitaminMax = by > 0 ? RemixVitaminMax() : MAX_EV_VITAMINS;\n\n    if (ev >= vitaminMax && by > 0) {', 1),
    ('    if (ev > MAX_EV_VITAMINS) {\n        ev = MAX_EV_VITAMINS;', '    if (ev > vitaminMax) {\n        ev = vitaminMax;', 1),
], '''static int RemixVitaminMax(void) {
    return P3DS_CfgInt("vitamin_max", 0) ? 252 : MAX_EV_VITAMINS;
}
''')

# Centro Pokemon: a saudacao vira "O de sempre?", e somem o "Obrigada por esperar" e o "Volte sempre" (com o botao que
# ele pede). As demais falas do mesmo roteiro (Pokerus, troca do parceiro, cartao de 4 estrelas) continuam.
aplicar('src/script_manager.c', '#include "task.h"\n', [
    ('    ScriptRunByIndex(ctx, r6);\n#if PSPOKE_QOL_REPEL_PROMPT\n',
     '    ScriptRunByIndex(ctx, r6);\n'
     '    sRemixNurse = scriptId == std_nurse_joy && P3DS_CfgInt("center_fast", 1) ? ctx : NULL;\n'
     '    sRemixNurseScripts = ctx->mapScripts;\n'
     '    sRemixNurseNoWait = FALSE;\n#if PSPOKE_QOL_REPEL_PROMPT\n', 1),
], '''static ScriptContext *sRemixNurse;
static const void *sRemixNurseScripts;
static BOOL sRemixNurseNoWait;
// A fala que entra no lugar desta, ou -1 para pular.
int RemixNurseMsg(ScriptContext *ctx, int msg) {
    if (ctx != sRemixNurse || ctx->mapScripts != sRemixNurseScripts) {
        return msg;
    }
    switch (msg) {
    case 0:
    case 83:
    case 84:
        return 6;
    case 3:
    case 9:
        sRemixNurseNoWait = TRUE;
        return -1;
    case 2:
    case 8:
        return -1;
    }
    return msg;
}
// Verdadeiro uma vez, para o WaitButton que segue uma fala pulada.
BOOL RemixNurseSkipWait(ScriptContext *ctx) {
    if (!sRemixNurseNoWait || ctx != sRemixNurse) {
        return FALSE;
    }
    sRemixNurseNoWait = FALSE;
    return TRUE;
}
''')
aplicar('src/field/scrcmd_message.c', '#include <stdio.h>\n', [
    ('BOOL ScrCmd_NPCMsg(ScriptContext *ctx) {\n    u8 messageNum = ScriptReadByte(ctx);\n',
     'BOOL ScrCmd_NPCMsg(ScriptContext *ctx) {\n    int messageNum = RemixNurseMsg(ctx, ScriptReadByte(ctx));\n'
     '    if (messageNum < 0) {\n        return FALSE;\n    }\n', 1),
    ('BOOL ScrCmd_NonNPCMsgVar(ScriptContext *ctx) {\n    u16 messageNum = ScriptGetVar(ctx);\n',
     'BOOL ScrCmd_NonNPCMsgVar(ScriptContext *ctx) {\n    u16 original = ScriptGetVar(ctx);\n'
     '    u16 messageNum = RemixNurseMsg(ctx, original);\n'
     '    if (messageNum != original) { // a saudacao curta diz o nome do jogador\n'
     '        MessageFormat **msgFmt = FieldSysGetAttrAddr(ctx->fieldSystem, SCRIPTENV_MESSAGE_FORMAT);\n'
     '        BufferPlayersName(*msgFmt, 0, Save_PlayerData_GetProfile(FieldSystem_GetSaveData(ctx->fieldSystem)));\n'
     '    }\n', 1),
], 'int RemixNurseMsg(ScriptContext *ctx, int msg);\n')
aplicar('src/scrcmd_c.c', '#include "alph_puzzle.h"\n', [
    ('BOOL ScrCmd_WaitButton(ScriptContext *ctx) {\n',
     'BOOL ScrCmd_WaitButton(ScriptContext *ctx) {\n    if (RemixNurseSkipWait(ctx)) {\n        return FALSE;\n    }\n', 1),
], 'BOOL RemixNurseSkipWait(ScriptContext *ctx);\n')

# A pergunta do Repelente vem do pspoke, escrita com os codigos das letras do jogo: "Use another " vira "Usar outro ".
p = 'src/field/scrcmd_message.c'
velho = '0x013F, 0x0157, 0x0149, 0x01DE, 0x0145, 0x0152, 0x0153, 0x0158, 0x014C, 0x0149, 0x0156, 0x01DE, 0xFFFF'
novo = '0x013F, 0x0157, 0x0145, 0x0156, 0x01DE, 0x0153, 0x0159, 0x0158, 0x0156, 0x0153, 0x01DE, 0xFFFF'
s = open(p).read()
if novo not in s:
    if s.count(velho) != 1:
        sys.exit('9550: ' + p + ': pergunta do Repelente nao encontrada')
    open(p, 'w').write(s.replace(velho, novo))
    print('9550: pergunta do Repelente em portugues')
