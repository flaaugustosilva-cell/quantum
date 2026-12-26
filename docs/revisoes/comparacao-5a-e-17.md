# Comparação dos ramos 5a e 17 com ac5d98b

## Resumo

**Aproveitar parte dos dois ramos.** Não encontrei falha crítica ou alta. O maior risco para o Flavio é receber um resultado errado com aparência de conta certa. As duas calculadoras devolveram zero para uma expressão que vale 1.

| Ramo | Decisão | Motivo |
| --- | --- | --- |
| 5a · tabela de comandos | Aproveitar a tabela, as ações, os nove testes e a descrição da tabela. Manter os demais avanços de `ac5d98b`. | As 11 formas continuam levando às mesmas oito ações. As 69 verificações do núcleo coincidiram antes e depois. Há três arquivos em conflito e nenhum dos dois registros antigos de `main.py` serve para a combinação. |
| 17 · calculadora científica | Manter a calculadora de `ac5d98b`. Aproveitar `abs`, `exp`, `log2`, a recusa explícita de números fora da base decimal e os testes correspondentes. Adaptar a leitura de `1e-3*2` com verificação de limites. | A tarefa 17 já aparece em `HISTORICO.md:21` de `ac5d98b`. A solução atual exige unidade de ângulo, reconhece português, cita CODATA 2022 e calcula a energia de repouso com `**2`. A junção tem seis arquivos em conflito. |

No 17, deixaria de fora a escolha automática de radianos, os símbolos físicos soltos e a segunda tabela de constantes. Adiaria `tan` até tratar os ângulos em que a tangente não existe. `rad` como conversão é opcional, pois a versão atual já recebe graus diretamente.

## Versões conferidas

Após `git fetch`, fiz `git checkout --detach ac5d98b` e conferi `git rev-parse HEAD`. As duas comparações deram a mesma base pelo `git merge-base`.

| Referência | Commit |
| --- | --- |
| `origin/claude/project-thread-fpz6s6` · atual nesta revisão | `ac5d98b66bf6cd19baf6d65774e27aff58c81c8b` |
| `origin/5a-tabela-comandos` · 5a | `4b64ac4e7c66c73fe57e1250e74ca8f8a0c4f248` |
| `origin/17-calculadora-cientifica` · 17 | `c87a9ce022fa92c5ef647dddb111a192be8e2194` |
| Base comum · antes | `1ad5a79897c4afa30419707ab36045ef8fc1f344` |

O 5a mantém a calculadora da base. O 17 mantém os comandos da base. Por isso comparei as duas implementações científicas entre si e conferi a tabela primeiro com a base e depois com a versão atual.

## Calculadora

Passei **as mesmas 180 entradas** pelo orquestrador de cada versão e repeti pelo núcleo com a memória simulada. Os resultados coincidiram com os do respectivo orquestrador. Interrompi o caminho de conversa antes de qualquer modelo.

| Resultado da entrada | Atual | 17 |
| --- | ---: | ---: |
| Devolveu número, inclusive nos casos de erro silencioso | 71 | 72 |
| Explicou um erro de cálculo localmente | 45 | 34 |
| Ficou fora da calculadora | 64 | 74 |

Os números medem cobertura da amostra. Uma resposta numérica pode estar errada. **Fora** indica que o assistente seguiria para a conversa. **Erro** indica que a calculadora reconheceu o pedido e parou com uma mensagem. A tabela mostra exemplos da amostra. Arredondei alguns valores para facilitar a leitura.

### Operações, ângulos e funções

