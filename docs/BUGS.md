# Problemas do jogo original

O que o remix corrige do HeartGold e SoulSilver originais. Correções entram
**ligadas**, com opção de voltar ao original quando mudam algo que o jogador
percebe.

Lidos na nossa decompilação e conferidos no código do port, que usa uma versão mais
antiga.

## Lentidão

O jogo atualiza a lógica 30 vezes por segundo (`src/main.c` espera dois quadros da
tela por volta). Os tempos abaixo são contas a partir do código, não medições.

### Barra de HP

Com 48 ou mais de HP máximo, a barra muda **1 ponto por atualização**:

| Dano | Hoje | Corrigido |
|---|---|---|
| 100 de 100 | 3,3 s | 1,6 s |
| 300 de 300 | 10 s | 1,6 s |
| 714 de 714 (Blissey) | 24 s | 1,6 s |

Abaixo de 48, o original já anda 1 pixel por vez. Por isso o começo do jogo não
parece lento, e o fim sim.

- [x] **Correção escrita:** a barra anda sempre 1 pixel por passo
      ([`port/ajustes/9500_remix_barra_hp.py`](../port/ajustes/9500_remix_barra_hp.py)).
      Só muda a animação, não o valor. Testada com o código C do port, de 48 a 714
      de HP máximo: até 49 passos, sempre no valor certo.
- [x] Conferida numa batalha no Azahar: Synthesis num Pokémon de 321 de HP, de 100
      para 260. Original: 5,2 s. Corrigida: 0,8 s. O valor final é o mesmo.
- [ ] Conferir no New 3DS, também com a barra descendo.

A decompilação já traz essa correção desligada (`FAST_HP_BARS`), mas ela também
altera a barra de EXP. A nossa deixa a de EXP como no original.

O port tem uma barra 3 vezes mais rápida, mas presa à opção que pula as animações
de golpe (`battle_anim_speed`). A nossa vale sozinha.

### Outras esperas encontradas

| Espera | O que o código faz | Proposta |
|---|---|---|
| Mensagens de batalha | 380 pontos dos roteiros param cerca de 1 s depois do texto. A, B, X, Y ou um toque pulam, menos em batalhas com outro jogador | Opção de reduzir a pausa |
| Clima | A mensagem e a animação se repetem a cada turno, e cada Pokémon atingido tem seu texto, sua pausa e sua barra de HP | Opção de pular a animação repetida; a barra corrigida já ajuda |
| Entrada na batalha | Pausa fixa de cerca de 4 s na abertura contra selvagens | Medir antes de mexer: cobre a animação |
| Salvar | Grava os dados do jogador e as caixas do PC; com 6 caixas alteradas ou mais, o jogo trata como gravação grande | Medir: no 3DS a gravação vai para o cartão SD, não para o cartucho |

Só a barra de HP é tratada como defeito. As outras são ritmo do jogo, e por isso
entram como opção.

### Lentidão do port

Medido no Azahar 2127.1.1 com o mesmo save e o mesmo trajeto. Os tempos são do
3DS emulado: servem para comparar versões, não para garantir a velocidade do
New 3DS.

| Onde | Antes | Agora | Situação |
|---|---|---|---|
| Tela de título | 14 fps | 27 a 29 fps (o jogo roda a 30) | Corrigido |
| Campo, com a tela de baixo original | 23 fps | 42 a 59 fps, como no port com o painel | Corrigido |
| Entrada na batalha | quadros de 133, 130, 211 e 75 ms | até 57 ms; a primeira batalha com o cartão novo ainda tem um de 170 e um de 70 ms | Corrigido |
| Entrada no mapa ao carregar o save | um quadro de cerca de 500 ms, dentro de uma parada de 0,8 a 0,9 s | esse quadro caiu para 380 ms | A investigar |

**Tela de título.** O brilho e o texto piscante usam transparência, que a GPU do
port recusa na tela larga. O logotipo era então montado na CPU, pixel por pixel,
em 41 ms por quadro. `RemixTitle2D` guarda as camadas prontas e só refaz as
cores. A imagem é a mesma: 3.000 telas sorteadas e as capturas do jogo não têm
nenhum pixel diferente. Código em `port/ajustes/plataforma/remix_titulo.h`; o
teste é `teste_titulo.cpp`, na mesma pasta.

