#!/usr/bin/env python3
"""Baixa da decompilação só o que as ferramentas consultam: o inglês, a fonte e as tabelas.

    python tools/baixar_base.py

Os arquivos ficam em charmap.txt, files/, include/ e src/, que o Git ignora aqui. Eles vêm do
projeto ctrl-cheeb-del/pokeheartgold, sempre no mesmo commit. Precisa do Git.
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
URL = 'https://github.com/ctrl-cheeb-del/pokeheartgold.git'
COMMIT = '6d2947303134256e90144b6aaedc5c3cf6a593d2'
PARTES = ['charmap.txt', 'files/msgdata/msg', 'files/graphic/font', 'files/poketool/trainer', 'files/poketool/personal',
          'files/poketool/waza', 'files/data/kowaza.narc', 'files/fielddata/encountdata', 'files/fielddata/wazaoshie',
          'files/fielddata/eventdata/zone_event', 'files/fielddata/script/scr_seq', 'files/application/zukanlist/zkn_data',
          'include/constants', 'src/data/map_headers.h', 'src/item.c']


def main() -> None:
    sys.stdout.reconfigure(encoding='utf-8')
    if (RAIZ / 'src/main.c').exists():
        raise SystemExit('esta pasta já é a decompilação inteira; não há o que baixar')
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as pasta:
        def git(*args: str) -> None:
            subprocess.run(['git', '-C', pasta, '-c', 'core.autocrlf=false', *args], check=True)
        git('init', '-q')
        git('remote', 'add', 'origin', URL)
        git('sparse-checkout', 'set', '--no-cone', *('/' + p for p in PARTES))
        git('fetch', '-q', '--depth', '1', '--filter=blob:none', 'origin', COMMIT)
        git('checkout', '-q', '--detach', 'FETCH_HEAD')
        for parte in PARTES:
            de, para = Path(pasta) / parte, RAIZ / parte
            para.parent.mkdir(parents=True, exist_ok=True)
            if de.is_dir():
                shutil.copytree(de, para, dirs_exist_ok=True)
            else:
                shutil.copy2(de, para)
    print('pronto: o inglês de referência está em files/msgdata/msg')


if __name__ == '__main__':
    main()
