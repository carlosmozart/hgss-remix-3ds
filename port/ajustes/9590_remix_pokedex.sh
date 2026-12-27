# HGSS Remix 9590: busca da Pokedex em metros e quilos.
step remix-9590 bash -c "cd '$C' && python3 '$ROOT/scripts/ss3ds_hooks.d/9590_remix_pokedex.py' && bash rebuild_game_object.sh src/application/pokedex/ov18_021E5C40.c application__pokedex__ov18_021E5C40.o 18"
