#!/usr/bin/env python3
"""Falas das missoes dos Pokemon de evento (9585). Quebra as linhas pela fonte do jogo e escreve 9585_remix_eventos.inc.
Rodar depois de mudar uma fala: python port/ajustes/eventos_textos.py. '|' = pagina nova."""
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / 'tools'))
from localize_portuguese import largura  # noqa: E402

MAX = 27 * 8 - 4  # caixa de dialogo: 27 quadros; sobra um pouco para a seta

T = {
    # quem procura cada missao: DICA_ na ordem do enum das missoes
    'OLA': 'Olá! Ando por aí com notícias de Pokémon muito raros.|',
    'SEM_DICA': 'Você já encontrou todos os Pokémon das minhas notícias. Parabéns!',
    'PEDRA': 'Chegou uma encomenda para você!|É uma Pedra Enigma. O museu de Pewter saberá o que fazer com ela.',
    'PEDRA_CHEIA': 'Tenho uma encomenda para você, mas a sua Bolsa está cheia.',
    'PEDRA_OK': 'Você recebeu a Pedra Enigma!',
    'CHEIO': 'A sua equipe e o seu PC estão cheios. Abra um lugar e volte.',
    'CHEIO3': 'São três Pokémon. Abra três lugares na equipe ou no PC e volte.',
    'RECEBEU': 'Você recebeu %s!',
    'PC': '%s foi enviado para o PC.',
    'OVO': 'Você recebeu um Ovo!',

    'DICA_CELEBI': 'Na Floresta Ilex, vá ao santuário de manhã. O primeiro Pokémon da sua equipe precisa adorar você!',
    'DICA_ARCEUS': 'Há um pesquisador nas Ruínas de Alph. Ele procura quem registrou as 26 letras do Unown e venceu o Red.',
    'DICA_PICHU': 'O Professor Elm quer ver um Pichu que nasceu de um Ovo seu. Leve o filhote na equipe.',
    'DICA_MEW': 'Um cientista na Ilha Cinnabar estuda um Pokémon chamado Mewtwo. Leve o seu até lá.',
    'DICA_JIRACHI': 'Na praça do Monte da Lua, uma menina olha as estrelas. Vá até lá em três noites diferentes.',
    'DICA_DEOXYS': 'Os meteoritos da Rota 3 reagem a uma Pedra da Lua. Toque neles com uma na Bolsa.',
    'DICA_SHAYMIN': 'A florista de Goldenrod cuida de uma flor rara. Leve cinco Frutas Lum para ela.',
    'DICA_DARKRAI': 'De noite, em Lavender, alguém não consegue dormir. Leve um Pokémon que saiba Hipnose.',
    'DICA_MANAPHY': 'Um marinheiro no porto de Olivine sempre quis ver um Lapras de perto.',
    'DICA_TRIO': 'Eusine voltou à Torre Queimada. Capture Raikou, Entei e Suicune e fale com ele.',
    'DICA_PIKACHU': 'O Professor Oak tem uma surpresa para quem venceu os 16 líderes. Leve um Pikachu.',
    'DICA_HEATRAN': 'Uma exploradora na Ilha Cinnabar quer chegar perto do vulcão. Leve um Magmar para ajudar.',
    'DICA_REGIROCK': 'Um montanhista no Túnel de Pedra tem um Regirock. Vença a batalha, e ele aceita uma troca.',
    'DICA_REGICE': 'Uma esquiadora na Trilha de Gelo tem um Regice. Vença a batalha, e ela aceita uma troca.',
    'DICA_REGISTEEL': 'Um cientista na Usina de Força tem um Registeel. Vença a batalha, e ele aceita uma troca.',
    'DICA_REGIGIGAS': 'Um senhor na Caverna Penhasco conta histórias de um gigante. Leve os três Regis.',
    'DICA_ENIGMA': 'Quando você capturar o Pokémon que corre pelos céus de Kanto, terei uma encomenda para você.',

    'CELEBI': 'O santuário brilha com a luz da manhã…|Uma voz do tempo chama o seu Pokémon!|Celebi confia em você e quer ir junto.',
    'ARCEUS_FALTA': 'Estudo as letras do Unown. Dizem que elas contam como o mundo começou.|Registre todas e vença o Treinador do Monte Prata. Depois, volte aqui.',
    'ARCEUS': 'As 26 letras! E você venceu o Red!|O Pokémon destas ruínas esperava por alguém assim. Cuide bem dele.',
    'ARCEUS_FIM': 'Leve Arceus para dentro das ruínas. Quero saber o que acontece!',
    'PICHU': 'Este Pichu nasceu de um Ovo seu? Que beleza de filhote!|Tenho aqui um Pichu de cor diferente, que adora companhia. Fique com ele!|Leve-o à Floresta Ilex. Ele vai gostar do santuário.',
    'MEW_FALTA': 'Aqui ficava a mansão onde nasceu um Pokémon chamado Mewtwo.|Se você tiver um, traga-o na equipe.',
    'MEW': 'É mesmo o Mewtwo! Ele parece calmo ao seu lado.|Há anos cuido do Pokémon que deu origem a ele. Agora sei quem deve ficar com o Mew.',
    'MEW_FIM': 'Mew e Mewtwo com a mesma pessoa… A história dos dois mudou.',
    'JIRACHI_DIA': 'Venho olhar as estrelas daqui. Volte quando for noite!',
    'JIRACHI_1': 'Dizem que um Pokémon acorda se três noites de desejos chegarem ao céu.|O seu primeiro desejo já subiu. Volte outra noite!',
    'JIRACHI_2': 'Uma estrela piscou! Foi o seu segundo desejo. Falta só mais uma noite.',
    'JIRACHI_HOJE': 'O desejo de hoje já foi. Volte em outra noite!',
    'JIRACHI': 'O terceiro desejo! Olhe lá, uma estrela está descendo…|Jirachi acordou, e veio até você!',
    'JIRACHI_FIM': 'O meu desejo era ver Jirachi. Obrigada!',
    'DEOXYS': 'A Pedra da Lua começou a brilhar perto do meteorito…|Uma forma saiu da luz!',
    'SHAYMIN': 'Cinco Frutas Lum! Era disso que esta flor precisava.|Posso ficar com elas?',
    'SHAYMIN_NAO': 'Tudo bem. A flor pode esperar.',
    'SHAYMIN_OK': 'Veja, a flor se mexeu! É um Shaymin, e gostou de você.',
    'DARKRAI_DIA': 'Durmo mal há muitas noites… De dia, consigo ficar bem. De noite é que eles voltam.',
    'DARKRAI_FALTA': 'Os pesadelos não me deixam dormir… Se um Pokémon usasse Hipnose em mim, talvez eu descansasse.',
    'DARKRAI': 'Hipnose? Que sono bom…|Uma sombra saiu do sonho e parou diante de você. É Darkrai!',
    'DARKRAI_FIM': 'Dormi a noite inteira! Muito obrigada.',
    'MANAPHY': 'Um Lapras! Sempre quis ver um de perto. Que beleza!|Achei este Ovo no mar, longe daqui. Com você ele estará em boas mãos.',
    'TRIO_FALTA': 'Passei a vida atrás do Suicune. Quando os três cães lendários estiverem com você, venha me contar.',
    'TRIO': 'Raikou, Entei e Suicune! Você capturou os três!|Um amigo de longe me confiou outros três, de cores raras. Ninguém merece mais do que você.',
    'TRIO_FIM': 'Os três correram para você sem medo. Agora entendo por que o Suicune escolheu você.',
    'PIKACHU': 'Os 16 líderes vencidos, e com um Pikachu ao lado! Você me lembra um garoto de Pallet.|Ele deixou o companheiro dele comigo e pediu que eu escolhesse bem. É seu!',
    'HEATRAN_FALTA': 'O calor aqui é forte demais para mim. Com um Magmar por perto, eu chegaria ao fundo do vulcão.',
    'HEATRAN': 'Um Magmar! Com ele o calor nem incomoda. Espere só um minuto…|Olhe quem estava lá embaixo! Ele não quis me seguir, mas gostou de você.',
    'HEATRAN_FIM': 'O vulcão está quieto. Heatran deve estar feliz com você.',

    'REGIROCK': 'Subi muitas montanhas com o meu Regirock. Só o entrego a quem for forte de verdade.|Quer batalhar comigo?',
    'REGICE': 'O frio não me assusta, nem ao meu Regice! Só o entrego a quem me vencer.|Quer batalhar comigo?',
    'REGISTEEL': 'O meu Registeel aguenta qualquer descarga desta usina. Você aguenta a minha equipe?|Quer batalhar comigo?',
    'REGI_NAO': 'Tudo bem. Estarei aqui.',
    'REGI_GANHOU': 'Que batalha! Você tem força de sobra.',
    'REGI_TROCA': 'Trato é trato: troco o meu %s por qualquer Pokémon seu. O item dele volta para a sua Bolsa.|Quer trocar agora?',
    'REGI_CERTO': 'Trocar %s?',
    'REGI_OVO': 'Um Ovo, não. Escolha outro Pokémon.',
    'REGI_ULTIMO': 'Você ficaria sem ninguém para batalhar. Escolha outro.',
    'REGI_MO': 'Só ele sabe esse golpe de MO, e você pode precisar. Escolha outro.',
    'REGI_BOLSA': 'A sua Bolsa não tem espaço para o item dele. Escolha outro.',
    'REGI_FIM': 'Cuide bem do meu amigo! Eu cuido do seu.',
    'GIGA_FALTA': 'Conhece a história do gigante que moveu os continentes? Três guardiões cuidam do sono dele.|Traga Regirock, Regice e Registeel juntos na equipe.',
    'GIGA': 'Os três guardiões juntos!|O gigante abriu os olhos… Ele quer seguir você!',
    'GIGA_FIM': 'O gigante acordou, e eu vivi para ver. Obrigado!',
}


