"""Remix: painel da tela de baixo (mapa, telefone, radio, equipe, bolsa, ovos, DexNav, clima) e as paginas Y da batalha
(dados, captura, dano, busca) em portugues. Usado por aplicar.py.

    python3 painel_pt.py [PASTA_DO_PORT]    # confere larguras e codigos; com a pasta, confere tambem se cada texto existe la

TEXTOS: arquivo -> (ingles, portugues, largura maxima em pixels do DS; 0 = o proprio port corta ou acomoda).
O registro (log.txt) continua em ingles: o que esta dentro de PSPNativeMemLog(...) nao muda."""
import re

TEXTOS = {
    'ss3ds_pgmap.h': [
        ('Caught', 'Capturados', 52), ('Seen', 'Vistos', 52), ('Trainers', 'Treinadores', 52), ('Items', 'Itens', 52),
        ('Hidden', 'Ocultos', 52), ('Visited', 'Visitados', 52), ('Nothing to collect here', 'Nada para coletar aqui', 170),
        ('BUG-CATCHING CONTEST', 'CONCURSO DE INSETOS', 170), ('TIME  %d min left', 'TEMPO  %d min', 90), ('TIME UP', 'FIM DO TEMPO', 90),
        ('BALLS  %d / 20', 'BOLAS  %d / 20', 90), ('%s Lv%d', '%s Nv. %d', 0), ('none yet', 'nenhum ainda', 80),
        ('ROAMING NOW', 'À SOLTA AGORA', 170), ('Take a step to look.', 'Dê um passo para ver.', 170), ('None out yet.', 'Nenhum por enquanto.', 170),
        ('somewhere', 'algum lugar', 0), ('EMPTY', 'VAZIA', 80), ('1 POKEMON', '1 POKéMON', 80), ('EGG READY', 'OVO PRONTO', 80),
        ('2 POKEMON', '2 POKéMON', 80), ('NO MATCH', 'NÃO COMBINAM', 80), ('DAY-CARE', 'CRECHE', 80),
        ('Leave two Pokemon to find eggs.', 'Deixe dois Pokémon para ter Ovos.', 170), ('One Pokemon: needs a partner.', 'Um Pokémon: falta um par.', 170),
        ('These two cannot breed.', 'Esses dois não combinam.', 170), ('Egg waiting! %d%% per roll', 'Ovo à espera! %d%% por teste', 170),
        ('Egg %d%% per roll, next in %d steps', 'Ovo: %d%%, teste em %d passos', 170),
        ('Masuda: YES, shiny 1/1638', 'Masuda: SIM, shiny 1/1638', 170), ('Masuda: no, shiny 1/8192', 'Masuda: não, shiny 1/8192', 170),
        ('PROGRESS', 'PROGRESSO', 70), ('%d/%d places', '%d/%d lugares', 65), ('Take a step to count.', 'Dê um passo para contar.', 170),
        ('JOHTO TOTALS', 'TOTAIS DE JOHTO', 170), ('PLACES VISITED  %d', 'LUGARES VISITADOS  %d', 170),
        ('Visit places to list them here.', 'Os lugares visitados ficam aqui.', 170), ('COMPLETE', 'COMPLETO', 54),
        ('ANY', 'TODOS', 29), ('MORN', 'MANHÃ', 29), ('DAY', 'DIA', 29), ('NITE', 'NOITE', 29),
        ('MAP', 'MAPA', 25), ('LIST', 'LISTA', 25), ('1 place', '1 lugar', 70), ('%d places', '%d lugares', 70),
        ('SEARCH LV %d', 'BUSCA NV. %d', 90), ('BRILLIANT', 'BRILHANTE', 60), ('CHAIN %d', 'SEQUÊNCIA %d', 75), ('best %d', 'recorde %d', 52),
        ('next bonus at %d', 'próximo bônus em %d', 125), ('Perfect IVs', 'IVs máximos', 62), ('Egg move', 'Golpe de Ovo', 57), ('Held item', 'Com item', 57),
        ('Not searching', 'Sem busca', 165), ('START: it shows up where it lives', 'Comece: ele aparece onde vive.', 165),
        ('Searching...', 'Procurando...', 165), ('Walk where it lives (LIST shows where)', 'Ande onde ele vive (veja a LISTA).', 165),
        ('Not on this map right now', 'Não está neste mapa agora', 165), ('LIST shows where and when', 'A LISTA mostra onde e quando.', 165),
        ('A brilliant one is near!', 'Um brilhante está perto!', 165), ('It is close by!', 'Ele está por perto!', 165),
        ('Sneak up. Running scares it.', 'Chegue devagar; correr assusta.', 165), ('Lv %d', 'Nv. %d', 0), ('  holds an item', '  tem um item', 0),
        ('Egg move: %s', 'Golpe de Ovo: %s', 0), ('No egg move this time', 'Sem golpe de Ovo desta vez', 165),
        ('STOP SEARCH', 'PARAR A BUSCA', 160), ('START SEARCH', 'COMEÇAR A BUSCA', 160),
        ('chance not known', 'chance desconhecida', 94), ('chances need hook 0286', 'falta o gancho 0286', 94),
        ('Smash', 'Pedra', 0), ('Old rod', 'V. Antiga', 0), ('Good rod', 'V. Boa', 0), ('Super rod', 'Supervara', 0),
        ('Grass %d%%', 'Grama %d%%', 94), ('Grass M%d D%d N%d%%', 'Grama M%d D%d N%d%%', 0),
        ('Not found in the wild here', 'Não aparece na natureza aqui', 170), ('NEXT >', 'PRÓX. >', 39), ('< PREV', '< ANT.', 39),
        ('%d/%d  (%d places)', '%d/%d  (%d lugares)', 86),
        ('WX', 'CLIMA', 29), ('Waiting for forecast', 'Esperando a previsão', 170), ('Clear in this view', 'Tempo aberto aqui', 170),
        ('Seasonal radar', 'Radar da estação', 170), ('Spring', 'Primavera', 60), ('Summer', 'Verão', 60), ('Autumn', 'Outono', 60), ('Winter', 'Inverno', 60),
        ('Forecast', 'Previsão', 80), ('Rain', 'Chuva', 36), ('Snow', 'Neve', 36), ('Mist', 'Neblina', 36),
        ('AREAS %d/%d', 'ÁREAS %d/%d', 60), ('No sub-areas here.', 'Não há outras áreas aqui.', 175), ('+%d more', 'mais %d', 55),
        ('CAUGHT %d/%d', 'CAPTURADOS %d/%d', 90), ('WILD', 'SELVAGENS', 60), ('TAP=FIND  %s', 'TOQUE=BUSCAR  %s', 0),
        ('No wild Pokemon here.', 'Não há selvagens aqui.', 175), ('Wild list needs hook 0084,', 'A lista precisa do gancho 0084,', 175),
        ('not in this build.', 'que não está nesta versão.', 175), ('VISITED', 'VISITADO', 60), ('NOT YET', 'AINDA NÃO', 60),
        ('FLY', 'VOAR', 28), ('WILD POKEMON', 'SELVAGENS', 65),
    ],
    'ss3ds_pgextra.h': [
        ('Mom', 'Mamãe', 0), ('Day-Care Man', 'Sr. Creche', 0), ('Day-Care Lady', 'Sra. da Creche', 0), ('Bike Shop', 'Bicicletaria', 0),
        ('MAP', 'MAPA', 0), ('PHONE', 'FONE', 0), ('RADIO', 'RÁDIO', 0), ('PARTY', 'EQUIPE', 0), ('BAG', 'BOLSA', 0), ('EGGS', 'OVOS', 0),
        ('EGG', 'OVO', 0), ('Phone: ', 'Tel.: ', 0), ('TAP TO CALL (%d)', 'TOQUE E LIGUE (%d)', 110), ('PLACE', 'LUGAR', 50), ('REMATCH', 'REVANCHE', 50),
        ('Contacts load after', 'Os contatos aparecem depois', 170), ('your first step in the field.', 'do seu primeiro passo.', 170),
        ('No phone numbers yet.', 'Nenhum número ainda.', 170), ('Trainers and friends you', 'Quem você registrar', 170), ('register show up here.', 'aparece aqui.', 170),
        ('GB Sounds', 'Sons de Game Boy', 0), ('Pokemon March', 'Marcha Pokémon', 0), ('Pokemon Lullaby', 'Canção de Ninar Pokémon', 0),
        ('Hoenn Sound', 'Som de Hoenn', 0), ('Sinnoh Sound', 'Som de Sinnoh', 0),
        ('POKEMON MUSIC', 'MÚSICA POKéMON', 153), ('POKEMON TALK', 'CONVERSA POKéMON', 153), ('THAT TOWN, THESE PEOPLE', 'AQUELA CIDADE, AQUELA GENTE', 153),
        ('TRAINER PROFILES', 'PERFIL DE TREINADOR', 153), ('POKEMON SEARCH PARTY', 'PATRULHA DE BUSCA POKéMON', 153),
        ('SERIAL RADIO DRAMA', 'A MINISSÉRIE DO RÁDIO', 153), ("BUENA'S PASSWORD", 'SENHA DA BUENA', 153), ('POKE FLUTE', 'POKéFLAUTA', 153),
        ('UNOWN RADIO', 'RÁDIO UNOWN', 153), ('ROCKET RADIO', 'RÁDIO ROCKET', 153), ('MAHOGANY SIGNAL', 'SINAL DE MAHOGANY', 125),
        ('SUN', 'DOM', 0), ('MON', 'SEG', 0), ('TUE', 'TER', 0), ('WED', 'QUA', 0), ('THU', 'QUI', 0), ('FRI', 'SEX', 0), ('SAT', 'SÁB', 0),
        ('JOHTO RADIO', 'RÁDIO DE JOHTO', 125), ('KANTO RADIO', 'RÁDIO DE KANTO', 125), ('KANTO + EXPN CARD', 'KANTO + CARTÃO EXPN', 125),
        ('NO SIGNAL HERE', 'SEM SINAL AQUI', 125), ('RUINS OF ALPH', 'RUÍNAS DE ALPH', 125), ('ROCKET TAKEOVER', 'INVASÃO ROCKET', 125),
        ('Radio info loads after', 'A programação aparece depois', 170), ('No Radio Card yet.', 'Ainda sem Cartão de Rádio.', 170),
        ('The Pokegear radio unlocks', 'O rádio do Pokégear funciona', 170), ('when you get it.', 'quando você tiver um.', 170),
        ('No radio signal here.', 'Sem sinal de rádio aqui.', 170), ('The Pokegear cannot pick up', 'O Pokégear não pega nenhuma', 170),
        ('a station in this place.', 'estação neste lugar.', 170), ('Today: %s', 'Hoje: %s', 0), ('Changes at %02d:00', 'Muda às %02d:00', 153),
        ('On the air all day', 'No ar o dia todo', 153),
        ('ITEMS', 'ITENS', 115), ('MEDICINE', 'REMÉDIOS', 115), ('POKE BALLS', 'POKé BOLAS', 115), ('TMs & HMs', 'MTs e MOs', 115), ('BERRIES', 'FRUTAS', 115),
        ('MAIL', 'CARTAS', 115), ('BATTLE ITEMS', 'ITENS DE BATALHA', 115), ('KEY ITEMS', 'ITENS CHAVE', 115),
        ('Reading your save...', 'Lendo o seu jogo...', 170), ('No data from the game yet.', 'O jogo ainda não mandou dados.', 170),
        ('Hook 0167 is missing from', 'Falta o gancho 0167 nesta', 170), ('this build, or the field', 'versão, ou você não está', 170), ('is not running.', 'andando pelo mapa.', 170),
        ('USED %s', 'Usou: %s', 0), ('NEW LEAD: OPENING MENU', 'Novo líder: abrindo o menu', 0), ("IT WON'T HAVE ANY EFFECT", 'Não vai ter efeito nenhum', 0),
        ('NONE LEFT', 'Acabou', 0), ("CAN'T DO THAT", 'Não dá para fazer isso', 0), ('NOT RIGHT NOW', 'Agora não dá', 0),
        ('CANCEL', 'VOLTAR', 100), ('BOXES', 'CAIXAS', 45), ('USE %s ON:', 'USAR %s EM:', 0), ('SWAP WITH:', 'TROCAR COM:', 100),
        ('Lv%d  HP %d/%d', 'Nv. %d  PS %d/%d', 0), ('SWITCH', 'TROCAR', 110), ('OPEN MENU', 'ABRIR MENU', 110), ('USE ON...', 'USAR EM...', 110), ('OPEN BAG', 'ABRIR BOLSA', 110),
        ('TAP TO OPEN', 'TOQUE PARA ABRIR', 110), ('No Pokemon in the party.', 'Nenhum Pokémon na equipe.', 170),
        ('It has not hatched yet.', 'Ainda não chocou.', 170), ('Lv%d', 'Nv. %d', 40),
        ('FNT', 'DES', 20), ('SLP', 'DOR', 20), ('PSN', 'ENV', 20), ('BRN', 'QUE', 20), ('FRZ', 'CON', 20),
        ('Nothing in this pocket.', 'Não há nada neste bolso.', 170),
        ('BREEDING', 'OVOS E CRECHE', 170), ('Waiting for breeding data', 'Esperando os dados da Creche', 150), ('Take a step in the field.', 'Dê um passo pelo mapa.', 150),
        ('DAY-CARE', 'CRECHE', 150), ('%s  Lv%d', '%s  Nv. %d', 0), ('+%d levels', '+%d níveis', 50), ('Empty', 'Vazia', 155), ('Needs a partner', 'Falta um par', 155),
        ('These two cannot breed', 'Esses dois não combinam', 155), ('Egg ready | Party full', 'Ovo pronto | Equipe cheia', 155), ('Egg ready to pick up!', 'Ovo pronto para buscar!', 155),
        ('%d%% egg chance | %d steps to roll', 'Ovo: %d%% | teste em %d passos', 155),
        ('Masuda bonus | 5x shiny odds', 'Bônus Masuda | shiny 5x', 160), ('Masuda bonus inactive', 'Sem bônus Masuda', 160),
        ('PARTY EGGS  %d', 'OVOS NA EQUIPE  %d', 90), ('2x HATCH SPEED', 'CHOCA 2x', 65), ('No eggs in your party', 'Nenhum Ovo na equipe', 160),
        ('Slot %d', 'Lugar %d', 63), ('#%d  %d cycles', '#%d  %d ciclos', 63), ('~%d steps', '~%d passos', 63), ('Hatches soon', 'Quase!', 63),
        ('Opening Pokegear...', 'Abrindo o Pokégear...', 170), ('Unknown caller', 'Desconhecido', 90), ('ANSWER', 'ATENDER', 50),
    ],
    'ss3ds_minimap.h': [
        ('TOWN', 'CIDADE', 0), ('ROUTE', 'ROTA', 0), ('CAVE', 'CAVERNA', 0), ('INSIDE', 'INTERIOR', 0), ('UNDERGROUND', 'SUBTERRÂNEO', 0),
        ('WALK AROUND TO LOCATE YOU', 'ANDE PARA SE LOCALIZAR', 175), ('%s   MAP %d', '%s   MAPA %d', 175), ('NOTHING EXPLORED YET', 'NADA EXPLORADO AINDA', 175),
        ('INDOORS', 'INTERIOR', 175), ('PATH WALKED HERE', 'CAMINHO PERCORRIDO', 175), ('LOCATING...', 'LOCALIZANDO...', 120),
    ],
    'ss3ds_blnative.h': [('BOXES', 'CAIXAS', 0), ('NEW', 'NOVO', 0), ('NO SHOES', 'SEM TÊNIS', 0)],
    'ss3ds_dexnav.h': [
        ('DEXNAV IS OFF', 'O DexNav está desligado', 0), ('SEARCH STOPPED', 'Busca parada', 0), ('SEARCHING %s', 'Procurando %s', 0),
        ('NO %s HERE NOW', '%s não está aqui agora', 0), ('A BRILLIANT ONE!', 'Um brilhante!', 0), ('SOMETHING STIRS...', 'Algo se mexeu...', 0),
        ('THE GRASS RUSTLES...', 'O mato balançou...', 0), ('SNEAK UP ON IT!', 'Chegue bem devagar!', 0), ('SOMETHING IS NEAR...', 'Tem algo por perto...', 0),
        ('LV%d', 'Nv. %d', 0), (' EGG', ', golpe de Ovo', 0), (' ITEM', ', item', 0), ('%s CHAIN LOST', '%s Sequência perdida', 0),
        ('IT FLED!', 'Ele fugiu!', 0), ('IT RAN AWAY!', 'Ele fugiu!', 0), ('IT GOT AWAY!', 'Ele escapou!', 0),
        ('CHAIN %d! NEXT IS BIG', 'Sequência %d! O próximo vale muito', 0), ('CHAIN %d! ODDS UP', 'Sequência %d! A chance subiu', 0), ('CHAIN %d', 'Sequência %d', 0),
    ],
    'psp_ctru.c': [('NOT UNLOCKED YET', 'Ainda não liberado', 0), ('RUN ON', 'Corrida ligada', 0), ('RUN OFF', 'Corrida desligada', 0)],
    'render3ds.cpp': [
        ('NOT RIGHT NOW', 'Agora não dá', 0), ('NOT NOW', 'Agora não dá', 0), ('NOT AVAILABLE YET', 'Ainda não disponível', 0),
        ('NO RADIO CARD YET', 'Ainda sem Cartão de Rádio', 0), ('NO POKEGEAR YET', 'Ainda sem Pokégear', 0), ('NO MAP SPOT', 'Sem lugar no mapa', 0),
        ('READY', 'Pronto', 0), ('CANNOT FLY HERE', 'Não dá para Voar aqui', 0), ('NEED STORM BADGE', 'Precisa da Insígnia da Tempestade', 0),
        ('NO POKEMON FOR FLY', 'Nenhum Pokémon sabe Voar', 0), ('TAKE A STEP FIRST', 'Dê um passo primeiro', 0), ('NO RUNNING SHOES YET', 'Ainda sem Tênis de Corrida', 0),
        ('SHINY POKEMON!', 'Um Pokémon shiny!', 0), ('HUNT UNPINNED', 'Busca desmarcada', 0), ('HUNT SET', 'Busca marcada', 0), ('HUNT COUNTER RESET', 'Contador zerado', 0),
        ('BATTERY LOW: SAVE NOW', 'Bateria fraca: salve agora', 0), ('FPS ON', 'FPS ligado', 0), ('FPS OFF', 'FPS desligado', 0), ('SETTINGS (PAUSED)', 'OPCOES (PAUSA)', 0), ('WIDE FX IS SLOW', 'O efeito em tela larga é lento', 0),
        # caixa de salvar do port; a letra aqui e a inteira do jogo, entao o limite e 4/5 do espaco
        ('Would you like to save the game?', 'Quer salvar o jogo?', 160), ('Saving...', 'Salvando...', 140), ('Your progress has been saved!', 'O seu progresso foi salvo!', 160), ('Saved!', 'Salvo!', 140),
        ('Yes', 'Sim', 17), ('No', 'Não', 17), ('SAVE?', 'SALVAR?', 0), ('SAVING', 'SALVANDO', 0), ('SAVED!', 'SALVO!', 0), ('YES', 'SIM', 0), ('NO', 'NAO', 0),
        # escolha do servidor do GTS
        ('Wi-Fi Setup', 'Configurar Wi-Fi', 180), ('GTS Server', 'Servidor do GTS', 180), ('Set up your connection in', 'Configure a sua conexão nas', 185),
        ('Nintendo 3DS System Settings.', 'Configurações do Nintendo 3DS.', 185), ('Online connects on its own.', 'O jogo se conecta sozinho.', 185), ('Active', 'Ativo', 40),
        ('%s  Lv. %u', '%s  Nv. %u', 0), ('Last seen: Seeking %s', 'Última vez: quer %s', 0), ('Last seen: Deposited', 'Última vez: depositado', 150),
        ('Last seen: Trade ready for pickup', 'Troca pronta para buscar', 180), ('Last seen: Pokemon deposited', 'Última vez: Pokémon depositado', 180), ('A: Select   B: Back', 'A: Escolher   B: Voltar', 185),
        # aviso de efetividade no menu de golpes; em maiusculas, a fonte 3x5 de reserva, que so tem ASCII
        ('No effect', 'Sem efeito', 90), ('Resist x1/4', 'Resiste x1/4', 90), ('Resist x1/2', 'Resiste x1/2', 90), ('Super x2', 'Eficaz x2', 90), ('Super x4', 'Eficaz x4', 90),
        ('NO EFFECT', 'SEM EFEITO', 0), ('RESIST X1/4', 'RESISTE X1/4', 0), ('RESIST X1/2', 'RESISTE X1/2', 0), ('SUPER X2', 'EFICAZ X2', 0), ('SUPER X4', 'EFICAZ X4', 0),
    ],
    'ss3ds_huntui.h': [  # busca de shiny fora da batalha (ZR)
        ('HUNT', 'BUSCA', 43), ('TOTALS', 'TOTAIS', 43), ('TOP', 'MAIS', 43), ('RECENT', 'NOVOS', 43),
        ('X: UNPIN', 'X: DESMARCAR', 84), ('X: SET HUNT', 'X: MARCAR BUSCA', 84), ('Y: ALL ON', 'Y: TODAS SIM', 60), ('Y: ALL', 'Y: TODAS', 60),
        ('TAP AGAIN', 'TOQUE DE NOVO', 66), ('RESET', 'ZERAR', 66),
        ('No hunts recorded yet', 'Nenhuma busca registrada ainda', 236), ('Meet a wild Pokemon, or press Y', 'Encontre um selvagem ou aperte Y', 236),
        ('to pick any species to hunt.', 'para escolher qualquer espécie.', 236), ('PINNED', 'MARCADA', 60), ('CURRENT', 'ATUAL', 60), ('HUNT: %s', 'BUSCA: %s', 0),
        ('Since the last shiny', 'Desde o último shiny', 180), ('Met', 'Vistos', 36), ('Resets', 'Reinícios', 46),
        ('Odds 1 in %s', 'Chance: 1 em %s', 100), ('since %s', 'desde %s', 90), ('not met yet', 'ainda não visto', 110),
        ('Chance of a shiny by now', 'Chance de já ter aparecido', 190), ('%d%% mark', 'Marca de %d%%', 90),
        ('%s  passed', '%s  (já passou)', 0), ('%s  (%s to go)', '%s  (faltam %s)', 0), ('Shiny wild cheat is on', 'O truque de shiny está ligado', 232),
        ('Pace %d an hour', 'Ritmo: %d por hora', 105), ('~%s to 50%%', '~%s até 50%%', 0), ('Hunted %s', 'Tempo de busca: %s', 0),
        ('Last shiny came after %s', 'O último shiny levou %s encontros', 0), ('Up/Down: any species', 'Cima/Baixo: todas', 110), ('Up/Down: species', 'Cima/Baixo: espécie', 110),
        ('HUNT STATS', 'DADOS DA BUSCA', 190), ('Species met', 'Espécies', 66), ('Encounters', 'Encontros', 66), ('Shinies', 'Shinies', 66), ('Soft resets', 'Reinícios', 66),
        ('Hunt time', 'Tempo', 66), ('Met per shiny', 'Vistos/shiny', 66), ('Luckiest shiny', 'Shiny mais rápido', 90), ('%s after %s', '%s em %s', 0), ('none yet', 'nenhum ainda', 100),
        ('Longest dry run', 'Maior espera', 90), ('Pinned hunt', 'Busca marcada', 75), ('Current hunt', 'Busca atual', 75), ('%s, %s since shiny', '%s, %s desde o shiny', 0),
        ('Hunting since', 'Buscando desde', 100), ('MOST MET', 'MAIS ENCONTRADOS', 190), ('No wild encounters yet', 'Nenhum encontro ainda', 236),
        ('FIRST MET, NEWEST', 'ENCONTRADOS HÁ POUCO', 190), ('%s met', '%s vistos', 0), ('LUCKIEST SHINIES', 'SHINIES MAIS RÁPIDOS', 190),
        ('No shiny yet. Keep hunting!', 'Nenhum shiny ainda. Continue!', 236), ('Shinies show here, fewest encounters first.', 'Eles ficam aqui, os mais rápidos primeiro.', 236),
        ('after %s', 'em %s', 0),
    ],
    'g3gpu.c': [('SHARP 3D: NO VRAM', '3D nítido: falta memória', 0), ('SHARP 3D: NO MEMORY', '3D nítido: falta memória', 0)],
    # telas de erro: a letra do console do 3DS nao tem acentos, e a linha tem 36 letras
    'main3ds.c': [
        ('SAVE BACKUP FAILED - SD FULL?', 'A cópia do save falhou: cartão SD cheio?', 0), ('SAVE EXPORTED', 'Save exportado', 0), ('SAVE EXPORT FAILED', 'Falha ao exportar o save', 0),
        (' ERROR', ' ERRO', 0), ('overlay init failed', 'Falha ao iniciar os modulos do jogo.', 0),
        ('Not enough memory after the reset:\nthe last run had not finished closing.\nPress START, then open the game again\nfrom the HOME Menu. Your save is safe.',
         'Falta memoria depois do reinicio:\no jogo anterior nao terminou de\nfechar. Aperte START e abra o jogo de\nnovo no Menu HOME. O save esta seguro.', 0),
        ('ROM not found. Put your Pokemon SoulSilver (US) ROM at sdmc:/3ds/soulsilver3ds/soulsilver.nds', 'ROM nao encontrada. Copie a sua ROM do Pokemon SoulSilver (US) para sdmc:/3ds/soulsilver3ds/soulsilver.nds', 0),
        ('soulsilver.sav invalid: must be exactly 512 KiB', 'soulsilver.sav invalido: precisa ter exatamente 512 KiB', 0),
        ('This game screen is not in the 3DS port yet\n(%s).\nYour last in-game save is safe.\nPlease tell the developer which screen you opened.',
         'Esta tela ainda nao existe no port\n(%s).\nO seu ultimo save esta seguro.\nAnote qual tela voce abriu e avise.', 0),
        ('SoulSilver 3DS\n%s\nGAME CRASHED (type %d)\npc=%08lx lr=%08lx\nsp=%08lx far=%08lx\nup %lu s  field %d  battle %d\nLast log lines:\n',
         'SoulSilver 3DS\n%s\nO JOGO TRAVOU (tipo %d)\npc=%08lx lr=%08lx\nsp=%08lx far=%08lx\n%lu s  campo %d  batalha %d\nFim do registro:\n', 0),
        ('Full details: log.txt, boot.txt', 'Detalhes: log.txt, boot.txt', 0),
    ],
    'ribbons.c': [  # lista de fitas (X no resumo); nomes do 0424 sem "Fita de", duas colunas de 92 px
        ('Smile', 'Sorriso', 73), ('Alert', 'Alerta', 73), ('Shock', 'Choque', 73), ('Downcast', 'Tristeza', 73), ('Careless', 'Descuido', 73), ('Relax', 'Relaxamento', 73),
        ('Snooze', 'Soneca', 73), ('Effort', 'Esforço', 73), ('Legend', 'Lenda', 73), ('Ability', 'Capacidade', 73), ('Great Ability', 'Grande Capac.', 73), ('Double Ability', 'Capac. Dupla', 73),
        ('Multi Ability', 'Capac. Múltipla', 73), ('Pair Ability', 'Capac. em Par', 73), ('World Ability', 'Cap. Mundial', 67),
        ('Sinnoh Champ', 'Camp. Sinnoh', 73), ('Footprint', 'Pegada', 73), ('Gorgeous', 'Deslumbrante', 73), ('Royal', 'Real', 73), ('Gorgeous Royal', 'Real Deslumbr.', 73),
        ('Record', 'Recorde', 73), ('History', 'História', 73), ('Red', 'Vermelha', 73), ('Green', 'Verde', 73), ('Blue', 'Azul', 73), ('Carnival', 'Carnaval', 73), ('Classic', 'Clássica', 73),
        *[(x.strip(), y.strip(), 74) for en, pt in (('Cool', 'Estilo'), ('Beauty', 'Beleza'), ('Cute', 'Fofura'), ('Smart', 'Espert.'), ('Tough', 'Força'))
          for x, y in [(f'{en} {a}', f'{pt} {b}') for a, b in (('', ''), ('Super', 'Super'), ('Hyper', 'Hiper'), ('Master', 'Mestre'))]
          + [(f'S.{en} {a}', f'S.{pt} {b}') for a, b in (('', ''), ('Great', 'Grande'), ('Ultra', 'Ultra'), ('Master', 'Mestre'))]],
        ('Champion', 'Campeão', 73), ('Winning', 'Vitória', 73), ('Victory', 'Triunfo', 73), ('Artist', 'Artista', 73), ('Marine', 'Mar', 73), ('Land', 'Terra', 73), ('Sky', 'Céu', 73),
        ('Country', 'País', 73), ('National', 'Nacional', 73), ('Earth', 'Planeta', 73), ('World', 'Mundo', 73),
        ('Earned in this game  %d/%d', 'Ganhas neste jogo  %d/%d', 150), ('Still available  %d', 'Ainda dá para ganhar  %d', 150), ('From earlier games  %d', 'De jogos anteriores  %d', 150),
        ('X: next  %d/%d  *Wi-Fi ended', 'X: próxima %d/%d  *Fim do Wi-Fi', 150), ('X: next   %d/%d', 'X: próxima   %d/%d', 150), ('Nothing left!', 'Não falta nenhuma!', 150), ('None yet', 'Nenhuma ainda', 150),
    ],
    'ss3ds_slot2.c': [  # escolha do jogo de GBA; "note" guarda 11 letras, e "sStatus", 19
        ('BAD DUMP', 'CÓPIA RUIM', 0), ('NO .SAV', 'SEM .SAV', 0), ('EMPTY SAV', 'SAV VAZIO', 0), ('NO MIGRATE', 'NÃO MIGRA', 0), ('NO FLASH SAVE', 'SEM SAVE FLASH', 125),
        ('NOT DETECTED', 'NÃO DETECTADO', 125), ('NEED NATIONAL DEX', 'FALTA DEX NACIONAL', 125), ('OTHER LANGUAGE', 'OUTRO IDIOMA', 125), ('MIGRATE READY', 'MIGRAÇÃO PRONTA', 125),
        ('GBA SLOT', 'SLOT DE GBA', 125), ('INSERTED', 'INSERIDO', 125), ('NO GAME PAK', 'SEM CARTUCHO', 125), ('WHICH GAME PAK?', 'QUAL CARTUCHO?', 170), ('IN', 'EM USO', 60),
        ('A: INSERT   B: CLOSE', 'A: INSERIR   B: FECHAR', 170),
    ],
    'hunt.c': [('SHINY POKEMON!', 'Um Pokémon shiny!', 0)],
    'ss3ds_catchui.h': [
        ('INFO', 'DADOS', 55), ('CATCH', 'CAPTURA', 55), ('HUNT', 'BUSCA', 55), ('DAMAGE', 'DANO', 55), ('FOE', 'INIMIGO', 55), ('PARTY', 'EQUIPE', 55),
        ('FIGHT', 'LUTADOR', 42), ('FLYING', 'VOADOR', 42), ('POISON', 'VENENOSO', 42), ('GROUND', 'TERREST.', 42), ('ROCK', 'PEDRA', 42), ('BUG', 'INSETO', 42),
        ('GHOST', 'FANTASMA', 42), ('STEEL', 'AÇO', 42), ('FIRE', 'FOGO', 42), ('WATER', 'ÁGUA', 42), ('GRASS', 'PLANTA', 42), ('ELECTRIC', 'ELÉTRICO', 42),
        ('PSYCHIC', 'PSÍQUICO', 42), ('ICE', 'GELO', 42), ('DRAGON', 'DRAGÃO', 42), ('DARK', 'SOMBRIO', 42),
        ('Outstanding', 'Extraordinário', 130), ('Relatively superior', 'Relativamente superior', 130), ('Above average', 'Acima da média', 130), ('Decent', 'Razoável', 130),
        ('Asleep', 'Dormindo', 52), ('Frozen', 'Congelado', 52), ('Paralyzed', 'Paralisado', 52), ('Burned', 'Queimado', 52), ('Poisoned', 'Envenenado', 52), ('Healthy', 'Saudável', 52),
        ('CAUGHT', 'CAPTURADO', 48), ('NEW', 'NOVO', 48), ('Catch rate %d', 'Taxa de captura %d', 140),
        ('Very easy', 'Muito fácil', 80), ('Easy', 'Fácil', 80), ('Medium', 'Média', 80), ('Hard', 'Difícil', 80), ('Very hard', 'Muito difícil', 80),
        ('Lv%d  %s', 'Nv. %d  %s', 0), ('Lv%d', 'Nv. %d', 0), ('HP', 'PS', 18), ('WILD %s', '%s SELVAGEM', 0), ('Ability', 'Habilidade', 50),
        ('Pokerus %s', 'Pokérus: %s', 0), ('yes', 'sim', 0), ('cured', 'curado', 0), ('no', 'não', 0),
        ('Individual values', 'Valores individuais', 120), ('Met %d times', 'Visto %dx', 100),
        ('Attack', 'Ataque', 54), ('Defense', 'Defesa', 54), ('Sp. Atk', 'Atq. Esp.', 54), ('Sp. Def', 'Def. Esp.', 54), ('Speed', 'Velocidade', 54),
        ('Chance per throw, this turn', 'Chance por arremesso neste turno', 232),
        ('Poke Ball', 'Poké Bola', 80), ('Great Ball', 'Grande Bola', 80), ('Ultra Ball', 'Ultra Bola', 80), ('Quick Ball', 'Bola Rápida', 80),
        ('Timer Ball', 'Bola Tempo', 80), ('Nest Ball', 'Bola de Ninho', 80), ('Dusk Ball', 'Bola Penumbra', 80), ('Net Ball', 'Bola Tela', 80),
        ("TRAINER'S %s", '%s INIMIGO', 0), ('Holds an item', 'Tem um item', 65), ('FOE PARTY', 'EQUIPE INIMIGA', 190), ('OUT', 'ATIVO', 28), ('FNT', 'DES', 34),
        ('No effect', 'Sem efeito', 90), ('Resist x1/4', 'Resiste x1/4', 90), ('Resist x1/2', 'Resiste x1/2', 90), ('Super x2', 'Eficaz x2', 90), ('Super x4', 'Eficaz x4', 90),
        ('YOUR MOVES VS %s', 'SEUS GOLPES EM %s', 0), ('Speed  you %d   foe %d', 'Veloc.: você %d, inimigo %d', 138),
        ('Rough: no crits, items, abilities, weather', 'Não conta crítico, item, Habilidade e clima', 232),
        ('You move first', 'Você age antes', 78), ('Foe moves first', 'Ele age antes', 78), ('Speed tie', 'Empate', 78),
        ('Status move', 'Golpe de status', 180), ('Damage varies', 'O dano varia', 180), ('KO!', 'KO!', 26), ('may KO', 'KO?', 26),
        ('HUNT: %s', 'BUSCA: %s', 0), ('Encounters', 'Encontros', 78), ('Since shiny', 'Desde o shiny', 78), ('Soft resets', 'Reinícios', 78), ('Shinies', 'Shinies', 78),
        ('Odds 1 in %d per wild encounter', 'Chance de 1 em %d por encontro', 232), ('Chance of a shiny by now', 'Chance de já ter aparecido', 190),
        ('Last shiny came after %d encounters', 'O último shiny levou %d encontros', 232), ('50%% by %d, 90%% by %d encounters', '50%% até %d, 90%% até %d encontros', 232),
        ('Time %dh %02dm   Started %04d-%02d-%02d', 'Tempo %dh %02dm   Início %02d/%02d/%04d', 232), ('Time %dh %02dm', 'Tempo %dh %02dm', 232),
        ('Shiny wild cheat is on.', 'O truque de shiny está ligado.', 232),
    ],
}

