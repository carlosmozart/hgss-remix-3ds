#!/usr/bin/env python3
"""Remix 9561: funcoes novas de docs/MUDANCAS.md, todas com opcao no menu L + R + Y (aba REMIX).
O codigo comum fica em 9561_remix_funcoes.c. Roda na decompilacao preparada ($C). Pode rodar de novo."""
import shutil
import sys
from pathlib import Path

shutil.copyfile(Path(__file__).with_name('9561_remix_funcoes.c'), 'src/remix_funcoes.c')
CFG = 'extern int P3DS_CfgInt(const char *key, int def);\n'


def aplicar(caminho, include, decl, trocas):
    s = open(caminho).read()
    if 'REMIX 9561' in s:
        return
    for velho, novo in [(include, include + '// REMIX 9561\n' + decl)] + trocas:
        if s.count(velho) != 1:
            sys.exit(f'9561: {caminho}: esperava 1, achei {s.count(velho)}: {velho[:90]!r}')
        s = s.replace(velho, novo)
    open(caminho, 'w').write(s)
    print('9561: alterado', caminho)


aplicar('src/battle/battle_command.c', '#include "unk_0208805C.h"\n',
        'extern int P3DS_CfgInt(const char *key, int def);\n'
        'extern u32 RemixExp(Pokemon *mon, u32 exp);\n'
        'extern int RemixCompartExp(Party *equipe, enum HeapID heapID);\n'
        'extern BOOL RemixRecebeExp(Pokemon *mon);\n'
        'extern void RemixAvisoPegar(Pokemon *mon, int lugar);\n'
        'static BOOL sRemixExpCaptura; // EXP por captura em andamento\n'
        'static BOOL sRemixCapturaFeita;\n'
        'static int sRemixModoExp;\n', [
    # Compart. Exp.
    ('        totalExp = (totalExp * ctx->battleMons[ctx->battlerIdFainted].level) / 7;\n',
     '        totalExp = (totalExp * ctx->battleMons[ctx->battlerIdFainted].level) / 7;\n'
     '        int modoExp = RemixCompartExp(BattleSystem_GetParty(battleSystem, 0), HEAP_ID_BATTLE);\n'
     '        if (modoExp) {\n'
     '            int outros = 0;\n'
     '            for (int i = 0; i < Party_GetCount(BattleSystem_GetParty(battleSystem, 0)); i++) {\n'
     '                outros += RemixRecebeExp(BattleSystem_GetPartyMon(battleSystem, 0, i)) && !(ctx->unk_A4[(ctx->battlerIdFainted >> 1) & 1] & MaskOfFlagNo(i));\n'
     '            }\n'
     '            ctx->gainedExp = modoExp == 1 || !expMonsCnt ? totalExp : totalExp / expMonsCnt;\n'
     '            ctx->partyGainedExp = modoExp == 1 || !outros ? totalExp / 2 : totalExp / 2 / outros;\n'
     '            if (ctx->gainedExp == 0) ctx->gainedExp = 1;\n'
     '            if (ctx->partyGainedExp == 0) ctx->partyGainedExp = 1;\n'
     '            return FALSE;\n'
     '        }\n'),
    ('    msgLoader = BattleSystem_GetMessageLoader(data->battleSystem);\n    battleType = BattleSystem_GetBattleType(data->battleSystem);\n    side = (data->ctx->battlerIdFainted >> 1) & 1; // Get side of fainted mon (left or right)\n',
     '    msgLoader = BattleSystem_GetMessageLoader(data->battleSystem);\n    battleType = BattleSystem_GetBattleType(data->battleSystem);\n    side = (data->ctx->battlerIdFainted >> 1) & 1; // Get side of fainted mon (left or right)\n'
     '    int modoExp = data->state == STATE_GET_EXP_START ? RemixCompartExp(BattleSystem_GetParty(data->battleSystem, 0), HEAP_ID_BATTLE) : sRemixModoExp;\n'
     '    sRemixModoExp = modoExp;\n'),
    ('        if (itemEffect == HOLD_EFFECT_EXP_SHARE || (data->ctx->unk_A4[side] & MaskOfFlagNo(slot))) {\n',
     '        if ((modoExp ? RemixRecebeExp(mon) : itemEffect == HOLD_EFFECT_EXP_SHARE) || (data->ctx->unk_A4[side] & MaskOfFlagNo(slot))) {\n'),
    ('            if (itemEffect == HOLD_EFFECT_EXP_SHARE) {\n                totalExp += data->ctx->partyGainedExp;\n',
     '            if (modoExp ? !(data->ctx->unk_A4[side] & MaskOfFlagNo(slot)) : itemEffect == HOLD_EFFECT_EXP_SHARE) {\n                totalExp += data->ctx->partyGainedExp;\n'),
    # EXP extra e limite de nivel
    ('            u32 newExp = GetMonData(mon, MON_DATA_EXPERIENCE, NULL);\n            data->tempData[DATA_GET_EXP_PREV',
     '            totalExp = RemixExp(mon, totalExp);\n            u32 newExp = GetMonData(mon, MON_DATA_EXPERIENCE, NULL);\n            data->tempData[DATA_GET_EXP_PREV'),
    # quem nao lutou recebe sem mensagem; se subir de nivel, o jogo avisa
    ('        if (totalExp) {\n            msg.tag = TAG_NICKNAME_NUM;\n',
     '        if (totalExp && modoExp && !(data->ctx->unk_A4[side] & MaskOfFlagNo(slot))) {\n'
     '            data->state = STATE_GET_EXP_CHECK_LEVEL_UP;\n'
     '        } else if (totalExp) {\n            msg.tag = TAG_NICKNAME_NUM;\n'),
    # EXP por captura: o mesmo trabalho da EXP comum, com o da captura a espera
    ('        data->ctx->getterWork = NULL;\n        Heap_Free(inData);\n        SysTask_Destroy(task);\n        break;\n    }\n}\n',
     '        if (sRemixExpCaptura) {\n            sRemixExpCaptura = FALSE;\n        } else {\n            data->ctx->getterWork = NULL;\n        }\n'
     '        Heap_Free(inData);\n        SysTask_Destroy(task);\n        break;\n    }\n}\n'),
    ('    ctx->getterWork->captureType = captureType;\n', '    ctx->getterWork->captureType = captureType;\n    sRemixCapturaFeita = FALSE;\n    sRemixExpCaptura = FALSE;\n'),
    ('static void Task_GetPokemon(SysTask *task, void *inData) {\n', '''// Devolve TRUE enquanto a EXP da captura e mostrada.
static BOOL RemixExpPorCaptura(GetterWork *data, int battlerId) {
    BattleSystem *bs = data->battleSystem;
    BattleContext *ctx = data->ctx;
    if (!sRemixCapturaFeita) {
        sRemixCapturaFeita = TRUE;
        if (!P3DS_CfgInt("catch_exp", 0) || (BattleSystem_GetBattleType(bs) & (BATTLE_TYPE_TUTORIAL | BATTLE_TYPE_PAL_PARK | BATTLE_TYPE_SAFARI | BATTLE_TYPE_BUG_CONTEST | BATTLE_TYPE_LINK | BATTLE_TYPE_FRONTIER))) {
            return FALSE;
        }
        Party *equipe = BattleSystem_GetParty(bs, 0);
        int lutaram = 0, comItem = 0, outros = 0, modo = RemixCompartExp(equipe, HEAP_ID_BATTLE);
        u32 mask = ctx->unk_A4[(battlerId >> 1) & 1];
        for (int i = 0; i < Party_GetCount(equipe); i++) {
            Pokemon *mon = Party_GetMonByIndex(equipe, i);
            if (!RemixRecebeExp(mon)) continue;
            if (mask & MaskOfFlagNo(i)) lutaram++;
            else outros++;
            if (GetItemVar(ctx, GetMonData(mon, MON_DATA_HELD_ITEM, 0), ITEM_VAR_HOLD_EFFECT) == HOLD_EFFECT_EXP_SHARE) comItem++;
        }
        if (!lutaram) return FALSE;
        u32 exp = GetMonBaseStat(ctx->battleMons[battlerId].species, BASE_EXP_YIELD) * ctx->battleMons[battlerId].level / 7;
        if (modo) {
            ctx->gainedExp = modo == 1 ? exp : exp / lutaram;
            ctx->partyGainedExp = modo == 1 || !outros ? exp / 2 : exp / 2 / outros;
        } else {
            ctx->gainedExp = (comItem ? exp / 2 : exp) / lutaram;
            ctx->partyGainedExp = comItem ? exp / 2 / comItem : 0;
        }
        if (!ctx->gainedExp) ctx->gainedExp = 1;
        ctx->battlerIdFainted = battlerId;
        GetterWork *exper = Heap_Alloc(HEAP_ID_BATTLE, sizeof(GetterWork));
        exper->battleSystem = bs;
        exper->ctx = ctx;
        exper->state = 0;
        exper->tempData[DATA_GET_EXP_PARTY_SLOT] = 0;
        sRemixExpCaptura = TRUE;
        SysTask_CreateOnMainQueue(Task_GetExp, exper, 0);
    }
    return sRemixExpCaptura;
}

static void Task_GetPokemon(SysTask *task, void *inData) {
'''),
    ('            data->state = STATE_GET_POKEMON_CHECK_MON_DATA;\n            UnkBallData_SetBallAnimation(',
     '            if (RemixExpPorCaptura(data, battlerId)) break;\n            data->state = STATE_GET_POKEMON_CHECK_MON_DATA;\n            UnkBallData_SetBallAnimation('),
    # Aviso da Habilidade Pegar
    ('                    SetMonData(mon, MON_DATA_HELD_ITEM, &sPickupTable1[lvl + j]);\n', '                    SetMonData(mon, MON_DATA_HELD_ITEM, &sPickupTable1[lvl + j]);\n                    RemixAvisoPegar(mon, i);\n'),
    ('                    SetMonData(mon, MON_DATA_HELD_ITEM, &sPickupTable2[lvl + (99 - rnd)]);\n', '                    SetMonData(mon, MON_DATA_HELD_ITEM, &sPickupTable2[lvl + (99 - rnd)]);\n                    RemixAvisoPegar(mon, i);\n'),
    ('                SetMonData(mon, MON_DATA_HELD_ITEM, &j);\n', '                SetMonData(mon, MON_DATA_HELD_ITEM, &j);\n                RemixAvisoPegar(mon, i);\n'),
])

