# Equipes dos líderes e da Elite Four

**Aprovadas pelo autor em 27/12/2026**, com as mudanças que ele pediu. No jogo, é a opção
`Harder bosses` da aba BATTLE (`boss_teams`), feita pelo ajuste
[`9570_remix_chefes.py`](../port/ajustes/9570_remix_chefes.py). Os dados estão em
[`chefes_remix.json`](../port/ajustes/chefes_remix.json), e esta página é gerada por
[`chefes_doc.py`](../port/ajustes/chefes_doc.py).

## Regras

- É uma **opção, desligada no início**: quem quer o jogo original não percebe nada.
- O Pokémon mais forte fica acima do nível estimado do jogador. Os golpes e itens são
  competitivos, dentro do que cada espécie aprende até aquele nível
  ([`confere_chefes.py`](../port/ajustes/confere_chefes.py)). As exceções são o Pidgeotto e o Noctowl do
  Falkner, abaixo do nível de evolução; no original, o Pidgeotto já era assim.
- Elite Four, Lance e os oito líderes de Kanto têm seis Pokémon. Só espécies de Kanto e Johto e as evoluções delas.
- **Evolução** (regras do autor, 29/12/2026): quem chega ao nível de evoluir, evolui; do nível 36 em diante, também por
  pedra, troca ou felicidade. A exceção é o Pikachu do Red.
- **Treino completo em todos** (pedido do autor em 28/12/2026): IVs 31, 508 a 510 EVs e a Nature certa para os golpes,
  do Falkner ao Red. Quem escolhe é [`treino_chefes.py`](../port/ajustes/treino_chefes.py), com as exceções escritas nele;
  o resultado está em [`treino_remix.json`](../port/ajustes/treino_remix.json). A única exceção nos IVs é o Pelipper da
  revanche do Falkner, com 30 em Ataque Especial, para o Poder Oculto ser Elétrico.
- Poções como no original. O Chuck recebe a mesma IA dos outros.
- Lance fica de 12 a 17 níveis acima da equipe: vai pedir preparo, tipos certos e itens.
- **Revanches:** as dos líderes ficariam mais fracas que estas, então sobem de 10 a 16 níveis com a
  opção ligada: chegam a 72 a 75, e o Blue, a 82. As últimas revanches por telefone vão a 66 a 72
  ([TELEFONE.md](TELEFONE.md)). A segunda rodada da Elite Four e do Lance tem equipes novas.
- **Rival e Red** entram na mesma opção (28/12/2026). A primeira luta com Silver, no nível 5, e a parceria com ele na Toca
  dos Dragões ficam como no original. Os dados estão em [`rival_remix.json`](../port/ajustes/rival_remix.json).
- **Equipe Rocket e Giovanni** também (29/12/2026). A Ariana de Mahogany tem só três Pokémon porque a luta é em dupla, ao lado
  do Lance.
- **Ginásios e rotas** (29/12/2026): 287 treinadores, de Olivine ao último ginásio de Kanto, sem item nem treino. Os dados estão em
  [`treinadores_remix.json`](../port/ajustes/treinadores_remix.json), gerado por [`rotas_remix.py`](../port/ajustes/rotas_remix.py).
  Regras do autor: quem chega ao nível de evoluir, evolui; do nível 36 em diante, também por pedra, troca ou felicidade.
- **Legalidade:** nenhum efeito; não dá para capturar Pokémon de treinadores.

## Como o nível do jogador foi estimado

[`nivel_jogador.py`](../port/ajustes/nivel_jogador.py) soma a experiência de todos os treinadores do
caminho, com a fórmula do jogo, e acrescenta 25% de batalhas selvagens (uma suposição). A
faixa vai de uma equipe de seis, treinada por igual, a uma de quatro. Quem usa só um ou dois
Pokémon fica bem acima; quem pula treinadores, abaixo. Em Kanto a ordem é livre, e a conta
usa a da lista.


## Johto: Ginásios

### Falkner: aprovada em 27/12/2026

Noctowl no 15 é o mais forte da equipe; Hipnose dele e do Hoothoot atrasa quem chega com Quilava.

**Jogador:** nível 9 a 10.

**Original:** Pidgey 9, Pidgeotto 13.

| Equipe | Nível | Item | Golpes | Nature | EVs |
|---|---|---|---|---|---|
| Hoothoot | 12 | — | Bicada, Hipnose, Previsão, Investida | Firme | 252 PS / 252 Atq / 4 DfE |
| Spearow | 12 | — | Bicada, Atq. Furioso, Encarar, Rosnadura | Firme | 4 PS / 252 Atq / 252 Vel |
| Noctowl | 15 | — | Bicada, Hipnose, Investida, Refletir | Firme | 4 PS / 252 Atq / 252 Vel |
| Pidgeotto | 14 | Fruta Oran | Lufada, Ataq. Rápido, Ataque Areia, Poleiro | Ingênua | 4 Atq / 252 Vel / 252 AtE |

### Bugsy: aprovada em 27/12/2026

Pó do Sono e Butterfree e Beedrill evoluídos preparam a entrada de Pinsir e Scyther, os dois no 19.

**Jogador:** nível 14 a 16.

**Original:** Scyther 17, Kakuna 15, Metapod 15.

| Equipe | Nível | Item | Golpes | Nature | EVs |
|---|---|---|---|---|---|
| Butterfree | 17 | — | Confusão, Pó do Sono, Pó Venenoso, Lufada | Modesta | 4 PS / 252 Vel / 252 AtE |
| Beedrill | 17 | — | Golpe Enven., Atq. Furioso, Foc. Energia, Giro em U | Firme | 4 PS / 252 Atq / 252 Vel |
| Pinsir | 19 | — | Agarramento, Arr. Sísmico, Quebra-telha, Foc. Energia | Firme | 4 PS / 252 Atq / 252 Vel |
| Scyther | 19 | Fruta Sitrus | Giro em U, Ás dos Ares, Ataq. Rápido, Foc. Energia | Alegre | 4 PS / 252 Atq / 252 Vel |

### Whitney: aprovada em 27/12/2026

Sono, paralisia e golpes de Terra e Noturno antes da Miltank.

**Jogador:** nível 18 a 20.

**Original:** Clefairy 17, Miltank 19.

| Equipe | Nível | Item | Golpes | Nature | EVs |
|---|---|---|---|---|---|
| Clefairy | 21 | — | Bis, Metrônomo, Tapa Duplo, Onda Trovão | Cuidadosa | 252 PS / 4 Def / 252 DfE |
| Furret | 21 | — | Cabeçada, Cavar, Ataq. Rápido, Soco Engan. | Firme | 4 PS / 252 Atq / 252 Vel |
| Jigglypuff | 21 | — | Canção, Cabeçada, Rolagem, Pulso d’Água | Valente | 252 PS / 252 Atq / 4 AtE |
| Miltank | 23 | Fruta Lum | Pisotear, Rolagem, Atração, Leite Cura | Rebelde | 252 PS / 252 Def / 4 DfE |

### Morty: aprovada em 27/12/2026

Quatro fantasmas que dormem, queimam e batem; Gengar cobre Noturno só com Relâmpago.

**Jogador:** nível 22 a 25.

**Original:** Gastly 21, Haunter 21, Gengar 25, Haunter 23.

| Equipe | Nível | Item | Golpes | Nature | EVs |
|---|---|---|---|---|---|
| Haunter | 26 | — | Hipnose, Devor. Sonho, Bola Sombria, Soco Engan. | Agitada | 4 PS / 252 Vel / 252 AtE |
| Misdreavus | 26 | — | Bola Sombria, Feixe Psíq., Fogo Fátuo, Raio Confus. | Modesta | 4 PS / 252 Vel / 252 AtE |
| Haunter | 26 | — | Fogo Fátuo, Maldição, Sombra Not., Olhar Malvado | Tímida | 252 PS / 252 Vel / 4 DfE |
| Gengar | 28 | Fruta Sitrus | Bola Sombria, Relâmpago, Hipnose, Soco Engan. | Agitada | 4 PS / 252 Vel / 252 AtE |

### Chuck: aprovada em 27/12/2026

Cinco Pokémon. O Hitmonchan é a surpresa: soco de gelo e de trovão contra Voadores.

**Jogador:** nível 27 a 31.

**Original:** Primeape 29, Poliwrath 31.

| Equipe | Nível | Item | Golpes | Nature | EVs |
|---|---|---|---|---|---|
| Primeape | 32 | — | Quebra-telha, Desl. Pedras, Giro em U, Revide | Alegre | 4 PS / 252 Atq / 252 Vel |
| Hitmontop | 32 | — | Quebra-telha, Desl. Pedras, Soco Mach, Fingimento | Firme | 4 PS / 252 Atq / 252 Vel |
| Hitmonchan | 33 | — | Soco Mach, Soco de Gelo, Soco Trovão, Soco de Fogo | Firme | 4 PS / 252 Atq / 252 Vel |
| Machoke | 32 | — | Quebra-telha, Desl. Pedras, Soco Projétil, Força Bruta | Firme | 252 PS / 252 Atq / 4 DfE |
| Poliwrath | 35 | Fruta Sitrus | Cachoeira, Quebra-telha, Hipnose, Força Bruta | Firme | 4 PS / 252 Atq / 252 Vel |

### Jasmine: aprovada em 27/12/2026

Armadilhas de entrada, Explosão e um Steelix com Terremoto contra Fogo.

**Jogador:** nível 28 a 31.

**Original:** Magnemite 30, Magnemite 30, Steelix 35.

| Equipe | Nível | Item | Golpes | Nature | EVs |
|---|---|---|---|---|---|
| Magneton | 34 | — | Relâmpago, Canhão Flash, Onda Trovão, Supersônico | Modesta | 4 PS / 252 Vel / 252 AtE |
| Skarmory | 34 | — | Bico Broca, Asa de Aço, Tachinhas, Poleiro | Rebelde | 252 PS / 252 Def / 4 DfE |
| Forretress | 34 | — | Girobola, Picada, Esp. Tóxicos, Explosão | Valente | 252 PS / 252 Atq / 4 DfE |
| Steelix | 36 | Fruta Sitrus | Cauda Ferro, Terremoto, Desl. Pedras, Pedra Oculta | Firme | 252 PS / 252 Atq / 4 DfE |

### Pryce: aprovada em 27/12/2026

