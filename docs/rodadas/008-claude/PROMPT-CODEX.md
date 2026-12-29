# PROJETO QUANTUM — RODADA 009 — CODEX

Codex, assuma a rodada 009. Use o modelo mais capaz disponível e esforço máximo, e informe a configuração que
conseguir confirmar. Antes de mudar código, leia este arquivo inteiro, confira o estado real e comece a rodada.
A 009 é sua; a 010 será do Claude.

## A. Onde estamos

- Repositório `flaaugustosilva-cell/quantum`. Base: a ponta de `claude/rodada-008` (rascunho contra
  `codex/rodada-007`). Crie `codex/rodada-009` a partir dela e abra o PR em rascunho contra a 008.
- QUANTUM 1.6, Universidade 1.5, TEIA 1.0, Android 0.27 à parte no PR 50 (CI reprovado em 3da71e1, causa não
  investigada).
- Nada da fila de PRs foi juntado na `main`. A digital está desligada.
- Leia: `AGENTS.md`, `CLAUDE.md`, `PROJETO.md`, `BACKLOG.md`, `docs/regras/rodadas.md`, os dois arquivos de
  `docs/estado/`, [o relatório da 008](RELATORIO.md) e [o desenho do Windows Hello](../../windows_hello_desenho.md).

## A2. Um lugar só (decisão do Flavio, 28/12/2026)

A partir da rodada 009, **todo o trabalho do QUANTUM fica nestes ciclos**, alternando Codex e Claude Code (009 Codex,
010 Claude Code). Trabalho feito em paralelo, em outras conversas, entra por aqui: levante os ramos, confira e junte na
rodada, sem descartar nada.

O que foi informado por outra conversa em 28/12/2026, **ainda sem conferir no código ou no GitHub**:

- Voz no PC: trabalho separado a partir da 1.5 (resposta falada, conversa sem clicar, pedidos em linguagem comum,
  autorização única). Estava em testes e sem envio ao GitHub. Precisa ser juntado com a 1.6, e os números de versão
  podem coincidir. Peça ao Flavio o ramo e o commit antes de começar.
- Autorização única no PC: o Flavio teria escolhido "tudo, menos o que não tem volta" (apagar, enviar, publicar e
  instalar pedem outra). Isso mexe no portão: **confirme com o Flavio antes de implementar**.
- Celular: 0.26 no ar; 0.27 (PR 50) sai depois que ele atualizar; 0.28 em revisão, com resposta falada, autorização
  única e "sim" falado só em ações simples. versionCode 27 usado, 28 reservado para a 0.28.
- A conversa do Android pediu que, por enquanto, só ela publique o instalador assinado do celular. Não publique APK.

Complemento das 04h35 do mesmo dia (também **não conferido** por esta rodada):

- Voz no PC: ramo `claude/project-thread-vy1gk5`, commit 74ed1cf, PR 28 em rascunho. Leia
  `docs/passagem_009_voz_pc.md` nesse ramo. Testado só na nuvem; as correções da revisão ainda pedem auditoria.
- Celular: ramo `claude/project-thread-lavybw`, PR 18 em rascunho. 0.27 = e36e236 (no ar); 0.28 = 38d8fd2, pronta e
  não publicada. Parta de 38d8fd2, junte com o PR 50 e use versionCode 29 ou maior. As correções da 0.28 não tiveram
  segunda revisão. Assinar e publicar o APK **não** passa ao ciclo por enquanto, e a chave nunca vai ao GitHub ou Drive.
- Teste do Flavio com a 0.27: a chamada "Quantum" atendeu uma vez, com o app em segundo plano;
  não atendeu fora das abas recentes, com a tela bloqueada ou desligada, nem de novo depois. Pôr a bateria do app em
  "Sem restrição" "melhorou", sem dizer quais casos. A causa não está provada.

**Prioridade pedida pelo Flavio (28/12/2026):** está funcionando e melhorou, mas "ainda exige muito trabalho manual,
ele ainda não entende os comandos que eu peço". Na 009, comece por aqui: peça exemplos reais de pedidos que falharam,
faça o QUANTUM entender linguagem comum e reduza os passos manuais, sem enfraquecer o portão.

Nada disto autoriza juntar, publicar, instalar ou ativar a digital.

Decisão do Flavio às 04h36, por voz: **"pode jogar a 0.28 e tudo que falta para os ciclos"** e encerrar o trabalho
feito à parte, mantendo só os ciclos. Logo, a 0.28 e a voz do PC entram na 009. Como a outra conversa vai parar,
pergunte ao Flavio quem passa a assinar e publicar o APK antes de mexer nisso.

Exemplos reais dele, testando o celular (pela conversa, a 0.27). Use como primeiros casos de aceitação:

1. Pediu para liberar o acesso a todos os apps. O pedido foi para a IA, que respondeu que não conseguia. Informado:
   `Interprete.java` só libera um app por vez, pelo nome. Liberar todos muda a lista de permissões do agente:
   **combine com o Flavio como deve funcionar antes de implementar**.
2. Pediu para desligar o modo de chamada por voz. Recebeu um passo a passo. Informado: só o botão da tela "Chamar por
   voz" chama `VigiaVoz.desligar`; falta o comando falado ou digitado.
3. Sente falta da resposta em voz alta. Informado: entra na 0.28 (`Fala.java`), ainda não publicada.

Conferido pela 008: os ramos `claude/project-thread-vy1gk5` (74ed1cf) e `claude/project-thread-lavybw` (38d8fd2)
existem no GitHub com esses commits. O **conteúdo** deles não foi lido nem testado.

## B. Auditoria das atualizações

Faça a auditoria das atualizações da 008 (base d680925) e dos impactos diretos. Ataque `revisao_fontes.py`: frases
e perguntas novas, correções em cadeia, orçamento e localizador. As correções da revisão Opus não tiveram segunda
revisão. Confira o cartão da Universidade e a mudança em `comandos.py`.

## C. Grande atualização

1. **Digital, seção 11.1 (rodada 009 = implementar).** Confirmação no PC pelo Windows Hello, **desligada de
   fábrica**, e os caminhos do PC e do Android levando ao mesmo pedido: vale só para o conteúdo exibido, dentro do
   prazo e uma vez. Teste respostas simultâneas, repetidas, atrasadas e de outro pedido. Falha mantém a aprovação
   manual. Nunca coletar nem guardar biometria. Siga os caminhos e os critérios do desenho. **Decidido pelo Flavio em 28/12/2026: aceita "digital ou PIN"**, então
   siga a via 3 do desenho (chave do Windows Hello conferida pelo guardião), com a janela do guardião, o código curto,
   o cadastro por administrador e o rótulo "confirmado pelo Windows Hello (digital ou PIN)". Nunca escrever "digital"
   sozinho nessa via. Essa escolha não liga a função. Separe sempre: implementado, simulado, validado no aparelho e ativado. Na 010 (Claude): revisão
   independente só de leitura e testes físicos com o Flavio presente, depois das autorizações; se não der para
   validar, fica desligada.
2. **Resposta presa à fonte.** Levar a uma aula real da Universidade, com um segundo tipo de pergunta, e medir com
   casos reservados que você não use para corrigir. Diga o que a TEIA acrescenta, sem inventar ganho (na 008: um
   trecho localizado em 6 perguntas).
3. **Android.** Corrigir o aviso perdido em `TelaGuardiao.respondido` se o ramo do PR 50 for retomado, e investigar
   o CI reprovado. Sem Java ou SDK, diga que não compilou.
4. Pelo menos uma melhoria visual perceptível, uma redução de trabalho manual e uma de segurança ou confiabilidade.

## D. Limites

Custo zero. Não ler nem listar `dados/`, `biblioteca/`, `notas/`, `dados_guardiao/` ou `.env`. Não imprimir chaves.
Não ativar a digital, não mudar contas ou permissões, não rodar `avaliar_*.py`, modelos ou serviços reais. Não
enfraquecer portão, auditoria, manifesto ou guardião. Sem force push, sem juntar na `main` sem autorização, sem nova
versão científica da TEIA sem autorização. Lista de parada do `CLAUDE.md` vale. Arquivo do manifesto pede hash novo,
revisão independente e a frase do Flavio para juntar.

## E. Testes e instalação

Rode `ferramentas\conferir-tudo.ps1 -SoAmbiente`, depois o conferidor inteiro, e compare com o relatório da 008.
Confira o CI no commit final. Instale o que for aprovado na pasta já instalada, de forma reversível, sem criar
cópias nem ícones extras, e registre o estado por aparelho.

## F. Entrega

Entregue relatório completo em `docs/rodadas/009-codex/RELATORIO.md` e o prompt completo da 010 em
`docs/rodadas/009-codex/PROMPT-CLAUDE.md`, com este cronograma e estas diretrizes, e salve os dois no ramo e no
GitHub. Inclua a seção "O que ainda depende exclusivamente do Flavio".

Ao final, salve o prompt completo na pasta e no GitHub e entregue no chat um prompt curto em bloco de código
separado, pronto para colar no Claude, com repositório, ramo, caminho e link direto no commit conferido. Se o envio
falhar, diga e informe o caminho local. Repita esta orientação no próximo prompt.

## G. Diretrizes permanentes

Abaixo está o texto permanente recebido na rodada 008, a partir da história do projeto, copiado por inteiro. Onde ele
falar em "rodada 008", "Claude" como executor ou em estados ao fim da 007, leia como registro histórico: o que vale
para a 009 está nas seções A a F acima.

