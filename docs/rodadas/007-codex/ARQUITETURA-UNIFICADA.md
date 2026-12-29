# Arquitetura cognitiva unificada · proposta para avaliação

## História e evidência

De 1º de outubro a 27 de dezembro de 2026 decorreram 87 dias. Segundo a síntese do criador, o projeto nasceu para apoiar pesquisa científica e conquistar independência progressiva em software, hardware e geração de energia. A v0.1 confirmava a inicialização em Python e a v0.2 introduziu a conversa. O código original da v0.1 não foi recuperado por inteiro. A descrição inicial depende de registros históricos.

| Aspecto | Outubro, v0.1 | Dezembro, marco histórico v2.0.0 e evolução posterior |
|---|---|---|
| Software e interface | Programa de terminal | Assistente com janela, ferramentas e conversa |
| Memória e inteligência | Sem memória persistente ou modelo | Memória persistente, modelos integrados e TEIA experimental |
| Segurança e autonomia | Sem execução supervisionada | Portão, Guardião independente e ações limitadas |
| Educação | Sem ambiente pedagógico | Universidade Pessoal, trilhas, revisão e idiomas |
| Mobilidade | Sem componente móvel | App web e assistente Android em desenvolvimento separado |

A contagem dos produtos foi reiniciada nas rodadas. Na 007 o QUANTUM 1.5 protege três clientes locais e o cadastro do celular. A Universidade 1.4 acrescenta uma prévia de M01.U04. A inteligência própria continua experimental. O objetivo é transferir tarefas dos modelos externos para componentes locais à medida que a qualidade, a segurança e o custo forem comprovados.

**TEIA.** O repositório separado conserva a v100. A pasta integrada chegou à v134, com recuperação de texto e fonte e comparação entre conceitos. Há resultados negativos em pedidos e aulas. O piloto de ondas empatou em 33/36 com e sem TEIA. No ensaio anexado de busca seletiva, o autor registrou 66 consultas preservadas, menor trabalho nas comparações e pequena regressão nas perguntas abertas. Ganhos em dados reais e independência de modelos externos ainda precisam de prova. Ver [diretriz e evidências](TEIA.md).

**Android.** Os registros vão da lanterna na 0.1 à leitura de notificações, atualização pelo próprio app, interpretação de tela, voz, lembretes e ações confirmadas. O PR 50 contém a 0.27, código de versão 27, em ramo próprio. A presença de código não prova instalação, compatibilidade de assinatura ou acessibilidade no aparelho. Preservar a separação entre Android nativo, Universidade web e sistema do PC.

## Critérios para a primeira demonstração

Usar um exemplo fictício de velocidade média. A fonte F1 v1 informa deslocamento de 120 m em 20 s. A resposta deve citar F1 v1 e calcular 6 m/s. Após corrigir para 100 m no mesmo intervalo, marcar o resultado antigo como superado e obter 5 m/s com F1 v2. Uma afirmação independente sobre a unidade de tempo deve permanecer válida. Se o tempo for zero, faltar a fonte ou houver duas fontes incompatíveis sem critério de escolha, explicar a limitação. Uma resposta incorreta do estudante não altera a fonte. Comparar o caminho com e sem TEIA. Este exemplo é de desenvolvimento. Reservar casos inéditos para avaliação.

Classificar separadamente a maturidade do software e o suporte científico. Manter a memória de demonstração isolada, correções rastreáveis e limite de expansão. O roteiro abaixo é uma proposta do criador. As capacidades futuras, o desenho de pastas e a divisão de trabalho são hipóteses para avaliação. Não concedem permissões nem delegam tarefas a serviços externos.

---

# 1. Arquitetura geral

O QUANTUM será um único sistema composto por órgãos computacionais especializados e interdependentes.

```mermaid
flowchart TD
    U[Usuário] <--> A[App QUANTUM]
    A <--> P[Sistema perceptivo]
    P <--> C[Núcleo cognitivo QUANTUM]
    C <--> T[TEIA Cognitiva]
    T <--> M[Memória e conhecimento]
    T <--> R[Raciocínio e aprendizagem]
    C <--> E[Sistema executivo]
    E --> G[Guardião independente]
    G --> D[PC e celular]
    D --> P
    C <--> UP[Universidade Pessoal]
    C <--> L[Laboratório científico]
    H[Gestão de recursos] -.-> C
    H -.-> T
    L -.-> T
```

