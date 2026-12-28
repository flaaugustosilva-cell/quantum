# quantum-documentar

## Objetivo

Documentos corretos, curtos e fáceis para quem está aprendendo a programar.

## Quando usar

Escrever relatório, histórico, backlog, estado, prompt de passagem ou guia do QUANTUM.

## Procedimento

1. Confira cada número na saída do teste ou no Git. O que não rodou é "não testado".
2. Entrada no topo do `HISTORICO.md` em até três linhas. Célula do `BACKLOG.md` em até duas.
3. Atualize `docs/estado/ESTADO_ATUAL.json` e `CONTEXTO_ATIVO.md` juntos. Versões iguais em `versao.py`, no App e no estado.
4. No relatório: tabela das 12 frentes de `docs/evolucao.md` e a seção "O que ainda depende exclusivamente do Flavio".
5. Inclua no prompt completo a base, o ramo, as evidências, os limites, os critérios e a instrução de entregar o prompt curto no chat.
6. Salve o completo na pasta e no GitHub. Confira o link no commit final. Entregue também no chat o prompt curto em bloco de código separado, conforme [a regra de passagem](../regras/rodadas.md).

## Limites

- Português simples. Sem dado pessoal, chave ou porcentagem inventada. Simulação não é uso real.
- Limites gerais: `CLAUDE.md`, a lista de parada e o manifesto. Esta Skill não dá permissão nova.

## Validação

- `python -m unittest tests.test_rodadas tests.test_020_governanca` passa e os links abrem.

## Resultado esperado

Relatório, prompt e estado coerentes entre si.
