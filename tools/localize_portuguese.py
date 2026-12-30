#!/usr/bin/env python3
"""Textos do jogo em português do Brasil: extração, conferência e progresso.

    python tools/localize_portuguese.py --check             # confere os catálogos
    python tools/localize_portuguese.py --status            # o que está traduzido
    python tools/localize_portuguese.py --show 750 [--faltam]
                                    # índice, hash, largura e inglês de cada texto
    python tools/localize_portuguese.py --rom JOGO.nds      # a ROM tem os mesmos textos?
    python tools/localize_portuguese.py --gerar JOGO.nds --saida textos_pt.narc
                                    # cópia dos textos da ROM com os catálogos aplicados

O arquivo gerado vai para sdmc:/3ds/soulsilver3ds/textos_pt.narc. Ele tem textos da ROM:
não entra no repositório nem é distribuído.

O inglês vem de files/msgdata/msg/*.gmm. Cada catálogo, tools/locales/pt_br/msg/NNNN.txt,
traduz o arquivo de mensagens de mesmo número:

    #! largura=72 letras=15 unicos
    [355] 1f3c...
    Poleiro

O cabeçalho traz o índice do texto e o hash do inglês traduzido; se o inglês mudar, a
conferência acusa. As linhas seguintes são juntadas como estão, com os códigos do jogo
(\\n, \\r, \\f, {STRVAR_1 3, 0, 0}); uma linha vazia fecha o texto. O inglês nunca é copiado
para o catálogo, e texto sem entrada continua em inglês.

Opções da linha "#!": largura (pixels, por linha), letras (limite do código do jogo),
codigos (espaço no jogo, em unidades de 16 bits, contando os {…} e o fim), linhas (mesmo
número de linhas do inglês), maxlinhas (linhas que cabem na janela) e unicos (dois textos em
inglês diferentes não podem virar o mesmo). Com "nomes", cada {STRVAR_1 …} conta a largura
do maior nome que o jogo põe ali; com "dialogo", cada página cabe nas 2 linhas da caixa; com "fonte=4", mede-se com a letra dos botões;
com "fonte=3", com as letras dos UNOWN, que só têm A a Z, ! e ?. Sem
"largura", vale a da caixa de diálogo. "[355] hash largura=80" muda o limite de um texto só.

0003.txt é diferente: guarda só os nomes por extenso dos golpes abreviados em 0750.txt, com
o índice e o hash de lá. As 1.401 frases "X usou Y!" são montadas a partir dos dois.
"""
from __future__ import annotations

import argparse
import hashlib
import re
import struct
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
CATALOGOS = RAIZ / 'tools/locales/pt_br/msg'
MENSAGENS = RAIZ / 'files/msgdata/msg'
FONTE = RAIZ / 'files/graphic/font/font_00000000.bin'
NARC_MENSAGENS = 'a/0/2/7'
CAIXA = 216          # a caixa de diálogo tem 27 blocos de 8 pixels
CAIXA_SIM_NAO = 195  # a marca de Sim/Não cobre o fim das linhas
CODIGO = re.compile(r'\{[^{}]*\}|\\[nrf]')
QUEBRA = re.compile(r'\\[nrf]')
PARTES = re.compile(r'\{[^{}]*\}|\\[nrf]|.', re.S)


def ler_charmap() -> dict[str, int]:
    mapa: dict[str, int] = {}
    for linha in (RAIZ / 'charmap.txt').read_text(encoding='utf-8').split('\n'):
        m = re.match(r'([0-9A-F]{4})=(.)\r?$', linha)
        if m:
            mapa.setdefault(m[2], int(m[1], 16))
    return mapa


CHARMAP = ler_charmap()


def ler_larguras(numero: int) -> bytes:
    fonte = FONTE.with_name(f'font_{numero:08d}.bin').read_bytes()
    _, inicio, total = struct.unpack_from('<III', fonte)
    return fonte[inicio:inicio + total]


LARGURAS = {n: ler_larguras(n) for n in (0, 3, 4)}
UNOWN = 3   # a fonte 3 é o alfabeto dos UNOWN: só A a Z, ! e ? têm desenho; o resto sai em branco