---

3. HISTÓRIA E OBJETIVO ORIGINAL DO QUANTUM
============================================================

O projeto QUANTUM nasceu em 1º de outubro de 2026.

O objetivo original do Flavio é desenvolver uma inteligência
artificial própria, capaz de auxiliá-lo em suas pesquisas,
estudos, projetos científicos e tecnológicos e atividades
cotidianas.

A visão de longo prazo inclui independência tecnológica
progressiva em diferentes áreas:

- Inteligência artificial.
- Software.
- Sistemas operacionais e infraestrutura computacional.
- Hardware.
- Armazenamento e processamento de informações.
- Produção e gestão de energia.
- Pesquisa científica.
- Desenvolvimento tecnológico.

Em 1º de outubro de 2026 surgiu a primeira versão,
QUANTUM v0.1, um programa elementar em Python que confirmava
sua inicialização.

A v0.2 introduziu a possibilidade de conversação.

Entre 1º de outubro e 27 de dezembro de 2026 decorreram
87 dias de desenvolvimento.

Nesse período o projeto evoluiu para um ecossistema que
passou a reunir:

1. QUANTUM

Assistente pessoal com memória, ferramentas, interface
gráfica, modelos integrados e autonomia supervisionada.

2. TEIA Cognitiva

Arquitetura experimental de inteligência artificial própria,
orientada à eficiência, aprendizagem, representação do
conhecimento, generalização e raciocínio.

3. Universidade Pessoal

Ambiente de formação intelectual, aprendizagem progressiva,
idiomas, conhecimento científico e futura fonte supervisionada
de conhecimento para o QUANTUM.

4. Guardião

Sistema independente de segurança, autorização, controle,
auditoria e supervisão das ações.

5. Aplicativo Android

Extensão móvel do QUANTUM, com recursos de interação,
assistência, interpretação de tela, voz, notificações e ações
autorizadas em desenvolvimento.

A versão histórica 2.0.0 representa um marco anterior à
reorganização da numeração dos produtos.

Não confunda versões históricas, versões atuais dos produtos,
rodadas de desenvolvimento e versões científicas da TEIA.

O código original da v0.1 ainda não foi recuperado
integralmente. Preserve essa ressalva no histórico.

O projeto deverá manter uma memória institucional de sua
evolução, permitindo compreender:

- De onde surgiu.
- Quais problemas foram resolvidos.
- Quais tentativas falharam.
- Quais decisões foram tomadas.
- Quais capacidades foram adquiridas.
- Quais limitações permanecem.
- Quais são os próximos objetivos.

O próximo grande salto será transformar progressivamente
o QUANTUM em um sistema com inteligência, conhecimento,
aprendizagem e autonomia próprios.

============================================================
4. ESTADO CONFIRMADO AO FINAL DA RODADA 007
============================================================

Versões:

QUANTUM 1.5
Universidade Pessoal 1.4
TEIA Cognitiva 1.0
Marco científico integrado da TEIA v134
Android 0.27 em ramo separado

Resultados locais da rodada 007:

QUANTUM:
4.046 testes encontrados.
4.036 aprovados.
10 pulados.
Zero falhas.

TEIA:
505 testes encontrados.
499 aprovados.
6 pulados.
Zero falhas.

Universidade:
237 testes aprovados.
Zero falhas.

Ponte:
82 testes aprovados.
Zero falhas.

Total:

4.870 testes encontrados.
4.854 aprovados.
16 pulados.
Zero falhas.

Também passaram:

- Auditoria R1–R5.
- Build reproduzível.
- Conferência do espelho.
- Barreira contra vazamentos.
- GitHub Actions do commit final.

A revisão independente do Codex encontrou dois problemas
médios e dois baixos, posteriormente corrigidos pelo autor.

Não houve achados críticos ou altos nessa revisão.

A revisão específica por Claude Opus permaneceu pendente.

Confira e realize a revisão aplicável sobre a atualização
recebida.

Principais alterações da 007:

- Proteção do cadastro do celular na pasta isolada.
- Retirada da credencial da nuvem dos três clientes locais.
- Testes de importação simultânea do SDK Ollama.
- Preservação do conteúdo dos contextos de nuvem.
- Testes das 12 interrupções de sincronização de conta.
- Auditoria incorporada ao conferidor.
- Correção do navegador alternativo utilizado pela ponte.
- Execução sequencial dos testes do App quando há pouca RAM.
- Prévia M01.U04 da Universidade.
- Diretriz científica permanente da TEIA.
- Proposta de arquitetura cognitiva unificada.
- Instalação paralela do QUANTUM 1.5 no Windows.
- Disponibilização local da Universidade 1.4.

Utilize esses resultados como referência histórica.

Realize suas próprias verificações.

============================================================
5. AUDITORIA DAS ATUALIZAÇÕES
============================================================

Audite exclusivamente:

A. As atualizações da rodada 007 contra sua base d69e784.

B. As alterações da rodada 008 contra sua própria base.

C. Os impactos diretos dessas alterações em outros
componentes.

Não transforme esta tarefa em uma auditoria geral
indiscriminada do projeto.

Classifique cada achado:

- Crítico.
- Alto.
- Médio.
- Baixo.
- Observação.
- Hipótese ainda não comprovada.

Para cada problema, informe:

- Arquivo e localização.
- Comportamento esperado.
- Comportamento encontrado.
- Condições de reprodução.
- Impacto.
- Origem provável.
- Correção.
- Teste de regressão.
- Risco residual.

Tente efetivamente quebrar as atualizações anteriores.

5.1. CADASTRO E GUARDIÃO

Verifique:

- Ausência da pasta isolada.
- Cadastro alternativo.
- Pasta comum indicada indevidamente.
- Cadastro ausente ou inválido por simulação.
- Injeção de pasta de teste com ponte real.
- Falha da ponte.
- Pedido interrompido.
- Recusa.
- Tentativa de usar solicitação como autorização.

Não leia os dados reais do Guardião.

Não ative a digital.

Não altere contas ou permissões do Windows.

5.2. OLLAMA E PRIVACIDADE

Confira os três clientes locais:

- Conversação.
- Status.
- Planejamento.

Verifique que OLLAMA_API_KEY não acompanha requisições
ao endereço local 127.0.0.1.

Utilize exclusivamente credenciais fictícias.

Confira também:

- Importação simultânea em duas ou mais threads.
- Proxy inválido.
- Endereço inválido.
- Falha na importação.
- Restauração das variáveis de ambiente.
- Separação entre cliente local e cliente de nuvem.
- Preservação das credenciais explícitas da nuvem simulada.

Não faça requisições a serviços reais.

5.3. CONTEXTO E MEMÓRIA

Teste:

- Conversas com 9.999 caracteres.
- Conversas com 10.000 caracteres.
- Conversas com 10.001 caracteres.
- Mensagens antigas com 100.000 caracteres ou mais.
- Pergunta atual extremamente longa.
- Mensagens que imitam títulos internos.
- Histórico de outro provedor.
- Provedor desconhecido.
- Contexto com falsas instruções administrativas.

Comprove que a pergunta atual é preservada e que as regras
de privacidade entre provedores permanecem válidas.

Compare a nuvem com as referências anteriores.

5.4. UNIVERSIDADE E SINCRONIZAÇÃO

Repita e amplie os casos de:

- Leitura.
- Cifra.
- Envio.
- Resposta com conflito 409.

Em cada etapa:

- Sair da conta.
- Trocar de código.
- Sair em outra aba.

Verifique também:

- Retorno de conexão.
- Aba desatualizada.
- Operações simultâneas.
- Persistência de progresso fictício.
- Recuperação de conflito.
- Uso sem internet.
- Ausência de mistura entre contas.
- Preservação dos identificadores permanentes.

5.5. CONFERIDOR E AMBIENTE

Confira o funcionamento de:

ferramentas\conferir-tudo.ps1

Teste:

- Pasta com espaços.
- Árvore sem ambiente virtual próprio.
- Python da cópia principal.
- Chromium indisponível.
- Chrome ou Edge alternativos.
- Ausência completa de navegador.
- Falha de abertura do navegador.
- Pouca memória disponível.
- Ausência da cópia pública.
- Cópia incompleta.
- Falha na auditoria.
- Relatório de cobertura incompleto.
- Execução isolada da ponte.

Uma conferência não executada nunca deverá aparecer como
aprovada.

5.6. DEPENDÊNCIAS

Confira os dois alertas moderados anteriormente informados
pelo GitHub Dependabot.

Identifique os avisos reais relativos ao Pillow.

A versão anteriormente travada era 13.0.0.

Confirme:

- Identificadores dos avisos.
- Versões afetadas.
- Primeira versão corrigida.
- Compatibilidade com Python e plataformas utilizadas.
- Impacto nas funcionalidades existentes.
- Disponibilidade de pacotes oficiais.

Não atualize dependências por suposição.

Não esconda alertas nem reduza critérios de segurança.

============================================================
6. NOVA CONCEPÇÃO DO PROJETO
============================================================

O QUANTUM deverá evoluir como um sistema cognitivo artificial
integrado, com:

- Inteligência própria.
- Memória contínua.
- Conhecimento estruturado.
- Atenção seletiva.
- Aprendizagem progressiva.
- Raciocínio.
- Planejamento.
- Percepção multimodal.
- Comunicação.
- Atuação autorizada no ambiente digital.
- Investigação científica.
- Gestão inteligente dos recursos computacionais.

