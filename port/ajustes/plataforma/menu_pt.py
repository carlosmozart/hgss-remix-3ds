"""Remix: menu de configuracoes (L + R + Y) em portugues. Usado por aplicar.py.

    python3 menu_pt.py      # confere as larguras (precisa de tools/localize_portuguese.py)

LINHAS: aba -> (linha do port, nome, explicacao). O nome da linha e o do codigo do port (numero ou k...Item).
VALORES: o que aparece no lugar de cada valor. O config.txt e o log continuam com as chaves originais."""

ABAS = ['VISUAL', 'BATALHA', 'JOGO', 'REMIX', 'SISTEMA', 'TESTES']
ABAS_JOGADOR = 5  # as demais so aparecem com SELECT
PAINEL = ' Precisa do Menu inferior.'

# opcoes novas: (linha, nome no log, chave do config.txt, valores, nome, explicacao); viram a aba REMIX, nesta ordem
SN = ['OFF', 'ON']
NOVAS = [
    ('kRxExpMult', 'EXP BONUS', 'exp_mult', ['OFF', '1.25X', '1.5X', '2X'], 'EXP extra', 'Mais experiência nas batalhas, até o dobro. O limite de nível continua valendo.'),
    ('kRxExpShare', 'EXP SHARE', 'exp_share6', ['OFF', 'GEN 6', 'BALANCED'], 'Compart. Exp. novo', 'Com o item na Bolsa ou na equipe. “Geração 6”: quem luta ganha tudo, e os outros, metade. “Equilibrado”: os grupos dividem essa EXP.'),
    ('kRxShareStart', 'EXP SHARE FROM START', 'exp_share_start', SN, 'Exp. Share no início', 'Vale desde o primeiro Pokémon, como se você já tivesse o item. Sozinha, usa a “Geração 6”; em “Compart. Exp. novo” você escolhe “Equilibrado”.'),
    ('kRxCatchExp', 'CATCH EXP', 'catch_exp', SN, 'EXP por captura', 'Capturar um Pokémon também dá experiência.'),
    ('kRxLevelCap', 'LEVEL CAP', 'level_cap', SN, 'Limite de nível', 'Ninguém passa do nível do próximo líder. Vale para a EXP das batalhas e o Doce Raro.'),
    ('kRxHpType', 'HIDDEN POWER', 'hp_type', SN, 'Tipo do Poder Oculto', 'Mostra o tipo e o poder verdadeiros do Poder Oculto no resumo e na batalha.'),
    ('kRxPickup', 'PICKUP NOTE', 'pickup_note', SN, 'Aviso da Hab. Pegar', 'De volta ao mapa, mostra quem achou um item com a Habilidade Pegar ou Coleta de Mel, e qual.'),
    ('kRxPoison', 'NO FIELD POISON', 'no_field_poison', SN, 'Sem veneno no mapa', 'Pokémon envenenados não perdem PS enquanto você anda.'),
    ('kRxCalls', 'NO IDLE CALLS', 'no_idle_calls', SN, 'Sem ligações de conversa', 'Ninguém liga só para conversar. As ligações da história continuam, e você ainda pode ligar para os outros.'),
    ('kRxRelease', 'KEEP ITEM', 'release_item', SN, 'Guardar item ao soltar', 'Ao soltar um Pokémon no PC, o item que ele segura volta para a Bolsa.'),
    ('kRxRelearn', 'RELEARN MOVES', 'relearn', ['OFF', 'ON', '+ EARLIER FORMS'], 'Relembrar golpes', 'RELEMBRAR no menu do Pokémon, sem Escama de Coração. “+ evoluções” inclui os golpes das formas anteriores.'),
    ('kRxRename', 'RENAME', 'party_rename', SN, 'Apelido no menu', 'APELIDO no menu do Pokémon, como no Avaliador de Nomes. Só vale para os que você capturou.'),
    ('kRxSwap', 'SWAP ITEMS', 'swap_items', SN, 'Trocar itens', 'TROCAR no menu do item passa o item de um Pokémon para outro da equipe.'),
    ('kRxHeal', 'HEAL PARTY', 'party_heal', SN, 'Curar a equipe', 'Na tela da equipe, Y duas vezes cura todos com os remédios da Bolsa, do mais fraco ao mais forte.'),
    ('kRxMany', 'USE MANY', 'use_many', SN, 'Usar vários', 'Escolha quantos Doces Raros ou vitaminas usar de uma vez.'),
    ('kRxBall', 'LAST BALL', 'last_ball', SN, 'Última Bola', 'Contra um Pokémon selvagem, um botão mostra a última Bola usada e quantas restam. Toque nele, ou aperte L duas vezes, para jogar.'),
    ('kRxPick', 'PICK BALL', 'pick_ball', SN, 'Escolher a Bola', 'Ao lado da Última Bola, um botão com uma seta abre a lista das suas Bolas; SELECT também abre. A Bola Mestra fica só na Bolsa.'),
    ('kRxField', 'FIELD PAGE', 'battle_field', SN, 'Campo na batalha', 'O menu da batalha mostra o clima, os atributos alterados e as barreiras, com os turnos. Y abre a página completa.'),
    ('kRxSort', 'BAG SORT', 'bag_sort', ['OFF', 'BY TYPE', 'BY NAME'], 'Organizar a Bolsa', 'Ao abrir a Bolsa, põe os itens em ordem. A nova ordem fica no save.'),
    ('kRxReg', 'MORE SHORTCUTS', 'more_reg', SN, 'Mais itens registrados', 'Registre até quatro itens na Bolsa. Y abre a lista, com toque; R + Y e L + Y usam os dois últimos direto. Registre de novo para tirar.'),
    ('kRxEgg', 'FAST EGGS', 'egg_one_cycle', SN, 'Ovos rápidos', 'Os Ovos da equipe passam a ter um ciclo só e nascem em até 510 passos.'),
    ('kRxDaycare', 'DAY CARE TO PC', 'daycare_pc', SN, 'Da Creche para o PC', 'Com seis na equipe, o Ovo ou o Pokémon que sai da Creche vai para uma Caixa.'),
    ('kRxBerry', 'BERRY TIMER', 'berry_time', SN, 'Tempo das Frutas', 'Nos vasos de Frutas, mostra o que está plantado e quanto falta para colher.'),
    ('kRxKurt', 'KURT NOW', 'kurt_now', SN, 'Bolas do Kurt na hora', 'O Kurt entrega as Bolas logo depois de receber as Bolotas, sem esperar o dia seguinte.'),
    ('kRxSafari', 'SAFARI NOW', 'safari_now', SN, 'Safári sem espera', 'Os objetos que você põe nas áreas do Safári atraem os Pokémon na hora, como se já tivessem passado os 250 dias do jogo original.'),
    ('kRxSilver', 'SILVER FAREWELL', 'silver_farewell', SN, 'Despedida do Silver', 'Depois da primeira vitória sobre o Red, o seu rival espera em New Bark, ao lado do laboratório, para uma última batalha.'),
    ('kRxKyogre', 'KYOGRE QUEST', 'kyogre_quest', SN, 'Missão do Kyogre', 'Depois de capturar o Groudon, fale com o Professor Oak em Pallet. A missão termina com o Kyogre, e os dois juntos abrem o caminho até o Rayquaza.'),
    ('kRxNotes', 'QUEST NOTES', 'quest_notes', SN, 'Caderno de missões', 'SELECT no mapa abre, na tela de baixo, as pistas que você já ouviu dos Pokémon de evento e da missão do Kyogre. As que faltam ouvir não aparecem.'),
    ('kRxCup', 'LEADER CUP', 'leader_cup', SN, 'Torneio dos Líderes', 'Com 16 Insígnias, fale com o homem do Dojo de Saffron: 4 ou 8 batalhas seguidas contra os Líderes, sem curar entre elas.'),
    ('kRxLeaders', 'DAILY LEADERS', 'daily_leaders', SN, 'Revanche diária', 'Com as 16 insígnias, os líderes aceitam a revanche em qualquer dia e hora, uma vez por dia. Ligue para eles.'),
    ('kRxEvents', 'EVENT POKEMON', 'event_mons', SN, 'Pokémon de evento', 'Depois da Liga, missões por Johto e Kanto dão Pokémon de distribuição. O entregador de verde das lojas dá as pistas.'),
    ('kRxVets', 'VETERANS', 'veterans', SN, 'Veteranos', 'Depois da Liga, 19 treinadores fortes esperam na Rota 28, no Monte Prata e na Caverna Cerulean. Fale com eles: uma luta por dia com cada um.'),
    ('kRxWild', 'STRONG WILD (ILLEGAL)', 'strong_wild', SN, 'Selvagens fortes (ILEGAL)', 'Selvagens do 60 ao 70 no Monte Prata e na Caverna Cerulean. ATENÇÃO: quem você capturar com isto ligado fica ILEGAL no PKHeX.'),
    ('kRxBoth', 'BOTH VERSIONS (ILLEGAL)', 'both_versions', SN, 'Duas versões (ILEGAL)', 'Selvagens das duas versões. Quem for capturado com isto ligado fica ilegal no PKHeX, e desligar depois não conserta. Só batalhar não tem problema. Vale também com Johto mais cedo em “Só legais”.'),
    ('kRxDexItems', 'DEX ITEMS', 'dex_items', SN, 'Itens na Pokédex', 'A página de uma espécie capturada diz que itens os selvagens trazem.'),
    ('kRxDexBonus', 'DEX BONUS', 'dex_bonus', SN, 'Bônus da Pokédex', 'Com a Pokédex Nacional completa: mais Ovos na Creche e o triplo da chance de shiny.'),
    ('kRxStar', 'SHINY STAR', 'shiny_icon', SN, 'Estrela nos shiny', 'O ícone de um shiny ganha uma estrela na equipe, no PC e na batalha.'),
    ('kRxCatch', 'CATCH SWAP', 'catch_swap', SN, 'Trocar na captura', 'Com seis na equipe, a captura vai para o PC e o jogo pergunta quem você quer trocar por ela.'),
    ('kRxRepel', 'REPEL STEPS', 'repel_steps', SN, 'Passos do Repelente', 'Mostra no canto da tela de cima quantos passos faltam para o Repelente acabar.'),
    ('kRxSpeaker', 'SPEAKER NAME', 'speaker_name', SN, 'Nome de quem fala', 'O nome sai da fala e aparece numa etiqueta sobre a caixa de texto.'),
    ('kRxCardMon', 'CARD PARTNER', 'card_mon', SN, 'Parceiro no cartão', 'O primeiro Pokémon da equipe aparece ao seu lado no cartão do menu inicial. As opções do cartão valem na próxima vez que esse menu abrir.'),
    ('kRxCardTeam', 'CARD TEAM', 'card_team', SN, 'Equipe no cartão', 'No cartão do menu inicial, as insígnias de Johto e a sua equipe se revezam a cada 4 segundos.'),
    ('kRxCardL1', 'CARD LINE 1', 'card_line1', ['MONEY', 'STEPS', 'EGGS', 'CAUGHT', 'LEAGUE WINS'], 'Cartão: linha 1', 'O que o cartão do menu inicial mostra no lugar do saldo.'),
    ('kRxCardL2', 'CARD LINE 2', 'card_line2', ['PLACE', 'STEPS', 'EGGS', 'CAUGHT', 'LEAGUE WINS'], 'Cartão: linha 2', 'O que o cartão do menu inicial mostra no lugar do local.'),
    ('kRxCardStars', 'CARD STARS', 'card_stars', SN, 'Estrelas do cartão (R)', 'R no menu inicial vira o cartão e mostra o que falta para cada uma das cinco estrelas.'),
    ('kRxCardPhoto', 'CARD PHOTO', 'card_photo', SN, 'Foto do cartão (SELECT)', 'SELECT no menu inicial salva o cartão como imagem na pasta cartoes do cartão SD. O seu número de ID aparece nela.'),
]

