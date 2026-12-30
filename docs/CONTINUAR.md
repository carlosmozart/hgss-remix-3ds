# Continuar em outro PC, sem emulador nem Linux

Situação em 29/12/2026: versão 27 no ramo `main`, testada no emulador. Falta o teste do autor no New 3DS.

## Como dividimos

- **Neste outro PC:** decidir, escrever e revisar. Nada é compilado nem testado aqui.
- **No PC principal** (tem o Ubuntu e o emulador): compilar, testar, corrigir e juntar ao `main`.

Por isso, o trabalho daqui vai para o ramo **`sem-teste`**, e o `main` continua só com o que já foi testado.

## Preparar

Precisa do Git e do Python 3.10 ou mais novo. Se ainda não tem a pasta:

```powershell
git clone https://github.com/carlosmozart/hgss-remix-3ds.git
```

Dentro da pasta, atualize e entre no ramo:

```powershell
git pull
```

```powershell
git switch -c sem-teste
```

Se o ramo já existir, use `git switch sem-teste`. Antes do primeiro commit neste PC, copie o e-mail
oculto dos commits que já existem, para o seu e-mail de verdade não aparecer:

```powershell
git config user.email "$(git log -1 --format=%ae)"
```

Depois, abra o Claude Code nesta pasta e escreva:

> Leia docs/CONTINUAR.md e continue de onde paramos.

## O que já está pronto: não refazer

