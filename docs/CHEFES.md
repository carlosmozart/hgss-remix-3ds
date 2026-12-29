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
- Elite Four, Lance e os oito líderes de Kanto têm seis Pokémon. Só espécies de Kanto e Johto.
- Os IVs sobem: máximos ou quase isso a partir do Chuck. Poções como no original. O Chuck
  recebe a mesma IA dos outros.
- Lance fica de 12 a 17 níveis acima da equipe: vai pedir preparo, tipos certos e itens.
- **Revanches:** as dos líderes ficariam mais fracas que estas, então sobem 10 níveis com a
  opção ligada. As da Elite Four e do Lance ficam como estão.
- **Rival e Red** entram na mesma opção (28/12/2026). A primeira luta com Silver, no nível 5, e a parceria com ele na Toca
  dos Dragões ficam como no original. Os dados estão em [`rival_remix.json`](../port/ajustes/rival_remix.json).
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

| Equipe | Nível | Item | Golpes |
|---|---|---|---|
| Hoothoot | 12 | — | Bicada, Hipnose, Previsão, Investida |
| Spearow | 12 | — | Bicada, Atq. Furioso, Encarar, Rosnadura |
| Noctowl | 15 | — | Bicada, Hipnose, Investida, Refletir |
| Pidgeotto | 14 | Fruta Oran | Lufada, Ataq. Rápido, Ataque Areia, Poleiro |

### Bugsy: aprovada em 27/12/2026

Pó do Sono e Butterfree e Beedrill evoluídos preparam a entrada de Pinsir e Scyther, os dois no 19.

**Jogador:** nível 14 a 16.

**Original:** Scyther 17, Kakuna 15, Metapod 15.

| Equipe | Nível | Item | Golpes |
|---|---|---|---|
| Butterfree | 17 | — | Confusão, Pó do Sono, Pó Venenoso, Lufada |
| Beedrill | 17 | — | Golpe Enven., Atq. Furioso, Foc. Energia, Giro em U |
| Pinsir | 19 | — | Agarramento, Arr. Sísmico, Quebra-telha, Foc. Energia |
| Scyther | 19 | Fruta Sitrus | Giro em U, Ás dos Ares, Ataq. Rápido, Foc. Energia |

### Whitney: aprovada em 27/12/2026

Sono, paralisia e golpes de Terra e Noturno antes da Miltank.

**Jogador:** nível 18 a 20.

**Original:** Clefairy 17, Miltank 19.

| Equipe | Nível | Item | Golpes |
|---|---|---|---|
| Clefairy | 21 | — | Bis, Metrônomo, Tapa Duplo, Onda Trovão |
| Furret | 21 | — | Cabeçada, Cavar, Ataq. Rápido, Soco Engan. |
| Jigglypuff | 21 | — | Canção, Cabeçada, Rolagem, Pulso d’Água |
| Miltank | 23 | Fruta Lum | Pisotear, Rolagem, Atração, Leite Cura |

### Morty: aprovada em 27/12/2026

Quatro fantasmas que dormem, queimam e batem; Gengar cobre Noturno só com Relâmpago.

**Jogador:** nível 22 a 25.

**Original:** Gastly 21, Haunter 21, Gengar 25, Haunter 23.

| Equipe | Nível | Item | Golpes |
|---|---|---|---|
| Haunter | 26 | — | Hipnose, Devor. Sonho, Bola Sombria, Soco Engan. |
| Misdreavus | 26 | — | Bola Sombria, Feixe Psíq., Fogo Fátuo, Raio Confus. |
| Haunter | 26 | — | Fogo Fátuo, Maldição, Sombra Not., Olhar Malvado |
| Gengar | 28 | Fruta Sitrus | Bola Sombria, Relâmpago, Hipnose, Soco Engan. |

### Chuck: aprovada em 27/12/2026

Cinco Pokémon. O Hitmonchan é a surpresa: soco de gelo e de trovão contra Voadores.

**Jogador:** nível 27 a 31.

**Original:** Primeape 29, Poliwrath 31.

| Equipe | Nível | Item | Golpes |
|---|---|---|---|
| Primeape | 32 | — | Quebra-telha, Desl. Pedras, Giro em U, Revide |
| Hitmontop | 32 | — | Quebra-telha, Desl. Pedras, Soco Mach, Fingimento |
| Hitmonchan | 33 | — | Soco Mach, Soco de Gelo, Soco Trovão, Soco de Fogo |
| Machoke | 32 | — | Quebra-telha, Desl. Pedras, Soco Projétil, Força Bruta |
| Poliwrath | 35 | Fruta Sitrus | Cachoeira, Quebra-telha, Hipnose, Força Bruta |