Toda a estrutura será orientada por um mesmo ciclo cognitivo.

**Perceber → Compreender → Recordar → Raciocinar → Planejar → Decidir → Agir → Verificar → Aprender.**

Esse ciclo preserva e amplia o núcleo que já desenvolvemos.

---

# 2. A organização biológica do QUANTUM

Podemos utilizar o organismo humano como referência para distribuir as responsabilidades.

| Sistema biológico | Correspondente no QUANTUM | Função |
|---|---|---|
| Cérebro | TEIA Cognitiva | Processamento e associação |
| Córtex pré-frontal | Núcleo executivo | Planejamento e decisões |
| Hipocampo | Sistema de memória | Formação e recuperação de experiências |
| Tálamo | Sistema de atenção | Seleção de informações |
| Cerebelo | Sistema de automação | Aprimoramento de procedimentos |
| Sistema sensorial | Percepção multimodal | Interpretação do ambiente |
| Sistema motor | Executores | Realização de ações |
| Sinapses | Relações dinâmicas | Comunicação entre conhecimentos |
| Plasticidade cerebral | Motor de aprendizagem | Adaptação contínua |
| Células da glia | Infraestrutura de manutenção | Organização e suporte |
| Metabolismo | Gestor de recursos | Controle do custo computacional |
| Sono | Consolidação | Reorganização do conhecimento |
| Sistema imunológico | Guardião e auditoria | Proteção e integridade |
| Sistema nervoso | Comunicação interna | Transporte de eventos |

Essas correspondências são inspirações de engenharia. As funções cerebrais reais são mais distribuídas e complexas.

---

# 3. Os 12 grandes sistemas do QUANTUM

## I. Núcleo cognitivo — QUANTUM

Será responsável pela coordenação geral.

### Responsabilidades

- Interpretar intenções.
- Administrar objetivos.
- Manter o contexto.
- Coordenar os demais sistemas.
- Planejar tarefas.
- Selecionar ferramentas.
- Avaliar resultados.
- Reconhecer limitações.
- Administrar prioridades.
- Manter a continuidade entre sessões.

O núcleo cognitivo continuará existindo mesmo quando a TEIA assumir uma parcela maior do processamento intelectual.

---

## II. TEIA — Inteligência própria

A TEIA será o principal objeto de pesquisa científica do projeto.

Seu objetivo será desenvolver uma arquitetura capaz de compreender, relacionar, aprender e raciocinar com eficiência crescente.

### Estrutura interna

```mermaid
flowchart TD
    T[TEIA Cognitiva] --> A[Representação]
    T --> B[Processamento]
    T --> C[Aprendizagem]
    T --> D[Raciocínio]

    A --> A1[Conceitos e relações]
    A --> A2[Representações multimodais]

    B --> B1[Ativação seletiva]
    B --> B2[Integração temporal]
    B --> B3[Excitação e inibição]

    C --> C1[Plasticidade]
    C --> C2[Consolidação]
    C --> C3[Correção de erros]

    D --> D1[Lógica e matemática]
    D --> D2[Inferência causal]
    D --> D3[Abstração e previsão]
```

### As quatro linguagens fundamentais da TEIA

| Linguagem | Finalidade |
|---|---|
| Natural | Comunicação humana |
| Matemática | Representação quantitativa e abstrata |
| Computacional | Programação e execução de algoritmos |
| Relacional interna | Organização dos conceitos e suas conexões |

Minha proposta é que todas essas linguagens possam compartilhar uma representação interna de conhecimento.

Por exemplo, a TEIA deverá conseguir relacionar:

- A palavra **velocidade**.
- A expressão matemática \(v=\frac{\Delta s}{\Delta t}\).
- Um objeto se movimentando em um vídeo.
- Um gráfico de posição pelo tempo.
- Um algoritmo que calcula velocidade.
- Uma experiência física realizada por você.

Essas representações poderão apontar para um mesmo conceito, preservando suas particularidades.

---

## III. Sistema de memória

A memória deverá ser compartilhada entre os componentes autorizados do QUANTUM e organizada de acordo com sua finalidade.

