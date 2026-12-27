# quantum-instalar

## Objetivo

Deixar o projeto pronto para rodar com o mínimo de comandos do Flavio.

## Quando usar

Preparar ou conferir o ambiente do projeto no PC (Python, dependências, Node, Chromium de teste) ou descobrir por que algo não abre.

## Procedimento

1. Rode `ferramentas\conferir-tudo.ps1 -SoAmbiente`. Ele diz o que há e o que falta.
2. Falta o `.venv`: `py -3.14 -m venv .venv` e `.venv\Scripts\python.exe -m pip install -r requirements-lock.txt`.
3. Faltam as dependências do App: `ferramentas\conferir-tudo.ps1 -PrepararApp`. Elas ficam numa cópia em TEMP.
4. Para abrir: `ferramentas\Quantum.cmd`. O guardião isolado segue `docs/roteiro_guardiao_windows.md`.

## Limites

- Só fontes oficiais, versões travadas e custo zero. Baixar usa a rede: diga o que é e o tamanho e espere o sim do Flavio.
- Não altere contas, permissões, serviços ou o registro do Windows. Não apague modelos nem dados.
- Não ponha `node_modules` dentro do projeto: a auditoria acusa os arquivos de terceiros.
- Limites gerais: `CLAUDE.md`, a lista de parada e o manifesto. Esta Skill não dá permissão nova.

## Validação

- `conferir-tudo.ps1 -SoAmbiente` mostra as versões esperadas e a janela abre.

## Resultado esperado

Ambiente conferido e a lista do que foi instalado de verdade.