### Jasmine: aprovada em 27/12/2026

Armadilhas de entrada, Explosão e um Steelix com Terremoto contra Fogo.

**Jogador:** nível 28 a 31.

**Original:** Magnemite 30, Magnemite 30, Steelix 35.

| Equipe | Nível | Item | Golpes |
|---|---|---|---|
| Magneton | 34 | — | Relâmpago, Canhão Flash, Onda Trovão, Supersônico |
| Skarmory | 34 | — | Bico Broca, Asa de Aço, Tachinhas, Poleiro |
| Forretress | 34 | — | Girobola, Picada, Esp. Tóxicos, Explosão |
| Steelix | 36 | Fruta Sitrus | Cauda Ferro, Terremoto, Desl. Pedras, Pedra Oculta |

### Pryce: aprovada em 27/12/2026

Jynx faz dormir com Beijo Adorável; Cloyster e Sneasel atacam; Piloswine responde a Fogo, Pedra e Aço.

**Jogador:** nível 31 a 35.

**Original:** Seel 30, Dewgong 32, Piloswine 34.

| Equipe | Nível | Item | Golpes |
|---|---|---|---|
| Sneasel | 37 | — | Soco de Gelo, Atq. Dissim., Caco de Gelo, Dança Espada |
| Jynx | 37 | — | Beijo Amoroso, Soco de Gelo, Psíquico, Fingimento |
| Dewgong | 37 | — | Surfar, Raio Congel., Bis, Descansar |
| Cloyster | 37 | — | Surfar, Raio Congel., Tachinhas, Explosão |
| Piloswine | 39 | Fruta Sitrus | Terremoto, Presa de Gelo, Caco de Gelo, Desl. Pedras |

### Clair: aprovada em 27/12/2026

Chuva para acelerar a Kingdra, e Raio Congelante contra outros dragões.

**Jogador:** nível 36 a 40.

**Original:** Gyarados 38, Dragonair 38, Dragonair 38, Kingdra 41.

| Equipe | Nível | Item | Golpes |
|---|---|---|---|
| Gyarados | 42 | — | Cachoeira, Presa de Gelo, Gume Pedra, Onda Trovão |
| Dragonair | 42 | — | Pulso Dragão, Relâmpago, Raio Congel., Onda Trovão |
| Aerodactyl | 43 | — | Desl. Pedras, Terremoto, Ás dos Ares, Mastigada |
| Charizard | 43 | — | Lança-chamas, Golpe de Ar, Pulso Dragão, Poleiro |
| Kingdra | 46 | Fruta Lum | Dança Chuva, Surfar, Pulso Dragão, Raio Congel. |

## Liga Pokémon

### Will: aprovada em 27/12/2026

Seis Psíquicos com respostas para Noturno, Fantasma e Inseto.

**Jogador:** nível 39 a 44.

**Original:** Xatu 40, Jynx 41, Exeggutor 41, Slowbro 41, Xatu 42.

| Equipe | Nível | Item | Golpes |
|---|---|---|---|
| Espeon | 45 | — | Psíquico, Bola Sombria, Nó de Grama, Mente Calma |
| Jynx | 45 | — | Beijo Amoroso, Raio Congel., Psíquico, Bola Energia |
| Exeggutor | 46 | — | Pó do Sono, Psíquico, Gigadreno, Explosão |
| Slowbro | 46 | Sobras | Surfar, Psíquico, Lança-chamas, Relaxar |
| Alakazam | 47 | — | Psíquico, Expl. Focal., Bola Energia, Recuperação |
| Xatu | 48 | Fruta Sitrus | Psíquico, Onda Calor, Giro em U, Poleiro |

### Koga: aprovada em 27/12/2026

Espinhos Tóxicos, Pedra Oculta e Explosão desgastam a equipe toda.

**Jogador:** nível 40 a 45.

**Original:** Ariados 40, Venomoth 41, Forretress 43, Muk 42, Crobat 44.

