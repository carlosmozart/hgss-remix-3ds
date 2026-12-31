"""Instalador do HGSS Remix: uma janela que pede a ROM, monta o jogo e separa os arquivos do cartao SD.

    python instalador.py                              abre a janela
    python instalador.py --sem-janela ROM [SAIDA]     o mesmo, no terminal

Nao traz ROM, codigo do jogo nem jogo pronto: a montagem acontece no Ubuntu (WSL2) deste computador, com a
ROM da pessoa. So usa a biblioteca padrao do Python. Ideias do montador do port (unowncollectables, GPL-3.0)."""
import base64
import ctypes
import datetime
import hashlib
import os
import queue
import re
import shutil
import string
import subprocess
import sys
import threading
import time
import webbrowser
import winreg
from pathlib import Path

VERSAO = '0.0.2'
SITE = 'https://carlosmozart.github.io/hgss-remix-3ds/'
PROBLEMAS = 'https://github.com/carlosmozart/hgss-remix-3ds/issues'
# codigo no cabecalho da ROM -> nome, comeco dos nomes de arquivo e SHA-1 da copia perfeita
VERSOES = {'IPGE': ('SoulSilver', 'soulsilver', 'f8dc38ea20c17541a43b58c5e6d18c1732c7e582'),
           'IPKE': ('HeartGold', 'heartgold', '4fcded0e2713dc03929845de631d0932ea2b5a37')}
ROM_TAMANHO = 134217728
AQUI = Path(getattr(sys, '_MEIPASS', Path(__file__).resolve().parent))
PADRAO = Path.home() / 'HGSS Remix'
# As distribuicoes que ja existiam quando o instalador instalou o Ubuntu: so uma que nao esteja aqui pode ser apagada inteira.
MARCA = Path(os.environ.get('LOCALAPPDATA') or Path.home()) / 'HGSS Remix' / 'ubuntu.txt'
SEM_JANELA = getattr(subprocess, 'CREATE_NO_WINDOW', 0)
JOGO = ('textos_pt.narc', 'zukan_pt.narc', 'imagens_pt.bin')  # mais o .3dsx, que muda de nome com a versao
LINHAS = 13600  # tamanho do registro de uma montagem completa: serve so para a barra andar
MEMORIA_MINIMA = 17  # GB, somando a memoria e a troca do Ubuntu


class Falha(Exception):
    """Erro com uma explicacao para quem usa."""


class Cancelado(Exception):
    pass


ERROS = [
    (r'cc1\S*: out of memory|virtual memory exhausted|Killed\s+signal|cc1\S*: Killed|: Killed$',
     'Faltou memória para montar. Feche outros programas e tente de novo. Se repetir, aceite o ajuste de memória que o '
     'instalador oferece.'),
    (r'No space left on device', 'O disco encheu. Libere uns 20 GB e tente de novo.'),
    (r'Could not resolve host|Temporary failure in name resolution|unable to access .https|Failed to fetch|Connection timed out',
     'A internet falhou durante um download. Confira a conexão e tente de novo: o que já foi baixado não se perde.'),
    (r'Function not implemented|esta em WSL 1',
     'O Ubuntu está na versão antiga do WSL. No PowerShell, rode "wsl --update" e depois "wsl --set-version Ubuntu 2".'),
    (r'0x80370102|0x80370114|HCS_E_|Virtual Machine Platform|irtualiza',
     'O Windows não conseguiu iniciar o Ubuntu: a virtualização está desligada. Ligue "Intel VT-x" ou "AMD SVM" na BIOS do PC.'),
    (r'Could not get lock|dpkg was interrupted', 'O Ubuntu está instalando outra coisa. Espere alguns minutos e tente de novo.'),
]


def explica(texto):
    for padrao, frase in ERROS:
        if re.search(padrao, texto, re.M | re.I):
            return frase
    achou = re.findall(r'^ERRO: (.+)$', texto, re.M)
    if achou:
        return 'A montagem parou: ' + achou[-1]
    return 'A montagem parou por um motivo que não reconheci. Use "Copiar registro" e me mande o texto.'


# --- conferencias

def versao_da_rom(caminho):
    """(nome, comeco dos nomes de arquivo, SHA-1), ou None se nao for uma das duas americanas."""
    try:
        with open(caminho, 'rb') as f:
            return VERSOES.get(f.read(16)[12:16].decode('ascii', 'replace'))
    except OSError:
        return None


def confere_rom(caminho):
    """None se for a ROM certa; senao, uma frase com o problema."""
    p = Path(caminho)
    try:
        if not p.is_file():
            return 'Arquivo não encontrado.'
        with open(p, 'rb') as f:
            codigo = f.read(16)[12:16].decode('ascii', 'replace')
            if codigo not in VERSOES:
                if codigo[:3] in ('IPG', 'IPK'):
                    return f'Esta {"SoulSilver" if codigo[:3] == "IPG" else "HeartGold"} é de outra região. É preciso a americana.'
                return 'Este arquivo não é a SoulSilver nem a HeartGold americana em formato .nds. Se for um .zip, extraia antes.'
            if p.stat().st_size < ROM_TAMANHO:
                return 'Esta cópia foi cortada. Faça outra pelo GodMode9, sem a opção "trim".'
            f.seek(0)
            conta = hashlib.sha1()
            while bloco := f.read(1 << 20):
                conta.update(bloco)
    except OSError as e:
        return f'Não consegui ler o arquivo: {e.strerror}.'
    if conta.hexdigest() != VERSOES[codigo][2]:
        return f'É a {VERSOES[codigo][0]} americana, mas a cópia está alterada. Faça outra direto do cartucho.'
    return None