A organização funcional do cérebro e do organismo humano
servirá como inspiração de engenharia.

Não considere analogias biológicas como comprovação científica.

Aproveite também características exclusivas dos computadores
que possam superar limitações biológicas.

O sistema deverá compartilhar o seguinte ciclo cognitivo:

PERCEBER
→ COMPREENDER
→ RECORDAR
→ RACIOCINAR
→ PLANEJAR
→ DECIDIR
→ AGIR
→ VERIFICAR
→ APRENDER

Preserve a arquitetura existente.

Avalie como incorporar explicitamente as etapas Recordar
e Decidir, evitando duplicação de responsabilidades e
preservando o portão de autorização.

============================================================
7. OS 12 GRANDES SISTEMAS DO QUANTUM
============================================================

Avalie e desenvolva progressivamente os seguintes sistemas.

Para cada um, identifique:

- O que já existe.
- O que funciona.
- O que está incompleto.
- O que precisa ser corrigido.
- O que pode ser reutilizado.
- O que ainda exige pesquisa.
- A próxima implementação autorizada.

------------------------------------------------------------
I. NÚCLEO COGNITIVO QUANTUM
------------------------------------------------------------

Responsável pela coordenação geral do sistema.

Capacidades pretendidas:

- Interpretar intenções.
- Administrar objetivos.
- Manter contexto.
- Coordenar componentes.
- Planejar tarefas.
- Selecionar ferramentas.
- Reconhecer limitações.
- Avaliar resultados.
- Administrar prioridades.
- Manter continuidade entre sessões.
- Identificar quando precisa solicitar esclarecimentos.
- Escolher caminhos alternativos diante de falhas.

O núcleo continuará existindo mesmo quando a TEIA assumir
uma parcela maior do processamento intelectual.

------------------------------------------------------------
II. TEIA COGNITIVA — INTELIGÊNCIA PRÓPRIA
------------------------------------------------------------

A TEIA será o principal objeto de pesquisa científica do
projeto.

Seu objetivo é desenvolver uma arquitetura própria, leve,
eficiente, adaptativa, multimodal e progressivamente autônoma.

Investigue mecanismos de:

- Representação do conhecimento.
- Associação de conceitos.
- Ativação seletiva.
- Integração temporal.
- Excitação e inibição.
- Plasticidade adaptativa.
- Consolidação.
- Aprendizagem incremental.
- Correção de erros.
- Abstração.
- Inferência probabilística.
- Raciocínio lógico.
- Raciocínio matemático.
- Raciocínio causal.
- Generalização.
- Metacognição.

Desenvolva a integração de quatro linguagens fundamentais:

1. Linguagem natural.
2. Linguagem matemática.
3. Linguagem computacional.
4. Linguagem relacional interna da TEIA.

Essas linguagens deverão poder compartilhar conceitos sem
perder as particularidades de cada representação.

Exemplo:

O conceito de velocidade poderá relacionar:

- A palavra velocidade.
- A expressão v = Δs/Δt.
- Uma experiência física.
- Um objeto em movimento.
- Um gráfico de posição por tempo.
- Um algoritmo.
- Uma explicação em português.
- Uma explicação em inglês.
- Uma representação matemática.
- Uma observação em vídeo.

Investigue representações que reduzam progressivamente a
dependência de tokens, modelos externos, grandes volumes de
treinamento e processamento massivo.

------------------------------------------------------------
III. SISTEMA DE MEMÓRIA
------------------------------------------------------------

Avalie uma arquitetura de memória organizada em:

- Memória sensorial.
- Memória imediata.
- Memória de trabalho.
- Memória episódica.
- Memória semântica.
- Memória procedural.
- Memória pessoal autorizada.
- Memória científica.
- Memória metacognitiva.
- Memória institucional do projeto.

Cada conhecimento poderá possuir:

- Identificador permanente.
- Conteúdo.
- Origem.
- Fonte.
- Evidências.
- Contexto de validade.
- Grau de confiança.
- Relações.
- Dependências.
- Histórico de alterações.
- Permissões de utilização.
- Estado epistemológico.
- Versão.
- Custo de recuperação.

Investigue a possibilidade de a memória participar diretamente
do processamento cognitivo.

Quando uma informação for corrigida, o sistema deverá
identificar quais conclusões dependiam dela e quais precisam
ser reavaliadas.

Preserve afirmações independentes.

Mantenha reversibilidade, rastreabilidade e separação entre
conhecimento científico e informações pessoais.

Não crie novos locais de gravação sem a autorização exigida.

------------------------------------------------------------
IV. SISTEMA DE ATENÇÃO E PROCESSAMENTO SELETIVO
------------------------------------------------------------

O QUANTUM deverá identificar quais regiões do conhecimento
precisam ser consultadas ou ativadas para resolver um problema.

Investigue a seleção de informações considerando:

- Relevância.
- Urgência.
- Confiança.
- Contexto.
- Novidade.
- Contradições.
- Proveniência.
- Custo computacional.
- Distância entre conceitos.
- Necessidade de aprofundamento.

Fluxo proposto:

1. Identificar a intenção.
2. Selecionar conceitos relevantes.
3. Recuperar evidências.
4. Verificar suficiência das informações.
5. Expandir relações quando necessário.
6. Respeitar o orçamento computacional.
7. Construir uma resposta.
8. Verificar a conclusão.
9. Declarar limitações ou abster-se quando necessário.

Não estabeleça percentuais arbitrários de ativação como
regra universal.

------------------------------------------------------------
V. SISTEMA DE APRENDIZAGEM CONTÍNUA
------------------------------------------------------------

Investigue diferentes formas de aprendizagem:

- Por instrução.
- Por observação autorizada.
- Por experiência.
- Por investigação.
- Por transferência.
- Por correção.
- Por comparação.
- Por raciocínio.
- Por exemplos.
- Por metacognição.

O processo deverá distinguir:

- O que o sistema sabe.
- O que observou.
- O que está inferindo.
- O que considera uma hipótese.
- O que foi corroborado.
- O que permanece desconhecido.

Fluxo proposto:

Nova informação
→ Interpretação
→ Associação
→ Formulação de hipótese
→ Verificação de evidências
→ Classificação do resultado
→ Consolidação autorizada ou correção
→ Reavaliação das dependências.

Frequência de utilização não equivale à verdade.

Uma hipótese gerada pelo próprio sistema não deverá
automaticamente tornar-se conhecimento validado.

------------------------------------------------------------
VI. SISTEMA PERCEPTIVO MULTIMODAL
------------------------------------------------------------

Planeje a integração progressiva de:

- Texto.
- Documentos.
- Imagens.
- Voz.
- Áudio.
- Vídeo.
- Gráficos.
- Tabelas.
- Dados estruturados.
- Interfaces de programas.
- Código.
- Sensores autorizados.

Uma informação adquirida em determinada modalidade poderá
auxiliar na compreensão de outra.

Exemplo:

Um conceito aprendido em um livro de física poderá ajudar
o QUANTUM a interpretar um vídeo de movimento, um gráfico
ou uma experiência prática.

Não ative câmera, microfone, captura de tela, sensores ou
acessos permanentes sem autorização aplicável.

------------------------------------------------------------
VII. SISTEMA DE EXPRESSÃO E GERAÇÃO
------------------------------------------------------------

Desenvolva progressivamente a capacidade de expressão em:

- Conversação escrita.
- Voz.
- Imagens.
- Diagramas.
- Gráficos.
- Simulações.
- Documentos.
- Apresentações.
- Programas.
- Interfaces.
- Experimentos virtuais.
- Recursos educacionais interativos.

Inicialmente o QUANTUM poderá continuar utilizando ferramentas
e modelos especializados já autorizados.

A TEIA deverá assumir progressivamente as competências nas
quais demonstrar capacidade suficiente.

------------------------------------------------------------
VIII. SISTEMA EXECUTIVO E AUTONOMIA
------------------------------------------------------------

O sistema executivo será responsável por transformar decisões
autorizadas em ações verificáveis.

Capacidades pretendidas:

- Organizar arquivos.
- Gerenciar compromissos.
- Criar lembretes.
- Automatizar tarefas.
- Operar aplicativos autorizados.
- Auxiliar em pesquisas.
- Diagnosticar problemas.
- Desenvolver programas.
- Executar testes.
- Organizar rotinas.
- Auxiliar no computador e no celular.

Avalie os seguintes níveis de autonomia como proposta
arquitetural:

A0 — Observar informações autorizadas.
A1 — Explicar e recomendar.
A2 — Preparar uma ação.
A3 — Executar mediante autorização.
A4 — Executar tarefas delegadas dentro de limites.
A5 — Coordenar rotinas delegadas, verificáveis e revogáveis.

Esses níveis não substituem automaticamente os níveis
existentes no projeto.

Não amplie permissões em razão desta classificação.

------------------------------------------------------------
IX. GUARDIÃO — SEGURANÇA E GOVERNANÇA
------------------------------------------------------------

O Guardião deverá permanecer independente da inteligência
e dos mecanismos de aprendizagem.

Preserve o fluxo:

QUANTUM propõe
→ Porta única de ação
→ Guardião independente
→ Verificação da autorização
→ Executor isolado
→ Verificação do resultado
→ Registro auditável.

O Guardião deverá proteger:

- Permissões.
- Privacidade.
- Dados pessoais.
- Credenciais.
- Integridade dos arquivos.
- Limites financeiros.
- Acesso à internet.
- Alterações do sistema.
- Acesso a dispositivos.
- Recuperação de falhas.
- Interrupção de emergência.

