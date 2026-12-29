# Roteiro de testes

Para a compilação com o commit `775d6f3` ou mais novo. Marque o que funcionou e anote o que falhou.

## Antes de começar

- [ ] `git pull` no projeto. Não é preciso rodar `limpar`: os ajustes novos entram numa árvore já preparada.
- [ ] Copiar o `soulsilver.sav` do cartão SD para um lugar seguro.
- [ ] Compilar informando a pasta de saída. Ela recebe o jogo e três arquivos: `textos_pt.narc`,
      `zukan_pt.narc` e `imagens_pt.bin`.
- [ ] Copiar os três para `sdmc:/3ds/soulsilver3ds/`, junto do jogo novo. Não misturar com os antigos.
- [ ] Se a compilação parar em `painel:` ou num número `95xx`, guardar a mensagem inteira.

**Como anotar:** tela, o que você fez, o que apareceu e uma foto. Guarde também o `log.txt`.
Procure sempre: texto cortado, letra faltando, acento virando espaço, palavra em inglês.

## 1. Primeiros 10 minutos

- [ ] O jogo abre e o save antigo continua.
- [ ] L + R + Y abre as configurações. Passar pelas abas VISUAL, BATALHA, JOGO, SISTEMA e TESTES.
- [ ] Salvar respondendo **Não** e depois **Sim**: “Quer salvar o jogo?”, “Salvando...”, “O seu progresso
      foi salvo!”. A caixa de Sim e Não não pode cortar o “Não”.
- [ ] Fechar, abrir de novo e continuar do ponto salvo.
- [ ] TESTES › Contador de FPS: “FPS ligado” e “FPS desligado”.

## 2. Ligar as opções dos testes

Vêm desligadas; ligue só para testar.

| Aba | Opção | Para o teste |
|---|---|---|
| SISTEMA | Menu inferior | 3 |
| JOGO | Localizador da Pokédex, Aba de Ovos | 3 |
| BATALHA | Selvagens visíveis, Busca DexNav | 3 |
| BATALHA | Aviso de efetividade, Estimativa de dano, Dados do inimigo | 4 |
| BATALHA | Aviso de shiny, Contador de encontros, Dados da busca (ZR) | 4 e 5 |
| JOGO | Lista de Fitas (X) | 6 |

## 3. Painel da tela de baixo

- [ ] Botões da direita: POKéDEX, POKéMON, BOLSA, GEAR, CARTÃO, SALVAR, OPÇÕES, MAPA, CORRER.
- [ ] Abas: MAPA, FONE, RÁDIO, EQUIPE, BOLSA e OVOS.
- [ ] Lugares e itens com acento, sem espaço no meio da palavra.
- [ ] RÁDIO: sintonizar um programa.
- [ ] MAPA: tocar num lugar, abrir um Pokémon e começar uma busca do DexNav (visto no emulador em 28/12/2026). Sem os Selvagens visíveis, o painel pede para ligar.
- [ ] OVOS: com dois Pokémon na Creche.
- [ ] Save que nunca foi a Kanto: Kanto **não** aparece no mapa. **Este é o mais importante do painel.**

## 4. Batalha

- [ ] Contra um selvagem, apertar Y e passar por todas as páginas: DADOS, CAPTURA, BUSCA e DANO.
- [ ] Contra um treinador, o mesmo, com INIMIGO e EQUIPE. (visto no emulador em 28/12/2026)
- [ ] Menu de golpes: “Eficaz x2”, “Resiste x1/2” e “Sem efeito”.
- [ ] Habilidade, natureza e golpes em português nas páginas, e certos para aquele Pokémon.
- [ ] Batalha em dupla: caixas de PS e aviso de efetividade. (visto no emulador em 28/12/2026)
- [ ] Subir de nível, aprender um golpe e evoluir.

## 5. Busca de shiny (ZR)

- [ ] Fora da batalha, ZR abre BUSCA, TOTAIS, MAIS, NOVOS e SHINY.
- [ ] X marca e desmarca a busca; Y mostra todas as espécies.
- [ ] Datas em dia/mês/ano e milhares com ponto.
- [ ] ZERAR **apaga os contadores** da espécie mostrada: use uma que você não esteja contando.