def nota_da_rom(caminho):
    nome = (versao_da_rom(caminho) or VERSOES['IPGE'])[0]
    return f'{nome} americana, cópia perfeita.' + (' O remix ainda não foi testado com ela.' if nome == 'HeartGold' else '')


def confere_saida(pasta):
    p = Path(pasta)
    if not p.is_absolute() or str(p).startswith('\\\\'):
        return 'Escolha uma pasta deste computador, não da rede.'
    if ctypes.windll.kernel32.GetDriveTypeW(p.anchor) != 3:
        return 'Escolha uma pasta no disco do computador. O cartão SD tem o seu próprio campo.'
    return None


def cartoes():
    """Unidades removiveis com a pasta "Nintendo 3DS"."""
    k = ctypes.windll.kernel32
    achou = []
    for i, letra in enumerate(string.ascii_uppercase):
        raiz = letra + ':\\'
        if k.GetLogicalDrives() >> i & 1 and letra not in 'AB' and k.GetDriveTypeW(raiz) == 2 and os.path.isdir(raiz + 'Nintendo 3DS'):
            achou.append(raiz)
    return achou


def limpa_linha(crua):
    """Uma linha do Ubuntu sem os codigos de cor do terminal."""
    linha = crua.replace(b'\0', b'').decode('utf-8', 'replace').rstrip()
    return re.sub(r'\x1b\[[0-9;?]*[A-Za-z]', '', linha.rsplit('\r', 1)[-1])


def limpa_nome(texto):
    """Tira o nome da pasta do usuario do registro, que as pessoas vao mandar para outras."""
    nome = Path.home().name
    texto = re.sub(r'(?i)([\\/]users[\\/])' + re.escape(nome), r'\1voce', texto)
    texto = re.sub(r'(?m)^usuario=\S+', 'usuario=voce', texto)
    return re.sub(r'(/home/)[^/\s\'":]+', r'\1voce', texto)


# --- Ubuntu

def _roda(args, entrada=None, tempo=120):
    r = subprocess.run(args, input=entrada, capture_output=True, timeout=tempo, creationflags=SEM_JANELA)
    return r.returncode, (r.stdout + r.stderr).replace(b'\0', b'').decode('utf-8', 'replace')


def distribuicao():
    """('ok', nome) | ('falta', '') | ('antiga', nome) | ('parada', o que o Windows disse)."""
    try:
        codigo, texto = _roda(['wsl.exe', '-l', '-v'], tempo=60)
    except (OSError, subprocess.TimeoutExpired):
        return 'falta', ''
    lista = {}
    for linha in texto.splitlines():
        m = re.match(r'[\s*]*(Ubuntu\S*)\s+.*\s([12])\s*$', linha)
        if m:
            lista[m[1]] = m[2]
    if codigo or not lista:
        return 'falta', ''
    nome = 'Ubuntu-24.04' if 'Ubuntu-24.04' in lista else sorted(lista)[-1]
    if lista[nome] == '1':
        return 'antiga', nome
    codigo, texto = _roda(['wsl.exe', '-d', nome, '-u', 'root', '-e', 'true'], tempo=180)
    return ('ok', nome) if codigo == 0 else ('parada', texto.strip()[:300])


def registradas():
    """{nome: (codigo unico, disco virtual)} do que o WSL tem neste PC, lido do registro do Windows."""
    achou = {}
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Software\Microsoft\Windows\CurrentVersion\Lxss') as raiz:
            for i in range(winreg.QueryInfoKey(raiz)[0]):
                codigo = winreg.EnumKey(raiz, i)
                try:
                    with winreg.OpenKey(raiz, codigo) as k:
                        pasta = winreg.QueryValueEx(k, 'BasePath')[0].removeprefix('\\\\?\\')
                        achou[winreg.QueryValueEx(k, 'DistributionName')[0]] = codigo, Path(pasta) / 'ext4.vhdx'
                except OSError:
                    continue
    except OSError:
        pass
    return achou


def anota_antes():
    """Guarda o que ja existia. Se ja houver uma marca, fica a mais antiga somada a atual, para nunca faltar ninguem."""
    antes = {c for c, _ in registradas().values()}
    if MARCA.is_file():
        antes |= set(MARCA.read_text(encoding='ascii').split()[1:])
    MARCA.parent.mkdir(parents=True, exist_ok=True)
    MARCA.write_text('\n'.join(['hgss-remix', *sorted(antes)]), encoding='ascii')


def e_nosso(nome):
    """True se o Ubuntu apareceu depois que o instalador pediu a instalacao."""
    try:
        marca = MARCA.read_text(encoding='ascii').split()
    except OSError:
        return False
    achou = registradas().get(nome)
    return bool(achou) and marca[:1] == ['hgss-remix'] and achou[0] not in marca[1:]


