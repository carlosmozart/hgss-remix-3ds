#!/usr/bin/env python3
"""Remix 9566: aviso quando o Compart. Exp. novo da EXP a quem nao lutou, e itens dos selvagens nos detalhes da Pokedex
(docs/MUDANCAS.md). Pode rodar de novo."""
import sys


def aplicar(caminho, trocas):
    s = open(caminho).read()
    if 'REMIX 9566' in s:
        return
    for velho, novo in trocas:
        if s.count(velho) != 1:
            sys.exit(f'9566: {caminho}: esperava 1, achei {s.count(velho)}: {velho[:90]!r}')
        s = s.replace(velho, novo)
    open(caminho, 'w').write(s)
    print('9566: alterado', caminho)


aplicar('src/battle/battle_command.c', [
    ('static int sRemixModoExp;\n',
     'static int sRemixModoExp;\n'
     '// REMIX 9566\n'
     'extern void P3DS_Toast(const char *text);\n'
     'static BOOL sRemixAvisouEquipe;\n'),
    ('    if (slot == BattleSystem_GetPartySize(data->battleSystem, expBattler)) {\n        data->state = STATE_GET_EXP_DONE;\n',
     '    if (slot == BattleSystem_GetPartySize(data->battleSystem, expBattler)) {\n        data->state = STATE_GET_EXP_DONE;\n        sRemixAvisouEquipe = FALSE;\n'),
    ('        if (totalExp && modoExp && !(data->ctx->unk_A4[side] & MaskOfFlagNo(slot))) {\n',
     '        if (totalExp && modoExp && !(data->ctx->unk_A4[side] & MaskOfFlagNo(slot))) {\n'
     '            if (!sRemixAvisouEquipe) {\n'
     '                sRemixAvisouEquipe = TRUE;\n'
     '                P3DS_Toast("O resto da equipe ganhou EXP");\n'
     '            }\n'),
])

ABRE = '            pokedexApp->unk_185B = 1;\n            return ov18_021EDBB8(pokedexApp, 16, 8, POKEDEXAPP_MAINSEQ_%d);\n'
aplicar('src/application/pokedex/ov18_021E8BF4.c', [
    ('#include "unk_0208805C.h"\n', '#include "unk_0208805C.h"\n// REMIX 9566\nextern void RemixDexItens(u16 especie);\n'),
    *[(ABRE % n, '            RemixDexItens(ov18_021F8838(pokedexApp));\n' + ABRE % n) for n in (18, 64)],
])

# Estrela dos shiny (9565): com a barra de cima da equipe fechada, o icone fica logo abaixo da tela, e so a estrela aparecia
aplicar('src/party_menu_sprites.c', [
    ('        Sprite_SetPositionXY(partyMenu->monsDrawState[i].mainScreenIconSprite, 30, 456 - dy);\n',
     '        Sprite_SetPositionXY(partyMenu->monsDrawState[i].mainScreenIconSprite, 30, dy ? 456 - dy : 480); // REMIX 9566\n'),
])
