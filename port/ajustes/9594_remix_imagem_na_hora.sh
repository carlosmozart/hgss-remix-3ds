# HGSS Remix 9594: a imagem dos personagens chega antes do desenho (sem silhueta preta ao colher Bolotas).
step remix-9594 bash -c "cd '$C' && python3 '$ROOT/scripts/ss3ds_hooks.d/9594_remix_imagem_na_hora.py' && bash rebuild_game_object.sh src/unk_02025534.c unk_02025534.o none && bash rebuild_game_object.sh src/unk_0202068C.c unk_0202068C.o none"