def instala_ubuntu():
    """Uma janela do Windows com permissao de administrador: atualiza o WSL e instala o Ubuntu."""
    dentro = ('wsl --update; wsl --install -d Ubuntu-24.04; if ($LASTEXITCODE -ne 0) { wsl --install -d Ubuntu }; exit $LASTEXITCODE')
    cod = base64.b64encode(dentro.encode('utf-16-le')).decode()
    codigo, texto = _roda(['powershell', '-NoProfile', '-Command',
                           "try { $p = Start-Process powershell -ArgumentList '-NoProfile','-EncodedCommand','" + cod +
                           "' -Verb RunAs -Wait -PassThru; exit $p.ExitCode } catch { exit 99 }"], tempo=3600)
    if codigo:
        raise Falha('A instalação do Ubuntu não terminou. Se você recusou a permissão, clique em Montar o jogo e aceite. '
                    'Se não, atualize o Windows e tente de novo.')


def memoria_do_pc():
    class Estado(ctypes.Structure):
        _fields_ = [('tamanho', ctypes.c_ulong), ('uso', ctypes.c_ulong)] + [(f'v{i}', ctypes.c_ulonglong) for i in range(7)]
    e = Estado()
    e.tamanho = ctypes.sizeof(e)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(e))
    return round(e.v0 / 2 ** 30)


def ajuste_de_memoria(pc):
    return ('6GB', '20GB') if pc <= 9 else ('12GB', '16GB')