## 6. Resumo, itens e cidades

- [ ] X no resumo: a lista de fitas abre, muda de página e fecha. Nomes sem invadir a outra coluna.
- [ ] Deixar um Repelente acabar tendo outro igual na Bolsa: “Usar outro Repelente?”. Responder Sim e Não. (visto no emulador em 28/12/2026)
- [ ] Comprar 20 Poké Bolas de uma vez: vêm 2 Bolas Presenteadas.
- [ ] Centro Pokémon: pergunta curta, cura e fim da conversa sem travar.
- [ ] Casa dos selos: nomes dos Selos.
- [ ] Vasos de Frutas: REGAR, PLANTAR, ADUBAR e COLHER.
- [ ] Álbum de fotos: legenda e data.
- [ ] Pokédex: formas do ROTOM.

## 7. Fala Fácil

- [ ] Escolher palavras por grupo e por letra: listas em ordem alfabética portuguesa. (visto no emulador em 28/12/2026)
- [ ] Letras com acento no lugar certo (por exemplo, Á junto de A).
- [ ] Montar uma frase com palavras longas e ver se cabe.
- [ ] Uma frase gravada antes da troca continua com as mesmas palavras.

## 8. Mais adiante na história

- [ ] Safári, Concurso de Captura de Insetos e provas do Pokéathlon.
- [ ] Cenas da Equipe Rocket.
- [ ] Fronteira de Batalha: roleta do Arcade e etiquetas CATEG. do Palco. (visto no emulador em 28/12/2026)
- [ ] Registro de Batalhas: menus e Registro da Fronteira vazio vistos no emulador; falta com vídeos e estatísticas.

## 9. Funções novas (aba REMIX do menu L + R + Y)

- [x] Mudar várias opções e fechar o menu: o jogo não dá mais a travada. (New 3DS, 28/12/2026)
- [x] Entrar e sair de uma batalha: as laterais da tela de cima não piscam mais. (New 3DS, 28/12/2026)
- [x] Mudar opções, fechar o jogo e abrir de novo: elas continuam mudadas. (New 3DS, 28/12/2026)
- [ ] EXP extra e EXP por captura: a mensagem mostra o valor certo e a subida de nível não trava.
- [ ] Compart. Exp. novo, com e sem o item.
- [ ] Limite de nível: para no nível do próximo líder.
- [ ] RELEMBRAR, APELIDO e TROCAR na tela da equipe.
- [ ] Y duas vezes na tela da equipe: cura e gasta os remédios da Bolsa.
- [ ] Usar 5 Doces Raros de uma vez, com golpe novo e evolução no meio.
- [ ] L duas vezes na batalha: joga a última Bola.
- [ ] Painel Y da batalha, página CAMPO, com clima e atributos alterados.
- [ ] Bolsa por tipo e por nome; R + Y e L + Y com itens registrados.
- [ ] Creche com seis na equipe: o Ovo vai para o PC.
- [ ] Vasos de Frutas: tempo que falta.
- [ ] Ligar para um líder depois das 16 insígnias.
- [ ] Pokédex: itens dos selvagens.
- [ ] Estrela nos shiny: equipe, PC e batalha.
- [ ] Captura com seis na equipe: trocar um e depois recusar com B.
- [ ] Nome de quem fala: Professor Elm, Mamãe e um líder.

## 10. Conexão

Sozinho:

- [ ] Menu inicial, AJUSTES DE CONEXÃO: “Servidor do GTS” e “Configurar Wi-Fi” (visto no emulador em 28/12/2026). B volta.
- [ ] Pal Pad, Geonet e o começo do Pokéwalker e do Presente Misterioso.
- [ ] Recepção da Sala União: a conversa foi vista no emulador; falta entrar na sala.

Com outra pessoa:

- [ ] Sala União: cumprimentar, trocar, batalhar e criar um grupo.

## Não precisa provocar

As telas de erro (ROM não encontrada, save inválido, travamento) estão sem acento de propósito. Se uma
aparecer sozinha, fotografe.
