# HGSS Remix

![Logo do Pokémon SoulSilver Remix, com o Lugia](docs/divulgacao/logo.jpg)

Projeto independente de Pokémon HeartGold e SoulSilver para New 3DS: tradução para o português do Brasil, correção de
defeitos do original e funções novas, quase todas opcionais. Em desenvolvimento, começando por SoulSilver (US).

- **Conhecer e montar:** a [página do projeto](https://carlosmozart.github.io/hgss-remix-3ds/) mostra as funções e o passo a passo.
- **Instalar no Windows:** o programa de [instalador/](instalador) pede a sua ROM e monta o jogo. O `.exe` está na [página de versões](https://github.com/carlosmozart/hgss-remix-3ds/releases).
- **Instalar:** [guia passo a passo](docs/GUIA.md), com os problemas conhecidos, e [novidades de cada versão](docs/NOVIDADES.md).
- **Traduzir:** [docs/TRADUZIR.md](docs/TRADUZIR.md) mostra como continuar em qualquer PC.
- **Compilar:** [tools/fase1/compilar.sh](tools/fase1/compilar.sh), no Ubuntu (WSL2). Ele baixa o port num commit fixo e aplica `port/ajustes/`.
- **Planos e mudanças:** [ROADMAP](docs/ROADMAP.md), [mudanças](docs/MUDANCAS.md), [testes](docs/TESTES.md), [bugs](docs/BUGS.md), [chefes](docs/CHEFES.md) e [encontros](docs/ENCONTROS.md).

| Pasta | O que tem |
|---|---|
| `tools/locales/pt_br/dialogos/` | Diálogos, como você os escreve |
| `tools/locales/pt_br/msg/` | Catálogos que vão para o jogo |
| `tools/locales/pt_br/GLOSSARIO.md` | Nomes oficiais e escolhas |
| `port/ajustes/` | Mudanças no jogo |

O repositório não tem ROM, save nem o jogo pronto. Cada pessoa usa os dados do próprio cartucho.

## Créditos e licença

O remix usa o port nativo de unowncollectables, o pspoke e a decompilação do pret: veja os [créditos](docs/CREDITOS.md).
O código do remix é [GPL-3.0](LICENSE), como o do port. O código foi escrito com ajuda do Claude (Anthropic).

Sem ligação com Nintendo, Game Freak, Creatures, The Pokémon Company ou pret.