**Campo.** O port marca a memória de vídeo inteira como alterada em todo quadro.
Com o painel de toque dele ligado isso não aparece, porque o painel cobre a tela
de baixo. Sem o painel, a tela original era redesenhada na CPU a cada quadro
(27 ms). O remix começa com `bottom_vramgen=0`: a tela só é redesenhada quando a
comparação de blocos, paletas, sprites e registradores acusa mudança. O número
de quadros varia porque o port não cria quadros intermediários quando nada se
move; o jogo em si fica estável em 33,3 ms por atualização.

**Entrada na batalha.** Eram duas causas, as duas com a tela já escura:

- *Liberar memória.* A cada bloco devolvido, a `libntrsystem` varria 8.192
  posições de tabelas quase vazias; era a maior parte dos dois quadros de 130 ms
  da saída do campo. Agora a busca para na última posição em uso
  (`port/ajustes/9530_remix_liberar_memoria.py`). O que é liberado não muda:
  `teste_liberar.py` compara as duas versões em 400 mil operações por tabela. O
  ganho vale para toda tela que libera muita coisa.
- *Leitura do cartão.* O port adianta a leitura do que uma batalha costuma usar,
  mas só aprendia o que era lido antes do início dela; os arquivos da batalha vêm
  logo depois e nunca eram adiantados (180 ms por sessão). Agora ele aprende
  também os 4 s seguintes. O aprendizado fica no `prefetch.bin`, então só a
  primeira batalha de todas ainda lê na hora.

Conferido no Azahar: duas batalhas seguidas, mochila, fuga e volta ao campo.
Falta testar batalha contra treinador e medir no New 3DS. Restam quadros de 70 a
100 ms ao abrir menus da batalha pela primeira vez.

**New 3DS.** Em 26/12/2026 o autor do remix testou a build com as duas correções
(sha1 do `.3dsx`: `4f9d8427`) e relatou que parece funcionar normalmente. Foi uma
impressão geral, sem medir quadros por segundo.

O autor do port também cita quedas em transições, em algumas batalhas e na
primeira visita a cada mapa. Ficam na Fase 10.

- [ ] No Azahar, com teclas simuladas, o menu aberto com X fecha sozinho depois de
      1 a 2 s, também no port sem mudanças. Conferir no New 3DS com botões de verdade.
- [ ] Medir no New 3DS o título, o campo, as transições e as batalhas.

### Imagem do port

- [x] No resumo do Pokémon, o texto da tela saía por cima da caixa de IVs e da lista
      de fitas. Corrigido em `port/ajustes/plataforma/aplicar.py` e conferido no Azahar.
- [x] Palavras a até 24 px uma da outra na mesma linha viravam um bloco só, e as da
      direita saíam do lugar (LENTA, MÉDIA e RÁPIDA nas opções). O limite passou a
      16 px no mesmo arquivo; conferido no Azahar.
- [x] Tela larga desalinhada. No PC, a caixa de golpes ficava longe da borda direita; na
      equipe, a barra do item só chegava às bordas no topo. Corrigidas no mesmo arquivo;
      conferidas no Azahar.
- [x] A fala do vendedor sumia da caixa quando o menu Comprar/Vender abria. O texto
      nítido do port tirava as letras da imagem e não as devolvia quando o jogo soltava a
      janela com a caixa ainda na tela. Corrigido no mesmo arquivo; conferido no Azahar.
- [ ] Nas caixas de batalha, algumas letras do nome do Pokémon apareciam cortadas (PIDGEY e PIDGEOTTO, New
      3DS, 30/12/2026). Pela foto, só alguns blocos de 8x8 do nome iam para o texto nítido, e o resto ficava na
      imagem ampliada. Causa provável: o jogo não dizia a camada dessa janela, e o texto nítido lia um valor
      qualquer (`9589`). Além disso, um texto reconhecido só em parte agora fica todo na imagem
      (`aplicar.py`). Quando o nome inteiro não era reconhecido, ele saía borrado, pela mesma causa. A lista de
      blocos do texto nítido também dobrou, para um nome não perder só uma parte. Falta compilar e ver.
- [ ] Laterais piscando na evolução e na troca (New 3DS, 30/12/2026). Na evolução, o port ainda se achava em
      batalha e repetia blocos soltos do fundo; na troca, cada lado passava da cor da borda para o preto.
      Agora as duas continuam a cor da borda da imagem, linha por linha (`aplicar.py` e `9587`). Falta
      compilar e ver.
