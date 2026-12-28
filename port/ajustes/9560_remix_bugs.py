#!/usr/bin/env python3
"""Remix 9560: erros do jogo original (docs/BUGS.md).
Sempre corrigidos, porque so gravam ou leem o valor certo:
 - numero da loteria inteiro (sys_vars.c); tempo de jogo depois de 998:59:59 (igt.c);
 - Root Fossil nao e adubo (berry_pots_app.c); proibicao do Soul Dew (save_link_ruleset.c);
 - tela de salvar sem a linha da Pokedex antes de ter uma (overlay_01_021F3F50.c); Weather Ball sem tipo definido.
Com a opcao bug_fixes (ligada; 0 = como no original):
 - Heavy Ball, clima acido, icone de condicao e PP da Pressure (battle_command.c, battle_controller_player.c);
 - Fire Fang contra Wonder Guard (overlay_12_0224E4FC.c) e Rage (battle_controller_player.c);
 - ligacoes aleatorias do Pokegear (overlay_2_gear_phone.c);
 - duas contas da IA, no codigo ARM traduzido (plataforma/aplicar.py), que chama RemixAiScore e RemixAiPartnerType2.
Roda na decompilacao preparada ($C). Pode rodar de novo."""
import sys

DECL = 'extern int P3DS_CfgInt(const char *key, int def); // REMIX 9560\n'
LIGADO = 'P3DS_CfgInt("bug_fixes", 1)'


def aplicar(caminho, include, trocas, extra=''):
    s = open(caminho).read()
    if 'REMIX 9560' in s: # arquivo ja alterado: faz so as trocas acrescentadas depois
        for velho, novo, vezes in trocas:
            if novo not in s and s.count(velho) == vezes:
                s = s.replace(velho, novo)
                open(caminho, 'w').write(s)
                print('9560: troca nova em', caminho)
        return
    for velho, novo, vezes in trocas:
        if s.count(velho) != vezes:
            sys.exit(f'9560: {caminho}: esperava {vezes}, achei {s.count(velho)}: {velho[:80]!r}')
        s = s.replace(velho, novo)
    if s.count(include) != 1:
        sys.exit(f'9560: {caminho}: include nao encontrado')
    open(caminho, 'w').write(s.replace(include, include + DECL + extra))
    print('9560: alterado', caminho)


# --- sempre corrigidos (os dois primeiros ja vem prontos na decompilacao, desligados)
aplicar('src/sys_vars.c', '#include "math_util.h"\n', [], '#define BUGFIX_LOTO_NUMBER_HI\n')
aplicar('src/igt.c', '#include "global.h"\n', [], '#define BUGFIX_IGT_MAX\n')
aplicar('src/save_link_ruleset.c', '#include "global.h"\n', [], '#define BUGFIX_SOUL_DEW_BAN\n')
aplicar('src/berry_pots_app.c', '#include "yes_no_prompt.h"\n', [
    ('itemId > ITEM_ROOT_FOSSIL) {', 'itemId >= ITEM_ROOT_FOSSIL) {', 1),
])
# O valor comparado e o numero da mensagem (7, "Pokedex"), nao a posicao da linha (3).
aplicar('src/field/overlay_01_021F3F50.c', '#include "text.h"\n', [
    ('if (valueId != 3 || ', 'if (valueId != 7 || ', 1),
    # Defeito do port: lia a posicao anterior ao inicio da tabela e mostrava "TEMPO:" no lugar do nome do jogador.
    ('labelPtr[-1]', '(i == 1 ? 0xD : labelPtr[-1])', 1),
])

# --- com a opcao
aplicar('src/field/overlay_2_gear_phone.c', '#include "unk_02092BE8.h"\n', [
    ('if (rand > gearPhone->unk_var12) {', 'if (rand > gearPhone->unk_var12 || (rand == gearPhone->unk_var12 && ' + LIGADO + ')) {', 1),
])

aplicar('src/battle/overlay_12_0224E4FC.c', '#include "unk_0208805C.h"\n', [
    ('    case MOVE_EFFECT_FLINCH_BURN_HIT:\n        return ctx->battleStatus & BATTLE_STATUS_CHARGE_MOVE_HIT;\n',
     '        return ctx->battleStatus & BATTLE_STATUS_CHARGE_MOVE_HIT;\n'
     '    case MOVE_EFFECT_FLINCH_BURN_HIT: // Fire Fang entrou aqui no lugar da Shadow Force, e nao carrega\n'
     '        return ' + LIGADO + ' ? TRUE : ctx->battleStatus & BATTLE_STATUS_CHARGE_MOVE_HIT;\n', 1),
    ('static int GetDynamicMoveType(BattleSystem *battleSystem, BattleContext *ctx, int battlerId, int moveNo) {\n    int type;\n',
     'static int GetDynamicMoveType(BattleSystem *battleSystem, BattleContext *ctx, int battlerId, int moveNo) {\n    int type = TYPE_NORMAL;\n', 1),
], '''// Chamadas pelo codigo ARM traduzido da IA.
int RemixAiScore(int score) { // a nota passava de 255 e voltava a zero
    return P3DS_CfgInt("bug_fixes", 1) ? score : (u8)score;
}
int RemixAiPartnerType2(BattleContext *ctx, int battlerId) { // lia o tipo 1 outra vez
    return GetBattlerVar(ctx, battlerId, P3DS_CfgInt("bug_fixes", 1) ? BMON_DATA_TYPE_2 : BMON_DATA_TYPE_1, NULL);
}
''')