Jynx faz dormir com Beijo Adorável; Cloyster e Sneasel atacam; Piloswine responde a Fogo, Pedra e Aço.

**Jogador:** nível 31 a 35.

**Original:** Seel 30, Dewgong 32, Piloswine 34.

| Equipe | Nível | Item | Golpes | Nature | EVs |
|---|---|---|---|---|---|
| Sneasel | 37 | — | Soco de Gelo, Atq. Dissim., Caco de Gelo, Dança Espada | Alegre | 4 PS / 252 Atq / 252 Vel |
| Jynx | 37 | — | Beijo Amoroso, Soco de Gelo, Psíquico, Fingimento | Agitada | 4 Atq / 252 Vel / 252 AtE |
| Dewgong | 37 | — | Surfar, Raio Congel., Bis, Descansar | Calma | 252 PS / 4 Def / 252 DfE |
| Cloyster | 37 | — | Surfar, Raio Congel., Tachinhas, Explosão | Rabugenta | 4 Atq / 252 Vel / 252 AtE |
| Piloswine | 39 | Fruta Sitrus | Terremoto, Presa de Gelo, Caco de Gelo, Desl. Pedras | Firme | 252 PS / 252 Atq / 4 DfE |

### Clair: aprovada em 27/12/2026

Chuva para acelerar a Kingdra, e Raio Congelante contra outros dragões.

**Jogador:** nível 36 a 40.

**Original:** Gyarados 38, Dragonair 38, Dragonair 38, Kingdra 41.

| Equipe | Nível | Item | Golpes | Nature | EVs |
|---|---|---|---|---|---|
| Gyarados | 42 | — | Cachoeira, Presa de Gelo, Gume Pedra, Onda Trovão | Firme | 4 PS / 252 Atq / 252 Vel |
| Dragonair | 42 | — | Pulso Dragão, Relâmpago, Raio Congel., Onda Trovão | Modesta | 4 PS / 252 Vel / 252 AtE |
| Aerodactyl | 43 | — | Desl. Pedras, Terremoto, Ás dos Ares, Mastigada | Alegre | 4 PS / 252 Atq / 252 Vel |
| Charizard | 43 | — | Lança-chamas, Golpe de Ar, Pulso Dragão, Poleiro | Tímida | 4 PS / 252 Vel / 252 AtE |
| Kingdra | 46 | Fruta Lum | Dança Chuva, Surfar, Pulso Dragão, Raio Congel. | Modesta | 4 PS / 252 Vel / 252 AtE |

## Liga Pokémon

### Will: aprovada em 27/12/2026

Seis Psíquicos com respostas para Noturno, Fantasma e Inseto.

**Jogador:** nível 39 a 44.

**Original:** Xatu 40, Jynx 41, Exeggutor 41, Slowbro 41, Xatu 42.

| Equipe | Nível | Item | Golpes | Nature | EVs |
|---|---|---|---|---|---|
| Espeon | 45 | — | Psíquico, Bola Sombria, Nó de Grama, Mente Calma | Tímida | 4 PS / 252 Vel / 252 AtE |
| Jynx | 45 | — | Beijo Amoroso, Raio Congel., Psíquico, Bola Energia | Tímida | 4 PS / 252 Vel / 252 AtE |
| Exeggutor | 46 | — | Pó do Sono, Psíquico, Gigadreno, Explosão | Quieta | 252 PS / 4 Atq / 252 AtE |
| Slowbro | 46 | Sobras | Surfar, Psíquico, Lança-chamas, Relaxar | Modesta | 252 PS / 252 AtE / 4 DfE |
| Alakazam | 47 | — | Psíquico, Expl. Focal., Bola Energia, Recuperação | Tímida | 4 PS / 252 Vel / 252 AtE |
| Xatu | 48 | Fruta Sitrus | Psíquico, Onda Calor, Giro em U, Poleiro | Agitada | 4 PS / 252 Vel / 252 AtE |

### Koga: aprovada em 27/12/2026

Espinhos Tóxicos, Pedra Oculta e Explosão desgastam a equipe toda.

**Jogador:** nível 40 a 45.

**Original:** Ariados 40, Venomoth 41, Forretress 43, Muk 42, Crobat 44.

| Equipe | Nível | Item | Golpes | Nature | EVs |
|---|---|---|---|---|---|
| Ariados | 46 | — | Golpe Enven., Soco Engan., Esp. Tóxicos, Picada | Firme | 252 PS / 252 Atq / 4 DfE |
| Venomoth | 46 | — | Pó do Sono, Psíquico, Bomba Lodo, Feixe Sinal. | Modesta | 4 PS / 252 Vel / 252 AtE |
| Forretress | 47 | — | Girobola, Terremoto, Pedra Oculta, Explosão | Valente | 252 PS / 252 Atq / 4 DfE |
| Tentacruel | 47 | — | Surfar, Raio Congel., Bomba Lodo, Raio Confus. | Tímida | 4 PS / 252 Vel / 252 AtE |
| Muk | 47 | Lodo Preto | Golpe Enven., Furt. Sombra, Soco de Gelo, Maldição | Firme | 252 PS / 252 Atq / 4 DfE |
| Crobat | 49 | Fruta Sitrus | Corte-veneno, Páss. Bravo, Giro em U, Raio Confus. | Alegre | 4 PS / 252 Atq / 252 Vel |

### Bruno: aprovada em 27/12/2026

Machamp com No Guard: Soco Dinâmico não erra e confunde.

**Jogador:** nível 40 a 45.

**Original:** Hitmontop 42, Hitmonlee 42, Hitmonchan 42, Onix 43, Machamp 46.

| Equipe | Nível | Item | Golpes | Nature | EVs |
|---|---|---|---|---|---|
| Hitmontop | 47 | — | Quebra-telha, Gume Pedra, Fingimento, Soco Engan. | Firme | 4 PS / 252 Atq / 252 Vel |
| Hitmonlee | 47 | — | Chute Alto, Chute Labar., Gume Pedra, Soco Mach | Firme | 4 PS / 252 Atq / 252 Vel |
| Hitmonchan | 47 | — | Soco Dreno, Soco de Gelo, Soco Trovão, Soco Mach | Firme | 4 PS / 252 Atq / 252 Vel |
| Poliwrath | 48 | — | Cachoeira, Quebra-telha, Hipnose, Soco de Gelo | Firme | 4 PS / 252 Atq / 252 Vel |
| Steelix | 48 | Sobras | Terremoto, Girobola, Gume Pedra, Explosão | Valente | 252 PS / 252 Atq / 4 DfE |
| Machamp | 50 | Fruta Sitrus | Soco Dinâmico, Gume Pedra, Soco Projétil, Soco de Gelo | Firme | 252 PS / 252 Atq / 4 DfE |

### Karen: aprovada em 27/12/2026

Umbreon resiste e envenena; Houndoom com Trama Maldosa fecha.

**Jogador:** nível 40 a 46.

**Original:** Umbreon 42, Vileplume 42, Gengar 45, Murkrow 44, Houndoom 47.

| Equipe | Nível | Item | Golpes | Nature | EVs |
|---|---|---|---|---|---|
| Umbreon | 48 | Sobras | Revide, Raio Confus., Tóxico, Desejo | Cuidadosa | 252 PS / 4 Def / 252 DfE |
| Vileplume | 48 | — | Pó do Sono, Bomba Lodo, Gigadreno, Luar | Modesta | 252 PS / 252 AtE / 4 DfE |
| Honchkrow | 49 | — | Bico Broca, Soco Engan., Onda Calor, Onda Trovão | Carente | 252 Atq / 252 Vel / 4 AtE |
| Sneasel | 49 | — | Atq. Dissim., Soco de Gelo, Caco de Gelo, Dança Espada | Alegre | 4 PS / 252 Atq / 252 Vel |
| Gengar | 50 | — | Bola Sombria, Bomba Lodo, Expl. Focal., Laço Destino | Tímida | 4 PS / 252 Vel / 252 AtE |
| Houndoom | 52 | Orbe da Vida | Trama Mald., Pulso Sombrio, Lança-chamas, Bomba Lodo | Tímida | 4 PS / 252 Vel / 252 AtE |

### Lance: aprovada em 27/12/2026

Um campeão de verdade: seis espécies, cada uma com quatro golpes que cobrem as fraquezas das outras. Aerodactyl arma Pedra Oculta, a areia do Tyranitar desgasta, e as frutas de Dragonite, Gyarados, Charizard e Tyranitar seguram o primeiro golpe supereficaz.

**Jogador:** nível 41 a 46.

**Original:** Gyarados 46, Dragonite 49, Dragonite 49, Aerodactyl 48, Charizard 48, Dragonite 50.

| Equipe | Nível | Item | Golpes | Nature | EVs |
|---|---|---|---|---|---|
| Aerodactyl | 54 | Cinta de Foco | Pedra Oculta, Gume Pedra, Terremoto, Presa de Gelo | Alegre | 4 PS / 252 Atq / 252 Vel |
| Gyarados | 54 | Fruta Wacan | Dança Dragão, Cachoeira, Presa de Gelo, Terremoto | Firme | 4 PS / 252 Atq / 252 Vel |
| Kingdra | 55 | Sobras | Jato d’Água, Pulso Dragão, Raio Congel., Canhão Flash | Modesta | 4 PS / 252 Vel / 252 AtE |
| Charizard | 55 | Fruta Charti | Raj. de Fogo, Golpe de Ar, Pulso Dragão, Expl. Focal. | Tímida | 4 PS / 252 Vel / 252 AtE |
| Tyranitar | 56 | Fruta Chople | Gume Pedra, Mastigada, Terremoto, Soco de Fogo | Firme | 252 PS / 252 Atq / 4 DfE |
| Dragonite | 58 | Fruta Yache | Dança Dragão, Ultraje, Terremoto, Soco de Fogo | Firme | 4 PS / 252 Atq / 252 Vel |

## Kanto: Ginásios

### Lt. Surge: aprovada em 27/12/2026

Ampharos é o sexto, resistente e com Paralisia. Raichu é o mais forte, com Trama Maldosa.

**Jogador:** nível 45 a 51.

**Original:** Raichu 51, Electrode 47, Magneton 47, Electrode 47, Electabuzz 53.

