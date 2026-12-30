#!/usr/bin/env python3
"""Monta os catálogos de diálogo: quebra as linhas sozinho e confere tudo.

    python tools/montar_dialogos.py --mostrar 545      # o inglês que falta traduzir
    python tools/montar_dialogos.py --mapas VIOLET     # em que arquivo está cada lugar
    python tools/montar_dialogos.py                    # monta todos
    python tools/montar_dialogos.py 545 560            # monta só estes

Escreva em tools/locales/pt_br/dialogos/NNNN.txt; o resultado vai para msg/NNNN.txt. Se um
arquivo existe em dialogos/, mude o texto lá, e não em msg/. A exceção é o 0040: lá as
entradas novas são acrescentadas e as que já estão em msg/0040.txt não mudam.

    [3] texto                  um texto por linha
    [3,7] texto                o mesmo texto em dois lugares
    |                          espera o botão e limpa a caixa
    //                         quebra de linha forçada
    ~Linha um//Linha dois      tela ou botão: só as quebras que você puser
    ~~1: Um//^^^dois           ~~ se a tela começa com número; ^ é um espaço que não some
    ~218:texto corrido          tela com quebra automática nessa largura
    %texto                      sai nas letras dos UNOWN: sem acento nem pontuação, só ! e ?;
                               vem antes do ~ (%~204:texto)
    =3 menino>menina ; o>a     copia o texto 3 com trocas
    {P} {R}                    nome do jogador e do rival
    {V4, 2, 0}                 o mesmo que {STRVAR_1 4, 2, 0}
    # comentário               vai para o começo do catálogo
    #! nomes dialogo           opções do catálogo (localize_portuguese.py); tela=54 é a
                               largura que cabe nos textos com ~; radio: linhas corridas,
                               sem botão nem limite de 2 linhas (rádio e mapa do Pokégear)

{YESNO 0}, {ALN_CENTER} e as quebras do fim são copiados do inglês; "..." vira "…".
"""
from __future__ import annotations

import argparse
import functools
import re
import sys

import localize_portuguese as L

DIALOGOS = L.CATALOGOS.parent / 'dialogos'
LIMITE = 214
CATALOGO_MISTO = 40      # tem catálogo próprio; aqui só entram textos novos
SO_UMA_PARTE = {40, 728}  # traduzidos aos poucos: não avisar do que falta


def quebrar(texto: str, limite: int) -> list[str]:
    """Menor número de linhas, de larguras parecidas, medindo o maior nome possível."""
    palavras = re.findall(r'(?:\{[^{}]*\}|\S)+', texto)
    fim = len(palavras)

    @functools.lru_cache(None)
    def melhor(i: int):
        if i == fim:
            return 0, 0, ()
        escolha = None
        for j in range(i + 1, fim + 1):
            linha = ' '.join(palavras[i:j])
            largura = L.largura(linha, {'nomes': 1})
            if largura > limite and j > i + 1:
                break
            resto = melhor(j)
            custo = 0 if j == fim else ((limite - largura) / 10) ** 2 * (.15 if linha[-1] in '.!?…' else 1)
            if j == fim and j - i == 1 and i > 0:
                custo += 60          # palavra sozinha na última linha
            opcao = 1 + resto[0], custo + resto[1], (linha,) + resto[2]
            if escolha is None or opcao[:2] < escolha[:2]:
                escolha = opcao
        return escolha
    return list(melhor(0)[2])


def montar_texto(texto: str, sim_nao: bool = False, corrido: int = 0) -> str:
    texto = texto.rstrip('|')   # a quebra do fim vem do inglês
    if largura := re.match(r'~(\d+):', texto):
        return '\\n'.join(x for parte in texto[largura.end():].split('//')
                         for x in (quebrar(parte.strip(), int(largura[1])) if parte.strip() else ['']))
    if texto[0] == '~':
        return '\\r'.join('\\n'.join(linha.strip().replace('^', ' ') for linha in pagina.split('//'))
                         for pagina in texto.lstrip('~').split('|'))
    if corrido:
        return '\\n'.join(x for parte in texto.split('//') for x in quebrar(parte.strip(), corrido))
    paginas = []
    lista = texto.split('|')
    for n, pagina in enumerate(lista, 1):
        limite = L.CAIXA_SIM_NAO if sim_nao and n == len(lista) else LIMITE
        linhas = [x for parte in pagina.split('//') for x in quebrar(parte, limite)]
        paginas.append(linhas[0] + ''.join(('\\n' if k == 0 else '\\f') + x for k, x in enumerate(linhas[1:])))
    return '\\r'.join(paginas)


def ler_fonte(numero: int) -> tuple[list[str], str, dict[int, str]]:
    comentarios, opcoes, textos = [], '#! nomes dialogo', {}
    for k, linha in enumerate((DIALOGOS / f'{numero:04d}.txt').read_text(encoding='utf-8').splitlines(), 1):
        linha = linha.strip()
        if linha.startswith('#!'):
            opcoes = linha
        elif linha.startswith('#'):
            comentarios.append(linha)
        elif linha:
            m = re.match(r'\[([\d,]+)\] (.+)', linha)
            if not m:
                raise SystemExit(f'{numero:04d}.txt, linha {k}: esperava "[número] texto"')
            textos.update({int(i): m[2] for i in m[1].split(',')})
    return comentarios, opcoes, textos


