#!/usr/bin/env python3
"""Confere se nada do jogo, nem dado pessoal, vai junto antes de publicar.

    python tools/auditoria.py                       # os arquivos do projeto que o Git envia
    python tools/auditoria.py --historico           # também tudo o que já esteve nos commits
    python tools/auditoria.py --rom rom/JOGO.nds    # também procura trechos da sua ROM
    python tools/auditoria.py PASTA pacote.zip HGSS-Remix-Instalador.exe

Recusa: ROM, save, jogo pronto e arquivos gerados, pelo nome e pelo conteúdo; gráficos do jogo (formatos do DS);
imagem, som ou binário sem origem anotada em auditoria.toml; arquivo grande; falas do jogo em inglês; caminhos do PC,
e-mails e senhas. As falas em inglês só são procuradas depois de tools/baixar_base.py.

Não reconhece um desenho do jogo refeito em PNG: por isso toda imagem precisa da origem anotada, conferida por uma pessoa.
Termina com código 1 se achar algo."""
import argparse
import array
import io
import re
import subprocess
import sys
import tomllib
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
LISTA = Path(__file__).with_suffix('.toml')
GRANDE = 1024 * 1024
PROIBIDOS = set('''.nds .srl .dsi .ids .narc .sav .dsv .duc .sps .gci .3dsx .3ds .cci .cia .cxi .cfa .elf .axf .smdh .icn .bnr
                   .gba .sdat .sseq .swar .sbnk .strm .nclr .ncgr .nscr .ncer .nanr .nsbmd .nsbtx .nsbca .bin .o .a .pyc .log .gmm
                   .pk4 .pk5 .pk6 .pk7 .pkm'''.split())
NOMES_PROIBIDOS = re.compile(r'(^|/)(__pycache__|\.claude|roms?|cartoes)/|\.sav\.|(^|/)(id_rsa|\.env)$', re.I)
MIDIA = set('.png .jpg .jpeg .webp .gif .bmp .ico .tga .wav .ogg .mp3 .flac .mid .bcwav .bcstm .ttf .otf .woff .woff2 .mp4 .webm .pdf'.split())
LOGO_NINTENDO = bytes.fromhex('24FFAE51699AA2213D84820A84E409AD')
# Começo de arquivo -> o que é
MAGICOS = {b'NARC': 'pacote NARC do jogo', b'RGCN': 'gráfico do DS', b'RLCN': 'cores do DS', b'RCSN': 'tela do DS', b'RECN': 'células do DS',
           b'RNAN': 'animação do DS', b'BMD0': 'modelo 3D do DS', b'BTX0': 'textura do DS', b'BCA0': 'animação 3D do DS', b'SDAT': 'sons do DS',
           b'SSEQ': 'música do DS', b'SWAR': 'sons do DS', b'STRM': 'música do DS', b'3DSX': 'jogo do 3DS (3dsx)', b'SMDH': 'ícone de jogo do 3DS',
           b'\x7fELF': 'programa compilado', b'\x20\x20\0\0': 'instalador do 3DS (cia)'}
PESSOAL = [(re.compile(rb'(?<![\w/])[A-Za-z]:[\\/]{1,2}Users[\\/]{1,2}(?!Public\b|[<%$*{])([\w.-]+)', re.I), 'caminho de um PC'),
           (re.compile(rb'(?<![\w.])/home/([a-z_][\w-]*)/'), 'caminho de um PC'),
           (re.compile(rb'gh[pousr]_[A-Za-z0-9]{36}|github_pat_\w{40,}|sk-ant-[\w-]{20,}|AKIA[0-9A-Z]{16}|xox[baprs]-[\w-]{10,}'), 'senha ou chave de acesso'),
           (re.compile(rb'-----BEGIN [A-Z ]*PRIVATE KEY-----'), 'chave privada'),
           (re.compile(rb'(?<![\w.+-])[\w.+-]+@[\w-]+(?:\.[\w-]+)*\.(?:com|net|org|br|io|dev|me|gov|edu)\b', re.I), 'e-mail')]
EMAIL_LIVRE = re.compile(rb'@users\.noreply\.github\.com$|^noreply@|@example\.(com|org)$|^git@github\.com$', re.I)


