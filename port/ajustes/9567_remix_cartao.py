#!/usr/bin/env python3
"""Remix 9567: Cartao de Treinador na tela de cima do menu inicial (Continuar). O codigo fica em 9567_remix_cartao.inc.
Roda na decompilacao preparada ($C). Pode rodar de novo."""
import shutil
import sys
from pathlib import Path

shutil.copyfile(Path(__file__).with_suffix('.inc'), 'src/application/main_menu/remix_cartao.inc')
p = Path('src/application/main_menu/main_menu.c')
s = p.read_text(encoding='utf-8')
if 'REMIX 9567' not in s:
    for velho, novo in [
        ('static void MainMenu_FreeGraphics(OverlayManager *manager) {\n    MainMenuAppData *data = OverlayManager_GetData(manager);\n',
         '#include "remix_cartao.inc" // REMIX 9567\n'
         'static void MainMenu_FreeGraphics(OverlayManager *manager) {\n    MainMenuAppData *data = OverlayManager_GetData(manager);\n    RemixCartao_Apagar(data);\n'),
        # Modo 5: as camadas 2 e 3 da tela de cima com 256 cores, como no Cartao do jogo.
        ('        .subMode = GX_BGMODE_0,\n', '        .subMode = GX_BGMODE_5,\n'),
        ('        MainMenu_SetupWifiTiles(data);\n', '        MainMenu_SetupWifiTiles(data);\n        RemixCartao_Criar(data);\n'),
        ('    HandleScreenScroll(data);\n    ov74_022358BC();\n', '    HandleScreenScroll(data);\n    RemixCartao_Quadro(data);\n    ov74_022358BC();\n'),
    ]:
        if s.count(velho) != 1:
            sys.exit(f'9567: esperava 1, achei {s.count(velho)}: {velho[:80]!r}')
        s = s.replace(velho, novo)
    p.write_text(s, encoding='utf-8')
    print('9567: alterado', p)
