#!/usr/bin/env python3
"""Testes de auditoria.py, com arquivos inventados: python tools/teste_auditoria.py"""
import io
import random
import subprocess
import tempfile
import unittest
import zipfile
from pathlib import Path

import auditoria as A

FALA = 'This line was made up only to test the checker, my friend!'
CASA = '/ho' + 'me/beltrano/projeto'   # partido para o próprio verificador não recusar este arquivo


class Testes(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(self.tmp.cleanup)
        self.pasta = Path(self.tmp.name)
        (self.pasta / 'msg_0000.gmm').write_text(f'<language name="English">Hi!\\n{FALA}</language>', encoding='utf-8')
        (self.pasta / 'lista.toml').write_text('[origem]\n"logo.png" = "do autor"\n[livres]\n"t.py" = ["/home/fulano/"]\n', encoding='utf-8')

    def nova(self):
        return A.Auditoria(self.pasta / 'lista.toml', self.pasta)

    def recusa(self, nome, dados, trecho=''):
        a = self.nova()
        a.arquivo(nome, dados)
        self.assertTrue(any(trecho in m for _, m in a.achados), f'{nome}: {a.achados}')

    def aceita(self, nome, dados):
        a = self.nova()
        a.arquivo(nome, dados)
        self.assertEqual(a.achados, [])

    def test_tipos(self):
        for nome in ('jogo.nds', 'x/SOULSILVER.SAV', 'textos_pt.narc', 'imagens_pt.bin', 'jogo.cia', 'jogo.3dsx', 'a.sav.bak', 'rom/leia.txt', 'cartoes/cartao_001.png', 'msg_0040.gmm'):
            self.recusa(nome, b'x', 'tipo de arquivo')

    def test_conteudo_com_nome_trocado(self):
        rom = bytearray(0x200)
        rom[0xC0:0xD0] = A.LOGO_NINTENDO
        self.recusa('notas.txt', bytes(rom), 'ROM')
        ncch = bytearray(0x200)
        ncch[0x100:0x104] = b'NCCH'
        self.recusa('notas.txt', bytes(ncch), '3DS')
        for m in A.MAGICOS:
            self.recusa('notas.txt', m + bytes(40), 'conteúdo proibido')
        self.recusa('notas.txt', bytes(0x80000), 'save')

    def test_imagem(self):
        self.recusa('nova.png', b'\x89PNG\0', 'origem')
        self.recusa('dados', b'\0\1\2', 'origem')
        self.aceita('logo.png', b'\x89PNG\0')

    def test_origem_nao_libera_conteudo_do_jogo(self):
        self.recusa('logo.png', b'NARC' + bytes(40), 'conteúdo proibido')

    def test_grande(self):
        self.recusa('lista.txt', b'a' * (A.GRANDE + 1), '1 MB')

    def test_pessoal(self):
        self.recusa('a.md', CASA.encode(), 'caminho')
        self.recusa('a.md', ('C:' + '\\Users\\beltrano\\x').encode(), 'caminho')
        self.recusa('a.md', ('beltrano' + '@empresa.com.br').encode(), 'e-mail')
        self.recusa('a.md', ('gh' + 'p_' + 'a' * 36).encode(), 'chave')
        self.recusa('t.py', b'/home/fulano/x ' + CASA.encode(), 'caminho')
        self.aceita('t.py', b'/home/fulano/x')
        self.aceita('a.md', b'1+a@users.noreply.github.com noreply@anthropic.com C:\\Users\\<nome>\\x https://site.com/home/a/')

    def test_ingles(self):
        self.recusa('a.txt', f'[1] {FALA}'.replace('[1] ', '').encode(), 'inglês')
        self.recusa('a.c', f'x = "Hi!\\n{FALA.upper()}";'.encode(), 'inglês')
        self.aceita('a.txt', 'Esta linha foi escrita em português, para testar o verificador.'.encode())

    def test_zip(self):
        dentro, fora = io.BytesIO(), io.BytesIO()
        with zipfile.ZipFile(dentro, 'w') as z:
            z.writestr('jogo.nds', 'x')
        with zipfile.ZipFile(fora, 'w') as z:
            z.writestr('b.zip', dentro.getvalue())
        self.recusa('a.zip', fora.getvalue(), 'tipo de arquivo')
        self.recusa('a.zip', b'PK\3\4quebrado', 'zip com defeito')

    def test_trecho_da_rom(self):
        rom = random.Random(1).randbytes(40000)
        for desloca in range(9):
            a = self.nova()
            a.arquivo('logo.png', b'\0' * 100 + b'z' * desloca + rom[1003 + desloca * 5:1003 + desloca * 5 + 80] + b'\0' * 50)
            a.rom(rom)
            self.assertEqual(len(a.achados), 1, desloca)
        a = self.nova()
        a.arquivo('logo.png', b'\0' + random.Random(2).randbytes(5000) + rom[8:40])
        a.rom(rom)
        self.assertEqual(a.achados, [])

    def test_git(self):
        repo = self.pasta / 'repo'
        repo.mkdir()

        def git(*args):
            subprocess.run(['git', '-C', str(repo), '-c', 'user.name=a', '-c', 'user.email=1+a@users.noreply.github.com', *args], check=True, capture_output=True)
        git('init', '-q')
        (repo / '.gitignore').write_text('*.sav\n')
        (repo / 'fora.sav').write_text('x')
        (repo / 'jogo.nds').write_text('x')
        (repo / 'bom.txt').write_text('oi\n')
        git('add', '.')
        git('commit', '-qm', 'a')
        git('rm', '-q', 'jogo.nds')
        git('commit', '-qm', 'b')
        a = self.nova()
        A.do_projeto(a, repo)
        self.assertEqual(a.achados, [])
        A.do_historico(a, repo)
        self.assertEqual([m for _, m in a.achados], ['tipo de arquivo que nunca pode ser enviado'])
        # preparado para o commit, mas já apagado ou limpo na pasta
        (repo / 'novo.txt').write_text(CASA)
        git('add', 'novo.txt')
        (repo / 'novo.txt').write_text('limpo')
        (repo / 'solto.cia').write_text('x')
        a = self.nova()
        A.do_projeto(a, repo)
        self.assertEqual(sorted(n for n, _ in a.achados), ['novo.txt', 'solto.cia'])


if __name__ == '__main__':
    unittest.main()