# Pixels do maior texto que cada tipo de {STRVAR_1 tipo, campo, 0} recebe na batalha:
# espécie, apelido, pessoa, lugar, Habilidade, golpe, item, Caixa, atributo, classe, tipo, sabor,
# condição e números. Tipo fora da lista conta zero.
NOMES = {0: 60, 1: 60, 3: 56, 4: 100, 5: 72, 6: 72, 8: 76, 10: 90, 11: 48, 13: 56, 14: 76, 15: 54, 16: 84,
         17: 90, 27: 82, 28: 90, 31: 82, 50: 18, 51: 12, 52: 18, 53: 24, 54: 42, 55: 42}
NOME = re.compile(r'\{STRVAR_1 (\d+), \d+, 0\}')
NOMES_POKEATHLON = {0: 104, 1: 127, 3: 55}   # prova, circuito e medalha (0313.txt)
NOME_POKEATHLON = re.compile(r'\{STRVAR_4 (\d+), \d+, 0\}')


def largura(texto: str, opcoes: dict = {}) -> int:
    """Pixels da linha mais longa; sem a opção "nomes", os códigos entre chaves contam zero."""
    letras = LARGURAS[opcoes.get('fonte', 0)]
    return max(sum(letras[CHARMAP[c] - 1] for c in re.sub(r'\{[^{}]*\}', '', linha))
               + ('nomes' in opcoes) * sum(NOMES.get(int(n), 0) for n in NOME.findall(linha))
               + ('nomes' in opcoes) * sum(NOMES_POKEATHLON.get(int(n), 0) for n in NOME_POKEATHLON.findall(linha))
               for linha in QUEBRA.split(texto))


def resumo(texto: str) -> str:
    return hashlib.sha1(texto.encode('utf-8')).hexdigest()[:10]


def arquivos() -> dict[int, Path]:
    return {int(p.name[4:8]): p for p in sorted(MENSAGENS.glob('msg_*.gmm'))}


def ler_ingles(caminho: Path) -> list[str]:
    linhas = {}
    for linha in ET.parse(caminho).getroot().findall('row'):
        linhas[int(linha.get('index'))] = linha.findtext("language[@name='English']") or ''
    return [linhas.get(i, '') for i in range(max(linhas, default=-1) + 1)]


def ler_opcoes(texto: str) -> dict:
    return {p.split('=')[0]: int(p.split('=')[1]) if '=' in p else True for p in texto.split()}


def ler_catalogo(caminho: Path) -> tuple[dict, dict[int, tuple[str, dict, str]], list[str]]:
    lido = ler_entradas(caminho)
    return montar_frases(caminho, *lido) if caminho.stem == '0003' else lido


# Cada golpe tem três textos em 0003: o do jogador, o do selvagem e o do inimigo.
FRASES = [('{STRVAR_1 1, 0, 0} used\\n%s!', '{STRVAR_1 1, 0, 0} usou\\n%s!'),
          ('The wild {STRVAR_1 1, 0, 0} used\\n%s!', '{STRVAR_1 1, 0, 0} selvagem usou\\n%s!'),
          ('The foe’s {STRVAR_1 1, 0, 0} used\\n%s!', '{STRVAR_1 1, 0, 0} inimigo usou\\n%s!')]


def montar_frases(caminho: Path, opcoes: dict, extensos: dict, erros: list[str]):
    golpes = ler_entradas(caminho.with_name('0750.txt'))[1]
    ingles = ler_ingles(arquivos()[750])
    for i, (h, _, texto) in extensos.items():
        if i not in golpes or golpes[i][0] != h:
            erros.append(f'{caminho.name} [{i}] {texto}: não é o golpe de 0750.txt')
        elif golpes[i][2] == texto:
            erros.append(f'{caminho.name} [{i}] {texto}: igual a 0750.txt; retire')
    for i, (_, _, texto) in golpes.items():
        if '.' in texto and i not in extensos:
            erros.append(f'{caminho.name} [{i}] {texto}: falta o nome por extenso')
    frases = {}
    for i, (_, _, curto) in golpes.items():
        nome = extensos[i][2] if i in extensos else curto
        for k, (de, para) in enumerate(FRASES):
            frases[3 * i + k] = (resumo(de % ingles[i]), {}, para % nome)
    return opcoes, frases, erros


