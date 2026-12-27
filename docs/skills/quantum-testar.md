# quantum-testar

## Objetivo

Saber o que passa, o que falha e por quê, sem esconder nada.

## Quando usar

Rodar, interpretar ou corrigir os testes do QUANTUM, da TEIA, da Universidade e da ponte.

## Procedimento

1. No Windows, `ferramentas\conferir-tudo.ps1` roda tudo e mostra a tabela.
2. Durante o trabalho, rode só os módulos tocados: `python -m unittest tests.test_x`.
3. Falhou? Rode o mesmo teste no commit de partida. Separe defeito antigo, regressão e problema do ambiente.
4. Só no Windows? Suspeite de codificação (`encoding="utf-8"`), fim de linha, caminho `C:\` e do nome `python3`.
5. Rode a ponte sozinha: com o PC ocupado, dois envios juntos podem falhar à toa.

## Limites

- Nunca mude uma prova, um critério ou uma regra para esconder falha. Corrigir a execução da prova é diferente: explique no relatório.
- Não rode `avaliar_*.py`, modelos, rede ou serviços reais.
- Limites gerais: `CLAUDE.md`, a lista de parada e o manifesto. Esta Skill não dá permissão nova.

## Validação

- Contagem, pulados e falhas saem da execução, não da memória.

## Resultado esperado

Tabela com totais por suíte e a causa de cada falha.
