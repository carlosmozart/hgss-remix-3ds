# HGSS Remix 9589: paises e regioes em ordem alfabetica portuguesa; nomes das caixas de batalha inteiros.
step remix-9589 bash -c "cd '$C' && python3 '$ROOT/scripts/ss3ds_hooks.d/9589_remix_paises.py' && bash rebuild_game_object.sh src/location_gmm_dat.c location_gmm_dat.o none && bash rebuild_game_object.sh src/bg_window.c bg_window.o none"
