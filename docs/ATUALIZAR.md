# Atualizar a base do port

O remix parte sempre de um commit fixo do port original, anotado em
[`tools/fase1/compilar.sh`](../tools/fase1/compilar.sh) (`PORT_COMMIT`). Este guia diz como passar para um commit mais novo
sem perder o jogo que já funciona.

**Regra:** a base só muda quando a versão atual já foi testada. Se as duas coisas mudarem juntas, não dá para saber de
onde veio um defeito.

## Rotina

1. **Partir de algo testado.** O `main` tem de estar compilado e conferido no console. Guarde o `.cia` e os três arquivos
   de textos e imagens dessa versão; copie o save.
2. **Ver o que mudou**, na página de comparação do GitHub
   (`https://github.com/unowncollectables/Pokemon-HeartGold-SoulSilver-New3ds/compare/COMMIT_ATUAL...main`). Leia
   `docs/CHANGELOG.md` do port e anote aqui, em “Análises”, o que entra e o que fica fora. O autor do remix decide.
3. **Criar um ramo**, por exemplo `base-2027-01`, e trocar só o `PORT_COMMIT`. Se o montador (`patch-builder`) também
   mudou, troque o `BUILDER_COMMIT` no mesmo ramo.
4. **Usar outra pasta de trabalho**, para o jogo que funciona continuar inteiro:

   ```bash
   export HGSS_BASE="$HOME/hgss-nova"
   sudo HGSS_BASE="$HGSS_BASE" bash tools/fase1/compilar.sh preparar
   bash tools/fase1/compilar.sh compilar /mnt/c/CAMINHO/SoulSilver.nds /mnt/c/CAMINHO/saida-nova
   ```

5. **Resolver as paradas.** Os ajustes param com erro quando o código do port muda onde eles encaixam:
   - `base limpa: ... esperava uma vez, achei 0`: o trecho mudou; acerte em `port/ajustes/plataforma/aplicar.py`;
   - `linhas do menu sem decisao`: o port ganhou opções. Cada uma entra em `menu_pt.py`, em português, ou em `fora`;
   - `95xx: ... esperava 1, achei 0`: o mesmo, num ajuste do jogo.
6. **Procurar o que não dá erro.** Isto a compilação não mostra:
   - chaves do `config.txt` iguais às nossas: uma opção ligaria duas funções;
   - função nova ligada no início: tem de começar desligada ou ficar fora;
   - avisos novos em inglês (`P3DS_Toast`) e textos escritos letra a letra dentro do código;
   - ganchos do port “skipped” no registro da compilação;
   - memória: o `mkld_ss.py` recusa a ligação se não couber; no 3DS comum, conferir a folga.
7. **Testar**, no Azahar e no New 3DS: abrir, continuar um save antigo, andar, uma batalha contra selvagem e outra contra
   treinador, capturar com a equipe cheia, abrir todos os menus, salvar, fechar e continuar.
8. **Juntar ao `main`** só depois do teste, atualizar a tabela abaixo e as [novidades](NOVIDADES.md). Se algo falhar,
   basta voltar ao `main`: a pasta antiga continua lá.

Não muda com a base: o save, as ROMs aceitas e os três arquivos de textos e imagens.

## Bases usadas

| Desde | Commit do port | Commit do montador |
|---|---|---|
| 26/12/2026 | `38cbae7` | `6c56543` |

## Análises

### `38cbae7` a `f6c4b18` (lida em 30/12/2026)

Sete commits, 58 arquivos. **Nada foi trazido.** O próprio port diz que os ajudantes de batalha compilam, mas ainda não
foram vistos em jogo, e que o Terminal Global não rodou num console. O montador só mudou o convite do Discord.

| Mudança | Sugestão | Por quê |
|---|---|---|
| Cenário da batalha virado para a câmera (`sbc_bby_port.py`) | **Trazer** | Corrige árvores e placas de lado na opção “Cenário na batalha”, que temos no menu |
| Terminal Global de Goldenrod (`0370`, `global_terminal`) | **Trazer, desligado** | Abre Vídeos de Batalha, Dados de Caixa, Moda e Rankings. O que se envia fica público, num servidor da comunidade. Os textos dessas telas já estão em português, mas nunca foram vistos |
| R lança a última Bola (`0363`, `last_ball`) | Deixar fora | Já temos a nossa, com a mesma chave |
| Troca ao capturar (`0364`, `catch_swap`) | Deixar fora | Já temos a nossa, com a mesma chave. A do port pergunta dentro da batalha, mas em inglês |
| Exp. para a equipe toda (`0362`, `exp_share_all`) | Deixar fora | Já temos `exp_share6`, que pede o item, como foi decidido |
| Eventos: Dia dos Namorados, Páscoa, Halloween e Natal anual (`0361`, `0371`) | Deixar fora | O Natal já foi retirado do remix, e `xmas` fica fixo em desligado |
| Convite novo do Discord do port | Não se aplica | Só muda textos deles |

**Teste do encaixe**, feito numa cópia do código, sem compilar:

- A plataforma para em dois pontos: a linha `CHRISTMAS` do menu agora se chama `EVENTS`, e há quatro linhas sem decisão
  (`kLastBallItem`, `kExpAllItem`, `kCatchSwapItem`, `kTerminalItem`). O resto dela encaixa, até a etapa do tradutor, que
  precisa do Ubuntu e não foi testada.
- Nos arquivos de batalha, os ganchos novos e os nossos encaixam **sem erro**, e aí está o perigo: as duas versões de cada
  função ficariam ativas. Com `catch_swap`, o jogo faria a troca do port e depois abriria a nossa tela, para trocar outra
  vez. Com `last_ball`, haveria dois botões de Bola.

**Como deixar fora:** no `compilar.sh`, apagar `0362_*`, `0363_*` e `0364_*` da pasta de ganchos antes de compilar, e pôr
as três linhas do menu em `fora`. Pelo código, o que sobra na plataforma fica parado sem os ganchos; falta confirmar na
compilação.

**Memória:** as roupas dos eventos somam uns 540 KB, segundo o port, mesmo com os eventos desligados. Conferir a folga no
3DS comum, que era de uns 8 MB.

**PKHeX:** o cenário e o Terminal não mudam nenhum Pokémon. Os presentes dos eventos ficariam fora.

**Para melhorar na nossa Última Bola**, visto na comparação e ainda não mudado:

- a do port não joga a Bola se o selvagem está fora de alcance (Voar, Cavar) ou atrás de um Substituto. A nossa não confere
  isso, e a Bolsa do jogo tem uma recusa própria para Pokémon fora de vista;
- a do port nunca escolhe a Bola Mestra. A nossa lembra a última usada, qualquer que seja.