class Montagem:
    """O trabalho todo, sem janela. diz(texto), etapa(nome, fracao) e pergunta(titulo, texto) -> bool vem de fora."""

    def __init__(self, rom, saida, cartao, diz, etapa, pergunta):
        self.rom, self.saida, self.cartao = Path(rom), Path(saida), cartao
        self._diz, self.etapa, self.pergunta = diz, etapa, pergunta
        self.parar = threading.Event()
        self.registro = []
        self.ubuntu = self.usuario = ''
        self.base = (versao_da_rom(self.rom) or VERSOES['IPGE'])[1]
        self.jogo = self.base + '3ds'

    def diz(self, texto):
        self.registro.append(texto)
        self._diz(texto)

    def _wsl(self, usuario, *args):
        return ['wsl.exe', '-d', self.ubuntu, '-u', usuario, '--cd', '~', '-e', *args]

    def _passo(self, usuario, *args, de=0., ate=0., linhas=0):
        """Roda montar.sh e devolve a saida. Com linhas, a barra anda de `de` ate `ate`."""
        if self.parar.is_set():
            raise Cancelado
        p = subprocess.Popen(self._wsl(usuario, 'bash', 'hgss-remix/montar.sh', *args), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, creationflags=SEM_JANELA)
        texto = []
        for i, crua in enumerate(iter(p.stdout.readline, b'')):
            linha = limpa_linha(crua)
            if not linha:
                continue
            texto.append(linha)
            self.diz(linha)
            if linhas and i % 40 == 0:
                self.etapa(None, de + (ate - de) * min(1, i / linhas))
        codigo = p.wait()
        if self.parar.is_set():
            raise Cancelado
        if codigo:
            raise Falha(explica('\n'.join(texto[-400:])))
        return '\n'.join(texto)

    def cancela(self):
        self.parar.set()
        if self.ubuntu:
            try:
                _roda(self._wsl('root', 'bash', 'hgss-remix/montar.sh', 'parar'), tempo=30)
            except (OSError, subprocess.TimeoutExpired):
                pass

    def _manda(self, usuario, arquivo, dados):
        codigo, texto = _roda(self._wsl(usuario, 'bash', '-c', f'mkdir -p ~/hgss-remix && cat > ~/hgss-remix/{arquivo}'), dados)
        if codigo:
            raise Falha('Não consegui escrever no Ubuntu: ' + texto[:200])

    def _prepara_ubuntu(self):
        estado, nome = distribuicao()
        if estado == 'falta':
            if not self.pergunta('Instalar o Ubuntu', 'O jogo é montado pelo Ubuntu, um sistema gratuito que roda dentro do Windows. Ele ainda '
                                 'não está neste PC.\n\nPosso instalar agora? O Windows vai pedir permissão, e talvez seja preciso reiniciar. '
                                 'Se aparecer uma janela preta pedindo um usuário e uma senha, crie os dois e anote.'):
                raise Cancelado
            self.etapa('Instalando o Ubuntu', .01)
            anota_antes()
            instala_ubuntu()
            estado, nome = distribuicao()
            if estado == 'falta':
                raise Falha('Falta reiniciar o PC para terminar a instalação do Ubuntu. Depois, abra o instalador e clique em Montar o jogo.')
        if estado == 'antiga':
            raise Falha(f'O {nome} está na versão antiga do WSL. No PowerShell, rode "wsl --update" e depois "wsl --set-version {nome} 2".')
        if estado == 'parada':
            self.diz(nome)
            raise Falha('O Windows não conseguiu iniciar o Ubuntu. Reinicie o PC e tente de novo. Se repetir, ligue a virtualização '
                        '("Intel VT-x" ou "AMD SVM") na BIOS.')
        self.ubuntu = nome
        self.diz('Ubuntu: ' + nome)
        script = (AQUI / 'montar.sh').read_bytes().replace(b'\r\n', b'\n')
        self._manda('root', 'montar.sh', script)
        self.usuario = re.search(r'^usuario=(\S+)$', self._passo('root', 'base'), re.M)[1]
        self._manda(self.usuario, 'montar.sh', script)
        self._memoria()

    def _memoria(self):
        info = dict(re.findall(r'^(\w+)=(\S+)$', self._passo(self.usuario, 'situacao'), re.M))
        if int(info['livre']) < 15:
            raise Falha('Há pouco espaço no disco do Ubuntu. Libere uns 20 GB e tente de novo.')
        if int(info['memoria']) >= MEMORIA_MINIMA:
            return
        memoria, troca = ajuste_de_memoria(memoria_do_pc())
        arquivo = Path.home() / '.wslconfig'
        if arquivo.exists():
            self.pergunta('Pouca memória', f'O Ubuntu tem pouca memória, e um arquivo muito grande pode falhar ao compilar.\n\nVocê já tem um arquivo '
                          f'.wslconfig, então não mexo nele. Se a montagem falhar, coloque nele memory={memoria} e swap={troca}, na parte '
                          f'[wsl2], e reinicie o PC.\n\nContinuar?') or self._desiste()
            return
        if not self.pergunta('Ajustar a memória', f'O Ubuntu tem pouca memória para montar o jogo.\n\nPosso criar o arquivo .wslconfig na sua pasta de '
                             f'usuário, com memory={memoria} e swap={troca}? A troca usa espaço do disco enquanto o Ubuntu está aberto. O '
                             f'Ubuntu será reiniciado: feche antes o que estiver usando nele ou no Docker.\n\nSe você disser não, tento assim mesmo.'):
            return
        arquivo.write_text(f'[wsl2]\nmemory={memoria}\nswap={troca}\n', encoding='ascii')
        _roda(['wsl.exe', '--shutdown'], tempo=120)
        time.sleep(8)  # o Windows so rele o arquivo depois que o Ubuntu para por completo

    def _desiste(self):
        raise Cancelado

    def _separa(self, bruto):
        """Monta a pasta que vai para a raiz do cartao."""
        raiz = self.saida / 'cartao SD'
        pasta = raiz / '3ds' / self.jogo
        pasta.mkdir(parents=True, exist_ok=True)
        for nome in (self.jogo + '.3dsx', *JOGO):
            if not (bruto / nome).is_file() or not (bruto / nome).stat().st_size:
                raise Falha(f'A montagem terminou sem o arquivo {nome}. Use "Copiar registro" e me mande o texto.')
            shutil.move(bruto / nome, pasta / nome)
        cia = self.jogo + '.cia'
        if (bruto / cia).is_file():
            (raiz / 'cias').mkdir(exist_ok=True)
            shutil.move(bruto / cia, raiz / 'cias' / cia)
        shutil.rmtree(bruto, ignore_errors=True)
        shutil.copyfile(AQUI / 'LEIA-ME.txt', self.saida / 'LEIA-ME.txt')
        return raiz

    def _copia(self, raiz):
        """Copia para o cartao. O save nunca e trocado; antes, guarda uma copia dele no PC."""
        destino = Path(self.cartao)
        if not (destino / 'Nintendo 3DS').is_dir():
            raise Falha('O jogo está pronto no PC, mas não encontrei mais o cartão SD. Copie o conteúdo da pasta "cartao SD" para ele.')
        antes = destino / '3ds' / self.jogo
        saves = [p for p in antes.glob(self.base + '.sav*') if p.is_file()] if antes.is_dir() else []
        if saves:
            guarda = self.saida / 'copias do save' / datetime.datetime.now().strftime('%Y-%m-%d %Hh%Mm%S')
            guarda.mkdir(parents=True)
            for p in saves:
                shutil.copy2(p, guarda / p.name)
            self.diz(f'Cópia do save guardada em {guarda}')
        # A outra versao pode estar na mesma pasta do PC: so vai a que acabou de ser montada.
        arquivos = [p for p in raiz.rglob('*') if p.is_file() and (self.jogo in p.relative_to(raiz).parts or p.name == self.jogo + '.cia')]
        # A ROM so vai se ainda nao estiver la, do mesmo tamanho.
        arquivos = [p for p in arquivos if not (p.name == self.base + '.nds' and (destino / p.relative_to(raiz)).is_file()
                                                and (destino / p.relative_to(raiz)).stat().st_size == p.stat().st_size)]
        if shutil.disk_usage(destino).free < sum(p.stat().st_size for p in arquivos) + (64 << 20):
            raise Falha('O jogo está pronto no PC, mas o cartão SD não tem espaço. Libere uns 300 MB nele.')
        try:
            for p in arquivos:
                para = destino / p.relative_to(raiz)
                para.parent.mkdir(parents=True, exist_ok=True)
                self.diz(f'Copiando {p.name}')
                shutil.copyfile(p, para)
                if para.stat().st_size != p.stat().st_size:
                    raise OSError
        except OSError:
            raise Falha('O jogo está pronto no PC, mas a cópia para o cartão falhou. Confira a trava do cartão ou copie a pasta '
                        '"cartao SD" à mão.') from None

    def roda(self):
        """Faz tudo e devolve a pasta pronta."""
        inicio = time.time()
        # 0x80000001: o PC nao dorme enquanto monta.
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
        try:
            self.etapa('Conferindo a ROM', 0)
            problema = confere_rom(self.rom) or confere_saida(self.saida)
            if problema:
                raise Falha(problema)
            if shutil.disk_usage(self.saida.anchor).free < 1 << 30:
                raise Falha('Falta espaço na pasta do jogo. Libere pelo menos 1 GB nesse disco.')
            # A ROM vai para a pasta do cartao antes: o Ubuntu nem sempre enxerga pendrives.
            final = self.saida / 'cartao SD' / '3ds' / self.jogo / (self.base + '.nds')
            final.parent.mkdir(parents=True, exist_ok=True)
            if final.resolve() != self.rom.resolve() and (not final.is_file() or confere_rom(final)):
                shutil.copyfile(self.rom, final)
            self.etapa('Preparando o Ubuntu', .01)
            self._prepara_ubuntu()
            self.etapa('Baixando o remix', .03)
            self._passo(self.usuario, 'projeto')
            self.etapa('Instalando as ferramentas (só na primeira vez)', .06)
            self._passo('root', 'ferramentas', self.usuario, de=.06, ate=.15, linhas=300)
            self.etapa('Montando o jogo (a parte mais demorada)', .15)
            bruto = self.saida / 'montagem'
            bruto.mkdir(exist_ok=True)
            self._manda(self.usuario, 'pedido.txt', f'{final}\n{bruto}\n'.encode())
            self._passo(self.usuario, 'montar', de=.15, ate=.97, linhas=LINHAS)
            self.etapa('Separando os arquivos', .97)
            raiz = self._separa(bruto)
            if self.cartao:
                self.etapa('Copiando para o cartão SD', .98)
                self._copia(raiz)
            self.etapa('Pronto', 1)
            self.diz(f'Pronto em {round((time.time() - inicio) / 60)} minutos.')
            return raiz
        except (OSError, subprocess.SubprocessError) as e:
            raise Falha(f'O Windows recusou uma operação: {e}') from e
        finally:
            ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)
            try:
                self.saida.mkdir(parents=True, exist_ok=True)
                (self.saida / 'registro.txt').write_text(self.texto_do_registro(), encoding='utf-8')
            except OSError:
                pass

    def texto_do_registro(self):
        return limpa_nome(f'Instalador {VERSAO}, Windows {sys.getwindowsversion().build}, {memoria_do_pc()} GB\n' + '\n'.join(self.registro))


