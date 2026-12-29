# QUANTUM · Rodada 011 · Codex · 28–29/12/2026

**Entrega:** Universidade 1.7 e Android 0.30 (30) em código. QUANTUM 1.8 e TEIA 1.0. Base b2a4d2e, PR 54 em rascunho, CI [508 aprovado](https://github.com/flaaugustosilva-cell/quantum/actions/runs/52403952201). O escopo e a estimativa estão no [plano](PLANO.md). O chat não expôs o seletor de modelo/esforço. A configuração GPT-6.2 Sol médio, com alto nos trechos indicados, ficou sem confirmação.

## Evolução e correções

- **A1.** Android continua com o mesmo pacote. Toque em **Atualizar** e confirme na tela do Android. Fechar o app ou cancelar não inicia instalação. O instalador continua exigindo versão maior e assinatura compatível. A tela permite voltar a tentar depois de cancelar uma sessão respondida em segundo plano.
- **A2.** [Guia das permissões](../../../android/LEIA-ME.md) com finalidade, momento e efeito de recusar. Agenda e microfone já pedem autorização na hora; o acesso de leitura de notificações e acessibilidade fica nas configurações. Saiu a permissão de atualização silenciosa.
- **A3.** Workflow separado compila e roda AtualizadorTest e TelaTest em JVM, incluindo as provas do “sim” falado e do pedido local da 009. Ele é limitado a mudanças Android ou acionamento manual. Sem etapa de montar ou assinar APK. O PC desta sessão não tem SDK/Gradle. A primeira execução do CI encontrou um runner sem sdkmanager; o workflow passou a preparar o SDK explicitamente.
- **U1.** A atividade M01.U03 procura a afirmação por uma referência no bloco b1. O teste inverte os pontos e verifica que a frase continua presente na aula e no cartão.
- **Universidade.** Em **Trilha → Primeira sessão**, percurso de 30 minutos para 4 de janeiro de 2027. Inclui três níveis do mesmo caso, correção sob demanda, acesso à M01.U03, teclado e português, inglês, mandarim e Libras. O [percurso de 2027](PERCURSO-2027.md) tem o primeiro mês, objetivos progressivos nos 12 módulos e uma rubrica de transferência. O catálogo tem muitas unidades sem aula redigida. A sessão e o plano permitem começar mesmo assim. Conteúdo novo segue para revisão do Flavio.
- **App web.** Ao lado do envio para o PC, informa antes do toque que pedidos para abrir programas, clicar ou ver a tela são feitos no próprio computador. A fila e a ponte conservam o contrato.
- **Imagens de navegador com perfil limpo, 390 × 850.** [Antes](imagens/antes.png), [depois](imagens/depois.png) e [sessão aberta](imagens/sessao.png). Para ler o roteiro de início, a 1.7 exige um toque a partir da Trilha. A 1.6 não trazia esse roteiro.

## Auditoria da 010

Escopo f8b9cc6f199725796a86e66d4931eb4247f70fc0 até 333bd73b5c121ae73070a3857934a83067400812 e impacto direto. A ponta b2a4d2e acrescenta a passagem. Houve leitura do diff e verificações puras com frases fictícias, sem modelo, captura, clique ou microfone.

| Gravidade | Local e reprodução | Impacto e correção sugerida |
|---|---|---|
| **Alto · A12.1** | voz.py, pessoal, e janela.py, enviar_falado e resultado fim. Com “Quais detalhes você guardou?” o interpretador retorna None e pessoal retorna False. A regra de leitura usa essa marca, sem inspecionar a origem do conteúdo da resposta. | Uma resposta da conversa livre pode recuperar contexto pessoal e ser lida em chamada de longe. A classificação e a rota foram verificadas; reprodução com dados reais ficou de fora. Só fale respostas de origem pública reconhecida em modo chamado. Fixe teste de retorno de memória fictícia e repetição, inclusive sem pronome possessivo. Não recomendar instalar ou integrar a parte de voz aberta. |
| **Médio · A12.2** | pedido_comum.py, entender/acao_de_tela, e fila_celular.py, pedido_valido. “Clique no gráfico para interpretar os dados” vira agir tarefa e é recusado na fila. “Abra o capítulo 3” e “Como se escreve exceção?” passaram como estudo. | Aula ou tutorial pode preparar um comando de tela no PC ou ser recusado no celular. Separe alvos de estudo e ordens dirigidas ao assistente. Preserve o segundo Enter e as aprovações e teste conjuntos de frases semelhantes. |

No caminho auditado, o PC recusa “Abra o Chrome” e “O que tem na tela?” vindos da fila. Para pedidos válidos, a fila mostra o texto e solicita o sim local. “Procura no Google o preço do arroz” gera proposta pesquisar e “Procure fotossíntese na Wikipédia” gera wikipedia. O caminho fixo pede consentimento antes da consulta. A rota de tarefa de tela usa o portão para enviar à ponte o objetivo e os nomes aprovados. O filtro de saída falada lê a marca do pedido, por isso o risco acima é distinto do portão de envio para a rede.

## Revisão independente

Uma revisão de leitura pelo subagente Codex da 011. Achado médio: sair enquanto o instalador aguardava confirmação e depois cancelar deixava a mesma tela impedida de procurar atualizações. Corrigido ao marcar a instalação antes de enfileirar o trabalho e reconciliar o estado ao voltar à tela, com teste de regressão. A revisão ocorreu em sequência com a implementação. Sem revisão adicional no Opus. Nenhum item já listado no manifesto mudou.

## Uma Universidade no mesmo endereço

Mantenha como destino o endereço público atual da Universidade e o mesmo escopo da PWA. Antes de convergir, faça uma cópia pela interface em cada origem que tenha progresso, local e web. Escolha a origem web como destino, restaure usando **Juntar**, examine a prévia e os conflitos, confira as últimas aulas, o histórico e os idiomas. Preserve os backups e o atalho local até conferir estes dados. Só então, com autorização, a frente PC pode alinhar **Estudar** com o destino único e o Flavio pode aposentar o atalho local. O app instalado recebe o novo código no endereço habitual depois da publicação aprovada. No Android, a atualização exige compatibilidade com a assinatura do pacote que já está no aparelho.

## Referências e metas

- A próxima evolução deve comparar orientação em passos, qualidade do feedback e correção de concepções erradas no mesmo conjunto de casos. A 1.7 entrega feedback preparado em três níveis. Meta para a próxima prática: apontar a próxima pergunta capaz de distinguir a hipótese alternativa, mostrar por que o raciocínio falhou e oferecer retomada offline. Referência: [Study Mode do ChatGPT](https://help.openai.com/en/articles/11780217-using-study-mode-in-chatgpt).
- Compare a proporção de afirmações que levam ao trecho certo da fonte e o que acontece quando a fonte é corrigida. Meta: todas as afirmações verificáveis do lote apontam para origem e versão, com a evidência anterior indicada no histórico do caso. Referência: [citações do NotebookLM](https://blog.google/innovation-and-ai/products/notebooklm-goes-global-support-for-websites-slides-fact-check/).
- **Para Gemini:** buscar candidatos mais avançados que os modelos atuais e montar comparação pareada de raciocínio, idiomas, uso de ferramentas, recusas, memória RAM, latência e custo. Partir de [MODELOS.md](../009-codex/MODELOS.md), separar lotes de ajuste e reservados e usar casos novos. Um candidato só entra se melhorar a tarefa definida dentro do orçamento e sem regressão de privacidade. A 011 não comparou nem adicionou modelos.

## Testes

- Windows, Python 3.14.8 e Node 26.15.1. O conferidor da base aprovou build, espelho, vazamento, TEIA e ponte. O clone local e o navegador padrão ficaram bloqueados no primeiro ambiente. A execução final e o CI estão registrados no PR e na passagem enviada ao Flavio.
- Chrome em perfil temporário: provas da M01.U03 e da primeira sessão passaram, inclusive 320/390/1280 px, teclado, modo offline e progresso fictício preservado. O novo aviso da fila usa o cenário P11 simulado. A captura é do app real em localhost.
- Comparação com a previsão: a prática, abertura de aula e correção em modo offline foram verificadas em navegador. A identidade, confirmação de atualização e TalkBack permanecem por conferir em Android físico. A expansão para todas as unidades continua em planejamento.

## Doze frentes

| Frente | Antes → agora | Evidência e próximo avanço |
|---|---|---|
| Autonomia | Atualização na saída → confirmação explícita | Testes TelaTest preparados. Provar em aparelho. |
| Velocidade | Sem medida | Medir tempo até a primeira atividade no celular. |
| Inteligência | Uma prévia de evidências → três níveis de análise | Comparar acerto e revisão em exemplos inéditos. |
| Armazenamento e RAM | App local → sem nova dependência | Medir tamanho e RAM em aparelho. |
| Funções e ferramentas | Trilha → roteiro datado, exercício e correção | Teste do navegador. Ampliar as unidades. |
| Teclado e mouse | Roteiro indisponível → uma abertura na Trilha | Teclado e dimensões verificados. Testar leitor de tela. |
| Programação | Sem mudança | Fora desta entrega. |
| Segurança | Atualização silenciosa possível → dois consentimentos | Manifesto, testes e revisão. A12.1 para a 012. |
| TEIA | Frente Gemini | Sem mudança. Encaminhamento registrado. |
| Universidade | Prévia pontual → sessão, primeiro mês e metas dos módulos | Primeiro caso revisável. Novas aulas dependem de expansão editorial. |
| Interface | Sem cartão de início → sessão visível | Imagens em perfis limpos. Confirmar em celular. |
| Integração entre aparelhos | Duas origens de estudo → plano com cópias e mescla | Fazer migração assistida com autorização e backups. |

## O que ainda depende exclusivamente do Flavio

- Revisar a primeira sessão e autorizar a publicação no endereço existente, depois de verificar as cópias de progresso das duas origens. Até lá, o [roteiro](PERCURSO-2027.md) permite começar em 4/1 com a Universidade atual.
- Definir quem assina os APKs e autorizar o teste no aparelho. Preservar o app do celular até comprovar a compatibilidade da assinatura.
- Autorizar eventual mudança do botão Estudar do PC após a migração. Dar início à rodada 012 para corrigir o risco na voz por chamada.
- Voltar o repositório para privado por volta de 1 de janeiro de 2027. Até lá, mantenha dados pessoais e credenciais fora dele.

**Voltar atrás:** conservar os atalhos e backups atuais. O código anterior está na base b2a4d2e. Nenhum aparelho ou site foi alterado nesta rodada.

## Retomada do Plano Mestre 7.0

**29/12/2026 · Codex.** Retomada documental da 011 em `codex/plano-7-independencia`, sem mudança de versão dos produtos. A configuração exata de modelo e esforço do Codex não pôde ser conferida no chat. Estimativa documental de 85%–95%, com impacto alto na capacidade de avaliar independência e um antecedente direto, a revisão da primeira rubrica. A matriz foi escrita para exigir provas específicas nas oito competências, preservar o nível inicial como não medido e comparar versões, transferência, autonomia, dependências e custo sob protocolo fixo. Nenhum nível foi atribuído.

- O Q011 abriu em `5a907c77a5bb52034e0fa373b5880af006b26bd9`, com cinco arquivos preparados. Todos os blobs preparados coincidem com os do commit remoto seguinte, `6968717aba116415ba5e8d78ef7d5a9bf8483764`. O índice original ficou preservado e o refinamento foi feito nos arquivos locais. A `main` remota conferida foi `431d050fecb0a47a756185f2d3661cecf08f1923`. O [PR #56](https://github.com/flaaugustosilva-cell/quantum/pull/56) está em rascunho sobre o [PR #55](https://github.com/flaaugustosilva-cell/quantum/pull/55), que depende da 010 (#54). O [CI do commit 6968717](https://github.com/flaaugustosilva-cell/quantum/actions/runs/52447553560) concluiu com sucesso.
- A revisão independente anterior do Codex não abriu achados altos ou críticos. O achado médio era usar tarefas de programação para classificar outras competências. A matriz de `docs/evolucao.md` trata esse achado. Atualizamos o SHA-256 do documento no manifesto com a normalização CRLF → LF. Portão, Guardião, testes, auditoria e verificadores continuam iguais.
- Evidência anterior sob restrição de ambiente: 4.260 testes, 4.167 aprovados, 19 pulados, 40 falhas e 34 erros. O `WinError 2` ocorreu também no `AF_PIPE` da biblioteca padrão segundo a investigação anterior. Na retomada, o `Listener` padrão abriu um pipe local descartável tanto fora do sandbox quanto no sandbox atual. A evidência aponta para uma condição do ambiente anterior, sem isolar sua causa. Os 29 testes de governança e rodadas passaram no Q011 com o manifesto atualizado. A conferência estática encontrou 72 descrições distintas, com os mesmos cortes para as oito competências.
- Repetição da suíte em Windows com Python 3.14.8, índice Git normal e temporário curto, sobre `6968717`: **4.260 testes, 4.249 aprovados, 10 pulados, 1 falha e 0 erros**, em 597 s. As falhas de pipe não reapareceram. A falha restante, preexistente e intermitente, foi `tests.test_item18_busca.TestBuscaNosArquivos.test_30_arquivos_de_30_kb_em_ate_3_segundos`, que mediu 3,57 s ante limite de 3 s. O caso passou isoladamente na referência e no refinamento. Encaminhamento ao Claude 012 se voltar a falhar: conferir a busca fictícia em Windows com pouca carga e preservar o limite enquanto investiga a origem da variação. O resultado agregado da referência segue reprovado.
- `ferramentas/conferir-tudo.ps1 -Publico <cópia local do app público>` aprovou a cópia do refinamento em Windows, Python 3.14.8 e Node 26.15.1. **5.088 testes, 5.072 aprovados, 16 pulados, 0 falhas e 0 erros.** QUANTUM 4.260 (10 pulados), TEIA 506 (6 pulados), App 240 em Chrome com perfil temporário e ponte 82. Build, espelho, barreira de vazamento e R1–R5 passaram. A suíte do QUANTUM passou em 329 s, incluindo a prova de busca que falhou na referência. Android em aparelho e medições I0–I8 ficaram fora.
- Após o conferidor, o Flavio concedeu autorização permanente aos agentes para implementar, publicar e instalar atualizações prontas. Também priorizou velocidade, inteligência, linguagem natural, ações no PC e no celular, audição, voz, segurança e proteção de dados sensíveis. A diretriz e a passagem registram como medir esses avanços e quem recebe cada frente. O conferidor completo acima antecede esses acréscimos documentais.
- A12.1 (alto, saída audível em chamada) e A12.2 (médio, intenção em contexto de ensino) continuam encaminhados ao Claude 012. O risco de voz mantém o bloqueio indicado acima. Preserve o portão, o freio, a privacidade e T28.
- O GitHub confirmou a visibilidade pública durante a retomada. O refinamento fica no Q011. O Opus em esforço alto ainda precisa revisar o diff. A revisão automática bloqueou o envio do diff inédito ao serviço externo e a autorização específica de Flavio foi solicitada. Commit novo, envio privado e CI do refinamento estão pendentes. O verificador exige árvore limpa e a frase pessoal do Flavio vinculada ao commit final. O PR da 011 e o PR do plano ainda estão empilhados.

Para comparar o refinamento com o conteúdo já enviado, use `git diff` no Q011. A referência anterior ao plano está em `5a907c7` e a primeira versão do plano em `6968717`. Para repetir a validação, use uma cópia com índice Git normal, Python 3.14.8 e `TEMP` e `TMP` curtos, e rode `python -m unittest discover -s tests -t . -v`. Na próxima rodada, priorize os riscos do PC e prepare a linha de base do plano com casos fictícios. As doze frentes da 011 continuam na tabela acima. A retomada acrescentou os critérios e a passagem, sem nova entrega visual ou medição de produto.

Nesta retomada, aprendizado, acertos autônomos, redução de dependência, níveis e ganhos comparativos do QUANTUM ficaram **não medidos**. A matriz e o protocolo são os recursos reutilizáveis. Compare, na 012, o tempo manual para preparar e avaliar lotes equivalentes e registre a primeira reutilização. A principal limitação para atribuir níveis é a ausência dos lotes reservados avaliados.
