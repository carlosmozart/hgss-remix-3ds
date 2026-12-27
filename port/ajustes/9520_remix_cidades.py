#!/usr/bin/env python3
"""Remix 9520: partes recusadas dos ganchos 0110/0217 do port.
 - lojas nunca fecham; town_life: 1 parceiro e festivais, 2 parceiro, 3 festivais;
 - o parceiro reage, mas nao acha itens;
 - os selvagens visiveis nao correm atras do jogador para batalhar.
O 0110 reescreve o proprio bloco em todo build, entao as trocas sao refeitas aqui."""
import os
import sys

MASCARA = 'static const unsigned char kMask[5] = { 0, 7, 1, 2, 4 };'
NOVA = 'static const unsigned char kMask[5] = { 0, 6, 2, 4, 0 }; // REMIX 9520'
PRESENTE = 'const char *SS3DS_PartnerGift(FieldSystem *fieldSystem, int species, u32 rnd) {\n'


def aplicar(caminho, trocas):
    s = open(caminho).read()
    for velho, novo, vezes in trocas:
        if novo in s:
            continue
        if s.count(velho) != vezes:
            sys.exit(f'9520: {caminho}: esperava {vezes}, achei {s.count(velho)}: {velho[:80]!r}')
        s = s.replace(velho, novo)
    open(caminho, 'w').write(s)
    print('9520: alterado', caminho)


aplicar('src/field/encounter_check.c', [
    (MASCARA, NOVA, 1),
    (PRESENTE, PRESENTE + '    return NULL; // REMIX 9520: sem itens\n', 1),
])
campo = os.environ['SS3DS_FIELDMAP_NATIVE']
trocas = [('m->mood = 3;', 'm->mood = 0; /* REMIX 9520 */', 3)]
if 'kMask[5]' in open(campo).read():
    trocas.append((MASCARA, NOVA, 1))
aplicar(campo, trocas)
