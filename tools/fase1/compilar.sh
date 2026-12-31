#!/usr/bin/env bash
# Compila o port nativo de SoulSilver ou HeartGold (a ROM decide; HeartGold ainda nao testada) com os ajustes do remix (port/ajustes), dentro do Ubuntu (WSL2).
#
#   bash compilar.sh checar                 mostra o que falta
#   sudo bash compilar.sh preparar          instala as ferramentas (uma vez)
#   bash compilar.sh compilar ROM [SAIDA]   baixa o port, compila e copia o resultado para SAIDA
#   bash compilar.sh limpar                 apaga a arvore preparada; use ao retirar ou mudar um ajuste
#
# A ROM so e lida; nada dela vai para um repositorio. Usa os scripts do proprio autor do port
# (patch-builder, GPL-3.0), presos aos commits abaixo.
set -euo pipefail

PORT_URL=https://github.com/unowncollectables/Pokemon-HeartGold-SoulSilver-New3ds.git
PORT_COMMIT=38cbae7fe143182c8313d5aa09da342b3473561a
BUILDER_URL=https://github.com/unowncollectables/patch-builder.git
BUILDER_COMMIT=6c56543200c42e384fed545ed681b0c99e034fdb
SS_SHA1=f8dc38ea20c17541a43b58c5e6d18c1732c7e582
HG_SHA1=4fcded0e2713dc03929845de631d0932ea2b5a37

AJUSTES=$(cd "$(dirname "$0")/../../port/ajustes" && pwd)

erro() { echo "ERRO: $*" >&2; exit 1; }

# Pasta do usuario mesmo quando o passo roda com sudo.
CASA=$(getent passwd "${SUDO_USER:-$(id -un)}" | cut -d: -f6)
BASE=${HGSS_BASE:-$CASA/hgss}
PORT=$BASE/port
BUILDER=$BASE/patch-builder

como_usuario() {
  if [ "$(id -u)" = 0 ] && [ -n "${SUDO_USER:-}" ]; then sudo -u "$SUDO_USER" -H "$@"; else "$@"; fi
}

baixar() {  # pasta url commit
  if [ ! -d "$1/.git" ]; then
    como_usuario mkdir -p "$1"
    como_usuario git -C "$1" init -q
    como_usuario git -C "$1" config core.autocrlf false
    como_usuario git -C "$1" remote add origin "$2"
  fi
  if [ "$(como_usuario git -C "$1" rev-parse -q --verify HEAD 2>/dev/null || true)" != "$3" ]; then
    como_usuario git -C "$1" fetch -q --depth 1 origin "$3"
    como_usuario git -C "$1" checkout -q --detach "$3"
  fi
}

