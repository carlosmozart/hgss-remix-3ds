# HGSS Remix 9577: caderno de missoes, opcao quest_notes (docs/MUDANCAS.md). O 9585, que roda depois, compila a parte dele.
step remix-9577 bash -c "cd '$C' && python3 '$ROOT/scripts/ss3ds_hooks.d/9577_remix_caderno.py' && for f in 'src/remix_caderno.c remix_caderno.o none' 'src/field/field_control.c field__field_control.o 1'; do bash rebuild_game_object.sh \$f || exit 1; done"
