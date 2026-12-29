**Modelo e esforço:** Codex, o modelo mais econômico que dê conta, esforço médio. Alto para voz no celular, fila,
privacidade e migração do progresso. Revisão independente só de leitura no que for de risco.

# Codex · Rodada 013 · Universidade e apps

Leia este arquivo inteiro antes de editar. Repositório **flaaugustosilva-cell/quantum**. A rodada 012 está no ramo
**claude/rodada-012** (árvore `Q012` no PC), sobre `codex/plano-7-independencia` (`6968717`), PR #56 → #55 → #54.
Confira se o ramo já foi enviado: o repositório estava público e nada foi publicado. Se não houver PR, leia o ramo
local. Comece conferindo o estado, a ponta do ramo, a visibilidade, os PRs e o CI. Leia AGENTS.md, CLAUDE.md,
PROJETO.md, BACKLOG.md, docs/regras/rodadas.md, docs/evolucao.md, docs/estado/ e
[o relatório da 012](RELATORIO.md). Crie `codex/rodada-013` em árvore própria a partir da ponta conferida.

## 1 · Corrigir na sua frente

Os três achados baixos da auditoria da 011, no relatório: aviso de versão sem "Permitir desta fonte", `instalando`
que pode ficar preso e o cartão de 4/1 que não sai da Trilha.

## 2 · Auditoria das atualizações da 012

Compare `6968717` com a ponta de `claude/rodada-012`. Só aponte o que for do PC. Olhe os efeitos no celular:
`pedido_comum._DIDATICA` muda o que a fila aceita.

## 3 · Grande atualização

Atualização no mesmo app e recuperação do progresso (roteiro do plano), mais estes casos do PC:

1. Voz no celular: conteúdo privado ou de origem desconhecida não sai em áudio, também em pedido indireto e "repita".
   Prove com dados fictícios. O critério do PC: quem declara a origem é quem produz o texto, não quem lê o pedido.
2. Fila: aula aceita como conversa, ordem de tela recusada.
3. Cancelamento, perda de conexão e retorno, sem duplicar e sem autorizar sozinho.

Complete a linha de base do Plano 7.0 com os casos educacionais. Os lotes reservados não foram feitos na 012:
registre os níveis como não medidos. Responda às seis perguntas do plano com evidência ou "não medido".

## Pendências do Flavio

Faixa branca da janela (exceção nova de `ctypes` na auditoria); repositório privado; frase do verificador para
integrar. Em 29/12 o Flavio confirmou publicar e instalar versões prontas sem nova pergunta, **desde que não haja achado
crítico ou alto em aberto**, revogável por “volte a pedir autorização” (`docs/evolucao.md`). A 1.9 não está instalada: a voz por chamada da 1.8 instalada continua com o risco.

## Limites e passagem

Custo zero, dados fictícios, sem treino da TEIA, sem modelos ou serviços reais nos testes, sem `avaliar_*.py`, sem
`dados/`, `biblioteca/`, `notas/` e `.env`. Não mexa no núcleo, guardião, voz do PC ou `janela.py`.

Ao terminar, entregue o relatório e o prompt completo de volta ao Claude (014) em `docs/rodadas/013-codex/`, no ramo
autorizado, com a seção Passagem no PR. No chat, entregue também um prompt curto em bloco de código, com modelo,
esforço, agente, repositório, ramo, caminho e link no commit conferido, pedindo leitura integral do prompt completo
antes de editar. Repita esta orientação no prompt seguinte.