| Memória | Conteúdo |
|---|---|
| Sensorial | Informações recém-percebidas |
| Imediata | Informações necessárias naquele instante |
| De trabalho | Problema atualmente em resolução |
| Episódica | Experiências e acontecimentos |
| Semântica | Conceitos, fatos e conhecimentos |
| Procedural | Como realizar determinadas tarefas |
| Pessoal | Preferências e informações autorizadas sobre você |
| Científica | Hipóteses, experimentos e evidências |
| Metacognitiva | Erros, limitações e estratégias aprendidas |
| Institucional | Histórico e documentação do projeto |

### Cada conhecimento deverá possuir

- Identificador.
- Conteúdo.
- Origem.
- Evidências.
- Contexto de validade.
- Relações.
- Grau de confiança.
- Histórico de alterações.
- Dependências.
- Permissões de utilização.

Uma descoberta importante das nossas pesquisas é que a memória pode participar diretamente do processamento.

Quando uma informação for corrigida, o sistema deverá identificar quais conclusões dependiam dela e reavaliá-las.

---

## IV. Sistema de atenção e processamento seletivo

Este será um dos principais mecanismos de eficiência do projeto.

O QUANTUM deverá identificar quais regiões do conhecimento precisam ser ativadas para solucionar determinado problema.

```mermaid
flowchart TD
    A[Pergunta] --> B[Identificar intenção]
    B --> C[Ativar conceitos relevantes]
    C --> D[Recuperar evidências]
    D --> E{Informação suficiente?}
    E -->|Sim| F[Construir resposta]
    E -->|Não| G[Expandir relações]
    G --> H{Há recursos disponíveis?}
    H -->|Sim| D
    H -->|Não| I[Declarar limitação]
    F --> J[Verificar conclusão]
```

O processamento poderá considerar:

- Relevância.
- Urgência.
- Confiança.
- Contexto.
- Novidade.
- Contradições.
- Custo computacional.
- Distância entre conceitos.
- Necessidade de aprofundamento.

O experimento realizado com a TEIA v134 representa um primeiro passo nessa direção.

---

## V. Sistema de aprendizagem contínua

O QUANTUM deverá possuir diferentes formas de aprendizagem.

### Aprendizagem por instrução

Você ensina diretamente uma informação.

### Aprendizagem por observação

O sistema identifica padrões em materiais e atividades cujo acesso tenha sido autorizado.

### Aprendizagem por experiência

Analisa resultados de ações e identifica estratégias mais eficientes.

### Aprendizagem por investigação

Formula hipóteses, procura evidências e testa explicações.

### Aprendizagem por transferência

Aplica conhecimentos adquiridos em uma área para investigar outra.

### Aprendizagem por correção

Identifica erros, revisa conhecimentos e atualiza conclusões dependentes.

### Aprendizagem metacognitiva

Avalia quais estratégias de aprendizagem apresentam melhores resultados.

O processo completo será:

```mermaid
flowchart TD
    A[Nova informação] --> B[Interpretar]
    B --> C[Relacionar]
    C --> D[Formular hipótese]
    D --> E[Verificar evidências]
    E --> F{Resultado}
    F -->|Confirmado| G[Consolidar]
    F -->|Inconclusivo| H[Manter hipótese]
    F -->|Refutado| I[Corrigir]
    I --> C
    G --> J[Reavaliar dependências]
    J --> K[Atualizar conhecimento]
```

O sistema deverá aprender a distinguir aquilo que sabe, aquilo que supõe e aquilo que desconhece.

---

## VI. Sistema perceptivo multimodal

Será responsável pelos sentidos artificiais do QUANTUM.

| Modalidade | Capacidades pretendidas |
|---|---|
| Texto | Ler, interpretar e relacionar documentos |
| Visão | Interpretar imagens, objetos e ambientes |
| Audição | Reconhecer voz, sons e eventos |
| Vídeo | Compreender movimentos e sequências |
| Tela | Interpretar interfaces e atividades autorizadas |
| Dados | Interpretar tabelas, bancos de dados e gráficos |
| Sensores | Receber informações dos dispositivos autorizados |
| Código | Interpretar programas e estruturas computacionais |

O objetivo é que essas modalidades compartilhem conhecimentos.

Uma informação aprendida por meio de um livro poderá auxiliar na interpretação de um vídeo, por exemplo.

---

## VII. Sistema de expressão e geração

Esse sistema permitirá que o QUANTUM transforme conhecimentos internos em diferentes formas de comunicação.

