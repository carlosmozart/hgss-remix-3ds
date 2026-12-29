# 3DS comum

Desde a versão 26 a compilação gera dois pacotes do mesmo programa: `soulsilver3ds.cia`, para o
New 3DS, e `soulsilver3ds-comum.cia`, para o 3DS, 3DS XL e 2DS. **O segundo ainda não rodou em um
console de verdade**, só no Azahar no modo “3DS comum” (268 MHz, sem o terceiro núcleo). O
console deve ser mais lento: o emulador não imita a espera pela memória.

Medido em 29/12/2026, no emulador:

| Ponto | New 3DS | 3DS comum |
|---|---|---|
| Memória do programa | 124 MB | 96 MB, com folga de uns 8 MB |
| Mapa | 60 quadros | 29 a 30 (antes dos ajustes: 18 a 24) |
| Batalha | 30 quadros | 30 |
| Pokédex, tela da equipe e Bolsa, paradas ou em uso | não comparado | 30 (antes: Pokédex 19, Bolsa 18) |
| Resumo do Pokémon | não comparado | 30 parado, 20 a 25 com o Pokémon se animando (antes: 22 e 14) |
| Título e abertura das telas | não comparado | 8 a 26 |

## O que muda

O programa decide ao abrir, pela memória que recebeu (`P3DS_Comum`); no New 3DS nada disto roda.
Os ajustes estão em `port/ajustes/plataforma/comum_3ds.py`.

- **Tela de baixo no mapa.** Sem o terceiro núcleo, o port redesenhava essa tela inteira em todo
  quadro, cerca de 26 ms. Agora reaproveita a imagem enquanto nada muda, como já fazia no New 3DS.
- **Memória.** A leitura antecipada da ROM usa 8 MB, não 32. Com 16 MB a memória enchia e a
  música perdia notas.
- **Telas de menu.** A placa de vídeo recusava a Pokédex, a Bolsa e o resumo por causa de
  transparências, e o processador as desenhava sozinho (29 a 42 ms por quadro). Agora ela aceita os
  casos em que o resultado é o mesmo; nos outros, volta ao caminho antigo. Diferença medida: até 3
  níveis em 255 por cor na Pokédex e no resumo, até 12 no personagem da Bolsa.
- **Laterais dos menus.** São guardadas enquanto nada muda. Com a tela em movimento, a imagem de cima
  é refeita a cada três quadros; o jogo segue na velocidade normal.
- **Terceiro núcleo.** Nenhum ajudante é criado nele; o núcleo principal faz o trabalho.
- **Desligados:** 60 quadros por segundo e 3D estereoscópico.

O `.3dsx` não serve no 3DS comum: pelo Homebrew Launcher ele só recebe 64 MB.

## Falta

- Testar num console de verdade: se abre, velocidade, som e uso prolongado.
- Deixar mais rápidas a tela de título e a abertura das telas.
- Medir Pokéathlon, Safári, cidades com muita gente e conexão sem fio.