conferir_ambiente() {
  [ "$(uname -s)" = Linux ] || erro "rode dentro do Ubuntu (WSL2)."
  if grep -qi microsoft /proc/version && ! grep -qiE 'microsoft-standard|WSL2' /proc/version; then
    erro "este Ubuntu esta em WSL 1. No PowerShell: wsl --set-version Ubuntu 2"
  fi
  case "$BASE" in /mnt/*) erro "use uma pasta do Linux, nao $BASE (muito lento).";; esac
}

preparar() {
  [ "$(id -u)" = 0 ] || erro "rode com sudo: sudo bash $0 preparar"
  command -v git >/dev/null || { apt-get update -qq && apt-get install -y -qq git ca-certificates; }
  baixar "$PORT" "$PORT_URL" "$PORT_COMMIT"
  baixar "$BUILDER" "$BUILDER_URL" "$BUILDER_COMMIT"
  P3DS_ROOT="$PORT" bash "$BUILDER/ss_build.sh" setup
}

checar() {
  [ -d "$PORT/.git" ] && [ -d "$BUILDER/.git" ] || erro "falta preparar: sudo bash $0 preparar"
  P3DS_ROOT="$PORT" bash "$BUILDER/ss_build.sh" check
}

compilar() {
  local rom=${1:-} saida=${2:-} sha
  [ "$(id -u)" != 0 ] || erro "compile sem sudo."
  [ -n "$rom" ] || erro "uso: bash $0 compilar /mnt/e/ROMs/SoulSilver.nds [/mnt/e/HGSS-build]"
  [ -f "$rom" ] || erro "ROM nao encontrada: $rom"
  rom=$(realpath "$rom")
  sha=$(sha1sum "$rom" | cut -d' ' -f1)
  # Cada versao tem os seus nomes, a sua arvore preparada e o seu montador; o projeto do port e o mesmo.
  local nome pspoke montador
  case "$sha" in
    "$SS_SHA1") nome=soulsilver3ds pspoke=pspoke montador=ss_build.sh; export P3DS_SOULSILVER="$rom";;
    "$HG_SHA1") nome=heartgold3ds pspoke=pspoke-hg montador=hg_build.sh; export P3DS_HEARTGOLD="$rom" REMIX_APLICAR="$AJUSTES/plataforma/aplicar.py"
      echo "AVISO: a HeartGold com o remix nunca foi testada.";;
    *) erro "esta ROM nao e a SoulSilver (US) nem a HeartGold (US) esperada.
  SHA-1 dela:       $sha
  SHA-1 SoulSilver: $SS_SHA1
  SHA-1 HeartGold:  $HG_SHA1";;
  esac
  echo "ROM conferida: $nome."
  baixar "$PORT" "$PORT_URL" "$PORT_COMMIT"
  baixar "$BUILDER" "$BUILDER_URL" "$BUILDER_COMMIT"
  # A ordem da Fala Facil fica no codigo; se os textos mudaram, e preciso refaze-la antes.
  if [ -f "$AJUSTES/../../charmap.txt" ]; then
    python3 "$AJUSTES/../../tools/ordem_fala_facil.py" --check || erro "ordem da Fala Facil desatualizada."
  fi
  # Os ajustes entram pelo mesmo mecanismo dos do port, depois dos dele (numeros 95xx).
  if [ "$pspoke" = pspoke ]; then (cd "$PORT" && bash scripts/bootstrap.sh)
  else (cd "$PORT" && bash scripts/hg_build.sh --prepare); fi
  local ganchos="$PORT/$pspoke/scripts/ss3ds_hooks.d"
  rm -f "$ganchos"/95??_remix_*
  cp "$AJUSTES"/95??_remix_* "$ganchos/"
  cp "$AJUSTES/chefes_remix.json" "$ganchos/9570_remix_chefes.json"
  cp "$AJUSTES/rival_remix.json" "$ganchos/9570_remix_rival.json"
  for f in rocket restantes recrutas telefone; do cp "$AJUSTES/${f}_remix.json" "$ganchos/9570_remix_$f.json"; done
  cp "$AJUSTES/treino_remix.json" "$ganchos/9570_remix_treino.json"
  cp "$AJUSTES/encontros_remix.json" "$ganchos/9580_remix_encontros.json"
  # Base limpa: menu, valores iniciais e o que foi removido (docs/MUDANCAS.md).
  python3 "$AJUSTES/plataforma/aplicar.py" "$PORT" "$pspoke"
  export PSPOKE_QOL_INSTANT_TEXT=0 PSPOKE_QOL_MOVE_BUFFS=0
  export PSPOKE_QOL_TRADE_EVOS=1 PSPOKE_QOL_REPEL_PROMPT=1 PSPOKE_QOL_FORGET_HMS=1
  # Banner parado no .cia: o Lugia em 3D e o suspeito de travar o menu HOME (docs/MUDANCAS.md).
  export BANNER=${BANNER:-flat}
  mkdir -p "$BASE/logs"
  local log="$BASE/logs/build-$(date +%Y%m%d-%H%M%S).log"
  echo "Compilando. Registro completo: $log"
  P3DS_ROOT="$PORT" bash "$BUILDER/$montador" build link cia 2>&1 | tee "$log"
  local jogo="$PORT/$nome/full/$nome.3dsx"
  [ -f "$jogo" ] || erro "o jogo nao foi gerado; veja $log"
  if [ -n "$saida" ]; then
    mkdir -p "$saida"
    cp -f "$jogo" "$saida/"
    [ ! -f "${jogo%.3dsx}.cia" ] || cp -f "${jogo%.3dsx}.cia" "$saida/"
    [ ! -f "${jogo%.3dsx}-comum.cia" ] || cp -f "${jogo%.3dsx}-comum.cia" "$saida/"  # para o 3DS comum
    # Textos e graficos em portugues: copiar para sdmc:/3ds/$nome/. Tem conteudo da ROM: nao distribuir.
    python3 "$AJUSTES/../../tools/localize_portuguese.py" --gerar "$rom" --saida "$saida/textos_pt.narc"
    python3 "$AJUSTES/../../tools/graficos_portugues.py" "$rom" --saida "$saida/zukan_pt.narc"
    python3 "$AJUSTES/../../tools/imagens_portugues.py" "$rom" --saida "$saida/imagens_pt.bin"
    echo "Copiado para $saida"
  fi
  local g passo_remix
  for g in "$AJUSTES"/95??_remix_*.sh; do
    passo_remix=remix-$(basename "$g" | cut -c1-4)
    grep -q "$passo_remix" "$log" || erro "o ajuste $passo_remix nao entrou; veja $log"
  done
  echo "Ajustes do remix aplicados."
  sha1sum "$jogo"
}

limpar() {
  [ "$(id -u)" != 0 ] || erro "rode sem sudo."
  rm -rf "${PORT:?}/pspoke/.work" "${PORT:?}/pspoke-hg/.work"
  echo "Arvore preparada apagada; a proxima compilacao parte do zero."
}

case "${1:-}" in
  checar|preparar|compilar|limpar) conferir_ambiente; passo=$1; shift; "$passo" "$@";;
  *) sed -n '2,10s/^# \{0,1\}//p' "$0"; exit 1;;
esac
