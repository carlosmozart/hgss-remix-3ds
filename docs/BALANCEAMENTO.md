# Balanceamento

Levantamento de 27/12/2026, com o jogo original. O que já mudou está em [Decidido](#decidido). Os níveis saem dos
dados do jogo (`trainers.json` e `gs_enc_data.json`); as reclamações, de fóruns e blogs,
então são opinião de jogadores.

## Decidido

- [x] **Líderes de Ginásio e Elite Four:** níveis e equipes novos
      (decisão de 27/12/2026). Rumo escolhido: **desafio**, acima do nível
      médio do jogador, com golpes competitivos, seis Pokémon na Elite Four e um Lance à
      altura da Cynthia. É uma opção, desligada no início. As equipes aprovadas estão em
      [CHEFES.md](CHEFES.md) e já estão no jogo (`Harder bosses`). Não afeta a legalidade dos Pokémon do jogador.

- [x] **Encontros selvagens otimizados:** uma opção, desligada no início, que antecipa os
      Pokémon de Johto que só aparecem no pós-jogo (decisão de 27/12/2026). Aprovado e
      programado (`Early Johto Pokemon`), e a Pokédex mostra os lugares novos. Lista em [ENCONTROS.md](ENCONTROS.md).

- [x] **Pedras de evolução em Goldenrod:** à venda e liberadas conforme o número de
      insígnias, para não quebrar a progressão (decisão de 27/12/2026). Aprovado e
      programado; vista no emulador. Lista em [ENCONTROS.md](ENCONTROS.md).

- [x] **Treinadores de rota e de ginásio:** feito em 29/12/2026, na mesma opção dos chefes, de Olivine até Kanto. Dos 390
      treinadores comuns dos mapas, 302 têm equipe nova. Os outros 88 ficam como no original: quase todos são de antes de
      Olivine, e alguns são piada, como o Kyler e seus Magikarp. Não afeta a legalidade.
- [x] **Caminho até Red:** feito em 30/12/2026, com o Dojo, o telefone, os [veteranos](VETERANOS.md) e uma opção de
      selvagens fortes, que deixa as capturas ilegais.

Só o nível dos **selvagens** de Johto e Kanto continua como no original.

## Encontros selvagens otimizados

- Serve aos dois públicos: desligada, o jogo é o original; ligada, o jogo troca só alguns encontros das rotas escolhidas.
- Candidatos: Slugma, Houndour, Murkrow, Sneasel e Larvitar. O Misdreavus já aparece antes da Liga, à noite, na Cliff Cave.
- **Legalidade:** o PKHeX compara espécie, lugar e nível com os do jogo original. Um
  Slugma pego antes de Kanto seria acusado, e ninguém consegue evitar isso. O menu avisa.
- **Parte que continua legal:** Houndour, Murkrow, Misdreavus e Larvitar já aparecem no
  Safári, que abre antes da Liga. Liberar essas áreas mais cedo não muda o lugar de
  captura, e o PKHeX não confere os objetos nem os dias de espera (`EncounterSlot4.cs`).
- **Também legal:** Dunsparce, Yanma, Snubbull e Marill mais comuns. A troca repete uma
  posição que a aparição em massa do jogo já usa, com o mesmo nível.
- Não some nenhuma espécie que só exista naquela rota: a tabela nova é conferida contra a
  lista completa da versão.

## O que os dados mostram

| Momento | Selvagens na grama | Chefe |
|---|---|---|
| Depois de Morty | Rotas 38, 39, 42 e 43: 13 a 17 | Chuck 31, Pryce 34, Jasmine 35 |
| Antes de Clair | Rotas 44 e 45: 20 a 27 | Clair 41 |
| Antes da Liga | Rotas 26 e 27: 28 a 32; Victory Road: 32 a 36 | Elite 4 de 40 a 47; Lance 50 |
| Chegada a Kanto | Rotas 1 a 4: 2 a 10; 5 a 11: 12 a 19 | Líderes de 50 a 59 |
| Antes de Red | Mt. Silver: 41 a 44 fora, até 51 na caverna; Cerulean Cave: até 49 | Blue 60; Red 80 a 88. No remix, com as opções ligadas: revanches do Dojo de 72 a 75 (Blue 82), telefone de 66 a 72, veteranos de 70 a 82 e Red de 84 a 90 |

A coluna do chefe traz o nível mais alto de cada um. Contam só os selvagens da grama e
das cavernas, sem pesca, surfe, Safári nem revanches (que chegam a 75).

## Reclamações

| Reclamação | O que dizem | O que conferi |
|---|---|---|
| Curva de níveis | Selvagens e treinadores ficam muito abaixo dos líderes, e sobra treino repetitivo | Os selvagens confirmam (tabela acima). Os treinadores comuns foram refeitos em 29/12/2026 |
| Kanto fraca | Treinadores e selvagens fracos demais para quem venceu a Liga | Selvagens confirmam |
| Salto até Red | De 60 para 88 sem bom lugar para treinar | Confirmado |
| Pokémon de Johto tarde demais | Alguns só aparecem no pós-jogo | Slugma só nas Rotas 16 a 18; Sneasel só no Mt. Silver e na Rota 28. Houndour, Murkrow, Misdreavus e Larvitar também aparecem no Safári |
| Pedras de evolução | Difíceis de conseguir cedo | O Pokéathlon as troca por 2.500 a 3.000 pontos; falta conferir as outras fontes |
| Safári | Confuso e demorado para liberar os Pokémon | A conferir |

**Do outro lado:** há quem ache os jogos fáceis, e quem defenda que Red tem de ser um
salto. Por isso a sugestão é não mexer no jogo normal sem uma opção.

## Ideias para decidir

1. **Curva de Johto:** treinadores feitos. Subir os selvagens entre Morty e a Liga continua sem decisão, e deixaria as
   capturas ilegais.
2. **Kanto:** treinadores feitos. O mesmo vale para os selvagens.
3. **Caminho até Red:** feito, acima.
4. **Pokémon de Johto antes da Liga:** virou a opção de encontros otimizados, acima.
5. **Pedras:** virou a venda em Goldenrod, acima.

**Legalidade:** o PKHeX compara lugar e nível de captura com os do jogo original.
Capturar numa rota ou nível que não existia deixa o Pokémon ilegal. Isso atinge 1 a 4,
na parte dos selvagens; mudar os níveis dos treinadores ou vender pedras não causa isso.

## Fontes

- [Bulbagarden: a big flaw of HGSS](https://bulbagarden.net/threads/a-big-flaw-of-heartgold-soulsilver-compared-to-other-gen-3-onward-pokemon-games.310176/post-7954398) (só o resumo da busca)
- [The Level Curve in Heart Gold is Bad](https://publish.obsidian.md/myaiba/Z0+Zettels/The+Level+Curve+in+Heart+Gold+is+Bad)
- [Sportskeeda: remakes](https://www.sportskeeda.com/pokemon/all-pokemon-game-remakes-ranked) (só o resumo da busca)
- [TV Tropes: review](https://tvtropes.org/pmwiki/review_comments.php?id=21111) (só o resumo da busca)
- [HeartGold Rebalanced](https://www.pokecommunity.com/threads/pokemon-heartgold-rebalanced.544613/post-11017211) (só o resumo da busca)
