# Continuar a tradução em outro PC

Traduzir não exige compilar o jogo. O jogo lê os textos de um arquivo no cartão SD
(`textos_pt.narc`), que você gera a partir da sua própria ROM.

## Preparar (uma vez)

1. Instale o [Git](https://git-scm.com/) e o [Python](https://www.python.org/) 3.10 ou mais novo.
2. Clone este repositório e entre na pasta:

   ```powershell
   git clone https://github.com/carlosmozart/hgss-remix-3ds.git
   ```

   ```powershell
   cd hgss-remix-3ds
   ```

3. Baixe o inglês de referência:

   ```powershell
   python tools/baixar_base.py
   ```

4. Tenha a sua ROM de SoulSilver (US), extraída do seu cartucho, fora desta pasta.
   Confira se é a certa:

   ```powershell
   python tools/localize_portuguese.py --rom "D:\ROMs\SoulSilver.nds"
   ```

## Traduzir

1. Descubra o arquivo do lugar. Os nomes são os do jogo em inglês:

   ```powershell
   python tools/montar_dialogos.py --mapas AZALEA
   ```

2. Veja o que falta traduzir nele:

   ```powershell
   python tools/montar_dialogos.py 564 --mostrar
   ```

3. Escreva em `tools/locales/pt_br/dialogos/0564.txt`, em UTF-8, um texto por linha.
   Use `|` onde o inglês mostra `|`. As quebras de linha são automáticas:

   ```
   [0] Boa tarde!|Esta é a Cidade de Azalea.
   [1,4] O mesmo texto em dois lugares.
   ```

4. Monte e confira. Os dois comandos precisam terminar com 0 erros:

   ```powershell
   python tools/montar_dialogos.py 564
   ```

   ```powershell
   python tools/localize_portuguese.py --check
   ```

A lista completa dos sinais está no começo de `tools/montar_dialogos.py`. Nomes de golpes,
itens, menus e Pokédex não têm arquivo em `dialogos/`: mude direto em `tools/locales/pt_br/msg/`.

A Fala Fácil tem a ordem alfabética no código do jogo. Se mudar um nome de golpe (`0751`), tipo
(`0735`), Habilidade (`0721`) ou palavra (`0285` a `0291`), refaça a ordem; ela só aparece depois
de compilar de novo:

```powershell
python tools/ordem_fala_facil.py
```

Com os países e regiões (`0780` a `0798`) é igual:

```powershell
python tools/ordem_paises.py
```

## Ver no jogo

```powershell
python tools/localize_portuguese.py --gerar "D:\ROMs\SoulSilver.nds" --saida textos_pt.narc
```

Copie `textos_pt.narc` para `sdmc:/3ds/soulsilver3ds/`, no 3DS ou no Azahar, e abra o jogo de
novo. **Esse arquivo tem textos da ROM: não envie nem distribua.** O Git já o ignora.

## Regras

- Vale o nome oficial do Brasil. Procure, nesta ordem: o
  [glossário](../tools/locales/pt_br/GLOSSARIO.md), o Bulbapedia (seção "In other languages",
  linha "Brazil") e o AllGenWiki. Sem nome oficial, escolha um e anote no glossário.
- "Você", em tom informal. Quem joga pode ser menino ou menina: prefira frases neutras.
- Espécies em maiúsculas (PIKACHU). Golpes, itens e Habilidades com iniciais maiúsculas.
- Não ponha ponto logo depois de um golpe ou item em variável: o nome curto pode terminar em ponto.
- Nome com quantidade: ponha o número depois, "Dar Bolota Vermelha (3)?", "Pontos: 1". Em várias telas o nome não vai para o plural, e o número pode ser 1.
- Lugares ficam em inglês: "Cidade de Violet" nas falas, só "Violet" nas placas do mapa.

## Guardar e levar para o outro PC

Antes de começar:

```powershell
git pull
```

Ao terminar:

```powershell
git add tools/locales docs port/ajustes
```

```powershell
git commit -m "Traduz Azalea"
```

```powershell
git push
```

## Compilar o jogo

Só é preciso para mudar funções. Use o Ubuntu (WSL2) e siga o começo de
[`tools/fase1/compilar.sh`](../tools/fase1/compilar.sh).
