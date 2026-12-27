# HGSS Remix 9520: lojas sempre abertas, parceiro sem itens e selvagens que nao perseguem.
export SS3DS_FIELDMAP_NATIVE="$P/fieldmap_native.c"
step remix-9520 bash -c "cd '$C' && python3 '$ROOT/scripts/ss3ds_hooks.d/9520_remix_cidades.py' && bash rebuild_game_object.sh src/field/encounter_check.c field__encounter_check.o 2 && make -C '$P' fieldmap_native.o"
