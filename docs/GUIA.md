# Guia de instalação

Como montar e instalar o HGSS Remix: Pokémon SoulSilver no New 3DS, em português do Brasil.

O projeto não distribui ROM nem jogo pronto. O instalador usa a cópia do seu próprio cartucho e monta o jogo no seu PC.
**O jogo montado tem partes da ROM: use só você e não envie a ninguém.**

## O que você precisa

| | |
|---|---|
| Console | New 3DS, New 3DS XL ou New 2DS XL, desbloqueado |
| Jogo | A cópia do seu cartucho da SoulSilver **americana**, em `.nds`. O GodMode9, no console, faz essa cópia |
| Computador | Windows 10 ou 11, internet e uns 20 GB livres no disco C. O ideal são 16 GB de memória |
| Tempo | A primeira montagem pode passar de uma hora. As seguintes são mais rápidas |

O instalador já reconhece a HeartGold americana, mas o remix ainda não foi testado com ela. Cópias de outros países e o 3DS
comum ainda não são aceitos.

## 1. Montar o jogo no PC

1. Baixe o `HGSS-Remix-Instalador.exe` na [página de versões](https://github.com/carlosmozart/hgss-remix-3ds/releases) e abra.
   Se o Windows avisar que não conhece o programa, clique em “Mais informações” e “Executar assim mesmo”. O aviso
   aparece porque o programa não tem assinatura paga.
2. Escolha a sua ROM. O instalador confere se é a versão certa; ela só é lida.
3. Se quiser, coloque o cartão SD do console no PC e escolha-o também.
4. Clique em **Montar o jogo**. Na primeira vez, ele pode pedir para instalar o Ubuntu e reiniciar o PC. Depois de
   reiniciar, abra o instalador de novo para continuar.

## 2. Copiar para o cartão SD

Se você escolheu o cartão no instalador, isso já foi feito. Se não:

1. Já joga no port? Copie antes o `soulsilver.sav`, da pasta `3ds/soulsilver3ds` do cartão, para o computador.
2. Copie o que está dentro da pasta `cartao SD` para a raiz do cartão. As pastas `3ds` e `cias` se juntam com as que já
   existem.

## 3. Abrir no console

1. Abra o Homebrew Launcher e escolha `soulsilver3ds`. Na primeira vez, o jogo prepara um arquivo e demora mais.
2. Para ter o jogo no menu HOME, abra o FBI e instale `cias/soulsilver3ds.cia`. Isso é opcional.
3. Durante o jogo, aperte **L + R + Y** para abrir as opções. As do remix ficam na aba REMIX, e quase todas começam
   desligadas.

## Atualizar para uma versão nova

1. Guarde uma cópia do `soulsilver.sav`.
2. Baixe o instalador novo e monte de novo. O save e as suas opções continuam.
3. Copie **todos** os arquivos da pasta `cartao SD`, não só o jogo. Os textos e as imagens em português ficam em arquivos
   separados; misturar versões deixa partes em inglês ou fora do lugar.

## Se algo der errado

| Problema | O que fazer |
|---|---|
| O instalador recusa a ROM | Ela não é a SoulSilver nem a HeartGold americana, ou foi alterada. Faça outra cópia do cartucho |
| A montagem parou | Clique em “Copiar registro” e cole o texto no [aviso de problema](https://github.com/carlosmozart/hgss-remix-3ds/issues) |
| O jogo não tem som | Rode uma vez o homebrew DSP1 |
| O menu HOME trava com o jogo instalado | Apague o jogo pelo FBI e use o Homebrew Launcher. O save fica no cartão |
| Parte do jogo está em inglês | Copie de novo os arquivos `.narc` e `.bin` da pasta `cartao SD` |
| O jogo fechou ou travou | Mande `log.txt` e `log_crash.txt`, de `3ds/soulsilver3ds`, e conte o que estava fazendo |
| Falta espaço no PC | No instalador, clique em “Liberar espaço”. O jogo montado e os saves não são apagados |

Nunca mande a ROM, o save de outra pessoa nem os arquivos do jogo montado.

## Problemas conhecidos

**É uma beta.** Salve com frequência e guarde cópias do save.

- Ninguém terminou a campanha nesta versão.
- Muitas funções foram vistas só no emulador. As [novidades](NOVIDADES.md) dizem o que falta testar.
- Trocas e batalhas com outra pessoa não foram testadas.
- O que dependia dos servidores da Nintendo pode não funcionar. O Wi-Fi Plaza fica fechado.
- Os Selvagens visíveis precisam estar ligados para a Busca DexNav, as reações do parceiro e os festivais.
- O “Lv” e o “PS” das caixas de batalha são desenhos do jogo, não texto, e ficam menos nítidos que o resto.
- No telefone, o texto “Creche Pokémon” fica em cima do nome da Sra. Creche.
- O instalador ainda não foi testado num PC sem o Ubuntu nem com um cartão SD de verdade.

## Os Pokémon continuam legais?

Quase sempre. O PKHeX pode acusar:

- Pokémon com EVs acima de 100 vindos da opção **Vitaminas até 252**;
- parte dos **encontros antecipados**. No modo “Só legais”, o jogo usa apenas os que ele aceita;
- **todo Pokémon capturado com a opção Selvagens fortes (ILEGAL) ligada**, no Monte Prata e na Caverna Cerulean. Desligar
  a opção depois não conserta quem já foi capturado. Batalhar contra eles não traz problema. Ela vem desligada;
- **os exclusivos da outra versão capturados com a opção Selvagens das duas versões (ILEGAL) ligada**, mesmo com Johto mais
  cedo em “Só legais”. Desligar depois não conserta. Só batalhar não tem problema. Ela vem desligada.

Os **Pokémon de evento**, que chegam na próxima versão, são cópias fiéis das distribuições e quase todos vêm com o dono
original. O Pokémon Bank usa regras próprias, e não dá para garantir que ele aceite os Pokémon de evento.
