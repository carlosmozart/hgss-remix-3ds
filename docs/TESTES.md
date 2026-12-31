# Roteiro de testes

A lista única do que falta ver no jogo. Vai do mais arriscado ao mais demorado. Marque o que funcionou e anote o que falhou.

**Se o tempo for curto, faça as partes 1 a 4:** elas mostram se o jogo compila, abre, salva e batalha.

| Save | Partes |
|---|---|
| Qualquer um, com dois tipos de Bola na Bolsa | 1 a 6 |
| Sem ter ido a Kanto | 5 (mapa e telefone) |
| Depois da Liga, com as 16 insígnias | 7 a 9 |
| Jogo novo | 10 |

## 1. Compilar

- [ ] Buscar o ramo `sem-teste`, no commit mais novo. Não rode `limpar`: os ajustes entram na árvore já preparada.
- [ ] Copiar o `soulsilver.sav` do cartão SD para um lugar seguro.
- [ ] Compilar informando a pasta de saída. A primeira vez demora mais: o port traduz o código da evolução e do
      Pokéathlon de novo.
- [ ] Copiar para `sdmc:/3ds/soulsilver3ds/`, junto do jogo novo: `textos_pt.narc`, `zukan_pt.narc` e
      `imagens_pt.bin`. Não misturar com os antigos.

Se a compilação parar, guarde a mensagem inteira. `95xx` é um ajuste do jogo; `painel:`, `interface` ou um arquivo
`.cpp` é a plataforma; `remix: trecho nao encontrado` é o código traduzido do original.

**Como anotar:** tela, o que você fez, o que apareceu e uma foto. Guarde também o `log.txt`.
Procure sempre: texto cortado, letra faltando, acento virando espaço, palavra em inglês.

## 2. Primeiros 10 minutos

Com as opções como estão, sem ligar nada novo.

- [ ] O jogo abre, e o save antigo continua.
- [ ] Menu inicial: a moldura do cartão vai até o pé da tela, com as 16 insígnias dentro e sem falhas no desenho.
- [ ] Salvar respondendo **Não** e depois **Sim**: “Quer salvar o jogo?”, “Salvando...”, “O seu progresso foi salvo!”.
      A caixa de Sim e Não não corta o “Não”.
- [ ] Fechar, abrir de novo e continuar do ponto salvo.
- [ ] L + R + Y: as cinco abas têm letras inteiras em cima e embaixo, nada cortado. Mudar de linha, grupo e aba
      atualiza a descrição, e tocar num grupo abre o grupo certo.
- [ ] O cartão de cima do menu aparece uma vez só, na posição certa, nas telas larga, esticada e NATIVE; ao fechar,
      some junto. No log: `[REMIX] cartao do menu: camada pronta`.
- [ ] Abrir e fechar esse menu umas 20 vezes, no campo e na batalha: não trava.
- [ ] TESTES › Contador de FPS: “FPS ligado” e “FPS desligado”.

## 3. Batalha

- [ ] Nomes nas caixas de PS (PIDGEY, PIDGEOTTO e outros), seus e do rival: sem letra cortada nem borrada. Ver também
      em dupla, com apelido, ao trocar de Pokémon e depois de abrir a Bolsa. Se falhar, guarde as linhas `[GTEXT]` do log.
- [ ] Nomes dos golpes e PP nítidos; o nome de quem fala fica encostado na caixa, sem cobrir o texto.
- [ ] Última Bola, contra um selvagem: o toque no botão, ou L duas vezes, joga a Bola.
- [ ] Selvagem que usou Voar ou Cavar, no turno em que some: o botão some e L não faz nada; ele volta depois. A Bolsa
      também recusa a Bola nesse turno. Com Substituto, o mesmo, até o boneco quebrar.
- [ ] Jogar a Bola Mestra pela Bolsa: na batalha seguinte, o botão mostra outra Bola.
- [ ] Subir de nível, aprender um golpe e evoluir. **As laterais da evolução continuam a borda e não piscam.**
      Ver também com pedra e com Doce Raro. Podem aparecer riscos horizontais se a borda tiver desenho.
