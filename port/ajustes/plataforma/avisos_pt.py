"""Remix: avisos do port que estao em ingles dentro do codigo do jogo (ganchos 0110, 0123, 0274 e 0285). Em vez de mexer em
cada gancho, a funcao que mostra os avisos troca o texto. Os achados do parceiro usam o nome do item da nossa traducao."""
import re

FIXOS = {
    'SHINY NEARBY!': 'Um shiny por perto!',
    'A HUGE POKEMON APPEARED!': 'Apareceu um Pokémon enorme!',
    'A LEGENDARY POKEMON FLEW OVERHEAD!': 'Um Pokémon Lendário passou voando!',
    'A SHINY POKEMON FLEW PAST!': 'Um Pokémon shiny passou voando!',
    'SOMETHING CAME DOWN WITH THE SHOOTING STAR!': 'Algo caiu junto com a estrela cadente!',
    'THE POKE MART IS CLOSED. BACK AT 4 AM.': 'O Poké Mart fechou. Volte às 4 da manhã.',
    'WI-FI PLAZA IS CLOSED': 'A Praça Wi-Fi está fechada',
    'TERMINAL COUNTERS CLOSED': 'Estes balcões estão fechados',
    'X: MOVE REMINDER   Y: TUTOR': 'X: relembrar   Y: tutor',
    "AN EGG CAN'T LEARN MOVES": 'Ovos não aprendem golpes',
    'NOTHING TO REMIND': 'Nada para relembrar',
    'NO TUTOR MOVE FOR THIS ONE': 'Nenhum golpe de tutor para este',
    'HAPPY NEW YEAR! BABIES ARE OUT TO PLAY!': 'Feliz Ano-Novo! Os bebês saíram para brincar!',
    'HEARTS ARE IN THE AIR TODAY!': 'O amor está no ar hoje!',
    'THE GHOSTS ARE OUT TONIGHT...': 'Os fantasmas estão soltos hoje...',
    'THE TOWN IS LIT UP FOR THE HOLIDAYS!': 'A cidade está iluminada para as festas!',
    'THE SPRING FLOWER FESTIVAL IS ON!': 'É o festival das flores da primavera!',
    'THE SUMMER FIREWORKS FESTIVAL IS ON!': 'É o festival de fogos do verão!',
    'MOON VIEWING NIGHT IS HERE!': 'Chegou a noite de ver a lua!',
    'THE WINTER SNOW FESTIVAL IS ON!': 'É o festival de neve do inverno!',
}
ITENS = {'AN ORAN BERRY': 155, 'A CHERI BERRY': 149, 'A PECHA BERRY': 151, 'A RAWST BERRY': 152, 'AN ASPEAR BERRY': 153, 'SOME HONEY': 94,
         'A TINYMUSHROOM': 86, 'A STARDUST': 90, 'A HEART SCALE': 93, 'A PEARL': 88, 'A POTION': 17, 'AN ANTIDOTE': 18}


def tabela(artigos):
    """artigos: numero do item -> nome com artigo (0223.txt); vazio = so os avisos fixos."""
    t = dict(FIXOS)
    for ingles, n in ITENS.items():
        if n in artigos:
            nome = re.sub(r'\{[^}]*\}', '', artigos[n]).strip()
            t[f'YOUR PARTNER FOUND {ingles}!'] = f'Seu parceiro achou {nome}!'
            t[f'YOUR PARTNER DUG UP {ingles}!'] = f'Seu parceiro desenterrou {nome}!'
    return t


def em_c(texto):
    return '"' + ''.join(chr(b) if b < 128 else f'\\{b:03o}' for b in texto.encode('latin-1')) + '"'


def aplicar(troca, artigos):
    linhas = ''.join(f' {{{em_c(a)},{em_c(b)}}},\n' for a, b in tabela(artigos).items())
    troca('render3ds.cpp', 'extern "C" void P3DS_Toast(const char*t){\n',
          '/* remix: avisos_pt.py */\nstatic const char*const kAvisoPt[][2]={\n' + linhas + '};\n'
          'extern "C" void P3DS_Toast(const char*t){\n for(auto&a:kAvisoPt)if(!strcmp(t,a[0])){t=a[1];break;}\n')