# coluna da direita: fonte propria do port, de 9 linhas; estas letras faltavam. A POKeGEAR nao cabe e usa a forma curta.
COLUNA = ['POKéDEX', 'POKéMON', 'BOLSA', 'POKéGEAR', 'CARTÃO', 'SALVAR', 'OPÇÕES', 'MAPA', 'ITEM 1', 'CORRER', 'ITEM 2']
CURTAS = ['DEX', 'PKMN', 'BOLSA', 'GEAR', 'CARTÃO', 'SALVAR', 'OPÇÕES', 'MAPA', '1', 'CORRER', '2']
ABAS_CURTAS = ['MAP', 'TEL', 'FM', 'PKM', 'BOL', 'OVO']  # so quando a palavra inteira nao cabe ao lado do icone
LETRAS = {
    'Q': '.##. #..# #..# #..# #..# #..# #.## #..# .###', 'Z': '#### ...# ...# ..#. ..#. .#.. #... #... ####',
    'Á': '..#. .#.. .##. #..# #..# #### #..# #..# #..#', 'Ã': '.#.# #.#. .##. #..# #..# #### #..# #..# #..#',
    'Õ': '.#.# #.#. .##. #..# #..# #..# #..# #..# .##.', 'Ê': '.##. #..# #### #... ###. #... #... #... ####',
    'é': '..#. .#.. #### #... ###. #... #... #... ####', 'Ç': '.##. #..# #... #... #... #..# .##. ..#. .#..',
}