class Auditoria:
    def __init__(self, lista: Path = LISTA, ingles: Path = RAIZ / 'files/msgdata/msg'):
        dados = tomllib.loads(lista.read_text(encoding='utf-8')) if lista.exists() else {}
        self.origem, self.livres = dados.get('origem', {}), dados.get('livres', {})
        self.achados: list[tuple[str, str]] = []
        self.usadas: set[str] = set()
        self.vistos, self.binarios = 0, []
        self.falas = self.ler_falas(ingles)

    def achou(self, nome: str, motivo: str) -> None:
        self.achados.append((nome, motivo))

    @staticmethod
    def ler_falas(pasta: Path) -> set[str]:
        """Linhas de fala do jogo com 32 letras ou mais e pelo menos 5 palavras."""
        falas = set()
        for p in pasta.glob('msg_*.gmm'):
            for texto in re.findall(r'<language name="English">([^<]*)</language>', p.read_text(encoding='utf-8')):
                for linha in re.split(r'\\[nrf]|\n|\{[^}]*\}', texto):
                    linha = simples(linha)
                    if len(linha) >= 32 and linha.count(' ') >= 4:
                        falas.add(linha)
        return falas

    def arquivo(self, nome: str, dados: bytes, regra: str | None = None, dentro: int = 0) -> None:
        """regra: nome usado na lista de origens (o mesmo do projeto)."""
        regra, self.vistos = regra or nome, self.vistos + 1
        fim = Path(regra).suffix.lower()  # o nome pode trazer “(histórico ...)” no fim
        proibido = fim in PROIBIDOS or NOMES_PROIBIDOS.search(regra.replace('\\', '/'))
        if proibido:
            self.achou(nome, 'tipo de arquivo que nunca pode ser enviado')
        tipo = MAGICOS.get(dados[:4])
        if dados[0xC0:0xD0] == LOGO_NINTENDO or dados[4:0x14] == LOGO_NINTENDO:
            tipo = 'ROM'
        elif dados[0x100:0x104] in (b'NCCH', b'NCSD'):
            tipo = 'jogo do 3DS'
        if tipo:
            self.achou(nome, f'conteúdo proibido: {tipo}')
        try:
            texto = None if b'\0' in dados else dados.decode('utf-8')
        except UnicodeDecodeError:
            texto = None
        if not tipo and texto is None and len(dados) in (0x40000, 0x80000, 0x10007A, 0x8007A):
            self.achou(nome, 'tem o tamanho exato de um save de DS')
        if len(dados) > GRANDE and regra not in self.origem:
            self.achou(nome, f'maior que 1 MB ({len(dados) / GRANDE:.1f} MB) e sem origem em auditoria.toml')
        elif regra in self.origem:
            self.usadas.add(regra)
        elif not proibido and not tipo and not dados[:2] == b'PK' and (fim in MIDIA or (texto is None and dados)):
            self.achou(nome, 'imagem, som ou binário sem origem em auditoria.toml')
        if texto is None:
            self.binarios.append((nome, dados))
        for padrao, motivo in PESSOAL:
            for m in padrao.finditer(dados) if texto is not None or motivo != 'e-mail' else ():
                if motivo == 'e-mail' and EMAIL_LIVRE.search(m[0]) or m[0].decode('latin-1') in self.livres.get(regra, []):
                    continue
                self.achou(nome, f'{motivo}, na linha {dados.count(10, 0, m.start()) + 1}' if texto is not None else motivo)
                break
        if texto is not None and self.falas:
            copias = [l for l in {simples(x) for x in re.split(r'\\[nrf]|["\n|<>]', texto)} if l in self.falas]
            if copias:
                self.achou(nome, f'{len(copias)} linha(s) de fala do jogo em inglês')
        if dados[:2] == b'PK' and dentro < 3:
            try:
                with zipfile.ZipFile(io.BytesIO(dados)) as z:
                    for i in z.infolist():
                        if not i.is_dir():
                            self.arquivo(f'{nome}!{i.filename}', z.read(i), dentro=dentro + 1)
            except (zipfile.BadZipFile, RuntimeError, NotImplementedError):
                self.achou(nome, 'zip com defeito ou com senha: não deu para olhar dentro')

    def rom(self, rom: bytes) -> None:
        """Trechos de 64 bytes iguais aos da ROM nos arquivos que não são texto."""
        palavras = array.array('Q', rom[:len(rom) // 8 * 8])
        TRECHO = 8
        for nome, dados in self.binarios:
            for ini in range(0, len(dados), GRANDE):
                parte = dados[ini:ini + GRANDE + 64]
                # a ROM é lida de 8 em 8 bytes; o arquivo, a partir de cada um dos 8 deslocamentos
                janelas = [array.array('Q', parte[d:d + (len(parte) - d) // 8 * 8]) for d in range(min(8, len(parte)))]
                iguais = {v for j in janelas for v in j}.intersection(palavras)
                achado = None
                for d, j in enumerate(janelas):
                    seguidas = 0
                    for k, v in enumerate(j):
                        seguidas = seguidas + 1 if v in iguais else 0
                        if seguidas >= TRECHO:
                            pedaco = parte[d + (k - TRECHO + 1) * 8:d + (k + 1) * 8]
                            if len(set(pedaco)) >= 16 and pedaco in rom:
                                achado = ini + d + (k - TRECHO + 1) * 8
                                break
                    if achado is not None:
                        break
                if achado is not None:
                    self.achou(nome, f'trecho igual ao da ROM no byte {achado}')
                    break


def simples(linha: str) -> str:
    """Sem diferença de aspas, caixa ou espaços, para comparar as falas."""
    linha = linha.replace('’', "'").replace('‘', "'").replace('“', '').replace('”', '').replace('…', '...')
    return re.sub(r'\s+', ' ', linha).strip().lower()


def git(*args: str, pasta: Path = RAIZ, entrada: bytes | None = None) -> bytes:
    return subprocess.run(['git', '-C', str(pasta), *args], check=True, capture_output=True, input=entrada).stdout


def do_projeto(a: Auditoria, pasta: Path = RAIZ) -> None:
    """O que o Git envia: o conteúdo guardado no índice. Os não rastreados também, se não estiverem no .gitignore."""
    indice = [l.split(b'\t', 1) for l in git('ls-files', '-s', '-z', pasta=pasta).split(b'\0') if l]
    nomes = [n.decode() for _, n in indice]
    for nome, dados in zip(nomes, conteudos([i.split()[1] for i, _ in indice], pasta)):
        a.arquivo(nome, dados)
        atual = pasta / nome
        if atual.is_file() and atual.read_bytes().replace(b'\r\n', b'\n') != dados.replace(b'\r\n', b'\n'):
            a.arquivo(f'{nome} (alterado)', atual.read_bytes(), nome)
    for nome in filter(None, git('ls-files', '-o', '--exclude-standard', '-z', pasta=pasta).decode().split('\0')):
        a.arquivo(nome, (pasta / nome).read_bytes())


def conteudos(ids: list[bytes], pasta: Path):
    saida, p = git('cat-file', '--batch', pasta=pasta, entrada=b'\n'.join(ids) + b'\n') if ids else b'', 0
    for _ in ids:
        fim = saida.index(b'\n', p)
        tam = int(saida[p:fim].split()[2])
        yield saida[fim + 1:fim + 1 + tam]
        p = fim + 2 + tam


def do_historico(a: Auditoria, pasta: Path = RAIZ) -> None:
    """Todo arquivo que já esteve em algum commit dos ramos e marcas, e o e-mail dos autores."""
    objetos = [l.split(b' ', 1) for l in git('rev-list', '--objects', '--all', pasta=pasta).splitlines() if b' ' in l]
    tipos = git('cat-file', '--batch-check=%(objecttype)', pasta=pasta, entrada=b'\n'.join(o[0] for o in objetos) + b'\n').split() if objetos else []
    objetos = [o for o, t in zip(objetos, tipos) if t == b'blob']
    for (i, nome), dados in zip(objetos, conteudos([o[0] for o in objetos], pasta)):
        a.arquivo(f'{nome.decode()} (histórico {i[:7].decode()})', dados, nome.decode())
    emails = set(git('log', '--all', '--format=%ae%n%ce', pasta=pasta).split())
    if any(not EMAIL_LIVRE.search(e) for e in emails):
        a.achou('autores dos commits', 'há commit com e-mail que não é o oculto do GitHub')


def main() -> int:
    sys.stdout.reconfigure(encoding='utf-8')
    p = argparse.ArgumentParser(description='Confere se nada do jogo vai junto antes de publicar.')
    p.add_argument('caminhos', nargs='*', type=Path, help='pastas, zips ou o .exe; sem nada, os arquivos do projeto')
    p.add_argument('--historico', action='store_true', help='olha também os commits antigos')
    p.add_argument('--rom', type=Path, help='a sua ROM, para procurar trechos dela')
    op = p.parse_args()
    a = Auditoria()
    for c in op.caminhos:
        if not c.exists():
            p.error(f'não achei {c}')
        for f in sorted(x for x in c.rglob('*') if x.is_file() and '.git' not in x.parts) if c.is_dir() else [c]:
            real = f.resolve()
            regra = real.relative_to(RAIZ).as_posix() if real.is_relative_to(RAIZ) else f.name
            a.arquivo(f.as_posix(), f.read_bytes(), regra)
    if not op.caminhos:
        do_projeto(a)
    if op.historico:
        do_historico(a)
    if op.rom:
        a.rom(op.rom.read_bytes())
    for nome, motivo in a.achados:
        print(f'RECUSADO  {nome}: {motivo}')
    if not op.caminhos:
        for nome in sorted(set(a.origem) - a.usadas):
            print(f'aviso: {nome} está em auditoria.toml, mas não existe mais')
    if not a.falas:
        print('aviso: falas em inglês não conferidas; rode antes python tools/baixar_base.py')
    if not op.rom:
        print('aviso: trechos da ROM não conferidos; use --rom')
    print(f'{a.vistos} arquivos conferidos, {len(a.achados)} recusados')
    return 1 if a.achados else 0


if __name__ == '__main__':
    raise SystemExit(main())