def ler_entradas(caminho: Path) -> tuple[dict, dict[int, tuple[str, dict, str]], list[str]]:
    opcoes, entradas, erros, atual = {}, {}, [], None
    for n, linha in enumerate(caminho.read_text(encoding='utf-8').split('\n'), 1):
        m = re.fullmatch(r'\[(\d+)\] ([0-9a-f]{10})((?: [a-z]+(?:=\d+)?)*)', linha)
        if linha.startswith('#!'):
            opcoes.update(ler_opcoes(linha[2:]))
        elif m:
            atual = int(m[1])
            if atual in entradas:
                erros.append(f'{caminho.name}:{n}: [{atual}] repetido')
            entradas[atual] = (m[2], ler_opcoes(m[3]), '')
        elif not linha:
            atual = None
        elif atual is not None:
            h, o, t = entradas[atual]
            entradas[atual] = (h, o, t + linha)
        elif not linha.startswith('#'):
            erros.append(f'{caminho.name}:{n}: linha fora de uma entrada: {linha[:60]}')
    return opcoes, entradas, erros


def conferir_texto(ingles: str, portugues: str, opcoes: dict) -> list[str]:
    if not portugues:
        return ['tradução vazia']
    erros = []
    chaves = [sorted(re.findall(r'\{[^{}]*\}', t)) for t in (ingles, portugues)]
    if chaves[0] != chaves[1]:
        erros.append(f'códigos diferentes: {chaves[0]} no inglês, {chaves[1]} no português')
    sem = CODIGO.sub('', portugues)
    fora = sorted({c for c in sem if c not in CHARMAP})
    if fora:
        return erros + [f'letras que a fonte não tem: {" ".join(fora)}']
    if opcoes.get('fonte') == UNOWN and (fora := sorted(set(re.sub(r'[A-Za-z!? ]', '', sem)))):
        erros.append(f'letras que os UNOWN não têm: {" ".join(fora)}')
    if unidos := [t for t in (ingles, portugues) if t.endswith(('\\r', '\\f', '\\n'))]:
        if len(unidos) == 1:
            erros.append('só um dos textos termina com quebra')
    if re.search(r'\{STRVAR_1 [68], \d+, 0\}\.', portugues):   # os nomes abreviados já terminam em ponto
        erros.append('ponto logo depois do nome de golpe ou item')
    limite = opcoes.get('largura', CAIXA)
    if (px := largura(portugues, opcoes)) > limite:
        erros.append(f'{px} px, cabem {limite}')
    if 'letras' in opcoes and len(sem) > opcoes['letras']:
        erros.append(f'{len(sem)} letras, cabem {opcoes["letras"]}')
    if 'codigos' in opcoes and contar_codigos(portugues) > opcoes['codigos']:
        erros.append(f'{contar_codigos(portugues)} códigos, cabem {opcoes["codigos"]}')
    if 'linhas' in opcoes and len(QUEBRA.findall(portugues)) != len(QUEBRA.findall(ingles)):
        erros.append('número de linhas diferente do inglês')
    if (n := len(QUEBRA.findall(portugues.removesuffix('\\n'))) + 1) > opcoes.get('maxlinhas', n):
        erros.append(f'{n} linhas, cabem {opcoes["maxlinhas"]}')
    if '{YESNO' in ingles:
        for linha in re.split(r'\\[nf]', portugues.split('\\r')[-1])[-2:]:
            if largura(linha, opcoes) > CAIXA_SIM_NAO:
                erros.append(f'{largura(linha, opcoes)} px, cabem {CAIXA_SIM_NAO} ao lado de Sim/Não: {linha[:50]}')
    if opcoes.get('dialogo'):   # a caixa tem 2 linhas; \\r limpa a caixa e \\f sobe uma linha
        for pagina in portugues.split('\\r'):
            partes = [p.count('\\n') + 1 for p in pagina.rstrip('\\n').split('\\f')]
            if partes[0] > 2 or max(partes[1:], default=1) > 1:
                erros.append(f'página com mais de 2 linhas: {pagina[:50]}')
    return erros


def contar_codigos(texto: str) -> int:
    """Espaço que o texto ocupa no jogo, com o fim. {COLOR 2} ocupa 4; {STRVAR_1 1, 0, 0}, 5."""
    total = 1
    for s in PARTES.findall(texto):
        numeros = len(re.findall(r'[ ,](\d+)', s)) if s[0] == '{' else 0
        total += 1 if s[0] != '{' else 2 + numeros if s.startswith('{STRVAR') else 3 + numeros
    return total


