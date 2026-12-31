#!/usr/bin/env python3
"""Falas das missoes do ramo ideias (9574 a 9576). Quebra as linhas pela fonte do jogo e escreve os .inc.
Rodar depois de mudar uma fala: python port/ajustes/missoes_textos.py. '|' = pagina nova; %s = nome do jogador."""
from pathlib import Path

from eventos_textos import quebra

FALAS = {
    '9574_remix_silver': {
        'CHEGOU': '%s. Eu sabia que você ia passar por aqui.|Soube do Monte Prata. Todo mundo já sabe.|'
                  'Foi por esta janela que eu espiei o laboratório, naquele dia. E você me viu.',
        'CONTA': 'Levei um Pokémon porque achava que força era tudo. Foi a pior coisa que já fiz.|'
                 'Depois voltei para devolver, e ele não quis sair do meu lado.|Só aí entendi o que o Lance dizia.',
        'DESAFIO': 'Não vim falar do passado. Vim batalhar!|Com tudo o que nós dois aprendemos. Vamos?',
        'NAO': 'Hunf! Eu espero. Mas não demore.',
        'PERDEU': '…Perdi. E não estou com raiva. Que estranho.',
        'AMIZADE': 'Antes, eu queria vencer você para provar que era forte.|'
                   'Agora, só quero batalhar de novo. Deve ser isso que chamam de amizade.|Tch! Não conte a ninguém!',
        'ADEUS': 'Vou dar um oi ao Professor Elm. Pela porta, desta vez.|Continue forte, %s. Quem vai vencer você sou eu!',
    },
    '9575_remix_torneio': {
        'OLA': 'Olá! Os Líderes estão aqui para um torneio, e você já tem as 16 Insígnias.|'
               'São batalhas seguidas, sem curar a equipe entre elas. Qual torneio você quer?',
        'QUATRO': '4 batalhas',
        'OITO': '8 batalhas',
        'SAIR': 'Agora não',
        'NAO': 'Tudo bem. Prepare a equipe e volte quando quiser!',
        'COMECA': 'Que comece o torneio!|',
        'VENCEU': 'Você venceu!|',
        'SEGUE': '|Quer continuar?',
        'PAROU': 'O torneio acaba aqui. Volte quando quiser recomeçar!',
        'CAMPEAO': 'Você venceu o Torneio dos Líderes!|O Dojo nunca viu batalhas assim. Parabéns, %s!',
    },
}

if __name__ == '__main__':
    for nome, falas in FALAS.items():
        s = '// Gerado por missoes_textos.py. Nao editar. \\r = pagina nova.\nenum {\n'
        s += ''.join(f'    T_{k},\n' for k in falas) + '};\nstatic const char *const sTexto[] = {\n'
        for k, v in falas.items():
            q = ('\\r' if v[0] == '|' else '') + quebra(v)
            assert len(q) < 480, k
            s += f'    [T_{k}] = "{q}",\n'
        Path(__file__).with_name(nome + '.inc').write_text(s + '};\n', encoding='utf-8', newline='\n')
        print(nome, len(falas), 'falas')