def tamanho(mb):
    return f'{mb / 1024:.1f} GB'.replace('.', ',') if mb >= 1024 else f'{mb} MB'


class Limpeza(Montagem):
    """Apaga o que a montagem deixou no Ubuntu. A pasta do jogo e o cartao nao sao tocados. roda() devolve a frase final."""

    def __init__(self, diz, etapa, pergunta):
        super().__init__('', '', '', diz, etapa, pergunta)

    def _apaga_ubuntu(self, disco):
        # Confere de novo, no ultimo instante, que e o Ubuntu do instalador.
        if not e_nosso(self.ubuntu):
            raise Falha('Este Ubuntu não foi posto pelo instalador. Nada foi apagado.')
        codigo, texto = _roda(['wsl.exe', '--unregister', self.ubuntu], tempo=300)
        if codigo or self.ubuntu in registradas() or disco.exists():
            self.diz(texto.strip()[:300])
            raise Falha('O Windows não conseguiu apagar o Ubuntu. Reinicie o PC e tente de novo.')
        MARCA.unlink(missing_ok=True)

    def roda(self):
        self.etapa('Vendo quanto dá para liberar', 0)
        try:
            estado, nome = distribuicao()
            if estado == 'falta':
                return 'Não há nada para liberar: o Ubuntu não está neste PC.'
            if estado != 'ok':
                raise Falha('O Windows não conseguiu abrir o Ubuntu. Reinicie o PC e tente de novo.')
            self.ubuntu = nome
            self._manda('root', 'montar.sh', (AQUI / 'montar.sh').read_bytes().replace(b'\r\n', b'\n'))
            info = dict(re.findall(r'^(\w+)=(\d+)$', self._passo('root', 'sobra'), re.M))
            remix, alheio = int(info['tamanho']), int(info['alheio'])
            disco = registradas().get(nome, ('', Path('?')))[1]
            if e_nosso(nome) and not alheio and disco.is_file():
                total = tamanho(disco.stat().st_size >> 20)
                if self.pergunta('Apagar o Ubuntu', f'O Ubuntu que o instalador pôs neste PC ocupa {total}. Posso apagar tudo?\n\nO jogo montado, o '
                                 'cartão SD e os seus saves não são tocados.\n\nPara montar uma versão nova do remix, o instalador vai baixar '
                                 f'tudo de novo. Se você guardou algo seu no {nome}, responda não. Isto não tem volta.'):
                    self.etapa('Apagando o Ubuntu', .5)
                    self._apaga_ubuntu(disco)
                    return f'Pronto! {total} liberados.'
                raise Cancelado
            if remix < 5:
                return 'Não há nada para liberar: a montagem não deixou arquivos no Ubuntu.'
            if not self.pergunta('Liberar espaço', f'Os arquivos da montagem ocupam {tamanho(remix)} no {nome}. Posso apagar?\n\nO jogo montado, o cartão '
                                 'SD, os seus saves e o resto do Ubuntu não são tocados. A próxima montagem vai demorar como a primeira.\n\n'
                                 'O espaço fica livre para o Ubuntu. O Windows não o recebe de volta na hora, porque o disco do Ubuntu não '
                                 'encolhe sozinho.'):
                raise Cancelado
            self.etapa('Apagando os arquivos da montagem', .5)
            self._passo('root', 'limpar')
            return f'Pronto! {tamanho(remix)} liberados dentro do Ubuntu.'
        except (OSError, subprocess.SubprocessError) as e:
            raise Falha(f'O Windows recusou uma operação: {e}') from e


