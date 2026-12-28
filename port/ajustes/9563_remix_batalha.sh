# HGSS Remix 9563: batalha: pagina CAMPO do painel Y e Ultima Bola no L (docs/MUDANCAS.md).
step remix-9563 bash -c "cd '$C' && python3 '$ROOT/scripts/ss3ds_hooks.d/9563_remix_batalha.py' && for f in 'src/battle/battle_controller_player.c battle__battle_controller_player.o 12' 'src/battle/battle_input.c battle__battle_input.o 12'; do bash rebuild_game_object.sh \$f || exit 1; done"