| Mesma entrada | Atual | 17 | Melhor neste ponto |
| --- | --- | --- | --- |
| `2+3*4` e `-2**2` | 14 e −4 | 14 e −4 | Empate |
| `2^3`, `5//2`, `5%2`, `2,5+1` | Fora | Fora | Empate. Potência usa `**` e decimal usa ponto |
| `sqrt(144)` | 12 inteiro | 12,0 | Empate no valor |
| `raiz(144)`, `RAIZ(81)` | 12 e 9 | Fora | Atual, aceita português e maiúsculas |
| `sqrt(-1)`, `log(0)` | Explica cada erro | Erro de domínio | Atual, mensagem mais clara |
| `log(1000)`, `ln(1)` | 3 e 0 | 3 e 0 | Empate |
| `log(8, base=2)` | 3 | Fora | Atual, aceita base escolhida |
| `log(2,5)` | Erro com dica sobre ponto e base | Fora | Atual, explica a ambiguidade |
| `log2(8)`, `ln(e)` | Fora | 3 e 1 | 17, atalhos matemáticos |
| `abs(-3)`, `exp(1)` | Fora | 3 e ≈ 2,71828 | 17 |
| `sen(30 graus)`, `sin(30°)`, `SENO(30 GRAUS)` | 0,5 | Fora | Atual |
| `cosseno(60°)`, `cos(90°)` | 0,5 e 0 | Fora | Atual |
| `sin(30)`, `cos(60)` | Pede a unidade | ≈ −0,9880 e −0,9524 em radianos | Atual, evita confundir graus com radianos |
| `sin(pi/2)`, `cos(pi)` | Pede a unidade | 1 e −1 | 17 em concisão para quem já trabalha em radianos |
| `sin(pi/2 rad)`, `sen(π/2 radianos)`, `cos(pi rad)` | 1, 1 e −1 | Fora | Atual, unidade explícita |
| `sin(rad(30))`, `rad(180)` | Fora | ≈ 0,5 e π | 17, conversão em separado |
| `tan(0)`, `tan(pi/2)` | Fora | 0 e ≈ 1,63 × 10¹⁶ | 17 só no primeiro. Nenhuma dá o aviso correto no segundo |
| `1/cos(pi/2)` | Pede a unidade | ≈ 1,63 × 10¹⁶ | Atual, evita a resposta enganosa |
| `1/cos(pi/2 rad)` | Erro de divisão por zero | Fora | Atual |
| `sin(1e100 rad)` | Erro de ângulo grande demais | Fora | Atual, explica o limite de 10⁹ |
| `sin(1e100)` | Pede a unidade | ≈ −0,38064 | Atual, evita sugerir precisão nesse ângulo |

### Constantes, notação e limites

| Mesma entrada | Atual | 17 | Melhor neste ponto |
| --- | --- | --- | --- |
| `pi`, `quanto é pi?` | Fora | Fora | Empate. A função interna conhece π, mas o orquestrador exclui nomes soltos |
| `pi*2` | ≈ 6,28319 | ≈ 6,28319 | Empate |
| `π*2`, `PI*2` | ≈ 6,28319 | Fora | Atual |
| `c` | Fora | Fora | Empate no assistente |
| `c*1` | Fora | 299792458 com fonte | 17 em concisão |
| `const(c)` | 299792458 com fonte | Fora | Atual, identifica o símbolo físico |
| `const(G)`, `const(g)` | 6,67430 × 10⁻¹¹ e 9,80665 | Fora | Atual nessa forma |
| `G*1`, `g*1` | Fora | Os mesmos dois valores | 17 nessa forma. Ambas distinguem maiúsculas |
| `const(e)` | Carga elementar, 1,602176634 × 10⁻¹⁹ C | Fora | Atual para a carga com esse símbolo |
| `q_e*1`, `e+1` | Fora | Carga elementar e ≈ 3,71828 | 17 distingue a carga do número de Euler |
| `const(m_p)`, `const(eps0)` | Massa do próton e permissividade, com unidades e fontes | Fora | Atual |
| `const(Z)` | Erro com lista de símbolos | Fora | Atual |
| `const(m_e)*const(c)**2` | ≈ 8,187105788 × 10⁻¹⁴, com fontes | Fora | Atual para a fórmula escrita com potência |
| `m_e*c**2`, `m_e*c*c` | Fora | Erro de limite na primeira. ≈ 8,187105777 × 10⁻¹⁴ na segunda | 17 apenas com a multiplicação repetida nessa grafia |
| `1e-3` | Fora | Fora | Empate no assistente. Internamente só o 17 lê 0,001 |
| `(1e-3)`, `1e-3*2`, `6.02e23*2` | Fora | 0,001, 0,002 e 1,204 × 10²⁴ | 17, notação científica sem função |
| `sqrt(1e-6)`, `pi*1e-3` | 0,001 e ≈ 0,00314159 | Idem | Empate |
| `1/0`, `0/0`, `0**-1`, `1/(pi-pi)` | Erro de divisão por zero | Mesmo erro | Empate |
| `10**100`, `10000**100` | Inteiros de 101 e 401 dígitos | Idem | Empate |
| `10**101`, `10001**2`, `2**(10**50)` | Erro de limite | Mesmo erro | Empate para potências inteiras |
| Onze fatores `9999**99` unidos por `*` | Erro, resultado acima de 10.000 bits | Mesmo erro | Empate, sem travar |
| `sqrt(10**100*10**100*10**100*10**100)` | 10²⁰⁰ exato | Erro de limite | Atual, reconhece o quadrado perfeito |
| `sqrt(1e999)` | Erro de limite | Erro de valor não finito | Empate |
| `sqrt(1e-400)*1e200` | 0 | 0 | Nenhuma. Vale 1 |
| `1+` repetido 49 vezes, seguido de `10` ou `100` | 59 com 100 caracteres. Fora com 101 | Idem | Empate |
| `sqrt(0x10)`, `sqrt(0b100)` | 4 e 2 | Fora | 17 para manter só a escrita decimal |
| `sqrt(x)`, `sqrt(True)`, `sqrt(9).real`, `math.sin(1)` | Fora | Fora | Empate, lista fechada nesses casos |