- [ ] Trocar com um personagem do jogo: as laterais também não piscam. Depois, mapa, batalha e equipe têm as de sempre.
- [ ] Aviso de item da Habilidade Pegar: inteiro, também com apelido e item compridos.

## 4. Escolher a Bola

Ligue em L + R + Y › REMIX › Batalha.

- [ ] A seta aparece à esquerda da Última Bola, e o toque nela não escolhe LUTAR.
- [ ] A seta e SELECT abrem a lista; toque e A escolhem; B e o X vermelho fecham sem mudar nada.
- [ ] A Bola escolhida aparece no botão, e o toque nele joga essa mesma Bola.
- [ ] Com a lista aberta, o menu da batalha não se mexe; ao fechar, nada é escolhido sozinho.
- [ ] Mais de 12 tipos: L e R mudam de página. A Bola Mestra não está na lista. Com um tipo só, a seta some.
- [ ] Com “Campo na batalha” ligado, as etiquetas do clima não passam por cima da seta.
- [ ] Desligada, tudo fica como antes. Os itens registrados (Y no mapa) usam a mesma tela: confira também.

## 5. No mapa e nas cidades

- [ ] Ecruteak à noite, com `60 FPS FIELD`, parado e andando por alguns minutos: cada luz fica no lugar, sem outra ao
      lado. Personagens, cercas e árvores iguais também não saem do lugar, a pé e de bicicleta, e o movimento é suave.
- [ ] Poké Mart, comprar e vender: a faixa da descrição vai de um lado ao outro da tela e some junto com a loja. Ver nas
      telas larga e NATIVE, e numa loja que não vende por dinheiro.
- [ ] Comprar 20 Poké Bolas de uma vez: vêm 2 Bolas Presenteadas.
- [ ] Centro Pokémon: pergunta curta, cura e fim da conversa sem travar.
- [ ] Repelente acabando, com outro igual na Bolsa: “Usar outro Repelente?”. Responder Sim e Não. (visto no emulador)
      O contador de passos aparece inteiro.
- [ ] Menu da equipe com menos de seis: tocar num lugar vazio não faz nada, também ao trocar de lugar. Tocar num
      Pokémon, em Sair, e usar os botões seguem iguais.
- [ ] Apelido: a quarta fila do teclado mostra Á À Â Ã É Ê Í Ó Ô Õ Ú Ç Ü, em maiúsculas e minúsculas, cada letra no
      centro da tecla. O toque e o direcional escolhem a certa.
- [ ] O apelido (ex.: Trovão) aparece certo na equipe, no resumo, na batalha, no PC e no painel, e continua depois de
      salvar e abrir. No PKHeX, nenhum aviso novo por causa do nome.
- [ ] Save sem Kanto: ligar várias vezes para Ethan ou Lyra; não cita lugares de Kanto.
- [ ] Creche da Rota 34: a senhora se apresenta como “Senhora da Creche”, sem cortar.
- [ ] Descartar 3 de um item na Bolsa, pôr Bolotas no Liquidificador e ganhar o primeiro ponto do Cartão Azul: o número
      vem depois do nome, e nada fica cortado.
- [ ] “Nv.” na tela de lembrar golpes, sem cortar.
- [ ] Casa dos selos: nomes dos Selos. Vasos de Frutas: REGAR, PLANTAR, ADUBAR e COLHER. Álbum: legenda e data.
- [ ] Pokédex: formas do ROTOM.
- [ ] Ruínas de Alph: a palavra AGUA aparece inteira; a frase dos símbolos da sala pequena e a do Relatório UNOWN cabem.
- [ ] Fala Fácil: listas por grupo e por letra em ordem portuguesa (visto no emulador), com Á junto de A. Uma frase com
      palavras longas cabe, e uma frase antiga continua com as mesmas palavras.
