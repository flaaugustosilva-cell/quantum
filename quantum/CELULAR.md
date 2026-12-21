# QUANTUM no Android

O QUANTUM e a [Universidade Pessoal](universidade/) são um só projeto privado. A Universidade fica em `universidade/`
(fonte única desde o U1, 12/12/2026) e é publicada no endereço de sempre do GitHub Pages.

## Estudar (o jeito recomendado)

Abra o **app publicado** no Chrome (o mesmo endereço de sempre, instalado na tela inicial). Ele funciona sem internet
e tem o botão **Q** (consulta local às aulas). Antes de atualizações grandes, use **Salvar cópia**.

A página portátil `QUANTUM-Estudos.html` (gerada por `python universidade/portatil.py`) é só para emergência. Ela
guarda o progresso **num lugar separado** do app publicado, e a própria página avisa isso no topo.

## IA generativa no botão Q (pacote Q1)

Em preparação. A ponte privada (Cloudflare → Groq) está pronta e testada com serviços simulados (`ponte/`). Ela só
funciona depois que o Flavio criar as contas e colar a chave no painel da Cloudflare (passo a passo em
`docs/q1_ponte_ia.md`). A chave nunca vai para o chat nem para o código.

## Programar pelo celular

- **Sem gastar cota:** peça ao Claude (app ou claude.ai/code) ou ao Codex. Eles trabalham em ramos e o CI testa.
- **Editar à mão:** abra o repositório no `github.dev` (não gasta cota).
- **Rodar o núcleo Python no Codespaces** (gasta cota: cerca de 60 horas por mês na menor máquina, sem cobrança se
  não houver cartão): abra o Codespace do ramo, rode `bash celular.sh` e digite `usar modelo gemma3:1b`.
  Atenção: lá a memória e os fatos do QUANTUM ficam no disco do GitHub, não no seu PC. **Não use dados pessoais
  no Codespace.** Pare o Codespace ao terminar.

## Desenvolvimento

Regras e fluxo: `AGENTS.md` (vale para Codex e Claude) e `docs/universidade/README.md`.
Os geradores `fonte/build.py` e `fonte/build_caderno.py` do app usam subprocesso e ficam só no repositório público.