A atual tem 12 constantes físicas em `calculator.py:57–80`. O 17 tem dez físicas mais π e Euler em `calculator.py:49–75`. As duas informam as unidades de cada constante usada. Nenhuma deduz a unidade final da expressão. O planejador continua restrito à aritmética básica nas duas (`planejador.py:82,232–234,662–663`).

## Falhas e limitações que conferi

As linhas são as de cada versão indicada. Usei respostas locais e dados fictícios.

### 1. Números extremos viram zero e escondem o erro

**Média · Ambas · Reproduzi.** Atual em `calculator.py:109–114,310–313,331,390–392`. No 17 em `calculator.py:133–136,152,230–232`.

1. Digite `sqrt(1e-400)*1e200`. A raiz deveria ser 10⁻²⁰⁰. A multiplicação deveria dar 1. As duas devolveram 0.
2. Digite `1e308/1e309*pi`. Deveria dar π/10, aproximadamente 0,314159. As duas devolveram 0 de novo.

O primeiro número minúsculo vira zero na leitura. No segundo caso, o divisor vira infinito. O resultado final parece válido.

**Correção mínima.** Recusar números que se tornem infinitos na leitura ou que, apesar de diferentes de zero, sejam convertidos em zero. Conferir também resultados intermediários antes de usá-los.

### 2. A tangente de 90 graus ganha um valor finito

**Média · 17 · Reproduzi.** `calculator.py:82–94,179–187`.

1. Digite `tan(pi/2)` e depois `tan(rad(90))`.
2. As duas deram `1.633123935319537e+16`. A tangente de 90° é indefinida. O arredondamento de π deixa o cosseno ligeiramente diferente de zero. `1/cos(pi/2)` produziu o mesmo número.

**Correção mínima.** Antes de oferecer a tangente, tratar os múltiplos ímpares de 90° em graus e os casos equivalentes em radianos dentro da precisão do ângulo. Avisar quando o valor for indefinido ou impreciso. Evitar um corte fixo que apague ângulos próximos ainda distinguíveis.

### 3. Duas bases no mesmo logaritmo dão uma resposta arbitrária

**Média · Atual · Reproduzi.** `calculator.py:267–277`.

1. Digite `log(8,base=2,base=4)`. Sai 1,5.
2. Inverta a ordem para `log(8,base=4,base=2)`. Sai 3.

Ao guardar os argumentos pelo nome, a última base apaga a anterior.

**Correção mínima.** Verificar a quantidade de argumentos nomeados antes de montar a tabela. Para `log`, aceitar no máximo um, chamado `base`.

### 4. O limite da potência impede a fórmula de energia com a velocidade da luz