- [ ] Luzes de Ecruteak duplicadas por um instante, à noite (vídeo do autor, 30/12/2026). Com os 60 quadros
      ligados, o port cria uma imagem entre dois quadros e às vezes juntava uma luz com a vizinha igual. Ela
      aparecia no meio do caminho entre as duas. O objeto agora é reconhecido pela forma, e um que aparece
      repetido só faz par de perto (`aplicar.py`). A simulação repete o defeito e some com a correção. Falta
      compilar e ver.
- [ ] Na loja, a faixa com a descrição do item continua com a largura do DS, no meio da
      tela larga. Agora ela segue até as bordas da tela, com a mesma cor de cada linha; no modo NATIVE, também
      embaixo (`aplicar.py`). Falta compilar e ver.

## Erros corrigidos

Ajuste [`9560_remix_bugs.py`](../port/ajustes/9560_remix_bugs.py). Os marcados com
**opção** seguem "Fix original bugs", na aba BATTLE (`bug_fixes`, começa ligada); os
outros valem sempre.

| Problema | No jogo original | Opção |
|---|---|---|
| Heavy Ball | Todo Pokémon abaixo de 204,8 kg perdia 20 na taxa de captura; a penalidade era só para os de menos de 102,4 kg | sim |
| Fire Fang | Acertava quem tem Wonder Guard mesmo sem ser supereficaz: está na lista dos golpes que carregam, no lugar da Shadow Force | sim |
| Clima ácido | Se o Pursuit derrubasse quem estava trocando, o roteiro subtraía o número desse Pokémon do clima: granizo (64) virava 63, que é chuva, areia e sol permanentes. Pelo código, também ocorre sem outro jogador | sim |
| Rage | Usar outro golpe depois de Rage apagava todas as outras condições, até Transform. Era assim que se guardavam golpes impossíveis, que o PKHeX acusa | sim |
| Pressure | Counter, Mirror Coat, Metal Burst, Magic Coat e Snatch recuperavam 1 PP ao trocar de Pokémon | sim |
| Ícone de condição | Own Tempo e Oblivious apagavam o ícone de veneno, queimadura etc., que continuava valendo. O item de treinador que cura só a confusão fazia o mesmo | sim |
| IA: troca após nocaute | A nota de cada Pokémon voltava a zero ao passar de 255, e a IA escolhia mal | sim |
| IA em duplas | Conferia duas vezes o tipo 1 do parceiro do alvo e ignorava o tipo 2 | sim |
| Ligações do Pokégear | As aleatórias ocorriam 1 ponto percentual a mais que o previsto | sim |
| Loteria | Metade do número sorteado se perdia ao gravar | não |
| Tempo de jogo | Saltava de 998:59:59 para 999:59:59 | não |
| Root Fossil | Era aceito como adubo nos vasos de Berries | não |
| Soul Dew | A proibição nas regras de batalha não funcionava com um limite de nível somado | não |
| Tela de salvar | Mostrava a linha da Pokédex antes de o jogador ter um registro | não |
| Weather Ball | Na neblina ou sem clima, o tipo ficava sem valor definido | não |

**Conferido em 27/12/2026.** Em teste no computador com o código do jogo
([`teste_bugs.py`](../port/ajustes/teste_bugs.py)), com a opção desligada e ligada:
Heavy Ball, Fire Fang, Pursuit, Rage, ícone, contas da IA, loteria, tempo e adubo. No
Azahar: a linha do menu, uma batalha selvagem até o fim e a tela de salvar. Só lidos e
compilados, sem teste próprio: Pressure, Pokégear, Soul Dew, Weather Ball e a Pokédex
vazia na tela de salvar. Nenhum foi visto em batalha real com a situação do erro, nem no
New 3DS.

**Legalidade:** nenhuma correção gera Pokémon ilegal. A da Rage evita um caso.

### Segunda leva (versão 27)

Ajuste [`9587_remix_defeitos.py`](../port/ajustes/9587_remix_defeitos.py). Todos seguem a
opção "Fix original bugs" (`bug_fixes`).