A TEIA poderá tornar-se mais inteligente sem adquirir
automaticamente novas permissões.

O mecanismo de aprendizagem não poderá modificar os
mecanismos que autorizam suas próprias ações.

Pedido recebido não constitui autorização.

------------------------------------------------------------
X. SISTEMA METABÓLICO COMPUTACIONAL
------------------------------------------------------------

Esta é uma das principais propostas para a nova fase.

Investigue um sistema de gestão dinâmica dos recursos
computacionais do QUANTUM.

Recursos relevantes:

- RAM.
- CPU.
- Armazenamento.
- Energia.
- Temperatura.
- Bateria.
- Tempo de execução.
- Comunicação de dados.
- Consumo de serviços externos.
- Custo de processamento.
- Complexidade da tarefa.

Avalie modos de funcionamento:

1. Repouso.
2. Econômico.
3. Conversação.
4. Estudo.
5. Investigação.
6. Científico.
7. Consolidação.
8. Emergência.

Investigue orçamentos proporcionais à dificuldade da tarefa.

Perguntas simples deverão utilizar recursos reduzidos.

Problemas complexos poderão receber aprofundamento adicional
quando houver evidência de necessidade e autorização.

Preserve mecanismos de interrupção.

Não confunda uma estimativa de operações computacionais
com energia física medida em joules.

Utilize somente informações de recursos disponíveis por
interfaces já autorizadas.

------------------------------------------------------------
XI. SISTEMA DE REPOUSO E CONSOLIDAÇÃO
------------------------------------------------------------

Investigue mecanismos de manutenção cognitiva para períodos
de disponibilidade autorizada.

Possíveis atividades futuras:

- Revisar conhecimentos.
- Detectar contradições.
- Identificar duplicações.
- Consolidar aprendizagens.
- Reorganizar relações.
- Revisar erros.
- Compactar representações.
- Atualizar índices.
- Preparar atividades de estudo.
- Avaliar estratégias.
- Identificar lacunas de conhecimento.

Toda poda de conhecimento persistente deverá ser reversível.

Não apague dados.

Não configure execução automática, serviço permanente ou
processamento sem supervisão fora das autorizações vigentes.

Com os dispositivos desligados, não presuma que o sistema
permanece trabalhando.

------------------------------------------------------------
XII. LABORATÓRIO CIENTÍFICO E EVOLUÇÃO
------------------------------------------------------------

O desenvolvimento do QUANTUM deverá funcionar como uma
plataforma permanente de investigação e engenharia.

O laboratório deverá contemplar:

- Planejamento científico.
- Pesquisa bibliográfica autorizada.
- Formulação de hipóteses.
- Fundamentação matemática.
- Engenharia de software.
- Experimentos controlados.
- Ambiente isolado.
- Avaliação independente.
- Auditoria de segurança.
- Controle de regressões.
- Comparação entre versões.
- Memória científica.
- Registro de resultados negativos.
- Reversibilidade.

Fluxo científico:

Identificar limitação
→ Formular hipótese
→ Consultar evidências disponíveis
→ Definir critérios prévios
→ Estabelecer linha de base
→ Implementar candidato isolado
→ Testar
→ Avaliar
→ Comparar
→ Registrar resultados
→ Integrar quando autorizado.

Autoaperfeiçoamento deverá permanecer supervisionado.

Não conceda ao QUANTUM autorização para modificar o próprio
código, a própria segurança ou as próprias permissões.

============================================================
8. NOVA FASE CIENTÍFICA PERMANENTE DA TEIA
============================================================

A hipótese científica central é que uma arquitetura cognitiva
eficiente poderá desenvolver capacidades crescentes de
inteligência combinando:

- Representação relacional do conhecimento.
- Processamento seletivo.
- Comunicação orientada a eventos.
- Aprendizagem incremental.
- Integração multimodal.
- Plasticidade adaptativa.
- Memória revisável.
- Controle de recursos.
- Experimentação científica permanente.

A investigação de inteligência artificial geral própria
permanece como objetivo de longo prazo.

Não declare que a TEIA alcançou inteligência geral ou
qualquer capacidade que ainda não tenha sido demonstrada.

8.1. FUNDAMENTAÇÃO CIENTÍFICA

Relacione continuamente as disciplinas abaixo.

MATEMÁTICA

- Teoria dos grafos.
- Álgebra linear.
- Matrizes e estruturas esparsas.
- Probabilidade.
- Inferência bayesiana.
- Entropia.
- Teoria da informação.
- Compressão.
- Sistemas dinâmicos não lineares.
- Equações diferenciais.
- Otimização combinatória.
- Redes de pequeno mundo.
- Lógica.
- Inferência causal.

FÍSICA

- Conservação de energia.
- Termodinâmica da informação.
- Propagação de sinais.
- Resistência e capacitância.
- Integração temporal.
- Sistemas distribuídos.
- Processamento orientado a eventos.
- Custo físico da movimentação de dados.

QUÍMICA

- Gradientes eletroquímicos.
- Potencial de membrana.
- Cinética química.
- Equações de Nernst e Goldman.
- Neurotransmissores.
- Neuromodulação.
- Metabolismo.
- Disponibilidade energética.

BIOLOGIA E NEUROCIÊNCIA

- Neurônios.
- Dendritos.
- Sinapses.
- Excitação e inibição.
- Plasticidade sináptica.
- Aprendizagem hebbiana.
- STDP.
- Potenciação e depressão de longa duração.
- Homeostase.
- Mielinização.
- Células da glia.
- Memória de trabalho.
- Memória de longo prazo.
- Consolidação durante o repouso.
- Especialização cerebral.
- Integração funcional.
- Processamento preditivo.

Transforme as referências científicas em hipóteses
computacionais falsificáveis.

Diferencie explicitamente:

- Conhecimento científico estabelecido.
- Hipótese científica.
- Simplificação matemática.
- Analogia de engenharia.
- Proposta original da TEIA.
- Resultado experimental comprovado.

8.2. UNIDADES COGNITIVAS

Avalie unidades contendo, quando experimentalmente útil:

- Identidade.
- Conceito.
- Estado de ativação.
- Limiar.
- Confiança.
- Relevância.
- Origem.
- Evidências.
- Histórico de utilização.
- Dependências.
- Custo computacional.
- Tempo desde a última ativação.

8.3. CONEXÕES DINÂMICAS

Investigue relações:

- Excitatórias.
- Inibitórias.
- Semânticas.
- Matemáticas.
- Lógicas.
- Temporais.
- Espaciais.
- Causais.
- Hierárquicas.
- Associativas.
- Contraditórias.
- Analógicas.

Avalie direção, peso, intensidade, confiança, atraso e
dependência de contexto.

8.4. ATIVAÇÃO ESPARSA E TEMPORAL

Considere como ponto de partida experimental futuro:

Aᵢ(t+Δt) =
Aᵢ(t) · exp(-Δt/τᵢ)
+ Σ[wⱼᵢ · Sⱼ(t-dⱼᵢ)]
+ Iᵢ(t)

Onde:

A = ativação.
τ = constante positiva de decaimento.
w = peso positivo ou negativo.
S = sinal recebido.
d = atraso.
I = estímulo externo.

Investigue:

- Estabilidade.
- Convergência.
- Saturação.
- Oscilações.
- Limiares adaptativos.
- Períodos refratários.
- Propagação seletiva.
- Custo de processamento.

Não considere essa equação automaticamente adequada.
Compare-a com alternativas mais simples.

8.5. CAPACIDADES DE INTELIGÊNCIA PRETENDIDAS

1. Reconhecimento de padrões.
2. Associação contextual.
3. Compreensão de linguagem natural.
4. Compreensão matemática.
5. Compreensão de programação.
6. Formação de conceitos.
7. Abstração.
8. Generalização.
9. Dedução.
10. Indução.
11. Abdução.
12. Raciocínio causal.
13. Raciocínio contrafactual.
14. Resolução de problemas inéditos.
15. Planejamento.
16. Criatividade.
17. Metacognição.
18. Autocorreção.
19. Aprendizagem sobre como aprender.
20. Integração multimodal.

8.6. ROTEIRO CIENTÍFICO

Preserve e aperfeiçoe o roteiro já documentado na 007.

Etapa 01 — Diagnóstico e reprodução científica.
Etapa 02 — Busca seletiva e ativação esparsa.
Etapa 03 — Integração temporal.
Etapa 04 — Excitação, inibição e estabilidade.
Etapa 05 — Plasticidade adaptativa.
Etapa 06 — Memória persistente e consolidação.
Etapa 07 — Formação de relações candidatas.
Etapa 08 — Processamento preditivo.
Etapa 09 — Inferência probabilística.
Etapa 10 — Homeostase computacional.
Etapa 11 — Especialização e integração de regiões.
Etapa 12 — Compressão do conhecimento.
Etapa 13 — Linguagem natural e semântica.
Etapa 14 — Raciocínio matemático e lógico.
Etapa 15 — Raciocínio causal e científico.
Etapa 16 — Generalização e transferência.
Etapa 17 — Metacognição e autocorreção.
Etapa 18 — Aprendizagem multimodal.
Etapa 19 — Integração experimental ao QUANTUM.
Etapa 20 — Avaliação global e próxima geração.

Cada etapa poderá ocupar várias versões.

Não considere uma etapa concluída somente porque existe
uma implementação.

Preserve os marcos científicos congelados.

