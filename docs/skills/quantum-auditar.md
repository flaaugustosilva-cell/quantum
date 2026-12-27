# quantum-auditar

## Objetivo

Achar defeitos, regressões e riscos nas mudanças, com evidência.

## Quando usar

Auditar as mudanças de uma rodada, de um ramo ou de um PR do QUANTUM.

## Procedimento

1. Defina os dois commits e leia `git diff --stat base..fim`. Fique nas mudanças e nos impactos diretos.
2. Verifique comportamento, privacidade, segurança, compatibilidade e o que os documentos afirmam.
3. Rode a auditoria R1–R5 (`auditoria_codigo.py`, pelos testes) e as transcrições de referência.
4. Mudou arquivo do manifesto? Peça uma revisão independente só de leitura (`.claude/agents/revisor-independente.md`) e diga quem revisou.
5. Classifique por gravidade e separe achado, hipótese e o que não foi testado.

## Limites

- Auditoria geral só com pedido do Flavio. O revisor não edita e não conta como rodada.
- Limites gerais: `CLAUDE.md`, a lista de parada e o manifesto. Esta Skill não dá permissão nova.

## Validação

- Cada achado tem arquivo, linha, efeito e forma de reproduzir.

## Resultado esperado

Lista de achados por gravidade, com o destino de cada um.