**Baixa · 17 · Reproduzi.** `calculator.py:55–56,147–152` e `tests/test_t17_calculadora_cientifica.py:69–75`.

1. Digite `m_e*c**2`. O 17 recusa porque o valor de `c` passa de 10.000.
2. Digite `m_e*c*c`. A conta funciona. O teste que menciona `c**2` verifica só as fontes.

**Correção mínima.** Adotar o tratamento da atual para potências científicas de valores com ponto flutuante, conservando os limites dos inteiros e a conferência de resultados finitos. Testar a fórmula inteira.

### 5. A constante dos gases está arredondada e aparece como exata

**Baixa · 17 · Reproduzi.** `calculator.py:63–68,100–110`.

1. Calcule `N_A*k_B`. Sai 8,31446261815324. Conferi o produto também com aritmética decimal.
2. Calcule `R-N_A*k_B`. Sai aproximadamente −1,53 × 10⁻¹⁰. A tabela mostra apenas 8,314462618 e a fonte diz “exato”. Com `const(R)-const(N_A)*const(k_B)`, a atual devolveu 0.

**Correção mínima.** Usar o produto com todos os dígitos da tabela atual ou avisar que o valor mostrado foi arredondado.

### 6. A versão atual aceita formas numéricas diferentes conforme o resto da conta

**Baixa · Atual · Reproduzi.** A recusa de notação com expoente sem uma função ou π é intencional, conforme o teste citado na seção de junções. A diferença de bases é uma questão separada. Veja `calculator.py:91–92,216–221,310–313,371–382`. O 17 trata as bases em `calculator.py:96–97,209–217`.

1. Digite `1e-3*2`. A conta fica fora. Com `pi*1e-3`, o mesmo tipo de número é reconhecido.
2. Digite `0x10+1`. Fica fora. Em `sqrt(0x10)`, o valor hexadecimal entra como 16 e a raiz dá 4. O mesmo ocorre com binário e octal.

É uma diferença nos formatos numéricos, sem evidência de execução de código.

**Correção mínima.** Reconhecer a notação decimal com expoente por si só e recusar os prefixos `0x`, `0o` e `0b` antes de interpretar a conta, mantendo a lista fechada de funções.

### 7. A indicação de que a fonte fica só na tela é incorreta

**Baixa · 17 · Reproduzi com memória simulada.** `orchestrator.py:335–339` e `main.py:5055–5069`.

1. Digite `c*1`. O orquestrador acrescenta a fonte à resposta.
2. Confira a chamada de gravação da resposta. Ela recebe o mesmo texto com a fonte, apesar do comentário “só na tela”. A atual também guarda o texto de `const(c)` (`main.py:5094–5108`). São dados públicos da tabela. Não constatei envio externo.

**Correção mínima.** Corrigir o comentário do 17 se esse trecho for aproveitado. O registro da resposta da calculadora está previsto em `calculator.py:15–18`.

### 8. O teste do 5a não cobre a explicação de áudio que passa pelo modelo local

**Baixa · 5a · Li o teste e reproduzi com uma função falsa.** `tests/test_5a_tabela_comandos.py:129–140` e `main.py:819–835,874–882,2148–2154`.

1. O teste substitui toda a função de áudio e verifica se `gerar_resposta` foi chamada.
2. Simule um diagnóstico bem-sucedido e use `audio explicar`. A função real solicita uma vez `gerar_analise` ao provedor local. Com `audio`, não solicita. O comportamento já existia.

**Correção mínima.** Deixar claro que o teste cobre o modelo de conversa e acrescentar um caso com diagnóstico e análise local simulados. Conferir o portão, a ausência de gravação na memória e a diferença entre os dois comandos.

## Tabela de comandos

Comparei a saída, o retorno, as perguntas, as chamadas ao portão e à análise local simulada e as tentativas de gravação de memória. Foram **69 casos por versão** em quatro cópias. A base e o 5a coincidiram em 69 de 69. A atual e o código combinado com o 5a também coincidiram em 69 de 69.

