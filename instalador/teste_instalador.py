"""Testes do que nao precisa de Ubuntu nem de ROM:  python teste_instalador.py"""
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import instalador as I


def nada(*_):
    pass


class Testes(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.p = Path(self.tmp.name)

    def montagem(self, cartao='', codigo=b'IPGE'):
        (self.p / 'rom.nds').write_bytes(bytes(12) + codigo)
        m = I.Montagem(self.p / 'rom.nds', self.p / 'saida é', cartao, nada, nada, lambda *_: False)
        bruto = m.saida / 'montagem'
        bruto.mkdir(parents=True)
        for n in (*I.JOGO, m.jogo + '.3dsx', m.jogo + '.cia'):
            (bruto / n).write_bytes(n.encode())
        nds = m.saida / 'cartao SD/3ds' / m.jogo / (m.base + '.nds')
        nds.parent.mkdir(parents=True)
        nds.write_bytes(b'rom nova')
        return m, bruto

    def test_cartao_com_save(self):
        c = self.p / 'cartao'
        jogo = c / '3ds/soulsilver3ds'
        jogo.mkdir(parents=True)
        (c / 'Nintendo 3DS').mkdir()
        for n, d in (('soulsilver.sav', b'meu save'), ('soulsilver.sav.bak1', b'antes'), ('soulsilver.nds', b'rom nov2'), ('config.txt', b'x=1'),
                     ('soulsilver3ds.3dsx', b'velho')):
            (jogo / n).write_bytes(d)
        m, bruto = self.montagem(str(c))
        m._copia(m._separa(bruto))
        ler = lambda n: (jogo / n).read_bytes()  # noqa: E731
        self.assertEqual((ler('soulsilver.sav'), ler('soulsilver.sav.bak1'), ler('config.txt')), (b'meu save', b'antes', b'x=1'))
        self.assertEqual(ler('soulsilver.nds'), b'rom nov2')  # mesmo tamanho: nao copia de novo
        self.assertEqual(ler('soulsilver3ds.3dsx'), b'soulsilver3ds.3dsx')
        self.assertTrue((c / 'cias/soulsilver3ds.cia').is_file())
        guardados = {p.name: p.read_bytes() for p in (m.saida / 'copias do save').rglob('*') if p.is_file()}
        self.assertEqual(guardados, {'soulsilver.sav': b'meu save', 'soulsilver.sav.bak1': b'antes'})
        self.assertFalse(bruto.exists())

    def test_heartgold(self):
        c = self.p / 'cartao'
        (c / 'Nintendo 3DS').mkdir(parents=True)
        for v in ('heartgold', 'soulsilver'):
            (c / f'3ds/{v}3ds').mkdir(parents=True)
            (c / f'3ds/{v}3ds/{v}.sav').write_bytes(v.encode())
        m, bruto = self.montagem(str(c), b'IPKE')
        outra = m.saida / 'cartao SD/3ds/soulsilver3ds/textos_pt.narc'
        outra.parent.mkdir(parents=True)
        outra.write_bytes(b'da outra montagem')
        m._copia(m._separa(bruto))
        self.assertEqual({p.name for p in (c / '3ds/heartgold3ds').iterdir()}, {'heartgold3ds.3dsx', 'heartgold.nds', 'heartgold.sav', *I.JOGO})
        self.assertEqual([p.name for p in (c / '3ds/soulsilver3ds').iterdir()], ['soulsilver.sav'])
        self.assertTrue((c / 'cias/heartgold3ds.cia').is_file())
        self.assertEqual([p.name for p in (m.saida / 'copias do save').rglob('*') if p.is_file()], ['heartgold.sav'])
        self.assertIn('testado', I.nota_da_rom(self.p / 'rom.nds'))

    def test_cartao_sumiu(self):
        m, bruto = self.montagem(str(self.p / 'nao existe'))
        raiz = m._separa(bruto)
        with self.assertRaisesRegex(I.Falha, 'pronto no PC'):
            m._copia(raiz)

    def test_falta_arquivo(self):
        m, bruto = self.montagem()
        (bruto / 'imagens_pt.bin').write_bytes(b'')
        with self.assertRaisesRegex(I.Falha, 'imagens_pt.bin'):
            m._separa(bruto)

    def test_rom(self):
        for codigo, frase in ((b'IPKD', 'HeartGold é de outra'), (b'IPKE', 'cortada'), (b'IPGD', 'outra região'), (b'CPUE', 'não é'), (b'IPGE', 'cortada')):
            f = self.p / 'x.nds'
            f.write_bytes(b'POKEMON SS\0\0' + codigo + bytes(100))
            self.assertIn(frase, I.confere_rom(f))
        self.assertEqual(I.confere_rom(self.p / 'nada'), 'Arquivo não encontrado.')

    def test_registro_sem_nome(self):
        nome = Path.home().name
        t = I.limpa_nome(rf'C:\Users\{nome}\HGSS /mnt/c/Users/{nome}/x /home/fulano/hgss-remix' + '\nusuario=fulano')
        self.assertNotIn(nome, t)
        self.assertNotIn('fulano', t)

    def test_linha_sem_cor(self):
        self.assertEqual(I.limpa_linha(b'10%\r\x1b[1m==> Montando\x1b[0m\r\n'), '==> Montando')

    def test_explica(self):
        self.assertIn('memória', I.explica('a\ncc1: out of memory allocating 65536 bytes'))
        self.assertIn('internet', I.explica("fatal: unable to access 'https://github.com/': x"))
        self.assertIn('nao entrou', I.explica('ERRO: o ajuste remix-9561 nao entrou'))

    def limpeza(self, marca, alheio, resposta):
        """Roda a limpeza com um Ubuntu de mentira e devolve (perguntas, comandos do Windows, frase)."""
        disco = self.p / 'ext4.vhdx'
        disco.write_bytes(b'x')
        tem = {'Ubuntu': ('{novo}', disco)}
        perguntas, comandos = [], []

        def roda(args, *_, **__):
            comandos.append(args[1])
            if args[1] == '--unregister':
                tem.clear()
                disco.unlink()
            return 0, ''
        (self.p / 'marca').write_text(marca)
        with mock.patch.multiple(I, MARCA=self.p / 'marca', registradas=lambda: tem, distribuicao=lambda: ('ok', 'Ubuntu'), _roda=roda):
            m = I.Limpeza(nada, nada, lambda t, _: (perguntas.append(t), resposta)[1])
            m._passo = lambda _, passo: comandos.append(passo) or f'tamanho=2000\nalheio={alheio}'
            try:
                return perguntas, comandos, m.roda()
            except I.Cancelado:
                return perguntas, comandos, None

    def test_so_apaga_o_ubuntu_que_instalou(self):
        for marca, alheio in (('', 0), ('hgss-remix\n{novo}', 0), ('hgss-remix\n{velho}', 1), ('outra coisa', 0)):
            perguntas, comandos, _ = self.limpeza(marca, alheio, True)
            self.assertEqual(perguntas, ['Liberar espaço'])
            self.assertNotIn('--unregister', comandos)
            self.assertIn('limpar', comandos)
        perguntas, comandos, frase = self.limpeza('hgss-remix\n{velho}', 0, True)
        self.assertEqual(perguntas, ['Apagar o Ubuntu'])
        self.assertIn('--unregister', comandos)
        self.assertIn('Pronto', frase)

    def test_nao_e_nao(self):
        for marca in ('', 'hgss-remix\n{velho}'):
            _, comandos, frase = self.limpeza(marca, 0, False)
            self.assertFalse({'--unregister', 'limpar'} & set(comandos))
            self.assertIsNone(frase)


if __name__ == '__main__':
    unittest.main()
