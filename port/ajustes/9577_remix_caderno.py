#!/usr/bin/env python3
"""Remix 9577: caderno de missoes (opcao quest_notes). Codigo em 9577_remix_caderno.c, desenho em plataforma/remix_telas.h.
O 9585 roda depois deste e copia o proprio codigo por cima; por isso o que o caderno precisa dele entra na copia do 9585 que
esta em ss3ds_hooks.d, nunca no arquivo do repositorio. Roda na decompilacao preparada ($C). Pode rodar de novo."""
import shutil
import sys
from pathlib import Path

AQUI = Path(__file__).resolve()
if AQUI.parent.name != 'ss3ds_hooks.d':
    sys.exit('9577: rode a copia que fica em ss3ds_hooks.d')


def aplicar(caminho, *trocas, fim=''):
    s = Path(caminho).read_text(encoding='utf-8')
    if 'REMIX 9577' in s:
        return
    for a, novo in trocas:
        if s.count(a) != 1:
            sys.exit(f'9577: {caminho}: esperava 1, achei {s.count(a)}: {a!r}')
        s = s.replace(a, novo)
    Path(caminho).write_text(s + fim, encoding='utf-8', newline='\n')
    print('9577: alterado', caminho)


shutil.copyfile(AQUI.with_suffix('.c'), 'src/remix_caderno.c')
a = '    FieldInput_Clear(fieldInput);\n'
aplicar('src/field/field_control.c', (a, a + '    { extern BOOL RemixCadernoAbre(FieldSystem *fs, u16 teclas); if (RemixCadernoAbre(fieldSystem, newKeys)) return; } // REMIX 9577\n'))
aplicar(AQUI.with_name('9585_remix_eventos.c'),
        ('static void Comeca(FieldSystem *fs, Conversa *e) {\n    int m = e->missao;\n',
         'extern void RemixCadernoOuviu(FieldSystem *fs, int m); // REMIX 9577\n\nstatic void Comeca(FieldSystem *fs, Conversa *e) {\n    int m = e->missao;\n'
         '    if (m < M_QTD) RemixCadernoOuviu(fs, m);\n'),
        ('        else Diz2(e, T_OLA, T_DICA_CELEBI + sDica++ % M_QTD, 0, E_FIM);\n',
         '        else {\n            RemixCadernoOuviu(fs, sDica % M_QTD);\n            Diz2(e, T_OLA, T_DICA_CELEBI + sDica++ % M_QTD, 0, E_FIM);\n        }\n'),
        fim='''
// REMIX 9577: para o caderno de missoes.
const char *RemixEventosPista(int m) {
    return sTexto[T_DICA_CELEBI + m];
}
BOOL RemixEventosFeita(FieldSystem *fs, int m) {
    return Feita(fs, m);
}
''')
