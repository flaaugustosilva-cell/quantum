# quantum-testar

## Objetivo

Saber o que passa, o que falha e por quê, sem esconder nada.

## Quando usar

Rodar, interpretar ou corrigir os testes do QUANTUM, da TEIA, da Universidade e da ponte.

## Procedimento

1. Confira primeiro `Get-Command npm -CommandType Application` e o Python da própria cópia. Em uma árvore de trabalho nova, o ambiente virtual não vem do Git: o conferidor usa o da cópia principal e diz qual. Ele também abre e fecha o navegador antes dos testes do App. Sem o Chromium de teste, usa o Chrome ou o Edge do PC em perfil temporário e informa. Sem nenhum, o App aparece como NÃO RODOU: use quantum-instalar antes de baixar qualquer coisa.
2. No Windows, `ferramentas\conferir-tudo.ps1` roda tudo e mostra a tabela, com auditoria R1–R5, build e barreira de vazamento. Abaixo de 3 GB livres os arquivos de teste do App rodam um por vez. A ponte usa o mesmo navegador da Universidade. Falha ao abrir o navegador deve encerrar o servidor de teste e reprovar a execução. Numa árvore de trabalho do Git, a suíte roda numa cópia fiel em TEMP, porque a auditoria precisa do índice comum.
3. Durante o trabalho, rode só os módulos tocados: `python -m unittest tests.test_x`.
4. Falhou? Rode o mesmo teste no commit de partida. Separe defeito antigo, regressão e problema do ambiente.
5. Só no Windows? Suspeite de codificação (`encoding="utf-8"`), fim de linha, caminho `C:\` e do nome `python3`.
6. Rode a ponte sozinha (o conferidor já faz isso): com o PC ocupado, dois envios juntos podem falhar à toa.

## Limites

- Nunca mude uma prova, um critério ou uma regra para esconder falha. Corrigir a execução da prova é diferente: explique no relatório.
- Não rode `avaliar_*.py`, modelos, rede ou serviços reais.
- Limites gerais: `CLAUDE.md`, a lista de parada e o manifesto. Esta Skill não dá permissão nova.

## Validação

- Contagem, pulados e falhas saem da execução, não da memória.

## Resultado esperado

Tabela com totais por suíte e a causa de cada falha.