| Equipe | Nível | Item | Golpes | Nature | EVs |
|---|---|---|---|---|---|
| Electrode | 53 | — | Relâmpago, Tela de Luz, Onda Trovão, Explosão | Agitada | 4 Atq / 252 Vel / 252 AtE |
| Magneton | 54 | — | Relâmpago, Canhão Flash, Onda Trovão, Substituição | Modesta | 4 PS / 252 Vel / 252 AtE |
| Jolteon | 54 | — | Relâmpago, Bola Sombria, Feixe Sinal., Chute Duplo | Agitada | 4 PS / 252 Vel / 252 AtE |
| Electivire | 55 | — | Soco Trovão, Soco de Gelo, Golpe Cruz., Terremoto | Alegre | 4 PS / 252 Atq / 252 Vel |
| Ampharos | 56 | Sobras | Relâmpago, Gema Poder., Feixe Sinal., Onda Trovão | Modesta | 252 PS / 252 AtE / 4 DfE |
| Raichu | 57 | Orbe da Vida | Relâmpago, Nó de Grama, Expl. Focal., Trama Mald. | Tímida | 4 PS / 252 Vel / 252 AtE |

### Sabrina: aprovada em 27/12/2026

Slowbro e Slowking seguram os golpes; Alakazam só ataca, com quatro tipos de golpe.

**Jogador:** nível 46 a 52.

**Original:** Espeon 53, Mr. Mime 53, Alakazam 55.

| Equipe | Nível | Item | Golpes | Nature | EVs |
|---|---|---|---|---|---|
| Mr. Mime | 55 | — | Psíquico, Relâmpago, Refletir, Tela de Luz | Modesta | 4 PS / 252 Vel / 252 AtE |
| Espeon | 55 | — | Psíquico, Bola Sombria, Nó de Grama, Mente Calma | Tímida | 4 PS / 252 Vel / 252 AtE |
| Slowbro | 56 | Fruta Sitrus | Surfar, Psíquico, Raio Congel., Onda Trovão | Modesta | 252 PS / 252 AtE / 4 DfE |
| Slowking | 56 | Sobras | Surfar, Psíquico, Lança-chamas, Relaxar | Modesta | 252 PS / 252 AtE / 4 DfE |
| Jynx | 56 | — | Beijo Amoroso, Raio Congel., Psíquico, Expl. Focal. | Tímida | 4 PS / 252 Vel / 252 AtE |
| Alakazam | 58 | Orbe da Vida | Psíquico, Expl. Focal., Bola Energia, Bola Sombria | Tímida | 4 PS / 252 Vel / 252 AtE |

### Misty: aprovada em 27/12/2026

Gyarados com Dança do Dragão: não teme Planta e a fruta segura um golpe Elétrico. Starmie fecha com cobertura completa.

**Jogador:** nível 48 a 54.

**Original:** Golduck 49, Quagsire 49, Lapras 52, Starmie 54.

| Equipe | Nível | Item | Golpes | Nature | EVs |
|---|---|---|---|---|---|
| Politoed | 56 | — | Dança Chuva, Surfar, Raio Congel., Hipnose | Modesta | 4 PS / 252 Vel / 252 AtE |
| Quagsire | 56 | Sobras | Cachoeira, Terremoto, Soco de Gelo, Recuperação | Firme | 252 PS / 252 Atq / 4 DfE |
| Golduck | 57 | — | Surfar, Raio Congel., Golpe Cruz., Psíquico | Tranquila | 4 PS / 252 Vel / 252 AtE |
| Lapras | 57 | — | Surfar, Raio Congel., Relâmpago, Canção | Modesta | 252 PS / 252 AtE / 4 DfE |
| Gyarados | 58 | Fruta Wacan | Dança Dragão, Cachoeira, Presa de Gelo, Terremoto | Firme | 4 PS / 252 Atq / 252 Vel |
| Starmie | 60 | Orbe da Vida | Surfar, Psíquico, Relâmpago, Raio Congel. | Tímida | 4 PS / 252 Vel / 252 AtE |

### Erika: aprovada em 27/12/2026

Quatro fontes de sono; Venusaur e Victreebel atacam.

**Jogador:** nível 49 a 55.

**Original:** Jumpluff 51, Tangela 52, Victreebel 56, Bellossom 56.

| Equipe | Nível | Item | Golpes | Nature | EVs |
|---|---|---|---|---|---|
| Jumpluff | 57 | — | Pó do Sono, Sanguessuga, Giro em U, Gigadreno | Calma | 252 PS / 4 Def / 252 DfE |
| Tangela | 58 | — | Pó do Sono, Chic. Poder., Derrubar, Poder Antigo | Valente | 252 PS / 252 Atq / 4 AtE |
| Vileplume | 58 | Lodo Preto | Bomba Lodo, Gigadreno, Pó Atordoan., Luar | Modesta | 252 PS / 252 AtE / 4 DfE |
| Victreebel | 59 | — | Dança Espada, Lâmina Folha, Soco Engan., Bomba Lodo | Sapeca | 252 Atq / 252 Vel / 4 AtE |
| Venusaur | 60 | Orbe da Vida | Bomba Lodo, Gigadreno, Terremoto, Pó do Sono | Tranquila | 4 Atq / 252 Vel / 252 AtE |
| Bellossom | 61 | Fruta Sitrus | Dia de Sol, Raio Solar, Pó do Sono, Luar | Calma | 252 PS / 4 Def / 252 DfE |

### Janine: aprovada em 27/12/2026

Seis Pokémon. Muk aguenta e cresce com Maldição. Deixa de ser a mais fraca de Kanto.

**Jogador:** nível 52 a 59.

**Original:** Crobat 47, Weezing 44, Ariados 47, Ariados 47, Venomoth 50.

| Equipe | Nível | Item | Golpes | Nature | EVs |
|---|---|---|---|---|---|
| Ariados | 60 | — | Golpe Enven., Soco Engan., Picada, Esp. Tóxicos | Firme | 252 PS / 252 Atq / 4 DfE |
| Weezing | 60 | Lodo Preto | Bomba Lodo, Lança-chamas, Fogo Fátuo, Explosão | Quieta | 252 PS / 4 Atq / 252 AtE |
| Tentacruel | 61 | — | Surfar, Raio Congel., Bomba Lodo, Gigadreno | Tímida | 4 PS / 252 Vel / 252 AtE |
| Muk | 62 | Sobras | Golpe Enven., Furt. Sombra, Soco de Gelo, Maldição | Firme | 252 PS / 252 Atq / 4 DfE |
| Crobat | 62 | — | Corte-veneno, Páss. Bravo, Giro em U, Raio Confus. | Alegre | 4 PS / 252 Atq / 252 Vel |
| Venomoth | 64 | Orbe da Vida | Pó do Sono, Zumb. Inseto, Psíquico, Bomba Lodo | Modesta | 4 PS / 252 Vel / 252 AtE |

### Brock: aprovada em 27/12/2026

Tyranitar traz a areia, que aumenta a Defesa Especial de todos os tipo Pedra. Onix vira Steelix.

**Jogador:** nível 54 a 62.

**Original:** Graveler 51, Rhyhorn 51, Omastar 53, Onix 54, Kabutops 52.

| Equipe | Nível | Item | Golpes | Nature | EVs |
|---|---|---|---|---|---|
| Golem | 61 | — | Pedra Oculta, Terremoto, Gume Pedra, Explosão | Firme | 252 PS / 252 Atq / 4 DfE |
| Omastar | 62 | — | Surfar, Raio Congel., Poder Antigo, Tachinhas | Modesta | 252 PS / 252 AtE / 4 DfE |
| Rhyperior | 62 | — | Terremoto, Gume Pedra, Megachifre, Soco de Fogo | Firme | 252 PS / 252 Atq / 4 DfE |
| Kabutops | 63 | — | Dança Espada, Gume Pedra, Cachoeira, Aqua Jato | Firme | 4 PS / 252 Atq / 252 Vel |
| Tyranitar | 64 | Fruta Chople | Gume Pedra, Mastigada, Terremoto, Soco de Gelo | Firme | 252 PS / 252 Atq / 4 DfE |
| Steelix | 65 | Sobras | Terremoto, Girobola, Gume Pedra, Maldição | Valente | 252 PS / 252 Atq / 4 DfE |

### Blaine: aprovada em 27/12/2026

Charizard é o sexto: não teme Terra, e a fruta segura um golpe de Pedra.

**Jogador:** nível 56 a 64.

**Original:** Magcargo 54, Magmar 54, Rapidash 59.

| Equipe | Nível | Item | Golpes | Nature | EVs |
|---|---|---|---|---|---|
| Ninetales | 64 | — | Trama Mald., Lança-chamas, Bola Energia, Hipnose | Tímida | 4 PS / 252 Vel / 252 AtE |
| Magcargo | 64 | Sobras | Lança-chamas, Poder Terra, Gume Pedra, Fogo Fátuo | Quieta | 252 PS / 4 Atq / 252 AtE |
| Flareon | 64 | — | Lança-chamas, Superpoder, Bola Sombria, Ataq. Rápido | Tranquila | 4 Atq / 252 Vel / 252 AtE |
| Magmortar | 65 | — | Lança-chamas, Relâmpago, Expl. Focal., Raio Confus. | Modesta | 4 PS / 252 Vel / 252 AtE |
| Charizard | 66 | Fruta Charti | Lança-chamas, Golpe de Ar, Pulso Dragão, Expl. Focal. | Tímida | 4 PS / 252 Vel / 252 AtE |
| Rapidash | 68 | Orbe da Vida | Blitz Labar., Megachifre, Ricochete, Fogo Fátuo | Alegre | 4 PS / 252 Atq / 252 Vel |

### Blue: aprovada em 27/12/2026

Seis Pokémon de tipos variados, todos no ataque. É o mais forte de Kanto, antes de Red.

**Jogador:** nível 58 a 65.

**Original:** Exeggutor 55, Arcanine 58, Rhydon 58, Gyarados 52, Machamp 56, Pidgeot 60.

| Equipe | Nível | Item | Golpes | Nature | EVs |
|---|---|---|---|---|---|
| Exeggutor | 66 | — | Pó do Sono, Temp. Folhas, Psíquico, Explosão | Quieta | 252 PS / 4 Atq / 252 AtE |
| Arcanine | 67 | — | Blitz Labar., Veloc. Extr., Mastigada, Presa Trov. | Alegre | 4 PS / 252 Atq / 252 Vel |
| Rhyperior | 67 | — | Terremoto, Gume Pedra, Megachifre, Avalanche | Firme | 252 PS / 252 Atq / 4 DfE |
| Gyarados | 67 | Sobras | Dança Dragão, Cachoeira, Presa de Gelo, Terremoto | Firme | 4 PS / 252 Atq / 252 Vel |
| Machamp | 68 | Fruta Lum | Soco Dinâmico, Gume Pedra, Soco Projétil, Soco de Gelo | Firme | 252 PS / 252 Atq / 4 DfE |
| Pidgeot | 70 | Orbe da Vida | Retorno, Poleiro, Onda Calor, Giro em U | Sapeca | 252 Atq / 252 Vel / 4 AtE |