def montar(numero: int, caminho) -> int:
    ingles = L.ler_ingles(caminho)
    comentarios, cabecalho, textos = ler_fonte(numero)
    gerais = L.ler_opcoes(cabecalho[2:])
    tela, corrido = gerais.get('tela', 0), gerais.get('largura', 0) if 'radio' in gerais else 0
    erros, blocos = 0, {}
    for i, texto in sorted(textos.items()):
        if copia := re.match(r'=(\d+)\s*(.*)', texto):
            texto = textos[int(copia[1])]
            for troca in filter(None, copia[2].split(' ; ')):
                de, para = troca.split('>')
                if de not in texto:
                    raise SystemExit(f'{numero:04d} [{i}]: "{de}" não está no texto {copia[1]}')
                texto = texto.replace(de, para)
        texto = texto.replace('{P}', '{STRVAR_1 3, 0, 0}').replace('{R}', '{STRVAR_1 3, 1, 0}')
        texto = re.sub(r'\{V(\d+), ?(\d+), ?0\}', r'{STRVAR_1 \1, \2, 0}', texto)
        texto = texto.replace('...', '…').replace("'", '’')
        unown = {'fonte': L.UNOWN} if texto[0] == '%' else {}
        texto = texto.removeprefix('%')
        original, pronto = ingles[i], montar_texto(texto, '{YESNO' in ingles[i], corrido)
        if '{YESNO 0}' in original:
            pronto += '{YESNO 0}'
        if '{ALN_CENTER}' in original and '{ALN_CENTER}' not in pronto:
            pronto = '{ALN_CENTER}' + pronto
        pronto += re.search(r'(?:\\[nrf])*$', original)[0]
        fixa = re.match(r'~(\d+):', texto)
        problemas = L.conferir_texto(original, pronto, {'nomes': 1, 'largura': int(fixa[1]) if fixa else L.CAIXA, **unown, **(gerais if corrido else {})})
        if texto[0] == '~' and not fixa and L.largura(pronto, unown) > max(L.largura(original, unown), tela):
            problemas.append(f'{L.largura(pronto, unown)} px; o inglês tem {L.largura(original, unown)}. Veja no jogo e ajuste "tela="')
        for p in problemas:
            print(f'{numero:04d} [{i}] {p}: {pronto[:90]}')
        erros += len(problemas)
        proprias = (' dialogo=0' if texto[0] == '~' and pronto.count('\\n') > 1 else '') + (f' largura={fixa[1]}' if fixa else '') + (f' fonte={L.UNOWN}' if unown else '')
        blocos[i] = f'[{i}] {L.resumo(original)}{proprias}\n{pronto}\n'
    faltam = [i for i, t in enumerate(ingles) if L.CODIGO.sub('', t).strip(' -?') and i not in textos]
    if faltam and numero not in SO_UMA_PARTE:
        print(f'{numero:04d}: faltam {faltam}')
    destino = L.CATALOGOS / f'{numero:04d}.txt'
    if numero == CATALOGO_MISTO:
        antes = destino.read_text(encoding='utf-8')
        novos = [b for i, b in blocos.items() if i not in L.ler_catalogo(destino)[1]]
        if novos:
            destino.write_text(antes.rstrip('\n') + '\n\n' + '\n'.join(novos), encoding='utf-8', newline='\n')
    else:
        destino.write_text('\n'.join([*comentarios, cabecalho, '', *blocos.values()]), encoding='utf-8', newline='\n')
    return erros


def mostrar(numero: int, caminho) -> None:
    catalogo = L.CATALOGOS / f'{numero:04d}.txt'
    feitos = set(L.ler_catalogo(catalogo)[1]) if catalogo.exists() else set()
    if (DIALOGOS / f'{numero:04d}.txt').exists():
        feitos |= set(ler_fonte(numero)[2])
    for i, texto in enumerate(L.ler_ingles(caminho)):
        if texto.strip() and i not in feitos:
            print(f'[{i}] ' + texto.replace('\\n', ' ').replace('\\r', '|').replace('\\f', ' ').replace('STRVAR_1 ', 'V'))


def mapas(padrao: str) -> None:
    cabecalhos = (L.RAIZ / 'src/data/map_headers.h').read_text(encoding='utf-8')
    achados: dict[str, list[str]] = {}
    for m in re.finditer(r'\[MAP_(\w+)\] = \{(.*?)\n\s*\},', cabecalhos, re.S):
        if banco := re.search(r'NARC_msg_msg_(\d{4})', m[2]):
            achados.setdefault(banco[1], []).append(m[1])
    for numero, nomes in sorted(achados.items()):
        if re.search(padrao.upper(), ' '.join(nomes)):
            pronto = (L.CATALOGOS / f'{numero}.txt').exists()
            print(numero, 'feito  ' if pronto else 'falta  ', ' '.join(nomes)[:110])


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('numeros', nargs='*', type=int)
    p.add_argument('--mostrar', action='store_true')
    p.add_argument('--mapas', metavar='NOME')
    a = p.parse_args()
    for saida in (sys.stdout, sys.stderr):
        saida.reconfigure(encoding='utf-8')
    if a.mapas:
        mapas(a.mapas)
        return 0
    fontes = L.arquivos()
    if not fontes:
        raise SystemExit('falta o inglês de referência: rode python tools/baixar_base.py')
    if a.mostrar:
        for n in a.numeros:
            mostrar(n, fontes[n])
        return 0
    erros = sum(montar(n, fontes[n]) for n in a.numeros or sorted(int(f.stem) for f in DIALOGOS.glob('*.txt')))
    print(f'{erros} erros')
    return erros > 0


if __name__ == '__main__':
    raise SystemExit(main())
