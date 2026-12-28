# QUANTUM · Rodada 009 · Codex · 28/12/2026

## Resultado
Rascunho em codex/rodada-009 sobre claude/rodada-008, 68348a6 (PR 52). Main 431d050. As versões em desenvolvimento são QUANTUM 1.7, Universidade 1.6 e Android 0.29 (29). TEIA permanece 1.0, pesquisa congelada em v134. Não há integração na main nem implantação. Codex baseado em GPT-6. Solicitados modelo mais capaz e esforço máximo, sem controle de seleção ou comprovação do nível nesta sessão.

A prioridade foi entender pedidos cotidianos e reduzir passos. O PC responde hora e data localmente, dispõe de fala opcional e reconhece propostas para a janela escolhida. “Abra o Chrome e escreva…” orienta a abrir e escolher a janela, evitando atingir outra. Abertura automática de programas e persistência da escuta seguem fora. No celular “desligue o modo de chamada por voz” prepara a confirmação local. “Liberar todos os apps” explica a escolha individual. A resposta falada da 0.28 entrou no código. Nada disso foi validado em celular.

## Auditoria das atualizações
Comparei d680925..68348a6 e os impactos da 009. Os PRs 18, 28, 50 e 52 estavam abertos em rascunho. Verifiquei as pontas remotas e consultei docs/passagem_009_voz_pc.md. O Android de e36e236 e o de 3da71e1 são idênticos por diff de android/. O primeiro é pai de 38d8fd2. Trouxe a árvore Android desta última revisão e os três documentos específicos, preservando o núcleo da 008. Mantive os arquivos de voz compatíveis de 74ed1cf. Não importei o atalho de autorização desse ramo, que incluía o envio de nomes à IA. O histórico original continua nos ramos de origem. Não transferi contas, permissões, chaves nem código de uma conversa para a main.

Na 008, comandos.py excluiu ensaio de sugestões. A ficha e o despacho continuam cobertos por tests/test_rodada008.py. O cartão rejeita “6.000”, aceita a correção e mantém o foco. O ensaio conserva histórico por versão. O teste de cobertura detectou a incompatibilidade da subpasta ferramentas/hello/ criada na primeira tentativa da 009. A pedido do Flavio substituí o protótipo C# por ferramentas/confirmacao-hello.ps1, analisável pela R5. O adaptador expõe funções de criação, conferência administrativa em memória e assinatura. Não foi chamado com o serviço real. Não mexi nas regras R1–R5 nem na lista de gravações.

