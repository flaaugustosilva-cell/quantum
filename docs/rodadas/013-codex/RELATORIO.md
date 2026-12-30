# Rodada 013 · Codex · Universidade e apps · 29/12/2026

Universidade **1.8**, Android **0.31** (31), QUANTUM **1.9** e TEIA **1.0**. Ramo `codex/rodada-013`, árvore `Q013`. Base local conferida `ed63887f232351a24870f30cccb542dc2585d946`. Codex, com configuração efetiva de esforço indisponível no chat. Revisão independente Codex só por leitura.

## Atualização e recuperação

- **Android, aviso de versão.** Antes, a busca automática ficava silenciosa ao encontrar versão nova sem a permissão do instalador. Agora, mostra um aviso temporário com o caminho dos Ajustes, sem tirar o usuário da tela atual. Para liberar a fonte e instalar, ainda é necessário tocar no app e confirmar no Android.
- **Android, resposta que não chega.** A busca volta a ficar disponível depois de dois minutos sem retorno do instalador. O prazo começa quando a sessão é entregue. O resultado é associado à sessão, e um retorno atrasado não toma o lugar de outra tentativa. Após o processo fechar, só se recupera uma confirmação recente de sessão vigente do próprio pacote, para apresentar o cartão de confirmação. A instalação continua no mesmo pacote e exige versão maior, assinatura compatível e confirmação do Android.
- **Universidade, Trilha.** Até 4 de janeiro o convite permanece no topo. A partir de 5 de janeiro, a Trilha volta a destacar a retomada. O atalho **Recuperar progresso de uma cópia** abre o arquivo direto da Trilha. Continua usando a prévia de mescla, cópia prévia e reversão existentes. Se os dados já tiverem sido recuperados quando o usuário confirmar, a prévia se atualiza sem outra gravação. O app usa o mesmo endereço, escopo do service worker, chaves e IDs.
- **Voz no Android.** Na chamada, só hora, bateria e resultado de conta produzidos localmente são elegíveis para áudio. Pergunta livre com a tela bloqueada espera desbloquear, com aviso fixo e sem expor o pedido na tela bloqueada. Na tela principal, a pergunta de quem chamou precisa do toque antes de ir à IA e a resposta fica na tela, inclusive quando chega depois de uma mudança de modo. A chamada também recusa releitura de conteúdo anterior por “repita”. O teste Robolectric usa reconhecimento e TTS substitutos, com conteúdo fictício. Sua execução ficou pendente.
- **Fila web.** O botão do computador permite cancelar antes do POST. A volta da rede não dispara o pedido. Se a ponte puder ter recebido sem devolver recibo, o app preserva o texto, pede conferência no PC e impede novo POST do mesmo texto com aquela página aberta. Após recarga ou em outra aba, a proteção em memória deixa de valer. A garantia ponta a ponta requer identidade estável confirmada pela ponte. Perda do recibo de exclusão do lado PC também pode fazer um pedido tratado reaparecer, ainda sujeito a um novo “sim”. A ponte e a fila do PC são compartilhadas. Encaminhar alterações nelas ao Flavio.

Estimativa antes de editar: 75–90% para atualização e progresso, impacto alto em retomada de estudo (poucos casos de teste em aparelho). Aceite local: preservar registros no mesmo app, restaurar a cópia por mescla, tornar o aviso visível, recuperar a busca após retorno ausente, exigir origem conhecida para áudio e impedir reenvio automático. Código, build e regressões dirigidas entregues. Aceite no navegador e no dispositivo pendente.

## Auditoria das atualizações da 012

Comparação `6968717..ed63887`. Foco em `pedido_comum.py`, `canal.py`, `caminho_modelo.py`, `chamada_voz.py`, `main.py` e `janela.py`. A 012 introduz marcação de saídas públicas pelo produtor, tira fatos e conversa do contexto elegível para leitura de longe e limita a repetição na janela. O contrato local da fila usa `pedido_comum.acao_de_tela`. O Android não recebia a marcação da 012.

