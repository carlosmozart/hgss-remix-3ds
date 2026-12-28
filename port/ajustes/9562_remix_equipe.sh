# HGSS Remix 9562: tela da equipe: relembrar, apelido, trocar itens, curar e usar varios (docs/MUDANCAS.md).
step remix-9562 bash -c "cd '$C' && python3 '$ROOT/scripts/ss3ds_hooks.d/9562_remix_equipe.py' && for f in remix_equipe party_menu_list_items party_menu party_menu_items start_menu move_relearner; do bash rebuild_game_object.sh src/\$f.c \$f.o none || exit 1; done"