| Equipe | Nível | Item | Golpes |
|---|---|---|---|
| Ariados | 46 | — | Golpe Enven., Soco Engan., Esp. Tóxicos, Picada |
| Venomoth | 46 | — | Pó do Sono, Psíquico, Bomba Lodo, Feixe Sinal. |
| Forretress | 47 | — | Girobola, Terremoto, Pedra Oculta, Explosão |
| Tentacruel | 47 | — | Surfar, Raio Congel., Bomba Lodo, Raio Confus. |
| Muk | 47 | Lodo Preto | Golpe Enven., Furt. Sombra, Soco de Gelo, Maldição |
| Crobat | 49 | Fruta Sitrus | Corte-veneno, Páss. Bravo, Giro em U, Raio Confus. |

### Bruno: aprovada em 27/12/2026

Machamp com No Guard: Soco Dinâmico não erra e confunde.

**Jogador:** nível 40 a 45.

**Original:** Hitmontop 42, Hitmonlee 42, Hitmonchan 42, Onix 43, Machamp 46.

| Equipe | Nível | Item | Golpes |
|---|---|---|---|
| Hitmontop | 47 | — | Quebra-telha, Gume Pedra, Fingimento, Soco Engan. |
| Hitmonlee | 47 | — | Chute Alto, Chute Labar., Gume Pedra, Soco Mach |
| Hitmonchan | 47 | — | Soco Dreno, Soco de Gelo, Soco Trovão, Soco Mach |
| Poliwrath | 48 | — | Cachoeira, Quebra-telha, Hipnose, Soco de Gelo |
| Steelix | 48 | Sobras | Terremoto, Girobola, Gume Pedra, Explosão |
| Machamp | 50 | Fruta Sitrus | Soco Dinâmico, Gume Pedra, Soco Projétil, Soco de Gelo |

### Karen: aprovada em 27/12/2026

Umbreon resiste e envenena; Houndoom com Trama Maldosa fecha.

**Jogador:** nível 40 a 46.

**Original:** Umbreon 42, Vileplume 42, Gengar 45, Murkrow 44, Houndoom 47.

| Equipe | Nível | Item | Golpes |
|---|---|---|---|
| Umbreon | 48 | Sobras | Revide, Raio Confus., Tóxico, Desejo |
| Vileplume | 48 | — | Pó do Sono, Bomba Lodo, Gigadreno, Luar |
| Murkrow | 49 | — | Bico Broca, Soco Engan., Onda Calor, Onda Trovão |
| Sneasel | 49 | — | Atq. Dissim., Soco de Gelo, Caco de Gelo, Dança Espada |
| Gengar | 50 | — | Bola Sombria, Bomba Lodo, Expl. Focal., Laço Destino |
| Houndoom | 52 | Orbe da Vida | Trama Mald., Pulso Sombrio, Lança-chamas, Bomba Lodo |

### Lance: aprovada em 27/12/2026

Um campeão de verdade: seis espécies, cada uma com quatro golpes que cobrem as fraquezas das outras. Aerodactyl arma Pedra Oculta, a areia do Tyranitar desgasta, e as frutas de Dragonite, Gyarados, Charizard e Tyranitar seguram o primeiro golpe supereficaz.

**Jogador:** nível 41 a 46.

**Original:** Gyarados 46, Dragonite 49, Dragonite 49, Aerodactyl 48, Charizard 48, Dragonite 50.

| Equipe | Nível | Item | Golpes |
|---|---|---|---|
| Aerodactyl | 54 | Cinta de Foco | Pedra Oculta, Gume Pedra, Terremoto, Presa de Gelo |
| Gyarados | 54 | Fruta Wacan | Dança Dragão, Cachoeira, Presa de Gelo, Terremoto |
| Kingdra | 55 | Sobras | Jato d’Água, Pulso Dragão, Raio Congel., Canhão Flash |
| Charizard | 55 | Fruta Charti | Raj. de Fogo, Golpe de Ar, Pulso Dragão, Expl. Focal. |
| Tyranitar | 56 | Fruta Chople | Gume Pedra, Mastigada, Terremoto, Soco de Fogo |
| Dragonite | 58 | Fruta Yache | Dança Dragão, Ultraje, Terremoto, Soco de Fogo |

## Kanto: Ginásios

### Lt. Surge: aprovada em 27/12/2026

Ampharos é o sexto, resistente e com Paralisia. Raichu é o mais forte, com Trama Maldosa.