A existência deste roteiro não constitui autorização para
iniciar automaticamente treinamento, medições ou novas
versões experimentais que dependam do Flavio.

============================================================
9. ANÁLISE DO EXPERIMENTO TEIA-PESQUISA.ZIP
============================================================

O experimento fornecido pelo Flavio contém uma extensão
experimental da TEIA v134.

Resultados preliminares registrados pelo autor:

- 27 testes aprovados.
- 66 consultas preservadas.
- 3.000 títulos predominantemente sintéticos.
- Mediana de comparação de 18,91265 ms para 0,02740 ms.
- Redução de 360.000 para 119 títulos examinados.
- Aproximadamente 1,33 MiB de memória adicional.
- Pequena regressão na mediana de perguntas abertas.

SHA-256 do candidato teia_pesquisa.py:

0ad09ce2cc018777525b9e9363fa80f8cc114ea0625a86052278b2e768b0bee5

O Codex verificou a compatibilidade dos códigos, testes e
arquivos científicos do anexo com a base integrada, sem
reproduzir as medições de desempenho.

Confira os resultados e a origem das evidências.

Avalie o desenho do experimento e prepare, dentro das
autorizações existentes, sua validação independente.

Casos importantes:

- Títulos semelhantes.
- Prefixos comuns.
- Homônimos.
- Ambiguidades.
- Flexões.
- Acentuação.
- Consultas sem resposta.
- Perguntas inéditas.
- Conhecimentos distantes.
- Textos maiores.
- Atualização da rede.
- Correção e reversão de conhecimento.

Compare futuramente diferentes escalas de conhecimento,
incluindo 300, 3.000 e 30.000 títulos, quando autorizado.

Não promova o índice experimental ao produto sem evidência
suficiente.

Não confunda recuperação mais rápida com maior compreensão.

============================================================
10. UNIVERSIDADE PESSOAL — EVOLUÇÃO EDUCACIONAL
============================================================

A Universidade Pessoal deverá desempenhar duas funções:

1. Formação intelectual progressiva do Flavio.

2. Fonte supervisionada de conhecimentos candidatos para
a TEIA.

Desenvolva a integração entre:

- Currículo.
- Aulas.
- Idiomas.
- Exercícios.
- Avaliações.
- Revisões.
- Caderno.
- Biblioteca autorizada.
- Laboratórios.
- Pesquisa científica.
- QUANTUM.
- TEIA.

Preserve o princípio de que o domínio pedagógico do estudante
é independente do grau de confiança científica da TEIA.

Uma resposta incorreta do estudante não poderá transformar
uma afirmação falsa em conhecimento validado.

Avalie:

- Continuidade entre sessões.
- Retomada dos estudos.
- Revisões personalizadas.
- Identificação de dificuldades.
- Relações entre disciplinas.
- Exercícios inéditos.
- Transferência de conhecimento.
- Explicação de erros.
- Aprendizagem de idiomas.
- Acessibilidade.
- Funcionamento offline.

Confira a prévia:

M01.U04 — Evidências e justificação.

Verifique as fontes indicadas, a coerência pedagógica,
os exemplos, a acessibilidade e a possibilidade de
aprofundamento.

Não a marque automaticamente como estudada, dominada ou
validada pelo Flavio.

Preserve a pendência:

M03.U08 — Ondas.

Mantenha:

- Identificadores permanentes.
- Progresso existente.
- Compatibilidade com registros anteriores.
- Chaves de armazenamento.
- Caminho único de gravação UPNucleo.
- Processo oficial de build.
- Espelho da Universidade.

A fonte única continua sendo universidade/ dentro do
repositório principal.

Não edite diretamente a versão pública para contornar
o fluxo de publicação.

============================================================
11. APLICATIVO ANDROID — AVANÇO PRIORITÁRIO
============================================================

O desenvolvimento do Android deverá receber atenção
específica nesta rodada.

Ramo conhecido:

claude/rodada-006-android

PR:

https://github.com/flaaugustosilva-cell/quantum/pull/50

Commit:

3da71e1

Versão:

0.27

Código de versão:

27

Base original:

70dd357

Confira se existe evolução posterior.

Analise o desenvolvimento histórico do Android, incluindo:

- Assistente nativo.
- Interpretação de comandos.
- Controle da lanterna.
- Acesso autorizado à tela.
- Notificações.
- Atualização pelo aplicativo.
- Comunicação com a ponte.
- Voz.
- Lembretes.
- Memória própria do celular.
- Ações em aplicativos autorizados.
- Integração com a Universidade Pessoal.
- Guardião.
- Atalhos e acessibilidade.

Compare as diferenças entre:

- Android nativo.
- App web da Universidade.
- QUANTUM instalado no PC.
- Sistema de sincronização.
- Ponte.
- TEIA integrada.

Não confunda instalação do App web com instalação do APK.

Não misture automaticamente o PR 50 com a rodada 008.

Primeiro confira:

- Compatibilidade das bases.
- Alterações concorrentes.
- Dependências.
- Permissões.
- Assinatura.
- Compatibilidade de atualização.
- Testes existentes.
- Segurança das ações.
- Preservação dos dados.
- Possíveis regressões.

Se tecnicamente possível e autorizado, avance na
implementação nativa em ramo próprio e mantenha a
rastreabilidade entre os componentes.

Prioridades do Android:

1. Melhorar a comunicação com o QUANTUM.
2. Melhorar a experiência de uso.
3. Simplificar a navegação.
4. Preservar o funcionamento offline.
5. Melhorar a integração com os estudos.
6. Melhorar a continuidade entre PC e celular.
7. Melhorar a interpretação de solicitações.
8. Desenvolver apresentação de evidências e fontes.
9. Melhorar a acessibilidade com TalkBack.
10. Reduzir o trabalho manual de atualização.
11. Preservar a autorização individual de ações.
12. Avaliar eficiência de memória, CPU e bateria quando
    houver autorização para medições.

Não ative a digital.

Não conceda permissões administrativas.

Não modifique contas.

Não contorne proteções do Android ou do Play Protect.

Não desinstale uma versão anterior para contornar
incompatibilidade de assinatura.

11.1. CRONOGRAMA PROPOSTO PARA A DIGITAL NO CELULAR E NO PC

Objetivo: permitir que o Flavio confirme uma ação específica do
PC pelo celular ou pelo leitor do próprio computador. O Guardião
independente continua responsável por verificar cada autorização.

Este cronograma define metas por rodada. A ativação real exige
autorização expressa do Flavio para cada etapa aplicável, revisão
e validação nos aparelhos. Na 008, mantenha a digital desligada.
Não cadastre biometria, não altere permissões e não implante a
ponte por causa deste cronograma.

Rodada 008 — Claude · Validar o Android e preparar o Windows

- Leia docs/item22i_celular_guardiao.md. Confira a integração da
  janela única, o cadastro isolado corrigido na 007, a versão do
  Guardião e as dependências da ponte e do aplicativo assinado.
- Revise o código de biometria do Android 0.27 no PR 50 em
  separado. Teste com simulações o pedido exibido, o aceite,
  a recusa, o cancelamento, a expiração, a falha da ponte e a
  alteração do pedido. Uma confirmação por voz não autoriza.
- Prepare o desenho da integração nativa com Windows Hello e
  os critérios de teste. O Windows reconheceu o leitor Goodix
  MOC Fingerprint. Verifique o que a interface do sistema permite
  comprovar antes de afirmar que a confirmação usou a digital.
- Entregue resultados, lacunas e pré-requisitos para a 009.
  Diferencie testes simulados de validação com o sensor real.

Rodada 009 — Codex · Implementar no PC e integrar os dois caminhos

- Implemente e teste, no escopo autorizado e com a função
  desligada por padrão, a confirmação nativa pelo Windows Hello.
- Integre os caminhos do PC e do Android ao mesmo pedido.
  Verifique que a decisão vale apenas para o conteúdo exibido,
  dentro do prazo e uma única vez. Teste respostas simultâneas,
  duplicadas, tardias e destinadas a outro pedido.
- Em caso de falha ou indisponibilidade do leitor, mantenha
  o caminho de aprovação manual existente. Nenhuma falha pode
  produzir autorização automática ou reduzir as confirmações.
- Preserve os dados biométricos sob controle do sistema operacional.
  Não colete, grave ou sincronize impressões digitais.

Rodada 010 — Claude · Auditar e validar nos aparelhos

- Providencie revisão independente de leitura e verifique as
  correções. Com o Flavio presente e após as autorizações
  necessárias, teste o celular e o leitor do PC em pedidos
  inofensivos, incluindo recusa, perda de conexão e cancelamento.
- Confira acessibilidade, clareza da ação exibida, recuperação,
  revogação do vínculo e retorno ao funcionamento anterior.
- Registre separadamente o que foi implementado, simulado,
  validado fisicamente e ativado em cada aparelho. Sem condições
  para validação, mantenha a função desligada e relate o bloqueio.

Em cada passagem, leve ao próximo prompt o progresso, as provas
e as pendências deste cronograma até a conclusão. Não avance
uma etapa de ativação apenas porque mudou o número da rodada.

============================================================
12. INTERFACE UNIFICADA DO QUANTUM
============================================================

A preferência do Flavio é por um sistema simples, moderno,
organizado, intuitivo e visualmente agradável.

A complexidade interna deverá permanecer discreta.

Avalie uma interface organizada em seis áreas principais:

1. QUANTUM