|Gravidade e local|Reprodução, causa e impacto|Correção, prova e limite|
|---|---|---|
|Médio · revisao_fontes.Memoria._ordem|Com orçamento zero o localizador ainda recebia todos os textos. Índices repetidos de um iterador podiam nunca terminar.|Não chama com orçamento insuficiente, limita a iteração. Teste Fontes. Não limita o tempo interno do provedor.|
|Médio · revisao_fontes._concluir|Duas fontes com a mesma razão em ordem inversa mudavam a conta exibida e podiam alterar o histórico.|Ordenação estável antes de explicar, testes de ordem e correção em cadeia. Evita ambiguidade avô/avó por abstenção. Gramática ainda limitada.|
|Médio · lote reservado R11|Uma ressalva em frase seguinte passou pelo vocabulário limitado. Saiu número sem base confiável.|Resultado negativo preservado, sem ajuste nesses casos. Usar outro lote e uma gramática positiva em pesquisa futura.|
|Baixo · TelaGuardiao.respondido e VigiaGuardiao|Novo pedido durante envio ficava sem aviso. Concorrência também podia retirar o pedido novo.|Reler ao responder e antes de fechar, sincronizar chegada e remoção. Pendente teste com serviço e dois pedidos.|
|Observação · PR 50|[Execução 52190250461](https://github.com/flaaugustosilva-cell/quantum/actions/runs/52190250461) falhou nos jobs 161388029333 e 161388029660 (Universidade e QUANTUM). Sem etapas disponíveis, logs 404 BlobNotFound.|Causa não determinada. Esse fluxo não compila o APK. Não atribuir a falha ao código Java nem à cobrança sem evidência.|

Pillow continua 13.0.0. O [aviso mantido](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9) inclui até 13.0.0. O [outro registro](https://github.com/advisories/GHSA-fmhg-jj2c-g77v) foi retirado por duplicidade. Trata-se de estouro em divisão ou resto de inteiros em ImageMath. Não confirmei correspondência com os dois alertas privados do Dependabot nem uma distribuição corretiva compatível. O aviso mantido não listava versão corrigida e o [PyPI](https://pypi.org/project/pillow/) lista Python 3.14. Sem mudança no lock.

## Revisão independente de leitura
Um subagente Codex, sem execução, encontrou dois altos e cinco médios. O parecer é sobre o código antes das correções. Revisão Opus e validação física continuam pendentes.

|Gravidade|Risco detectado|Tratamento e como conferir|
|---|---|---|
|Alto · voz.destino|“tela” podia capturar antes da aprovação. “agir” e “desfazer” também podiam entrar diretamente.|Exigir clique para esses comandos e ações em linguagem comum nos dois caminhos de envio. TestDestino e TestNoNucleo.|
|Alto · TelaAssistente.aceitarSim|Motor ausente, mudo ou com erro podia armar o “sim” antes da leitura.|Decisão de Flavio na 009. Só onDone da leitura correspondente habilita resposta, com cartão e tela reconferidos. Erro, interrupção ou timeout deixam o toque. Teste semLeituraDoCartaoSoToque escrito, não executado.|
|Médio · Hello|Código desaparecia ao assinar, falha de preparação podia tirar os botões.|Código permanece durante a operação. Falhas deixam manual. Testes ViaPC.|
|Médio · TelaVoz.aberto|Pedido local com tela bloqueada podia ir à IA.|Encaminhar para desbloqueio. Teste pedidosLocaisNaoVaoParaPerguntasAbertas ainda sem execução.|
|Médio · pedido_comum|Pedido composto de abertura podia agir na janela anterior.|Orientar sem despachar. TestNoNucleo.|
|Médio · VigiaGuardiao|Troca do pedido concorria com a remoção.|Mesmo monitor para acesso, chegada e remoção. Validar em aparelho.|
|Médio · janela.py|Duas frases sobre texto digitado podiam substituir o rascunho.|Separar texto misto da frase puramente falada e manter atraso contra Enter. Teste com duas falas.|

## Segurança e autorização
Flavio decidiu que só os passos reversíveis exibidos antes podem compartilhar uma aprovação. PLANO_UNICO é falso. O protótipo em tarefa_tela.py agrupa somente botões numéricos e operações simples reconhecidas. Os demais passos, inclusive apagar, enviar, publicar, instalar, salvar, compartilhar dados e mudar permissões ficam separados ou bloqueados. Mudou a página ou acabou o plano, parar. O envio de nomes para planejamento continua separado. A frase e o portão atuais continuam obrigatórios. Não concede delegação nem economiza uma confirmação frente a todo fluxo da 008, que já agrupava alguns passos.

Windows Hello (digital ou PIN) continua desligado por padrão. A janela do Guardião cria desafio com texto visível, rótulo, passos, nonce e prazo de 120 s. Código curto de conferência. A [assinatura do Windows Hello](https://learn.microsoft.com/windows/uwp/security/microsoft-passport) é verificada pelo Guardião com a chave pública previamente fixada. O rótulo de êxito é “confirmado pelo Windows Hello (digital ou PIN)”. O protocolo não atesta o fator específico. O pedido do Terminal é comum às vias PC, celular e manual. Uma trava escolhe a primeira resposta válida. A recusa, o freio e a falha de auditoria não autorizam. A via do celular mantém o protocolo anterior e reconfere o prazo após a auditoria. As duas vias têm desafios próprios. Nenhum dado biométrico passa pelo código.

A simulação injeta assinador, auditoria e chave efêmera. Sem transporte instalado entre as contas, sem cadastro persistente, sem distribuição de cryptography no ambiente isolado, sem Goodix validado e sem ativação. Não confiar em um booleano vindo da sessão comum. Antes de habilitar, testar o vínculo administrativo, revogação, assinatura do desafio exato, mudança de janela, código divergente, teclado simulado, sensor ocupado, cancelamento, perda da ponte e tampa fechada. A tela do Windows não exibe o pedido inteiro. O código curto auxilia conferência e não substitui assinatura ou leitura.

## Aprendizagem e comparação
Na M01.U03, bloco 1, o cartão usa uma afirmação do conteúdo real e um exemplo fictício. O estudante vê a conclusão anterior superada e confere o que permanece igual. F1 corrigida mantém 20 s, passa de 120 para 100 m e de 6 para 5 m/s. A pergunta de duração no PC lê o intervalo e converte unidades. Não há transferência de nota nem sincronização de permissões. A integração é pelo exemplo e testes, sem serviço Python no navegador.

[Antes](antes.png) · [Depois](depois.png) · [Plano](PLANO.md) · [Comparação e metas](MODELOS.md)

No lote reservado de autoria própria, 11/12, com uma resposta indevida. Não é avaliação independente. O ponteiro ideal e a falha do localizador preservam as respostas nesse lote de fonte única. No roteiro de seis perguntas da 008 a TEIA aponta um trecho e não melhora o número de conclusões. Nenhum ganho novo medido. Não treinei nem promovi o índice experimental ou nova versão científica.

## Doze frentes
|Frente|Situação e limitação anteriores|Mudança e evidência|Limite e próximo passo|
|---|---|---|---|
|Autonomia|Lotes sem opção estrita|Integração simulada agrupa dois cliques e recusa salvar|Desligado. Verificar nomes e contextos.|
|Velocidade|Tempo de busca instável|Sem mexer em limiares|Medir isolado com Flavio.|
|Inteligência|Uma grandeza|Duração e abstenção em casos ambíguos, 11/12|Refutação falhou. Avaliar novo lote.|
|Disco e RAM|Pouca RAM livre|Suítes sequenciais, voz opcional|Pesos de voz ocupam espaço. Pico do produto não medido.|
|Ferramentas|Comandos exatos|Hora e data por regras locais|Abertura de programas adiada.|
|Teclado e mouse|Só digitação|Entrada por voz simulada e Enter na aula|Testar com microfone após permissão.|
|Programação|Sem comparação padronizada|Comparador reproduzível em testes|Não mede geração de código. Criar casos próprios.|
|Segurança|Confirmação manual e celular|Desafio ligado à pergunta e teste de disputa|Sem transporte validado. Revisão antes de usar.|
|TEIA|1 ponteiro em 6|Regras separadas de sugestões|Sem avanço de qualidade demonstrado. Ampliar fontes.|
|Universidade|Prévia isolada|Caderno M01.U03, imagem e teste|Exemplo fictício. M03.U08 aguarda revisão.|
|Interface|Correção fora da aula|Cartão de distância e tempo|TalkBack e ampliação reais pendentes.|
|Continuidade|Android em ramos divergentes|Base comum e correção do aviso|Sem APK. Validar bateria, bloqueio e segunda chamada.|

O ciclo cognitivo aproveita a memória de fontes para recordar e o portão para decidir. Atenção por orçamento, percepção e expressão por voz, aprendizagem em memória, limites de recursos no conferidor e laboratório por comparação. Não há novo mecanismo de consolidação, serviço em repouso ou aprendizagem persistente.

## Testes e reprodução
No Windows, usar ferramentas/conferir-tudo.ps1 -SoAmbiente e depois ferramentas/conferir-tudo.ps1. Para conferir o recorte, python -m unittest tests.test_rodada009 tests.test_comparacao009 tests.test_rodada008 tests.test_rodada008_teia. Não usar avaliar_*.py.
O Windows PowerShell 5.1 analisou o novo adaptador e conferi seu cálculo de SHA-256 com vetor público fixo. Sem chamada ao sensor. Primeira execução da voz, 215 testes, falharam três verificações de arquivos ausentes. Instalador e documentação recuperados sem execução. Depois passaram 33 direcionados, outro conjunto de 39 e dois de integração de plano, com sobreposição. Primeira execução agregada teve quatro falhas do núcleo, três de cobertura e uma de resumo desatualizado. O aviso de zero ocorrências não bastava para comprovar cobertura. A primeira execução também não encontrou npm.cmd para a ponte. Na segunda usei o Node 26.15.1 instalado, com PATH alterado só no processo.

## Estado dos aparelhos e reversão
Pasta QUANTUM-1.5 conferida no ramo da 008, 68348a6, QUANTUM 1.6 e Universidade 1.5. Nada instalado pela 009, nenhum atalho ou dado migrado. Para testar depois da aprovação, usar “que horas são?”, “ensaio fontes” e M01.U03 no caderno. A versão instalada continua disponível, sem necessidade de rollback. Para voltar na árvore de desenvolvimento, preservar o ramo da 009 e usar a 008. Android 0.27 informado por Flavio, sem consulta física. Não há Java, SDK, Gradle ou adb encontrados. Não compilei, assinei, publiquei, abri ou instalei o APK. Sem novas permissões ou implantação da ponte.

## O que ainda depende exclusivamente do Flavio
- Autorizar integração depois da revisão e do verificador, digitar a frase do commit final e aprovar instalação e publicação separadamente.
- Decidir quem assina e publica o APK. Preservar a chave fora dos repositórios e validar a assinatura anterior antes de atualizar.
- Estar presente nos testes de microfone, Windows Hello, bloqueio, bateria, chamadas sucessivas, recusa, acessibilidade e uso no aparelho.
- Autorizar e realizar medições reais e comparações de modelos. A tarefa 7 ainda depende da decisão A. 8b H1 ainda depende de 003 e 004 na main.
- M03.U08, publicação da Universidade, implantação da ponte, decisões de parada e nova versão científica continuam pendentes.

## Conferência final e comparação
A segunda execução passou na auditoria, App, TEIA e ponte. Uma falha no núcleo identificou uma importação indevida de pedido_comum por voz.py. Separei a interpretação na janela e preservei o teste de isolamento sem ampliar sua lista. Passaram 31 testes dirigidos. A terceira execução integral terminou com código zero. Windows, Python 3.14.8, Node 26.15.1, Chrome em perfil temporário, 0,2 GB livres de RAM ao iniciar. A busca que excedeu o tempo na 008 passou sem mudar o critério.

|Suíte|007 encontrados|008 encontrados|009 encontrados|009 passaram|Pulados|Falhas|
|---|---:|---:|---:|---:|---:|---:|
|QUANTUM|4046|4064|4183|4173|10|0|
|TEIA|505|506|506|500|6|0|
|Universidade|237|238|239|239|0|0|
|Ponte|82|82|82|82|0|0|
|Total|4870|4890|5010|4994|16|0|

Build reproduzível, espelho (72 pendências privadas), barreira de vazamento e auditoria R1–R5 completos. Manifesto atualizado no ramo. As imagens foram obtidas no Chrome a 390 px. Teste do cartão a 320, 360, 390, 768 e 1280 px. Não simulei todas as combinações de ambientes ausentes e falhas do conferidor nem repeti medições externas. Não há teste nativo Android neste total.
O GitHub é conferido após o commit. Consultar o SHA, o resultado do CI e os links na seção Passagem do PR privado. Não confundir o resultado local com aprovação remota. Próximo passo na 010, revisão independente das correções e validação assistida, sem ativação automática.