- [ ] Geonet: África do Sul depois de Afeganistão, e o lugar escolhido é o que fica marcado. Ver Brasil › São Paulo.

## 6. Painel de baixo e páginas do port

Vêm desligados; ligue só para testar.

| Aba | Opção |
|---|---|
| SISTEMA | Menu inferior |
| JOGO | Localizador da Pokédex, Aba de Ovos, Lista de Fitas (X) |
| BATALHA | Selvagens visíveis, Busca DexNav, Aviso de efetividade, Estimativa de dano, Dados do inimigo |
| BATALHA | Aviso de shiny, Contador de encontros, Dados da busca (ZR) |

- [ ] Save que nunca foi a Kanto: Kanto **não** aparece no mapa. **Este é o mais importante do painel.**
- [ ] Botões: POKéDEX, POKéMON, BOLSA, GEAR, CARTÃO, SALVAR, OPÇÕES, MAPA, CORRER. O tocado tem letra escura; o
      desativado é legível, mas mais fraco que os outros.
- [ ] Abas MAPA, FONE (com “Sra. da Creche”), RÁDIO (sintonizar), EQUIPE, BOLSA e OVOS (com dois na Creche).
- [ ] MAPA: tocar num lugar, abrir um Pokémon e começar uma busca do DexNav. (visto no emulador)
- [ ] Batalha, Y: DADOS, CAPTURA, BUSCA e DANO contra um selvagem; INIMIGO e EQUIPE contra um treinador. Títulos
      legíveis, e habilidade, natureza e golpes certos para aquele Pokémon.
- [ ] Menu de golpes: “Eficaz x2”, “Resiste x1/2” e “Sem efeito”.
- [ ] Fora da batalha, ZR: BUSCA, TOTAIS, MAIS, NOVOS e SHINY. X marca e desmarca; Y mostra todas as espécies. Datas
      em dia/mês/ano. ZERAR **apaga os contadores** da espécie mostrada: use uma que você não esteja contando.
- [ ] X no resumo: a lista de fitas abre, muda de página e fecha, sem um nome invadir a outra coluna.
- [ ] Slot de GBA: linha escolhida em dourado, “EM USO” e “A: INSERIR   B: FECHAR” inteiros.
- [ ] Miniaturas do mapa e do DexNav com fundo grafite.

## 7. Funções do remix

Uma de cada vez, na aba REMIX. Já vistas no New 3DS em 28/12/2026: fechar o menu sem travar, laterais sem piscar ao entrar
na batalha, e opções que continuam mudadas ao reabrir o jogo.

Cartão do menu inicial (mude a opção e volte ao menu inicial):

- [ ] Insígnias com 0, 8 e 16, com as cores certas nas duas filas.
- [ ] Pokémon ao lado: o primeiro da equipe, com as cores certas; ver com Ethan e com Lyra.
- [ ] Equipe no cartão: reveza com as insígnias de Johto a cada 4 segundos; ver com 1, com 6 e com um Ovo.
- [ ] Dados escolhidos: os números batem com o save e cabem na linha.
- [ ] Como ganhar as estrelas: R vira e desvira, também com “L = A”; os textos não se tocam. Escolher Continuar logo
      depois do R não trava.
- [ ] Salvar como imagem: SELECT mostra “Foto salva”, e `cartoes/cartao_001.png` abre no celular com as cores certas.

Outras:

- [ ] EXP extra e EXP por captura: valor certo na mensagem, e a subida de nível não trava.
- [ ] Compart. Exp. novo, com e sem o item. Limite de nível: para no do próximo líder.
- [ ] RELEMBRAR, APELIDO e TROCAR na equipe. Y duas vezes: cura e gasta os remédios da Bolsa.
- [ ] Usar 5 Doces Raros de uma vez, com golpe novo e evolução no meio.
- [ ] Painel Y da batalha, página CAMPO, com clima e atributos alterados.
- [ ] Bolsa por tipo e por nome; R + Y e L + Y com itens registrados.
- [ ] Creche com seis na equipe: o Ovo vai para o PC. Vasos de Frutas: tempo que falta.
- [ ] Pokédex: itens dos selvagens. Estrela nos shiny: equipe, PC e batalha.
- [ ] Captura com seis na equipe: trocar um e depois recusar com B.
- [ ] Nome de quem fala: Professor Elm, Mamãe e um líder.

