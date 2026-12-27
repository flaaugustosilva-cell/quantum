#!/bin/bash
# Publica o App (universidade/) no repositório público, sem mudar o endereço do site (27/12/2026).
#
#   bash ferramentas/publicar-app.sh preparar    monta, confere e testa; não envia nada
#   bash ferramentas/publicar-app.sh enviar      o mesmo e, se tudo passar, envia um ramo ao público
#   bash ferramentas/publicar-app.sh registrar   depois de publicado: zera os pendentes do ESPELHO.json
#
# O site só muda quando o PR do ramo enviado é juntado, com o sim do Flavio. Mas o ramo enviado já fica
# visível a todos: antes de "enviar", mostre a ele o que o "preparar" lista.
# A pasta android/ do público (instalador e versao.json) nunca é tocada.
# Opções: --sem-testes (só com "preparar") e --aceitar-publico=<commit> (o público mudou fora do
# espelho e a diferença até esse commit já foi conferida à mão; sem isso o script para, para não apagar
# uma correção feita lá).
# Usa o acesso normal do git; não lê, não pede e não guarda chave.
set -euo pipefail
parar() { echo "PAROU: $*" >&2; exit 1; }
ajuda() { sed -n '2,8p' ferramentas/publicar-app.sh; }

cd "$(dirname "$0")/.."
RAIZ=$PWD
PUBLICO=${PUBLICO:-https://github.com/flaaugustosilva-cell/universidade-pessoal-app.git}

acao=${1:-}; [ $# -gt 0 ] && shift
testes=sim; aceitar=
for opcao in "$@"; do
  case $opcao in
    --sem-testes) testes=nao ;;
    --aceitar-publico=?*) aceitar=${opcao#*=} ;;
    *) parar "opção desconhecida: $opcao" ;;
  esac
done
case $acao in
  preparar|registrar) ;;
  enviar) [ "$testes" = sim ] || parar "para enviar, os testes são obrigatórios" ;;
  *) ajuda; exit 2 ;;
esac

PY=$(command -v python3 || command -v python) || parar "falta o Python"
# Só se publica o que está gravado no git: nada solto na pasta.
solto=$(git status --porcelain -- universidade ferramentas ponte) || parar "o git não respondeu"
[ -z "$solto" ] || parar "há mudança sem commit em universidade/, ferramentas/ ou ponte/"
"$PY" ferramentas/espelho_universidade.py conferir || parar "há mudança do App não declarada (rode 'pendentes')"
if [ "$acao" = enviar ]; then
  git fetch -q origin main
  [ "$(git rev-parse HEAD)" = "$(git rev-parse origin/main)" ] || parar "só se envia a main atual do quantum"
fi

TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
echo "Público: $PUBLICO"
git clone -q --depth 1 --branch main "$PUBLICO" "$TMP/publico"

commit=$(git -C "$TMP/publico" rev-parse HEAD)

# Cópia do público sem o instalador do Android, que não faz parte do App.
mkdir "$TMP/site"
(cd "$TMP/publico" && git archive HEAD) | tar -x -C "$TMP/site"
rm -rf "$TMP/site/android"

# Versão pública montada a partir do quantum.
"$PY" ferramentas/espelho_universidade.py exportar "$TMP/novo" "$TMP/site"
(cd "$TMP/novo" && "$PY" fonte/build_app.py)
find "$TMP/novo" -name __pycache__ -type d -prune -exec rm -rf {} +
"$PY" ferramentas/verificar_vazamento.py "$TMP/novo"
[ ! -e "$TMP/novo/android" ] || parar "a exportação não pode trazer a pasta android/"
for preciso in index.html sw.js manifest.webmanifest app/nucleo.js dados/ids-publicados.json; do
  [ -s "$TMP/novo/$preciso" ] || parar "falta $preciso na versão montada"
done

if [ "$acao" = registrar ]; then
  diff -r "$TMP/novo" "$TMP/site" >/dev/null || parar "o público ainda não é igual ao quantum: publique antes"
  "$PY" ferramentas/espelho_universidade.py importar "$TMP/site" "$commit" --forcar
  (cd universidade && "$PY" fonte/build_app.py)
  "$PY" ferramentas/espelho_universidade.py conferir
  echo "Registro em dia com o público $commit. Falta o commit no quantum."
  exit 0
fi

if ! "$PY" ferramentas/espelho_universidade.py conferir "$TMP/site"; then
  [ "$aceitar" = "$commit" ] || parar "o público mudou fora do espelho. Confira e repita com --aceitar-publico=$commit"
  echo "Diferença do público aceita por opção explícita."
fi

# Troca tudo no clone, menos .git e android/.
find "$TMP/publico" -mindepth 1 -maxdepth 1 ! -name .git ! -name android -exec rm -rf {} +
cp -a "$TMP/novo/." "$TMP/publico/"
cd "$TMP/publico"
git add -A --force
git diff --cached --quiet HEAD -- android || parar "a pasta android/ mudaria"
arvore=$(git write-tree)
# O que vai ser enviado tem de ser, arquivo por arquivo, o que foi conferido e será testado.
mkdir "$TMP/enviado"
git archive "$arvore" | tar -x -C "$TMP/enviado"
rm -rf "$TMP/enviado/android"
diff -r "$TMP/novo" "$TMP/enviado" || parar "o preparado para envio difere do conferido"
if git diff --cached --quiet; then echo "Nada a publicar: o site já está igual ao quantum."; exit 0; fi
echo "Mudanças que iriam ao público:"
git --no-pager diff --cached --stat

if [ "$testes" = sim ]; then
  cp -a "$RAIZ/ponte" "$TMP/ponte"  # três testes da conta usam a ponte; ela fica fora do que é enviado
  (cd "$TMP/novo" && npm install --no-audit --no-fund --silent && npm test) || parar "os testes do App falharam; nada foi enviado"
fi

if [ "$acao" = preparar ]; then
  echo "Pronto e conferido. Nada foi enviado."
  exit 0
fi

ramo="publicar/$(git -C "$RAIZ" rev-parse --short=12 HEAD)"
existe=$(git ls-remote --heads origin "$ramo") || parar "o público não respondeu"
[ -z "$existe" ] || parar "o ramo $ramo já foi enviado; use o PR dele"
# Identidade fixa: o e-mail configurado neste computador nunca vai para o público.
export GIT_AUTHOR_NAME=Claude GIT_AUTHOR_EMAIL=noreply@anthropic.com
export GIT_COMMITTER_NAME=Claude GIT_COMMITTER_EMAIL=noreply@anthropic.com
git commit -q --no-verify -m "Publica a versão atual do App"
[ "$(git rev-parse 'HEAD^{tree}')" = "$arvore" ] || parar "o commit difere do conferido"
git push -q origin "HEAD:refs/heads/$ramo"
echo "Enviado o ramo $ramo. Falta abrir o PR no público; o site só muda quando o Flavio disser sim."
