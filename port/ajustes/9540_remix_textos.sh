# HGSS Remix 9540: textos em portugues lidos do cartao (carregado pelo ss3ds_game.sh do port).
step remix-9540 bash -c "python3 '$ROOT/scripts/ss3ds_hooks.d/9540_remix_textos.py' '$P/romfs.c' && make -C '$P' romfs.o"
