#!/usr/bin/env python3
"""Remix 9568: recusas da Ultima Bola (last_ball), as mesmas da Bolsa do jogo. O botao e o L deixam de oferecer a Bola quando
o selvagem esta fora de alcance (Voar, Cavar, Mergulho...) ou atras de um Substituto; a Bola Mestra nunca vira a ultima usada.
Roda na decompilacao preparada ($C), depois do 9563. Pode rodar de novo."""
import sys

p = 'src/battle/battle_controller_player.c'
s = open(p).read()
if 'REMIX 9568' in s:
    sys.exit(0)
for velho, novo in [
    ('    if (!sRemixUltimaBola || !Bag_HasItem(bag, sRemixUltimaBola, 1, HEAP_ID_BATTLE)) {\n',
     '''    { // REMIX 9568: fora de alcance ou com Substituto. Aqui so ha um selvagem (as duplas ja sairam acima)
        BattleMon *alvo = &BattleSystem_GetBattleContext(battleSystem)->battleMons[BATTLER_ENEMY];
        if ((alvo->moveEffectFlags & MOVE_EFFECT_FLAG_SEMI_INVULNERABLE) || (alvo->status2 & STATUS2_SUBSTITUTE)) {
            return 0;
        }
    }
    if (!sRemixUltimaBola || !Bag_HasItem(bag, sRemixUltimaBola, 1, HEAP_ID_BATTLE)) {
'''),
    ('                sRemixUltimaBola = item->id;\n',
     '                if (item->id != ITEM_MASTER_BALL) sRemixUltimaBola = item->id; // REMIX 9568\n'),
]:
    if s.count(velho) != 1:
        sys.exit(f'9568: {p}: esperava 1, achei {s.count(velho)}: {velho!r}')
    s = s.replace(velho, novo)
open(p, 'w').write(s)
print('9568: alterado', p)