# O aviso aparece de volta ao mapa
aplicar('src/field_system.c', '#include "field_system.h"\n', 'extern void RemixPegarPasso(FieldSystem *fs);\n', [
    ('        SS3DS_LvStep(fieldSystem); /* SS3DS 0207 */\n', '        SS3DS_LvStep(fieldSystem); /* SS3DS 0207 */\n        RemixPegarPasso(fieldSystem);\n'),
])

# Limite de nivel tambem para o Doce Raro
aplicar('src/use_item_on_mon.c', '#include "global.h"\n', 'extern int RemixNivelMaximo(void);\n', [
    ('ITEMATTR_LEVEL_UP) && GetMonData(mon, MON_DATA_LEVEL, NULL) < MAX_LEVEL) {', 'ITEMATTR_LEVEL_UP) && GetMonData(mon, MON_DATA_LEVEL, NULL) < RemixNivelMaximo()) {'),
    ('        if (sp5C < MAX_LEVEL) {\n', '        if (sp5C < RemixNivelMaximo()) {\n'),
])

aplicar('src/field/field_control.c', '#include "player_data.h" /* SS3DS 0081 */\n', CFG, [
    ('static BOOL FieldSystem_UpdatePoison(FieldSystem *fieldSystem) {\n', 'static BOOL FieldSystem_UpdatePoison(FieldSystem *fieldSystem) {\n    if (P3DS_CfgInt("no_field_poison", 0)) {\n        return FALSE;\n    }\n'),
])