**Jogador:** nível 45 a 51.

**Original:** Raichu 51, Electrode 47, Magneton 47, Electrode 47, Electabuzz 53.

| Equipe | Nível | Item | Golpes |
|---|---|---|---|
| Electrode | 53 | — | Relâmpago, Tela de Luz, Onda Trovão, Explosão |
| Magneton | 54 | — | Relâmpago, Canhão Flash, Onda Trovão, Substituição |
| Jolteon | 54 | — | Relâmpago, Bola Sombria, Feixe Sinal., Chute Duplo |
| Electabuzz | 55 | — | Soco Trovão, Soco de Gelo, Golpe Cruz., Rasteira |
| Ampharos | 56 | Sobras | Relâmpago, Gema Poder., Feixe Sinal., Onda Trovão |
| Raichu | 57 | Orbe da Vida | Relâmpago, Nó de Grama, Expl. Focal., Trama Mald. |

### Sabrina: aprovada em 27/12/2026

Slowbro e Slowking seguram os golpes; Alakazam só ataca, com quatro tipos de golpe.

**Jogador:** nível 46 a 52.

**Original:** Espeon 53, Mr. Mime 53, Alakazam 55.

| Equipe | Nível | Item | Golpes |
|---|---|---|---|
| Mr. Mime | 55 | — | Psíquico, Relâmpago, Refletir, Tela de Luz |
| Espeon | 55 | — | Psíquico, Bola Sombria, Nó de Grama, Mente Calma |
| Slowbro | 56 | Fruta Sitrus | Surfar, Psíquico, Raio Congel., Onda Trovão |
| Slowking | 56 | Sobras | Surfar, Psíquico, Lança-chamas, Relaxar |
| Jynx | 56 | — | Beijo Amoroso, Raio Congel., Psíquico, Expl. Focal. |
| Alakazam | 58 | Orbe da Vida | Psíquico, Expl. Focal., Bola Energia, Bola Sombria |

### Misty: aprovada em 27/12/2026

Gyarados com Dança do Dragão: não teme Planta e a fruta segura um golpe Elétrico. Starmie fecha com cobertura completa.

**Jogador:** nível 48 a 54.

**Original:** Golduck 49, Quagsire 49, Lapras 52, Starmie 54.

| Equipe | Nível | Item | Golpes |
|---|---|---|---|
| Politoed | 56 | — | Dança Chuva, Surfar, Raio Congel., Hipnose |
| Quagsire | 56 | Sobras | Cachoeira, Terremoto, Soco de Gelo, Recuperação |
| Golduck | 57 | — | Surfar, Raio Congel., Golpe Cruz., Psíquico |
| Lapras | 57 | — | Surfar, Raio Congel., Relâmpago, Canção |
| Gyarados | 58 | Fruta Wacan | Dança Dragão, Cachoeira, Presa de Gelo, Terremoto |
| Starmie | 60 | Orbe da Vida | Surfar, Psíquico, Relâmpago, Raio Congel. |

### Erika: aprovada em 27/12/2026

Quatro fontes de sono; Venusaur e Victreebel atacam.

**Jogador:** nível 49 a 55.

**Original:** Jumpluff 51, Tangela 52, Victreebel 56, Bellossom 56.

| Equipe | Nível | Item | Golpes |
|---|---|---|---|
| Jumpluff | 57 | — | Pó do Sono, Sanguessuga, Giro em U, Gigadreno |
| Tangela | 58 | — | Pó do Sono, Chic. Poder., Derrubar, Poder Antigo |
| Vileplume | 58 | Lodo Preto | Bomba Lodo, Gigadreno, Pó Atordoan., Luar |
| Victreebel | 59 | — | Dança Espada, Lâmina Folha, Soco Engan., Bomba Lodo |
| Venusaur | 60 | Orbe da Vida | Bomba Lodo, Gigadreno, Terremoto, Pó do Sono |
| Bellossom | 61 | Fruta Sitrus | Dia de Sol, Raio Solar, Pó do Sono, Luar |

### Janine: aprovada em 27/12/2026

Seis Pokémon. Muk aguenta e cresce com Maldição. Deixa de ser a mais fraca de Kanto.

**Jogador:** nível 52 a 59.

**Original:** Crobat 47, Weezing 44, Ariados 47, Ariados 47, Venomoth 50.

