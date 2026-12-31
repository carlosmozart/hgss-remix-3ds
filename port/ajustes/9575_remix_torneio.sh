# HGSS Remix 9575: Torneio dos Lideres no Dojo de Saffron, opcao leader_cup (docs/MUDANCAS.md).
step remix-9575 bash -c "cd '$C' && python3 '$ROOT/scripts/ss3ds_hooks.d/9575_remix_torneio.py' && for f in 'src/remix_torneio.c remix_torneio.o none' 'src/field/field_control.c field__field_control.o 1' 'src/trainer_data.c trainer_data.o none'; do bash rebuild_game_object.sh \$f || exit 1; done"