# --- janela

COR = dict(fundo='#fffdf6', tinta='#17343a', fraco='#4b676b', topo='#0a2233', ouro='#f6c445', verde='#16844f', vermelho='#b8321c',
           campo='#ffffff', linha='#17343a', trilho='#e4decb')


def janela():
    import tkinter as tk
    from tkinter import filedialog, messagebox, scrolledtext

    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except (AttributeError, OSError):
        pass
    t = tk.Tk()
    esc = t.winfo_fpixels('1i') / 96
    px = lambda n: round(n * esc)  # noqa: E731
    t.title(f'HGSS Remix {VERSAO}')
    t.configure(bg=COR['fundo'])
    t.minsize(px(620), px(560))
    t.columnconfigure(0, weight=1)
    fila = queue.Queue()
    atual = {'m': None, 'conta': 0, 'pronto': None, 'ok': False}
    f_txt, f_neg = ('Segoe UI', 10), ('Segoe UI Semibold', 11)

    topo = tk.Frame(t, bg=COR['topo'])
    topo.grid(sticky='ew')
    try:
        logo = tk.PhotoImage(file=str(AQUI / 'logo.png'))
        icone = tk.PhotoImage(file=str(AQUI / 'icone.png'))
        t.iconphoto(True, icone)
        tk.Label(topo, image=logo, bg=COR['topo'], bd=0).pack(pady=px(6))
        t.logo = logo, icone
    except tk.TclError:
        tk.Label(topo, text='HGSS Remix', bg=COR['topo'], fg='white', font=('Segoe UI Semibold', 22)).pack(pady=px(16))

    corpo = tk.Frame(t, bg=COR['fundo'], padx=px(24), pady=px(14))
    corpo.grid(sticky='nsew')
    t.rowconfigure(1, weight=1)
    corpo.columnconfigure(0, weight=1)

    def botao(pai, texto, comando, forte=False):
        return tk.Button(pai, text=texto, command=comando, font=f_neg if forte else f_txt, relief='solid', bd=1, cursor='hand2',
                         bg=COR['ouro'] if forte else COR['campo'], fg=COR['tinta'], activebackground=COR['ouro'],
                         activeforeground=COR['tinta'], disabledforeground='#7d8a8c', padx=px(14), pady=px(8 if forte else 3))

    def campo(linha, titulo, nota, *botoes):
        tk.Label(corpo, text=titulo, font=f_neg, bg=COR['fundo'], fg=COR['tinta']).grid(row=linha, sticky='w', pady=(px(8), px(2)))
        f = tk.Frame(corpo, bg=COR['fundo'])
        f.grid(row=linha + 1, sticky='ew')
        f.columnconfigure(0, weight=1)
        v = tk.StringVar()
        e = tk.Entry(f, textvariable=v, font=f_txt, relief='solid', bd=1, bg=COR['campo'], fg=COR['tinta'], insertbackground=COR['tinta'])
        e.grid(row=0, column=0, sticky='ew', ipady=px(4))
        bs = []
        for i, (texto, comando) in enumerate(botoes, 1):
            b = botao(f, texto, comando)
            b.grid(row=0, column=i, padx=(px(6), 0))
            bs.append(b)
        n = tk.Label(corpo, text=nota, font=('Segoe UI', 9), bg=COR['fundo'], fg=COR['fraco'], anchor='w', justify='left', wraplength=px(570))
        n.grid(row=linha + 2, sticky='ew')
        return v, n, [e, *bs]

    def escolhe_rom():
        a = filedialog.askopenfilename(title='Escolha a sua ROM', filetypes=[('Jogo de DS', '*.nds'), ('Todos', '*.*')])
        if a:
            rom.set(os.path.normpath(a))

    def escolhe_saida():
        a = filedialog.askdirectory(title='Onde guardar o jogo montado')
        if a:
            saida.set(os.path.normpath(a))

    def acha_cartao():
        achou = cartoes()
        if len(achou) == 1:
            cartao.set(achou[0])
        else:
            messagebox.showinfo('Cartão SD', 'Não encontrei o cartão. Coloque no PC o cartão que tem a pasta "Nintendo 3DS" e tente de novo.' if not achou
                                else 'Há mais de um cartão: ' + ', '.join(achou) + '\nDigite no campo a letra do que você quer usar.')

    rom, n_rom, w_rom = campo(0, 'Sua SoulSilver ou HeartGold americana (.nds)', 'A cópia do seu próprio cartucho. O arquivo só é lido.', ('Escolher', escolhe_rom))
    saida, n_saida, w_saida = campo(3, 'Pasta do jogo montado', 'Fica aqui no PC. Precisa de uns 20 GB livres no disco C na primeira vez.', ('Escolher', escolhe_saida))
    nota_cartao = 'Opcional. Se ficar vazio, você copia os arquivos depois.'
    cartao, n_cartao, w_cartao = campo(6, 'Cartão SD do New 3DS', nota_cartao, ('Procurar', acha_cartao))
    saida.set(str(PADRAO))

    acoes = tk.Frame(corpo, bg=COR['fundo'])
    acoes.grid(row=9, sticky='ew', pady=(px(16), px(8)))
    acoes.columnconfigure(4, weight=1)

    fase = tk.Label(corpo, text='', font=f_neg, bg=COR['fundo'], fg=COR['tinta'], anchor='w', justify='left', wraplength=px(570))
    fase.grid(row=10, sticky='ew')
    barra = tk.Canvas(corpo, height=px(14), bg=COR['trilho'], highlightthickness=1, highlightbackground=COR['linha'])
    barra.grid(row=11, sticky='ew', pady=px(6))
    parte = [0.]

    def pinta(*_):
        barra.delete('all')
        barra.create_rectangle(0, 0, barra.winfo_width() * parte[0], px(16), fill=COR['verde'], width=0)
    barra.bind('<Configure>', pinta)

    detalhes = scrolledtext.ScrolledText(corpo, height=8, font=('Consolas', 9), bg='#0a2f36', fg='#e9fff4', relief='flat', state='disabled', wrap='none')
    detalhes.grid(row=12, sticky='nsew')
    corpo.rowconfigure(12, weight=1)
    rodape = tk.Frame(corpo, bg=COR['fundo'])
    rodape.grid(row=13, sticky='ew', pady=(px(8), 0))

    def confere(*_):
        """Le a ROM em segundo plano; so a ultima escolha vale."""
        atual['conta'] += 1
        atual['ok'] = False
        vez, caminho = atual['conta'], rom.get().strip().strip('"')
        n_rom.config(text='Conferindo a ROM...' if caminho else 'A cópia do seu próprio cartucho. O arquivo só é lido.', fg=COR['fraco'])
        libera()
        if caminho:
            t.after(400, lambda: vez == atual['conta'] and threading.Thread(
                target=lambda: fila.put(('rom', vez, confere_rom(caminho))), daemon=True).start())

    def confere_cartao(*_):
        c = cartao.get().strip()
        bom = not c or os.path.isdir(os.path.join(c, 'Nintendo 3DS'))
        n_cartao.config(text=nota_cartao if not c else 'Cartão encontrado. O seu save não é trocado.' if bom else
                        'Este lugar não tem a pasta "Nintendo 3DS". Escolha a raiz do cartão.', fg=COR['fraco'] if not c else COR['verde'] if bom else COR['vermelho'])
        libera()
        return bom

    def libera():
        livre = atual['m'] is None
        c = cartao.get().strip()
        b_montar.config(state='normal' if livre and atual['ok'] and (not c or os.path.isdir(os.path.join(c, 'Nintendo 3DS'))) else 'disabled',
                        cursor='hand2' if livre else 'arrow')
        b_cancelar.config(state='disabled' if livre or isinstance(atual['m'], Limpeza) else 'normal')
        b_liberar.config(state='normal' if livre else 'disabled')
        for w in w_rom + w_saida + w_cartao:
            w.config(state='normal' if livre else 'disabled')

    def pergunta(titulo, texto):
        r = queue.Queue()
        fila.put(('pergunta', titulo, texto, r))
        return r.get()

    def monta():
        s = saida.get().strip().strip('"')
        problema = confere_saida(s)
        if problema:
            messagebox.showwarning('Pasta do jogo', problema)
            return
        atual['pronto'] = None
        b_abrir.config(state='disabled')
        detalhes.config(state='normal')
        detalhes.delete('1.0', 'end')
        detalhes.config(state='disabled')
        fase.config(fg=COR['tinta'])
        m = Montagem(rom.get().strip().strip('"'), s, cartao.get().strip(), lambda x: fila.put(('diz', x)), lambda n, p: fila.put(('etapa', n, p)), pergunta)
        atual['m'] = atual['ultima'] = m
        libera()

        def trabalha():
            try:
                fila.put(('fim', m.roda(), None))
            except Cancelado:
                fila.put(('fim', None, 'Montagem cancelada. Ao tentar de novo, ela aproveita o que já foi feito.'))
            except Falha as e:
                fila.put(('fim', None, str(e)))
            except Exception as e:  # noqa: BLE001 - a janela nao pode ficar presa
                m.diz(repr(e))
                fila.put(('fim', None, 'O instalador tropeçou em algo inesperado. Use "Copiar registro" e me mande o texto.'))
        threading.Thread(target=trabalha, daemon=True).start()

    def liberar():
        fase.config(fg=COR['tinta'])
        m = Limpeza(lambda x: fila.put(('diz', x)), lambda n, p: fila.put(('etapa', n, p)), pergunta)
        atual['m'] = atual['ultima'] = m
        libera()

        def trabalha():
            try:
                fila.put(('limpo', m.roda(), None))
            except Cancelado:
                fila.put(('limpo', 'Nada foi apagado.', None))
            except Falha as e:
                fila.put(('limpo', None, str(e)))
            except Exception as e:  # noqa: BLE001 - a janela nao pode ficar presa
                m.diz(repr(e))
                fila.put(('limpo', None, 'O instalador tropeçou em algo inesperado. Use "Copiar registro" e me mande o texto.'))
        threading.Thread(target=trabalha, daemon=True).start()

    def cancela():
        m = atual['m']
        # A montagem pode terminar enquanto a pergunta esta aberta.
        if m and messagebox.askyesno('Cancelar', 'Parar a montagem?') and atual['m'] is m:
            b_cancelar.config(state='disabled')
            fase.config(text='Parando...')
            threading.Thread(target=m.cancela, daemon=True).start()

    def copia():
        m = atual.get('ultima')
        t.clipboard_clear()
        t.clipboard_append(m.texto_do_registro()[-60000:] if m else 'Nada foi montado ainda.')
        b_copiar.config(text='Copiado')
        t.after(1800, lambda: b_copiar.config(text='Copiar registro'))

    def fecha():
        m = atual['m']
        if isinstance(m, Limpeza):
            messagebox.showinfo('Liberar espaço', 'Espere terminar de liberar o espaço.')
            return
        if m and not messagebox.askyesno('Fechar', 'A montagem está em andamento. Parar e fechar?'):
            return
        if atual['m'] is None:
            t.destroy()
        else:
            threading.Thread(target=lambda: (m.cancela(), fila.put(('sai',))), daemon=True).start()

    b_montar = botao(acoes, 'Montar o jogo', monta, True)
    b_cancelar = botao(acoes, 'Cancelar', cancela)
    b_abrir = botao(acoes, 'Abrir a pasta', lambda: atual['pronto'] and os.startfile(atual['pronto']))
    b_liberar = botao(acoes, 'Liberar espaço', liberar)
    for i, b in enumerate((b_montar, b_cancelar, b_abrir, b_liberar)):
        b.grid(row=0, column=i, padx=(0, px(8)), sticky='ns')
    b_abrir.config(state='disabled')
    b_copiar = botao(rodape, 'Copiar registro', copia)
    b_copiar.pack(side='left')
    botao(rodape, 'Guia', lambda: webbrowser.open(SITE)).pack(side='left', padx=px(8))
    botao(rodape, 'Avisar de um problema', lambda: webbrowser.open(PROBLEMAS)).pack(side='left')
    tk.Label(rodape, text='Projeto de fã, sem ROM', font=('Segoe UI', 9), bg=COR['fundo'], fg=COR['fraco']).pack(side='right')

    def bombeia():
        novas = []
        try:
            while True:
                tipo, *a = fila.get_nowait()
                if tipo == 'diz':
                    novas.append(a[0])
                elif tipo == 'etapa':
                    if a[0]:
                        fase.config(text=a[0])
                    parte[0] = max(parte[0], a[1]) if a[1] else 0
                    pinta()
                elif tipo == 'rom' and a[0] == atual['conta']:
                    atual['ok'] = a[1] is None
                    n_rom.config(text=a[1] or nota_da_rom(rom.get()), fg=COR['vermelho'] if a[1] else COR['verde'])
                    libera()
                elif tipo == 'pergunta':
                    a[2].put(messagebox.askyesno(a[0], a[1]))
                elif tipo == 'sai':
                    t.destroy()
                    return
                elif tipo == 'limpo':
                    atual['m'] = None
                    parte[0] = 0
                    pinta()
                    fase.config(text=a[0] or a[1], fg=COR['vermelho'] if a[1] else COR['verde'])
                    libera()
                elif tipo == 'fim':
                    atual['m'], atual['pronto'] = None, a[0]
                    fase.config(text=a[1] or ('Pronto! O jogo já está no cartão SD.' if cartao.get().strip() else
                                              'Pronto! Copie o que está na pasta "cartao SD" para a raiz do cartão do New 3DS.'),
                                fg=COR['vermelho'] if a[1] else COR['verde'])
                    if a[0]:
                        b_abrir.config(state='normal')
                    libera()
        except queue.Empty:
            pass
        if novas:
            detalhes.config(state='normal')
            detalhes.insert('end', '\n'.join(x[:300] for x in novas) + '\n')
            if int(detalhes.index('end-1c').split('.')[0]) > 3000:
                detalhes.delete('1.0', '1000.0')
            detalhes.see('end')
            detalhes.config(state='disabled')
        t.after(100, bombeia)

    rom.trace_add('write', confere)
    cartao.trace_add('write', confere_cartao)
    t.protocol('WM_DELETE_WINDOW', fecha)
    libera()
    bombeia()
    # Em tela baixa, o registro encolhe para a janela caber.
    t.update_idletasks()
    t.geometry(f'{t.winfo_reqwidth()}x{min(t.winfo_reqheight(), t.winfo_screenheight() - px(90))}')
    t.partes = dict(rom=rom, saida=saida, cartao=cartao, montar=b_montar, fase=fase, cancelar=b_cancelar, liberar=b_liberar)
    return t


def terminal(rom, saida):
    m = Montagem(rom, saida, '', print, lambda n, p: n and print(f'== {n}'), lambda titulo, texto: input(f'{titulo}\n{texto} (s/n) ').lower().startswith('s'))
    try:
        print(m.roda())
    except (Falha, Cancelado) as e:
        raise SystemExit(str(e) or 'Cancelado.') from None


if __name__ == '__main__':
    if sys.platform != 'win32':
        raise SystemExit('Este instalador é para Windows. No Linux, use tools/fase1/compilar.sh.')
    if '--sem-janela' in sys.argv:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        i = sys.argv.index('--sem-janela')
        terminal(sys.argv[i + 1], sys.argv[i + 2] if len(sys.argv) > i + 2 else PADRAO)
    else:
        janela().mainloop()