# So o sorteio das ligacoes de conversa; as da historia sao tratadas antes.
aplicar('src/field/overlay_2_gear_phone.c', '#include "unk_02092BE8.h"\n', '', [
    ('    u32 rand = MTRandom() % 100;\n\n    if (rand >', '    if (P3DS_CfgInt("no_idle_calls", 0)) {\n        FreePhoneBook(phoneBook);\n        gearPhone->unk_var8 = 0;\n        return FALSE;\n    }\n    u32 rand = MTRandom() % 100;\n\n    if (rand >'),
])

# Poder Oculto: no resumo, o port guarda o do Pokemon na tela (P3DS_RemixPO); na batalha, vem dos IVs de quem escolhe o golpe
aplicar('src/move.c', '#include "global.h"\n', 'extern int P3DS_RemixPO(void);\n', [
    ('    MoveTbl movedata;\n    LoadMoveEntry(moveId, &movedata);\n    return GetMoveTblAttr(',
     '    MoveTbl movedata;\n    if (moveId == 237 && (attrno == MOVEATTR_TYPE || attrno == MOVEATTR_POWER)) {\n        int po = P3DS_RemixPO();\n'
     '        if (po) return attrno == MOVEATTR_TYPE ? po & 0xFF : po >> 8;\n    }\n    LoadMoveEntry(moveId, &movedata);\n    return GetMoveTblAttr('),
])