| Equipe | Nível | Item | Golpes |
|---|---|---|---|
| Ariados | 60 | — | Golpe Enven., Soco Engan., Picada, Esp. Tóxicos |
| Weezing | 60 | Lodo Preto | Bomba Lodo, Lança-chamas, Fogo Fátuo, Explosão |
| Tentacruel | 61 | — | Surfar, Raio Congel., Bomba Lodo, Gigadreno |
| Muk | 62 | Sobras | Golpe Enven., Furt. Sombra, Soco de Gelo, Maldição |
| Crobat | 62 | — | Corte-veneno, Páss. Bravo, Giro em U, Raio Confus. |
| Venomoth | 64 | Orbe da Vida | Pó do Sono, Zumb. Inseto, Psíquico, Bomba Lodo |

### Brock: aprovada em 27/12/2026

Tyranitar traz a areia, que aumenta a Defesa Especial de todos os tipo Pedra. Onix vira Steelix.

**Jogador:** nível 54 a 62.

**Original:** Graveler 51, Rhyhorn 51, Omastar 53, Onix 54, Kabutops 52.

| Equipe | Nível | Item | Golpes |
|---|---|---|---|
| Golem | 61 | — | Pedra Oculta, Terremoto, Gume Pedra, Explosão |
| Omastar | 62 | — | Surfar, Raio Congel., Poder Antigo, Tachinhas |
| Rhydon | 62 | — | Terremoto, Gume Pedra, Megachifre, Soco de Fogo |
| Kabutops | 63 | — | Dança Espada, Gume Pedra, Cachoeira, Aqua Jato |
| Tyranitar | 64 | Fruta Chople | Gume Pedra, Mastigada, Terremoto, Soco de Gelo |
| Steelix | 65 | Sobras | Terremoto, Girobola, Gume Pedra, Maldição |

### Blaine: aprovada em 27/12/2026

Charizard é o sexto: não teme Terra, e a fruta segura um golpe de Pedra.

**Jogador:** nível 56 a 64.

**Original:** Magcargo 54, Magmar 54, Rapidash 59.

| Equipe | Nível | Item | Golpes |
|---|---|---|---|
| Ninetales | 64 | — | Trama Mald., Lança-chamas, Bola Energia, Hipnose |
| Magcargo | 64 | Sobras | Lança-chamas, Poder Terra, Gume Pedra, Fogo Fátuo |
| Flareon | 64 | — | Lança-chamas, Superpoder, Bola Sombria, Ataq. Rápido |
| Magmar | 65 | — | Soco de Fogo, Soco Trovão, Golpe Cruz., Raio Confus. |
| Charizard | 66 | Fruta Charti | Lança-chamas, Golpe de Ar, Pulso Dragão, Expl. Focal. |
| Rapidash | 68 | Orbe da Vida | Blitz Labar., Megachifre, Ricochete, Fogo Fátuo |

### Blue: aprovada em 27/12/2026

Seis Pokémon de tipos variados, todos no ataque. É o mais forte de Kanto, antes de Red.

**Jogador:** nível 57 a 65.

**Original:** Exeggutor 55, Arcanine 58, Rhydon 58, Gyarados 52, Machamp 56, Pidgeot 60.

| Equipe | Nível | Item | Golpes |
|---|---|---|---|
| Exeggutor | 66 | — | Pó do Sono, Temp. Folhas, Psíquico, Explosão |
| Arcanine | 67 | — | Blitz Labar., Veloc. Extr., Mastigada, Presa Trov. |
| Rhydon | 67 | — | Terremoto, Gume Pedra, Megachifre, Avalanche |
| Gyarados | 67 | Sobras | Dança Dragão, Cachoeira, Presa de Gelo, Terremoto |
| Machamp | 68 | Fruta Lum | Soco Dinâmico, Gume Pedra, Soco Projétil, Soco de Gelo |
| Pidgeot | 70 | Orbe da Vida | Retorno, Poleiro, Onda Calor, Giro em U |

## Rival e Red

O último Pokémon do Silver depende do seu inicial; as três opções estão no fim de cada tabela.

### Azalea: aprovada em 28/12/2026

Depois do Bugsy e antes da floresta. Mesmos três Pokémon, com golpes melhores e um item no inicial.

**Jogador:** nível 15 a 17.

**Original:** Gastly 14, Zubat 16, Bayleef 18.

