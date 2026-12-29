"""Monta docs/roteiro/eventos.html, o guia dos Pokémon de evento.

Uso: python eventos_pagina.py WC4_PKL
WC4_PKL é a lista de distribuições oficiais do PKHeX (Resources/legality/mgdb/wc4.pkl).
"""
import json, re, struct, sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
MSG = RAIZ / 'tools/locales/pt_br/msg'


def nomes(arq):
    t = (MSG / arq).read_text(encoding='utf-8')
    return {int(n): v.strip() for n, v in re.findall(r'^\[(\d+)\][^\n]*\n([^\n]+)', t, re.M)}


GOLPE, ITEM = nomes('0750.txt'), nomes('0222.txt')
DB = Path(sys.argv[1]).read_bytes()


def presente(i):
    k = DB[i * 0x358 + 8:]
    u = lambda o: struct.unpack_from('<H', k, o)[0]
    ot = ''
    for o in range(0x68, 0x78, 2):
        c = u(o)
        if c == 0xffff:
            break
        ot += (chr(c - 0x12b + 65) if 0x12b <= c < 0x145 else chr(c - 0x145 + 97) if 0x145 <= c < 0x15f
               else chr(c - 0x121 + 48))
    return {'nv': k[0x8c], 'golpes': [GOLPE[u(0x28 + 2 * j)] for j in range(4) if u(0x28 + 2 * j)],
            'item': ITEM[u(10)] if u(10) else '', 'ot': ot, 'num': '%05d' % u(12)}


def p(id, nome, tipo, idx, onde, missao, ganha, porque, grupo, rec=1, **mais):
    d = {'id': id, 'nome': nome, 'tipo': tipo, 'onde': onde, 'missao': missao, 'ganha': ganha, 'porque': porque,
         'g': grupo, 'rec': rec}
    if idx is not None:
        d.update(presente(idx))
    d.update(mais)
    return d


L = [
 p('celebi', 'Celebi', 'Planta', 41, 'Floresta Ilex', 'Vá ao santuário de manhã, com o primeiro Pokémon da equipe na amizade máxima.',
   'Abre a viagem no tempo e a luta contra Giovanni, que já tem equipe nova no remix e hoje quase ninguém consegue ver.',
   'A cena original acontece nesse mesmo santuário.', 0),
 p('arceus', 'Arceus', 'Normal', 18, 'Ruínas de Alph', 'Registre as 26 letras do Unown e vença o Red.',
   'Abre as Ruínas Sinjoh, onde você escolhe Dialga, Palkia ou Giratina, no nível 1 e com você como treinador.',
   'É o prêmio final do jogo: vem no nível 100.', 0),
 p('pichu', 'Pichu shiny', 'Elétrico', 22, 'New Bark Town', 'Choque um Ovo de Pichu e mostre o filhote ao Professor Elm.',
   'Abre a cena do Pichu de orelha espetada na Floresta Ilex, que entra para a equipe.',
   'O Elm é quem estuda os Ovos.', 0),
 p('enigma', 'Latias, pela Pedra Enigma', 'Dragão', None, 'Pewter City', 'Capture o Latios que corre por Kanto. O entregador das lojas traz a Pedra Enigma, e você a leva ao museu.',
   'Abre a cena do Steven, a Joia da Alma e a luta contra a Latias.',
   'Aqui só o item é de evento. A Latias é capturada por você e fica no seu nome.', 0, nv=40, seu=1),
 p('mew', 'Mew', 'Psíquico', 33, 'Ilha Cinnabar', 'Leve o Mewtwo na equipe até o que restou da ilha.', '',
   'A história dos dois começou na mansão que ficava lá.', 1),
 p('jirachi', 'Jirachi', 'Aço', 28, 'Monte da Lua', 'Fale com a menina da praça em três noites diferentes.', '',
   'Ele acorda para realizar desejos, sob as estrelas.', 1),
 p('deoxys', 'Deoxys', 'Psíquico', 56, 'Rota 3', 'Toque nos meteoritos com uma Pedra da Lua na Bolsa. Ela não é gasta.',
   'Os meteoritos da Rota 3 trocam a forma dele, como no original.', 'Ele chegou à Terra num meteorito.', 1),
 p('shaymin', 'Shaymin', 'Planta', 59, 'Goldenrod City', 'Entregue cinco Frutas Lum na floricultura.',
   'A florista dá a Gracídea, que o transforma na Forma Céu.', 'A cena da flor já existe nessa loja.', 1),
 p('darkrai', 'Darkrai', 'Noturno', 24, 'Lavender Town', 'Vá de noite, com um Pokémon que saiba %s, ajudar quem não consegue dormir.' % GOLPE[95], '',
   'Ele prende as pessoas em pesadelos.', 1),
 p('manaphy', 'Ovo de Manaphy', 'Água', None, 'Olivine City', 'Mostre um Lapras a um marinheiro do porto.',
   'Com um Ditto na Creche, rende Ovos de Phione.', 'O marinheiro achou o Ovo no mar. Você choca, então ele nasce no seu nome.', 1,
   nv=1, golpes=[GOLPE[x] for x in (294, 145, 346)], item='', seu=1),
 p('trio', 'Raikou, Entei e Suicune shiny', 'Elétrico', 35, 'Ecruteak City', 'Mostre os três capturados por você ao Eusine, na Torre Queimada. Os três shiny vêm juntos: abra três lugares.', '',
   'Eusine passou a vida atrás do Suicune.', 2, golpesde='Golpes do Raikou'),
 p('pikachu', 'Pikachu do Ash', 'Elétrico', 44, 'Pallet Town', 'Vença os 16 líderes e fale com o Professor Oak levando um Pikachu.', '',
   'Vem com o Ash como treinador, igual ao da distribuição.', 2),
 p('heatran', 'Heatran', 'Fogo', 58, 'Cinnabar', 'Leve um Magmar na equipe e fale com a exploradora perto do vulcão.', '',
   'Não aparece em nenhum lugar de HeartGold e SoulSilver.', 2, rec=0),
 p('regirock', 'Regirock', 'Pedra', None, 'Túnel de Pedra', 'Vença o montanhista Bento, perto da saída da Rota 10.', '',
   'Cinco Pokémon de pedra, dois níveis acima do seu mais forte.', 3, nv=30, ot='Bento', num='27914'),
 p('regice', 'Regice', 'Gelo', None, 'Trilha de Gelo', 'Vença a esquiadora Clara, no primeiro andar.', '',
   'Cinco Pokémon de gelo, dois níveis acima do seu mais forte.', 3, nv=30, ot='Clara', num='41260'),
 p('registeel', 'Registeel', 'Aço', None, 'Usina de Força', 'Vença o cientista Otto, dentro da usina.', '',
   'Cinco Pokémon de aço, dois níveis acima do seu mais forte.', 3, nv=30, ot='Otto', num='05838'),
 p('regigigas', 'Regigigas', 'Normal', 13, 'Caverna Penhasco', 'Leve os três Regis na equipe e fale com o senhor da caverna, na entrada pela Rota 47.', '',
   'É o prêmio de quem reuniu os três guardiões.', 3),
]

html = (Path(__file__).parent / 'eventos_pagina.html').read_text(encoding='utf-8')
html = html.replace('/*LISTA*/[]', json.dumps(L, ensure_ascii=False))
(RAIZ / 'docs/roteiro/eventos.html').write_text(html, encoding='utf-8', newline='\n')
for d in L:
    print(d['nome'], d['nv'], d.get('golpes'), d.get('item'), d.get('ot'), d.get('num'))