- Conversação escrita.
- Voz natural.
- Imagens.
- Vídeos.
- Diagramas.
- Gráficos.
- Simulações.
- Documentos.
- Apresentações.
- Programas.
- Interfaces.
- Experimentos virtuais.

Inicialmente, poderá utilizar modelos e ferramentas especializadas.

Progressivamente, a TEIA assumirá as competências nas quais demonstrar desempenho suficiente.

---

## VIII. Sistema executivo e autonomia

Será responsável por transformar decisões em ações concretas.

### Capacidades pretendidas

- Organizar arquivos.
- Gerenciar compromissos.
- Criar lembretes.
- Automatizar tarefas.
- Operar aplicativos autorizados.
- Controlar funções do computador e celular.
- Diagnosticar problemas.
- Desenvolver programas.
- Executar testes.
- Auxiliar em pesquisas.
- Organizar sua rotina.

### Níveis de autonomia

| Nível | Capacidade |
|---|---|
| A0 | Observar informações autorizadas |
| A1 | Explicar e recomendar |
| A2 | Preparar uma ação |
| A3 | Executar mediante autorização |
| A4 | Executar tarefas previamente delegadas dentro de limites |
| A5 | Coordenar rotinas delegadas, verificáveis e revogáveis |

Mesmo no nível mais avançado, o QUANTUM permanecerá submetido às permissões estabelecidas.

---

## IX. Guardião — Segurança e governança

O Guardião continuará sendo independente do mecanismo de inteligência.

Essa separação é fundamental para o desenvolvimento de um agente capaz de aprender e modificar estratégias.

```mermaid
flowchart TD
    A[QUANTUM propõe uma ação] --> B[Porta única de ação]
    B --> C[Guardião independente]
    C --> D{Autorização válida?}
    D -->|Sim| E[Executor isolado]
    D -->|Não| F[Recusar ou solicitar autorização]
    E --> G[Verificação do resultado]
    G --> H[Registro auditável]
    H --> I[Aprendizagem autorizada]
```

O Guardião deverá controlar:

- Permissões.
- Privacidade.
- Acesso aos dispositivos.
- Limites financeiros.
- Acesso à internet.
- Alterações de código.
- Integridade dos dados.
- Recuperação de falhas.
- Interrupção de emergência.

A TEIA poderá melhorar sua capacidade de raciocínio sem adquirir automaticamente novas permissões.

---

## X. Sistema metabólico computacional

Esta é uma das principais novidades que proponho incorporar ao projeto inteiro.

A partir das pesquisas sobre metabolismo cerebral, o QUANTUM deverá administrar dinamicamente os recursos disponíveis.

### Recursos monitorados

- Memória RAM.
- Processador.
- Armazenamento.
- Energia.
- Temperatura.
- Bateria.
- Tempo de execução.
- Comunicação de dados.
- Custos de APIs.
- Complexidade da tarefa.

### Modos de funcionamento

| Modo | Finalidade |
|---|---|
| Repouso | Manter apenas serviços essenciais |
| Econômico | Atividades simples e baixo consumo |
| Conversação | Interação cotidiana |
| Estudo | Explicações e recuperação de conhecimentos |
| Investigação | Raciocínio aprofundado |
| Científico | Simulações e experimentos |
| Consolidação | Reorganização de conhecimentos |
| Emergência | Preservação de dados e recuperação |

Pretendo que esse conceito seja aplicado desde o planejamento dos algoritmos.

Seu notebook, com i5-1135G7 e 8 GB de RAM, será uma referência importante para a avaliação.

---

## XI. Sistema de repouso e consolidação

Assim como o cérebro apresenta processos de consolidação durante o sono, proponho que o QUANTUM possua períodos de manutenção cognitiva.

Durante períodos de disponibilidade autorizada, poderá:

- Revisar conhecimentos recentes.
- Consolidar aprendizagens.
- Encontrar duplicações.
- Detectar contradições.
- Reorganizar conexões.
- Compactar informações.
- Revisar erros.
- Testar hipóteses.
- Preparar atividades de estudo.
- Atualizar índices.
- Avaliar o próprio desempenho.

Essas tarefas deverão respeitar o consumo de recursos e as preferências do usuário.

Com os dispositivos completamente desligados, o processamento dependerá de outro equipamento ativo ou de um serviço remoto autorizado.

---

## XII. Laboratório científico e evolução

