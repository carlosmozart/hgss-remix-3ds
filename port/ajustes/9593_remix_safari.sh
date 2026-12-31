# HGSS Remix 9593: os objetos do Safari fazem efeito completo na hora, opcao safari_now.
step remix-9593 bash -c "cd '$C' && python3 '$ROOT/scripts/ss3ds_hooks.d/9593_remix_safari.py' && bash rebuild_game_object.sh src/unk_02097268.c unk_02097268.o none"
