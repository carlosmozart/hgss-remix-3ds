#!/usr/bin/env bash
# Parte do instalador que roda no Ubuntu. O instalador.py copia este arquivo para ~/hgss-remix e chama:
#
#   montar.sh situacao                  memoria, espaco e o que ja esta pronto
#   montar.sh base                      (administrador) Git e usuario comum
#   montar.sh projeto                   baixa ou atualiza o remix
#   montar.sh ferramentas USUARIO       (administrador) compilador de 3DS; so na primeira vez
#   montar.sh montar                    monta o jogo; ROM e saida vem de ~/hgss-remix/pedido.txt
#   montar.sh parar                     (administrador) interrompe a montagem
#   montar.sh sobra                     (administrador) quanto o remix ocupa e o que mais ha no Ubuntu
#   montar.sh limpar                    (administrador) apaga as pastas hgss-remix
#
# Tudo fica em ~/hgss-remix: apagar essa pasta desfaz o que o instalador criou, menos as ferramentas do sistema.
set -euo pipefail

REPO=${HGSS_REPO:-https://github.com/carlosmozart/hgss-remix-3ds.git}
casa() { getent passwd "$1" | cut -d: -f6; }
PASTA=$HOME/hgss-remix
[ "${1:-}" != ferramentas ] || PASTA=$(casa "$2")/hgss-remix
PROJETO=$PASTA/projeto
export HGSS_BASE=$PASTA/base GIT_TERMINAL_PROMPT=0
PRONTAS=$PASTA/ferramentas.txt

erro() { echo "ERRO: $*"; exit 1; }
versao_ferramentas() { grep -E '^(PORT|BUILDER)_COMMIT=' "$PROJETO/tools/fase1/compilar.sh"; }

situacao() {
  awk '/^MemTotal|^SwapTotal/ {s+=$2} END {printf "memoria=%d\n", s/1048576}' /proc/meminfo
  echo "livre=$(df -Pk "$HOME" | awk 'NR==2 {printf "%d", $4/1048576}')"
  [ -f "$PRONTAS" ] && echo "ferramentas=sim" || echo "ferramentas=nao"
}

base() {
  if ! command -v git >/dev/null || ! command -v python3 >/dev/null; then
    apt-get update -qq
    DEBIAN_FRONTEND=noninteractive apt-get install -y -qq git python3 ca-certificates
  fi
  # Ubuntu recem-instalado pode so ter o root; o jogo e montado por um usuario comum.
  local u
  u=$(getent passwd | awk -F: '$3>=1000 && $3<60000 {print $1; exit}')
  if [ -z "$u" ]; then u=jogador; useradd -m -s /bin/bash "$u"; fi
  echo "usuario=$u"
}

projeto() {
  mkdir -p "$PROJETO"
  cd "$PROJETO"
  if [ ! -d .git ]; then git init -q; git config core.autocrlf false; git remote add origin "$REPO"; fi
  git remote set-url origin "$REPO"
  # A versao publicada mais nova; antes da primeira, o ramo principal.
  local ref=${HGSS_VERSAO:-}
  [ -n "$ref" ] || ref=$(git ls-remote --tags --refs --sort=-v:refname origin 'v*' | sed -n '1s#.*refs/tags/##p')
  ref=${ref:-main}
  git fetch -q --depth 1 origin "$ref"
  git checkout -q --force --detach FETCH_HEAD
  echo "versao=$ref ($(git rev-parse --short HEAD))"
  # Os textos de referencia so mudam quando o proprio script muda.
  local marca
  marca=$(git rev-parse HEAD:tools/baixar_base.py)
  if [ "$(cat "$PASTA/referencia.txt" 2>/dev/null)" != "$marca" ]; then
    python3 tools/baixar_base.py
    echo "$marca" > "$PASTA/referencia.txt"
  fi
}

ferramentas() {
  if [ -f "$PRONTAS" ] && [ "$(cat "$PRONTAS")" = "$(versao_ferramentas)" ]; then echo "As ferramentas ja estao prontas."; return; fi
  SUDO_USER=$1 bash "$PROJETO/tools/fase1/compilar.sh" preparar
  versao_ferramentas > "$PRONTAS"
  chown "$1": "$PRONTAS"
}

montar() {
  local rom saida ajustes
  { read -r rom; read -r saida; } < "$PASTA/pedido.txt"
  rom=$(wslpath -u "$rom"); saida=$(wslpath -u "$saida")
  [ -f "$rom" ] || erro "o Ubuntu nao enxerga a ROM em $rom"
  # Ajuste retirado ou mudado pede uma montagem do zero.
  ajustes=$(git -C "$PROJETO" rev-parse HEAD:port/ajustes)
  if [ -f "$PASTA/ajustes.txt" ] && [ "$(cat "$PASTA/ajustes.txt")" != "$ajustes" ]; then
    echo "O remix mudou: montando do zero."
    bash "$PROJETO/tools/fase1/compilar.sh" limpar
  fi
  echo "$ajustes" > "$PASTA/ajustes.txt"
  rm -f "$HGSS_BASE"/port/soulsilver3ds/full/soulsilver3ds.{3dsx,cia} "$HGSS_BASE"/port/heartgold3ds/full/heartgold3ds.{3dsx,cia}
  bash "$PROJETO/tools/fase1/compilar.sh" compilar "$rom" "$saida"
}

parar() {
  local f
  for f in /tmp/hgss-remix.*.pid; do
    [ -f "$f" ] || continue
    kill -TERM -- "-$(cat "$f")" 2>/dev/null || true
    rm -f "$f"
  done
}

pastas() { ls -d /root/hgss-remix /home/*/hgss-remix 2>/dev/null || true; }

sobra() {
  local p
  p=$(pastas)
  echo "tamanho=$([ -z "$p" ] && echo 0 || du -scm $p | awk 'END {print $1}')"
  # Qualquer coisa fora do que o instalador cria: com isso, o Ubuntu nunca e apagado inteiro.
  echo "alheio=$( { find /root /home/* /srv -mindepth 1 -maxdepth 1 ! -name '.*' ! -name hgss-remix
                    find /opt -mindepth 1 -maxdepth 1 ! -name devkitpro; } 2>/dev/null | wc -l)"
}

limpar() {
  local p
  for p in $(pastas); do
    [ ! -L "$p" ] || erro "$p e um atalho, nao uma pasta"
    rm -rf --one-file-system -- "$p"
  done
  [ -z "$(pastas)" ] || erro "sobrou alguma coisa em $(pastas)"
  echo limpo
}

# O grupo de processos fica anotado, para o botao Cancelar parar tudo.
anota() {
  local f=/tmp/hgss-remix.$(id -u).pid
  ps -o pgid= -p $$ | tr -d ' ' > "$f"
  trap "rm -f $f" EXIT
}

case "${1:-}" in
  base|projeto|ferramentas|montar) anota; passo=$1; shift; "$passo" "$@";;
  situacao|parar|sobra|limpar) "$1";;
  *) sed -n '2,13s/^# \{0,1\}//p' "$0"; exit 1;;
esac