# especies ficam em maiusculas nas falas (tools/locales/pt_br/GLOSSARIO.md)
ESPECIES = ('Celebi Arceus Pichu Mewtwo Mew Jirachi Deoxys Shaymin Darkrai Lapras Raikou Entei Suicune Pikachu Magmar Heatran '
            'Regirock Regice Registeel Unown').split()


def linhas(t):
    r, atual = [], ''
    for p in t.split():
        novo = (atual + ' ' + p).strip()
        if atual and largura(novo.replace('%s', 'REGISTEEL')) > MAX:
            r.append(atual)
            novo = p
        atual = novo
    return r + [atual]


def parte(frase):
    """Frase maior que uma pagina: corta em duas, de preferencia na virgula, o mais perto do meio."""
    if len(linhas(frase)) <= 2:
        return [frase]
    p = frase.split()
    cortes = [i for i in range(1, len(p)) if len(linhas(' '.join(p[:i]))) <= 2]
    i = min(cortes, key=lambda i: abs(len(' '.join(p[:i])) - len(frase) / 2) - 25 * (p[i - 1][-1] in ',:'))
    return [' '.join(p[:i])] + parte(' '.join(p[i:]))


def quebra(t):
    paginas = []
    t = re.sub(r'\b(' + '|'.join(ESPECIES) + r')\b', lambda m: m[1].upper(), t)
    for pag in t.split('|'):
        atual = ''
        for frase in re.findall(r'\S.*?[.!?…]+(?=\s|$)|\S.*$', pag):
            for f in parte(frase):
                junto = (atual + ' ' + f).strip()
                if atual and len(linhas(junto)) > 2:
                    paginas.append(atual)
                    junto = f
                atual = junto
        if atual:
            paginas.append(atual)
    return '\\r'.join('\\n'.join(linhas(p)) for p in paginas) + ('\\r' if t.endswith('|') else '')


if __name__ == '__main__':
    s = '// Gerado por eventos_textos.py. Nao editar. \\r = pagina nova.\nenum {\n'
    s += ''.join(f'    T_{k},\n' for k in T) + '};\nstatic const char *const sTexto[] = {\n'
    for k, v in T.items():
        q = quebra(v)
        if len(q) > 600:
            sys.exit(k)
        s += f'    [T_{k}] = "{q}",\n'
    Path(__file__).with_name('9585_remix_eventos.inc').write_text(s + '};\n', encoding='utf-8', newline='\n')
    print(len(T), 'falas;', max(len(quebra(v)) for v in T.values()), 'letras na maior')