## Rival e Red

O último Pokémon do Silver depende do seu inicial; as três opções estão no fim de cada tabela.

### Azalea: aprovada em 28/12/2026

Depois do Bugsy e antes da floresta. Mesmos três Pokémon, com golpes melhores e um item no inicial.

**Jogador:** nível 15 a 17.

**Original:** Gastly 14, Zubat 16, Bayleef 18.

| Equipe | Nível | Item | Golpes | Nature | EVs |
|---|---|---|---|---|---|
| Gastly | 18 | — | Hipnose, Sombra Not., Lambida, Olhar Malvado | Tímida | 252 PS / 252 Vel / 4 DfE |
| Zubat | 18 | — | Ataq. de Asa, Mordida, Supersônico, Suga-vidas | Firme | 252 PS / 252 Atq / 4 DfE |
| Bayleef (um dos três) | 20 | Fruta Oran | Folha Navalha, Pó Venenoso, Síntese, Refletir | Rebelde | 252 PS / 252 Def / 4 DfE |
| Quilava (um dos três) | 20 | Fruta Oran | Roda de Fogo, Ataq. Rápido, Cort. Fumaça, Encarar | Firme | 4 PS / 252 Atq / 252 Vel |
| Croconaw (um dos três) | 20 | Fruta Oran | Rev. d’Água, Mordida, Ira, Face Assust. | Valente | 252 PS / 252 Atq / 4 AtE |

### Ecruteak: aprovada em 28/12/2026

Logo antes do Morty. Gastly e Zubat já evoluíram, como o nível deles permite.

**Jogador:** nível 21 a 24.

**Original:** Gastly 20, Magnemite 18, Zubat 20, Bayleef 22.

| Equipe | Nível | Item | Golpes | Nature | EVs |
|---|---|---|---|---|---|
| Haunter | 25 | — | Soco Sombrio, Hipnose, Sombra Not., Raio Confus. | Alegre | 252 PS / 4 Atq / 252 Vel |
| Magnemite | 25 | — | Faísca, Onda Trovão, Expl. Sônica, Supersônico | Rebelde | 252 PS / 252 Def / 4 DfE |
| Golbat | 25 | — | Ataq. de Asa, Mordida, Raio Confus., Suga-vidas | Firme | 4 PS / 252 Atq / 252 Vel |
| Bayleef (um dos três) | 27 | Fruta Sitrus | Folha Mágica, Pó Venenoso, Síntese, Refletir | Audaciosa | 252 PS / 252 Def / 4 DfE |
| Quilava (um dos três) | 27 | Fruta Sitrus | Roda de Fogo, Ataq. Rápido, Cort. Fumaça, Espiral Def. | Firme | 4 PS / 252 Atq / 252 Vel |
| Croconaw (um dos três) | 27 | Fruta Sitrus | Pulso d’Água, Mordida, Presa de Gelo, Face Assust. | Valente | 252 PS / 252 Atq / 4 AtE |

### Goldenrod: aprovada em 28/12/2026

Durante a invasão da Equipe Rocket. O Golbat já virou Crobat. No original o Quilava ainda não tinha evoluído nesta luta; aqui os três iniciais estão na forma final.

**Jogador:** nível 33 a 37.

**Original:** Golbat 32, Magnemite 30, Haunter 32, Sneasel 34, Meganium 34.

| Equipe | Nível | Item | Golpes | Nature | EVs |
|---|---|---|---|---|---|
| Crobat | 37 | — | Ataq. de Asa, Presa Venen., Mordida, Raio Confus. | Alegre | 4 PS / 252 Atq / 252 Vel |
| Magneton | 38 | Ímã | Descarga, Bomba Ímã, Onda Trovão, Supersônico | Rabugenta | 4 Atq / 252 Vel / 252 AtE |
| Gengar | 38 | — | Bola Sombria, Bomba Lodo, Hipnose, Raio Confus. | Tímida | 4 PS / 252 Vel / 252 AtE |
| Sneasel | 38 | — | Soco de Gelo, Atq. Dissim., Quebra-telha, Ataq. Rápido | Alegre | 4 PS / 252 Atq / 252 Vel |
| Meganium (um dos três) | 40 | Fruta Sitrus | Gigadreno, Panc. Corpo, Refletir, Síntese | Audaciosa | 252 PS / 252 Def / 4 DfE |
| Typhlosion (um dos três) | 40 | Fruta Sitrus | Chuva Lava, Ataque Veloz, Quebra-telha, Ataq. Rápido | Agitada | 4 Atq / 252 Vel / 252 AtE |
| Feraligatr (um dos três) | 40 | Fruta Sitrus | Cachoeira, Presa de Gelo, Mastigada, Face Assust. | Firme | 4 PS / 252 Atq / 252 Vel |

### Estrada da Vitória: aprovada em 28/12/2026

O último teste antes da Elite Four. Haunter e Kadabra já são Gengar e Alakazam, e a equipe chega a seis.

**Jogador:** nível 39 a 44.

**Original:** Sneasel 36, Golbat 38, Magneton 37, Haunter 37, Kadabra 37, Meganium 40.

| Equipe | Nível | Item | Golpes | Nature | EVs |
|---|---|---|---|---|---|
| Sneasel | 45 | Cinta de Foco | Dança Espada, Soco de Gelo, Atq. Dissim., Quebra-telha | Alegre | 4 PS / 252 Atq / 252 Vel |
| Crobat | 45 | — | Cort. de Ar, Presa Venen., Giro em U, Raio Confus. | Agitada | 252 Atq / 252 Vel / 4 AtE |
| Magneton | 45 | Ímã | Relâmpago, Canhão Flash, Onda Trovão, Triataque | Modesta | 4 PS / 252 Vel / 252 AtE |
| Gengar | 45 | — | Bola Sombria, Bomba Lodo, Hipnose, Raio Confus. | Tímida | 4 PS / 252 Vel / 252 AtE |
| Alakazam | 45 | — | Psíquico, Bola Sombria, Recuperação, Refletir | Tímida | 4 PS / 252 Vel / 252 AtE |
| Meganium (um dos três) | 47 | Sobras | Gigadreno, Panc. Corpo, Refletir, Síntese | Audaciosa | 252 PS / 252 Def / 4 DfE |
| Typhlosion (um dos três) | 47 | Fruta Sitrus | Lança-chamas, Soco Trovão, Expl. Focal., Ataque Veloz | Agitada | 4 PS / 252 Vel / 252 AtE |
| Feraligatr (um dos três) | 47 | Fruta Sitrus | Cachoeira, Soco de Gelo, Mastigada, Dança Dragão | Firme | 4 PS / 252 Atq / 252 Vel |

### Mt. Moon: aprovada em 28/12/2026

Já em Kanto, entre a Misty e o Brock. A mesma equipe da Estrada da Vitória, toda evoluída, com golpes e itens mais fortes.

**Jogador:** nível 50 a 58.

**Original:** Sneasel 46, Golbat 47, Magneton 46, Gengar 48, Alakazam 48, Meganium 50.

| Equipe | Nível | Item | Golpes | Nature | EVs |
|---|---|---|---|---|---|
| Sneasel | 59 | Cinta de Foco | Dança Espada, Soco de Gelo, Atq. Dissim., Caco de Gelo | Alegre | 4 PS / 252 Atq / 252 Vel |
| Crobat | 60 | Bico Afiado | Páss. Bravo, Corte-veneno, Giro em U, Raio Confus. | Alegre | 4 PS / 252 Atq / 252 Vel |
| Magneton | 59 | Ímã | Relâmpago, Canhão Flash, Onda Trovão, Triataque | Modesta | 4 PS / 252 Vel / 252 AtE |
| Gengar | 61 | Orbe da Vida | Bola Sombria, Bomba Lodo, Relâmpago, Hipnose | Tímida | 4 PS / 252 Vel / 252 AtE |
| Alakazam | 61 | — | Psíquico, Expl. Focal., Bola Sombria, Recuperação | Tímida | 4 PS / 252 Vel / 252 AtE |
| Meganium (um dos três) | 62 | Sobras | Gigadreno, Terremoto, Sanguessuga, Síntese | Relaxada | 252 PS / 252 Def / 4 AtE |
| Typhlosion (um dos três) | 62 | Carvão | Lança-chamas, Soco Trovão, Expl. Focal., Ataq. Rápido | Agitada | 4 Atq / 252 Vel / 252 AtE |
| Feraligatr (um dos três) | 62 | Água Mística | Cachoeira, Soco de Gelo, Mastigada, Dança Dragão | Firme | 4 PS / 252 Atq / 252 Vel |

### Planalto Índigo: aprovada em 28/12/2026

A revanche que se repete. Todos os que evoluíram antes continuam evoluídos, com golpes e itens de fim de jogo. Fica logo acima do Blue.

**Jogador:** nível 57 a 65.

**Original:** Sneasel 55, Crobat 58, Magneton 55, Gengar 56, Alakazam 56, Meganium 60.

| Equipe | Nível | Item | Golpes | Nature | EVs |
|---|---|---|---|---|---|
| Sneasel | 69 | Cinta de Foco | Dança Espada, Soco de Gelo, Atq. Dissim., Caco de Gelo | Alegre | 4 PS / 252 Atq / 252 Vel |
| Crobat | 71 | Bico Afiado | Páss. Bravo, Corte-veneno, Giro em U, Hipnose | Alegre | 4 PS / 252 Atq / 252 Vel |
| Magneton | 69 | Ímã | Relâmpago, Canhão Flash, Onda Trovão, Triataque | Modesta | 4 PS / 252 Vel / 252 AtE |
| Gengar | 71 | Orbe da Vida | Bola Sombria, Bomba Lodo, Expl. Focal., Hipnose | Tímida | 4 PS / 252 Vel / 252 AtE |
| Alakazam | 71 | Óculos Sábios | Psíquico, Expl. Focal., Bola Energia, Recuperação | Tímida | 4 PS / 252 Vel / 252 AtE |
| Meganium (um dos três) | 72 | Sobras | Gigadreno, Terremoto, Sanguessuga, Síntese | Relaxada | 252 PS / 252 Def / 4 AtE |
| Typhlosion (um dos três) | 72 | Carvão | Erupção, Lança-chamas, Soco Trovão, Expl. Focal. | Agitada | 4 PS / 252 Vel / 252 AtE |
| Feraligatr (um dos três) | 72 | Orbe da Vida | Cachoeira, Soco de Gelo, Mastigada, Dança Dragão | Firme | 4 PS / 252 Atq / 252 Vel |