- Conversação.
- Voz.
- Solicitações.
- Assistência.
- Continuidade de tarefas.

2. UNIVERSIDADE

- Formação.
- Aulas.
- Idiomas.
- Trilhas.
- Revisões.
- Avaliações.

3. BIBLIOTECA

- Documentos autorizados.
- Conhecimentos.
- Referências.
- Pesquisa local autorizada.

4. LABORATÓRIO

- Experimentos.
- Simulações.
- Projetos.
- Hipóteses.
- Evidências científicas.

5. ORGANIZAÇÃO

- Agenda.
- Lembretes.
- Tarefas.
- Arquivos.
- Automações autorizadas.

6. SISTEMA

- Dispositivos.
- Segurança.
- Permissões.
- Desempenho.
- Recursos.
- Configurações.
- Versões.
- Atualizações.

A tela inicial deverá privilegiar o próprio QUANTUM.

Evite excesso de botões, informações redundantes, telas
desnecessárias e configurações difíceis de compreender.

Utilize uma experiência consistente entre computador
e celular.

Implemente pelo menos uma melhoria visual perceptível,
com comparação real de antes e depois usando dados fictícios.

Verifique quando aplicável:

- Telas pequenas.
- Largura de 320 px.
- Largura de 360 px.
- Largura de 390 px.
- Tablets.
- Computador.
- Tema claro.
- Tema escuro.
- Ampliação de fontes.
- Escala do Windows.
- Navegação por teclado.
- Contraste.
- Foco.
- Leitores de tela.

Não introduza áreas vazias que aparentem funcionalidades
ainda inexistentes.

============================================================
13. INTEGRAÇÃO ENTRE PC, ANDROID E SERVIÇOS
============================================================

O projeto deverá privilegiar processamento local.

Distribuição funcional proposta:

COMPUTADOR

- Processamento mais complexo.
- Programação.
- Memória autorizada.
- Laboratório científico.
- Desenvolvimento da TEIA.
- Gestão de tarefas mais pesadas.

ANDROID

- Mobilidade.
- Interação cotidiana.
- Assistência.
- Processamento leve.
- Estudos.
- Recursos autorizados do aparelho.
- Funcionamento essencial offline.

TEIA

- Conhecimento próprio.
- Associação.
- Recuperação de evidências.
- Raciocínio progressivo.

SERVIDOR PESSOAL OPCIONAL

- Continuidade futura.
- Processamento autorizado.
- Sincronização protegida.

SERVIÇOS EXTERNOS

- Complementação de capacidades específicas.
- Utilização somente quando autorizada.
- Minimização de dados enviados.

Avalie a continuidade de uma mesma tarefa entre dispositivos.

Exemplo:

O Flavio começa uma aula no computador, continua no celular,
formula uma pergunta e posteriormente retoma a investigação
no computador.

Preserve a independência operacional dos aparelhos.

Não sincronize:

- Chaves.
- Credenciais.
- Segredos.
- Aprovações.
- Permissões.
- Arquivos exclusivos do PC.
- Dados pessoais sem autorização.
- Dados internos do Guardião.

Não crie novos destinos de rede sem autorização aplicável.

============================================================
14. CLASSIFICAÇÃO DO CONHECIMENTO
============================================================

Avalie a seguinte classificação epistemológica:

DESCONHECIDO
Informação insuficiente.

OBSERVADO
Registro de uma ocorrência.

HIPÓTESE
Explicação candidata ainda não confirmada.

INFERIDO
Conclusão obtida por raciocínio.

CORROBORADO
Sustentado por evidências adequadas.

CONTESTADO
Existência de evidências conflitantes.

REFUTADO
Evidências demonstram inadequação da afirmação.

SUPERADO
Uma revisão posterior substituiu a formulação anterior.

Avalie como associar esses estados às fontes, versões,
relações e dependências do conhecimento.

O QUANTUM deverá conseguir explicar:

- O que sabe.
- Como sabe.
- De onde veio a informação.
- Qual a evidência disponível.
- O que permanece incerto.
- O que mudou desde a última revisão.
- Quais conclusões foram afetadas.

Não trate uma saída de modelo externo como fato validado
sem verificação adequada.

============================================================
15. PRIMEIRA GRANDE ENTREGA INTEGRADA DA RODADA 008
============================================================

Esta deverá ser a prioridade funcional da rodada, desde que
compatível com as liberações e a arquitetura existente.

Desenvolva uma demonstração integrada de aprendizagem,
recuperação de evidências, associação e revisão de
conhecimento.

Objetivo:

O Flavio realiza uma pergunta sobre uma aula.

O QUANTUM:

1. Interpreta a pergunta.
2. Identifica os conceitos relevantes.
3. Localiza as evidências disponíveis.
4. Recupera a fonte e sua versão.
5. Consulta a TEIA quando aplicável.
6. Relaciona os conceitos.
7. Constrói uma resposta verificável.
8. Explica a origem da conclusão.
9. Identifica suas limitações.
10. Permite revisar a conclusão quando a fonte for corrigida.

Utilize inicialmente dados fictícios e memória de ensaio.

EXEMPLO DE DESENVOLVIMENTO

A fonte F1, versão 1, informa:

Um objeto percorreu 120 metros em 20 segundos.

Pergunta:

Qual foi a velocidade média?

Resposta esperada:

v = Δs/Δt
v = 120/20
v = 6 m/s

A resposta deverá identificar a fonte F1, versão 1.

Posteriormente, a fonte é corrigida.

Fonte F1, versão 2:

O objeto percorreu 100 metros em 20 segundos.

O sistema deverá:

- Identificar a alteração.
- Reconhecer que a conclusão anterior dependia da fonte.
- Marcar a conclusão anterior como superada.
- Preservar o histórico autorizado.
- Recalcular o resultado.
- Apresentar a nova resposta de 5 m/s.
- Explicar por que a resposta mudou.
- Preservar conhecimentos independentes.

Casos adicionais:

- Tempo igual a zero.
- Fonte ausente.
- Duas fontes incompatíveis.
- Unidade de medida diferente.
- Dados insuficientes.
- Pergunta ambígua.
- Relações circulares.
- Fonte corrigida mais de uma vez.
- Conceito não encontrado.
- Informação contestada.
- Relação incorreta sugerida pela TEIA.
- Falha do leitor da TEIA.
- Orçamento de consulta esgotado.

Compare o resultado:

A. Apenas com as regras existentes.

B. Com a participação da TEIA.

C. Com a TEIA indisponível.

Identifique o que a TEIA realmente acrescentou.

Não invente ganhos.

Esse exemplo é destinado ao desenvolvimento.

Reserve casos inéditos independentes para a avaliação.

Procure implementar uma mudança concreta nas quatro frentes:

- QUANTUM.
- TEIA.
- Universidade.
- Interface e compatibilidade com Android.

Se uma alteração depender de nova autorização, conclua as
partes independentes e documente a dependência.

============================================================
16. ARQUITETURA E ORGANIZAÇÃO DO CÓDIGO
============================================================

Avalie os seguintes limites funcionais:

nucleo/
teia/
memoria/
atencao/
aprendizagem/
percepcao/
expressao/
execucao/
guardiao/
recursos/
consolidacao/
universidade/
laboratorio/
sincronizacao/
interface/
adaptadores/
avaliacoes/
testes/
docs/

Essa estrutura é uma proposta lógica.

Não mova todo o código automaticamente.

Primeiro identifique as responsabilidades existentes.

Preserve:

- APIs.
- Compatibilidade.
- Histórico.
- Testes.
- Identificadores.
- Dependências.
- Manifesto de governança.
- Regras de autorização.
- Separação entre inteligência e execução.

Prefira evolução incremental.

Evite duplicação de módulos que já desempenham a função
pretendida.

Remova redundâncias somente quando houver evidência e
autorização aplicável.

============================================================
17. PLANEJAMENTO GERAL DE LONGO PRAZO
============================================================

Organize a evolução do projeto nas seguintes fases:

FASE 01 — UNIFICAÇÃO

Inventariar, preservar e conectar os componentes existentes.

FASE 02 — FUNDAÇÃO

Segurança, memória revisável, recursos e comunicação.

FASE 03 — COGNIÇÃO

Ativação seletiva, integração temporal e plasticidade.

FASE 04 — CONHECIMENTO

Aquisição, representação, verificação e aprendizagem.

FASE 05 — LINGUAGEM

Compreensão, comunicação, matemática e programação.

FASE 06 — PERCEPÇÃO

Integração multimodal.

FASE 07 — EDUCAÇÃO

Universidade Pessoal e aprendizagem compartilhada.

FASE 08 — AUTONOMIA

Ações autorizadas no computador e no celular.

FASE 09 — EVOLUÇÃO

Pesquisa, experimentação e autoaperfeiçoamento supervisionado.

FASE 10 — GENERALIZAÇÃO

Integração de competências e investigação de inteligência
artificial geral.

As fases poderão avançar simultaneamente quando forem
independentes.

Não espere o desenvolvimento completo da TEIA para melhorar
o aplicativo, a Universidade ou o assistente.

Atualize o planejamento existente sem duplicar desnecessariamente
documentos.

============================================================
18. MÉTRICAS E AVALIAÇÃO DE DESEMPENHO
============================================================

Organize a avaliação do projeto em oito dimensões.

1. INTELIGÊNCIA

- Resolução de problemas inéditos.
- Qualidade do raciocínio.
- Capacidade de abstração.

2. CONHECIMENTO

- Precisão.
- Cobertura.
- Retenção.
- Proveniência.

