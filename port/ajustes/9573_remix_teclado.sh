# HGSS Remix 9573: acentos no teclado de nomes (docs/MUDANCAS.md).
step remix-9573 bash -c "cd '$C' && python3 '$ROOT/scripts/ss3ds_hooks.d/9573_remix_teclado.py' && bash rebuild_game_object.sh src/naming_screen.c naming_screen.o none"