### Red: com o Espeon pedido em 28/12/2026

O Espeon volta ao lugar do Lapras, como em Gold e Silver. Todos têm itens. Saem os golpes que deixam o Pokémon um turno parado, como Planta Mortal e Canhão de Água, e entram cobertura e preparação.

**Jogador:** nível 61 a 72.

**Original:** Pikachu 88, Lapras 80, Snorlax 82, Venusaur 84, Charizard 84, Blastoise 84.

| Equipe | Nível | Item | Golpes | Nature | EVs |
|---|---|---|---|---|---|
| Pikachu | 90 | Esfera de Luz | Fingimento, Inv. Trovão, Nó de Grama, Quebra-telha | Carente | 4 PS / 252 Atq / 252 Vel |
| Espeon | 84 | Sobras | Mente Calma, Psíquico, Bola Sombria, Nó de Grama | Tímida | 4 PS / 252 Vel / 252 AtE |
| Snorlax | 85 | Fruta Chople | Maldição, Panc. Corpo, Terremoto, Mastigada | Firme | 252 PS / 252 Atq / 4 DfE |
| Venusaur | 86 | Orbe da Vida | Pó do Sono, Temp. Folhas, Bomba Lodo, Terremoto | Tranquila | 4 PS / 252 Vel / 252 AtE |
| Charizard | 86 | Fruta Charti | Dança Dragão, Blitz Labar., Terremoto, Soco Trovão | Alegre | 4 PS / 252 Atq / 252 Vel |
| Blastoise | 86 | Cinto Perito | Jato d’Água, Nevasca, Expl. Focal., Canhão Flash | Modesta | 4 PS / 252 Vel / 252 AtE |

## Equipe Rocket e Giovanni

Na ordem do jogo. Os recrutas estão mais abaixo. Os dados estão em [`rocket_remix.json`](../port/ajustes/rocket_remix.json).

### Proton 1: aprovada em 29/12/2026

Poço Slowpoke. Ganha um Ekans e um Grimer e fica entre o Falkner (15) e o Bugsy (19). O Koffing continua sendo o último.

**Jogador:** nível 13 a 14.

**Original:** Zubat 8, Koffing 12.

| Equipe | Nível | Item | Golpes | Nature | EVs |
|---|---|---|---|---|---|
| Ekans | 14 | — | Embrulho, Ferrão Ven., Mordida, Olhar Penet. | Firme | 252 PS / 252 Atq / 4 DfE |
| Zubat | 15 | — | Lufada, Mordida, Supersônico, Suga-vidas | Valente | 252 PS / 252 Atq / 4 AtE |
| Grimer | 16 | — | Pancada, Tapa de Lama, Furt. Sombra, Desabilitar | Valente | 252 PS / 252 Atq / 4 AtE |
| Koffing | 16 | Fruta Oran | Poluição, Feixe Psíq., Investida, Cort. Fumaça | Quieta | 252 PS / 4 Atq / 252 AtE |

### Petrel 1: aprovada em 29/12/2026

Esconderijo de Mahogany, disfarçado de Lance. Os três do original evoluem ou sobem de nível, e entra um Grimer. O Weezing pode se explodir.

**Jogador:** nível 30 a 34.

**Original:** Zubat 22, Raticate 24, Koffing 22.

| Equipe | Nível | Item | Golpes | Nature | EVs |
|---|---|---|---|---|---|
| Raticate | 33 | — | Hiperpresa, Mastigada, Soco Engan., Ataq. Rápido | Alegre | 4 PS / 252 Atq / 252 Vel |
| Golbat | 33 | — | Ataq. de Asa, Presa Venen., Mordida, Raio Confus. | Firme | 4 PS / 252 Atq / 252 Vel |
| Grimer | 34 | — | Atq. de Lama, Soco Sombrio, Tumba Rochas, Agudo | Valente | 252 PS / 252 Atq / 4 AtE |
| Weezing | 35 | Fruta Sitrus | Atq. de Lama, Bola Sombria, Fogo Fátuo, Autodestruir | Valente | 252 PS / 252 Atq / 4 AtE |

### Ariana 1: aprovada em 29/12/2026

Esconderijo de Mahogany, você e Lance contra ela e um recruta. Continua com três Pokémon, o limite da luta em dupla. O Gloom vira Vileplume. O recruta ao lado dela fica como no original.

**Jogador:** nível 30 a 34.

**Original:** Arbok 25, Gloom 25, Murkrow 27.

| Equipe | Nível | Item | Golpes | Nature | EVs |
|---|---|---|---|---|---|
| Arbok | 35 | — | Presa Venen., Mastigada, Presa Trov., Olhar Penet. | Firme | 4 PS / 252 Atq / 252 Vel |
| Vileplume | 35 | Fruta Sitrus | Gigadreno, Bomba Lodo, Pó do Sono, Pó Atordoan. | Modesta | 252 PS / 252 AtE / 4 DfE |
| Honchkrow | 36 | — | Ataq. de Asa, Atq. Dissim., Soco Engan., Raio Confus. | Firme | 4 PS / 252 Atq / 252 Vel |

### Petrel 2: aprovada em 29/12/2026

Torre de Rádio, disfarçado de diretor. No original são cinco Koffing e um Weezing. A graça das explosões fica, mas com cinco espécies: quatro dos seis Pokémon podem se explodir.

**Jogador:** nível 33 a 37.

**Original:** Koffing 30, Koffing 30, Koffing 30, Weezing 32, Koffing 30, Koffing 30.

| Equipe | Nível | Item | Golpes | Nature | EVs |
|---|---|---|---|---|---|
| Weezing | 37 | — | Bomba Lodo, Bola Sombria, Cort. Fumaça, Autodestruir | Quieta | 252 PS / 4 Atq / 252 AtE |
| Electrode | 37 | — | Relâmpago, Onda Trovão, Tela de Luz, Explosão | Agitada | 252 Atq / 252 Vel / 4 AtE |
| Golem | 37 | — | Terremoto, Desl. Pedras, Pedra Oculta, Explosão | Firme | 252 PS / 252 Atq / 4 DfE |
| Raticate | 37 | — | Hiperpresa, Mastigada, Soco Engan., Ataq. Rápido | Alegre | 4 PS / 252 Atq / 252 Vel |
| Muk | 38 | Lodo Preto | Golpe Enven., Soco Sombrio, Soco de Gelo, Quebra-telha | Firme | 252 PS / 252 Atq / 4 DfE |
| Weezing | 39 | Fruta Sitrus | Bomba Lodo, Lança-chamas, Fogo Fátuo, Explosão | Valente | 252 PS / 252 Atq / 4 AtE |

### Proton 2: aprovada em 29/12/2026

Torre de Rádio. Só tinha dois Pokémon. O Golbat vira Crobat, e entram Hypno, Arbok, Ursaring e Muk.

**Jogador:** nível 34 a 38.

**Original:** Golbat 28, Weezing 33.

| Equipe | Nível | Item | Golpes | Nature | EVs |
|---|---|---|---|---|---|
| Hypno | 37 | — | Psíquico, Bola Sombria, Hipnose, Refletir | Modesta | 4 PS / 252 Vel / 252 AtE |
| Arbok | 38 | — | Golpe Enven., Mastigada, Presa de Gelo, Olhar Penet. | Firme | 4 PS / 252 Atq / 252 Vel |
| Ursaring | 38 | — | Talho, Mastigada, Quebra-telha, Força Bruta | Firme | 252 PS / 252 Atq / 4 DfE |
| Muk | 38 | — | Golpe Enven., Soco Sombrio, Soco de Gelo, Quebra-telha | Firme | 252 PS / 252 Atq / 4 DfE |
| Crobat | 38 | — | Corte-veneno, Ataq. de Asa, Giro em U, Raio Confus. | Alegre | 4 PS / 252 Atq / 252 Vel |
| Weezing | 39 | Lodo Preto | Bomba Lodo, Lança-chamas, Fogo Fátuo, Laço Destino | Modesta | 252 PS / 252 AtE / 4 DfE |

### Ariana 2: aprovada em 29/12/2026

Torre de Rádio. Os três dela continuam, com golpes de verdade, e entram Mismagius, Muk e Nidoqueen. Sono, paralisia e queimadura atrasam a sua equipe.

**Jogador:** nível 34 a 38.

**Original:** Arbok 32, Vileplume 32, Murkrow 32.

| Equipe | Nível | Item | Golpes | Nature | EVs |
|---|---|---|---|---|---|
| Arbok | 39 | Fruta Sitrus | Golpe Enven., Terremoto, Mastigada, Olhar Penet. | Firme | 4 PS / 252 Atq / 252 Vel |
| Mismagius | 39 | — | Bola Sombria, Relâmpago, Fogo Fátuo, Raio Confus. | Tímida | 4 PS / 252 Vel / 252 AtE |
| Muk | 39 | — | Golpe Enven., Soco Sombrio, Soco Trovão, Desl. Pedras | Firme | 252 PS / 252 Atq / 4 DfE |
| Vileplume | 39 | Lodo Preto | Gigadreno, Bomba Lodo, Pó do Sono, Luar | Modesta | 252 PS / 252 AtE / 4 DfE |
| Nidoqueen | 40 | — | Terremoto, Golpe Enven., Mastigada, Soco de Gelo | Firme | 4 PS / 252 Atq / 252 Vel |
| Honchkrow | 40 | Lente Alcance | Bico Broca, Atq. Dissim., Soco Engan., Onda Trovão | Firme | 4 PS / 252 Atq / 252 Vel |

### Archer: aprovada em 29/12/2026

Alto da Torre de Rádio. O chefe da invasão, agora com seis Pokémon. O Houndoom continua sendo o mais forte. O Gyarados lembra o Lago da Fúria, onde a Rocket forçava a evolução dos Magikarp.

