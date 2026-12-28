# HGSS Remix 9598: PS e estados em portugues nas caixas da batalha (carregado pelo ss3ds_game.sh do port; $C e a decompilacao preparada).
step remix-9598 bash -c "cd '$C' && python3 '$ROOT/scripts/ss3ds_hooks.d/9598_remix_barra_ps.py' && bash rebuild_game_object.sh src/battle/battle_hp_bar.c battle__battle_hp_bar.o 12"
