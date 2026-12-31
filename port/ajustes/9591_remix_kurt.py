#!/usr/bin/env python3
"""Remix 9591: o Kurt entrega as Bolas assim que recebe as Bolotas (opcao kurt_now, desligada).
O roteiro da casa dele (scr_seq 874, falas 571) continua o do jogo. Com a opcao ligada, depois que o jogador entrega as Bolotas
ele segue para o trecho da entrega, em vez de marcar o dia de espera. Quem ja estava esperando recebe na conversa seguinte.
A copia do roteiro na memoria e que muda; o jogo le de novo a cada conversa, entao desligar vale na hora.
O pedido do numero da neta, que vem depois do primeiro pedido, passa para a conversa seguinte.
Depende do 9587 (mesmo ponto de script_manager.c). Roda na decompilacao preparada ($C). Pode rodar de novo."""
import sys
from pathlib import Path

p = Path('src/script_manager.c')
s = p.read_text()
if 'REMIX 9591' not in s:
    for velho, novo in (
        ('void SetUpScriptContextForMap(FieldSystem *fieldSystem, ScriptContext *ctx, u16 scriptId, u32 unused_r3) {\n', '''// REMIX 9591: posicoes no roteiro da casa do Kurt, conferidas byte a byte antes de mudar.
#include "constants/maps.h"
extern int P3DS_CfgInt(const char *key, int def);
static void RemixKurt(FieldSystem *fieldSystem, u8 *base, u16 scriptId) {
    // 0x189: SetFlag FLAG_DAILY_KURT_MAKING_BALLS; NPCMsg 5 ("volte amanha")
    static const u8 espera[] = { 0x1E, 0x00, 0xA2, 0x0A, 0x2D, 0x00, 0x05 };
    // 0x1A5: CheckFlag FLAG_DAILY_KURT_MAKING_BALLS; GoToIf igual, 0x204 ("estou trabalhando")
    static const u8 ocupado[] = { 0x20, 0x00, 0xA2, 0x0A, 0x1C, 0x00, 0x01, 0x54, 0x00, 0x00, 0x00 };
    int i;
    if (scriptId >= 100 || base == NULL || fieldSystem->location->mapId != MAP_AZALEA_KURT_HOUSE || !P3DS_CfgInt("kurt_now", 0)) {
        return; // de 100 em diante sao roteiros comuns, de outro arquivo
    }
    for (i = 0; i < (int)sizeof(espera); i++) {
        if (base[0x189 + i] != espera[i]) {
            return;
        }
    }
    for (i = 0; i < (int)sizeof(ocupado); i++) {
        if (base[0x1A5 + i] != ocupado[i]) {
            return;
        }
    }
    base[0x189] = 0x16; // GoTo 0x1A5
    base[0x18A] = 0;
    base[0x18B] = 0x1A5 - 0x18F;
    base[0x18C] = base[0x18D] = base[0x18E] = 0;
    base[0x1A5 + 7] = 0; // o desvio passa a cair na linha seguinte
}

void SetUpScriptContextForMap(FieldSystem *fieldSystem, ScriptContext *ctx, u16 scriptId, u32 unused_r3) {
'''),
        ('RemixRoteiro(fieldSystem, (u8 *)ctx->mapScripts, scriptId); } // REMIX 9587\n', 'RemixRoteiro(fieldSystem, (u8 *)ctx->mapScripts, scriptId); } // REMIX 9587\n    RemixKurt(fieldSystem, (u8 *)ctx->mapScripts, scriptId);\n')):
        if s.count(velho) != 1:
            sys.exit(f'9591: esperava uma vez, achei {s.count(velho)}: {velho[:80]!r}')
        s = s.replace(velho, novo)
    p.write_text(s)
    print('9591: Bolas do Kurt na hora')
