# HGSS Remix 9592: acentos nos nomes de lugares e itens do painel de baixo.
step remix-9592 bash -c "cd '$C' && python3 '$ROOT/scripts/ss3ds_hooks.d/9592_remix_nomes_acentos.py' && bash rebuild_game_object.sh src/field/field_control.c field__field_control.o 1"