def conferir() -> tuple[int, list[str]]:
    total, erros, fontes = 0, [], arquivos()
    for caminho in sorted(CATALOGOS.glob('*.txt')):
        gerais, entradas, ruins = ler_catalogo(caminho)
        erros += ruins
        if not caminho.stem.isdigit() or int(caminho.stem) not in fontes:
            erros.append(f'{caminho.name}: não existe arquivo de mensagens com esse número')
            continue
        ingles = ler_ingles(fontes[int(caminho.stem)])
        vistos: dict[str, str] = {}
        for i, (h, proprias, texto) in entradas.items():
            total += 1
            onde = f'{caminho.name} [{i}] {texto}'
            if i >= len(ingles):
                erros.append(f'{onde}: índice não existe')
                continue
            if resumo(ingles[i]) != h:
                erros.append(f'{onde}: o inglês mudou (agora {resumo(ingles[i])})')
            erros += [f'{onde}: {e}' for e in conferir_texto(ingles[i], texto, {**gerais, **proprias})]
            if 'unicos' in gerais and vistos.setdefault(texto, ingles[i]) != ingles[i]:
                erros.append(f'{onde}: mesmo nome para "{vistos[texto]}" e "{ingles[i]}"')
    return total, erros


def mostrar_progresso() -> None:
    feitos_total = textos_total = 0
    for numero, caminho in arquivos().items():
        uteis = [i for i, t in enumerate(ler_ingles(caminho)) if CODIGO.sub('', t).strip(' -?')]
        textos_total += len(uteis)
        catalogo = CATALOGOS / f'{numero:04d}.txt'
        if catalogo.exists():
            entradas = ler_catalogo(catalogo)[1]
            feitos = sum(i in entradas for i in uteis)
            feitos_total += feitos
            print(f'{caminho.stem}: {feitos}/{len(uteis)}')
    print(f'Total: {feitos_total} de {textos_total} textos ({100 * feitos_total / textos_total:.1f}%)')


def mostrar(numero: int, so_faltam: bool) -> None:
    catalogo = CATALOGOS / f'{numero:04d}.txt'
    entradas = ler_catalogo(catalogo)[1] if catalogo.exists() else {}
    for i, texto in enumerate(ler_ingles(arquivos()[numero])):
        if so_faltam and i in entradas:
            continue
        limpo = CODIGO.sub('', texto)
        px = largura(texto) if all(c in CHARMAP for c in limpo) else '?'
        print(f'[{i}] {resumo(texto)}  {px} px  {texto}' + (f'  ->  {entradas[i][2]}' if i in entradas else ''))


# --- leitura da ROM -------------------------------------------------------------------------

def arquivo_da_rom(rom: bytes, caminho: str) -> bytes:
    inicio, fim = struct.unpack_from('<II', rom, struct.unpack_from('<I', rom, 0x48)[0] + 8 * numero_na_rom(rom, caminho))
    return rom[inicio:fim]


def numero_na_rom(rom: bytes, caminho: str) -> int:
    fnt = struct.unpack_from('<I', rom, 0x40)[0]
    pasta = 0xF000
    *pastas, nome = caminho.split('/')
    for parte in pastas + [nome]:
        sub, primeiro = struct.unpack_from('<IH', rom, fnt + 8 * (pasta & 0xFFF))
        p = fnt + sub
        while True:
            n = rom[p]
            if n == 0:
                sys.exit(f'{caminho} não existe nesta ROM')
            achado = rom[p + 1:p + 1 + (n & 0x7F)].decode('ascii')
            p += 1 + (n & 0x7F)
            if n & 0x80:
                if achado == parte:
                    pasta = struct.unpack_from('<H', rom, p)[0]
                    break
                p += 2
            else:
                if achado == parte:
                    return primeiro
                primeiro += 1
    raise AssertionError


def abrir_narc(narc: bytes) -> list[bytes]:
    if narc[:4] != b'NARC':
        sys.exit('arquivo de mensagens inesperado')
    fatb = struct.unpack_from('<H', narc, 12)[0]
    tam, total = struct.unpack_from('<II', narc, fatb + 4)
    fntb = fatb + tam
    dados = fntb + struct.unpack_from('<I', narc, fntb + 4)[0] + 8
    faixas = [struct.unpack_from('<II', narc, fatb + 12 + 8 * i) for i in range(total)]
    return [narc[dados + a:dados + b] for a, b in faixas]


