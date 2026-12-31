# O que muda no jogo

**Regra: o ponto de partida é o jogo original.** Uma mudança só entra no remix se
for aprovada aqui. O que não tiver decisão fica desligado.

- **Ligada**: já começa valendo, e o jogador pode desligar.
- **Opção**: começa desligada, e o jogador liga no menu.
- **Remover**: não existe no remix.

Decisões tomadas em 26/12/2026. Efeitos levantados pela leitura do port no commit
`38cbae7`, sem jogar. Ajustes de desempenho e de imagem não estão na lista.

## Ligadas

| Mudança | Como fica | Chave no port |
|---|---|---|
| Evolução por troca | Kadabra, Machoke, Graveler e Haunter evoluem no nível 36; as que pedem item evoluem usando o item da bolsa. **A evolução por troca de verdade continua valendo** | embutida |
| Aviso de Repelente | Pergunta se quer usar outro | `repel_prompt` |
| Versão na tela de título | “HGSS Remix v27” no canto da tela de cima, também no menu HOME e no menu L + R + Y | sempre ligado |
| Logo na tela de título | Logo do remix no lugar do original, e “Remix por CARLOS MOZART” embaixo de “Developed by GAME FREAK” | sempre ligado |
| Cartão de Treinador ao continuar | Personagem, as 16 insígnias dentro da moldura, nome, dinheiro, Pokédex, lugar do save e tempo na tela de cima do menu inicial, que ficava preta. Ocupa a tela larga | sempre ligado |
| Cores da interface | Menu L + R + Y, painel de toque e páginas de batalha em branco, prata e dourado; a letra do menu é mais grossa. Não mexe em Pokémon nem no save | sempre ligado |
| Tela larga | Menus e batalhas ocupam a tela de cima | `wide_layouts` e afins |
| Centro Pokémon rápido | A enfermeira faz uma pergunta curta e cura, sem as falas de espera e despedida | `center_fast` (nova) |
| Bola Presenteada a cada 10 | A Premier Ball: uma para cada 10 Poké Bolas da mesma compra; era só uma | `premier_10` (nova) |
| Everstone garantida | O pai ou a mãe que segura uma sempre passa a natureza ao ovo; era 50% | `everstone_sure` (nova) |
| Bugs do original corrigidos | Batalha, IA, Pokégear, mapas e parceiro; a lista está em [BUGS.md](BUGS.md#erros-corrigidos) | `bug_fixes` (nova) |
| Velocidade do texto | Um jogo novo começa na rápida; o original começa na média. Muda em Opções. Um save que já existe fica com a velocidade dele | nova |
| Aviso de bateria | Mensagem quando a bateria do 3DS está fraca | `battery_warn` |

## Opções, desligadas no início

| Mudança | Como fica | Chave no port |
|---|---|---|
| Amizade a qualquer hora | Budew, Riolu e Chingling evoluem de dia ou de noite | `friend_anytime` (nova) |
| Esquecer golpes de MO | Sem ir ao Move Deleter | `forget_hms` (nova) |
| MTs reutilizáveis | Ensinar não gasta a MT | `reusable_tms` |
| MO sem ensinar | Basta alguém da equipe poder aprender o golpe | `hm_free` |
| Pokémon visíveis no campo | Andam pelo mapa | `wild_vis` |
| DexNav | Busca de espécie, com sequência | `dexnav` |
| Shiny no Pokéwalker | Usa a chance de shiny do jogo | `walker_shiny` (nova) |
| Relembrar golpes | Como no emerald3ds: RELEMBRAR no menu do Pokémon, sem Heart Scale | substitui `pm_shortcuts` |
| Relembrar mais | Inclui golpes das formas anteriores, como o RELEARN MORE do emerald3ds | nova |
| Ajuda no Concurso de Insetos | Dados do concurso na tela de baixo | `contest_helper` |
| Voar pelo mapa | Toque no destino | `pg_flytap` |
| Reações do parceiro | Reage ao clima e ao lugar, **sem achar itens** | parte de `town_life` |
| Festivais | Só visuais, em fins de semana e feriados | parte de `town_life` |
| Eficácia dos golpes | Como no emerald3ds: diz se o golpe é efetivo, eficaz, resistido ou sem efeito, contando a Habilidade conhecida e os golpes de dano fixo. “Sim” só fala de espécies vistas antes daquela batalha; “Sempre”, de todas | `type_hint` |
| Cálculo de dano | Estimativa de cada golpe | `dmg_check` |
| Chefes mais difíceis | Líderes, Elite Four (as duas rodadas), Lance, rival, Red, Eusine, Kimono Girls, chefes e recrutas da Equipe Rocket, Giovanni e 287 treinadores de ginásio e de rota, de Olivine em diante, com equipes e níveis novos, e Nature, EVs e IVs competitivos nos chefes ([CHEFES.md](CHEFES.md)) | `boss_teams` (nova) |
| Rival e captura | Dados do rival e chance de captura | `catch_overlay` |
| IVs e EVs no resumo | O Y, ou um toque no botão da página, troca os números dos atributos pelos IVs, depois pelos EVs, e volta | `summary_ivs` |
| Onde encontrar | Locais, horários e chances | `pg_find` |
| Rastreador e contagem | Lendários errantes, chance de ovo, encontros e shiny | `tracker`, `hunt_stats` |
| Texto acelerado | Além da velocidade escolhida em Opções: 2x, 4x ou instantâneo | `fast_text` |
| Painel de toque | Mapa, equipe, bolsa e telefone | `bottom_menu` |
| Vitaminas até 252 | Em vez de 100. O menu avisa que o PKHeX pode acusar | `vitamin_max` (nova) |
| Destiny Knot | Segurado por um dos pais, passa cinco IVs ao ovo, em vez de três | `destiny_knot` (nova) |
| Clima e estações | Clima extra e árvores por estação | `ambient_weather`, `seasonal_trees` |
| Música contínua | Não abaixa durante os sons | `steady_music` |
| Chance de shiny | De 1/8192 a 1/1024 | `shiny_rate` |
| PC em qualquer lugar | Abre as caixas pelo menu da equipe, como nos jogos atuais. Confirmado em 27/12/2026 e visto funcionando no Azahar; o botão agora se chama CAIXAS | `mobile_pc` |
| Segurar B no texto | Mostra o texto na hora e avança; nunca escolhe uma resposta | `text_hold_b` |
| Pular a abertura no reinício | Vai direto ao menu depois de L+R+START+SELECT | `reset_skip_intro` |
| ZL liga a corrida | Atalho para o botão de corrida da tela de toque | `zl_run` |
| Lista de fitas | X no resumo mostra as fitas que o Pokémon tem e as que faltam | `ribbon_check` |
| Aba de ovos | Day-Care, chance de ovo e passos para chocar, no painel de toque | `breed_tab` |
| Volume uniforme | Nivela o volume da música entre as áreas | `audio_even` |
| Fundo de batalha 3D | Mostra o lugar onde você está; experimental | `battle_area`, `battle_camera` |
| Batalha para tela larga | Reposiciona as caixas; experimental, precisa de Native wide em ALL | `battle_boxes` |
| GBA SLOT | Escolhe um jogo de GBA do cartão SD para o Pal Park | `slot2` |

## Removidas

| Mudança | Observação |
|---|---|
| Golpes mais fortes | Cut, Rock Smash e Whirlpool voltam aos valores originais |
| Tarefas diárias e semanais | |
| Lojas fechadas à noite | |
| Evento de Natal | |
| Eventos com qualquer Pokémon | Trocado pelos Pokémon de evento do pós-jogo |
| Move Tutor pelo menu | Os tutores continuam nos lugares originais |
| Conquistas | |
| Reinício com SELECT | O original, L+R+START+SELECT, continua |
| Corrida automática do port | O jogo já tem o botão de corrida na tela de toque |
| Pokémon de Hoenn e Sinnoh | |
| Sprites de Black 2 | |
| Sem batalhas selvagens | |
| Pular animações de golpe | Continua a opção original do jogo, em OPTIONS |
| Texto que avança sozinho | |
| Efeitos em datas especiais | Os festivais continuam como opção |
| Trapaças | Dinheiro, captura, EXP, ovos e Rare Candy |

## Novas, do remix

### Exp. Share da Geração 6

- [x] Só funciona depois que o jogador consegue o Exp. Share no jogo, a não ser com a opção Exp. Share no início.
- [x] Quem batalha recebe a EXP inteira; os outros da equipe recebem metade.
- [x] Opções como as do emerald3ds: desligado, Geração 6 e Equilibrado.
- [x] Desligado, o item funciona como no original.

### Pokémon de evento no pós-jogo

Aprovados em 29/12/2026 e programados na versão 26, na opção **Pokémon de evento**
(`event_mons`, desligada no início). Só depois da Liga. O entregador de verde das lojas dá
uma pista por conversa.

| Pokémon | Onde | Missão |
|---|---|---|
| Celebi | Santuário da Floresta Ilex | De manhã, com o primeiro da equipe na amizade máxima |
| Arceus | Ruínas de Alph | As 26 letras do Unown e a vitória sobre o Red |
| Pichu shiny | Laboratório do Elm | Um Pichu nascido de Ovo na equipe |
| Pedra Enigma | Entregador das lojas | Latios (ou Latias) capturado; a pedra abre a Latias em Pewter |
| Mew | Ilha Cinnabar | Mewtwo na equipe |
| Jirachi | Praça do Monte da Lua | Três noites diferentes |
| Deoxys | Meteoritos da Rota 3 | Uma Pedra da Lua na Bolsa (não é gasta) |
| Shaymin | Floricultura de Goldenrod | Cinco Frutas Lum |
| Darkrai | Lavender | De noite, com quem saiba Hipnose |
| Ovo de Manaphy | Porto de Olivine | Lapras na equipe |
| Raikou, Entei e Suicune shiny | Torre Queimada | Os três do jogo capturados |
| Pikachu do Ash | Laboratório do Oak | 16 insígnias e um Pikachu na equipe |
| Heatran | Ilha Cinnabar | Magmar na equipe |
| Regirock, Regice e Registeel | Túnel de Pedra, Trilha de Gelo e Usina de Força | Vencer o dono; depois ele troca o Regi por qualquer Pokémon |
| Regigigas | Caverna Penhasco | Os três Regis na equipe |

- Os presentes são **cópias fiéis de distribuições oficiais**: dono, número, golpes, item e fita.
  Com o jogador como dono, o PKHeX os acusa. O Ovo de Manaphy e a Latias ficam no nome do jogador.
- Os Regis são os do Platinum, no nível 30, com o dono do personagem que troca. A troca não aceita
  Ovo, o único apto a lutar nem o único que sabe um golpe de MO.
- Os donos dos Regis têm cinco Pokémon cada, dois níveis acima do mais forte da equipe (de 50 a 90).
- O progresso fica em marcas do save que o jogo original não usa.
- O Mystery Gift do jogo continua igual.

**Limite: Pokémon Bank.** Não dá para garantir que ele aceite os entregues pelo remix.

## Aprovadas para depois dos testes

Aprovadas pelo autor em 30/12/2026. Todas entram como opção desligada no início. Estão sendo programadas no ramo
`ideias`, separado do `sem-teste`. **Nada foi compilado nem testado.** A coluna da direita diz o que já está escrito.

| Função | O que o autor decidiu | Efeito no PKHeX | Situação |
|---|---|---|---|
| Missão do Kyogre | Começa assim que o jogador mostra o Groudon ao Oak. É uma missão, e no fim o jogador recebe um Kyogre legítimo | Sem problema previsto, conferido no código do PKHeX: cópia do encontro da HeartGold, com a Dalva como dona. Falta abrir um no programa | Programada: `kyogre_quest`, ajuste `9576` |
| Caderno de missões | Página na tela de baixo só com as pistas que o jogador já ouviu | Sem efeito | Programada: `quest_notes`, ajuste `9577` |
| Torneio dos Líderes | No Dojo, sem curar entre as lutas. O jogo pergunta o formato: 4 ou 8 batalhas | Sem efeito | Programada: `leader_cup`, ajuste `9575` |
| Safári sem espera | Os objetos fazem efeito completo logo depois de colocados | Legal, conferido antes de programar | Programada: `safari_now`, ajuste `9593` |
| Bolas do Kurt na hora | Ele entrega as Bolas logo depois de receber as Bolotas | Sem efeito | Programada: `kurt_now`, ajuste `9591` |
| Despedida do Silver | Depois do Red, última luta e cena curta em New Bark. As revanches da semana continuam | Sem efeito | Programada: `silver_farewell`, ajuste `9574` |

**Safári e PKHeX, conferido em 31/12/2026.** A tabela do PKHeX para a SoulSilver e para a HeartGold já traz todas as
espécies e níveis que os objetos atraem, na grama, no surfe e nas três varas, nas 12 áreas da ROM. Ele não guarda nem pede
quantos dias a área tem. Quem for capturado com a opção ligada fica igual a quem esperou os 250 dias.

**Kyogre, como fazer.** `ScrCmd_CheckKyogreGroudonInParty` pede na equipe um Kyogre com origem HeartGold (7) e um Groudon
com origem SoulSilver (8). O Kyogre da missão segue o método dos Regis (`CriaRegi`, ajuste `9585`): cópia do encontro
original, aqui o da HeartGold, no nível 50, na Torre Enterrada, com personalidade e IVs do mesmo sorteio e outro
Treinador como dono. Com os dois na equipe, o roteiro original do Oak entrega o Orbe Verde sem mudança, e o Rayquaza é o
de sempre. Na HeartGold, a missão é a inversa: entrega o Groudon da SoulSilver. As etapas, falas e equipes
da missão e da despedida do Silver estão em [roteiro/missoes.html](roteiro/missoes.html), aprovadas em 30/12/2026:

- **Dalva:** o mais forte fica dois níveis acima do mais forte do jogador (de 50 a 90), como nos Regis. O autor pediu o
  Kyogre na equipe. Ele entrou por último, no lugar do Lanturn. O Kyogre entregue continua sendo o do encontro, nível 50.
- **Silver:** equipe do 82 ao 85. As revanches da semana continuam depois da despedida.

## Selvagens das duas versões

Opção `both_versions`, pedida e aprovada em 31/12/2026, desligada no início. Ajuste `9582`, ainda não compilado. A lista de
espécies, lugares e chances está em [roteiro/versoes.html](roteiro/versoes.html). **Quem for capturado com ela ligada fica
ilegal no PKHeX, e desligar depois não conserta. Só batalhar não tem problema.**

- **Nome no menu:** “Duas versões (ILEGAL)”. O nome completo tem 160 pixels e a coluna só aceita 125; ele abre a explicação.
- **Encontros comuns:** cada vaga com um exclusivo da outra versão vale metade do tempo para cada uma. O sorteio acontece
  ao entrar na área e vale até sair. O nível é o da vaga da sua versão.
- **Enxames:** metade dos dias, com a espécie certa no rádio. Só mudam os da Rota 3 (Baltoy ou Gulpin) e da Rota 9 (Sableye
  ou Mawile). As tabelas têm outros, como o da Rota 42, mas o jogo nunca sorteia enxame nesses lugares.
- **Cabeçada:** metade, com os cinco pares fixos.
- **Pokédex e localizador:** mostram as duas espécies. No localizador, a chance já vem dividida.
- **Marca de versão:** o Pokémon continua marcado com a versão do jogo, por decisão do autor.
- A ROM da SoulSilver traz a tabela da HeartGold (`a/0/3/7`; a dela é `a/1/3/6`), com o mesmo formato. Dá para ler de lá.
  53 dos 142 lugares diferem: na grama, no surfe da Rota 41 e nos enxames. Pesca, Rock Smash e Safári são iguais.
- A tabela da Cabeçada (`a/2/5/2`) vem só na versão da SoulSilver. As trocas são cinco pares fixos, como Ledyba e Spinarak.
- PKHeX, conferido em `encounter_ss.pkl` e `encounter_hg.pkl`: os exclusivos da outra versão não existem nesses lugares.
  As exceções são de outros lugares: Sandshrew e Sandslash (Ekans e Arbok na HeartGold) no Safári, e as famílias de Caterpie
  e de Weedle no Concurso de Captura de Insetos.
- Junto com Johto mais cedo (`9580`), a troca dele vale por cima. Selvagens fortes (`9581`) muda o nível no fim. Com Johto
  mais cedo em “Só legais”, esta opção continua ilegal, e o menu diz isso.

## Sem decisão

Nenhuma função do port está sem decisão. Se uma atualização do port trouxer outra, ela
entra aqui, desligada e fora do menu, até ser escolhida.

O Wi-Fi Plaza continua fechado: o recurso não funciona no port.

## Como a regra é aplicada

- Valores fixos e iniciais: [`remix_cfg.h`](../port/ajustes/plataforma/remix_cfg.h).
  O que foi removido não volta nem escrevendo a chave no `config.txt`.
- Menu e painel: [`aplicar.py`](../port/ajustes/plataforma/aplicar.py). Ele para com
  erro se o port ganhar uma linha de menu sem decisão.
- Código do jogo: ajustes `95xx` em [`port/ajustes`](../port/ajustes/).

Duas dependências do port, ainda por resolver:

- reações do parceiro e festivais só funcionam com os Pokémon visíveis ligados;
- voar pelo mapa, onde encontrar, rastreador, aba de ovos e ajuda no concurso
  precisam do painel de toque.

## Vindas do emerald3ds

Funções do emerald3ds (commit `5c77e16`) que o port de HGSS não tem, até onde a
leitura do código mostra. As aprovadas entram como **opção, desligada no início**.

| Função | O que faz | Esforço | Decisão |
|---|---|---|---|
| Mudanças de atributo | O menu de batalha mostra o que subiu e desceu | médio | Opção |
| Clima e turnos | Turnos restantes do clima, Reflect, Light Screen e outros | médio | Opção |
| EXP por captura | Capturar também dá experiência | médio | Opção |
| Troca na captura | Com a equipe cheia, pergunta se quer trocar alguém | grande | Opção |
| Sem veneno no mapa | Pokémon envenenado não perde HP ao andar | pequeno | Opção |
| Sem ligações de conversa | Treinadores não ligam enquanto você anda; as da história continuam | pequeno | Opção |
| Aviso de Pickup | Avisa quando um Pokémon achou item após a batalha | pequeno | Opção |
| Guardar item ao soltar | O item do Pokémon solto volta para a bolsa | pequeno | Opção |
| Organizar bolsa | Um botão ordena o bolso por tipo e por nome | médio | Opção |
| Trocar itens entre a equipe | Passa o item de um Pokémon direto para outro | médio | Opção |
| Apelido no menu | Muda o apelido pelo menu do Pokémon | médio | Opção |
| Mais itens registrados | Até quatro; o HGSS tem dois | médio | Opção |
| Lista de frutas | Mostra as Berries plantadas e o tempo que falta | médio | Opção |
| Nome de quem fala | Etiqueta com o nome do NPC sobre a mensagem | grande | Opção |
| Selvagens que perseguem | Alguns dos visíveis correm atrás de você | médio | Fora |
| Animações de batalha | Movimento na espera e desmaio mais lento | médio | Fora |
| Nuzlocke | Registro das regras do desafio | grande | Fora |
| Randomizer | Sorteia Pokémon selvagens e outros | grande | Fora |

O esforço é uma estimativa pela leitura do código.

**Não precisam vir:**

- já no HGSS: atributos coloridos pela natureza, Pokémon que segue o jogador,
  dia e noite, golpes físicos e especiais separados;
- já decididas acima: Exp. Share, eficácia, RELEMBRAR, MTs e MOs, Repelente, IVs e
  EVs, PC, shiny, selvagens visíveis;
- sem relação com este jogo: mundo em voxel e seus efeitos.

**Licença.** O código do emerald3ds é CC BY-NC-SA 4.0, e a base deste projeto é
GPL-3.0. As duas não combinam: não se copia o código de um para o outro, a não ser
partes que você mesmo escreveu. As funções são refeitas aqui, o que já seria
preciso, porque os jogos são diferentes.

## Dos jogos atuais

QoL dos jogos lançados depois do HGSS que o port não tem e que ainda não estavam
nesta lista. Levantamento de 27/12/2026: o que o HGSS faz hoje foi conferido no código
quando há um arquivo citado; o esforço é uma estimativa. Decisões tomadas na mesma
data. **Prontas** (ajuste 9550): Centro Pokémon rápido, Bola Presenteada, Everstone,
vitaminas e Destiny Knot. Centro, loja e menu foram vistos no Azahar
(21 Poké Bolas renderam 2 de brinde); ovos e vitaminas, só no teste em C
[`teste_qol.py`](../port/ajustes/teste_qol.py). Faltam as outras quatro.

| Função | O que faria | Origem | Esforço | Decisão |
|---|---|---|---|---|
| Salvar automático | Salva ao trocar de área, além do salvar normal | Sword e Shield | grande | Fora |
| Última Bola | Um botão na batalha lança de novo a última Poké Bola usada | Sun e Moon em diante | médio | Ligada |
| Curar a equipe | Um botão gasta os remédios da Bolsa e cura todos | Scarlet e Violet | médio | Ligada |
| Usar vários de uma vez | Escolhe quantos Rare Candies ou vitaminas usar | Sword e Shield | médio | Ligada |
| Vitaminas sem limite de 100 | Vão até o máximo do atributo; hoje param em 100 (`use_item_on_mon.c`) | Sword e Shield | pequeno | Opção |
| Bola Presenteada a cada 10 | Hoje é só uma por compra (`shop_menu.c`) | Sun e Moon em diante | pequeno | Ligada |
| Centro Pokémon rápido | Atendimento com menos falas | Scarlet e Violet | pequeno | Ligada |
| Mover vários no PC | Seleciona um grupo e move de uma vez | Black e White em diante | grande | Fora |
| Buscar no PC | Procura por espécie, tipo ou marca | X e Y em diante | grande | Fora |
| Evoluir quando quiser | Quem já pode evoluir evolui pelo menu | Legends: Arceus | médio | Fora |
| Trocar a Habilidade | Entre as duas da espécie, como a Ability Capsule | X e Y | médio | Fora |
| Mudar o efeito da natureza | Como as Mints; muda os atributos, não a natureza | Sword e Shield | grande | Fora |
| Treino extremo | Leva os IVs ao máximo no nível 100, como o Hyper Training | Sun e Moon | grande | Fora |
| Everstone garantida | Sempre passa a natureza ao ovo; hoje é por sorteio (`get_egg.c`) | Black 2 e White 2 | pequeno | Ligada |
| Destiny Knot | Passa cinco IVs dos pais ao ovo, em vez de três | X e Y | pequeno | Opção |
| Bola herdada | O filhote nasce na Bola da mãe | X e Y | médio | Fora |
| Oval Charm e Shiny Charm | Mais ovos e mais chance de shiny ao completar a Pokédex | Black 2 e White 2 | médio | Opção |
| Pular cenas | Botão para pular as cenas longas | Sword e Shield | grande | Fora |

Oval Charm e Shiny Charm entram como um bônus por completar a Pokédex, sem item novo:
um item que não existe no HGSS atrapalharia trocas e editores de save.

**Legalidade**, conferida no código do PKHeX:

- Vitaminas acima de 100: o PKHeX acusa EVs acima de 100 sem a experiência
  correspondente. O menu precisa avisar.
- Bola herdada: na Geração 4, quem nasce de ovo só pode estar na Poké Bola comum.
- Habilidade e natureza saem do PID. Mudá-las pede outro PID, o que só seria legal em
  Pokémon nascido de ovo.

## Das hackroms Recharged

Pokémon Recharged Yellow e Recharged Emerald, de Jaizu, são versões melhoradas para GBA.
As listas vêm das páginas do PokéHarbor
([Yellow 1.8.0](https://www.pokeharbor.com/2022/09/pokemon-recharged-yellow/),
[Emerald 2.2.5](https://www.pokeharbor.com/2024/08/pokemon-recharged-emerald/)), lidas em
27/12/2026, e não da documentação do autor. Só as ideias interessam: nada do código deles
entra aqui. O esforço é uma estimativa. Decisões do autor em 28/12/2026; as aprovadas entram
como **opção, desligada no início**.

| Função | O que faria | Esforço | Efeito no PKHeX | Decisão |
|---|---|---|---|---|
| Modos Fácil e Desafio | O jogador escolhe a dificuldade; no Desafio, líderes, Elite Four e chefes têm equipes melhores | médio; as equipes mais fortes já existem na opção `Harder bosses` ([CHEFES.md](CHEFES.md)) | nenhum | Fora |
| Limite de nível | Até a próxima insígnia, ninguém passa do nível do líder | médio | nenhum | Opção |
| EXP extra | Mais experiência, que cresce com as insígnias. Reduz o treino repetitivo | pequeno | nenhum | Opção: até o dobro |
| Fugir com um botão | Sai na hora da batalha selvagem | pequeno | nenhum | Fora |
| Troca às cegas | Pergunta se quer trocar, sem dizer qual Pokémon vem | pequeno | nenhum | Fora |
| Revanche diária dos líderes | Sem depender do dia e da hora de cada um | médio | nenhum | Opção |
| Perder menos dinheiro | Ao perder uma batalha | pequeno | nenhum | Fora |
| Tipo do Hidden Power | Mostrado no resumo | pequeno | nenhum | Opção |
| Ícones de shiny | Uma estrela no ícone, na equipe e no PC | médio | nenhum | Opção |
| Day-Care direto para o PC | Com a equipe cheia, o Pokémon vai para uma caixa | médio | nenhum | Opção |
| Itens segurados na Pokédex | Mostra o que a espécie pode trazer | médio | nenhum | Opção |
| Árvores cortadas | Não voltam a crescer | médio | nenhum | Fora |
| Lures | Item que atrai os Pokémon raros da área | médio | nenhum, se usar os encontros da própria área | Fora |
| Cor própria | Pequena variação de cor por Pokémon, como em Pokémon Stadium | grande | nenhum, é só visual | Fora |

**Já temos ou já aprovamos:** aviso de Repelente, MO sem ensinar, esquecer MOs, DexNav,
Everstone, brinde das 10 Poké Bolas, Exp. Share, trocar itens, quatro itens registrados,
aviso de Pickup, desligar ligações, texto rápido, tipo e categoria do golpe na batalha.
**Já recusados:** Nuzlocke, conquistas, Mints e treino extremo.

## Funções novas programadas (28/12/2026)

Ajustes [`9561`](../port/ajustes/9561_remix_funcoes.py) a
[`9566`](../port/ajustes/9566_remix_avisos.py). Todas ficam na aba REMIX do menu (L + R + Y).

| Função | Chave no `config.txt` | No início | Como usar |
|---|---|---|---|
| EXP extra | `exp_mult` | Desligado | 1,25X, 1,5X ou 2X |
| Compart. Exp. | `exp_share6` | Desligado | Geração 6 ou Equilibrado, só com o item. Um aviso diz que o resto da equipe ganhou EXP |
| Exp. Share no início | `exp_share_start` | Desligado | Vale desde o primeiro Pokémon, como se você já tivesse o item. Sozinha, usa a Geração 6 |
| Ovos rápidos | `egg_one_cycle` | Desligado | O Ovo da equipe passa a ter um ciclo só e nasce em até 510 passos, qualquer que seja a espécie |
| Limite de nível | `level_cap` | Desligado | Até a próxima insígnia |
| EXP por captura | `catch_exp` | Desligado | Automático |
| Sem veneno no mapa | `no_field_poison` | Desligado | Automático |
| Aviso da Habilidade Pegar | `pickup_note` | Desligado | De volta ao mapa, uma etiqueta no alto diz quem achou o quê, um de cada vez, como no emerald3ds. Vale também para Coleta de Mel |
| Guardar item ao soltar | `release_item` | Desligado | Ao soltar no PC |
| Tipo do Poder Oculto | `hp_type` | Desligado | No resumo e na batalha |
| Sem ligações de conversa | `no_idle_calls` | Desligado | As da história continuam |
| Relembrar golpes | `relearn` | Desligado | RELEMBRAR no menu do Pokémon; “+ evoluções” soma os golpes das formas anteriores |
| Apelido no menu | `party_rename` | Desligado | APELIDO no menu do Pokémon |
| Trocar itens entre a equipe | `swap_items` | Desligado | TROCAR no menu do item |
| Curar a equipe | `party_heal` | Ligado | Y duas vezes na tela da equipe |
| Usar vários de uma vez | `use_many` | Ligado | Escolhe a quantidade ao usar Doce Raro ou vitamina |
| Última Bola | `last_ball` | Ligado | Botão no menu da batalha com a Bola e quantas restam; o toque joga. L mostra a Bola, e L de novo joga. Some quando o selvagem está fora de alcance (Voar, Cavar) ou com Substituto, como a Bolsa recusa; nunca escolhe a Bola Mestra |
| Escolher a Bola | `pick_ball` | Desligado | Botão com uma seta ao lado da Última Bola (ou SELECT) abre a lista das Bolas, com toque; a escolhida passa a ser a do botão. A Bola Mestra fica só na Bolsa. Precisa da Última Bola ligada. Ideia do menu do emerald3ds; ajuste `9572` |
| Atributos, clima e turnos | `battle_field` | Desligado | Etiquetas no menu da batalha e página CAMPO no Y |
| Organizar a Bolsa | `bag_sort` | Desligado | Por tipo ou por nome, ao abrir. A nova ordem fica no save |
| Mais itens registrados | `more_reg` | Desligado | Y abre a lista, com toque; R + Y e L + Y usam os dois últimos. O save só guarda dois: estes ficam no `config.txt` |
| Passos do Repelente | `repel_steps` | Desligado | Quantos passos faltam, no canto da tela de cima |
| Da Creche para o PC | `daycare_pc` | Desligado | Com seis na equipe |
| Tempo das Frutas | `berry_time` | Desligado | Aviso no aparelho dos vasos |
| Bolas do Kurt na hora | `kurt_now` | Desligado | O Kurt entrega as Bolas na mesma conversa. Quem já estava esperando recebe na conversa seguinte. Sem efeito no PKHeX: são as mesmas Bolas. Ajuste `9591`, ainda não testado |
| Safári sem espera | `safari_now` | Desligado | Os objetos valem como depois de 250 dias. Os dias do save não mudam: desligar volta ao ponto em que cada área estava. Com a opção ligada, o Baoba não liga para avisar de Pokémon novos, porque nada mais muda com os dias. Capturas legais no PKHeX. Ajuste `9593`, ainda não testado |
| Despedida do Silver | `silver_farewell` | Desligado | Depois da primeira vitória sobre o Red, o rival espera em New Bark, ao lado do laboratório. Equipe do 82 ao 85, com o inicial que ele tem no save. Vencido, ele entra no laboratório pela porta e não volta; as revanches da semana continuam. Usa uma marca do save (`0x59`) que o jogo não usa. Sem efeito no PKHeX. Ajuste `9574`, ainda não testado |
| Torneio dos Líderes | `leader_cup` | Desligado | Com as 16 Insígnias, o homem do Dojo de Saffron oferece um torneio de 4 ou 8 batalhas. Os Líderes são sorteados do mais fraco ao mais forte, e Blue é sempre a final. Valem as equipes das revanches com os níveis a mais (até 75; Blue, 82), mesmo com as equipes difíceis desligadas. Não há cura entre as lutas, mas os itens da Bolsa valem dentro delas, e dá para parar depois de cada vitória. Cada vitória paga o prêmio da revanche; não há outro prêmio nem limite por dia. Perder leva ao Centro Pokémon. Não grava nada no save. Sem efeito no PKHeX. Ajuste `9575`, ainda não testado |
| Missão do Kyogre | `kyogre_quest` | Desligado | “O outro lado do mito”. Com o Groudon capturado, o Oak manda ao Sr. Pokémon, e ele, à Dalva, no porto de Olivine. Ela pede para ver o Groudon e luta na Torre Enterrada, com seis Pokémon, o mais forte dois níveis acima do seu (de 50 a 90). A vitória dá o Kyogre dela, nível 50. Com os dois na equipe, o Oak entrega o Orbe Verde, como no original. Kyogre da HeartGold, sem problema previsto no PKHeX. Só na SoulSilver. Ajuste `9576`, ainda não testado |
| Caderno de missões | `quest_notes` | Desligado | SELECT no mapa abre uma página na tela de baixo com as pistas já ouvidas das missões de Pokémon de evento e da missão do Kyogre: o lugar, a pista e se já foi feita. As que faltam vêm primeiro. Uma pista é anotada quando o entregador de verde a conta ou quando você fala com a pessoa da missão, mesmo com a opção desligada. Missão não ouvida nem aparece. Sem prêmio. Ajuste `9577`, ainda não testado |
| Revanche diária | `daily_leaders` | Desligado | Ligar para o líder, com as 16 insígnias; uma vez por dia cada |
| Pokémon de evento | `event_mons` | Desligado | Missões depois da Liga; o entregador das lojas dá as pistas |
| Veteranos | `veterans` | Desligado | 19 treinadores na Rota 28, no Monte Prata e na Caverna Cerulean, depois da Liga; uma luta por dia com cada um. Sem efeito no PKHeX. Lista em [VETERANOS.md](VETERANOS.md); ajuste `9586` |
| **Selvagens fortes (ILEGAL)** | `strong_wild` | Desligado | Selvagens de 60 a 70 no Monte Prata e na Caverna Cerulean. **Quem for capturado com a opção ligada fica ilegal no PKHeX**, porque o nível não existe ali no jogo original; desligar depois não conserta. Só batalhar não tem problema. Ajuste `9581` |
| **Selvagens das duas versões (ILEGAL)** | `both_versions` | Desligado | Os exclusivos da outra versão também aparecem, com metade da chance: na grama, no surfe da Rota 41, na Cabeçada e em metade dos dias de enxame. Os da sua versão continuam. **Quem for capturado com a opção ligada fica ilegal no PKHeX**, porque não existe ali na sua versão; desligar depois não conserta. Só batalhar não tem problema. Ajuste `9582`, ainda não testado |
| Itens na Pokédex | `dex_items` | Desligado | Aviso ao abrir DETALHES de uma espécie capturada |
| Bônus da Pokédex | `dex_bonus` | Desligado | Com a Nacional completa: Ovos como no Oval Charm e o triplo da chance de shiny |
| Estrela nos shiny | `shiny_icon` | Desligado | Equipe, PC e batalha |
| Trocar na captura | `catch_swap` | Desligado | Com seis na equipe, escolhe quem sai logo depois da batalha |
| Nome de quem fala | `speaker_name` | Desligado | Etiqueta só nas falas que já traziam “Nome: ” no texto |
| Parceiro no cartão | `card_mon` | Desligado | O primeiro da equipe ao lado do personagem, no cartão do menu inicial. Ainda não testado, como as cinco abaixo |
| Equipe no cartão | `card_team` | Desligado | As insígnias de Johto e a equipe se revezam a cada 4 segundos |
| Cartão: linha 1 | `card_line1` | Saldo | Ou passos, Ovos chocados, capturas ou vitórias na Liga |
| Cartão: linha 2 | `card_line2` | Local | As mesmas escolhas |
| Estrelas do cartão | `card_stars` | Desligado | R vira o cartão: vencer a Liga, completar a Pokédex Nacional (sem os míticos), 100 vitórias seguidas na Fronteira, ter o melhor recorde em todas as provas do Pokéathlon e ganhar a coroa de Folhas Brilhantes |
| Foto do cartão | `card_photo` | Desligado | SELECT salva um PNG em `cartoes`, no cartão SD, com o Nº ID |

Cuidados tomados:

- **Ovos rápidos** e **Exp. Share no início** não deixam marca no Pokémon: o PKHeX não tem o que acusar.
- **Trocar na captura** não deixa sair o único que sabe um golpe de MO, para ninguém ficar preso.
- Pokémon que vai para o PC com Carta devolve a Carta em branco à Bolsa, porque as Caixas não guardam Cartas.
- **Bônus da Pokédex** sorteia outro PID inteiro, com a natureza da Everstone respeitada: os shiny continuam legais.

Vistas no emulador em 28/12/2026, menos três: bônus da Pokédex, sem ligações de conversa e aviso da
Habilidade Pegar. Nenhuma foi testada ainda no New 3DS.

## Marcas do save usadas pelo remix

Conferidas em 31/12/2026 nos mapas (`files/fielddata/eventdata` e a ROM), nos roteiros, no código em C e no assembly.
Nenhuma se repete entre os ajustes. O jogo tem 2.912 marcas (`0x000` a `0xB5F`) e apaga `0xAA0` a `0xB5F` todo dia.

| Marca | Ajuste | Para que serve | O jogo usa? |
|---|---|---|---|
| `0x40` a `0x4D` | 9585, missões | Presente recebido, uma por Pokémon | Não |
| `0x4E` | 9585 | Recebeu o Ovo de MANAPHY | Não |
| `0x4F` | 9585 | Recebeu a encomenda (Pedra Enigma) | Não |
| `0x50` e `0x51` | 9585 | Noites do JIRACHI | Não |
| `0x52` a `0x54` | 9585 | Venceu os donos dos Regis | Não |
| `0x55`, `0x56` e `0x58` | 9585 | Trocou pelos Regis | Não |
| `0x59` | 9574, Silver | A despedida já aconteceu | Não |
| `0x5A` a `0x5D` | 9576, Kyogre | Oak, Sr. Pokémon, porto e batalha vencida | Não |
| `0x900` a `0x910` | 9577, caderno | Pistas já ouvidas | Não |
| `0x911` | 9576, Kyogre | Recebeu o KYOGRE | Não |
| `0xB00` | 9585 | JIRACHI: já dormiu hoje. Apagada todo dia | Não |
| `0xB10` a `0xB22` | 9586, veteranos | Já lutou hoje, uma por treinador. Apagadas todo dia | Não |

**Não usar:** `0x57` esconde um personagem na Rota 44, `0x5E` esconde um em Olivine e `0x61` é usada pelo código. As marcas
`0x900` a `0x911` ficam no fim da faixa dos treinadores (`0x550` mais o número); o último treinador do jogo usa `0x831`.

O remix não cria variáveis. Estas são do jogo:

| Variável ou marca | Ajuste | O que o remix faz |
|---|---|---|
| `VAR_SCENE_EMBEDDED_TOWER` | 9576 e 9577 | Só lê: etapa da Torre Enterrada |
| `VAR_UNK_4131` | 9574 e 9585 | Só lê: já venceu o Red |
| `VAR_UNK_4097` | 9587 | Só lê: cena da Rota 34 |
| `FLAG_GAME_CLEAR`, `FLAG_UNK_0BC`, `FLAG_GOT_RED_SCALE` e `FLAG_EXCHANGED_RED_SCALE` | 9574, 9576, 9585 e 9586 | Só lê: Liga vencida, fala do Oak e Escama Vermelha |
| `VAR_UNK_404C` | 9585 | Grava ao entregar o ARCEUS, como o presente original |
| `VAR_UNK_4043` | 9585 | Grava ao entregar a Pedra Enigma, como o presente original |
| `VAR_TEMP_x4005` | 9587 | Zera a cena do guarda da Liga; é temporária, vale só no mapa |

## Encontros selvagens otimizados

Pedido em 27/12/2026: **opção**, desligada no início, que antecipa os Pokémon de Johto que
só aparecem no pós-jogo. O plano está em
[BALANCEAMENTO.md](BALANCEAMENTO.md#encontros-selvagens-otimizados) e a proposta, em
[ENCONTROS.md](ENCONTROS.md).

## Abertura e menu do 3DS

Pedido em 27/12/2026:

- **Tela de créditos do port:** saiu da abertura (`credits_splash` fixa em 0). Os créditos estão em [CREDITOS.md](CREDITOS.md).
- **Lugia do menu HOME:** ganhou contorno preto. O banner continua com até 1.000 triângulos, o tamanho que já rodou no
  menu HOME; os triângulos que nunca aparecem deram lugar ao contorno (`port/ajustes/plataforma/remix_contorno.py`).
  Visto no New 3DS em 27/12/2026: rodou, mas o contorno falhava no dorso e na cabeça, e os olhos não apareciam. Agora ele
  cresce no plano da tela, com largura quase igual em volta; a pupila ficou maior; e a estrela que cobria o rosto saiu do
  logotipo.
  Em 28/12/2026 o New 3DS travou com o pacote versão 8, que tinha este Lugia, e a imagem não apareceu. Causa não
  confirmada; um banner do Lugia maior já tinha travado o menu HOME do autor do port. O pacote versão 9 usa o banner
  parado; o `compilar.sh` já o escolhe (`BANNER=flat`). Em 28/12/2026 o pacote versão 11, com ele, abriu no New 3DS.
- **Imagem e som do menu HOME:** o banner parado mostra o logo provisório do remix (`remix_banner.png`) e toca a música do
  encontro com o Lugia, com o grito por cima. O som é tirado da ROM de cada pessoa na montagem (`remix_som.py`) e não fica
  no repositório. Se falhar, a montagem avisa e usa o toque do port. O ícone (`remix_icon.png`) é a cabeça do Lugia com as
  ondas de som, e o jogo aparece como “SoulSilver Remix”. Logo, ícone, música e grito foram
  conferidos no New 3DS em 28/12/2026. Antes, o ícone antigo ficava no lugar do novo, porque todos os `.cia` tinham a mesma versão (0.1.0); agora ela vem da data da montagem.

## Medida do MAGIKARP em centímetros

O Guru da Pesca, no Lago da Fúria, mostra o tamanho em centímetros quando o jogo está em português.
A conta e o recorde salvo não mudam (`port/ajustes/9595_remix_magikarp.py`).

## Fala Fácil em ordem alfabética

Pedido em 28/12/2026: as listas por grupo e por letra seguem a ordem do português, sem contar
acentos. GOLPE vai de A a L e GOLPE 2, de M a Z, pelos nomes em português. Na lista por letra,
palavras de texto igual aparecem uma vez só. Quando o jogo está em inglês, a ordem é a original.
Saves e trocas não mudam (`port/ajustes/9599_remix_fala_facil.py`).

## Acentos no teclado de nomes

Pedido em 30/12/2026: a quarta fila do teclado, vazia no original, tem Á À Â Ã É Ê Í Ó Ô Õ Ú Ç Ü, em maiúsculas e
minúsculas. Vale para o jogador, o rival, os apelidos, as Caixas e os grupos, nos dois idiomas. Nenhuma outra tecla muda.
Ainda não foi compilado nem visto no jogo. O PKHeX conhece essas letras na 4ª geração e não tem regra contra elas. Não foi
conferido como o nome aparece num cartucho japonês ou coreano (`port/ajustes/9573_remix_teclado.py`).

## Defeitos do port achados nos testes

Corrigidos em 28/12/2026 e vistos no emulador:

- **Caixa de salvar das recepções:** o nome do jogador saía como “TEMPO:” (`port/ajustes/9560_remix_bugs.py`).
- **Fala Fácil:** a caixa de texto subia e cobria uma linha da lista de palavras (`port/ajustes/plataforma/aplicar.py`).
- **Texto nítido:** no Palco de Batalha, VOADOR saía do lugar.
- **Efetividade:** a conta do aviso tem teste próprio, com 30 casos, em [`teste_efeito.py`](../port/ajustes/teste_efeito.py).
- **Efetividade em dupla:** golpes como Dança Pétala marcavam o próprio Pokémon.
- **Busca DexNav:** só acha Pokémon com os Selvagens visíveis ligados; agora o painel avisa.
- **Menu inicial:** “Online Settings” virou AJUSTES DE CONEXÃO (`port/ajustes/9596_remix_menu_conexao.py`).

- **Quadrado preto ao abrir e fechar o resumo** (filmado no New 3DS em 28/12/2026). Nos menus largos, só o centro da tela
  escurecia na troca, e as laterais continuavam acesas. Agora a tela inteira escurece junto, e o botão CAIXAS também some
  (`port/ajustes/plataforma/aplicar.py`). Medido no emulador: de 4 quadros errados em cada troca para nenhum.
- **Barras nas laterais ao entrar em lugares com ilustração** (visto pelo autor no New 3DS em 29/12/2026, na Torre do Sino).
  A ilustração cobre só o centro, e as laterais mostravam o cenário e uma neblina calculada por engano. Agora ficam pretas
  com ela, e o cenário surge junto com o centro (`port/ajustes/plataforma/aplicar.py`). Visto no emulador.
- **Personagem fora do lugar ao entrar em casas** (filmado no New 3DS em 28/12/2026, na escola de Violet). Para chegar a 60
  quadros, o port desenha uma imagem entre duas do jogo e podia confundir duas pessoas iguais a um bloco de distância. O
  limite caiu de 19 para 10 pixels (`port/ajustes/plataforma/aplicar.py`). No teste da conta, o erro foi de 8 pixels para
  zero, com o andar e o correr iguais. Falta confirmar os três no New 3DS.
- **Travada ao mudar opções** (visto no New 3DS em 28/12/2026). O menu L + R + Y lia, gravava e relia o `config.txt` do cartão
  para cada opção mudada, com o jogo parado. Agora a opção vale na memória, e uma tarefa grava tudo de uma vez, 0,4 s depois
  da última mudança. HOME, tampa e saída gravam antes ([`remix_grava.h`](../port/ajustes/plataforma/remix_grava.h), com
  teste em `teste_grava.c`). Confirmado no New 3DS em 28/12/2026.
- **Listras nas laterais** (visto no New 3DS em 28/12/2026). Nas piscadas da entrada e na saída da batalha, as bordas da tela
  larga ficavam escuras por 2 quadros depois que o centro clareava. O port segurava o último escurecimento de propósito; agora
  as laterais seguem o centro (`port/ajustes/plataforma/aplicar.py`). Medido no emulador: 6 quadros antes, nenhum depois.
  Confirmado no New 3DS em 28/12/2026.
- **Silhueta preta na colheita** (visto no New 3DS em 28/12/2026). Ao colher uma Bolota, o personagem ficava preto por um
  quadro. No DS, a imagem nova chega à memória de vídeo antes de a tela ser montada; o port desenha na hora, e ela chegava
  um quadro depois. Agora a cópia é feita no momento do pedido (`port/ajustes/9594_remix_imagem_na_hora.py`).
- **Etiqueta com o nome** de quem fala: menor e com a mesma moldura escolhida para a caixa de diálogo
  ([`remix_fala.h`](../port/ajustes/plataforma/remix_fala.h)).
- **Avisos em inglês** que estavam escritos no código: o do PC em qualquer lugar (ajuste `9592`) e mais 44, como o de shiny
  por perto e os itens que o parceiro acha ([`avisos_pt.py`](../port/ajustes/plataforma/avisos_pt.py)).

## Pedras de evolução em Goldenrod

Pedido em 27/12/2026: vender as pedras em Goldenrod, liberadas conforme o número de
insígnias. As insígnias e os preços propostos estão em [ENCONTROS.md](ENCONTROS.md).

## Suas ideias

| Mudança | O que faz | Situação |
|---|---|---|
| | | |