LINHAS = [
    [('2', 'Tela larga', 'Só na tela de cima. “Campo” mostra mais cenário; “Tudo” inclui batalhas e menus.'),
     ('kBottomSizeItem', 'Tela de baixo', '“Cheia” ocupa a tela de toque inteira. “1:1” deixa os pixels originais do DS no centro.'),
     ('9', 'Zoom da câmera', 'Distância da câmera fora das batalhas. 0 é a original; menos aproxima e mais afasta.'),
     ('kAmbientWeatherItem', 'Clima por estação', 'Cada semana traz pancadas de chuva, neve ou neblina. Toque em CLIMA no mapa de Johto para ver a previsão.'),
     ('kTownShowerItem', 'Chuva nas cidades', 'Com o Clima por estação desligado, “Longa” dá 2 a 3 minutos de chuva e pausas maiores. “Curta” é o normal.'),
     ('kSeasonalTreesItem', 'Árvores da estação', 'Muda a cor das árvores comuns. Vale quando a área carrega de novo.'),
     ('kWeatherFxItem', 'Efeitos do clima', '“Novo”: arco-íris depois da chuva de dia, e pétalas, folhas ou flocos que giram ao cair. “Clássico”: como era antes.'),
     ('10', 'Força do 3D', 'Profundidade do 3D: 1X é o normal e 2X é mais forte.'),
     ('kStereoLookItem', 'Estilo do 3D', 'Fora das batalhas. “Fundo”: tudo para dentro da tela. “Salto”: o chão da frente sai da tela. “Clássico”: como era antes.'),
     ('20', '3D nas batalhas', 'Distância do fundo da batalha com o 3D ligado. “Inimigo longe”: o inimigo fica mais atrás e o seu Pokémon, mais perto.')],
    [('113', 'Corrigir bugs originais', 'Corrige erros de batalha e da inteligência dos jogos originais, como os da Bola Pesada e das Presas de Fogo.'),
     ('kWildMixItem', 'Chefes mais difíceis', 'Chefes com equipes melhores, acima do seu nível, e treino completo: Nature, EVs e IVs perfeitos. Ginásios, rotas e revanches também sobem de nível. Vale a partir da próxima batalha.'),
     ('kB2Item', 'Johto mais cedo', 'Pokémon de Johto que só apareciam no fim surgem antes da Liga, a partir da próxima área. O PKHeX acusa a maioria; “Só legais” mantém os que ele aceita.'),
     ('111', 'Aviso de efetividade', 'Diz se cada golpe é efetivo contra o inimigo, contando a Habilidade conhecida. “Sim”: só espécies que você já viu antes. “Sempre”: todas.'),
     ('122', 'Estimativa de dano', 'Y na batalha: uma página com o dano estimado de cada golpe seu.'),
     ('57', 'Dados do inimigo', 'Y na batalha: detalhes do inimigo e a chance de captura.'),
     ('97', 'Selvagens visíveis', 'Os Pokémon selvagens andam pelo mapa. Encoste em um para batalhar.'),
     ('98', 'Quantos por vez', 'Quantos selvagens podem aparecer no mapa ao mesmo tempo.'),
     ('128', 'Selvagens com vida', 'Eles ocupam espaço e seguem os próprios hábitos. “Sim + cidades” também povoa as cidades.'),
     ('100', 'Só batalhas visíveis', 'Com os Selvagens visíveis ligados, acaba o encontro surpresa: só batalha quem encostar em um.'),
     ('kDexNavItem', 'Busca DexNav', 'No Localizador da Pokédex, toque em COMEÇAR A BUSCA e o Pokémon aparece onde vive. Chegue devagar, sem correr. A sequência melhora a chance de shiny, os IVs e os golpes. Precisa dos Selvagens visíveis.'),
     ('104', 'Chance de shiny', 'Chance de um selvagem ser shiny: 1/8192 é a do jogo original; números menores são mais fáceis.'),
     ('103', 'Aviso de shiny', 'Som e mensagem quando aparece um shiny, com os contadores da busca.'),
     ('63', 'Contador de encontros', 'Conta quantas vezes você encontrou cada espécie.'),
     ('123', 'Dados da busca (ZR)', 'ZR fora das batalhas abre uma página com totais por espécie, linha do tempo e recordes. Precisa do Aviso de shiny ou do Contador de encontros.'),
     ('110', 'Errantes e Ovos', 'Mostra no mapa de Johto os Pokémon errantes e a chance de Ovo na Creche.' + PAINEL),
     ('kBattleAreaItem', 'Cenário na batalha', 'Experimental. Mostra atrás dos Pokémon o lugar em que você está. Vale a partir da próxima batalha.'),
     ('kBattleCameraItem', 'Câmera na batalha', 'Como “Câmera” mostra o lugar. “Perto”: baixa e próxima. “Larga”: pelos olhos de quem treina. “Alta”: de cima, com mais chão.'),
     ('kUnionGuardItem', 'Formato da batalha', 'Experimental; precisa da Tela larga em “Tudo”. “Largo” leva as barras de PS às bordas e a mensagem para o pé da tela. Vale a partir da próxima batalha.'),
     ('kFps60AreaItem', 'Batalhas a 60 fps', 'Mais imagens 3D por segundo nas batalhas. A velocidade do jogo não muda.'),
     ('kBAlphaItem', 'Menu pela GPU', 'A GPU desenha o menu de batalha da tela de toque, com as mesmas cores e menos trabalho. “Não” usa a CPU.')],
    [('23', 'MTs reutilizáveis', 'As MTs não acabam quando você ensina um golpe.'),
     ('50', 'Campo sem MO', 'Golpes de campo, como Cortar e Surfar, funcionam sem um Pokémon que os conheça.'),
     ('69', 'Segurar B passa o texto', 'Segurar B mostra o texto na hora e segue em frente. Nunca escolhe uma opção por você.'),
     ('4', 'Correr com ZL', 'ZL liga e desliga a corrida, como o botão dos tênis na tela de toque.'),
     ('79', 'Pular a abertura', 'Depois de reiniciar pelos botões, vai direto para o menu, sem logotipos nem título.'),
     ('106', 'Lista de Fitas (X)', 'X na tela de resumo mostra as Fitas que o Pokémon tem e as que faltam.'),
     ('28', 'Esquecer MOs', 'Golpes de MO podem ser trocados como qualquer outro, sem o Apagador de Golpes.'),
     ('27', 'Amizade a toda hora', 'Budew, Riolu e Chingling evoluem por amizade de dia ou de noite.'),
     ('29', 'Shiny no Pokéwalker', 'Pokémon capturados no Pokéwalker podem ser shiny, com a Chance de shiny escolhida.'),
     ('25', 'Aviso do Repelente', 'Quando um Repelente acaba, pergunta se você quer usar outro.'),
     ('78', 'Centro Pokémon rápido', 'A enfermeira faz uma pergunta curta e pula as falas do final.'),
     ('24', 'Presenteada a cada 10', 'Uma Bola Presenteada grátis para cada 10 Poké Bolas compradas de uma vez.'),
     ('70', 'Pedra da Eternidade', 'O pai ou a mãe que segura uma Pedra da Eternidade sempre passa a Natureza para o Ovo.'),
     ('118', 'Laço Destino', 'O pai ou a mãe que segura um Laço Destino passa cinco IVs para o Ovo, em vez de três.'),
     ('114', 'Vitaminas até 252', 'As vitaminas aumentam os EVs até 252, em vez de 100. O PKHeX pode acusar Pokémon com pouca experiência.'),
     ('26', 'IVs e EVs no resumo', 'Na página de atributos do resumo, aperte Y ou toque no botão dela: os números viram os IVs, depois os EVs, e voltam.'),
     ('22', 'Texto rápido', 'Acelera as caixas de texto: 2X, 4X ou na hora. Nunca pula uma pergunta.'),
     ('kTownLifeItem', 'Vida nas cidades', 'Seu parceiro reage ao clima e aos lugares; dias de festival trazem visitas e fogos. Precisa dos Selvagens visíveis e dos Selvagens com vida.'),
     ('133', 'Ajuda no Concurso', 'Detalhes do Concurso de Captura de Insetos na tela de baixo.' + PAINEL),
     ('124', 'Localizador da Pokédex', 'Toque num Pokémon no mapa de Johto para ver onde, quando e com que frequência ele aparece.' + PAINEL),
     ('125', 'Aba de Ovos', 'Pokémon na Creche, chance de Ovo e passos que faltam para chocar, no painel de toque.' + PAINEL),
     ('132', 'Tocar para voar', 'Toque num lugar do mapa de Johto para voar até lá.' + PAINEL),
     ('130', 'Música constante', 'A música não abaixa mais perto de água, árvores e cachoeiras.'),
     ('131', 'Volume parelho', 'Iguala o volume da música entre as áreas.')],
    [(it, nome, dica) for it, _, _, _, nome, dica in NOVAS],
    [('76', 'Menu inferior', 'Painel de Johto na tela de baixo. “Não” deixa a tela de toque original.'),
     ('kHandlesItem', 'Alças do painel', 'Faixa fina ao lado do mapa: o meio recolhe os botões, e o alto esconde as abas. Toque de novo para trazê-los de volta.'),
     ('kMobilePcItem', 'PC em qualquer lugar', 'O botão CAIXAS na tela da equipe abre as Caixas do PC de qualquer lugar, desde que você tenha um Pokémon.'),
     ('kSlot2Item', 'Cartucho de GBA', 'No menu inicial, escolha um jogo de GBA do cartão SD para o Pal Park. Usa uma cópia do save, nunca o original.'),
     ('105', 'Aviso de bateria', 'Mostra uma mensagem quando a bateria do console está baixa.'),
     ('109', 'Exportar o save', 'Aperte A e feche este menu: copia o seu save para a pasta export do cartão SD.')],
    [('0', 'Contador de FPS', 'Mostra na tela quantos quadros por segundo o jogo faz.'),
     ('51', 'Cópias do save', 'Guarda 8 cópias do save em rodízio: ao abrir, depois de salvar e ao sair.'),
     ('kGtsPickerItem', 'Servidor do GTS', 'Coloca as opções de conexão no menu inicial.')],
]