O próprio desenvolvimento do QUANTUM deverá constituir uma plataforma permanente de pesquisa.

Esse laboratório compreenderá:

- Planejador científico.
- Pesquisador bibliográfico.
- Engenheiro de software.
- Gerador de experimentos.
- Ambiente isolado de testes.
- Avaliador independente, quando disponível.
- Auditor de segurança.
- Sistema de comparação entre versões.
- Memória científica.
- Controle de regressões.

```mermaid
flowchart TD
    A[Identificar limitação] --> B[Pesquisar]
    B --> C[Formular hipótese]
    C --> D[Definir critérios]
    D --> E[Implementar em isolamento]
    E --> F[Experimentar]
    F --> G[Avaliar]
    G --> H{Melhoria comprovada?}
    H -->|Sim| I[Submeter à validação]
    H -->|Não| J[Registrar resultado]
    J --> B
    I --> K[Integrar quando autorizado]
    K --> A
```

Isso permitirá o desenvolvimento progressivo de mecanismos de autoaperfeiçoamento com controle de versões, avaliação e reversibilidade.

---

# 4. Universidade Pessoal dentro do QUANTUM

A Universidade Pessoal terá uma função dupla.

Será seu ambiente de formação intelectual e uma das fontes de aprendizagem supervisionada da TEIA.

```mermaid
flowchart TD
    A[Universidade Pessoal] --> B[Currículo]
    A --> C[Idiomas]
    A --> D[Laboratórios]
    A --> E[Pesquisa científica]

    B --> F[Experiência de aprendizagem]
    C --> F
    D --> F
    E --> F

    F --> G[Aprendizagem de Usuário]
    F --> H[Conhecimentos candidatos da TEIA]

    H --> I[Verificação científica]
    I --> J[Memória validada]
    J --> K[Tutoria personalizada]
    K --> F
```

## Como vocês aprenderão juntos

Imagine que você esteja estudando eletromagnetismo.

| Você | QUANTUM |
|---|---|
| Estuda o conceito | Organiza representações conceituais |
| Resolve problemas | Verifica estratégias matemáticas |
| Formula hipóteses | Identifica relações possíveis |
| Realiza experimentos | Compara previsões com resultados |
| Comete erros | Identifica dificuldades |
| Apresenta dúvidas | Detecta lacunas de conhecimento |
| Aprende | Revisa os conhecimentos autorizados |

O domínio pedagógico do estudante deverá permanecer separado do grau de confiança científica da TEIA. Seu erro em uma atividade, por exemplo, não poderá transformar uma afirmação falsa em conhecimento consolidado.

---

# 5. Estrutura do aplicativo QUANTUM

A complexidade interna deverá permanecer praticamente invisível para você.

Considerando sua preferência por uma interface minimalista, proponho seis áreas principais.

| Área | Conteúdo |
|---|---|
| **QUANTUM** | Conversação, voz, solicitações e assistência |
| **Universidade** | Formação, idiomas, trilhas e avaliações |
| **Biblioteca** | Documentos, conhecimentos e referências |
| **Laboratório** | Experimentos, simulações e projetos |
| **Organização** | Agenda, lembretes, arquivos e automações |
| **Sistema** | Dispositivos, permissões, desempenho e configurações |

A tela inicial será o próprio QUANTUM.

As demais funcionalidades poderão ser acessadas pela interface ou por uma solicitação natural.

> Quantum, vamos continuar meus estudos de física.

> Quantum, encontre uma relação entre o que estudei ontem e o desenvolvimento da TEIA.

> Quantum, investigue por que meu computador está lento.

> Quantum, organize minha semana considerando meus compromissos.

---

# 6. Integração entre computador, celular e serviços externos

Proponho uma arquitetura distribuída com prioridade para o processamento local.

```mermaid
flowchart TD
    A[QUANTUM] <--> B[Computador]
    A <--> C[Celular Android]

    B <--> D[Sincronização protegida]
    C <--> D

    B --> E[Processamento aprofundado]
    B --> F[Memória e laboratório]

    C --> G[Interação e sensores]
    C --> H[Processamento leve offline]

    D <--> I[Servidor pessoal opcional]
    A -.-> J[Modelos externos autorizados]
```

