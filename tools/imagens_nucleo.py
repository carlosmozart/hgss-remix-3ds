"""Leitura e escrita dos gráficos do jogo (NCGR, NCER, NSCR) como imagens de índices de cor. Usado por imagens_portugues.py."""
import struct

TAM = (((8, 8), (16, 16), (32, 32), (64, 64)), ((16, 8), (32, 8), (32, 16), (64, 32)), ((8, 16), (8, 32), (16, 32), (32, 64)))


class Blocos:
    """Os blocos 8x8 de um NCGR, de 16 ou 256 cores, em ladrilhos ou em imagem corrida."""

    def __init__(self, dados: bytes):
        self.dados = bytearray(dados)
        s = self.dados.index(b'RAHC')
        _, larg, fmt, _, _, corrido, total, onde = struct.unpack_from('<HHIHHIII', self.dados, s + 8)
        self.bpp, self.ini = 4 if fmt == 3 else 8, s + 8 + onde
        self.larg = (larg if larg != 0xFFFF else 32) if corrido & 1 else 0  # imagem corrida: largura em blocos
        self.n = total // (8 * self.bpp)

    def _onde(self, t: int, y: int) -> int:
        if self.larg:
            return self.ini + ((t // self.larg * 8 + y) * self.larg + t % self.larg) * self.bpp
        return self.ini + (t * 8 + y) * self.bpp

    def ler(self, t: int) -> list[int]:
        px = []
        for y in range(8):
            p = self._onde(t, y)
            for b in self.dados[p:p + self.bpp]:
                px += [b & 15, b >> 4] if self.bpp == 4 else [b]
        return px

    def gravar(self, t: int, px: list[int]) -> None:
        for y in range(8):
            l, p = px[y * 8:y * 8 + 8], self._onde(t, y)
            self.dados[p:p + self.bpp] = bytes(l) if self.bpp == 8 else bytes(l[i] | l[i + 1] << 4 for i in (0, 2, 4, 6))


class Quadro:
    """Uma imagem montada de blocos: (x, y, bloco, espelho h, espelho v). px[y][x] pode ser mudado; salvar() grava nos blocos."""

    def __init__(self, blocos: Blocos, pecas):
        self.blocos, self.pecas = blocos, list(pecas)
        self.x0, self.y0 = min(p[0] for p in self.pecas), min(p[1] for p in self.pecas)
        self.w, self.h = max(p[0] for p in self.pecas) + 8 - self.x0, max(p[1] for p in self.pecas) + 8 - self.y0
        self.px = self._ler()

    def _ler(self):
        px = [[0] * self.w for _ in range(self.h)]
        for x, y, t, hf, vf in self.pecas:
            b = self.blocos.ler(t)
            for q in range(64):
                c = b[(7 - q // 8 if vf else q // 8) * 8 + (7 - q % 8 if hf else q % 8)]
                if c:
                    px[y - self.y0 + q // 8][x - self.x0 + q % 8] = c
        return px

    def salvar(self) -> None:
        for x, y, t, hf, vf in self.pecas:
            b = [0] * 64
            for q in range(64):
                b[(7 - q // 8 if vf else q // 8) * 8 + (7 - q % 8 if hf else q % 8)] = self.px[y - self.y0 + q // 8][x - self.x0 + q % 8]
            self.blocos.gravar(t, b)
        if self._ler() != self.px:
            raise ValueError('um bloco aparece em dois lugares com desenhos diferentes')

    def __str__(self):
        return '\n'.join(''.join('.123456789abcdef'[c] if c < 16 else '%x' % (c % 16) for c in l) for l in self.px)


def faixa(blocos: Blocos, bloco: int, larg: int, alt: int) -> Quadro:
    """larg x alt blocos seguidos a partir de `bloco`."""
    return Quadro(blocos, [(i % larg * 8, i // larg * 8, bloco + i, 0, 0) for i in range(larg * alt)])


def celula(ncer: bytes, blocos: Blocos, qual: int, so=None) -> Quadro:
    """A célula `qual` de um NCER. `so`: só estas peças (OAM)."""
    s = ncer.index(b'KBEC')
    _, atrib, onde, modo = struct.unpack_from('<HHII', ncer, s + 8)
    passo, ini, tam = 1 << modo if modo < 4 else 1, s + 8 + onde, 16 if atrib & 1 else 8
    total = struct.unpack_from('<H', ncer, s + 8)[0]
    n, _, onde = struct.unpack_from('<HHI', ncer, ini + qual * tam)
    pecas = []
    for j in reversed(range(n)):  # a primeira peça fica por cima
        if so is not None and j not in so:
            continue
        a, b, c = struct.unpack_from('<HHH', ncer, ini + total * tam + onde + 6 * j)
        x, y, (w, h) = (b & 511) - 512 * (b >> 8 & 1), (a & 255) - 256 * (a >> 7 & 1), TAM[a >> 14][b >> 14]
        hf, vf = b >> 12 & 1, b >> 13 & 1
        t0 = (c & 1023) * passo // (blocos.bpp // 4)
        for q in range(w * h // 64):
            cx, cy = q % (w // 8), q // (w // 8)
            pecas.append((x + 8 * (w // 8 - 1 - cx if hf else cx), y + 8 * (h // 8 - 1 - cy if vf else cy), t0 + q, hf, vf))
    return Quadro(blocos, pecas)