| Problema | No jogo original | Conferido |
|---|---|---|
| Kate, na Rota 34 | Só batalha se o jogador vier reto; falando de lado, ela age como se já tivesse perdido | No Azahar, com e sem a correção |
| Dark Cave, lado da Rota 45 | Dá para usar Surf em uma pedra; agora é chão | No Azahar, com e sem a correção |
| Parceiro no ar | Fica flutuando se pular um degrau ao sobreviver ao veneno, ou subindo a cada resumo aberto | No Azahar, com e sem a correção (só o caso do veneno) |
| Guarda do Indigo Plateau | Não sai da frente depois de consultar a lista da GS Cup, até sair e voltar | No Azahar, só com a correção: ele sai de novo |
| Imagem deslocada | Facade, Strength, DynamicPunch, Spit Up e Helping Hand movem o Pokémon 1 ou 2 pixels a cada uso | No Azahar, só Facade e com a correção: sem desvio. O resto, em teste no computador |
| U-turn com King's Rock ou Razor Fang | Vale o item de quem entra, não o de quem atacou | Em teste no computador, com e sem a correção |
| GB Sounds | Desligar durante o Surf entre a Rota 20 e Cinnabar deixa o jogo sem música | No Azahar a música volta, mas o erro também não apareceu sem a correção |
| Ginásio de Cianwood | O parceiro aparece um andar abaixo ao trocar o primeiro da equipe atrás da cachoeira | No Azahar fica no lugar certo, mas o erro também não apareceu sem a correção |
| Descer a cachoeira de lado | O jogador desce virado para a esquerda ou para a direita | No Azahar a descida normal funciona; não consegui repetir o erro |
| Grama invisível | Alguns quadros das Rotas 28, 43 e 44, do Safári e do Mt. Silver parecem vazios, mas têm Pokémon | Só no código e nos mapas |
| Mystery Gift | Os brilhos começam todos juntos, em vez de alternados | Só no código: precisa receber um presente |

Nada disso foi visto ainda no New 3DS.

### Terceira leva (30/12/2026)

Ajuste [`9588_remix_nao_iniciados.py`](../port/ajustes/9588_remix_nao_iniciados.py): lugares em que o jogo lê um valor
que ninguém guardou. Valem sempre, sem opção, porque só há um resultado certo. **Só lidos no código e aplicados numa
cópia dele: falta compilar e ver no jogo.**

| Problema | No jogo original |
|---|---|
| Ligação do amigo de infância | Ethan ou Lyra pode falar de lugares que você ainda não alcançou |
| Sorteio de acessório | Quem dá um acessório ao acaso podia escolher um que não cabe mais no Estojo de Moda |
| Menu da equipe | Tocar num lugar vazio, ou em Sair quando não se pode sair, dava uma resposta qualquer; agora não faz nada |
| Trocar Pokémon de lugar | O mesmo, ao tocar num lugar vazio |

**Legalidade:** nenhuma mexe em Pokémon.

### Conferidos e deixados como estão

| Anotação na decompilação | Por que não muda nada |
|---|---|
| Encore sem checagem própria | Com Encore, o jogo escolhe o golpe sozinho; a lista de golpes nem abre |
| Tutor de golpes, página sem valor | Os roteiros nunca pedem essa página |
| Laço sem fim em `bg_window.c` | Só ocorre em camada de 256 cores, e as telas que chamam a função usam 16 |
| Memória não liberada em `communication_error.c` | O jogo reinicia logo depois do aviso |
| Loja com tabela curta (`scrcmd_mart.c`) | Esse tipo de loja usa outra tabela, que tem os sete dias |
| Itens escondidos, uma leitura a mais (`script_manager.c`) | O que vem depois da lista nunca parece um item |
| Holofotes do Hall da Fama | A tabela tem seis, e o jogo cria seis |
| Tamanho trocado na Pokédex (`ov18_021E5C40.c`) | Os dois tamanhos são iguais |
| Zona Safari, escrita sem conferir o endereço | O único roteiro que chama sempre manda um endereço válido |
| Nome do treinador com 11 letras na batalha | Nada chama esse trecho |
| Datas das Salas Wi-Fi (`frontier_data.c`) | Dependem do servidor da Nintendo, que não existe mais |
| `BUGFIX_SPRITE_ANIM_SIZE` | **Não ligar:** muda o tamanho de uma estrutura que o código traduzido lê por posição fixa |

