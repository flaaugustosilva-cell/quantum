# quantum-programar

## Objetivo

Código simples, testado e no lugar certo.

## Quando usar

Implementar ou corrigir código Python do QUANTUM.

## Procedimento

1. Use `grep` em `ARQUITETURA.md` para achar o arquivo e leia só o trecho.
2. Reutilize o que existe: `comandos.py` (tabela), `botoes_janela.py` (fichas), `proposta_comando.py` (frases), `caminho_modelo.py` (modelo).
3. Escreva o caso que falha, depois o código. Toda escrita e leitura de texto diz `encoding="utf-8"`.
4. Ação ou envio passa pelo portão. O que o QUANTUM sabe fazer tem uma ficha única: `docs/skills/habilidades-do-quantum.md`.
5. Mudou arquivo do manifesto? O teste `tests/test_020_governanca.py` mostra o hash novo.

## Limites

- Sem `eval`, `exec`, `subprocess`, `os.system`, `runpy` ou `importlib`. Local novo de gravação e destino novo de rede estão na lista de parada.
- Se uma regra acusar algo, mude o código, não a regra.
- Limites gerais: `CLAUDE.md`, a lista de parada e o manifesto. Esta Skill não dá permissão nova.

## Validação

- Testes do módulo, governança, auditoria e suíte completa.

## Resultado esperado

Mudança pequena, com teste e linha em `ARQUITETURA.md`.