# grupos das abas compridas, na ordem dos chips: aba -> (nome, linhas). As outras abas ficam sem grupos.
GRUPOS = {
    'BATALHA': [
        ('Regras', ['113', 'kWildMixItem', 'kB2Item']),
        ('Avisos', ['111', '122', '57']),
        ('Selvagens', ['97', '98', '128', '100', 'kDexNavItem', '110']),
        ('Shiny', ['104', '103', '63', '123']),
        ('Imagem', ['kBattleAreaItem', 'kBattleCameraItem', 'kUnionGuardItem', 'kFps60AreaItem', 'kBAlphaItem'])],
    'JOGO': [
        ('Campo', ['4', '50', '25', '78', '24', '132', 'kTownLifeItem']),
        ('Pokémon', ['26', '106', '23', '28', '27', '114', '29']),
        ('Ovos', ['70', '118', '125']),
        ('Texto e som', ['22', '69', '79', '130', '131']),
        ('Ajuda', ['124', '133'])],
    'REMIX': [
        ('EXP', ['kRxExpMult', 'kRxExpShare', 'kRxShareStart', 'kRxCatchExp', 'kRxLevelCap']),
        ('Equipe', ['kRxHeal', 'kRxRelearn', 'kRxRename', 'kRxSwap', 'kRxRelease', 'kRxHpType', 'kRxStar']),
        ('Batalha', ['kRxBall', 'kRxPick', 'kRxField', 'kRxCatch', 'kRxPickup', 'kRxLeaders']),
        ('Bolsa', ['kRxReg', 'kRxSort', 'kRxMany', 'kRxRepel']),
        ('Mundo', ['kRxPoison', 'kRxCalls', 'kRxSpeaker', 'kRxBerry', 'kRxEvents', 'kRxVets', 'kRxWild', 'kRxKurt', 'kRxSafari', 'kRxSilver', 'kRxCup', 'kRxBoth', 'kRxKyogre', 'kRxNotes']),
        ('Ovos e Dex', ['kRxEgg', 'kRxDaycare', 'kRxDexItems', 'kRxDexBonus']),
        ('Cartão', ['kRxCardMon', 'kRxCardTeam', 'kRxCardL1', 'kRxCardL2', 'kRxCardStars', 'kRxCardPhoto'])],
}
for _aba, _grupos in GRUPOS.items():
    _i = ABAS.index(_aba)
    _linhas = {x[0]: x for x in LINHAS[_i]}
    _ordem = [it for _, itens in _grupos for it in itens]
    if sorted(_ordem) != sorted(_linhas):
        raise SystemExit(f'menu: grupos de {_aba}: {sorted(set(_ordem) ^ set(_linhas))}')
    LINHAS[_i] = [_linhas[it] for it in _ordem]