**Jogador:** nível 34 a 39.

**Original:** Houndour 35, Koffing 35, Houndoom 38.

| Equipe | Nível | Item | Golpes | Nature | EVs |
|---|---|---|---|---|---|
| Magneton | 39 | Ímã | Relâmpago, Canhão Flash, Triataque, Onda Trovão | Modesta | 4 PS / 252 Vel / 252 AtE |
| Weezing | 40 | Lodo Preto | Bomba Lodo, Bola Sombria, Fogo Fátuo, Explosão | Valente | 252 PS / 252 Atq / 4 AtE |
| Umbreon | 40 | Sobras | Atq. Dissim., Tóxico, Raio Confus., Desejo | Cuidadosa | 252 PS / 4 Def / 252 DfE |
| Gyarados | 40 | Fruta Wacan | Cachoeira, Presa de Gelo, Terremoto, Mordida | Firme | 4 PS / 252 Atq / 252 Vel |
| Nidoking | 41 | — | Poder Terra, Bomba Lodo, Raio Congel., Relâmpago | Modesta | 4 PS / 252 Vel / 252 AtE |
| Houndoom | 42 | Fruta Sitrus | Lança-chamas, Pulso Sombrio, Bomba Lodo, Trama Mald. | Tímida | 4 PS / 252 Vel / 252 AtE |

### Giovanni: aprovada em 29/12/2026

Cataratas Tohjo, evento do Celebi. Seis Pokémon, com Persian e Rhyperior ao lado dos quatro do original. Fica acima da Clair (46) e abaixo do Lance (58). Esta luta só abre com o Celebi de evento, que vem na opção Pokémon de evento.

**Jogador:** nível 34 a 46.

**Original:** Nidoking 42, Kangaskhan 40, Honchkrow 43, Nidoqueen 46.

| Equipe | Nível | Item | Golpes | Nature | EVs |
|---|---|---|---|---|---|
| Persian | 47 | Lenço de Seda | Fingimento, Talho, Ás dos Ares, Hipnose | Alegre | 4 PS / 252 Atq / 252 Vel |
| Rhyperior | 48 | Fruta Passho | Terremoto, Gume Pedra, Soco de Gelo, Pedra Oculta | Firme | 252 PS / 252 Atq / 4 DfE |
| Kangaskhan | 48 | — | Retorno, Terremoto, Mastigada, Soco Engan. | Firme | 4 PS / 252 Atq / 252 Vel |
| Honchkrow | 48 | Lente Alcance | Bico Broca, Talho Not., Soco Engan., Superpoder | Firme | 4 PS / 252 Atq / 252 Vel |
| Nidoking | 49 | Orbe da Vida | Poder Terra, Bomba Lodo, Raio Congel., Relâmpago | Modesta | 4 PS / 252 Vel / 252 AtE |
| Nidoqueen | 50 | Fruta Sitrus | Terremoto, Golpe Enven., Mastigada, Superpoder | Firme | 4 PS / 252 Atq / 252 Vel |

## Eusine, Kimono Girls e segunda Elite Four

Regra para todo time refeito: se o nível novo alcança o da evolução por nível, o Pokémon entra evoluído ([`confere_evolucao.py`](../port/ajustes/confere_evolucao.py)). Os dados estão em [`restantes_remix.json`](../port/ajustes/restantes_remix.json).

### Eusine: aprovada em 29/12/2026

Cianwood, depois do Suicune. Os três do original evoluem e entra um Alakazam. Fica um pouco abaixo do Chuck, que tem de 32 a 35.

**Jogador:** nível 25 a 31.

**Original:** Drowzee 25, Haunter 25, Electrode 27.

| Equipe | Nível | Item | Golpes | Nature | EVs |
|---|---|---|---|---|---|
| Hypno | 31 | — | Hipnose, Feixe Psíq., Cabeçada, Desabilitar | Tranquila | 4 Atq / 252 Vel / 252 AtE |
| Electrode | 32 | — | Relâmpago, Onda Trovão, Ataque Veloz, Tela de Luz | Tímida | 4 PS / 252 Vel / 252 AtE |
| Alakazam | 32 | — | Feixe Psíq., Bola Sombria, Recuperação, Refletir | Tímida | 4 PS / 252 Vel / 252 AtE |
| Gengar | 33 | Fruta Sitrus | Bola Sombria, Bomba Lodo, Raio Confus., Olhar Malvado | Tímida | 4 PS / 252 Vel / 252 AtE |

### Recruta da Ariana: aprovada em 29/12/2026

Mahogany, ao lado da Ariana na luta em dupla. Com 18 e 20, ele não faz diferença ao lado da Ariana do remix, que tem 35 e 36. Na página anterior, este recruta ficou como no original; esta mudança é um convite para rever isso.

**Jogador:** nível 30 a 34.

**Original:** Drowzee 18, Grimer 20.

| Equipe | Nível | Item | Golpes | Nature | EVs |
|---|---|---|---|---|---|
| Hypno | 31 | — | Feixe Psíq., Hipnose, Cabeçada, Desabilitar | Tranquila | 4 Atq / 252 Vel / 252 AtE |
| Grimer | 32 | — | Atq. de Lama, Desabilitar, Minimizar, Tumba Rochas | Valente | 252 PS / 252 Atq / 4 AtE |

### Zuki: aprovada em 29/12/2026

Teatro de Ecruteak, 1ª das cinco lutas seguidas. Cada Kimono Girl passa de um para dois Pokémon, e a evolução de Eevee fecha a luta. São dez no total e sem cura entre as lutas.

**Jogador:** nível 37 a 42.

**Original:** Umbreon 38.

| Equipe | Nível | Item | Golpes | Nature | EVs |
|---|---|---|---|---|---|
| Mismagius | 41 | — | Bola Sombria, Fogo Fátuo, Raio Confus., Feixe Psíq. | Tímida | 4 PS / 252 Vel / 252 AtE |
| Umbreon | 43 | Sobras | Atq. Dissim., Raio Confus., Tóxico, Desejo | Cuidadosa | 252 PS / 4 Def / 252 DfE |

### Naoko: aprovada em 29/12/2026

Teatro de Ecruteak, 2ª luta. Girafarig não teme Fantasma e cobre o Espeon, que ataca rápido.

**Jogador:** nível 37 a 42.

**Original:** Espeon 38.

| Equipe | Nível | Item | Golpes | Nature | EVs |
|---|---|---|---|---|---|
| Girafarig | 41 | — | Psíquico, Bola Sombria, Relâmpago, Pisotear | Tranquila | 4 PS / 252 Vel / 252 AtE |
| Espeon | 43 | — | Psíquico, Bola Sombria, Mente Calma, Nó de Grama | Tímida | 4 PS / 252 Vel / 252 AtE |

### Miki: aprovada em 29/12/2026

Teatro de Ecruteak, 3ª luta. Ninetales confunde e queima antes do Flareon, que bate com força física.

**Jogador:** nível 37 a 42.

**Original:** Flareon 38.

| Equipe | Nível | Item | Golpes | Nature | EVs |
|---|---|---|---|---|---|
| Ninetales | 41 | — | Lança-chamas, Raio Confus., Fogo Fátuo, Bola Energia | Tímida | 4 PS / 252 Vel / 252 AtE |
| Flareon | 43 | — | Presas Fogo, Ataq. Rápido, Mordida, Cavar | Firme | 4 PS / 252 Atq / 252 Vel |

### Sayo: aprovada em 29/12/2026

Teatro de Ecruteak, 4ª luta. Lanturn absorve golpes Elétricos e segura Fogo e Gelo. Jolteon é o mais rápido das cinco lutas.

**Jogador:** nível 37 a 42.

**Original:** Jolteon 38.

| Equipe | Nível | Item | Golpes | Nature | EVs |
|---|---|---|---|---|---|
| Lanturn | 41 | — | Surfar, Relâmpago, Raio Confus., Raio Congel. | Modesta | 4 PS / 252 Vel / 252 AtE |
| Jolteon | 43 | — | Relâmpago, Bola Sombria, Onda Trovão, Chute Duplo | Agitada | 4 PS / 252 Vel / 252 AtE |

### Kuni: aprovada em 29/12/2026

Teatro de Ecruteak, 5ª e última luta. Fecha com o Pokémon mais resistente das cinco, um nível acima das outras.

**Jogador:** nível 37 a 42.

**Original:** Vaporeon 38.

| Equipe | Nível | Item | Golpes | Nature | EVs |
|---|---|---|---|---|---|
| Dewgong | 42 | — | Surfar, Raio Congel., Feixe Sinal., Bis | Modesta | 4 PS / 252 Vel / 252 AtE |
| Vaporeon | 44 | Fruta Sitrus | Surfar, Raio Congel., Tóxico, Bola Sombria | Modesta | 4 PS / 252 Vel / 252 AtE |

### Will 2: aprovada em 29/12/2026

Elite Four, segunda rodada. Fica com cinco dos seis originais; Alakazam entra no lugar do Grumpig. Bronzong arma Pedra Oculta logo no início.

**Jogador:** nível 58 a 66.

**Original:** Bronzong 58, Jynx 60, Grumpig 59, Slowbro 60, Gardevoir 61, Xatu 62.

| Equipe | Nível | Item | Golpes | Nature | EVs |
|---|---|---|---|---|---|
| Bronzong | 68 | Sobras | Pedra Oculta, Girobola, Terremoto, Hipnose | Rebelde | 252 PS / 252 Def / 4 DfE |
| Jynx | 68 | Cinta de Foco | Beijo Amoroso, Trama Mald., Raio Congel., Psíquico | Tímida | 4 PS / 252 Vel / 252 AtE |
| Slowbro | 69 | — | Surfar, Psíquico, Lança-chamas, Relaxar | Modesta | 252 PS / 252 AtE / 4 DfE |
| Alakazam | 69 | Orbe da Vida | Psíquico, Expl. Focal., Bola Sombria, Recuperação | Tímida | 4 PS / 252 Vel / 252 AtE |
| Gardevoir | 69 | — | Psíquico, Relâmpago, Expl. Focal., Mente Calma | Modesta | 4 PS / 252 Vel / 252 AtE |
| Xatu | 70 | Fruta Sitrus | Psíquico, Onda Calor, Giro em U, Poleiro | Agitada | 4 PS / 252 Vel / 252 AtE |