# A Pressure tira o segundo PP so da copia da batalha; sem gravar na equipe, a troca o devolve.
aplicar('src/battle/battle_controller_player.c', '#include "unk_02035900.h"\n', [
    ('                    ctx->battleMons[battlerId].status2 &= STATUS2_RAGE;\n',
     '                    if (' + LIGADO + ') {\n'
     '                        ctx->battleMons[battlerId].status2 &= ~STATUS2_RAGE;\n'
     '                    } else { // apagava todas as outras condicoes, ate Transform\n'
     '                        ctx->battleMons[battlerId].status2 &= STATUS2_RAGE;\n'
     '                    }\n', 1),
    ('        CheckIgnorePressure(ctx, ctx->battlerIdTarget, ctx->battlerIdAttacker);\n',
     '        CheckIgnorePressure(ctx, ctx->battlerIdTarget, ctx->battlerIdAttacker);\n'
     '        if (' + LIGADO + ') {\n            CopyBattleMonToPartyMon(battleSystem, ctx, ctx->battlerIdTarget);\n        }\n', 1),
    ('            CheckIgnorePressure(ctx, battlerId, ctx->battlerIdAttacker);\n',
     '            CheckIgnorePressure(ctx, battlerId, ctx->battlerIdAttacker);\n'
     '            if (' + LIGADO + ') {\n                CopyBattleMonToPartyMon(battleSystem, ctx, battlerId);\n            }\n', 1),
])

aplicar('src/battle/battle_command.c', '#include "unk_0208805C.h"\n', [
    ('} else if (catchRate < 1024) {', '} else if ((' + LIGADO + ' ? weight : catchRate) < 1024) {', 1),
    ('        CheckIgnorePressure(ctx, ctx->battlerIdAttacker, ctx->battlerIdTarget);\n',
     '        CheckIgnorePressure(ctx, ctx->battlerIdAttacker, ctx->battlerIdTarget);\n'
     '        if (' + LIGADO + ') {\n            CopyBattleMonToPartyMon(battleSystem, ctx, ctx->battlerIdAttacker);\n        }\n', 3),
    # O roteiro do Pursuit subtrai o numero de quem caiu das condicoes do campo.
    ('    int *var = BattleScriptGetVarPointer(battleSystem, ctx, varId);\n    int *val = BattleScriptGetVarPointer(battleSystem, ctx, valId);\n\n    switch (opcode) {\n    case 7:\n        *var = *val;\n',
     '    int *var = BattleScriptGetVarPointer(battleSystem, ctx, varId);\n    int *val = BattleScriptGetVarPointer(battleSystem, ctx, valId);\n\n'
     '    if (opcode == OPCODE_SUB_TO_ZERO && varId == BSCRIPT_VAR_FIELD_CONDITION && ctx->scriptFileId == BATTLE_SUBSCRIPT_PURSUIT && ' + LIGADO + ') {\n'
     '        return FALSE;\n    }\n\n    switch (opcode) {\n    case 7:\n        *var = *val;\n', 1),
    ('    BattleController_EmitHealthbarStatus(battleSystem, BattleSystem_GetBattlerIDBySide(battleSystem, ctx, side), status);\n',
     '    int battlerId = BattleSystem_GetBattlerIDBySide(battleSystem, ctx, side);\n'
     '    if (status == 0 && RemixKeepStatusIcon(ctx, battlerId)) {\n        return FALSE;\n    }\n'
     '    BattleController_EmitHealthbarStatus(battleSystem, battlerId, status);\n', 1),
], '''// Curar so a confusao ou a paixao apagava o icone de outra condicao que continua valendo.
static BOOL RemixKeepStatusIcon(BattleContext *ctx, int battlerId) {
    if (!ctx->battleMons[battlerId].status || !P3DS_CfgInt("bug_fixes", 1)) {
        return FALSE;
    }
    switch (ctx->scriptFileId) {
    case BATTLE_SUBSCRIPT_ABILITY_FORBIDS_STATUS: // 5 confusao, 6 paixao
        return ctx->msgTemp == 5 || ctx->msgTemp == 6;
    case BATTLE_SUBSCRIPT_USE_STATUS_RECOVERY: // aqui a condicao curada ja foi apagada
        return TRUE;
    }
    return FALSE;
}
''')