| Gravidade | Evidência | Impacto e correção sugerida ao Claude |
|---|---|---|
| Média | `pedido_comum._DIDATICA` deixa passar “Clique no gráfico para interpretar os dados e toque em Enviar”. Na ponta local a fila aceita a frase como conversa. “Clique no gráfico” e a frase com “e abra o e-mail” são recusadas. | Uma ordem mista escapa da recusa de tela da fila. O caminho observado é conversa, com o “sim” ainda obrigatório no PC. Separe a instrução didática do comando coordenado por “e”, usando a lista de verbos já reconhecidos. Preserve a aula canônica. |
| Média · já relatada na 012 | A revisão anterior apontou alcance indireto de `ctypes` e codificação na auditoria do PC. O ramo separado `claude/auditoria-ctypes-codificacao` está em `22399af`. | A base da 013 antecede esse trabalho. Encaminhar ao Claude a revisão e integração separadas. |

A revisão independente da 013 não apontou crítico ou alto. Achou o limite de deduplicação entre páginas, a perda de confirmação após morte do processo, dois testes do Android afetados pela identificação de sessão e o efeito colateral do aviso na conversa. Corrigi o tratamento de sessão e os testes, usei um aviso que não muda a conversa e deixei a lacuna entre sessões explícita. A revisão cobriu o diff por leitura, sem nova rodada após os ajustes.

## Testes e limites

| Prova no Windows | Resultado |
|---|---|
| `node --test "universidade/testes/unidade/*.test.js"`, com `PYTHON` apontando para a venv existente | 101/101. Inclui backup antigo, dados conflitantes, reabertura após falha e verificação do cache. A tentativa inicial sem a variável falhou nos 9 testes que invocam Python. |
| `npm test` em ponte | 82 descobertos, 81 passaram, 1 pulado. Ponte e serviços simulados. |
| Auditoria de código R1–R5 | Sem achados na Q013. A rotina deixou R3 não verificada por causa do índice compartilhado. Numa cópia conferida com índice próprio, a rotina terminou com MemoryError. |
| Fila web, manipulador real em VM Node com transporte falso | 7/7. Cancelar, ficar offline, perder recibo, bloquear repetição na página, receber recusa explícita, receber recibo e preservar outro rascunho. |
| Build duas vezes e `ferramentas/espelho_universidade.py conferir` | Mesmo SHA-256 de index.html e sw.js nas duas execuções. Espelho 0 problemas e 73 mudanças aguardando publicação. |
| `python -m unittest tests.test_p11_fila_celular tests.test_012_voz_origem.TestAulaNaoEOrdem` e `tests.test_rodadas` | 20/20 na fila e classificação. 5/5 na passagem. |
| Suíte dirigida de fila e espelho em uma primeira execução | 42 passaram. A suíte do espelho entrou por engano e usou as pastas `dados/` e o arquivo `.env` que seus próprios testes criam em diretórios temporários. Eram fixtures da suíte. Nenhum arquivo pessoal foi lido. A execução seguinte excluiu essa suíte. |

Escrevi casos adicionais para Playwright e Android. Playwright não estava disponível e Android ficou sem JDK/SDK/Gradle compatíveis para executar a suíte. Nenhuma dependência foi instalada. Não foram feitos teste físico, medição de voz ou captura de tela. A diferença visual está descrita pela remoção do cartão após a data, pelo atalho de recuperação e pelo aviso temporário. A suíte Python integral e o conferidor agregado ficaram fora porque incluem rotinas que acessam caminhos vedados, inclusive fixtures. O CI da 013 não foi disparado.

## Doze frentes