# nomes de Kanto como o textos_pt.narc os mostra (em maiusculas so as letras sem acento, como o port faz)
KANTO = ['ILHA CINNABAR', 'ILHAS SEAFOAM', 'CAVERNA DIGLETT', 'CAVERNA CERULEAN', 'FLORESTA VIRIDIAN', 'MONTE DA LUA', 'TúNEL DE PEDRA', 'USINA DE FORçA']

FICHA = re.compile(r'"(?:[^"\\\n]|\\.)*"|/\*.*?\*/|//[^\n]*|\'(?:[^\'\\\n]|\\.)+\'|PSPNativeMemLog\(|[()]', re.S)


def em_c(t):
    return ''.join('\\n' if c == '\n' else '\\' + c if c in '"\\' else c if ord(c) < 128 else '\\%03o' % ord(c) for c in t)


def traduzir(nome, texto):
    """Troca os textos inteiros entre aspas, fora dos comentarios e do registro. Para se algum nao aparecer."""
    mapa = {em_c(en): em_c(pt) for en, pt, _ in TEXTOS[nome]}
    vistos, saida, fim, nivel, registro = set(), [], 0, 0, None
    for m in FICHA.finditer(texto):
        s = m[0]
        if s == '(' or s == 'PSPNativeMemLog(':
            nivel += 1
            if s != '(' and registro is None:
                registro = nivel
        elif s == ')':
            if registro == nivel:
                registro = None
            nivel -= 1
        elif s[0] == '"' and registro is None and s[1:-1] in mapa:
            vistos.add(s[1:-1])
            saida += [texto[fim:m.start()], '"%s"' % mapa[s[1:-1]]]
            fim = m.end()
    if set(mapa) - vistos:
        raise SystemExit(f'painel: {nome}: textos nao encontrados: {sorted(set(mapa) - vistos)}')
    return ''.join(saida) + texto[fim:]