| Ambiente | Responsabilidade principal |
|---|---|
| Computador | Processamento mais complexo, programação e experimentação |
| Celular | Mobilidade, percepção e interação cotidiana |
| Servidor opcional | Continuidade e processamento quando os dispositivos estiverem indisponíveis |
| TEIA local | Conhecimento e raciocínio próprio |
| Serviços externos | Complementação de capacidades específicas |

Cada dispositivo deverá conseguir realizar funções essenciais independentemente da conexão.

---

# 7. Como o QUANTUM será alimentado

O projeto precisará de uma arquitetura contínua de aquisição de conhecimentos.

### Fontes de aprendizagem

- Universidade Pessoal.
- Livros e documentos autorizados.
- Artigos científicos.
- Materiais educacionais.
- Conversas autorizadas.
- Experiências realizadas.
- Resultados de ferramentas.
- Bancos de dados.
- Programação.
- Imagens, vídeos e áudios.
- Experimentos próprios.
- Correções humanas.
- Conhecimentos produzidos por outros modelos e posteriormente verificados.

### Classificação epistemológica

Proponho que cada afirmação possa receber uma classificação.

| Estado | Significado |
|---|---|
| Desconhecido | Informação insuficiente |
| Observado | Registro de uma ocorrência |
| Hipótese | Explicação candidata |
| Inferido | Conclusão obtida por raciocínio |
| Corroborado | Sustentado por evidências |
| Contestado | Existem evidências conflitantes |
| Refutado | Evidências demonstram inadequação |
| Superado | Uma revisão posterior substituiu a formulação anterior |

Isso conecta diretamente a arquitetura do QUANTUM com os estudos de epistemologia da Universidade Pessoal.

---

# 8. Relação entre as inteligências artificiais

Durante o desenvolvimento, utilizaremos uma arquitetura híbrida.

| Inteligência | Responsabilidade proposta |
|---|---|
| ChatGPT | Planejamento científico, ensino e arquitetura |
| Codex | Engenharia, implementação, experimentação e testes |
| Claude | Desenvolvimento complementar e auditoria |
| Gemini | Pesquisa, análise multimodal e verificação bibliográfica |
| TEIA | Desenvolvimento da inteligência própria |
| QUANTUM | Coordenação e integração das capacidades |
| Usuário | Direção, objetivos, estudo, criatividade e autorização |

A migração de capacidades para a TEIA deverá ocorrer conforme os resultados experimentais.

### Evolução pretendida

```mermaid
flowchart TD
    A[Dependência de modelos externos]
    A --> B[Integração de modelos especializados]
    B --> C[TEIA recupera e organiza conhecimentos]
    C --> D[TEIA resolve tarefas específicas]
    D --> E[TEIA assume competências validadas]
    E --> F[TEIA como modelo principal]
    F --> G[Serviços externos opcionais]
```

A independência completa permanecerá como objetivo de pesquisa, condicionado às capacidades efetivamente demonstradas.

---

# 9. Organização proposta do código

Os componentes existentes deverão ser preservados e reorganizados progressivamente, evitando reescritas desnecessárias.

| Módulo lógico | Responsabilidade |
|---|---|
| `nucleo/` | Coordenação cognitiva |
| `teia/` | Inteligência própria |
| `memoria/` | Armazenamento e recuperação |
| `atencao/` | Seleção contextual |
| `aprendizagem/` | Adaptação e consolidação |
| `percepcao/` | Entrada multimodal |
| `expressao/` | Geração multimodal |
| `execucao/` | Ferramentas e automações |
| `guardiao/` | Segurança independente |
| `recursos/` | Gestão computacional |
| `consolidacao/` | Manutenção cognitiva |
| `universidade/` | Formação e idiomas |
| `laboratorio/` | Pesquisa e experimentação |
| `sincronizacao/` | Comunicação entre dispositivos |
| `interface/` | Experiência do usuário |
| `adaptadores/` | Integrações externas |
| `avaliacoes/` | Métricas e experimentos |
| `testes/` | Validação de software |
| `docs/` | Documentação e memória científica |

Esses são limites funcionais propostos. A estrutura física definitiva dependerá do levantamento das versões atuais.

---

# 10. Planejamento geral de desenvolvimento

Proponho organizar o projeto em dez grandes fases, permitindo que algumas avancem simultaneamente.

