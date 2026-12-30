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
[TESTES.md](TESTES.md).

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

A lista fica em [TESTES.md](TESTES.md), uma só, na ordem do jogo. Anote lá cada mudança, na parte certa: o que deve
acontecer no jogo e como chegar lá. Não crie outra lista aqui.

## Na volta ao PC principal

Envie o ramo daqui:

```powershell
git push -u origin sem-teste
```

Lá, diga ao Claude: “Busque o ramo sem-teste, teste a lista de docs/TESTES.md e me mostre o resultado”.
