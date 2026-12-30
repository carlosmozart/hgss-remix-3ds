#!/usr/bin/env python3
"""Remix 9588: valores que o jogo original usa sem ter guardado nada neles (docs/BUGS.md).
Sempre corrigidos, porque o resultado certo e um so:
 - ligacao do amigo de infancia (Ethan ou Lyra): citava lugares ainda nao alcancados (phone_scripts_childhood_friend.c);
 - sorteio de acessorio: podia escolher um que nao cabe mais no Estojo de Moda (scrcmd_c.c);
 - menu da equipe: toque num lugar vazio, ou em Sair quando nao se pode sair, e o mesmo ao trocar de lugar (party_menu.c).
Roda na decompilacao preparada ($C), depois do 9562. Pode rodar de novo."""
import sys

MARCA = ' // REMIX 9588'


def aplicar(caminho, trocas):
    s = open(caminho).read()
    if MARCA in s:
        return
    for velho, novo in trocas:
        if s.count(velho) != 1:
            sys.exit(f'9588: {caminho}: esperava 1, achei {s.count(velho)}: {velho!r}')
        s = s.replace(velho, novo)
    open(caminho, 'w').write(s)
    print('9588: alterado', caminho)


aplicar('src/application/pokegear/phone/scripts/phone_scripts_childhood_friend.c', [
    ('    u8 sp0[4];\n\n    count = 0;\n', '    u8 sp0[4] = { 0 };' + MARCA + '\n\n    count = 0;\n'),
])
aplicar('src/scrcmd_c.c', [
    ('    int i, k, n = 0;\n    u16 sp4[16];\n', '    int i, k, n = 0;\n    u16 sp4[16] = { 0 };' + MARCA + '\n'),
])
# 5 = nada aconteceu; e o que as duas funcoes devolvem quando nao ha toque nem botao.
aplicar('src/party_menu.c', [
    ('    PartyMenuContextButtonAnimData *buttonAnimData = &partyMenu->contextMenuButtonAnim;\n    u8 result;\n',
     '    PartyMenuContextButtonAnimData *buttonAnimData = &partyMenu->contextMenuButtonAnim;\n    u8 result = 5;' + MARCA + '\n'),
    ('static u8 sub_0207B600(PartyMenu *partyMenu) {\n    u8 result;\n',
     'static u8 sub_0207B600(PartyMenu *partyMenu) {\n    u8 result = 5;' + MARCA + '\n'),
])
