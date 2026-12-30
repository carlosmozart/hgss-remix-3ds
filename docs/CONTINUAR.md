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

## O que dá para fazer aqui

1. **Cartão de treinador personalizado**, como no emerald3ds: montar uma página com ideias para o autor
   escolher. Só programar depois da escolha. O cartão atual está em `port/ajustes/9567_remix_cartao.*`.
2. **Revisar a tradução**, seguindo [TRADUZIR.md](TRADUZIR.md). As três pendências pequenas (Senhora da
   Creche, Psychic e “Vitórias:”) foram resolvidas em 30/12/2026.
3. **Planejar a versão HeartGold:** listar o que muda em relação à SoulSilver.
4. **Logo final** e textos da página de divulgação.

Só no PC principal: menus mais leves, velocidade com ZL/ZR, travamentos, 3DS comum e tudo que depende
de medir ou ver o jogo. O pacote novo do 3DS comum espera juntar mais melhorias.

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

Os dois últimos precisam terminar com 0 erros. Os testes `port/ajustes/teste_*.py` precisam da árvore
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

Anote aqui cada mudança: arquivo, o que deve acontecer no jogo e como chegar lá.

- [ ] `0439`: na Creche da Rota 34, a senhora se apresenta como “Senhora da Creche”; o texto cabe na caixa.
- [ ] `painel_pt.py`, compilar: no painel de toque, aba FONE, o contato aparece como “Sra. da Creche”.
- [ ] `0019`: no Registro da Fronteira, “Sequência:” com o número não encosta em nada.
- [ ] `0028`: o mesmo nos resultados das Salas de Batalha Wi-Fi. Depende de conexão.
- [ ] `0759`: na pesquisa da Praça Wi-Fi, a resposta “Paranormal”. Depende de conexão.

## Na volta ao PC principal

Envie o ramo daqui:

```powershell
git push -u origin sem-teste
```

Lá, diga ao Claude: “Busque o ramo sem-teste, teste a lista de docs/CONTINUAR.md e me mostre o resultado”.