Conferido no código e nos dados em 30/12/2026. "Pronto" quer dizer programado; o que falta ver no jogo está em
[A testar](#a-testar-no-pc-principal) e no [TESTES.md](TESTES.md).

| Área | Situação |
|---|---|
| Tradução da ROM | Completa: 30.192 textos. Os outros da ROM ficam iguais ao original de propósito: menus de teste, Pokédex em outros idiomas, nomes próprios, números e símbolos |
| Tradução do port | Completa. Ficam em inglês só o `log.txt` e as funções recusadas |
| Chefes, rival, Red e Rocket | Equipes, Nature, EVs e IVs prontos ([CHEFES.md](CHEFES.md)) |
| Treinadores de rota e ginásio | 302 de 390 refeitos em 29/12/2026; os outros 88 ficam como no original de propósito |
| Caminho até Red | Dojo, [telefone](TELEFONE.md), [veteranos](VETERANOS.md) e selvagens fortes |
| Encontros antecipados e pedras | Prontos ([ENCONTROS.md](ENCONTROS.md)) |
| Funções do menu REMIX | Todas as opções têm código, valor inicial e linha em [MUDANCAS.md](MUDANCAS.md) |
| Bugs do original | Todos os que têm efeito visível conhecido foram corrigidos ou têm o motivo em [BUGS.md](BUGS.md) |
| Cartão do menu inicial e interface nova | Prontos |
| Auditoria, guia, novidades e créditos | Escritos; o autor ainda vai revisar os textos |

**Antes de propor qualquer item, confira os dados e o código, e não só as listas.**

## O que falta de verdade

- **Compilar e testar** no PC principal. Quase tudo abaixo espera isso.
- **Depois dos testes:** cartão no menu do jogo (`asm/overlay_trainer_card_main.s`), visual novo do menu da batalha
  e atualização da base do port ([ATUALIZAR.md](ATUALIZAR.md)).
- **HeartGold:** por último, a pedido do autor.
- **Decisões do autor:** origem do logo e do ícone, fork antigo e minijogos do Clube Wi-Fi.
- **Só no PC principal:** desempenho, 3DS comum, travamentos e tudo que depende de medir ou ver o jogo.

## O que dá para conferir aqui

O primeiro comando baixa o inglês de referência e só é preciso uma vez:

```powershell
python tools/baixar_base.py
```

```powershell
python tools/montar_dialogos.py
```

```powershell
python tools/localize_portuguese.py --check
```

Os dois últimos precisam terminar com 0 erros. Antes de publicar, rode também a auditoria, que recusa ROM,
save, gráficos do jogo e dados pessoais; imagem nova precisa da origem anotada em `tools/auditoria.toml`:

```powershell
python tools/auditoria.py --historico --rom SUA_ROM.nds
```

Os testes `port/ajustes/teste_*.py` precisam da árvore
do jogo preparada no Ubuntu: não rodam aqui.

## Para o Claude

- O `CLAUDE.md` da raiz vale aqui também. O autor decide cada mudança do jogo; commit e envio, só quando
  ele pedir.
- Nunca diga que algo funciona sem teste. Anote na lista “A testar”, abaixo.
- Mudança de código: um arquivo `95xx` novo em `port/ajustes/`, no modelo do `9587_remix_defeitos.*`.
  Os que já existem marcam o que aplicaram e pulam o que já foi marcado; mexer neles pede cuidado no
  PC principal. Não mude `port/ajustes/plataforma/versao.txt`.
- Função nova é uma opção do menu, desligada no início, salvo se o autor disser outra coisa. Diga o
  impacto na legalidade (PKHeX).
- Já recusados: conquistas, tarefas diárias, festivais, Nuzlocke, modos Fácil e Desafio, troca às cegas,
  perder menos dinheiro, fugir com um botão, árvores cortadas, iscas e cor própria.
- Times refeitos: quem atinge o nível da evolução evolui; do nível 36 em diante, também por pedra, troca
  ou felicidade. Exceção: o Pikachu do Red.
- O autor lê muito pelo celular: decisões com várias opções ficam melhores em uma página.
- O emerald3ds, a base do AllGenWiki, o PKHeX e a decompilação de consulta ficam no PC principal. Se
  precisar deles, anote e deixe para lá.

## A testar no PC principal

Anote aqui cada mudança: arquivo, o que deve acontecer no jogo e como chegar lá.

- [ ] `0439`: na Creche da Rota 34, a senhora se apresenta como “Senhora da Creche”; o texto cabe na caixa.
- [ ] `painel_pt.py`, compilar: no painel de toque, aba FONE, o contato aparece como “Sra. da Creche”.
- [ ] `0019`: no Registro da Fronteira, “Sequência:” com o número não encosta em nada.
- [ ] `0028`: o mesmo nos resultados das Salas de Batalha Wi-Fi. Depende de conexão.
- [ ] `0759`: na pesquisa da Praça Wi-Fi, a resposta “Paranormal”. Depende de conexão.
- [ ] Cartão do menu inicial, compilar (`9567_remix_cartao.inc`, `menu_pt.py`, `remix_cfg.h`, `remix_telas.h`,
      `aplicar.py`). Ligue as opções em L + R + Y > REMIX > Cartão e volte ao menu inicial:
  - tudo desligado: igual ao de antes, mas a moldura vai até o pé da tela, com as 16 insígnias dentro e sem
    falhas no desenho; ver com 0, 8 e 16 insígnias, com as cores certas nas duas filas;
  - `card_mon`: o primeiro da equipe ao lado do personagem, com as cores certas; ver com Ethan e com Lyra;
  - `card_team`: as insígnias de Johto e a equipe se revezam a cada 4 segundos; ver com 1, 6 e um Ovo;
  - `card_line1` e `card_line2`: os números batem com o save e cabem na linha;
  - `card_stars`: R vira e desvira o cartão, também com a opção “L = A” do jogo; os textos não se tocam;
  - `card_photo`: SELECT mostra “Foto salva”, e `cartoes/cartao_001.png` abre no celular com as cores certas;
  - sem Pokédex e sem Pokémon (save novo), nada trava; escolher Continuar logo depois de apertar R também não.
- [ ] `9588_remix_nao_iniciados.*`, compilar:
  - menu da equipe com menos de seis Pokémon: tocar num lugar vazio não faz nada, também ao trocar de lugar;
    tocar num Pokémon, em Sair, e usar os botões seguem iguais;
  - ligar para Ethan ou Lyra várias vezes, num save sem Kanto: ele ou ela não fala de lugares de Kanto.
- [ ] Pokéathlon, em `plataforma/aplicar.py`. A primeira compilação demora mais, porque o port traduz tudo de novo:
  - Corrida de Revezamento: trombar nos outros times; a prova termina normalmente e, quando o atingido está cansado,
    quem para é o Pokémon que está correndo;
  - Quebra-bloco: cansar um Pokémon até parar e trocar logo; nada trava, e a reserva mostra só as gotas de suor.
- [ ] Nomes nas caixas de batalha, compilar (`9589_remix_paises.*`, que também cuida dessas caixas, e texto nítido em `plataforma/aplicar.py`):
  - PIDGEY, PIDGEOTTO e outros nomes, seus e do rival, sem letra cortada nem borrada, tão nítidos quanto a caixa de
    mensagem; ver também em dupla, com apelido, ao trocar de Pokémon e depois de abrir a Bolsa;
  - nomes dos golpes, PP e teclado do nome continuam nítidos. Se ainda houver falha, mande as linhas `[GTEXT]` do log.
- [ ] Laterais da evolução e da troca (`plataforma/aplicar.py` e `9587_remix_defeitos.c`):
  - evoluir depois de uma batalha, com pedra e com Doce Raro: as laterais continuam a borda e não piscam;
  - trocar com um personagem do jogo: o mesmo. Se a borda tiver desenho, podem aparecer riscos horizontais;
  - logo depois da cena, batalha, mapa e menu da equipe têm as laterais de sempre.
- [ ] Última Bola, compilar (`9568_remix_bola.*`), contra um selvagem:
  - batalha comum: o botão aparece, e o toque ou L duas vezes jogam a Bola, como antes;
  - selvagem que usou Voar ou Cavar, no turno em que some: o botão some e L não faz nada; ele volta no turno seguinte.
    Abra a Bolsa nesse turno: o jogo também recusa a Bola;
  - selvagem com Substituto: o mesmo, até o boneco quebrar;
  - jogar a Bola Mestra pela Bolsa: na batalha seguinte, o botão mostra outra Bola.
- [ ] Escolher a Bola, compilar (`9572_remix_escolher_bola.*`, `aplicar.py`, `menu_pt.py`, `remix_cfg.h`, `remix_telas.h`).
  Ligar em L + R + Y, REMIX, Batalha, “Escolher a Bola”, com dois tipos de Bola ou mais na Bolsa:
  - o botão com a seta aparece à esquerda da Última Bola; o toque nele não escolhe LUTAR;
  - a seta e SELECT abrem a lista; toque e A escolhem, B e o X vermelho fecham sem mudar nada;
  - a Bola escolhida aparece no botão, e o toque nele joga essa mesma Bola;
  - com a lista aberta, o menu da batalha não se mexe; ao fechar, nada é escolhido sozinho;
  - mais de 12 tipos: L e R mudam de página;
  - a Bola Mestra não está na lista; com um tipo só, a seta some;
  - com “Campo na batalha” ligado, as etiquetas do clima não passam por cima da seta;
  - com a opção desligada, tudo fica como antes. Os itens registrados (Y no mapa) usam a mesma tela: confira também.
- [ ] Acentos no teclado de nomes, compilar (`9573_remix_teclado.*`). Dar um apelido a um Pokémon:
  - a quarta fila mostra Á À Â Ã É Ê Í Ó Ô Õ Ú Ç Ü em maiúsculas e em minúsculas, cada letra no centro da tecla;
  - o toque e o direcional escolhem a letra certa; as outras teclas continuam no lugar;
  - o apelido (ex.: Trovão) aparece certo na equipe, no resumo, na batalha, no PC e no painel de baixo;
  - salvar, fechar e abrir: o nome continua igual. Abrir o save no PKHeX: nenhum aviso novo por causa do nome;
  - num jogo novo, o nome do jogador com acento aparece certo nas falas e no Cartão de Treinador.
- [ ] Letras dos UNOWN nas Ruínas de Alph (só textos): a palavra AGUA aparece inteira; a frase dos símbolos da sala
  pequena e a do Relatório UNOWN cabem na caixa, sem letra faltando.
- [ ] Luzes e personagens duplicados, com `60 FPS FIELD` ligado (`plataforma/aplicar.py`):
  - Ecruteak à noite, parado e andando: cada luz fica no lugar, sem outra ao lado; ver por alguns minutos;
  - personagens, cercas e árvores iguais lado a lado também não saem do lugar; ver a pé e de bicicleta;
  - o movimento continua tão suave quanto antes, também ao entrar e sair de casas.
- [ ] Faixa da loja (`plataforma/aplicar.py`):
  - comprar e vender num Poké Mart: a faixa da descrição vai de um lado ao outro da tela, sem emenda visível;
  - ver também uma loja que não vende por dinheiro, e com as telas larga e NATIVE;
  - ao abrir e fechar a loja, a faixa surge e some junto com o centro; fora da loja, nada muda nas laterais.
- [ ] Geonet (`9589_remix_paises.*`): países em ordem (África do Sul depois de Afeganistão) e o lugar escolhido é o que fica marcado;
  ver também uma região, como Brasil > São Paulo.
- [ ] “Nv.” no lugar de “Lv.” no Hall da Fama, pelo PC, e na tela de lembrar golpes; nada cortado.
- [ ] Frases com quantidade: descartar 3 de um item na Bolsa, pôr Bolotas no Liquidificador e o primeiro ponto do
      Cartão Azul (rádio da Buena). O número vem depois do nome, e nada fica cortado.
- [ ] Interface em branco, prata e dourado (`plataforma/interface.py`, `plataforma/remix_menu.h`):
  - menu L + R + Y: nas cinco abas, letras inteiras em cima e embaixo, nada cortado; mudar de linha, grupo e aba
    atualiza a descrição; tocar nos grupos acerta o grupo certo;
  - o cartão de cima aparece uma vez só, na posição certa e sem estar de cabeça para baixo, nas telas larga, esticada
    e NATIVE; ao fechar, some junto com o menu. No log, `[REMIX] cartao do menu: camada pronta`;
  - abrir e fechar o menu umas 20 vezes, no campo e na batalha: não trava nem perde memória;
  - painel de toque, mapa, DexNav, página ZR e dados de batalha: cores novas, com o título das páginas de batalha legível;
  - na tela de cima, com letra inteira e sem cortar: nome de quem fala (encostado na caixa, sem cobrir o texto), aviso
    de item da Habilidade Pegar (testar com apelido e item compridos) e passos do Repelente;
  - painel: botão tocado com letra escura, e botão desativado legível, mas mais fraco que os outros;
  - slot de GBA: linha escolhida em dourado, “EM USO” e “A: INSERIR   B: FECHAR” inteiros; miniaturas do mapa e do
    DexNav com fundo grafite.
- [ ] Caminho até Red (`9570`, `9581`, `9586`), depois da Liga:
  - **Chefes mais difíceis** ligado: no Dojo, Falkner chega ao 72, Blaine ao 75 e Blue ao 82; a última revanche de um
    treinador do telefone segue [TELEFONE.md](TELEFONE.md);
  - **Veteranos** ligado: os 19 de [VETERANOS.md](VETERANOS.md) aparecem de frente para o caminho, no chão, sem tapar
    passagem nem piscar; sem a opção, ou antes da Liga, ninguém aparece;
  - falar com um: Não encerra; Sim abre a batalha com o nome, o retrato, a equipe e a fala de derrota dele. Conferir
    o Dom. Dragões Raul (3º andar), cuja classe não aparece no jogo original;
  - vencer: ele diz para voltar amanhã e não luta de novo no mesmo dia; no dia seguinte, luta. Perder: Centro Pokémon;
  - salvar ao lado de um veterano e abrir de novo; repetir com a opção desligada. Ninguém pode ficar preso no save;
  - **Selvagens fortes (ILEGAL)** ligado: do 60 ao 70 no Monte Prata (fora e dentro) e na Caverna Cerulean, na grama, no
    surfe e na pesca. Desligado: níveis do original. O aviso aparece inteiro no menu.

## Na volta ao PC principal

Envie o ramo daqui:

```powershell
git push -u origin sem-teste
```

Lá, diga ao Claude: “Busque o ramo sem-teste, teste a lista de docs/CONTINUAR.md e me mostre o resultado”.
