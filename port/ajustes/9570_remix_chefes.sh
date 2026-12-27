# HGSS Remix 9570: equipes dos chefes (docs/CHEFES.md), opcao boss_teams.
step remix-9570 bash -c "cd '$C' && python3 '$ROOT/scripts/ss3ds_hooks.d/9570_remix_chefes.py' && bash rebuild_game_object.sh src/trainer_data.c trainer_data.o none"