| Equipe | Nível | Item | Golpes |
|---|---|---|---|
| Gastly | 18 | — | Hipnose, Sombra Not., Lambida, Olhar Malvado |
| Zubat | 18 | — | Ataq. de Asa, Mordida, Supersônico, Suga-vidas |
| Bayleef (um dos três) | 20 | Fruta Oran | Folha Navalha, Pó Venenoso, Síntese, Refletir |
| Quilava (um dos três) | 20 | Fruta Oran | Roda de Fogo, Ataq. Rápido, Cort. Fumaça, Encarar |
| Croconaw (um dos três) | 20 | Fruta Oran | Rev. d’Água, Mordida, Ira, Face Assust. |

### Ecruteak: aprovada em 28/12/2026

Logo antes do Morty. Gastly e Zubat já evoluíram, como o nível deles permite.

**Jogador:** nível 21 a 24.

**Original:** Gastly 20, Magnemite 18, Zubat 20, Bayleef 22.

| Equipe | Nível | Item | Golpes |
|---|---|---|---|
| Haunter | 25 | — | Soco Sombrio, Hipnose, Sombra Not., Raio Confus. |
| Magnemite | 25 | — | Faísca, Onda Trovão, Expl. Sônica, Supersônico |
| Golbat | 25 | — | Ataq. de Asa, Mordida, Raio Confus., Suga-vidas |
| Bayleef (um dos três) | 27 | Fruta Sitrus | Folha Mágica, Pó Venenoso, Síntese, Refletir |
| Quilava (um dos três) | 27 | Fruta Sitrus | Roda de Fogo, Ataq. Rápido, Cort. Fumaça, Espiral Def. |
| Croconaw (um dos três) | 27 | Fruta Sitrus | Pulso d’Água, Mordida, Presa de Gelo, Face Assust. |

### Goldenrod: aprovada em 28/12/2026

Durante a invasão da Equipe Rocket. O Golbat já virou Crobat. No original o Quilava ainda não tinha evoluído nesta luta; aqui os três iniciais estão na forma final.

**Jogador:** nível 33 a 37.

**Original:** Golbat 32, Magnemite 30, Haunter 32, Sneasel 34, Meganium 34.

| Equipe | Nível | Item | Golpes |
|---|---|---|---|
| Crobat | 37 | — | Ataq. de Asa, Presa Venen., Mordida, Raio Confus. |
| Magneton | 38 | Ímã | Descarga, Bomba Ímã, Onda Trovão, Supersônico |
| Haunter | 38 | — | Bola Sombria, Bomba Lodo, Hipnose, Raio Confus. |
| Sneasel | 38 | — | Soco de Gelo, Atq. Dissim., Quebra-telha, Ataq. Rápido |
| Meganium (um dos três) | 40 | Fruta Sitrus | Gigadreno, Panc. Corpo, Refletir, Síntese |
| Typhlosion (um dos três) | 40 | Fruta Sitrus | Chuva Lava, Ataque Veloz, Quebra-telha, Ataq. Rápido |
| Feraligatr (um dos três) | 40 | Fruta Sitrus | Cachoeira, Presa de Gelo, Mastigada, Face Assust. |

### Estrada da Vitória: aprovada em 28/12/2026

O último teste antes da Elite Four. Haunter e Kadabra já são Gengar e Alakazam, e a equipe chega a seis.

**Jogador:** nível 39 a 44.

**Original:** Sneasel 36, Golbat 38, Magneton 37, Haunter 37, Kadabra 37, Meganium 40.

| Equipe | Nível | Item | Golpes |
|---|---|---|---|
| Sneasel | 45 | Cinta de Foco | Dança Espada, Soco de Gelo, Atq. Dissim., Quebra-telha |
| Crobat | 45 | — | Cort. de Ar, Presa Venen., Giro em U, Raio Confus. |
| Magneton | 45 | Ímã | Relâmpago, Canhão Flash, Onda Trovão, Triataque |
| Gengar | 45 | — | Bola Sombria, Bomba Lodo, Hipnose, Raio Confus. |
| Alakazam | 45 | — | Psíquico, Bola Sombria, Recuperação, Refletir |
| Meganium (um dos três) | 47 | Sobras | Gigadreno, Panc. Corpo, Refletir, Síntese |
| Typhlosion (um dos três) | 47 | Fruta Sitrus | Lança-chamas, Soco Trovão, Expl. Focal., Ataque Veloz |
| Feraligatr (um dos três) | 47 | Fruta Sitrus | Cachoeira, Soco de Gelo, Mastigada, Dança Dragão |

