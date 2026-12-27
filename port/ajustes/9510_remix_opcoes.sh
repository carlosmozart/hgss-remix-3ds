# HGSS Remix 9510: mudancas embutidas viram opcoes, desligadas no inicio.
step remix-9510 bash -c "cd '$C' && python3 '$ROOT/scripts/ss3ds_hooks.d/9510_remix_opcoes.py' && bash rebuild_game_object.sh src/item.c item.o none && bash rebuild_game_object.sh src/pokemon.c pokemon.o none"
