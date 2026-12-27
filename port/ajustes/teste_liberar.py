#!/usr/bin/env python3
"""Compara a busca original e a do ajuste 9530 com o codigo real da libntrsystem (gcc -m32 ou enderecos baixos).

    python3 teste_liberar.py PASTA_DA_LIBNTRSYSTEM_ORIGINAL

Extrai a tabela, o registro e a liberacao de cada arquivo, compila as duas versoes juntas e faz milhoes de
registros e liberacoes sorteados: os recursos liberados tem de ser os mesmos, na mesma ordem."""
import importlib.util
import re
import subprocess
import sys
import tempfile
from pathlib import Path

aqui = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('r9530', aqui / '9530_remix_liberar_memoria.py')
r = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r)
pasta = Path(sys.argv[1]) / 'libraries/g2d/src/load'

BASE = '''#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
typedef uint32_t u32; typedef uint64_t u64;
typedef struct {void *a;} T;
#define N 6000
static int logA[1<<16], logB[1<<16], nA, nB;
'''
MAIN = '''
int main(void){ srand(7); long frees=0, reg=0;
  for(long k=0;k<400000;k++){
    /* enderecos de 32 bits como no 3DS; mais registros que posicoes em parte do teste, para encher a tabela */
    int cheio=(k/50000)&1; u32 a=0x02000000u+(rand()%(1<<20))*4;
    if(rand()%100<(cheio?90:45)){ void*id=(void*)(uintptr_t)(k+1); RA((void**)(uintptr_t)a,id); RB((void**)(uintptr_t)a,id); reg++; }
    else { u32 e=a+(rand()%64)*(cheio?4:4096); nA=nB=0; CA((void*)(uintptr_t)a,(void*)(uintptr_t)e); CB((void*)(uintptr_t)a,(void*)(uintptr_t)e);
      if(nA!=nB||(nA&&logA[0]!=logB[0])){printf("DIFERENTE k=%ld\\n",k);return 1;} frees+=nA; }
  }
  for(int i=0;i<MAX;i++) if(TA[i].origAddr!=TB[i].origAddr||TA[i].mallocAddr!=TB[i].mallocAddr){puts("TABELA DIFERENTE");return 1;}
  printf("iguais: %ld registros, %ld recursos liberados\\n",reg,frees); return 0; }
'''


def partes(codigo, tabela, tamanho, letra):
    tab = re.search(r'typedef struct \{\n    void \* origAddr;.*?' + re.escape(tabela) + r'\[\w+\] = \{0\};\n(static int sRemixFim[^\n]*\n)?', codigo, re.S)[0]
    regis = re.search(r'\nstatic void WIN_Register\w+\([^;{]*\)\n\{.*?\n\}\n', codigo, re.S)[0]
    busca = re.search(r'\nvoid WIN_CheckAndFree\w+\(.*?\n\}\n', codigo, re.S)[0]
    regis = re.sub(r'void WIN_Register\w+\([^)]*\)', f'void R{letra}(void **pp, void *id)', regis)
    regis = re.sub(r'origAddr = pp\w+', 'origAddr = pp', regis)
    regis = re.sub(r'mallocAddr = \*pp\w+', 'mallocAddr = id', regis)
    busca = re.sub(r'WIN_CheckAndFree\w+', f'C{letra}', busca)
    busca = re.sub(r'NNSG2d\w+ \* (\w+) = ', r'void * \1 = ', busca)
    busca = re.sub(r'WIN_Free\w+\((\w+)\)', rf'log{letra}[n{letra}++] = (int)(uintptr_t)\1', busca)
    t = tab + regis + busca
    t = re.sub(r'WIN_\w+_malloc_t', f'tipo{letra}', t).replace(tabela, f'T{letra}').replace('sRemixFim', f'fim{letra}')
    return t.replace(tamanho, 'MAX').replace('(u32)', '(u32)(uintptr_t)')


for nome, tabela, tamanho in r.TABELAS:
    antes = (pasta / f'g2d_{nome}_load.c').read_text()
    if r.MARCA in antes:
        sys.exit('use a libntrsystem original')
    n = re.search(rf'#define {tamanho} (\d+)', antes)[1]
    c = BASE + f'#define MAX {n}\n' + partes(antes, tabela, tamanho, 'A') + partes(r.alterar(antes, tabela, tamanho), tabela, tamanho, 'B') + MAIN
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / 't.c'
        f.write_text(c)
        subprocess.run(['gcc', '-O2', '-w', str(f), '-o', d + '/t'], check=True)
        saida = subprocess.run([d + '/t'], capture_output=True, text=True)
        print(nome, saida.stdout.strip())
        if saida.returncode:
            sys.exit(1)