def aplicar(troca, carrega, textos, golpes, habilidades, naturezas):
    """troca(arquivo, velho, novo), carrega(arquivo) e textos: os de aplicar.py. golpes, habilidades e naturezas: numero -> nome em portugues."""
    r, m, x, n, d = 'render3ds.cpp', 'ss3ds_pgmap.h', 'ss3ds_pgextra.h', 'ss3ds_blnative.h', 'ss3ds_dexnav.h'
    lista = lambda v: ','.join('"%s"' % em_c(t) for t in v)
    troca(r, 'kBl[kBlButtonCount]={"POKEDEX","POKEMON","BAG","POKEGEAR","TRAINER","SAVE","OPTIONS","MAP","ITEM 1","RUN","ITEM 2"}', 'kBl[kBlButtonCount]={%s}' % lista(COLUNA))
    troca(r, 'kBlA[kBlButtonCount]={"DEX","PKMN","BAG","GEAR","CARD","SAVE","OPTS","MAP","1","RUN","2"}', 'kBlA[kBlButtonCount]={%s}' % lista(CURTAS))
    troca(r, 'lb[9]=P3DS_PgShoes!=1?"NO SHOES":runNow?"RUN ON":"RUN OFF";', 'lb[9]=P3DS_PgShoes!=1?"%s":runNow?"CORRER: SIM":"CORRER: N\\303O";' % em_c('SEM TÊNIS'))
    troca(r, '(ppChrome?"NO SHOES":"--"):(runNow?(ppChrome?"RUN ON":"ON"):(ppChrome?"RUN OFF":"OFF"))', '(ppChrome?"%s":"--"):(runNow?"SIM":"N\\303O")' % em_c('SEM TÊNIS'))
    troca(r, 'lb[3]="ANSWER";al[3]="CALL";', 'lb[3]="ATENDER";al[3]="TEL";')
    troca(r, 'P3DS_Toast(P3DS_RunToggle?"RUN ON":"RUN OFF")', 'P3DS_Toast(P3DS_RunToggle?"Corrida ligada":"Corrida desligada")')
    #   avisos ja escritos com minusculas saem como estao; os do port, todos em maiusculas, continuam sendo ajeitados
    troca(r, ' if(gameFont)prettyLab(text,toastText,sizeof text);\n',
          ' bool pronto=false;for(const char*q=toastText;*q;q++)if(*q>=\'a\'&&*q<=\'z\')pronto=true; /* remix */\n'
          ' if(gameFont&&pronto)snprintf(text,sizeof text,"%s",toastText);\n else if(gameFont)prettyLab(text,toastText,sizeof text);\n')
    troca(d, "  for (char *c = t; *c; c++) if (*c >= 'a' && *c <= 'z') *c -= 32;\n", '')
    troca(x, " for (char *c = t; *c; c++) if (*c >= 'a' && *c <= 'z') *c -= 32;", '')
    #   letras da coluna; POKeDEX e POKeMON ja vem com o acento
    troca(n, "  { '-', { ", ''.join("  { (char)0x%02X, { %s } },\n" % (ord(k), ', '.join('"%s"' % l for l in v.split())) for k, v in LETRAS.items()) + "  { '-', { ")
    #   botao do clima e barras do progresso: palavras maiores
    troca(m, 'p.wxX1 = x + 22;', 'p.wxX1 = x + 34;')
    troca(m, 'x + (22 - suiSWidth(T, "WX")) / 2', 'x + (34 - suiSWidth(T, "WX")) / 2')
    troca(m, '(gXtOn ? p.xtX0 : p.achX0) - 26, ty + 2', '(gXtOn ? p.xtX0 : p.achX0) - 38, ty + 2')
    troca(m, 'pgBar(b, x0 + 66, ry + 4', 'pgBar(b, x0 + 72, ry + 4')
    #   Kanto era reconhecido so pelos nomes em ingles
    troca(m, '    "SEAFOAM", "DIGLETT", ', '    %s, /* remix */\n    "SEAFOAM", "DIGLETT", ' % lista(KANTO))
    troca(m, '  if (!strncmp(u, "ROUTE ", 6)) { const int r = atoi(u + 6);', '  const int rota = !strncmp(u, "ROTA ", 5) ? 5 : !strncmp(u, "ROUTE ", 6) ? 6 : 0; /* remix */\n  if (rota) { const int r = atoi(u + rota);')
    troca(m, 'return pgIsKanto(i) && strncmp(P3DS_PgName[i], "Route", 5)', 'return pgIsKanto(i) && strncmp(P3DS_PgName[i], "Rota", 4) && strncmp(P3DS_PgName[i], "Route", 5)')
    #   botao do mapa, caixa pequena de salvar, telas de erro e slot de GBA
    troca(r, 'kMapBl[3]={"INFO","WORLD","LOCAL"}', 'kMapBl[3]={"INFO","MUNDO","LOCAL"}')
    troca(r, 'const int bw=saving?70:56,', 'const int bw=saving?86:56,')
    e = 'main3ds.c'
    troca(e, '  START: exit   SELECT: power off"', '  START: sair   SELECT: desligar"')
    troca(e, '            hold(b);\n', '            hold("O jogo parou: nenhuma imagem nova\\nem 10 segundos.\\nOs detalhes estao em log.txt."); /* remix: b fica no registro */\n')
    g = 'ss3ds_slot2.c'  # "EMPTY" tambem e gravado em slot2-last.txt: so muda onde aparece na tela
    for velho in ('tw = P3DS_GameFontWidth(1, "EMPTY");', '(w - tw) / 2, y + 32, "EMPTY"', 'if (i <= 0) return "EMPTY";'):
        troca(g, velho, velho.replace('EMPTY', 'VAZIO'))
    #   paginas Y da batalha: "Habilidade" e "ATIVO" sao mais largos, e a data e dia/mes/ano
    c = 'ss3ds_catchui.h'
    troca(c, 'T.draw(b, 60, 68, w.ability', 'T.draw(b, 64, 68, w.ability')
    troca(c, 'T.draw(b, 60, 68, o.ability', 'T.draw(b, 64, 68, o.ability')
    troca(c, 'pill(T, b, 112, y0 + 5, 138, y0 + 17', 'pill(T, b, 104, y0 + 5, 138, y0 + 17')
    troca(c, 'h.start / 10000, h.start / 100 % 100, h.start % 100)', 'h.start % 100, h.start / 100 % 100, h.start / 10000)')
    h = 'ss3ds_huntui.h'
    troca(h, '"%04d-%02d-%02d", d / 10000, d / 100 % 100, d % 100)', '"%02d/%02d/%04d", d % 100, d / 100 % 100, d / 10000)')
    troca(h, "o[k++] = ',';", "o[k++] = '.';")
    for g, s in ((c, 'h'), (h, 'v')):  # porcentagem com virgula
        troca(g, 'snprintf(l, sizeof l, "%.1f%%", ' + s + '.chance * 100.0)', '{ const int q = (int)(' + s + '.chance * 1000.0 + 0.5); snprintf(l, sizeof l, "%d,%d%%", q / 10, q % 10); }')
    ingles = '"Hardy","Lonely","Brave","Adamant","Naughty","Bold","Docile","Relaxed","Impish","Lax","Timid","Hasty","Serious","Jolly","Naive","Modest","Mild","Quiet","Bashful","Rash","Calm","Gentle","Sassy","Careful","Quirky"'
    if naturezas:
        troca(r, 'nat[25]={%s}' % ingles, 'nat[25]={%s}' % lista(naturezas[i] for i in range(25)))
    for nome in TEXTOS:
        carrega(nome)
        textos[nome] = traduzir(nome, textos[nome])
    troca(x, 'kPxTabShort[kPxMaxTab] = { "MAPA", "TEL", "FM", "PKM", "BOLSA", "OVO" }', 'kPxTabShort[kPxMaxTab] = { %s }' % lista(ABAS_CURTAS))
    #   nomes dos golpes (0750) e das Habilidades (0720): os mesmos do jogo, sem outra tabela
    for g, tabela in (('p3ds_movenames.h', golpes), ('p3ds_abilnames.h', habilidades)):
        if not tabela:
            continue
        carrega(g)
        ini = textos[g].index('={') + 2
        fim = textos[g].index('}', ini)  # o arquivo das Habilidades tem outra tabela depois: a das especies
        nomes = re.findall(r'"((?:[^"\\]|\\.)*)"', textos[g][ini:fim])
        if max(tabela) >= len(nomes):
            raise SystemExit(f'painel: {g}: tabela menor que a do jogo')
        textos[g] = textos[g][:ini] + ','.join('"%s"' % (em_c(tabela[n]) if n and n in tabela else t) for n, t in enumerate(nomes)) + textos[g][fim:]


