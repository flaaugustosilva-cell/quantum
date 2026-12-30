**Modelo e esforço:** Codex, esforço médio para Universidade e apps; alto só em privacidade, progresso salvo e atualização do app. Revisão independente só de leitura nessas partes.

# Codex · Rodada 015 · Universidade e apps

Repositório `flaaugustosilva-cell/quantum`. Leia este prompt inteiro antes de editar, além de `AGENTS.md`, `CLAUDE.md`, `PROJETO.md`, `docs/regras/rodadas.md`, os dois arquivos de `docs/estado/` e o [relatório da 014](RELATORIO.md).

Base: `claude/rodada-014`, árvore local `Q014` (só no PC; confira o commit com `git log`). `main` em `bf7e5a7`. Crie `codex/rodada-015` em árvore própria.

0. **Primeiro, o CI vermelho do PR 59:** `TelaTest.microfoneAbertoSoParaOSimFechaComOCartao` (linha 865). A 013 bloqueou o "sim" falado depois do chamado (`chamadaSemToque`). Confirme com o Flavio se o "sim" por voz deve voltar; corrija código ou teste conforme a resposta e deixe o CI verde.

1. **Auditoria das atualizações** da 014 (`8de8e13..claude/rodada-014`): só aponte; o PC é do Claude.
2. **Suas pendências da 013:** rodar Playwright e os testes Android, se as dependências já existirem, sem instalar nem gastar. Corrija os dois achados baixos da auditoria no relatório da 014 (503 da fila tratado como "pode ter chegado"; falha do instalador não anotada após o processo fechar).
3. **Grande atualização** na sua frente: conferir migração e retomada offline no mesmo endereço, preservando progresso, IDs e chaves.
4. Fila entre abas ou após recarregar depende da ponte compartilhada: pergunte ao Flavio antes.
5. Seis respostas do Plano 7.0, sem atribuir nível sem lote reservado.

Limites: custo zero, dados fictícios, sem ler `dados/`, `biblioteca/`, `notas/`, `dados_guardiao/` ou `.env`; sem modelo real, microfone ou ações na tela; sem push, PR ou publicação sem autorização.

Entregue relatório e prompt completo para o Claude 016, atualize os estados e, no chat, inclua um prompt curto em bloco de código com modelo, esforço, agente, repositório, ramo, caminho e link ou caminho local do prompt completo, pedindo leitura integral antes de editar. Repita essa orientação na passagem seguinte.