## 8. Depois da Liga: caminho até Red

- [ ] **Chefes mais difíceis:** no Dojo, Falkner chega ao 72, Blaine ao 75 e Blue ao 82. Ligar para um líder depois das
      16 insígnias. A última revanche dos treinadores do telefone segue [TELEFONE.md](TELEFONE.md).
- [ ] **Veteranos:** os 19 de [VETERANOS.md](VETERANOS.md) aparecem no chão, de frente para o caminho, sem tapar passagem
      nem piscar. Sem a opção, ou antes da Liga, ninguém aparece.
- [ ] Falar com um: Não encerra; Sim abre a batalha com o nome, o retrato, a equipe e a fala de derrota dele. Conferir o
      Dom. Dragões Raul (3º andar), cuja classe não aparece no jogo original.
- [ ] Vencer: não luta de novo no mesmo dia; no dia seguinte, luta. Perder: Centro Pokémon.
- [ ] Salvar ao lado de um veterano e abrir de novo; repetir com a opção desligada. Ninguém pode ficar preso no save.
- [ ] **Selvagens fortes (ILEGAL):** do 60 ao 70 no Monte Prata (fora e dentro) e na Caverna Cerulean, na grama, no surfe
      e na pesca. Desligado: níveis do original. O aviso aparece inteiro no menu. **Não capture num save que você queira
      manter legal no PKHeX.**

## 9. Resto da história

- [ ] Pokéathlon, Corrida de Revezamento: trombar nos outros times; a prova termina, e quem para de cansaço é o Pokémon que
      está correndo.
- [ ] Pokéathlon, Quebra-bloco: cansar um Pokémon até parar e trocar logo; nada trava, e a reserva mostra gotas de suor.
- [ ] Hall da Fama, pelo PC: “Nv.” sem cortar.
- [ ] Safári, Concurso de Captura de Insetos e cenas da Equipe Rocket.
- [ ] Fronteira de Batalha: roleta do Arcade e etiquetas CATEG. do Palco. (visto no emulador)
- [ ] Registro de Batalhas com vídeos e estatísticas; no Registro da Fronteira, “Sequência:” não encosta no número.

## 10. Jogo novo

Guarde o save atual antes.

- [ ] Menu inicial com um save sem Pokédex e sem Pokémon, com as opções do cartão ligadas: nada trava.
- [ ] Nome do jogador com acento: aparece certo nas falas e no Cartão de Treinador.

## 11. Conexão

- [ ] AJUSTES DE CONEXÃO: “Servidor do GTS” e “Configurar Wi-Fi”; B volta. (visto no emulador)
- [ ] Pal Pad e o começo do Pokéwalker e do Presente Misterioso.
- [ ] Recepção da Sala União: a conversa foi vista no emulador; falta entrar na sala.
- [ ] Com outra pessoa: cumprimentar, trocar, batalhar e criar um grupo.
- [ ] Com servidor: “Sequência:” nas Salas de Batalha Wi-Fi, e a resposta “Paranormal” na pesquisa da Praça Wi-Fi.

## 12. Funções do ramo ideias

Só valem numa compilação do ramo `ideias`. Todas vêm desligadas, na aba REMIX. Teste cada uma primeiro desligada: o jogo
tem de agir como no original.

- [ ] **Bolas do Kurt na hora** (grupo Mundo). Precisa ter resolvido o Poço dos SLOWPOKE e ter Bolotas. Fale com o Kurt em
      Azalea e entregue algumas: ele diz que terminou e entrega as Bolas na mesma conversa, na quantidade e no tipo certos.
      Repita com outra cor.