| Entrada | Resultado antes e depois da troca para a tabela | Linhas antigas em `1ad5a79/main.py` → linhas da ação em `4b64ac4/main.py` |
| --- | --- | --- |
| `status` | Mesma versão, situação do provedor, modo automático, contagem e localização simulada | 4501 → 2145 |
| `provedores` | Mesma lista de provedores e situação de cada um | 4502 → 2146 |
| `fatos` | Mesmos fatos fictícios do usuário e do QUANTUM | 4503 → 2147 |
| `sistema` | Um pedido de `estado_sistema` ao portão e o mesmo resumo | 4504 → 2148 |
| `audio`, `audio status`, `diagnostico audio` | Um pedido de `estado_audio`, sem explicação | 4523–4525 → 2149–2151 |
| `audio explicar`, `diagnostico audio explicar` | Mesmo pedido, com explicação local se houver diagnóstico disponível | 4534–4536 → 2152–2154 |
| `ajuda` | Mesma lista da versão em uso | 4654–4664 → 2155 |
| `versao` | `QUANTUM v1.52.0` | 4654–4664 → 2156 |

O teste incluiu 38 entradas válidas, 12 casos de recusa ou erro do portão, cinco casos sem suporte a áudio e 14 entradas fora da tabela. Nestas últimas, interrompi o fluxo na etapa de sugestões. `Ajuda!` e `VERSÃO!!` funcionaram. `status.`, `ajuda?`, `diagnóstico audio` e `audio  explicar` continuaram fora. Comparei ainda o reconhecimento de 9.207 variações geradas com as condições antigas e não encontrei diferença.

Ao comparar o **5a isolado** diretamente com a atual, só as cinco formas testadas de `ajuda` deram texto diferente. A atual acrescenta a busca na biblioteca, a conferência de auditoria e exemplos de contas. Também atualiza as explicações de `agir`, `criar nota` e `desfazer` (`comandos.py:19,29,38–43,105–115`). O Git preservou essas mudanças junto com a tabela na simulação.

## Junções simuladas em cópia

Usei `git merge-tree --write-tree --name-only` em um repositório temporário com acesso de leitura aos objetos originais. Comparei separadamente `ac5d98b` com cada ponta. Nos dois casos o Git devolveu 1 por conflito. As linhas abaixo são dos arquivos **com as marcas da simulação**. Não resolvi nem enviei essas junções.

### 5a · três arquivos, três trechos

| Arquivo e linhas | Conflito e menor ajuste futuro |
| --- | --- |
| `BACKLOG.md:39–46` | Os estados das etapas 02.2 e 02.3 diferem. O lado atual já inclui a 02.4. Preservar a situação atual das três. |
| `HISTORICO.md:3–37` | Os dois lados acrescentaram relatos no topo. Conservar os atuais e registrar só a adoção efetiva do 5a. |
| `manifesto_governanca.json:52–58` | Conflito nas referências de `main.py` e `melhorias.py`. Preservar a de `melhorias.py` da atual e conferir o `main.py` final pelo procedimento de governança. |

**Risco de integração médio · Reproduzi.** Na cópia, o Git combinou `main.py` e `comandos.py` sem conflito de texto. Calculei a identificação do `main.py` combinado com finais de linha normalizados, como em `tests/test_020_governanca.py:35–38,65–81`. Começa por `aef13b2ac2ff`. A atual registra `3b56cab9307a` e o 5a registra `56667b86c041`. Escolher qualquer um dos dois blocos inteiros deixa a verificação incorreta. Os testes de comandos não substituem essa conferência.

O Git também aplicou sozinho a marca de tarefa feita em `BACKLOG.md:62` e a mudança do aviso do guardião em `HISTORICO.md:39`. Deixaria esses registros antigos de fora. Aproveitaria `comandos.py:62–94`, `main.py:12,2140–2157,4521–4526` com a retirada das condições substituídas, `ARQUITETURA.md:10` e `tests/test_5a_tabela_comandos.py` do 5a. A cópia combinada preservou a busca local, a conferência de auditoria e a chamada atual de `agir` em `main.py:4385,4444,4582`.

### 17 · seis arquivos, onze trechos