### Mt. Moon: aprovada em 28/12/2026

Já em Kanto, entre a Misty e o Brock. A mesma equipe da Estrada da Vitória, toda evoluída, com golpes e itens mais fortes.

**Jogador:** nível 50 a 58.

**Original:** Sneasel 46, Golbat 47, Magneton 46, Gengar 48, Alakazam 48, Meganium 50.

| Equipe | Nível | Item | Golpes |
|---|---|---|---|
| Sneasel | 59 | Cinta de Foco | Dança Espada, Soco de Gelo, Atq. Dissim., Caco de Gelo |
| Crobat | 60 | Bico Afiado | Páss. Bravo, Corte-veneno, Giro em U, Raio Confus. |
| Magneton | 59 | Ímã | Relâmpago, Canhão Flash, Onda Trovão, Triataque |
| Gengar | 61 | Orbe da Vida | Bola Sombria, Bomba Lodo, Relâmpago, Hipnose |
| Alakazam | 61 | — | Psíquico, Expl. Focal., Bola Sombria, Recuperação |
| Meganium (um dos três) | 62 | Sobras | Gigadreno, Terremoto, Sanguessuga, Síntese |
| Typhlosion (um dos três) | 62 | Carvão | Lança-chamas, Soco Trovão, Expl. Focal., Ataq. Rápido |
| Feraligatr (um dos três) | 62 | Água Mística | Cachoeira, Soco de Gelo, Mastigada, Dança Dragão |

### Planalto Índigo: aprovada em 28/12/2026

A revanche que se repete. Todos os que evoluíram antes continuam evoluídos, com golpes e itens de fim de jogo. Fica logo acima do Blue.

**Jogador:** nível 57 a 65.

**Original:** Sneasel 55, Crobat 58, Magneton 55, Gengar 56, Alakazam 56, Meganium 60.

| Equipe | Nível | Item | Golpes |
|---|---|---|---|
| Sneasel | 69 | Cinta de Foco | Dança Espada, Soco de Gelo, Atq. Dissim., Caco de Gelo |
| Crobat | 71 | Bico Afiado | Páss. Bravo, Corte-veneno, Giro em U, Hipnose |
| Magneton | 69 | Ímã | Relâmpago, Canhão Flash, Onda Trovão, Triataque |
| Gengar | 71 | Orbe da Vida | Bola Sombria, Bomba Lodo, Expl. Focal., Hipnose |
| Alakazam | 71 | Óculos Sábios | Psíquico, Expl. Focal., Bola Energia, Recuperação |
| Meganium (um dos três) | 72 | Sobras | Gigadreno, Terremoto, Sanguessuga, Síntese |
| Typhlosion (um dos três) | 72 | Carvão | Erupção, Lança-chamas, Soco Trovão, Expl. Focal. |
| Feraligatr (um dos três) | 72 | Orbe da Vida | Cachoeira, Soco de Gelo, Mastigada, Dança Dragão |

### Red: com o Espeon pedido em 28/12/2026

O Espeon volta ao lugar do Lapras, como em Gold e Silver. Todos têm itens. Saem os golpes que deixam o Pokémon um turno parado, como Planta Mortal e Canhão de Água, e entram cobertura e preparação.

**Jogador:** nível 61 a 72.

**Original:** Pikachu 88, Lapras 80, Snorlax 82, Venusaur 84, Charizard 84, Blastoise 84.

| Equipe | Nível | Item | Golpes |
|---|---|---|---|
| Pikachu | 90 | Esfera de Luz | Fingimento, Inv. Trovão, Nó de Grama, Quebra-telha |
| Espeon | 84 | Sobras | Mente Calma, Psíquico, Bola Sombria, Nó de Grama |
| Snorlax | 85 | Fruta Chople | Maldição, Panc. Corpo, Terremoto, Mastigada |
| Venusaur | 86 | Orbe da Vida | Pó do Sono, Temp. Folhas, Bomba Lodo, Terremoto |
| Charizard | 86 | Fruta Charti | Dança Dragão, Blitz Labar., Terremoto, Soco Trovão |
| Blastoise | 86 | Cinto Perito | Jato d’Água, Nevasca, Expl. Focal., Canhão Flash |