### Koga 2: aprovada em 29/12/2026

Elite Four, segunda rodada. Drapion entra no lugar do Swalot e só teme Terra. Skuntank pode se explodir, e Venomoth faz dormir.

**Jogador:** nível 58 a 66.

**Original:** Skuntank 61, Venomoth 63, Toxicroak 60, Muk 62, Crobat 64, Swalot 62.

| Equipe | Nível | Item | Golpes | Nature | EVs |
|---|---|---|---|---|---|
| Skuntank | 69 | — | Golpe Enven., Soco Engan., Lança-chamas, Explosão | Sapeca | 4 PS / 252 Atq / 252 Vel |
| Venomoth | 69 | Cinta de Foco | Pó do Sono, Zumb. Inseto, Bomba Lodo, Psíquico | Modesta | 4 PS / 252 Vel / 252 AtE |
| Toxicroak | 70 | Orbe da Vida | Dança Espada, Golpe Enven., Quebra-telha, Soco Engan. | Firme | 4 PS / 252 Atq / 252 Vel |
| Muk | 70 | Lodo Preto | Golpe Enven., Furt. Sombra, Soco de Gelo, Maldição | Firme | 252 PS / 252 Atq / 4 DfE |
| Drapion | 70 | — | Corte-veneno, Mastigada, Terremoto, Dança Espada | Alegre | 4 PS / 252 Atq / 252 Vel |
| Crobat | 71 | Fruta Sitrus | Corte-veneno, Páss. Bravo, Giro em U, Raio Confus. | Alegre | 4 PS / 252 Atq / 252 Vel |

### Bruno 2: aprovada em 29/12/2026

Elite Four, segunda rodada. Os seis do original, com golpes melhores. O Hariyama se queima de propósito para bater mais forte, e o Soco Dinâmico do Machamp não erra.

**Jogador:** nível 58 a 66.

**Original:** Hitmontop 62, Hitmonlee 61, Hitmonchan 61, Hariyama 62, Machamp 64, Lucario 64.

| Equipe | Nível | Item | Golpes | Nature | EVs |
|---|---|---|---|---|---|
| Hitmontop | 70 | — | Fingimento, Multi Soco, Gume Pedra, Soco Engan. | Firme | 4 PS / 252 Atq / 252 Vel |
| Hitmonlee | 70 | — | Chute Alto, Chute Labar., Gume Pedra, Soco Mach | Firme | 4 PS / 252 Atq / 252 Vel |
| Hitmonchan | 70 | — | Soco Dreno, Soco de Gelo, Soco Trovão, Soco Mach | Firme | 4 PS / 252 Atq / 252 Vel |
| Hariyama | 71 | Orbe Chama | Multi Soco, Revide, Gume Pedra, Soco Projétil | Firme | 252 PS / 252 Atq / 4 DfE |
| Lucario | 71 | Orbe da Vida | Dança Espada, Multi Soco, Veloc. Extr., Mastigada | Firme | 4 PS / 252 Atq / 252 Vel |
| Machamp | 72 | Fruta Sitrus | Soco Dinâmico, Gume Pedra, Soco Projétil, Soco de Gelo | Firme | 252 PS / 252 Atq / 4 DfE |

### Karen 2: aprovada em 29/12/2026

Elite Four, segunda rodada. Os seis do original. Agora o Houndoom fecha a luta, como na primeira rodada, e o Spiritomb não tem fraquezas.

**Jogador:** nível 58 a 66.

**Original:** Weavile 62, Spiritomb 62, Absol 62, Honchkrow 64, Houndoom 63, Umbreon 64.

| Equipe | Nível | Item | Golpes | Nature | EVs |
|---|---|---|---|---|---|
| Spiritomb | 71 | Fruta Sitrus | Pulso Sombrio, Fogo Fátuo, Soco Engan., Div. de Dor | Valente | 252 PS / 252 Atq / 4 AtE |
| Weavile | 71 | Cinta de Foco | Talho Not., Soco de Gelo, Rasteira, Caco de Gelo | Alegre | 4 PS / 252 Atq / 252 Vel |
| Absol | 71 | Lente Alcance | Dança Espada, Talho Not., Corte Psíq., Soco Engan. | Firme | 4 PS / 252 Atq / 252 Vel |
| Umbreon | 72 | Sobras | Revide, Raio Confus., Tóxico, Luar | Cuidadosa | 252 PS / 4 Def / 252 DfE |
| Honchkrow | 72 | — | Bico Broca, Soco Engan., Onda Calor, Onda Trovão | Carente | 252 Atq / 252 Vel / 4 AtE |
| Houndoom | 73 | Orbe da Vida | Trama Mald., Pulso Sombrio, Lança-chamas, Bomba Lodo | Tímida | 4 PS / 252 Vel / 252 AtE |

### Lance 2: aprovada em 29/12/2026

Campeão, segunda rodada. Cinco dos seis originais, com a Kingdra no lugar da Altaria. Fica acima do Blue (70) e do rival (72), e abaixo do Red (84 a 90).

**Jogador:** nível 58 a 66.

**Original:** Salamence 72, Gyarados 68, Garchomp 72, Altaria 73, Charizard 68, Dragonite 75.

| Equipe | Nível | Item | Golpes | Nature | EVs |
|---|---|---|---|---|---|
| Gyarados | 75 | Fruta Wacan | Dança Dragão, Cachoeira, Presa de Gelo, Terremoto | Firme | 4 PS / 252 Atq / 252 Vel |
| Salamence | 76 | Orbe da Vida | Pulso Dragão, Lança-chamas, Terremoto, Poleiro | Agitada | 4 Atq / 252 Vel / 252 AtE |
| Kingdra | 76 | Sobras | Jato d’Água, Pulso Dragão, Raio Congel., Canhão Flash | Modesta | 4 PS / 252 Vel / 252 AtE |
| Charizard | 76 | Fruta Charti | Raj. de Fogo, Golpe de Ar, Pulso Dragão, Expl. Focal. | Tímida | 4 PS / 252 Vel / 252 AtE |
| Garchomp | 77 | Cinta de Foco | Dança Espada, Ultraje, Terremoto, Presas Fogo | Alegre | 4 PS / 252 Atq / 252 Vel |
| Dragonite | 78 | Fruta Yache | Dança Dragão, Ultraje, Terremoto, Soco de Fogo | Firme | 4 PS / 252 Atq / 252 Vel |

## Recrutas e cientistas da Rocket

Sem item e sem treino especial; os golpes são os últimos que a espécie aprende até o nível.

| Lugar | Treinador | Original | Remix |
|---|---|---|---|
| Mahogany | Recruta 1 | Rattata 16, Rattata 16, Rattata 16, Rattata 16 | Raticate 28, Raticate 28, Raticate 28, Raticate 29 |
| Mahogany | Cientista Gregg | Magnemite 20, Magnemite 20, Magnemite 20 | Magnemite 28, Magnemite 28, Magneton 30 |
| Mahogany | Recruta 2 | Drowzee 17, Zubat 19 | Hypno 29, Golbat 30 |
| Mahogany | Recruta 3 | Zubat 16, Grimer 17, Rattata 18 | Golbat 28, Grimer 29, Raticate 29 |
| Mahogany | Recruta 4 | Golbat 18 | Golbat 32 |
| Mahogany | Recruta 5 | Rattata 17, Zubat 17, Rattata 17 | Raticate 29, Golbat 29, Raticate 29 |
| Mahogany | Recruta 6 | Venonat 18, Venonat 18 | Venonat 30, Venomoth 31 |
| Mahogany | Recruta 7 | Raticate 19 | Raticate 32 |
| Mahogany | Recruta 8 | Ekans 18, Gloom 18 | Arbok 31, Gloom 31 |
| Mahogany | Cientista Ross | Koffing 22, Koffing 22 | Koffing 30, Koffing 31 |
| Mahogany | Cientista Mitch | Ditto 24 | Ditto 32 |
| Torre de Rádio | Recruta 1 | Raticate 24, Raticate 24 | Raticate 32, Raticate 33 |
| Torre de Rádio | Recruta 2 | Grimer 23, Grimer 23, Muk 25 | Grimer 32, Grimer 32, Muk 34 |
| Torre de Rádio | Recruta 3 | Rattata 21, Rattata 21, Rattata 23, Rattata 23, Rattata 23 | Raticate 30, Raticate 30, Raticate 31, Raticate 31, Raticate 32 |
| Torre de Rádio | Recruta 4 | Zubat 26, Zubat 26 | Golbat 33, Golbat 33 |
| Torre de Rádio | Recruta 5 | Arbok 26 | Arbok 35 |
| Torre de Rádio | Recruta 6 | Koffing 23, Grimer 23, Zubat 23, Rattata 23 | Koffing 32, Grimer 32, Golbat 32, Raticate 32 |
| Torre de Rádio | Recruta 7 | Weezing 26 | Weezing 35 |
| Torre de Rádio | Recruta 8 | Raticate 24, Koffing 26 | Raticate 33, Koffing 34 |
| Torre de Rádio | Cientista Garett | Magnemite 27, Magnemite 27, Magnemite 27 | Magneton 33, Magneton 33, Magneton 34 |
| Torre de Rádio | Recruta 9 | Zubat 22, Golbat 24, Grimer 22 | Golbat 32, Golbat 33, Grimer 32 |
| Torre de Rádio | Cientista Trenton | Porygon 30 | Porygon2 35 |
| Torre de Rádio | Recruta 10 | Ekans 21, Oddish 23, Ekans 21, Gloom 24 | Arbok 32, Gloom 32, Arbok 32, Vileplume 34 |
| Subterrâneo | Recruta 1 | Muk 23, Koffing 23, Rattata 25 | Muk 33, Koffing 33, Raticate 34 |
| Subterrâneo | Recruta 2 | Rattata 27 | Raticate 35 |
| Subterrâneo | Recruta 3 | Gloom 25, Gloom 25 | Gloom 33, Vileplume 34 |
| Subterrâneo | Recruta 4 | Koffing 24, Muk 24 | Koffing 33, Muk 34 |
| Subterrâneo | Recruta 5 | Raticate 24, Golbat 24 | Raticate 34, Golbat 34 |
| Subterrâneo | Recruta 6 | Grimer 26, Weezing 23 | Grimer 34, Weezing 35 |
| Subterrâneo | Recruta 7 | Koffing 25, Koffing 25 | Koffing 34, Weezing 35 |
| Rota 24 | Recruta | Golbat 39 | Crobat 52 |