- [ ] Kurt, desligada: ele pede para voltar amanhã. Ligue a opção e fale de novo: ele entrega. Depois, cancele a escolha
      das Bolotas: ele se lamenta, e nada trava.
- [ ] Kurt, primeira vez: a neta pede o número do Kurt na conversa seguinte, e não na primeira.

- [ ] **Safári sem espera** (grupo Mundo). Precisa poder mudar as áreas e colocar objetos. Ponha vários objetos do mesmo tipo
      numa área, entre e procure na grama: aparecem espécies que não estavam lá. Exemplo: Metang na Montanha, com oito
      pedras de qualquer tipo.
- [ ] Safári, desligada: na mesma área, os Pokémon voltam aos de antes. Se possível, abrir no PKHeX um capturado com a
      opção ligada: tem de ficar legal.

- [ ] **Despedida do Silver** (grupo Mundo). Precisa ter vencido o Red. Vá a New Bark: ele espera à esquerda da placa do
      laboratório. Diga “Não”: ele continua lá, e na segunda conversa vai direto ao desafio.
- [ ] Silver, perder: você volta ao Centro Pokémon, e ele continua em New Bark.
- [ ] Silver, vencer: seis Pokémon do 82 ao 85, com o nome do rival e a fala “…Perdi. E não estou com raiva”. Depois da
      conversa, ele anda até a porta e some, sem escurecer a tela, e você volta a andar. Faça uma vez de baixo dele e, em
      outra cópia do save, uma vez da direita: aí ele precisa dar a volta em você.
- [ ] Silver, depois: salve, reabra e volte a New Bark. Ele não aparece mais, e a revanche da semana continua.
- [ ] Silver, desligada: ninguém ao lado do laboratório.

- [ ] **Torneio dos Líderes** (grupo Mundo). Precisa das 16 Insígnias. No Dojo de Saffron, fale com o homem do fundo: abre um
      menu com “4 batalhas”, “8 batalhas” e “Agora não”. Veja se o menu cabe na tela e não cobre a fala. B sai sem lutar.
- [ ] Torneio, 4 batalhas: antes de cada uma ele diz o número e o Líder. O PS, os PP e os estados ficam como a luta anterior
      deixou. A última é sempre Blue. No fim, a fala de campeão, e você volta a andar.
- [ ] Torneio, parar e perder: diga “Não” depois de uma vitória; o torneio acaba ali. Em outra tentativa, perca: você volta ao
      Centro Pokémon.
- [ ] Torneio, desligada: o homem fala das revanches por telefone, como no original. Um Líder com revanche marcada continua
      lá e luta normalmente, com a opção ligada ou não.

- [ ] **Selvagens das duas versões (ILEGAL)**, ligada (no menu, grupo Mundo, “Duas versões (ILEGAL)”). **Use uma cópia do save: quem for capturado fica
      ilegal.** O aviso aparece inteiro no menu. Na Rota 36 ou 37, saia e entre algumas vezes: Growlithe e Vulpix aparecem,
      os dois. Os selvagens visíveis e a batalha mostram a mesma espécie.
- [ ] Duas versões, ligada, outros lugares: Mantine no surfe da Rota 41; Spinarak e Caterpie na Cabeçada; na Rota 3 ou na
      Rota 9 em dia de enxame, a espécie do rádio é a do mato, também depois de reiniciar.
- [ ] Duas versões, ligada, telas: a Pokédex mostra as Rotas 36 e 37 na área do Growlithe, e o localizador lista as duas
      espécies. Veja se o Pokégear demora mais para abrir na primeira vez.
- [ ] Duas versões, com as outras opções: com Johto mais cedo, os encontros dele continuam; com Selvagens fortes, Donphan
      no Monte Prata vem do 60 ao 70.
- [ ] Duas versões, desligada: só os exclusivos da SoulSilver, e a Pokédex e o localizador voltam ao original.

