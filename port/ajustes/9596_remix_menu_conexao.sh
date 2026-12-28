# HGSS Remix 9596: "Online Settings" do menu inicial em portugues.
step remix-9596 bash -c "cd '$C' && python3 '$ROOT/scripts/ss3ds_hooks.d/9596_remix_menu_conexao.py' && bash rebuild_game_object.sh src/application/main_menu/main_menu.c application__main_menu__main_menu.o 74 && cd nitromain-perf && python3 build_main_menu.py"
