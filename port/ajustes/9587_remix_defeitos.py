#!/usr/bin/env python3
"""Remix 9587: defeitos do original no mapa, na musica, nas animacoes e no U-turn (opcao bug_fixes). Codigo em
9587_remix_defeitos.c; o que e ARM traduzido chama as mesmas funcoes por plataforma/aplicar.py.
Roda na decompilacao preparada ($C), depois do 9560. Pode rodar de novo."""
import shutil
import sys
from pathlib import Path


def aplicar(caminho, trocas):
    s = open(caminho).read()
    if 'REMIX 9587' in s:
        return
    for velho, novo in trocas:
        if s.count(velho) != 1:
            sys.exit(f'9587: {caminho}: esperava 1, achei {s.count(velho)}: {velho!r}')
        s = s.replace(velho, novo)
    if 'REMIX 9587' not in s:
        sys.exit(f'9587: {caminho}: sem a marca')
    open(caminho, 'w').write(s)
    print('9587: alterado', caminho)


shutil.copyfile(Path(__file__).with_suffix('.c'), 'src/remix_defeitos.c')

a = '    SetupBytecodeScript(ctx, ctx->mapScripts);\n    ScriptRunByIndex(ctx, r6);\n    sRemixNurse'
aplicar('src/script_manager.c', [(a, '    { extern void RemixRoteiro(FieldSystem *fs, u8 *base, u16 id); RemixRoteiro(fieldSystem, (u8 *)ctx->mapScripts, scriptId); } // REMIX 9587\n' + a)])
a = 'TERRAIN_ATTRIBUTES_SIZE, terrainAttributesBlock);\n'
aplicar('src/terrain_attributes.c', [(a, a + '        { extern void RemixTerreno(u16 *quadros); RemixTerreno(terrainAttributesBlock); } // REMIX 9587\n')])
# U-turn: o item de quem atacou e guardado antes da troca.
aplicar('src/battle/battle_controller_player.c', [
    ('static void ov12_0224CAA4(BattleSystem *battleSystem, BattleContext *ctx) {\n',
     'static u8 sRemixPivo[2]; // REMIX 9587: efeito e chance do item de quem atacou\n\n'
     'static void ov12_0224CAA4(BattleSystem *battleSystem, BattleContext *ctx) {\n'
     '    if (!(ctx->battleStatus2 & BATTLE_STATUS2_UTURN)) {\n'
     '        sRemixPivo[0] = GetBattlerHeldItemEffect(ctx, ctx->battlerIdAttacker);\n'
     '        sRemixPivo[1] = GetHeldItemModifier(ctx, ctx->battlerIdAttacker, 0);\n'
     '    }\n'),
    ('    int itemMod = GetHeldItemModifier(ctx, ctx->battlerIdAttacker, 0);\n\n    if (ctx->battlerIdTarget != BATTLER_NONE\n        && item == HOLD_EFFECT_FLINCH_CHANCE\n',
     '    int itemMod = GetHeldItemModifier(ctx, ctx->battlerIdAttacker, 0);\n\n'
     '    if ((ctx->battleStatus2 & BATTLE_STATUS2_UTURN) && P3DS_CfgInt("bug_fixes", 1)) {\n'
     '        item = sRemixPivo[0];\n        itemMod = sRemixPivo[1];\n    }\n'
     '    if (ctx->battlerIdTarget != BATTLER_NONE\n        && item == HOLD_EFFECT_FLINCH_CHANCE\n'),
])
