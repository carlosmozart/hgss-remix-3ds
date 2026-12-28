#!/usr/bin/env python3
"""HGSS Remix 9599: listas da Fala Facil em ordem alfabetica portuguesa.

O menu (sub_02091880) monta as listas na ordem do ingles, que fica no codigo. RemixFalaFacil refaz as listas com a
ordem de 9599_remix_fala_facil.inc (tools/ordem_fala_facil.py), so com as palavras que o jogador ja tem. Sem os textos
em portugues no cartao, nada muda. O jogo tem duas versoes de sub_02091880: a em C, alterada aqui, e a traduzida do
codigo ARM, alterada por plataforma/aplicar.py. Roda na pasta da decompilacao preparada pelo port; pode repetir.
"""
import sys
from pathlib import Path

INI, FIM = '// HGSS Remix 9599: inicio\n', '// HGSS Remix 9599: fim\n'
FUNCAO = r'''
// menu: ECMenu de unk_02091880.c. Quantidades, inicios e palavras por grupo (0x8, 0x38, 0x68) e por inicial
// (0xC18, 0xC84, 0xCF0); em 0x189E, um bit por palavra que o jogador tem.
void RemixFalaFacil(void *menu) {
    extern int P3DS_RemixPortugues(void);
    u8 *m = menu;
    const u8 *tem = m + 0x189E;
    const u16 *p = kRemixFalaFacil;
    int parte, i;

    if (!P3DS_RemixPortugues()) {
        return;
    }
    for (parte = 0; parte < 2; parte++) {
        int *quantos = (int *)(m + (parte ? 0xC18 : 0x8));
        int *inicio = (int *)(m + (parte ? 0xC84 : 0x38));
        u16 *saida = (u16 *)(m + (parte ? 0xCF0 : 0x68));
        int total = 0;
        for (i = 0; i < (parte ? 27 : 12); i++) {
            inicio[i] = total;
            while (*p != 0xFFFF) {
                int iguais = 1, posta = 0;
                if (*p == 0xFFFE) {
                    iguais = p[1];
                    p += 2;
                }
                for (; iguais > 0; iguais--, p++) {
                    if (!posta && (tem[*p >> 3] >> (*p & 7) & 1)) {
                        saida[total++] = *p;
                        posta = 1;
                    }
                }
            }
            p++;
            quantos[i] = total - inicio[i];
        }
    }
}
'''


def ler(caminho):
    return Path(caminho).read_text(encoding='utf-8')


def gravar(caminho, texto):
    if ler(caminho) != texto:
        Path(caminho).write_text(texto, encoding='utf-8', newline='\n')
        print('  alterado', caminho)


dados = Path(__file__).with_suffix('.inc').read_text(encoding='ascii')
s = ler('src/easy_chat.c')
if INI in s:
    s = s[:s.index(INI)] + s[s.index(FIM) + len(FIM):]
gravar('src/easy_chat.c', s.rstrip('\n') + '\n' + INI + dados + FUNCAO + FIM)

menu = ler('src/unk_02091880.c')
if 'RemixFalaFacil' not in menu:
    velho = '    sub_02091B44(menu);\n    return menu;\n'
    if menu.count(velho) != 1:
        sys.exit('9599: src/unk_02091880.c: fim de sub_02091880 nao encontrado')
    menu = menu.replace(velho, '    sub_02091B44(menu);\n    {\n        extern void RemixFalaFacil(void *);\n        RemixFalaFacil(menu); // HGSS Remix 9599\n    }\n    return menu;\n')
    gravar('src/unk_02091880.c', menu)