def grupos():
    """Por aba: (nome, primeira linha, quantas)."""
    saida = []
    for aba in ABAS:
        ini, g = 0, []
        for nome, itens in GRUPOS.get(aba, []):
            g.append((nome, ini, len(itens)))
            ini += len(itens)
        saida.append(g)
    return saida


VALORES = {
    'OFF': 'Não', 'ON': 'Sim', 'ALL': 'Tudo', 'FIELD': 'Campo', 'FULL': 'Cheia', 'SHORT': 'Curta', 'LONG': 'Longa',
    'CLASSIC': 'Clássico', 'NEW': 'Novo', 'DEEP': 'Fundo', 'POP': 'Salto',
    'FLAT': 'Plano', 'STRONG': 'Forte', 'GENTLE': 'Suave', 'GENTLE+LOCK': 'Suave fixo', 'FOE DEEPER': 'Inimigo longe',
    'LEGAL ONLY': 'Só legais', 'ON + TOWNS': 'Sim + cidades', 'CAMERA': 'Câmera', 'LIVE': 'Ao vivo',
    'CLOSE': 'Perto', 'WIDE': 'Larga', 'HIGH': 'Alta', 'NATIVE': 'Largo', 'INSTANT': 'Na hora',
    'PARTNER': 'Parceiro', 'FESTIVALS': 'Festivais', 'A: EXPORT': 'A: exportar', 'EXPORT ON CLOSE': 'Ao fechar',
    'GEN 6': 'Geração 6', 'BALANCED': 'Equilibrado', '1.25X': '1,25X', '1.5X': '1,5X', '+ EARLIER FORMS': '+ evoluções', 'BY TYPE': 'Por tipo', 'BY NAME': 'Por nome', 'ALWAYS': 'Sempre',
    'MONEY': 'Saldo', 'PLACE': 'Local', 'STEPS': 'Passos', 'EGGS': 'Ovos', 'CAUGHT': 'Capturas', 'LEAGUE WINS': 'Liga',
}
# valores que ficam como estao
IGUAIS = {'1:1', '-2', '-1', '0', '+1', '+2', '1X', '2X', '4X', '1', '2', '3', '4', '5', '6',
          '1/8192', '1/4096', '1/2048', '1/1024', 'DS'}