3. APRENDIZAGEM

- Exemplos necessários.
- Correção de erros.
- Transferência.
- Esquecimento.

4. EFICIÊNCIA

- RAM.
- Armazenamento.
- Operações computacionais.
- Energia quando medida fisicamente.

5. VELOCIDADE

- Latência mediana.
- p95.
- p99.
- Tempo de atualização.

6. AUTONOMIA

- Tarefas concluídas corretamente.
- Intervenções necessárias.
- Pedidos de autorização adequados.

7. SEGURANÇA

- Ações indevidas.
- Falhas de autorização.
- Vazamentos.
- Violações de isolamento.

8. GENERALIZAÇÃO

- Transferência entre domínios.
- Resolução de problemas diferentes dos exemplos.
- Desempenho em dados inéditos.

Para a TEIA, acompanhe também:

- Respostas incorretas.
- Respostas sem fundamento.
- Abstenções adequadas.
- Calibração de confiança.
- Ativações por tarefa.
- Conexões percorridas.
- Custo de construção de índices.
- Custo de atualização.
- Crescimento da rede.
- Esquecimento catastrófico.

Indicadores experimentais futuros:

ηE = problemas resolvidos corretamente / joules consumidos

ηM = problemas resolvidos corretamente / MiB utilizados

Investigue também:

- Acertos por milhão de operações.
- Conhecimentos recuperáveis por unidade de armazenamento.
- Aprendizagem por experiência.
- Raciocínio por operação computacional.
- Inteligência por bit armazenado.

Compare sempre tarefas equivalentes.

Não trate uma única métrica como medida de inteligência geral.

Não execute medições que estejam reservadas ao Flavio ou
que dependam de autorização adicional.

Registre claramente as métricas ainda não medidas.

============================================================
19. HARDWARE E RESTRIÇÕES DE RECURSOS
============================================================

Considere como equipamento prioritário:

- Intel Core i5-1135G7.
- 8 GB de memória RAM.
- Windows 11.
- Sem GPU dedicada.
- Celular Android.
- Funcionamento offline sempre que possível.

Priorize:

- Estruturas esparsas.
- Índices compactos.
- Processamento incremental.
- Carregamento sob demanda.
- Reutilização de memória.
- Cache limitado.
- Redução de duplicações.
- Algoritmos eficientes.
- Inicialização rápida.
- Dependências leves.

Utilize Python para experimentação e implementação quando
adequado.

Considere C, C++, Rust ou outras alternativas somente quando
a análise técnica e os resultados autorizados justificarem
a mudança.

Não aumente a complexidade sem benefício demonstrável.

============================================================
20. INSTALAÇÃO OBRIGATÓRIA DAS NOVAS ATUALIZAÇÕES
============================================================

NOVA DIRETRIZ DO FLAVIO:

Quero que cada nova atualização aprovada seja instalada
para que eu possa utilizar a nova versão.

Essa diretriz deverá permanecer registrada nas próximas
rodadas de desenvolvimento.

Não considere a simples alteração do número de versão como
uma instalação concluída.

Separe explicitamente:

- Código desenvolvido.
- Código testado.
- Código aprovado.
- Código enviado ao GitHub.
- Versão compilada.
- Versão instalada.
- Versão efetivamente aberta.
- Versão validada no aparelho.

20.1. QUANTUM NO WINDOWS

A rodada 007 instalou uma cópia paralela do QUANTUM 1.5.

Pasta conhecida:

%USERPROFILE%\Downloads\Documentos QUANTUM reunidos\QUANTUM-1.5

Atalho:

QUANTUM 1.5

Confira a instalação existente.

Ao preparar a nova versão:

- Identifique o executável e o ambiente Python utilizados.
- Confira a versão anterior.
- Preserve os atalhos existentes.
- Preserve a possibilidade de reversão.
- Não sobrescreva alterações pendentes.
- Não apague dados.
- Não mova memória pessoal sem autorização.
- Não leia as pastas protegidas.
- Confira compatibilidade com o Guardião.
- Verifique dependências.
- Instale a versão aprovada em destino autorizado.
- Teste a inicialização em condições seguras.
- Confirme o número apresentado ao usuário.

Avalie uma estratégia de atualização que mantenha um ponto
de entrada simples para o Flavio, evitando a criação
indefinida de atalhos e cópias redundantes.

Considere que a memória atual é vinculada à pasta do programa.

Qualquer mudança nesse mecanismo deverá respeitar as regras
de privacidade e governança.

Não faça migração automática de dados pessoais.

20.2. UNIVERSIDADE PESSOAL

A versão 1.4 foi disponibilizada localmente na rodada 007.

Atalho:

Universidade 1.4 - local

O progresso dessa cópia está separado do aplicativo público.

Confira a versão local e a versão publicada.

Preserve a origem e as chaves de armazenamento.

Prepare e instale localmente a atualização autorizada.

Não publique no GitHub Pages sem a autorização correspondente.

20.3. ANDROID

A versão 0.27 ainda não teve sua instalação confirmada
na rodada 007.

Verifique a disponibilidade de:

- Código-fonte correto.
- Android SDK.
- Java.
- Gradle.
- Dependências.
- APK oficial do projeto.
- Assinatura compatível.
- Aparelho conectado e autorizado.
- Versão atualmente instalada.

Quando as condições técnicas e autorizações estiverem
presentes, prepare e realize a atualização.

Preserve os dados existentes.

Não desinstale o aplicativo para resolver incompatibilidade
de assinatura.

Não contorne as proteções do sistema operacional.

Não altere permissões sem autorização específica.

Se o aparelho estiver ausente ou faltar uma etapa que
necessite exclusivamente do Flavio, complete toda a preparação
possível e explique de forma objetiva o que falta.

20.4. ATUALIZAÇÕES FUTURAS

Avalie uma arquitetura segura para atualização assistida
dos componentes do QUANTUM.

Considere:

- Identificação da versão.
- Manifesto de distribuição.
- Origem confiável.
- Integridade dos arquivos.
- Assinatura.
- Compatibilidade.
- Validação prévia.
- Recuperação de falhas.
- Retorno à versão anterior.
- Preservação de dados.
- Confirmação da versão instalada.

Não implemente instalação silenciosa, execução permanente
ou atualização automática sem a autorização aplicável.

============================================================
21. MÉTODO DE ENGENHARIA E EXPERIMENTAÇÃO
============================================================

Antes de cada implementação relevante:

1. Identifique a limitação.
2. Descreva o comportamento existente.
3. Analise alternativas.
4. Estime a chance de sucesso em faixa percentual.
5. Classifique o impacto esperado.
6. Informe quantos precedentes relevantes existem.
7. Explique os riscos.
8. Defina casos inéditos.
9. Registre os critérios de aprovação.
10. Estabeleça a linha de base.

As estimativas representam julgamento de engenharia.

Não as apresente como resultados estatísticos.

Respeite o orçamento de três tentativas por via definido
no projeto.

Em caso de falha:

- Registre o resultado.
- Identifique a causa.
- Preserve as evidências.
- Reavalie a hipótese.
- Considere caminhos alternativos.
- Não reduza critérios para obter aprovação.

Quando possível, separe as funções de:

- Planejador.
- Programador.
- Avaliador.
- Revisor independente.

A revisão independente deverá ser somente de leitura,
conforme as regras do projeto.

Não apresente autoavaliação como revisão independente.

============================================================
22. LIMITES DE SEGURANÇA E AUTORIZAÇÃO
============================================================

Custo adicional máximo: zero.

Não contrate serviços.

Não altere limites financeiros.

Não aumente a cota de gastos do GitHub.

Não leia nem liste:

- dados/
- biblioteca/
- notas/
- dados_guardiao/
- .env

Não imprima:

- Chaves.
- Tokens.
- Senhas.
- Credenciais.
- Informações pessoais protegidas.

Não utilize operações proibidas pelas regras do projeto.

Não modifique a auditoria para esconder falhas.

Não enfraqueça o portão.

Não altere contas ou permissões.

Não ative digital.

Não execute modelos reais.

Não execute serviços reais do QUANTUM durante os testes.

Não rode avaliar_*.py ou medições reservadas ao Flavio.

Não inicie treinamento ou nova versão científica da TEIA
sem a autorização necessária.

Não execute ações reais no computador ou celular por meio
do próprio QUANTUM sem aprovação.

A autorização para desenvolver e instalar uma atualização
não amplia a autonomia do programa instalado.

Respeite a lista de parada.

Preserve:

- Manifesto de governança.
- Auditoria.
- Portão.
- Guardião.
- Revisão independente.
- Frase pessoal de integração.
- Critérios congelados.
- Evidências anteriores.

A tarefa 7 continua dependendo da decisão A do Flavio.

A tarefa 8b H1 continua dependendo da integração das rodadas
003 e 004 na main.

Confira se essas condições mudaram antes de decidir.

============================================================
23. TESTES OBRIGATÓRIOS
============================================================

No Windows, utilize:

ferramentas\conferir-tudo.ps1 -SoAmbiente

Depois:

ferramentas\conferir-tudo.ps1

Execute também os testes direcionados às alterações.

Confira:

- Suíte completa do QUANTUM.
- Suíte da TEIA.
- Universidade.
- Ponte.
- Android, quando tecnicamente disponível.
- Auditoria R1–R5.
- Build reproduzível.
- Espelho.
- Barreira de vazamento.
- Integridade do manifesto.
- Transcrições de referência.
- Compatibilidade de versões.
- Estado da rodada.
- Skills.
- Funcionamento da janela.
- Interface.
- Acessibilidade.
- Instalação.