| Arquivo e linhas | Conflito e menor ajuste futuro |
| --- | --- |
| `ARQUITETURA.md:20–24` | Duas descrições da calculadora. Manter a atual e documentar só funções adotadas. |
| `BACKLOG.md:91–95` | A atual já retirou os itens 17 e 18. Não reabrir tarefas concluídas. |
| `HISTORICO.md:3–36` | O 17 traz outra conclusão para a mesma tarefa. Preservar a história da versão atual. |
| `calculator.py:25–41,418–456,476–493` | Divergem a explicação, o tratamento de nomes e funções e o filtro de entrada. Acrescentar só as funções escolhidas à lista atual. |
| `orchestrator.py:8–17,344–354,416–429` | Divergem importações, exibição de fontes e identificação de uma conta. Manter o caminho atual, inclusive o preparo dos ângulos. |
| `tests/test_t17_calculadora_cientifica.py:1–5,10–350` | Os dois lados criaram o mesmo arquivo com expectativas diferentes. Preservar os 25 testes atuais e adaptar os casos úteis dos 18 do ramo. |

**Risco de integração médio · Vi as sobreposições na cópia e analisei os efeitos por leitura.** Mesmo escolhendo um lado em cada marca, sobram incompatibilidades.

1. O Git conserva duas definições de `fontes_das_constantes` em `calculator.py:112,356` da simulação. A segunda substitui a primeira e devolve texto. O formatador do 17 espera uma lista e pode separar a fonte letra por letra. Manter uma só definição e seu formatador.
2. Se for escolhido o filtro do 17, a variável `cientifica` deixa de ser definida, mas continua em uso nas linhas 498–500. O mesmo vale para o uso de `preparar_expressao` em `orchestrator.py:410` se forem escolhidas as importações do 17. Preservar as duas partes do caminho atual.
3. Em `ac5d98b`, `tests/test_t17_calculadora_cientifica.py:153–163` exige a recusa de `abs(-1)` e `2e3 + 1`. No 17, as linhas 88–92 fixam outra lista de funções. Adotar esses formatos seria uma mudança deliberada. Atualizar os casos correspondentes e manter os testes de recusa dos demais nomes.

## Testes e limites

Usei Python 3.14.10 no Linux. Na seleção direta, rodei `test_a1_comandos`, `test_calculator`, `test_main_calculator` e `test_orchestrator`, mais `test_5a_tabela_comandos` e `test_t17_calculadora_cientifica` onde existiam.

| Cópia | Testes diretos aprovados | Falhas, erros ou pulos |
| --- | ---: | ---: |
| Base `1ad5a79` | 60 | 0 |
| 5a | 69 | 0 |
| Atual | 85 | 0 |
| 17 | 78 | 0 |
| Atual com o código combinado do 5a | 94 | 0 |

Na seleção ampliada com `unittest`, excluí antes de rodar todos os módulos que importam os scripts `avaliar_*.py`. A primeira tentativa teve erros de permissão ao abrir conexões locais entre processos, 67 na atual e 60 em cada ramo. Repeti com permissão para os testes locais e com a rede externa bloqueada pela suíte. Os números finais abaixo já incluem os testes diretos dessas versões.

| Versão | Módulos incluídos | Total | Passaram | Falhas ou erros | Pulados |
| --- | ---: | ---: | ---: | ---: | ---: |
| Atual | 129 de 142 | 3.131 | 3.107 | 0 | 24 |
| 5a | 121 de 133 | 2.953 | 2.929 | 0 | 24 |
| 17 | 121 de 133 | 2.962 | 2.938 | 0 | 24 |

## O que não testei

- Em cada versão, 18 testes ficaram sem tela ou Tk utilizável, cinco dependiam da trava do Windows e um precisava criar uma junção de pastas. Os módulos excluídos por importarem avaliações não entram nesses 24.
- Não usei aparelhos, diagnósticos reais do Windows, dados pessoais, modelos ou serviços externos. Conferi as constantes pelas tabelas do código e pelas relações matemáticas entre elas, sem consulta externa ao CODATA.
- Não executei a mistura do 17 com conflitos de código. No 5a rodei só a seleção direta sobre os arquivos combinados. Não alterei o manifesto nem validei uma junção pronta para entrar na versão principal.