| Fase | Objetivo |
|---|---|
| **01 — Unificação** | Inventariar, preservar e conectar os componentes existentes |
| **02 — Fundação** | Segurança, memória revisável, recursos e comunicação |
| **03 — Cognição** | Ativação seletiva, integração temporal e plasticidade |
| **04 — Conhecimento** | Aquisição, representação, verificação e aprendizagem |
| **05 — Linguagem** | Compreensão, comunicação, matemática e programação |
| **06 — Percepção** | Integração multimodal |
| **07 — Educação** | Universidade Pessoal e aprendizagem compartilhada |
| **08 — Autonomia** | Ações autorizadas no computador e celular |
| **09 — Evolução** | Pesquisa, experimentação e autoaperfeiçoamento supervisionado |
| **10 — Generalização** | Integração das competências e investigação de inteligência geral |

As fases não exigem que esperemos o desenvolvimento completo da TEIA para utilizar o aplicativo ou estudar na Universidade Pessoal.

## Prioridades imediatas

Eu colocaria quatro frentes em desenvolvimento paralelo.

| Frente | Primeira entrega |
|---|---|
| **TEIA** | Validar a busca seletiva e desenvolver memória associativa persistente |
| **QUANTUM** | Consolidar a coordenação cognitiva e verificar a segurança da execução |
| **Universidade** | Completar o fluxo real de aprendizagem e avaliação |
| **Aplicativo** | Unificar a experiência do celular e computador |

O primeiro grande marco deverá ser uma demonstração integrada em que você faça uma pergunta sobre uma aula, o QUANTUM recupere evidências, a TEIA relacione conceitos, apresente uma resposta verificável e consiga revisá-la quando a fonte for corrigida.

---

# 11. Como mediremos a evolução do QUANTUM

Proponho avaliar o projeto por oito dimensões.

| Dimensão | O que medir |
|---|---|
| Inteligência | Resolução de problemas inéditos |
| Conhecimento | Precisão, cobertura e retenção |
| Aprendizagem | Quantidade de exemplos necessários |
| Eficiência | Memória, energia, armazenamento e operações |
| Velocidade | Tempo de resposta e execução |
| Autonomia | Tarefas concluídas corretamente |
| Segurança | Ações indevidas e falhas de autorização |
| Generalização | Transferência entre diferentes domínios |

Um indicador experimental de eficiência poderá ser:

\[
\eta_E=\frac{\text{Problemas resolvidos corretamente}}
{\text{Energia consumida em joules}}
\]

Também poderemos medir:

\[
\eta_M=\frac{\text{Problemas resolvidos corretamente}}
{\text{Memória utilizada em MiB}}
\]

Essas métricas precisarão ser comparadas em tarefas equivalentes e acompanhadas de qualidade, segurança e dificuldade. Nenhuma delas isoladamente mede inteligência geral.

---

# 12. Minha conclusão sobre o futuro do projeto

A principal mudança que proponho está na própria concepção do QUANTUM.

Até aqui, desenvolvemos diferentes componentes que possuem objetivos complementares. Agora podemos organizá-los segundo uma arquitetura cognitiva compartilhada.

| Componente | Identidade dentro do projeto |
|---|---|
| **QUANTUM** | O sistema completo e sua coordenação |
| **TEIA** | A inteligência própria em desenvolvimento |
| **Memória** | A continuidade do conhecimento e das experiências |
| **Universidade Pessoal** | O ambiente de formação intelectual |
| **Laboratório** | A capacidade de investigar e experimentar |
| **Guardião** | A garantia de controle e segurança |
| **Aplicativo** | A comunicação entre você e o sistema |
| **PC e celular** | Os ambientes físicos de operação |
| **Usuário** | A direção, os objetivos e a autoridade do projeto |

Minha hipótese científica central para a próxima geração do QUANTUM é que podemos investigar o desenvolvimento de capacidades cognitivas crescentes combinando **representação relacional do conhecimento, processamento seletivo, aprendizagem contínua, integração multimodal, controle de recursos e experimentação científica permanente.**

Essa proposta preserva o núcleo original do QUANTUM, incorpora as pesquisas neurocientíficas e estabelece um caminho para que a TEIA se torne progressivamente sua inteligência principal.

É uma proposta arquitetural. As novas capacidades descritas ainda precisam ser implementadas e validadas experimentalmente.

**O objetivo final é construir um QUANTUM que possa estudar com você, aprender com você, investigar ao seu lado, ajudá-lo a executar suas ideias e evoluir ao longo dos anos, mantendo você no controle.**