Compare os resultados com a rodada 007.

Diferencie:

- Falha já existente.
- Falha de ambiente.
- Regressão introduzida.
- Teste não executado.
- Teste pulado.
- Teste aprovado.

Não declare como aprovado o que não executou.

Confira o GitHub Actions no commit final.

Um commit sem execução do CI não possui CI verde.

============================================================
24. AS 12 FRENTES PERMANENTES DE EVOLUÇÃO
============================================================

A rodada deverá avaliar todas as seguintes frentes:

1. Autonomia.
2. Velocidade.
3. Inteligência.
4. Disco e memória RAM.
5. Ferramentas.
6. Teclado e mouse.
7. Programação.
8. Segurança.
9. TEIA Cognitiva.
10. Universidade Pessoal.
11. Interface.
12. Continuidade entre aparelhos.

Para cada frente, apresente:

- Situação anterior.
- Limitação encontrada.
- Alteração realizada.
- Evidência.
- Resultado.
- Limitação restante.
- Próximo passo.

Não invente melhoria onde não houver resultado.

Busque avanços concretos em todas as frentes liberadas.

Inclua pelo menos:

- Uma melhoria visual perceptível.
- Uma redução de trabalho manual.
- Uma melhoria de segurança ou confiabilidade.
- Uma melhoria educacional.
- Um avanço autorizado da integração da TEIA.
- Um avanço na experiência do Android ou na compatibilidade
  entre aparelhos.

============================================================
25. DOCUMENTAÇÃO E MEMÓRIA PERMANENTE
============================================================

Atualize os documentos aplicáveis:

- HISTORICO.md
- BACKLOG.md
- Documentação de arquitetura.
- Documentação de versões.
- Documentação de instalação.
- Documentação de integração.
- Documentação do Android.
- Documentação da Universidade.
- docs/estado/ESTADO_ATUAL.json
- docs/estado/CONTEXTO_ATIVO.md

Preserve ou estabeleça documentos equivalentes a:

- Estado atual.
- Arquitetura cognitiva unificada.
- Roadmap neuroinspirado.
- Memória científica.
- Hipóteses.
- Experimentos.
- Resultados comparativos.
- Limitações.
- Decisões arquiteturais.
- Histórico de versões.
- Histórico de instalações.
- Próximos passos.

Reutilize os documentos existentes sempre que possível.

Não altere os registros científicos congelados para
acomodar resultados novos.

Mantenha a rastreabilidade entre:

- Versão.
- Rodada.
- Commit.
- Hipótese.
- Teste.
- Resultado.
- Decisão.
- Instalação.

============================================================
26. ENTREGA OBRIGATÓRIA DA RODADA 008
============================================================

Crie a pasta:

docs/rodadas/008-claude/

Inclua:

PLANO.md

Com escopo, estimativas, hipóteses, casos inéditos,
dependências e critérios anteriores à implementação.

RELATORIO.md

Com todos os resultados da rodada.

PROMPT-CODEX.md

Com o prompt completo para a rodada 009. Inclua o cronograma
da seção 11.1, os resultados da 008, os critérios para o PC e
as pendências de validação do Android e da rodada 010.

Inclua também evidências visuais de antes e depois e outros
documentos necessários.

O relatório deverá conter:

1. Resumo executivo.
2. Modelo e configuração efetivamente confirmados.
3. Situação inicial.
4. Auditoria das atualizações.
5. Problemas encontrados.
6. Correções realizadas.
7. Implementações novas.
8. Avaliação da arquitetura cognitiva unificada.
9. Evolução do QUANTUM.
10. Evolução da TEIA.
11. Evolução da Universidade.
12. Evolução do Android.
13. Integração entre os componentes.
14. Segurança e privacidade.
15. Testes e evidências.
16. Revisão independente.
17. Comparação com a rodada 007.
18. Tabela das 12 frentes.
19. Versões anteriores e atuais.
20. Estado da instalação em cada aparelho.
21. Riscos e limitações.
22. Como testar.
23. Como voltar à versão anterior.
24. Situação do GitHub e do CI.
25. Próximas prioridades.

Inclua obrigatoriamente a seção:

“O que ainda depende exclusivamente do Flavio”

Separe nessa seção:

- Decisões pessoais.
- Autorizações.
- Testes físicos.
- Uso do celular.
- Instalações que dependam do aparelho.
- Medições reais.
- Aprovações.
- Frase pessoal.
- Outras intervenções indispensáveis.

Ao finalizar:

- Confira o diff.
- Confira o manifesto.
- Confira os testes.
- Confira a árvore de trabalho.
- Faça o commit autorizado.
- Envie o ramo ao GitHub quando permitido.
- Abra o PR em rascunho.
- Inclua a seção Passagem.
- Confira o CI do SHA final.
- Atualize as versões na pasta e no GitHub.
- Confira as instalações.
- Preserve a reversibilidade.

Entregue no chat:

- Relatório completo ou sua síntese acompanhada do arquivo.
- Links para os documentos.
- Hash do commit final.
- Link do PR.
- Resultado do CI.
- Tabela de testes.
- Tabela de versões e instalações.
- Imagens de antes e depois.
- Pendências exclusivas do Flavio.
- Prompt integral da rodada 009 pronto para copiar e colar
  no Codex.

DIRETRIZ PERMANENTE DE PASSAGEM ENTRE CLAUDE E CODEX

Ao final de cada rodada, salve o prompt completo na pasta da rodada e no GitHub, no ramo autorizado.
Além das entregas acima, inclua no chat um **prompt curto** em bloco de código separado, pronto para copiar
e colar sem edição. Nomeie o agente e a próxima rodada, peça o modelo mais capaz disponível e esforço máximo.
Indique repositório, ramo, caminho e link direto para o prompt completo no commit conferido. Peça ao agente
que leia integralmente o arquivo antes de alterar o código, confira o estado atual, siga todas as diretrizes
e inicie a rodada. Repita esta orientação no prompt completo seguinte. Se o envio estiver bloqueado, informe
o impedimento e o caminho local, sem inventar um link ou anunciar a passagem como concluída.

Na entrega da 008, o prompt curto deve chamar o Codex para a 009
e apontar para docs/rodadas/008-claude/PROMPT-CODEX.md.
Atualize agente, número, ramo e link a cada passagem.

============================================================
27. MODO DE TRABALHO AUTÔNOMO
============================================================

Comece imediatamente pelo diagnóstico.

Continue automaticamente pelas etapas autorizadas enquanto
houver recursos e condições técnicas.

Não espere que o Flavio diga “próximo” a cada tarefa.

Não interrompa o trabalho para solicitar confirmação de
decisões rotineiras já autorizadas.

Resolva autonomamente:

- Erros comuns.
- Falhas de implementação.
- Problemas de configuração permitidos.
- Incompatibilidades.
- Testes que falharam.
- Problemas de organização.
- Falhas de documentação.
- Divergências de versões.

Quando uma tarefa ficar bloqueada, avance nas demais
tarefas independentes.

Interrompa somente diante de:

- Decisão verdadeiramente indispensável.
- Risco relevante.
- Lista de parada.
- Falta de autorização.
- Impedimento técnico concreto.
- Limite de recursos.

Antes de atingir qualquer limite de contexto ou execução,
registre um checkpoint completo que permita retomar
exatamente do ponto interrompido.

Não afirme que continuará trabalhando em segundo plano
se não existir uma execução ou automação efetivamente ativa.

============================================================
28. PRINCÍPIOS PERMANENTES DO PROJETO
============================================================

Questione as próprias hipóteses.

Procure soluções originais.

Preserve o que funciona.

Investigue as causas das falhas.

Registre também os resultados negativos.

Utilize evidências.

Evite complexidade desnecessária.

Não confunda:

- Complexidade com inteligência.
- Velocidade com compreensão.
- Associação com causalidade.
- Frequência com verdade.
- Memorização com aprendizagem.
- Quantidade de conhecimento com raciocínio.
- Autonomia com ausência de controle.
- Código implementado com capacidade validada.
- Simulação com funcionamento real.
- Versão desenvolvida com versão instalada.
- Aprovação em testes com autorização de integração.

O objetivo de longo prazo é construir um QUANTUM capaz de:

- Estudar com o Flavio.
- Aprender com o Flavio.
- Investigar ao lado do Flavio.
- Auxiliar em pesquisas científicas.
- Relacionar conhecimentos de diferentes disciplinas.
- Desenvolver soluções tecnológicas.
- Ajudar a executar ideias.
- Reconhecer e corrigir erros.
- Trabalhar com eficiência crescente.
- Evoluir ao longo dos anos.
- Tornar-se progressivamente independente de modelos externos.
- Manter o Flavio no controle.

A visão original do projeto permanece:

Construir uma inteligência artificial própria, integrada,
eficiente, confiável, cientificamente fundamentada e capaz
de contribuir para a independência intelectual, científica,
computacional, tecnológica e energética do Flavio.

Assuma a rodada 008.

Confira o estado real do projeto.

Avalie as novas diretrizes.

Faça a auditoria das atualizações.

Implemente a maior evolução funcional autorizada e sustentada
por evidências que conseguir realizar nesta rodada.

Teste, corrija, documente, atualize as versões, instale as
atualizações aprovadas e prepare a passagem para o Codex
na rodada 009.

Comece agora.
