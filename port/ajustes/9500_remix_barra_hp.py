#!/usr/bin/env python3
"""HGSS Remix 9500: barra de HP em velocidade constante, com qualquer HP maximo (docs/BUGS.md).

No original, com 48 ou mais de HP maximo a barra muda 1 ponto de HP por atualizacao: 300 de dano levam uns 10 s.
Abaixo de 48 ela ja anda 1 pixel por vez. Aqui ela usa sempre esse segundo calculo, que e o proprio do jogo.

Nao usamos FAST_HP_BARS porque ele tambem mudaria a barra de EXP, que passa pela mesma funcao: a de HP tem 6 blocos
de largura e a de EXP, 12. O valor final do HP nao muda.

Roda na pasta da decompilacao preparada pelo port. Pode rodar de novo sem efeito; falha se o codigo mudar de lugar.
"""
import sys

ARQUIVO = 'src/battle/battle_hp_bar.c'
ANTES = '#define USE_SUBPIXELS_TEST (maxHp < pixelsWide)\n'
DEPOIS = '#define USE_SUBPIXELS_TEST (tilesWide == 6 || maxHp < pixelsWide) /* HGSS Remix 9500: barra de HP */\n'

with open(ARQUIVO, encoding='utf-8', newline='') as f:
    codigo = f.read()
if DEPOIS in codigo:
    sys.exit(0)
if codigo.count(ANTES) != 1:
    sys.exit('9500_remix_barra_hp: trecho esperado nao encontrado em ' + ARQUIVO)
with open(ARQUIVO, 'w', encoding='utf-8', newline='') as f:
    f.write(codigo.replace(ANTES, DEPOIS))
print('  alterado', ARQUIVO)
