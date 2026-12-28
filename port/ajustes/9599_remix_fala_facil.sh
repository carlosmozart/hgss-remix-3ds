# HGSS Remix 9599: listas da Fala Facil em ordem alfabetica portuguesa.
step remix-9599 bash -c "cd '$C' && python3 '$ROOT/scripts/ss3ds_hooks.d/9599_remix_fala_facil.py' && bash rebuild_game_object.sh src/easy_chat.c easy_chat.o none && bash rebuild_game_object.sh src/unk_02091880.c unk_02091880.o none"