| Frente | Resultado e evidência | Próximo avanço |
|---|---|---|
| Autonomia | A fila exige decisão no PC. Cenários simulados de cancelamento e de retorno. | Confirmar perda do recibo de exclusão. |
| Velocidade | Sem medição de latência. | Comparar mediana e p95 no mesmo aparelho. |
| Inteligência | A aula canônica passa e a ordem curta é recusada. Uma frase coordenada é achado da 012. | Provar com um lote inédito de intenções mistas. |
| Armazenamento e RAM | Sem medição. | Medir pico durante a restauração. |
| Funções e ferramentas | Aviso do instalador, recuperação de sessão e acesso direto ao backup. | Atualizar sobre o APK existente e observar o resultado quando o Android não responde. |
| Teclado e mouse | Recuperação começa na Trilha em um toque. Digitar `fila` e confirmar no PC continuam necessários. | Contar etapas no aparelho. |
| Programação | Código do app e cobertura de regressão; competência própria sem medição. | Executar ensaio reservado com orçamento fixo. |
| Segurança | Origem elegível restrita a produtores locais na chamada. Casos fictícios escritos, Android pendente. | Rodar Robolectric e conferir em aparelho com autorização separada. |
| TEIA | Sem trabalho nesta frente. | Manter o marco do Gemini. |
| Universidade | Atalho direto e comparação de integridade no Node. | Conferir migração e retomada offline em Playwright. |
| Interface | Trilha muda após 4/1 e Android avisa sem sair da tela. | Capturar antes e depois e verificar TalkBack em aparelho. |
| Integração entre aparelhos | Fila sem reenvio na página após recibo perdido. | Decidir idempotência entre sessões na ponte. |

## Seis respostas do Plano 7.0

1. Aprendizado não medido. Os casos educacionais públicos foram definidos na [linha de base](LINHA-DE-BASE.md).
2. Autonomia não medida. A prova dirigida conferiu 2/2 no par canônico aula/ordem curta e 7/7 no envio simulado da página. Esses exemplos são abertos.
3. Dependência externa não medida. A recuperação por arquivo executa localmente. A fila continua dependente da ponte e da confirmação no PC.
4. Desenvolvimento próprio e nível geral não medidos, antes e depois. A 012 e a 013 não executaram os lotes reservados.
5. A 014 pode reutilizar os casos educacionais, a ponte falsa e o modelo falso da 012. Registre minutos de adaptação e número de casos reaproveitados contra uma preparação equivalente do zero.
6. A comparação do parser e a reprodução do caso misto estão na auditoria. A perda funcional é a resposta audível de IA na chamada Android. Ainda faltam resultados nos dispositivos, deduplicação entre páginas e lotes reservados.

## Passagem

Concluí a entrega local na Q013 e preservei o escopo da frente do Claude e da TEIA. A abertura encontrou a 012 só local. Durante a 013, o ramo remoto apareceu no PR #57, em `85163b8`. A comparação confirmou um commit exclusivamente documental acima de `ed63887`. Mantive a base local de partida. O repositório ainda estava público na última consulta. Os quatro PRs estão em rascunho, com CI verde nas respectivas pontas consultadas, e não validam a 013. [PR 57](https://github.com/flaaugustosilva-cell/quantum/pull/57), [CI 513](https://github.com/flaaugustosilva-cell/quantum/actions/runs/52607965331), [PR 56](https://github.com/flaaugustosilva-cell/quantum/pull/56), [PR 55](https://github.com/flaaugustosilva-cell/quantum/pull/55), [PR 54](https://github.com/flaaugustosilva-cell/quantum/pull/54).

Quando houver dependências de teste já disponíveis, execute os testes do app e o workflow Android no commit autorizado, antes de publicar. No aparelho fictício, simule as versões no endereço habitual e confira os cinco registros, uma revisão e a retomada offline. Restaure por **Juntar** e confira a prévia e as cópias preservadas. Para voltar o código da 013 atrás, use a base `ed63887` em árvore separada. No Android, a reversão por APK anterior precisa de plano próprio, pois o atualizador exige versão crescente. No app web, preserve o endereço e a cópia exportada.

Pendências do Flavio: privacidade do repositório, frase do verificador, assinatura compatível do Android e decisão sobre a fila compartilhada. A 1.8 instalada no PC ainda tem o risco de leitura de contexto na chamada descrito na 012. Sem push, PR, instalação ou publicação da 013. [Prompt completo do Claude 014](PROMPT-CLAUDE.md).