- [ ] **Missão do Kyogre** (grupo Mundo). Precisa do Groudon da Torre Enterrada. No laboratório de Pallet, fale com o Oak:
      depois da fala dele sobre os dois lendários, ele cita o Orbe Azul sozinho, uma vez só.
- [ ] Kyogre, Sr. Pokémon (casa da Rota 30): fala da Dalva. Com a Escama Vermelha na Bolsa, a troca pelo Compartilhador de
      Exp. continua possível na conversa seguinte.
- [ ] Kyogre, porto de Olivine: a Dalva está na beira do cais, de frente para o mar. Sem o Groudon na equipe, ela pede para
      vê-lo; com ele, marca o encontro na torre.
- [ ] Kyogre, Torre Enterrada: “Não” encerra. “Sim” abre a batalha com o nome Dalva, seis Pokémon e o Kyogre por último. Se
      perder, ela continua lá.
- [ ] Kyogre, entrega: retrato, som e Kyogre na equipe; repita com a equipe cheia (vai para o PC). Falar de novo não dá outro.
- [ ] Kyogre, marca do save: depois de receber o Kyogre, saia de Olivine e volte. O personagem em 252,271 continua lá.
- [ ] Kyogre, final: com Groudon e Kyogre na equipe, o Oak entrega o Orbe Verde, e o Rayquaza aparece na torre. Abra o Kyogre
      no PKHeX: HeartGold, nível 50, Torre Enterrada, Bola Mergulho e Dalva como Treinadora, sem erro.
- [ ] Kyogre, desligada: Oak, Sr. Pokémon e torre iguais ao original, e ninguém a mais no cais.

- [ ] **Caderno de missões** (grupo Mundo; precisa de “Pokémon de evento” ou “Missão do Kyogre” ligada). SELECT no mapa abre
      a página. Num save sem pistas, ela diz que ainda não há nada anotado.
- [ ] Caderno: fale com o entregador de verde. O lugar da pista aparece na lista, com o texto embaixo. Fale outra vez: entra
      mais uma, e nenhuma que você não ouviu.
- [ ] Caderno: fale direto com uma pessoa da missão, sem passar pelo entregador. A pista dela também entra.
- [ ] Caderno: faça uma missão. Ela vai para o fim da lista, com “Feita”.
- [ ] Caderno, botões e toque: cima e baixo escolhem; L e R mudam de página com mais de cinco pistas; tocar numa linha escolhe;
      B, SELECT ou o X fecham, e a página não abre de novo sozinha. O personagem não anda com ela aberta.
- [ ] Caderno, com SELECT + START e L + R + SELECT: os atalhos do port continuam iguais.
- [ ] Caderno: salve, feche o jogo e abra. As pistas continuam lá.
- [ ] Caderno, desligada: SELECT no mapa não faz nada, como no original.

## HeartGold (ramo `ideias`; por último)

- [ ] Antes, monte de novo a SoulSilver: o `compilar.sh` mudou, e ela precisa sair igual a antes.
- [ ] `compilar.sh compilar` com a ROM da HeartGold (US): avisa que ela não foi testada e gera `heartgold3ds.3dsx` e `.cia`.
      Se parar em textos ou imagens, a mensagem diz qual arquivo difere da SoulSilver.
- [ ] Menu HOME: nome “HeartGold Remix”, ícone e logo do Ho-Oh, com a música e o grito dele. O título fica ao lado do da
      SoulSilver, sem trocar o lugar dela.
- [ ] O save fica em `3ds/heartgold3ds/heartgold.sav`, e o da SoulSilver não muda.
- [ ] Instalador: escolha a ROM da HeartGold. A nota diz que é uma cópia perfeita e que ainda não foi testada.

## Não precisa provocar

As telas de erro (ROM não encontrada, save inválido, travamento) estão sem acento de propósito. Se uma
aparecer sozinha, fotografe.
