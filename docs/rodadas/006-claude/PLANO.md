# Plano da rodada 006, fixado antes do código

27/12/2026 · Claude · base `4ca373b` (PR 48) · ramo `claude/rodada-006`. Este arquivo entra num commit só dele, antes das mudanças.

## Escopo

1. **Conta no celular e no PC.** Sair ou trocar de conta durante uma sincronização.
2. **Primeiro uso do Ollama.** Proxy ruim, endereço ruim e SDK quebrado.
3. **Tarefa 12**, primeiro item livre do backlog: conversa longa no modo local, com aviso ao encurtar.
4. **Conferência no Windows** sem preparo manual: Python em árvore nova, navegador, cópia comum e barreira de vazamento.
5. **App no celular.** Atalhos do ícone para continuar a aula e revisar.
6. **TEIA opcional.** O leitor que falha avisa uma vez e se desliga.

Fora: 7 (decisão A), 8b (003 e 004 fora da main), digital, publicação, instalação, treino e medições.

## Estimativa

Julgamento, não estatística. 1, 2 e 6: 80% a 95%, defeitos localizados, dois precedentes (004 e 005). 3: 85% a 95%, faixa do backlog, sem
precedente direto. 4: 65% a 85%, a 005 falhou nisso. 5: 75% a 90%, já há dois atalhos. Impacto alto em 1 e 4, médio nos outros.

## Casos e resposta esperada

| Caso | Esperado |
|---|---|
| C1 Sair durante a leitura da cópia central | Nenhum envio depois da saída |
| C2 Sair durante o envio | Nada gravado como sincronizado |
| C3 Sair e entrar com outro código durante o envio | A conta nova sincroniza por si e nunca herda a versão da antiga |
| C4 Outra aba sai da conta durante a leitura | Nenhum envio desta aba |
| C5 Aba ultrapassada durante "Sincronizar agora" | O aviso não fica preso em "Sincronizando..." |
| O1 `ALL_PROXY` com esquema SOCKS sem suporte | O modo local funciona, o proxy é ignorado |
| O2 `HTTPS_PROXY` com esquema inválido | Igual |
| O3 `OLLAMA_HOST` malformado | Igual, com o endereço fixo 127.0.0.1 |
| O4 SDK que falha com erro que não é de importação | `ErroProvedor` claro nos cinco caminhos, sem erro interno |
| O5 Depois da importação | Variáveis do processo como estavam |
| J1 Parar e depois falha ao abrir o núcleo | Aviso de falha e fim, sem travar |
| J2 Parar duas vezes e fechar antes do núcleo | Freio dado, nenhum texto processado além do `parar` |
| T1 Leitor da TEIA falha | Um aviso, desligada, conversa segue, religar tenta de novo |
| M1 Conversa que cabe | Contexto igual byte a byte ao de antes |
| M2 Conversa longa no local | Até 8.000 caracteres, com aviso e papéis preservados |
| M3 Pergunta atual enorme | Nunca cortada |
| M4 Nuvem | Contexto igual byte a byte ao de antes |
| M5 Texto antigo que imita um título do contexto | Continua como dado, dentro da mensagem |
| M6 Memória | Mensagens guardadas não mudam |
| N1 Árvore nova sem `.venv` | Usa o Python da cópia principal e diz qual |
| N2 Sem Chromium de teste, com Chrome | Usa o Chrome em perfil temporário e informa |
| N3 Sem navegador nenhum | App aparece como NÃO RODOU, em segundos |
| A1 Atalho Continuar | Abre a etapa em estudo com um toque |
| A2 Atalho Revisar | Abre a revisão |
| A3 Endereço desconhecido | Tela inicial de sempre |
| A4 Unidade sem aula | Etapa sem botão de aula e sem erro |

**Meta.** Todos os casos certos, nenhuma prova anterior enfraquecida, nenhuma permissão, comando, gravação ou destino de rede novos.
