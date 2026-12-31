# Roadmap: HGSS Remix

Versão remix de Pokémon HeartGold e SoulSilver para o New 3DS: tradução para o
português do Brasil, bugs do original corrigidos, qualidade de vida (QoL) e
funções novas. Marque os itens à medida que forem concluídos e registre as
escolhas em [Decisões](#decisões).

Reescrito em 26/12/2026, com o port nativo como base. **Visão geral ilustrada:**
[roteiro/index.html](roteiro/index.html). Ela resume este arquivo e é atualizada junto.

## A base

O remix parte de um port nativo já jogável:
[unowncollectables/Pokemon-HeartGold-SoulSilver-New3ds](https://github.com/unowncollectables/Pokemon-HeartGold-SoulSilver-New3ds),
GPL-3.0. O que segue vem da leitura do código e da documentação no commit
`38cbae7` (25/12/2026):

| Ponto | Situação |
|---|---|
| SoulSilver (US) | Jogado em New 3DS real, segundo o autor; campo perto de 60 quadros por segundo |
| HeartGold (US) | Compila, mas **nunca foi jogado** |
| Compilação | devkitARM em Linux ou WSL. Não usa `mwccarm` nem Nitro SDK |
| Dados do jogo | Lidos da ROM do jogador, no cartão SD |
| Textos do jogo | Carregados da ROM (`a/0/2/7`), em 828 arquivos |
| Textos do port | Fixos no código, em inglês |
| Save | 512 KiB, no formato do cartucho |
| Idiomas | Nenhum suporte a tradução |

Camadas do código: decompilação → `pspoke` (port para PSP) → port de 3DS →
remix. O jogo é alterado por patches e *hooks* numerados, não por edição direta.

## Princípios

1. **O autor do remix decide o que muda.** O ponto de partida é o jogo original.
   Nenhuma mudança do port entra por padrão: cada uma é aprovada em
   [MUDANCAS.md](MUDANCAS.md).
2. **Nenhum conteúdo da ROM no repositório.** Só patches, traduções, ferramentas
   e arte própria, como no emerald3ds.
3. **Não divergir sem motivo.** Mudanças pequenas e separadas, para continuar
   recebendo as melhorias do port original.
4. **O jogo compila e roda em qualquer estágio.** Texto sem tradução fica em
   inglês; função pela metade fica desligada.
5. **Correção ou função nova tem chave**, e o comportamento original continua
   disponível.
6. **O save continua compatível com o cartucho.** Dados novos vão para arquivos
   separados, como o port já faz.
7. **Só é "feito" o que foi testado no console.** O emulador Azahar serve para o
   dia a dia.
8. **Código aberto, GPL-3.0, com os créditos.** É a condição da base.
9. **Nada é enviado ao pret**, que não aceita código gerado por IA.

## Visão geral

| Fase | Entrega | Depende de |
|---|---|---|
| 0 | Decisões de escopo e estilo | — |
| 1 | Port compilado e jogado sem mudanças | ROM do cartucho |
| 2 | Repositório do projeto | 1 |
| 3 | Infraestrutura de tradução e New Bark em PT-BR | 1, 2 |
| 4 | Tradução: nomes, descrições e Pokédex | 3 |
| 5 | Tradução: menus, batalha e gráficos | 3, 4 |
| 6 | Tradução: diálogos e mundo | 3, 4 |
| 7 | Tradução: interface do port | 3, 4 |
| 8 | Correção dos bugs do original | 2 |
| 9 | QoL e funções novas | 2 |
| 10 | HeartGold, estabilidade e desempenho | 1 |
| 11 | Teste completo e lançamento | conforme a versão |
| A | Opcional: ROM de DS | `mwccarm` |
| B | Opcional: base sem a camada de PSP | depois da 1.0 |

Depois da Fase 3, tradução (4 a 7) e código (8 a 10) podem andar em paralelo.

### Versões

| Versão | Conteúdo |
|---|---|
| 0.1 | New Bark até Violet em português, com os nomes e menus principais |
| 0.5 | Johto inteira, batalha e interface do port em português |
| 1.0 | Jogo completo em português, com as correções e o QoL aprovados |

---

## Fase 0 — Decisões

Cada item traz uma sugestão. As respostas vão para [Decisões](#decisões).

- [x] **Jogo principal.** SoulSilver (US) primeiro; HeartGold na Fase 10.
- [x] **Caixa dos termos.** A de HGSS ("Poção", "Rota 29"), com as espécies em maiúsculas, como diz o glossário.
- [x] **Relação com o port original.** Decidido em 30/12/2026: o remix é independente e não se junta ao port. A tradução
      não será oferecida a ele. O port continua como base, com os créditos e a licença GPL-3.0.
- [x] **O que muda no jogo.** Decidido em [MUDANCAS.md](MUDANCAS.md).
- [x] **Nome do repositório:** `hgss-remix-3ds`; `hgss-remix` é o fork antigo.

**Pronto quando:** todas as linhas tiverem uma decisão registrada.

## Fase 1 — Compilar e jogar o port sem mudanças

Este build serve só de diagnóstico; as mudanças do port são retiradas na Fase 2.
Nada de tradução ou código novo antes disso: precisamos saber como o port se
comporta para distinguir os erros dele dos nossos.

- [x] Extrair a ROM americana do cartucho e guardá-la fora do repositório.
- [x] Conferir o SHA-1: a nova extração de SoulSilver é idêntica à referência
      (26/12/2026). O build recusa outra ROM.

| ROM | SHA-1 esperado |
|---|---|
| SoulSilver (US) | `f8dc38ea20c17541a43b58c5e6d18c1732c7e582` |
| HeartGold (US) | `4fcded0e2713dc03929845de631d0932ea2b5a37` |

- [x] Conferir que os 280 patches do port aplicam no commit fixado (26/12/2026).
- [x] Ativar a virtualização na BIOS (*SVM Mode*).
- [x] Instalar o WSL2 com Ubuntu 24.04.
- [x] Instalar as ferramentas dentro dele.
- [x] Compilar e gerar o `.3dsx` e o `.cia`, no disco do Linux (26/12/2026, 11 min).
- [x] Azahar: abertura, menu e início de um novo jogo.
- [x] Azahar: carregar um save existente, campo e início de uma batalha.
- [ ] Salvar, fechar e continuar, no Azahar e no New 3DS. Não há registro do teste; está no
      [TESTES.md](TESTES.md#2-primeiros-10-minutos).
- [x] New 3DS: o `.3dsx` rodou em 26/12/2026 e o `.cia`, em 28/12/2026 (pacote 11, com o banner parado).
- [ ] Jogar até a primeira insígnia no New 3DS. Os defeitos do port já vão para
      [BUGS.md](BUGS.md#imagem-do-port).
- [x] Copiar o save antes de qualquer teste: é o primeiro passo do [TESTES.md](TESTES.md).
- [x] Fixar o commit que funcionou: `38cbae7`, no `compilar.sh`.

**Pronto quando:** SoulSilver compilado aqui chega à primeira insígnia no seu
New 3DS, e a lista de defeitos existentes está escrita.

O script [`tools/fase1/compilar.sh`](../tools/fase1/compilar.sh) faz a instalação,
confere a ROM e compila, usando os scripts do autor em commits fixos. Ele também
aplica os nossos ajustes, que ficam em `port/ajustes`. Funcionou
na primeira execução. O resultado fica em `E:\GitHub\HGSS-build`, fora do repositório.

**Se falhar:** o programa de build do autor
([patch-builder](https://github.com/unowncollectables/patch-builder)) serve para
comparar e saber se o problema é do nosso ambiente ou do port.

## Fase 2 — Repositório do projeto

**Decidido em 27/12/2026:** o projeto é novo e independente, não um fork. O repositório
guarda só o que é nosso (ajustes, tradução, ferramentas e documentos) e baixa o port num
commit fixo na hora de compilar, como o `compilar.sh` já faz. Os créditos estão em
[CREDITOS.md](CREDITOS.md). O fork atual, da decompilação, contém dados do jogo e não
serve para isso.

- [x] Criar o repositório novo, público e sem ligação de fork, com `LICENSE` (GPL-3.0),
      `README.md` e créditos: [hgss-remix-3ds](https://github.com/carlosmozart/hgss-remix-3ds).
- [x] Trazer este roadmap, o glossário e um `CLAUDE.md` com as regras.
- [x] Definir as pastas:
  - `tools/locales/pt_br/`: catálogos, glossário e referências;
  - `tools/`: ferramenta de tradução e auditoria;
  - `port/ajustes/`: mudanças no jogo, numa faixa de números só nossa (95xx).
- [ ] **Base limpa:** desligar por padrão tudo o que não foi aprovado em
      [MUDANCAS.md](MUDANCAS.md):
  - [x] as mudanças embutidas (`PSPOKE_QOL_*` e o patch 0308);
  - [x] os valores iniciais das configurações (`kCfgDefaults`);
  - [x] conferir no Azahar o menu de opções, a tela de baixo original e as
        chaves fixas, que ignoram o `config.txt`.
  - [ ] Conferir no jogo que Cut, MTs, MOs e lojas agem como no original, e que
        a evolução por troca de verdade continua funcionando.
- [x] Rotina para atualizar a base: ramo separado, build, lista curta de testes e só então fusão. Está em
      [ATUALIZAR.md](ATUALIZAR.md), com a análise do port até `f6c4b18` (30/12/2026).
- [ ] Atualizar a base para `f6c4b18` ou mais novo, depois dos testes do `sem-teste`. Sugestão: trazer o cenário da
      batalha e o Terminal Global, desligado. O autor decide.
- [x] Auditoria (`tools/auditoria.py`, escrita do zero): recusa ROM, save, jogo pronto, gráficos do jogo, trechos
      da ROM, falas em inglês, imagem sem origem anotada e dados pessoais, também nos commits antigos. Em 30/12/2026,
      0 recusados.
- [x] Créditos do port, do pspoke, do melonDS e da decompilação ([CREDITOS.md](CREDITOS.md)).
- [x] Cópias locais do port, do montador, do pspoke, das decompilações e das bibliotecas, nas versões usadas (30/12/2026).
      Ficam em `hgss-remix-copias`, ao lado deste repositório, com um `LEIA-ME.md`; nunca são publicadas. Restauradas
      sem internet, uma a uma. Falta montar o jogo com elas e copiar a pasta para o PC principal.
- [ ] Decidir o destino do fork atual. Apagá-lo é decisão sua; a cópia local
      continua útil como referência.

**Pronto quando:** um clone novo, num ambiente limpo, gera o mesmo jogo da Fase 1
e a auditoria passa.

## Fase 3 — Infraestrutura de tradução

Mesmo método do emerald3ds: o catálogo guarda só o português e o hash do inglês.

### Como o texto chega ao jogo

```
ROM do jogador ──> textos em inglês ──┐
                                      ├─> confere hash, códigos e largura
catálogos PT-BR (repositório) ────────┘        │
                                               v
                       arquivo de mensagens em português, no cartão SD
                                               │
                       o port lê esse arquivo no lugar do a/0/2/7
```

A leitura do código mostra que o jogo carrega os textos por um só caminho
(`NewMsgDataFromNarc`, arquivo 27). **Provado no Azahar em 26/12/2026; falta o
console.** A ROM no cartão não é alterada.

### Volume

| Conteúdo | Textos | Palavras (aprox.) |
|---|---|---|
| Todos os textos marcados como inglês | 49.246 | 321 mil |
| Pokédex em francês, alemão, italiano e espanhol | 1.976 | 32 mil |
| **O que sobra** | **47.270** | **289 mil** |
| — em arquivos ligados a mapas | 5.097 | 81 mil |

O número real é menor: há textos repetidos, sem uso e nomes que não mudam.

### Tarefas

- [ ] **Prova no console:** um texto com `ã`, `õ` e `ç` no New 3DS. No Azahar, provado em 26/12/2026.
- [x] Patch: se houver `sdmc:/3ds/soulsilver3ds/textos_pt.narc`, o port o usa; sem
      ele, ou se estiver cortado, usa a ROM (ajuste `9540` e
      `plataforma/remix_textos.h`). Os três casos foram testados no Azahar.
- [x] `tools/localize_portuguese.py`:
  - [x] Lê os textos da ROM do jogador (`--rom`): os 44.457 textos em inglês
        são iguais aos `.gmm`. Os outros 4.789 são sobras sem inglês. O arquivo
        `0729` (738 textos, nomes de treinadores) não tem `.gmm` e não foi
        comparado.
  - [x] Grava o arquivo em português (`--gerar`; o `compilar.sh` já chama).
  - [x] Identifica cada texto por arquivo e índice, com o hash do inglês.
  - [x] Confere os códigos: `{STRVAR_1 …}`, `{YESNO 0}`, `{COLOR …}`.
  - [x] Confere caracteres, largura em pixels, limite de letras e nomes repetidos.
  - [x] Confere o número de linhas por página (`\n`, `\r`), antes dos diálogos.
  - [x] `--check`, `--status` e `--show`.
- [x] Fontes do jogo: os acentos do português **já existem** nas fontes 0, 1, 2 e
      4. A fonte 3 é o alfabeto dos UNOWN: só tem A a Z, ! e ? (visto no código em 30/12/2026).
- [x] Textos nas letras dos UNOWN, corrigidos em 30/12/2026: a frase da sala pequena (`0079`, 4) e a do Relatório UNOWN
      (`0001`, 15) agora são iguais, sem acento e na largura certa; ÁGUA virou AGUA (`0198`, 2). O `--check` acusa
      acento, pontuação e linha larga nessa fonte (`fonte=3`). Falta ver no jogo.
- [x] Fonte da interface do port: aceita os acentos do português (`plataforma/aplicar.py` e ajuste `9592`).
- [x] "Texto nítido" do port com acentos: visto no Azahar nas opções, nas falas e na Bolsa.
- [x] Glossário: [`tools/locales/pt_br/GLOSSARIO.md`](../tools/locales/pt_br/GLOSSARIO.md),
      adaptado do emerald3ds.
- [x] Textos do HoennKantoWiki: já aproveitados na Fase 4, sem copiar os dados para cá.
- [x] Verificar o que depende da ordem das palavras: "selvagem" depois do nome,
      "Pokémon Semente", artigos e plurais dos itens. Revisto em 30/12/2026 nas frases com itens, lugares, espécies,
      classes e números; os lugares do telefone foram comparados com a agenda da ROM. Onze frases corrigidas; falta ver em jogo.
- [x] Manter o código de idioma do jogo em inglês, por causa do save e das trocas: nenhum ajuste o muda.
- [x] Traduzir New Bark (T20) inteira como teste. Falta ver no New 3DS.
- [x] Montar os diálogos com quebra de linha automática (`tools/montar_dialogos.py`)
      e guia para continuar em outro PC ([TRADUZIR.md](TRADUZIR.md)).

**Pronto quando:** New Bark está em português no New 3DS, sem texto cortado, e a
checagem falha quando o erro é real.

**Se a troca do arquivo não funcionar:** gerar uma cópia da ROM já traduzida no PC
do jogador. O port confere o SHA-1 só na compilação, então a cópia iria para o
cartão e a original continuaria sendo usada no build.

## Fase 4 — Nomes, descrições e Pokédex

Vem antes dos diálogos, que citam esses nomes.

| Conteúdo | Arquivo | Textos | O que já temos |
|---|---|---|---|
| Nomes de itens | `msg_0222` a `0224` | 537 cada | Emerald, para os itens até a Gen 3 |
| Descrições de itens | `msg_0221` | 537 | 42 no wiki |
| Nomes de golpes | `msg_0750`, `0751` | 468 cada | Emerald: 354 |
| Descrições de golpes | `msg_0749` | 468 | Wiki: 467 |
| Nomes de habilidades | `msg_0720` | 124 | Emerald: 76 |
| Descrições de habilidades | `msg_0722` | 124 | Wiki: 123 |
| Naturezas | `msg_0034` | 25 | Glossário |
| Classes de treinador | `msg_0730` | 129 | Emerald, em parte |
| Lugares | `msg_0279` | 235 | Regras do glossário |
| Pokédex HeartGold | `msg_0803` | 494 | Wiki: 493 |
| Pokédex SoulSilver | `msg_0804` | 494 | Wiki: 493 |
| Pokédex, terceira versão | `msg_0805` | 494 | Não aparece no jogo americano |
| Categorias | `msg_0816`, `0823` | 494 cada | Wiki: 354 distintas |
| Fitas | `msg_0424` | 403 | Emerald, em parte |

- [x] Nomes (26/12/2026): 1.976 textos em `tools/locales/pt_br/msg/` — golpes,
      habilidades, itens, naturezas, tipos, classes e lugares. Falta o autor
      revisar e falta vê-los no jogo.
- [x] Trocar os termos do wiki pelos oficiais (HP vira PS) e refazer as quebras
      de linha. Em 30/12/2026, nenhum "HP" nos textos em português.
- [x] Limites de tamanho: golpes e habilidades até 72 px, a largura do maior nome
      em inglês; golpes até 15 letras (`GetMoveName`). Itens e classes usam 76 px
      e lugares, 96 px e 21 letras. A ferramenta recusa o que passa. Falta ver a placa de entrada dos lugares.
- [x] Nomes dentro de frases: "X usou Y!" (`msg_0003`, montadas pela ferramenta a
      partir dos nomes), resumo do Pokémon (`0302`), meses (`0239`), itens com
      artigo e no plural (`0223`, `0224`). Vistos no Azahar, menos o artigo. Nas frases vale o
      nome por extenso; cabem 32 códigos por nome (`MessageFormat_New`).
- [x] Artigos e plurais dos itens em português.
- [x] Pokédex de HeartGold e SoulSilver (`0803`, `0804`): textos do AllGenWiki, com as
      linhas refeitas e encurtados quando passavam de três. O `0805` não aparece no
      jogo americano e ficou em inglês.
- [x] Categorias (`0816`; o `0823` é o da página “Dex EN” e fica em inglês): AllGenWiki, encurtadas como no emerald3ds quando não
      cabem em 140 px.
- [x] Medidas em metros e quilos (`0812` a `0815`), com os valores do próprio jogo.
- [x] Pokédex em outros idiomas: fica como está; é uma função do jogo.
- [x] Espécies ficam como no original.

**Pronto quando:** a checagem passa e as telas de Bolsa, golpes, resumo e
Pokédex estão conferidas no console.

## Fase 5 — Menus, batalha e gráficos

- [x] Menu principal, opções, menu Start, salvar. Conferidos no Azahar.
- [x] Bolsa e equipe. Vistos no Azahar: bolsos, ações, dar item, ensinar MT e trocar
      de lugar. Falta ver descartar, vender, Cartas, Cápsulas e as regras de torneio.
- [x] Resumo e Fitas (`0424`), PC (`0024`, `0025` e parte do `0191`), Cartas (`0232`,
      `0233`) e loja (`0435`). Vistos no Azahar: as três páginas do resumo, uma Fita,
      os quatro modos do PC, ler uma Carta, comprar e vender. Falta ver a página do
      ovo, soltar um Pokémon até o fim, os nomes dos fundos e escrever uma Carta.
- [ ] Teclado de nomes com acentos: programado em 30/12/2026 (`9573`), **falta compilar e ver no jogo**. Pedido do
      autor: sempre à vista, sem opção. A 4ª fila das páginas de maiúsculas e minúsculas, vazia no original, recebe
      Á À Â Ã É Ê Í Ó Ô Õ Ú Ç Ü. Pela leitura do código do PKHeX, os acentos são aceitos. Não conferido: troca com
      cartucho japonês ou coreano e servidores de GTS.
- [x] Batalha: mensagens (`msg_0197`, `0003`), Bolsa (`0005`), equipe (`0006`),
      condições, atributos e sabores (`0044`, `0443`, `0639`). Vistos no Azahar:
      menu, Bolsa, equipe, troca, golpe, desmaio, fuga e captura contra selvagem.
  - [ ] Ver em jogo: subida de nível, aprender golpe, evolução, Safári e Concurso de Insetos.
        Treinador e batalha em dupla foram vistos no Azahar em 28/12/2026.
  - [x] Descrições de golpes (`0749`), itens (`0221`) e Habilidades (`0722`).
        Vistas no Azahar na Bolsa, no resumo e na batalha; falta
        a tela de detalhe do golpe na batalha,
        o Relembrador de Golpes e o Castelo de Batalha.
  - [x] Batalha por conexão e gravações (`0300`, `0638`) traduzidas. Falta ver no jogo.
- [x] Pokégear: telefone, rádio, mapa e cartões. Agenda, uma ligação, mapa e temas vistos no
      Azahar; falta ver um programa de rádio e o registro de contatos.
- [x] Pergunta da tela do nome (`0249`).
- [x] Pokédex (`0802`): lista, detalhes, área, tamanho, formas e busca, com a busca por
      altura e peso em metros e quilos (ajuste `9590`). As espécies não mudam de nome,
      então a ordem alfabética é a do jogo.
- [x] Imagens da Pokédex: `tools/graficos_portugues.py` redesenha botões e títulos a
      partir da ROM do jogador e gera `zukan_pt.narc`, que vai para o cartão junto do
      `textos_pt.narc`. Serve de modelo para os outros gráficos com palavras.
- [x] Demais imagens com palavras: `tools/imagens_portugues.py` redesenha tipos, estados,
      PS, Cartão de Treinador, teclado do nome, dias do Pokégear, Sim e Não, categorias de
      Concurso e placas do Pokéathlon em 25 arquivos da ROM e gera `imagens_pt.bin`. As
      peças da barra da batalha ficam no código (ajuste `9598`). Os nomes estão no glossário.
  - [ ] Ver em jogo as placas das outras provas do Pokéathlon; as da Barreira de Choque foram
        vistas no Azahar. Ver também as caixas da batalha em dupla.
  - [x] Imagens das funções de conexão, em 28/12/2026: letreiros da Gula do SWALOT e do Estouro
        WOBBUFFET, colocações, resultado da batalha em conexão, botões e abertura do Registro
        de Batalhas. Falta ver no jogo.
  - [x] Imagens da Fronteira de Batalha, em 28/12/2026: telões e quadrados da roleta do Arcade
        (PS, Nv, PB) e etiquetas de categoria do Palco. Falta ver no jogo.
- [x] Pokéathlon, Safári e Fronteira de Batalha.
- [x] Menu de configurações do port (L + R + Y): `port/ajustes/plataforma/menu_pt.py`.
- [x] Painel inferior do port: `port/ajustes/plataforma/painel_pt.py` (ver a Fase 7).
- [x] Páginas Y da batalha e aviso de efetividade: também no `painel_pt.py`.
- [x] Voltorb Flip (`msg_0039`) e Concurso de Insetos (`msg_0246`), em 27/12/2026.
- [x] Registro de Batalhas (`msg_0013`, `msg_0026`), em 28/12/2026: vídeos, buscas, rankings,
      erros de conexão e as estatísticas do Registro da Fronteira.
  - [ ] Ver em jogo: o menu inicial, a lista de locais de batalha e as estatísticas. Vários
        botões e nomes de locais ficaram mais largos que os do inglês.
- [x] Condições, tipos e atributos com as abreviações do glossário, nos textos e nas imagens.
- [ ] Fala Fácil:
  - [x] As 389 palavras (`msg_0285` a `0291`), em 28/12/2026; 246 vieram do emerald3ds.
  - [x] Ordem alfabética portuguesa nas listas por grupo e por letra, em 28/12/2026 (ajuste
        `9599`, gerado por `tools/ordem_fala_facil.py`). As palavras são guardadas como
        números, então saves e trocas não mudam. Testado no computador, fora do jogo.
  - [x] Nomes das Habilidades em maiúsculas (`msg_0721`), os mesmos do `0720`, em 28/12/2026.
  - [x] Compilar com o ajuste `9599`: listas em ordem, vistas no Azahar em 28/12/2026.
  - [x] A tela de escolha (`msg_0282` a `0284`) e as 100 frases que usam as palavras (`0292` a
        `0296`), em 28/12/2026.
  - [ ] Ver em jogo, com palavras longas nas frases.
- [x] Nomes dos Selos (`0015`, `0016`), Acessórios (`0216`, `0217`) e Cenários (`0218`) e
      tela de enfeitar (`0215`), em 28/12/2026. Falta ver em jogo.
- [ ] Sala União:
  - [x] Falas, convites e menus (`0738`), recepção e Coliseu (`0046`), mistura de recordes (`0422`)
        e Troca Giratória (`0206`, `0207`), em 28/12/2026. Os cumprimentos em outros idiomas
        ficam como no original.
  - [x] Pessoa que cria e troca os grupos (`0204`) e janelas de espera e regras das batalhas e
        do Pokéathlon em conexão (`0182`), em 28/12/2026.
  - [ ] Ver em jogo: exige duas pessoas em conexão, menos a recepção e a atendente.
- [ ] Funções de conexão:
  - [x] Textos, em 28/12/2026: Pokéwalker (`0274`, `0275`, `0276`, `0280`), Presente Misterioso
        (`0247`), troca (`0179`, `0183`), migração para o Pal Park (`0301`), erros (`0041`, `0800`),
        Clube Wi-Fi e Pal Pad (`0267`, `0778`, `0779`), GTS (`0775`), Torre de Batalha Wi-Fi
        (`0028`, `0774`), Geonet e países (`0186`, `0780` a `0798`), Wii (`0188`) e Praça Wi-Fi
        (`0236`, `0753` a `0767`, `0776`, `0777`, `0801`).
  - [ ] Ver em jogo. Várias dependem dos servidores da Nintendo ou de outro aparelho; dá para ver
        sem eles o Pal Pad, a Geonet, o começo do Pokéwalker e do Presente Misterioso.
  - [x] Países e regiões em ordem alfabética portuguesa (`9589`, gerado por `tools/ordem_paises.py`).
        O número gravado no save não muda. Falta compilar e ver na Geonet.
- [x] **Gráficos com palavras:** feitos nos itens acima (Pokédex, tipos, condições, botões, placas e logo), sempre
      redesenhados a partir da ROM do jogador.
- [x] Os dois últimos textos em inglês, "Lv." no Hall da Fama (`0181`) e ao lembrar golpes (`0747`), viraram "Nv.".
      Em 30/12/2026, só restam em inglês nomes próprios, menus de teste e a Pokédex em outros idiomas.
- [x] Créditos: originais mantidos, com os títulos traduzidos, e os do projeto em [CREDITOS.md](CREDITOS.md).

**Pronto quando:** nenhuma tela comum mostra inglês e nenhum texto está cortado,
com e sem a tela larga.

## Fase 6 — Diálogos e mundo

O maior volume. Segue a ordem do jogo, para testar jogando. Os códigos são os
dos arquivos (`msg_NNNN_T20…`); cada bloco inclui as casas e os interiores.

- [x] **1. New Bark a Violet:** T20, T21, T22, R29 a R31, R46 e Sprout Tower
      (D15).
- [x] **2. Azalea e Goldenrod:** T23, T25, R32 a R35, Union Cave (D25), Slowpoke
      Well (D26), Ilex Forest (D36), Ruins of Alph (D24), Radio Tower (D23) e
      túnel de Goldenrod (D37). Falta ver no jogo as cenas da
      Equipe Rocket.
- [x] **3. Ecruteak, Olivine e Cianwood:** T27, T26, T24, R36 a R41, National
      Park (D22), Burned Tower (D18), Bell Tower (D17), farol (D27), Whirl
      Islands (D40), rotas de água W40 e W41, R47, R48, D48 e D50.
- [x] **4. Mahogany e Blackthorn:** T28, T29, T30, R42 a R45, Mt. Mortar (D38),
      loja e esconderijo Rocket (D35), Ice Path (D39), Dark Cave (D42) e
      Dragon's Den (D44).
- [x] **5. Liga:** R26, R27, Tohjo Falls (D45), Victory Road (D43) e Indigo
      Plateau (T10), com o Hall da Fama, o portão da Liga (R22) e a cena do CELEBI
      com Giovanni. Créditos (`msg_0440`) com os títulos traduzidos.
- [x] **6. Kanto:** S.S. Aqua (P01), T01 a T09, T11, R01 a R25, R28, D01, D02,
      D10, D11, D46, rotas de água W19 a W21 e Mt. Silver (T31, D41).
      Com os treinadores e os menus de elevador, Cacos, bebidas e Fósseis.
- [x] **7. Atividades:** Safári (D47), Pokéathlon (D49) e Fronteira de Batalha (D31,
      D32) traduzidos em 27/12/2026.
- [x] **8. Eventos:** Ruínas Sinjoh (D51), Torre Enterrada (D52) e entregas (`msg_0209`).
- [x] **Textos comuns:** Centro Pokémon (`msg_0040`), placas e objetos traduzidos.
      A Creche (`msg_0439`) e os irmãos da semana (`msg_0752`) também.
      Em 27/12/2026 entraram os que tinham escapado: escolha do inicial (`0190`), Ovo
      (`0187`), volta ao Centro Pokémon (`0203`), MOs no campo (`0211`), itens achados
      (`0199`, `0210`), lembrar golpes (`0747`), Cartão de Treinador (`0727`), Relatório
      UNOWN (`0001`), Ruínas de Alph (`0002`), fotos (`0000`, `0030`) e Cápsulas (`0011`).
- [x] **Treinadores:** `msg_0728` (1.685 de 1.717 textos).
- [x] **Treinadores da Fronteira:** `msg_0724`, traduzido em 27/12/2026.
- [x] **Treinadores da Fronteira em conexão:** `msg_0723` (903 textos), em 28/12/2026. Só
      aparece na Torre por conexão com um Diamond ou Pearl, então é difícil ver em jogo.
- [x] **Restos**, em 28/12/2026: Vasos de Frutas (`0248`), quadro de recordes (`0421`), nomes de
      Pokémon e de classes com artigo (`0238`, `0731`), legenda das fotos (`0000`), formas do
      ROTOM (`0802`) e menus que faltavam (`0191`). Falta ver em jogo.
- [x] Nomes de 28/12/2026 conferidos na Bulbapedia; os oficiais estão no glossário.
- **Ficam como estão:** menus de teste (`0151` a `0178`, `0297`, `0299`, `0437`), nomes de
  pessoas e de Pokémon, e os textos da Pokédex em outros idiomas (`0805` a `0827`).
- [x] **Telefone:** Ethan e Lyra (`msg_0662`, `0663`) e os outros contatos.
- [x] **Rádio:** `msg_0412` a `0419`.
- [x] **Pokémon que segue o jogador:** `msg_0265` (759 falas), em 27/12/2026.

Regras do emerald3ds que continuam: "você" e tom informal; texto que serve para
menino e menina não flexiona gênero; nomes de personagens ficam como estão.
Ethan e Lyra trocam de papel conforme o jogador.

**Pronto quando:** os oito blocos foram jogados no console em português.

## Fase 7 — Interface do port

Estes textos estão no código do port, não na ROM.

- [x] Interface do port só em português. A escolha de idioma só serviria para oferecer a tradução ao port original, o que
      foi descartado em 30/12/2026.
- [x] Nomes sem duas traduções: lugares e itens vêm do jogo; golpes, Habilidades, naturezas e fitas, dos catálogos.
- [x] Configurações: abas, linhas e descrições (`menu_pt.py`).
- [x] Painel da tela de toque: coluna de botões, mapa, telefone, rádio, equipe, bolsa,
      ovos, clima, DexNav e seus avisos (`painel_pt.py`). Os lugares e os itens vêm do
      jogo, agora com acento (ajuste `9592`), e os golpes vêm do catálogo `0750`.
  - [x] Compilar com o `painel_pt.py` e o ajuste `9592` (28/12/2026).
  - [ ] Ver no jogo: o rádio, a Creche e, em Kanto, se as áreas continuam escondidas até a primeira visita.
        O painel, o mapa e a busca no DexNav foram vistos no Azahar em 28/12/2026.
- [x] Dados de batalha, captura, dano e busca (Y na batalha) e aviso de efetividade no
      menu de golpes. Habilidades e naturezas vêm dos catálogos `0720` e `0034`.
  - [x] Páginas da batalha vistas no Azahar em 28/12/2026, contra um treinador e em dupla.
  - [x] Página de busca de shiny fora da batalha (ZR). Vista no Azahar em 28/12/2026.
- [x] Mapa de encontros e DexNav (`painel_pt.py`).
- [x] Lista de fitas (X no resumo), com os nomes do catálogo `0424`. Vista no Azahar em 28/12/2026.
      Conquistas, tarefas diárias e festivais foram recusados e ficam em inglês, desligados.
- [x] Avisos (bateria, FPS, cópia do save), janela de salvar, escolha do servidor da GTS,
      slot de GBA, pergunta do Repelente (ajuste `9550`) e telas de erro. As telas de erro não têm acento: a letra do console do
      3DS não os desenha. A lista de `verbose_boot=1` fica em inglês, como o `log.txt`.
  - [ ] Ver no jogo: a janela de salvar, o aviso do FPS e a escolha do servidor da GTS.
- [x] Registros internos (`log.txt`) ficam em inglês, para relatar erros ao autor.

**Pronto quando:** a tela de baixo e as configurações estão em português, sem
texto cortado.

## Fase 8 — Correção de bugs do original

O port usa uma versão anterior da decompilação, com partes em assembly traduzido.
A nossa cópia, completa em C, serve de **mapa**: ela aponta o erro, e a correção é
feita no port. Primeiro é preciso ver se o erro ainda existe lá.

A nossa decompilação tem cerca de 80 comentários `BUG` ou `UB` (comportamento indefinido).
Nem todos afetam o jogador: cada um é confirmado antes de ser corrigido.

A lista, com causa e correção, está em [BUGS.md](BUGS.md).

- [x] **Primeira correção: barra de HP lenta.** Conferida numa batalha no Azahar;
      falta ver no console.
- [x] Completar a lista com efeito, chave e situação: está em [BUGS.md](BUGS.md).
- [x] Juntar bugs conhecidos pela comunidade (listas da Bulbapedia, 27/12/2026).
- [x] **Segunda leva: 15 bugs** de batalha, IA, campo e gravação (ajuste `9560`,
      27/12/2026). Falta ver no console.
- [x] **Terceira leva: valores não iniciados** (ajuste `9588`, 30/12/2026): ligação do amigo de infância,
      sorteio de acessório e dois toques no menu da equipe. Falta compilar e ver no jogo.
- [x] **Já escritos na nossa decompilação, só desligados:** os dois ficam desligados; o motivo está em BUGS.md.
- [x] **Batalha e IA:** a falta da checagem de Encore não tem efeito.
- [x] **Última Bola:** recusa o arremesso contra Pokémon fora de alcance ou com Substituto, e nunca escolhe a Bola
      Mestra (ajuste `9568`, 30/12/2026). Falta compilar e ver no jogo.
- [x] **Escolher a Bola** (`pick_ball`, desligada no início): lista de Bolas no menu da batalha, pela seta ao lado da
      Última Bola ou por SELECT (ajuste `9572`, 30/12/2026). Falta compilar e ver no jogo.
- [ ] **Visual novo do menu da batalha**, com LUTAR e a Bola em cima, na ideia do emerald3ds. Decidir depois dos testes;
      o código e a arte de lá não podem ser copiados (licença).
- [x] **Travamentos e memória:** as anotações de `billboard_lists.c`, `map_object.c`, `player_avatar_movement.c` e
      `code_entry.c`, lidas em 30/12/2026, não acontecem no jogo. Nada mudou; os motivos estão em BUGS.md.
- [x] **Pokéathlon:** as 20 anotações lidas em 30/12/2026. Corrigidos o cansaço no Revezamento e a reserva sem
      fôlego no Quebra-bloco; falta compilar e ver no jogo. O resto fica como no original, com o motivo em BUGS.md.
- [ ] **Frontier e conexão:** a comparação de datas não tem efeito sem o servidor; faltam os comandos sem retorno,
      que pedem dois consoles.
- [x] Os demais comentários `UB`, relidos em 30/12/2026: ficam como no original. Quase todos só falham com um valor que o
      jogo nunca manda. O único que não foi analisado a fundo é o toque na tela de rankings (`view_rankings.c`).

Bugs dos quais jogadores gostam ou dependem são discutidos antes de sair.

**Pronto quando:** toda anotação estiver corrigida ou com um motivo para ficar.

## Fase 9 — QoL e funções novas

### O que o port já oferece

A lista, com o efeito e a chave de cada função, está em
[MUDANCAS.md](MUDANCAS.md).

- [ ] Testar no New 3DS as aprovadas; todas já estão traduzidas. A lista está no
      [TESTES.md](TESTES.md#7-funções-do-remix).
- [x] Separar as que vêm juntas: troca e amizade (`9510`); reações, festivais e lojas (`9520`).
- [x] Retirar as removidas, também dos menus: o `aplicar.py` para com erro se uma linha do menu ficar sem decisão.

### Novas, do remix

- [x] Exp. Share da Geração 6, depois de obter o item. Falta testar no console.
- [x] Pokémon de evento por missões depois da Liga, e os Regis por batalha e troca. Falta testar no console.
- [x] RELEMBRAR no menu do Pokémon, como no emerald3ds. Falta testar no console.
- [x] As 14 funções aprovadas do emerald3ds, em
      [MUDANCAS.md](MUDANCAS.md#vindas-do-emerald3ds). Falta testar no console.
- [x] As 9 funções aprovadas dos jogos atuais (faltam testes no console), em
      [MUDANCAS.md](MUDANCAS.md#dos-jogos-atuais).

- [x] Novas equipes dos líderes e da Elite Four, como opção, em [CHEFES.md](CHEFES.md)
      (ajuste `9570`). Falta testar no console.
- [x] Encontros selvagens otimizados, em
      [BALANCEAMENTO.md](BALANCEAMENTO.md). Falta testar no console.
- [x] Selos de tipo da Pokédex em português (17 selos; versão 19). Falta testar no console.
- [ ] O autor ainda vê os tipos em inglês na Pokédex do console (29/12/2026). No emulador, a ficha e a busca saem em português:
      conferir se o `zukan_pt.narc` novo foi copiado para o cartão.
- [x] Exp. Share no início (`exp_share_start`) e Ovos rápidos, com um ciclo só (`egg_one_cycle`), como opções (versão 20).
      Falta testar no console.
- [x] Etiqueta com o nome de quem fala menor e com a moldura da caixa de diálogo. Falta testar no console.
- [x] Silhueta preta ao colher Bolotas, em [MUDANCAS.md](MUDANCAS.md#defeitos-do-port-achados-nos-testes). Falta testar no console.
- [x] Botão Liberar espaço no instalador, para a versão 0.0.2.
- [x] Personagem fora do lugar por um instante ao entrar em casas (versão 20): a imagem intermediária dos 60 quadros confundia
      duas pessoas iguais a um bloco de distância. Falta testar no console.
- [x] Faixa da loja até as bordas da tela larga. Falta compilar e testar no console.
- [x] Luzes duplicadas à noite em Ecruteak: o mesmo erro, com objetos maiores. Falta compilar e testar no console.
- [x] Quadrado preto ao abrir e fechar o resumo (versão 20): as laterais da tela larga agora escurecem junto. Falta testar no console.
- [x] Equipes do rival (seis lutas) e do Red, na opção `boss_teams`, em [CHEFES.md](CHEFES.md#rival-e-red). Falta testar no console.
- [x] Barras nas laterais da ilustração de entrada, como na Torre do Sino (versão 20). Falta testar no console.
- [x] Interface do port em branco, prata e dourado, com letra mais grossa no menu L + R + Y (pedido de 30/12/2026):
      `plataforma/interface.py` e `plataforma/remix_menu.h`. O texto da tela de cima do menu era reduzido e depois
      esticado; agora é desenhado no tamanho da tela. Visto só em imagem simulada: falta compilar e testar.
- [x] Revisão da interface, em 30/12/2026: letra inteira nas etiquetas da tela de cima e no slot de GBA, mais contraste
      nas páginas de batalha e nos botões do painel, e fundo grafite nas miniaturas. O verde continua nos pinos e no
      fundo do mapa. Visto só em imagem simulada: falta compilar e testar.
- [x] Caminho até Red: as sete propostas de [roteiro/caminho_red.html](roteiro/caminho_red.html) foram aprovadas em
      30/12/2026 e programadas. Dojo de 72 a 75 e [telefone](TELEFONE.md) de 66 a 72, na opção `boss_teams`;
      [19 veteranos](VETERANOS.md) com uma luta por dia (`veterans`, ajuste 9586); e selvagens de 60 a 70
      (`strong_wild`, ajuste 9581), com o aviso ILEGAL no nome. Red fica como estava. Falta compilar e testar.
- [ ] Card personalizado, como o do emerald3ds (pedido de 28/12/2026). Das 11 ideias de
      [roteiro/cartao.html](roteiro/cartao.html), o autor aprovou cinco em 30/12/2026: Pokémon ao lado, equipe,
      escolher os dados, como ganhar as estrelas e salvar como imagem, com o Nº ID. A cor segue as estrelas,
      como no original. A pedido do autor, a moldura do cartão foi esticada para caber as 16 insígnias, sempre.
  - [x] No cartão do menu inicial (ajuste 9567, seis opções `card_*`, desligadas no início). Falta compilar e testar.
  - [ ] No cartão do menu do jogo, depois do teste do primeiro.
- [x] Cartão de Treinador na tela Continuar (versão 20): personagem, insígnias, nome, dinheiro, Pokédex e tempo na tela
      de cima, pelo ajuste `9567_remix_cartao`. Falta testar no console.
- [x] Nature, EVs e IVs competitivos em todos os chefes, na opção `boss_teams` (versão 20). Falta testar no console.
- [x] Equipes novas da Equipe Rocket (sete lutas) e de Giovanni, aprovadas com mudanças em 29/12/2026, na opção `boss_teams`
  (versão 21). Falta testar no console. A luta de Giovanni só abre com o Celebi de evento.
- [x] Etiqueta com a versão no canto da tela de título (versão 21); o número fica em `port/ajustes/plataforma/versao.txt` e
  sai também no menu HOME, no menu L + R + Y e nos relatórios de erro. Falta testar no console.
- [x] IVs e EVs nos próprios números da página de atributos, com o Y, como no emerald3ds (versão 21, `summary_ivs`). Visto no
  emulador; falta testar no console.
- [x] Logo do remix no lugar do original na tela de título e “Remix por CARLOS MOZART” embaixo (versão 22). O logo é provisório:
  para trocar, basta `port/ajustes/plataforma/remix_logo.png` (226x159, com transparência). Falta testar no console.
- [x] Telas em comum com o emerald3ds (versão 23; ganchos 9567 e 9571, `plataforma/remix_telas.h`). Falta testar no console:
  - Cartão ao continuar com o lugar do save e a tela larga.
  - Aviso de efetividade com a Habilidade conhecida, golpes de dano fixo e "efetivo"; "Sim" só fala de espécies já vistas.
  - Campo (atributos, clima, barreiras e turnos) e botão da Última Bola no menu da batalha.
  - Itens registrados numa lista com toque, aberta pelo Y; R + Y e L + Y continuam.
  - Grupos nas abas BATALHA, JOGO e REMIX do menu L + R + Y, com ZL/ZR, toque ou passando do fim da lista.
  - IVs e EVs: o Y continua, e o toque no botão da página faz o mesmo. Os números ficam na tela de cima, que não tem toque.
  - Passos do Repelente no mapa (`repel_steps`).
  - A avaliar: velocidade do jogo com ZL/ZR.
- [x] Eusine, Kimono Girls, recrutas da Rocket e segunda rodada da Elite Four e do Lance (versão 23), aprovados em 29/12/2026.
  Regra do autor para todo time refeito: quem chega ao nível de evoluir, evolui; do nível 36 em diante, também por pedra, troca ou felicidade (versão 25), menos o Pikachu do Red (`confere_evolucao.py`).
- [x] Rebalancear 287 treinadores de ginásio e de rota (`rotas_remix.py`), aprovados com mudanças em 29/12/2026 (versão 24). Falta testar no console. Antes:
  - Treinadores dos ginásios de Kanto: 43 a 53, até 17 abaixo do líder do remix.
  - Rotas depois de Ecruteak: em média 10 níveis abaixo do jogador em Johto e 5 a 15 em Kanto.
- [x] Escolher entre as 14 ideias das hackroms Recharged (7 aprovadas e programadas), em
      [MUDANCAS.md](MUDANCAS.md#das-hackroms-recharged).

**Pronto quando:** cada função aprovada tem chave, descrição em português, teste
no console e uma linha no changelog.

## Fase 10 — HeartGold, estabilidade e desempenho

- [x] Logo (`heartgold_logo.jpeg`) e ícone (`heartgoldremix.jpeg`) do HeartGold Remix, entregues pelo autor em 30/12/2026.
      Viraram `remix_logo_hg.png`, `remix_banner_hg.png` e `remix_icon_hg.png`, em `port/ajustes/plataforma/`.
- [x] Montagem preparada para a HeartGold (31/12/2026, ramo `ideias`, sem compilar): o `compilar.sh` e o instalador
      reconhecem a versão pela ROM; `aplicar.py` também altera `pspoke-hg`; nome, logo, ícone, banner e som do menu HOME
      mudam com ela. Os saves e a pasta do cartão são separados.
- [ ] Preparar o jogo para a HeartGold: Mantine, Phanpy e Gligar já existem nela, então faltam trocas para os exclusivos da
      SoulSilver (`encontros_remix.json`); a missão do Kyogre só existe na SoulSilver, e a inversa, com o Groudon, está por
      fazer; textos e imagens precisam ser gerados com a ROM dela.
- [ ] **HeartGold:** compilar, testar no Azahar e depois no console. É território
      novo: nem o autor o jogou.
- [ ] Conferir as diferenças entre as versões: abertura, lendários, encontros e
      textos.
- [ ] Telas que o autor ainda não abriu num 3DS: Battle Frontier e a edição do
      Safári.
- [x] Salas da Fábrica e a arena do Castelo (`frontier_map.c`): o fundo saía embaralhado.
      A biblioteca gráfica do port cortava o bloco de desenhos da camada BG2
      (`blockID % 8` em `G2_GetBG2CharPtr`), o que o DS não faz: o bloco 8 ia para o 0 e
      cobria a camada de texto. Corrigido em `port/ajustes/plataforma/aplicar.py`; Castelo,
      Fábrica, Arcade, Palco e Torre conferidos no Azahar.
- [ ] Defeitos do port: corrigir aqui os que atrapalham o jogo. A lista está em [BUGS.md](BUGS.md#imagem-do-port).
- [ ] Desempenho: transições, batalhas pesadas e primeira visita a cada mapa.
- [ ] 3D estereoscópico e tela larga em todas as telas comuns.
- [ ] Suspender, fechar a tampa, voltar ao HOME e reiniciar.
- [ ] Save: ida e volta entre o port e uma cópia do save do cartucho.
- [x] Wi-Fi Plaza: fica fechado, porque não funciona no port ([MUDANCAS.md](MUDANCAS.md#sem-decisão)).
- [ ] Minijogos do Wi-Fi Club: hoje não funcionam no port. Decidir se ficam fora.

**Pronto quando:** as duas versões vão do começo aos créditos sem travar.

## Fase 11 — Teste e lançamento

- [ ] Seis funções aprovadas pelo autor em 30/12/2026, programadas no ramo `ideias`, sem compilar. Marcada = escrita, não testada. Detalhes em
      [MUDANCAS.md](MUDANCAS.md#aprovadas-para-depois-dos-testes); a página de propostas é [roteiro/ideias.html](roteiro/ideias.html).
      Falas e equipes do Kyogre e do Silver: [roteiro/missoes.html](roteiro/missoes.html), aprovadas em 30/12/2026:
  - [x] Missão do Kyogre (`kyogre_quest`, ajuste 9576), que abre o caminho para o Rayquaza sem troca;
  - [x] Caderno de missões (`quest_notes`, ajuste 9577);
  - [x] Torneio dos Líderes, com 4 ou 8 lutas (`leader_cup`, ajuste 9575);
  - [x] Safári sem espera (`safari_now`, ajuste 9593), legal no PKHeX;
  - [x] Bolas do Kurt na hora (`kurt_now`, ajuste 9591);
  - [x] Despedida do Silver, em New Bark (`silver_farewell`, ajuste 9574).
- [x] **Selvagens das duas versões (ILEGAL)**, `both_versions`, ajuste 9582 (31/12/2026): aprovada pelo autor com metade da
      chance, enxames e Cabeçada. **Ilegal no PKHeX**, com aviso no menu, no guia e nas novidades. Falta compilar e testar.
- [x] Lista de testes no console: [TESTES.md](TESTES.md), agora uma só, na ordem do jogo.
- [x] Preparar a próxima compilação (30/12/2026): 33 dos 34 ajustes do remix foram aplicados em ordem numa cópia do código
      do port, duas vezes. Um erro pararia a compilação, o caminho de um arquivo no `9589`, e foi corrigido.
      O `9530` depende do SDK e não rodou, mas não mudou desde a última compilação.
      Em 31/12/2026, nova leitura da interface, do cartão, dos veteranos (derrota e volta ao mapa) e da lista de Bolas
      (batalha que muda de tela com ela aberta): nenhum erro novo. Continua sem compilar.
- [ ] Jogo completo em português em uma versão; na outra, os trechos diferentes.
- [ ] Revisão dos textos por alguém que não traduziu.
      - Em 30/12/2026, três pendências resolvidas: Senhora da Creche, Paranormal (Psychic, na pesquisa da
        Praça) e “Sequência:” (win streak). Outras 23 correções, que estavam só em `msg/`, passaram para
        `dialogos/`, para a montagem não as desfazer. Falta ver no jogo.
- [ ] Forma de instalar sem Linux: o nosso instalador (`instalador/`) pede a ROM, monta o jogo no Ubuntu do Windows e
      copia para o cartão. Em 28/12/2026, montou do zero em 13 minutos neste PC, e o jogo abriu no emulador.
      O `.exe` sai na [página de versões](https://github.com/carlosmozart/hgss-remix-3ds/releases). Falta testar num
      Windows sem o Ubuntu.
- [x] Não publicar ROM, `.cia` nem arquivo de mensagens pronto: ele mistura nossa
      tradução com textos do jogo. O `.gitignore` e a auditoria barram.
- [x] Auditoria antes de publicar: o GitHub a roda antes de criar o instalador e de publicar a página. Falta ver
      a primeira execução lá. O `.exe` pronto não é aberto; só os arquivos de que ele é feito.
- [ ] Guia de instalação, changelog, créditos e problemas conhecidos. Escritos em 30/12/2026:
      [GUIA.md](GUIA.md), [NOVIDADES.md](NOVIDADES.md) e [CREDITOS.md](CREDITOS.md). Falta a revisão do autor
      e acertar as novidades depois dos testes (os itens com ◻).

**Pronto quando:** alguém de fora instala e joga seguindo só o guia.

---

## Opcional A — ROM de DS

Fora do caminho principal. Só vale se quisermos jogar em DS, DSi, flashcart ou
emulador. Os catálogos de tradução servem do mesmo jeito.

### O que já temos

O clone em `E:\GitHub\NitroSDK` (`ntrtwl/NitroSDK`) é uma **decompilação do
SDK**. Não é o pacote que o build deste projeto espera, o Nitro SDK 3.2:

| O build precisa de | No clone? | Saída possível |
|---|---|---|
| `mwccarm` (compilador), várias versões de 1.2 a 2.0 | Não | Obter legalmente. **Sem ele não há ROM** |
| `makelcf.exe` | Só o código-fonte | Compilar com flex, bison e meson |
| `makerom.exe` | Não | Avaliar o `nitrorom`, do pokeplatinum, ou o SDK 3.2 |
| `makebanner.exe` | Não | Idem |
| `ARM9-TS.lcf.template` | Sim | Conferir se gera o mesmo resultado |
| `ARM7-TS.lcf.template` | Não com esse nome; há `ichneumon_sub.lcf.template` | Testar no lugar dele |
| `mwldarm.response.template` | Não | Escrever um equivalente ou usar o SDK 3.2 |

Dois caminhos:

- **A. SDK 3.2 oficial, obtido legalmente.** É o previsto pelo `INSTALL.md`,
  sem adaptações.
- **B. Clone + ferramentas abertas.** Usa o que já temos, mas exige adaptar o
  build. A comparação com a ROM original diz se deu certo.

Os dois precisam do `mwccarm`. Compilador e SDK são proprietários e ficam fora
de qualquer repositório.

### Tarefas

- [ ] Obter o `mwccarm` com a licença e instalar em `tools/mwccarm/`.
- [ ] Escolher o caminho A ou B e completar `tools/bin/` e os modelos.
- [ ] Preparar o ambiente. Sugestão: MSYS2, já instalado, que roda os `.exe` sem
      Wine. O `INSTALL.md` relata problemas do `mwldarm` no WSL2.
- [ ] Instalar as dependências: libpng, pugixml, pkg-config e Python.
- [ ] Clonar com `core.autocrlf=false`. Hoje está `true`, o que já quebrou
      patches e `make` no emerald3ds.
- [ ] Extrair a ROM do seu cartucho americano, guardá-la fora do repositório e
      conferir o SHA-1.
- [ ] `make compare_heartgold` e `make compare_soulsilver`.
- [ ] Anotar os passos que funcionaram num guia de compilação.

| ROM | SHA-1 esperado |
|---|---|
| HeartGold (US) | `4fcded0e2713dc03929845de631d0932ea2b5a37` |
| SoulSilver (US) | `f8dc38ea20c17541a43b58c5e6d18c1732c7e582` |

**Pronto quando:** as duas ROMs saem com o SHA-1 esperado.

Depois de compilar, faltaria: aplicar as traduções com as ferramentas da
decompilação, levar as correções para o código dela, testar no modo DS do New 3DS
(TWiLight Menu++) e distribuir só como patch.

## Opcional B — Base sem a camada de PSP

O próprio autor do port considera mais limpo compilar a decompilação direto, sem
o pspoke. Ele não fez isso porque a versão que usou ainda tinha muito assembly.
A nossa já está em C. O `GabeSud0/pokeplatinum-3ds` segue esse caminho com o
Platinum.

- [ ] Avaliar só depois da 1.0, com um protótipo: tela de título e New Bark.
- [ ] Trocar de base apenas se resolver um problema concreto. Traduções e
      correções seriam aproveitadas; os recursos do port, refeitos.

---

## Riscos

| Risco | Efeito | O que fazemos |
|---|---|---|
| O port não compilar ou travar no seu console | Projeto parado no início | Fase 1 antes de tudo; comparar com o build do autor |
| O port mudar rápido demais | Conflitos constantes | Commit fixo e mudanças pequenas |
| O autor parar ou apagar o projeto | Sem melhorias novas, e a compilação perde a fonte | Cópias locais do commit usado |
| Recurso marcado como pronto, mas não testado | Defeitos inesperados | Lista de testes própria |
| Erro no assembly traduzido | Falhas difíceis de achar | Comparar com a nossa decompilação em C |
| Textos em português não caberem | Texto cortado | Checagem de largura e abreviações |
| Volume dos diálogos | Projeto parado no meio | Lançar por blocos |
| Remoção por direitos autorais | Perda do repositório | Nada da ROM nele; cópias locais |

## Decisões

| Data | Decisão |
|---|---|
| 26/12/2026 | Nenhum conteúdo da ROM no repositório, como no emerald3ds |
| 26/12/2026 | A ROM usada será a extraída do cartucho do autor |
| 26/12/2026 | Tradução pelo mesmo procedimento do emerald3ds, com a base do AllGenWiki |
| 26/12/2026 | Base: o port nativo da unowncollectables. A ROM de DS vira opcional |
| 26/12/2026 | Começar por SoulSilver (US) |
| 26/12/2026 | O autor do remix escolhe cada mudança; as do port não entram por padrão |
| 30/12/2026 | O remix é independente e não se junta ao port original |

Ainda sem resposta:

- destino do fork antigo (Fase 2);
- minijogos do Wi-Fi Club (Fase 10);
- a logo final (Fase 11). O uso das imagens atuais foi liberado pelo autor em 30/12/2026.

## Próximos passos

Situação em 30/12/2026: a tradução dos textos está pronta; o que falta é quase todo de teste.

1. **Compilar o ramo `sem-teste`** e fazer as partes 1 a 4 do [TESTES.md](TESTES.md).
2. **Testar no New 3DS** o resto da lista, com MTs, MOs, Cut, lojas e evolução por troca.
3. Acertar as [novidades](NOVIDADES.md) com o resultado, juntar ao `main` e lançar a próxima beta.
4. Levar o cartão personalizado ao menu do jogo.
5. HeartGold, por último.
