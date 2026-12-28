#!/usr/bin/env python3
"""Remix 9540: ao montar a tabela de arquivos da ROM, deixa a plataforma trocar o a/0/2/7 (textos) e o a/0/6/8 (graficos
da Pokedex) e as imagens com palavras pelos arquivos em portugues do cartao (plataforma/remix_textos.h). O port copia romfs.c de novo em todo build; a troca e refeita aqui."""
import sys

caminho = sys.argv[1]
s = open(caminho).read()
if 'P3DS_RemixArquivo' not in s:
    for velho, novo in [
        ('void FS_Init(u32 channel){\n', 'static BOOL Resolve(const char*path,BOOL directory,u32*result);\nvoid FS_Init(u32 channel){\n'),
        ('currentDir=0xf000;ready=TRUE;\n',
         'currentDir=0xf000;ready=TRUE;\n'
         ' {extern u32 P3DS_RemixArquivo(int,unsigned char*,u32),P3DS_RemixImagens(unsigned char*,u32,u32);u32 id;if(Resolve("a/0/2/7",FALSE,&id))romSize=P3DS_RemixArquivo(0,fat+id*8,romSize);if(Resolve("a/0/6/8",FALSE,&id))romSize=P3DS_RemixArquivo(1,fat+id*8,romSize);romSize=P3DS_RemixImagens(fat,fatSize/8,romSize);} /* REMIX 9540 */\n'),
    ]:
        if s.count(velho) != 1:
            sys.exit(f'9540: {caminho}: esperava 1, achei {s.count(velho)}: {velho!r}')
        s = s.replace(velho, novo)
    open(caminho, 'w').write(s)
    print('9540: alterado', caminho)