Fontes: listas da Bulbapedia de
[batalha](https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_IV) e de
[mapa](https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_IV),
mais [Acid rain](https://bulbapedia.bulbagarden.net/wiki/Acid_rain) e
[Rage](https://bulbapedia.bulbagarden.net/wiki/Rage_glitch), lidas em 27/12/2026. Os da
segunda leva que não foram reproduzidos estão marcados na tabela.

**Não é bug:** a lista da Bulbapedia diz que alguns golpes usam a direção do alvo errado em
duplas. Pelo código, o valor testado é igual em todas as linhas da tabela, e a direção sai certa.

**Não é bug:** a decompilação diz que a IA nunca reage à Perish Song. Pelo código, ela
troca no último turno, como deveria: o contador já está em 0 quando a IA escolhe.

## Pokéathlon

São 20 anotações na decompilação, todas lidas em 30/12/2026. As provas ficam em código traduzido, então as correções
entram em [`aplicar.py`](../port/ajustes/plataforma/aplicar.py), antes da tradução.

**Corrigidos. Falta compilar e ver no jogo:**

| Prova | No jogo original |
|---|---|
| Corrida de Revezamento | Numa trombada, o cansaço do time atingido podia ir para um Pokémon que estava descansando |
| Quebra-bloco | Um Pokémon da reserva sem fôlego pedia uma animação que não existe para a reserva. Agora mostra as gotas de suor. Dura menos de um segundo, até ele recuperar fôlego |

**Deixados como no original:**

| Prova | Anotação | Motivo |
|---|---|---|
| Pega-bandeira | Pokémon fora da tela continuam ligados | O jogo já descarta na hora de desenhar o que está fora da tela. O limite "certo" conta a partir do pé, e faria um Pokémon grande sumir com a cabeça ainda à vista |
| Lança-bola | Com duas bolas, um rival de cada time às vezes vai na mais distante | Muda a dificuldade: decisão do autor |
| Pega-bandeira | Rivais dão peso dobrado a quatro pontos, em vez de avaliar oito | Muda a dificuldade: decisão do autor |
| Fora do Ringue | A força do pulo usa a tabela do dano; quem leva o pulo desliza mais | Corrigir enfraqueceria muito o pulo |
| Corrida de Revezamento | Não guarda quem já trombou com quem | A trombada já para o corredor, o que quase esconde o erro |
| Pega-bandeira e Revezamento | Começar em cima da borda de um obstáculo pode falhar na colisão | Raro, e mexe na colisão da prova toda |

As demais são casos que não acontecem ou que o jogador não vê.

**Legalidade:** nenhuma mexe nos dados dos Pokémon.

## Travamentos possíveis

Leitura de memória inválida: lidos em 30/12/2026, **nenhum acontece no jogo e nada foi mudado**.

| Arquivo | Falha | Por que não acontece |
| --- | --- | --- |
| `map_object.c` | Lista de objetos vazia ainda é lida uma vez | O mapa sempre cria a lista com 64 lugares |
| `map_object.c` | Personagem de número variável 117 passa do limite | Nenhum mapa usa: o maior é o 111 |
| `billboard_lists.c` | Figura sem textura, paleta ou material | As 846 figuras da ROM têm textura e paleta, e os 14 modelos têm material |
| `billboard_lists.c` | Objeto de uma imagem só, virado de lado | Pedras, Bolas e placas não viram; o Snorlax nunca é virado; o bloqueio `SPRITE_STOP`, quando vira, está invisível |
| `player_avatar_movement.c` | Som dos passos lê além da tabela | Só lê memória do próprio jogo; o som é conferido antes de tocar |
| `code_entry.c` | Ponteiro usado antes de ser conferido | Quem chama sempre cria a tela antes |

Ao criar evento novo, não vire Snorlax nem use `SPRITE_STOP` visível: a figura só tem uma imagem. Os de `bg_window.c`,
`frontier_data.c` e `communication_error.c` também não têm efeito (tabela acima).

## Como cada correção é feita

- [ ] Reproduzir no jogo original, quando possível.
- [ ] Ver se o port tem o mesmo erro.
- [ ] Corrigir num patch separado, com chave.
- [ ] Testar no Azahar e no New 3DS.

## Você notou algo mais?

| Problema | Onde acontece | Situação |
|---|---|---|
| Restos de letras entre os botões | Pokédex, busca: página NOME e, por instantes, “Buscando…” | **Corrigido em 27/12/2026.** Era do port: o texto nítido devolvia letras da tela anterior à memória de vídeo. Conferido no Azahar; falta o New 3DS |