def larg_coluna(t):
    largas = {'M': 5, 'T': 5, 'V': 5, 'W': 5, 'X': 4, 'Y': 5, 'I': 3, '1': 3, '-': 3, ' ': 2}
    return sum(largas.get(c, 4) for c in t) + len(t) - 1


def conferir(pasta=None):
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'tools'))
    import localize_portuguese as L
    codigos = lambda t: re.findall(r'%(?:%|0?\d*l?[dsux])', t)
    limpo = lambda t: re.sub(r'%0?\d*l?[dux]', '88', t.replace('\n', ' ')).replace('%%', '0').replace('%s', '').translate(str.maketrans('%+<>|#~', '0------'))
    ds = lambda t: (L.largura(limpo(t)) * 4 + 4) // 5
    erros = []
    for nome, lista in TEXTOS.items():
        if len({en for en, _, _ in lista}) != len(lista):
            erros.append(f'{nome}: texto repetido')
        for en, pt, limite in lista:
            if codigos(en) != codigos(pt) and 'Started' not in en:  # a data muda de ordem em aplicar()
                erros.append(f'{nome}: codigos diferentes: {en!r} -> {pt!r}')
            if any(ord(c) > 255 for c in pt):
                erros.append(f'{nome}: letra fora da fonte: {pt!r}')
            if limite and ds(pt) > limite:
                erros.append(f'{nome}: {ds(pt)} px, cabem {limite}: {pt!r}')
    for t in COLUNA[:3] + COLUNA[4:8] + ['GEAR', 'ATENDER']:
        if larg_coluna(t) > 38:
            erros.append(f'coluna: {larg_coluna(t)} px, cabem 38: {t}')
    for k, v in LETRAS.items():
        if [len(l) for l in v.split()] != [4] * 9:
            erros.append(f'letra {k}: desenho errado')
    if pasta:
        for nome in TEXTOS:
            traduzir(nome, (Path(pasta) / 'soulsilver3ds/platform' / nome).read_text(encoding='utf-8'))
    print('\n'.join(erros) or f'painel: tudo cabe ({sum(map(len, TEXTOS.values()))} textos)')
    return not erros


if __name__ == '__main__':
    import sys
    raise SystemExit(not conferir(*sys.argv[1:2]))
