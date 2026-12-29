# HGSS Remix 9567: Cartao de Treinador na tela de cima do menu inicial.
step remix-9567 bash -c "cd '$C' && python3 '$ROOT/scripts/ss3ds_hooks.d/9567_remix_cartao.py' && bash rebuild_game_object.sh src/application/main_menu/main_menu.c application__main_menu__main_menu.o 74 && cd nitromain-perf && python3 build_main_menu.py"