def em_c(t):
    """Texto Latin-1 para C; as aspas do jogo vao como 0x93 e 0x94 (aplicar.py ensina a fonte do menu)."""
    t = t.replace('“', '\x93').replace('”', '\x94')
    return ''.join('\\' + c if c in '"\\' else c if ord(c) < 128 else '\\%03o' % ord(c) for c in t)


def conferir():
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'tools'))
    import localize_portuguese as L
    larg = lambda t: L.largura(t.replace('%', '0').replace('+', '-').replace(';', ':'))

    def linhas(t, limite, fator):
        n, atual = 1, ''
        for p in t.split():
            novo = (atual + ' ' + p).strip()
            if atual and larg(novo) * fator > limite:
                n, atual = n + 1, p
            else:
                atual = novo
            if len(atual) > 92:
                return 99
        return n
    erros = []
    for aba in LINHAS:
        for _, nome, dica in aba:
            if larg(nome) * .8 > 125:
                erros.append(f'nome largo ({larg(nome) * .8:.0f} px): {nome}')
            if linhas(dica, 216, 1) > 3 and linhas(dica, 216, .75) > 5:
                erros.append(f'explicacao longa: {nome}')
    for aba, g in GRUPOS.items():
        soma = sum(larg(nome) * .8 + 6 for nome, _ in g)
        if soma > 250:
            erros.append(f'grupos largos ({soma:.0f} px): {aba}')
    erros += [f'valor largo: {v}' for v in VALORES.values() if larg(v) * .8 > 62 or len(v) > 22]
    print('\n'.join(erros) or 'menu: tudo cabe', f'({sum(map(len, LINHAS))} linhas)')
    return not erros


if __name__ == '__main__':
    raise SystemExit(not conferir())