## Só com o treino novo

Estes ficam com os Pokémon, golpes e itens do original, mas também recebem IVs 31, EVs e Nature: as revanches dos
líderes e a dupla Lance e Clair. Na revanche da Clair, o Dragonair chega ao 66 e entra como Dragonite; na do Brock, o Onix entra como Steelix.

| Treinador | Pokémon | Nível | Nature | EVs |
|---|---|---|---|---|
| Falkner | Staraptor | 66 | Alegre | 4 PS / 252 Atq / 252 Vel |
|  | Noctowl | 68 | Calma | 252 PS / 4 Def / 252 DfE |
|  | Swellow | 68 | Alegre | 4 PS / 252 Atq / 252 Vel |
|  | Honchkrow | 70 | Carente | 252 Atq / 252 Vel / 4 AtE |
|  | Pelipper | 64 | Modesta | 4 PS / 252 Vel / 252 AtE |
|  | Pidgeot | 72 | Rebelde | 252 PS / 252 Def / 4 DfE |
| Bugsy | Scizor | 72 | Firme | 4 PS / 252 Atq / 252 Vel |
|  | Shedinja | 64 | Firme | 252 Atq / 252 Vel |
|  | Yanmega | 68 | Tímida | 4 PS / 252 Vel / 252 AtE |
|  | Pinsir | 71 | Firme | 4 PS / 252 Atq / 252 Vel |
|  | Heracross | 70 | Firme | 4 PS / 252 Atq / 252 Vel |
|  | Vespiquen | 68 | Rebelde | 252 PS / 252 Def / 4 DfE |
| Whitney | Girafarig | 67 | Modesta | 4 PS / 252 Vel / 252 AtE |
|  | Lickilicky | 65 | Modesta | 252 PS / 252 AtE / 4 DfE |
|  | Bibarel | 69 | Modesta | 4 PS / 252 Vel / 252 AtE |
|  | Delcatty | 69 | Audaciosa | 252 PS / 252 Def / 4 DfE |
|  | Clefable | 67 | Modesta | 252 PS / 252 AtE / 4 DfE |
|  | Miltank | 73 | Rebelde | 252 PS / 252 Def / 4 DfE |
| Morty | Drifblim | 67 | Modesta | 4 PS / 252 Vel / 252 AtE |
|  | Dusknoir | 67 | Rebelde | 252 PS / 252 Def / 4 DfE |
|  | Sableye | 67 | Firme | 252 PS / 252 Atq / 4 DfE |
|  | Mismagius | 69 | Tímida | 252 PS / 4 Def / 252 Vel |
|  | Gengar | 72 | Tímida | 4 PS / 252 Vel / 252 AtE |
|  | Gengar | 72 | Tímida | 4 PS / 252 Vel / 252 AtE |
| Pryce | Abomasnow | 70 | Valente | 252 PS / 252 Atq / 4 AtE |
|  | Dewgong | 72 | Cuidadosa | 252 PS / 4 Def / 252 DfE |
|  | Glalie | 66 | Tranquila | 4 PS / 252 Vel / 252 AtE |
|  | Froslass | 66 | Agitada | 4 Atq / 252 Vel / 252 AtE |
|  | Walrein | 68 | Tranquila | 4 Atq / 252 Vel / 252 AtE |
|  | Mamoswine | 74 | Firme | 4 PS / 252 Atq / 252 Vel |
| Jasmine | Metagross | 65 | Firme | 4 PS / 252 Atq / 252 Vel |
|  | Magnezone | 69 | Modesta | 252 PS / 252 AtE / 4 DfE |
|  | Skarmory | 65 | Relaxada | 252 PS / 4 Atq / 252 Def |
|  | Bronzong | 63 | Valente | 252 PS / 252 Atq / 4 AtE |
|  | Empoleon | 65 | Quieta | 252 PS / 4 Atq / 252 AtE |
|  | Steelix | 75 | Firme | 252 PS / 252 Atq / 4 DfE |
| Chuck | Medicham | 68 | Firme | 4 PS / 252 Atq / 252 Vel |
|  | Hitmonchan | 66 | Firme | 4 PS / 252 Atq / 252 Vel |
|  | Hitmonlee | 69 | Firme | 4 PS / 252 Atq / 252 Vel |
|  | Breloom | 68 | Firme | 4 PS / 252 Atq / 252 Vel |
|  | Primeape | 70 | Alegre | 4 PS / 252 Atq / 252 Vel |
|  | Poliwrath | 74 | Firme | 4 PS / 252 Atq / 252 Vel |
| Clair | Gyarados | 70 | Carente | 4 PS / 252 Atq / 252 Vel |
|  | Dragonite | 66 | Carente | 252 Atq / 252 Vel / 4 AtE |
|  | Aerodactyl | 66 | Alegre | 4 PS / 252 Atq / 252 Vel |
|  | Kingdra | 70 | Modesta | 4 PS / 252 Vel / 252 AtE |
|  | Charizard | 66 | Agitada | 252 Atq / 252 Vel / 4 AtE |
|  | Dragonite | 74 | Modesta | 4 PS / 252 Vel / 252 AtE |
| Brock | Golem | 68 | Firme | 252 PS / 252 Atq / 4 DfE |
|  | Relicanth | 67 | Firme | 252 PS / 252 Atq / 4 DfE |
|  | Omastar | 69 | Modesta | 252 PS / 252 AtE / 4 DfE |
|  | Steelix | 74 | Rebelde | 252 PS / 252 Def / 4 DfE |
|  | Kabutops | 68 | Sapeca | 4 PS / 252 Atq / 252 Vel |
|  | Rampardos | 70 | Firme | 252 PS / 252 Atq / 4 DfE |
| Misty | Starmie | 74 | Tímida | 4 PS / 252 Vel / 252 AtE |
|  | Quagsire | 70 | Valente | 252 PS / 252 Atq / 4 AtE |
|  | Lapras | 70 | Modesta | 252 PS / 252 AtE / 4 DfE |
|  | Lanturn | 68 | Modesta | 252 PS / 252 AtE / 4 DfE |
|  | Floatzel | 68 | Alegre | 4 PS / 252 Atq / 252 Vel |
|  | Milotic | 74 | Audaciosa | 252 PS / 252 Def / 4 AtE |
| Lt. Surge | Raichu | 74 | Agitada | 4 PS / 252 Vel / 252 AtE |
|  | Manectric | 66 | Agitada | 4 PS / 252 Vel / 252 AtE |
|  | Magnezone | 66 | Modesta | 252 PS / 252 AtE / 4 DfE |
|  | Electrode | 66 | Agitada | 4 Atq / 252 Vel / 252 AtE |
|  | Pachirisu | 72 | Agitada | 4 Atq / 252 Vel / 252 AtE |
|  | Electivire | 70 | Agitada | 252 Atq / 252 Vel / 4 AtE |
| Erika | Shiftry | 68 | Carente | 252 Atq / 252 Vel / 4 AtE |
|  | Jumpluff | 67 | Agitada | 4 Atq / 252 Vel / 252 AtE |
|  | Victreebel | 70 | Rabugenta | 4 Atq / 252 Vel / 252 AtE |
|  | Bellossom | 70 | Modesta | 252 PS / 252 AtE / 4 DfE |
|  | Tangrowth | 74 | Firme | 252 PS / 252 Atq / 4 DfE |
|  | Roserade | 69 | Modesta | 4 PS / 252 Vel / 252 AtE |
| Janine | Crobat | 67 | Agitada | 252 Atq / 252 Vel / 4 AtE |
|  | Weezing | 71 | Quieta | 252 PS / 4 Atq / 252 AtE |
|  | Toxicroak | 67 | Firme | 4 PS / 252 Atq / 252 Vel |
|  | Ariados | 73 | Rebelde | 252 PS / 252 Def / 4 DfE |
|  | Venomoth | 74 | Modesta | 4 PS / 252 Vel / 252 AtE |
|  | Drapion | 70 | Alegre | 4 PS / 252 Atq / 252 Vel |
| Sabrina | Alakazam | 74 | Tímida | 4 PS / 252 Vel / 252 AtE |
|  | Espeon | 72 | Tímida | 4 PS / 252 Vel / 252 AtE |
|  | Mr. Mime | 70 | Modesta | 4 PS / 252 Vel / 252 AtE |
|  | Jynx | 68 | Tímida | 4 PS / 252 Vel / 252 AtE |
|  | Wobbuffet | 67 | Audaciosa | 4 PS / 252 Def / 252 DfE |
|  | Gallade | 67 | Firme | 4 PS / 252 Atq / 252 Vel |
| Blaine | Torkoal | 67 | Quieta | 252 PS / 4 Atq / 252 AtE |
|  | Camerupt | 70 | Quieta | 252 PS / 4 Atq / 252 AtE |
|  | Rapidash | 73 | Agitada | 252 Atq / 252 Vel / 4 AtE |
|  | Magcargo | 71 | Quieta | 252 PS / 4 Atq / 252 AtE |
|  | Houndoom | 67 | Agitada | 4 PS / 252 Vel / 252 AtE |
|  | Magmortar | 75 | Tranquila | 4 PS / 252 Vel / 252 AtE |
| Blue | Exeggutor | 77 | Quieta | 252 PS / 4 Atq / 252 AtE |
|  | Machamp | 79 | Firme | 252 PS / 252 Atq / 4 DfE |
|  | Rhyperior | 80 | Firme | 252 PS / 252 Atq / 4 DfE |
|  | Arcanine | 78 | Alegre | 4 PS / 252 Atq / 252 Vel |
|  | Tyranitar | 80 | Firme | 252 PS / 252 Atq / 4 DfE |
|  | Pidgeot | 82 | Sapeca | 252 Atq / 252 Vel / 4 AtE |
| Lance | Gyarados | 68 | Firme | 4 PS / 252 Atq / 252 Vel |
|  | Charizard | 68 | Agitada | 4 PS / 252 Vel / 252 AtE |
|  | Dragonite | 75 | Tranquila | 4 PS / 252 Vel / 252 AtE |
| Clair | Dragonair | 52 | Tranquila | 4 Atq / 252 Vel / 252 AtE |
|  | Kingdra | 56 | Modesta | 4 PS / 252 Vel / 252 AtE |
|  | Dragonite | 60 | Modesta | 4 PS / 252 Vel / 252 AtE |