aplicar('src/battle/battle_input.c', '#include "unk_0208805C.h"\n', """extern int RemixPoderOculto(int ps, int atq, int def, int vel, int atqe, int defe);
extern int P3DS_CfgInt(const char *key, int def);
// Tipo ou poder do golpe; o do Poder Oculto vem dos IVs de quem esta no menu.
static int RemixGolpe(BattleInput *battleInput, int battlerType, u16 golpe, MoveAttr attr) {
    if (golpe == MOVE_HIDDEN_POWER && P3DS_CfgInt("hp_type", 0)) {
        int b = battlerType >= BATTLER_TYPE_PLAYER_SIDE_SLOT_1 ? battlerType - BATTLER_TYPE_PLAYER_SIDE_SLOT_1 : battlerType;
        BattleMon *m = &BattleSystem_GetBattleContext(battleInput->battleSystem)->battleMons[b];
        int po = RemixPoderOculto(m->hpIV, m->atkIV, m->defIV, m->speedIV, m->spAtkIV, m->spDefIV);
        return attr == MOVEATTR_TYPE ? po & 0xFF : po >> 8;
    }
    return GetMoveAttr(golpe, attr);
}
""", [
    ('(int)GetMoveAttr(mv, MOVEATTR_TYPE)', 'RemixGolpe(battleInput, battleInput->battlerType, mv, MOVEATTR_TYPE)'),
    ('(int)GetMoveAttr(mv, MOVEATTR_POWER)', 'RemixGolpe(battleInput, battleInput->battlerType, mv, MOVEATTR_POWER)'),
    ('GetMoveAttr(fightMenu->moveNo[i], MOVEATTR_TYPE)', 'RemixGolpe(battleInput, battleInput->battlerType, fightMenu->moveNo[i], MOVEATTR_TYPE)'),
    ('GetMoveAttr(menu->moveNo[i], MOVEATTR_TYPE)', 'RemixGolpe(battleInput, battleInput->battlerType, menu->moveNo[i], MOVEATTR_TYPE)'),
    ('GetMoveAttr(moveMemory->moveNo[i], MOVEATTR_TYPE)', 'RemixGolpe(battleInput, battlerId, moveMemory->moveNo[i], MOVEATTR_TYPE)'),
    ('        if ((moveMemory->moveNo[i] != moveDisplayObj->move.moveNo[i]) && (moveMemory->moveNo[i] != 0)) {\n            moveType',
     '        if ((moveMemory->moveNo[i] != moveDisplayObj->move.moveNo[i] || moveMemory->moveNo[i] == MOVE_HIDDEN_POWER) && (moveMemory->moveNo[i] != 0)) {\n            moveType'),
])

aplicar('src/battle/battle_controller_player.c', '#include "unk_02035900.h"\n', 'extern int RemixGolpeMon(Pokemon *mon, u16 golpe, int attr);\n', [
    ('(int)GetMoveAttr(dmv, MOVEATTR_TYPE)', 'RemixGolpeMon(dmy, dmv, MOVEATTR_TYPE)'),
    ('(int)GetMoveAttr(dmv, MOVEATTR_POWER)', 'RemixGolpeMon(dmy, dmv, MOVEATTR_POWER)'),
])

# Arvore preparada na beta 0.0.2: o aviso de Pegar recebia outra coisa no lugar da posicao do Pokemon na equipe.
p = 'src/battle/battle_command.c'
s = open(p).read()
n = s.replace('RemixAvisoPegar(Pokemon *mon, enum HeapID heapID);', 'RemixAvisoPegar(Pokemon *mon, int lugar);').replace('RemixAvisoPegar(mon, HEAP_ID_BATTLE);', 'RemixAvisoPegar(mon, i);')
if n != s:
    open(p, 'w').write(n)
    print('9561: aviso de Pegar atualizado')
if n.count('RemixAvisoPegar(mon, i);') != 3:
    sys.exit('9561: aviso de Pegar: esperava 3 chamadas')