def ler_banco(banco: bytes) -> tuple[int, list[list[int]]]:
    """A semente e os códigos de cada texto, como estão no arquivo (com o fim, FFFF)."""
    total, semente = struct.unpack_from('<HH', banco)
    textos = []
    for i in range(total):
        inicio, tamanho = (v ^ chave_da_entrada(semente, i) for v in struct.unpack_from('<II', banco, 4 + 8 * i))
        textos.append(embaralhar(struct.unpack_from(f'<{tamanho}H', banco, inicio), i))
    return semente, textos


def montar_banco(semente: int, textos: list[list[int]]) -> bytes:
    tabela, corpo, inicio = b'', b'', 4 + 8 * len(textos)
    for i, codigos in enumerate(textos):
        chave = chave_da_entrada(semente, i)
        tabela += struct.pack('<II', inicio + len(corpo) ^ chave, len(codigos) ^ chave)
        corpo += struct.pack(f'<{len(codigos)}H', *embaralhar(codigos, i))
    return struct.pack('<HH', len(textos), semente) + tabela + corpo


def chave_da_entrada(semente: int, i: int) -> int:
    return (semente * 0x2FD * (i + 1) & 0xFFFF) * 0x10001


def embaralhar(codigos, i: int) -> list[int]:
    """O mesmo cálculo embaralha e desembaralha."""
    k, saida = 0x91BD3 * (i + 1) & 0xFFFF, []
    for c in codigos:
        saida.append(c ^ k)
        k = k + 0x493D & 0xFFFF
    return saida


def abrir_texto(codigos: list[int]) -> list[int]:
    """Desfaz os nomes compactados (9 bits por letra) e tira o fim."""
    if codigos[:1] == [0xF100]:
        bits = acumulado = 0
        abertos = []
        for c in codigos[1:]:
            acumulado |= (c & 0x7FFF) << bits
            bits += 15
            while bits >= 9:
                abertos.append(acumulado & 0x1FF)
                acumulado >>= 9
                bits -= 9
        codigos = [0xFFFF if c == 0x1FF else c for c in abertos]
    return codigos[:codigos.index(0xFFFF)] if 0xFFFF in codigos else codigos


QUEBRAS = {'\\n': 0xE000, '\\r': 0x25BC, '\\f': 0x25BD}


def comandos(codigos: list[int]) -> tuple[list[int], list[list[int]]]:
    """Os códigos com -1 no lugar de cada comando {…}, e os comandos na ordem."""
    letras, achados, p = [], [], 0
    while p < len(codigos):
        if codigos[p] == 0xFFFE:
            fim = p + 3 + codigos[p + 2]
            achados.append(codigos[p:fim])
            letras.append(-1)
            p = fim
        else:
            letras.append(codigos[p])
            p += 1
    return letras, achados


def mesmo_texto(codigos: list[int], ingles: str) -> bool:
    """Dos comandos {…}, só a posição é comparada."""
    b = [QUEBRAS.get(s, -1 if len(s) > 1 else CHARMAP.get(s, -2)) for s in PARTES.findall(ingles.removeprefix('{TRNAME}'))]
    return comandos(codigos)[0] == b


def codificar(ingles: str, portugues: str, codigos: list[int]) -> list[int]:
    """O português em códigos; cada comando {…} é o mesmo que a ROM usa no texto em inglês."""
    tabela = dict(zip(re.findall(r'\{[^{}]*\}', ingles), comandos(codigos)[1]))
    saida = []
    for s in PARTES.findall(portugues):
        saida += tabela[s] if s[0] == '{' else [QUEBRAS[s] if s in QUEBRAS else CHARMAP[s]]
    return saida + [0xFFFF]


def montar_narc(original: bytes, arquivos_: list[bytes]) -> bytes:
    fatb = struct.unpack_from('<H', original, 12)[0]
    fntb = fatb + struct.unpack_from('<I', original, fatb + 4)[0]
    nomes = original[fntb:fntb + struct.unpack_from('<I', original, fntb + 4)[0]]
    tabela, dados = b'', bytearray()
    for a in arquivos_:
        tabela += struct.pack('<II', len(dados), len(dados) + len(a))
        dados += a + b'\xff' * (-len(a) % 4)
    corpo = original[fatb:fatb + 12] + tabela + nomes + original[fntb + len(nomes):fntb + len(nomes) + 4]
    corpo += struct.pack('<I', len(dados) + 8) + dados
    return original[:8] + struct.pack('<I', fatb + len(corpo)) + original[12:fatb] + corpo


