#!/usr/bin/env python3
"""Remix 9565: troca na captura, nome de quem fala e estrela nos icones de shiny. Codigo em 9565_remix_altas.c.
Roda na decompilacao preparada ($C). Pode rodar de novo."""
import re
import sys


def aplicar(caminho, trocas, fim=''):
    s = open(caminho).read()
    if 'REMIX 9565' in s:
        return
    for velho, novo in trocas:
        if s.count(velho) != 1:
            sys.exit(f'9565: {caminho}: esperava 1, achei {s.count(velho)}: {velho[:90]!r}')
        s = s.replace(velho, novo)
    if 'REMIX 9565' not in s:
        sys.exit(f'9565: {caminho}: sem marca')
    open(caminho, 'w').write(s)
    print('9565: alterado', caminho)


aplicar('src/battle/battle_command.c', [
    ('            PCStorage_PlaceMonInBoxFirstEmptySlot(pcStorage, emptyBox, Mon_GetBoxMon(mon));\n',
     '            { extern void RemixCapturaGuardada(PCStorage *pc, int caixa); RemixCapturaGuardada(pcStorage, emptyBox); } // REMIX 9565\n'
     '            PCStorage_PlaceMonInBoxFirstEmptySlot(pcStorage, emptyBox, Mon_GetBoxMon(mon));\n'),
])

s = open('src/encounter.c').read()
if 'REMIX 9565' not in s:
    for nome in ('Task_StartEncounter', 'Task_WildEncounter', 'Task_SafariEncounter'):
        m = re.search(r'\nstatic BOOL ' + nome + r'\(TaskManager \*taskManager\) \{.*?\n\}\n', s, re.S)
        if not m or m[0].count('CallTask_RestoreOverworld(taskManager);') != 1:
            sys.exit('9565: encounter.c: ' + nome)
        s = s.replace(m[0], m[0].replace('CallTask_RestoreOverworld(taskManager);', 'RemixRestaura(taskManager);'))
    a = '#include "use_item_on_mon.h"\n'
    if s.count(a) != 1:
        sys.exit('9565: encounter.c: include')
    s = s.replace(a, a + '\nextern void RemixRestaura(TaskManager *man); // REMIX 9565\n')
    open('src/encounter.c', 'w').write(s)
    print('9565: alterado src/encounter.c')

aplicar('src/field/scrcmd_message.c', [
    ('int RemixNurseMsg(ScriptContext *ctx, int msg);\n', 'int RemixNurseMsg(ScriptContext *ctx, int msg);\nextern void RemixFala(String *fala); // REMIX 9565\n'),
    ('    StringExpandPlaceholders(messageBox->messageFormat, messageBox->message, messageBox->buffer);\n',
     '    StringExpandPlaceholders(messageBox->messageFormat, messageBox->message, messageBox->buffer);\n    RemixFala(messageBox->message);\n'),
])
s = open('src/scrcmd_c.c').read()
if 'REMIX 9565' not in s:
    for nome in ('ScrCmd_CloseMsg', 'ScrCmd_HoldMsg'):
        a = 'BOOL ' + nome + '(ScriptContext *ctx) {\n'
        if s.count(a) != 1:
            sys.exit('9565: scrcmd_c.c: ' + nome)
        s = s.replace(a, a + '    { extern volatile char P3DS_FalaNome[24]; P3DS_FalaNome[0] = 0; } // REMIX 9565\n')
    open('src/scrcmd_c.c', 'w').write(s)
    print('9565: alterado src/scrcmd_c.c')

aplicar('src/pokemon_icon_idx.c', [
    ('    ret = GetMonIconNaixEx(species, isEgg, form);\n', '''    ret = GetMonIconNaixEx(species, isEgg, form);
    { // REMIX 9565: estrela nos shiny; gf_gfx_loader.c tira a marca ao ler o arquivo
        extern int P3DS_CfgInt(const char *key, int def);
        if (!isEgg && P3DS_CfgInt("shiny_icon", 0) && BoxMonIsShiny(boxMon)) {
            ret |= 0x4000 | (GetMonIconPaletteEx(species, form, FALSE) & 3) << 12;
        }
    }
'''),
])
s = open('src/mail.c').read()  # a carta guarda o numero do icone no save: sem a marca
if 'REMIX 9565' not in s:
    if s.count('= Pokemon_GetIconNaix(mon);') != 2:
        sys.exit('9565: mail.c')
    s = s.replace('= Pokemon_GetIconNaix(mon);', '= Pokemon_GetIconNaix(mon) & 0xFFF; // REMIX 9565')
    open('src/mail.c', 'w').write(s)
    print('9565: alterado src/mail.c')

s = open('src/gf_gfx_loader.c').read()
if 'REMIX 9565' not in s:
    for nome, args in (('GfGfxLoader_LoadFromNarc(NarcId narcId', ', BOOL atEnd'), ('GfGfxLoader_LoadFromNarc_GetSizeOut(NarcId narcId', ', BOOL atEnd, u32 *sizeOut'),
                       ('GfGfxLoader_LoadFromOpenNarc_GetSizeOut(NARC *narc', ', BOOL atEnd, u32 *sizeOut')):
        m = re.search(r'\nvoid \*' + re.escape(nome) + r', s32 fileId, BOOL isCompressed, enum HeapID heapID' + re.escape(args) + r'\) \{\n.*?\n\}\n', s, re.S)
        if not m or m[0].count('    return data;\n') != 1:
            sys.exit('9565: gf_gfx_loader.c: ' + nome)
        f = m[0].replace(') {\n', ') {\n    s32 marca = fileId > 0 && fileId < 0x8000 && (fileId & 0x4000) ? fileId : 0;\n    if (marca) fileId &= 0xFFF;\n', 1)
        f = f.replace('    return data;\n', '    if (marca) RemixEstrela(data, 0x30 + 1024, marca);\n    return data;\n')
        s = s.replace(m[0], f)
    i = s.index('\nu32 GfGfxLoader_LoadCharData(')
    s = s[:i] + '\nextern void RemixEstrela(u8 *arquivo, u32 tamanho, s32 marca); // REMIX 9565\n' + s[i:]
    open('src/gf_gfx_loader.c', 'w').write(s)
    print('9565: alterado src/gf_gfx_loader.c')

aplicar('src/unk_0200A090.c', [  # a equipe le o icone por aqui
    ('static void *loadResourceFromNarc(NARC *narc, int fileId, BOOL compressed, enum HeapID heapID, BOOL atEnd) {\n    void *data = NARC_AllocAndReadWholeMember(narc, fileId, heapID);\n',
     'extern void RemixEstrela(u8 *arquivo, u32 tamanho, s32 marca); // REMIX 9565\n\n'
     'static void *loadResourceFromNarc(NARC *narc, int fileId, BOOL compressed, enum HeapID heapID, BOOL atEnd) {\n'
     '    int marca = fileId > 0 && fileId < 0x8000 && (fileId & 0x4000) ? fileId : 0;\n'
     '    if (marca) fileId &= 0xFFF;\n'
     '    void *data = NARC_AllocAndReadWholeMember(narc, fileId, heapID);\n'
     '    if (marca) RemixEstrela(data, 0x30 + 1024, marca);\n'),
])
