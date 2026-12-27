#!/usr/bin/env python3
"""HGSS Remix 9530: liberar memoria sem varrer tabelas vazias (docs/BUGS.md, lentidao do port).

A cada bloco devolvido a um heap, a libntrsystem procura nas tabelas de NANR, NCER e NCGR (2.048, 2.048 e 4.096
posicoes) um recurso que morasse nele. Quase todas as posicoes estao vazias, e telas que liberam muitos blocos,
como a saida do campo para uma batalha, gastavam ali a maior parte de um quadro de 130 ms.

Aqui a procura vai so ate a ultima posicao em uso. A ordem, o que e liberado e o limite de um recurso por bloco
nao mudam (teste_liberar.py compara as duas versoes).

    python3 9530_remix_liberar_memoria.py PASTA_TEST_OUT ARQUIVO_LIBSDK

Pode rodar de novo com o mesmo resultado; falha se o codigo mudar de lugar."""
import subprocess
import sys
from pathlib import Path

MARCA = '/* HGSS Remix 9530 */'
TABELAS = (  # arquivo, tabela, tamanho
    ('NAN', 's_allocatedAnimBanksTbl', 'NAN_ALLOCATED_ANIM_BANKS_MAX'),
    ('NOB', 's_allocatedCellBanksTbl', 'NOB_ALLOCATED_CELL_BANKS_MAX'),
    ('NCG', 's_allocatedCharDataTbl', 'NCG_ALLOCATED_CHAR_DATA_MAX'),
)


def alterar(codigo, tabela, tamanho):
    if MARCA in codigo:
        return codigo

    def troca(velho, novo):
        nonlocal codigo
        if codigo.count(velho) != 1:
            sys.exit(f'9530_remix_liberar_memoria: {tabela}: esperava uma vez, achei {codigo.count(velho)}: {velho!r}')
        codigo = codigo.replace(velho, novo)

    declara = f'{tabela}[{tamanho}] = {{0}};\n'
    troca(declara, declara + f'static int sRemixFim = 0; {MARCA} /* 1 + ultima posicao em uso */\n')
    registra = f'            {tabela}[i].origAddr = pp'
    troca(registra, '            if (i >= sRemixFim) sRemixFim = i + 1;\n' + registra)
    troca('    u64 start64 = (u64)start;\n    u64 end64 = (u64)end;\n'
          f'    for(int i=0; i < {tamanho}; i++)\n',
          '    const u32 depois = (u32)start + 1, tam = (u32)end - depois;\n'
          '    if ((u32)end <= depois) return;\n'
          '    for(int i=0; i < sRemixFim; i++)\n')
    troca(f'        if((u64){tabela}[i].origAddr > start64 && (u64){tabela}[i].origAddr < end64)\n',
          f'        if((u32){tabela}[i].origAddr - depois < tam)\n')
    limpa = f'            {tabela}[i].mallocAddr = NULL;\n'
    troca(limpa, limpa + f'            while (sRemixFim > 0 && {tabela}[sRemixFim - 1].origAddr == NULL) sRemixFim--;\n')
    return codigo


def main():
    t, lib = Path(sys.argv[1]).resolve(), sys.argv[2]
    pasta = t / 'native-probe/libntrsystem/libraries/g2d/src/load'
    # As mesmas opcoes de compilacao da biblioteca: o comeco do compile.py do port, ate a lista de arquivos.
    script = t / 'native-sdk-probe/compile.py'
    texto = script.read_text()
    if texto.count('\nentries=[]') != 1:
        sys.exit('9530_remix_liberar_memoria: compile.py mudou')
    amb = {'__file__': str(script)}
    exec(compile(texto.split('\nentries=[]')[0], str(script), 'exec'), amb)
    objetos = []
    for nome, tabela, tamanho in TABELAS:
        fonte = pasta / f'g2d_{nome}_load.c'
        antes = fonte.read_bytes().decode('utf-8')
        depois = alterar(antes, tabela, tamanho)
        if depois != antes:
            fonte.write_bytes(depois.encode('utf-8'))
            print('  alterado', fonte.name)
        obj = script.parent / 'objects' / f'libntrsystem__libraries__g2d__src__load__g2d_{nome}_load.c.o'
        subprocess.run(['psp-gcc', *amb['flags'], '-c', str(fonte), '-o', str(obj)], check=True)
        objetos.append(obj)
    membros = subprocess.check_output(['psp-ar', 't', lib], text=True).split()
    for obj in objetos:
        if membros.count(obj.name) != 1:
            sys.exit(f'9530_remix_liberar_memoria: {obj.name} nao esta em {lib}')
    subprocess.run(['psp-ar', 'rs', lib, *map(str, objetos)], check=True)


if __name__ == '__main__':
    main()