def gerar(rom: Path, saida: Path) -> int:
    total, erros = conferir()
    if erros:
        print('\n'.join(erros))
        sys.exit('nada foi gerado: corrija os catálogos')
    original = arquivo_da_rom(rom.read_bytes(), NARC_MENSAGENS)
    bancos, fontes = abrir_narc(original), arquivos()
    if montar_narc(original, bancos) != original:
        sys.exit('o arquivo de mensagens desta ROM não tem o formato esperado')
    for caminho in sorted(CATALOGOS.glob('*.txt')):
        numero = int(caminho.stem)
        ingles = ler_ingles(fontes[numero])
        semente, textos = ler_banco(bancos[numero])
        if montar_banco(semente, textos) != bancos[numero][:4 + 8 * len(textos) + 2 * sum(map(len, textos))]:
            sys.exit(f'{numero:04d}: formato inesperado na ROM')
        for i, (_, _, texto) in ler_catalogo(caminho)[1].items():
            if not mesmo_texto(abrir_texto(textos[i]), ingles[i]):
                sys.exit(f'{numero:04d} [{i}]: o inglês da ROM não é o da decompilação')
            textos[i] = codificar(ingles[i], texto, textos[i])
        bancos[numero] = montar_banco(semente, textos)
    saida.write_bytes(montar_narc(original, bancos))
    print(f'{saida}: {total} textos em português, {saida.stat().st_size} bytes (a ROM tem {len(original)})')
    return 0


def conferir_rom(caminho: Path) -> int:
    bancos = abrir_narc(arquivo_da_rom(caminho.read_bytes(), NARC_MENSAGENS))
    fontes = arquivos()
    print(f'{len(bancos)} arquivos de mensagens na ROM, {len(fontes)} na decompilação')
    iguais, sem_ingles, diferentes = 0, 0, []
    for numero, banco in enumerate(bancos):
        rom = [abrir_texto(t) for t in ler_banco(banco)[1]]
        if numero not in fontes:
            print(f'{numero:04d}: sem .gmm; {len(rom)} textos não comparados')
            continue
        gmm = ler_ingles(fontes[numero])
        if len(rom) != len(gmm):
            diferentes.append(f'{numero:04d}: {len(rom)} textos na ROM, {len(gmm)} na decompilação')
            continue
        for i, codigos in enumerate(rom):
            if not gmm[i] and codigos:      # sobras em japonês, que o jogo não usa
                sem_ingles += 1
            elif mesmo_texto(codigos, gmm[i]):
                iguais += 1
            else:
                diferentes.append(f'{numero:04d} [{i}] {gmm[i][:70]!r}')
    print(f'{iguais} textos iguais, {len(diferentes)} diferentes, {sem_ingles} sem inglês na decompilação')
    print('\n'.join(diferentes[:40]))
    return 1 if diferentes else 0


def main() -> int:
    for saida in (sys.stdout, sys.stderr):
        saida.reconfigure(encoding='utf-8')
    p = argparse.ArgumentParser(description='Textos do jogo em português do Brasil.')
    modo = p.add_mutually_exclusive_group(required=True)
    modo.add_argument('--check', action='store_true', help='confere os catálogos')
    modo.add_argument('--status', action='store_true', help='mostra o progresso')
    modo.add_argument('--show', type=int, metavar='NUMERO', help='lista os textos de um arquivo de mensagens')
    modo.add_argument('--rom', type=Path, help='compara os textos da ROM com os da decompilação')
    modo.add_argument('--gerar', type=Path, metavar='ROM', help='grava os textos da ROM com os catálogos aplicados')
    p.add_argument('--saida', type=Path, default=Path('textos_pt.narc'), help='com --gerar, o arquivo a gravar')
    p.add_argument('--faltam', action='store_true', help='com --show, só os textos sem tradução')
    a = p.parse_args()
    if a.status:
        mostrar_progresso()
    elif a.show is not None:
        if a.show not in arquivos():
            sys.exit(f'não existe o arquivo de mensagens {a.show}')
        mostrar(a.show, a.faltam)
    elif a.gerar:
        return gerar(a.gerar, a.saida)
    elif a.rom:
        return conferir_rom(a.rom)
    else:
        total, erros = conferir()
        print('\n'.join(erros))
        print(f'{total} textos conferidos, {len(erros)} erros')
        return 1 if erros else 0
    return 0


if __name__ == '__main__':
    sys.exit(main())
