# HGSS Remix 9591: o Kurt entrega as Bolas na hora, opcao kurt_now.
step remix-9591 bash -c "cd '$C' && python3 '$ROOT/scripts/ss3ds_hooks.d/9591_remix_kurt.py' && bash rebuild_game_object.sh src/script_manager.c script_manager.o none"
