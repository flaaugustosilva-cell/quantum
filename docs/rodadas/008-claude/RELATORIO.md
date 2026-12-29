# Relatório da rodada 008 · Claude · 28/12/2026

## 1. Resumo executivo

QUANTUM 1.6, Universidade 1.5, TEIA 1.0. Entrou a primeira resposta presa à fonte: quando a fonte é corrigida, a
conclusão antiga fica marcada como superada, é refeita e o que não dependia dela continua igual. Há um comando no PC
(`ensaio fontes`) e um cartão na Universidade, com dados fictícios. É um ensaio pequeno: só velocidade média, em frases
de um formato fixo. Nada foi juntado na `main` nem publicado. A digital continua desligada.

## 2. Modelo e configuração

Pedido: Claude Opus com esforço máximo. A conversa principal rodou em **Claude Sonnet 5.6**, e o nível de esforço não
pôde ser conferido por ela. A revisão independente rodou em **Claude Opus 5.6**, num subagente só de leitura.

## 3. Situação inicial

Base `d680925` (`codex/rodada-007`, PR 51, CI verde). PRs 43 a 51 em rascunho, encadeados. `main` em `431d050`.
Ramo desta rodada: `claude/rodada-008`, em uma pasta própria (`Q008`).

## 4. Auditoria das atualizações da 007

Leitura de `d69e784..d680925` e impactos diretos. Cadastro isolado e clientes locais do `ai_engine`: sem achado. O
revisor Opus também não achou nada crítico, alto ou médio em `ai_engine.py`, `celular_guardiao.py` e no conferidor.

## 5. Problemas encontrados

| Gravidade | Onde | Problema | Origem |
|---|---|---|---|
| Baixo | `avaliar_verificador.py` | O cliente local da medição ainda levava a credencial da nuvem até `127.0.0.1` | anterior à 007, ficou fora da correção |
| Baixo | `ferramentas/conferir-tudo.ps1` | Falha na auditoria aparecia como "FALHOU: -c" | 007 |
| Baixo | Android `TelaGuardiao.respondido` | Pedido que chega durante o envio de outra resposta fica sem aviso e vence | PR 50 |
| Moderado (biblioteca) | Pillow ≤ 13.0.0, `ImageMath` ([GHSA-rr9w-vmjp-9cg9](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9)) | Divisão por zero derruba o processo. Sem versão corrigida. O QUANTUM não usa `ImageMath` | externa |

O PR 50 (Android) tem o CI reprovado nos passos "Universidade" e "Suíte do QUANTUM" em `3da71e1`. A causa não foi
investigada nesta rodada, e o CI não compila o Android.

## 6. Correções realizadas

As duas primeiras linhas da tabela acima, com teste para a primeira. O Android e o Pillow ficaram registrados.

## 7. Novas implementações

- `revisao_fontes.py`: fontes com versão, estados (inferida, corroborada, contestada, superada, desconhecida),
  histórico, motivo da mudança, orçamento de consulta e localizador opcional.
- Comando `ensaio fontes` e ficha "Ver uma resposta se corrigir" no menu.
- Cartão "Quando a fonte é corrigida" na Universidade.
- [Desenho do Windows Hello](../../windows_hello_desenho.md).

## 8. Arquitetura unificada: avaliação

A [proposta da 007](../007-codex/ARQUITETURA-UNIFICADA.md) foi aplicada só no pedaço "evidência, conclusão, revisão".
Ela se sustenta nesse recorte: guardar de qual fonte e versão cada conclusão saiu basta para refazer o que mudou.
Refazer todas as conclusões a cada registro é mais simples e mais seguro do que tentar adivinhar quais dependiam.
Os outros sistemas da proposta continuam sem implementação.

## 9. QUANTUM

O comando só escreve texto na tela: sem memória, portão, modelo, rede ou disco. "ensaio" não vira sugestão de
correção de comando, para não interromper conversa sobre ensaios.

## 10. TEIA

Comparação em cinco textos fictícios e seis perguntas, com o leitor v134: valores, estados e fontes iguais com e sem
a TEIA. Ela só acrescentou **um** ponteiro de trecho ("Qual foi a velocidade do automóvel na rampa?" para F3), em 1
de 6 perguntas, e nunca fornece número. É um resultado pequeno e não generaliza. O programa em execução não importa
`teia/`, e nenhuma pasta congelada mudou. Não houve versão científica nova nem treino.

## 11. Universidade Pessoal

Versão 1.5. O aluno responde, confere, troca a versão da fonte e vê a conta antiga riscada com o motivo. Sem nota,
sem gravar progresso, com a referência OpenStax, University Physics, vol. 1, §3.1 e §3.2.

| Antes | Depois | Fonte corrigida |
|---|---|---|
| ![antes](antes.png) | ![depois](depois.png) | ![corrigida](fonte-corrigida.png) |

## 12. Android

Só revisão por leitura do 0.27 (PR 50), registrada no [desenho](../../windows_hello_desenho.md). Este PC não tem
Java nem Android SDK: nada foi compilado, assinado, instalado ou testado em aparelho.

## 13. Integração computador e celular

Sem código novo. O avanço é de compatibilidade: o cartão foi conferido em 320, 360, 390 e 768 px sem rolagem lateral.
As regras comuns das duas confirmações (PC e celular) estão no desenho.

## 14. Segurança e privacidade

Portão, guardião, auditoria e privacidade não foram alterados. Nenhum destino de rede nem local de gravação novo.
Nenhum arquivo protegido foi lido. A digital não foi ativada nem cadastrada. Mudaram arquivos do manifesto, com hash
novo: `main.py`, `botoes_janela.py`, `comandos.py`, `versao.py`, `melhorias.py`, `sugestao_frase.py`, `tests/test_fichas.py`,
`tests/test_021_transcricao.py` e `ferramentas/conferir-tudo.ps1`.

## 15. Testes e evidências

Conferidor completo (`ferramentas\conferir-tudo.ps1`), Windows, Python 3.14.8, Node 26.15.1, 0,9 GB de RAM livre.

| Conferência | Resultado | Testes | Pulados |
|---|---|---|---|
| Build e vazamento | passou | | |
| Auditoria R1-R5 | passou | | |
| QUANTUM | **1 falha de tempo** | 4.064 | 10 |
| TEIA | passou | 506 | 6 |
| App (Node e Chromium) | passou | 238 | 0 |
| Ponte | passou | 82 | 0 |

**O conferidor não ficou verde neste PC.** A falha é `test_30_arquivos_de_30_kb_em_ate_3_segundos`: 3,10 s para um
limite de 3 s. Ele passou nas três repetições sozinho, o código da busca não mudou nesta rodada e a 005 já tinha
registrado falha de tempo em busca com o PC carregado. O teste não foi alterado.

Histórico das quatro execuções: 1ª, 7 falhas reais (cadastros do módulo novo e do ensaio da TEIA); 2ª, 1 falha real
(a TEIA não pode importar o QUANTUM); 3ª, 2 falhas sob carga (tempo de busca e tamanho de janela); 4ª, só o tempo de
busca. As 7 e a 1 foram corrigidas no código ou nos cadastros, sem enfraquecer a auditoria.

## 16. Revisão independente

Opus 5.6, só leitura: nenhum crítico, **2 altos, 6 médios e 8 baixos**.

| Achado | Tratamento |
|---|---|
| Alto 1: conclusão velha continuava valendo depois de fonte nova | Corrigido: tudo é recalculado; só o que muda é superado |
| Alto 2: "velocidade máxima", outro objeto ou "em km/h" recebiam o número | Corrigido: palavra ou número não reconhecido não conclui |
| Médios 3 e 4: frase desmentida, hipotética, pergunta ou "quase" virava medida | Corrigido com recusa conservadora |
| Médio 5: "corroborada" forte demais | Texto igual conta uma vez; avisos de independência e de razão |
| Médio 6: "ensaios" passava a pedir "você quis dizer ensaio?" | Corrigido |
| Médio 7: limite da via 3 do Windows Hello | Registrado no desenho |
| Médio 8: manifesto e arquivos da passagem | Feitos |
| Baixos 9, 10, 11, 14, 15, 16 | Corrigidos |
| Baixo 12 (expressão lenta em texto enorme) | Início da frase limitado; a entrada continua fixa |
| Baixo 13 ("carro-bomba", "carrinho 2" não são lidos; "avô" e "avó" se confundem) | **Aberto** |

Os casos inéditos propostos pelo revisor foram usados para corrigir, então **deixaram de ser inéditos**. Não há
conjunto reservado: a avaliação com casos novos fica para a 009 ou para o Flavio. As correções não passaram por uma
segunda revisão.

## 17. Comparação com a 007

| | 007 | 008 |
|---|---|---|
| QUANTUM | 4.046, 10 pulados, 0 falhas | 4.064, 10 pulados, 1 falha de tempo |
| TEIA | 505, 6 pulados | 506, 6 pulados |
| Universidade | 237 | 238 |
| Ponte | 82 | 82 |

Mudaram também `melhorias.py` (inventário de módulos) e `sugestao_frase.py` (`ensaio fontes` nunca é sugerido), ambos
com hash novo no manifesto.

## 18. Doze frentes

| Frente | Antes | Limitação | Mudança e evidência | Resultado | Limite que fica | Próximo passo |
|---|---|---|---|---|---|---|
| Autonomia | Sem revisão de resposta | Resposta não se atualizava | Refaz ao corrigir a fonte (testes) | Funciona no ensaio | Não age sozinho, de propósito | Ligar a fontes das aulas |
| Velocidade | Não medida | Sem base | Sem mudança nem medição | Sem ganho alegado | Sem número | Medir com o Flavio |
| Inteligência | Sem estados de certeza | Conta sem proveniência | Cinco estados, abstenção | Melhor no recorte | Só velocidade média | Segundo tipo de pergunta |
| Disco e RAM | Sem base | 8 GB, pouca RAM livre | Nada gravado | Sem mudança | Não medido | Medir |
| Ferramentas | Cliente da medição com credencial | Vazava até o endereço local | Cabeçalho removido (teste) | Corrigido | | |
| Teclado e mouse | Cartões só com botão | | Enter confere no cartão novo | Menos um clique | Sem controle do PC | |
| Programação | Revisão sem cadeia | | Módulo pequeno com casos de falha | Testado | Formato rígido | |
| Segurança | Resto da 007 | | Correção e revisão Opus | Sem crítico ou alto aberto | Correções sem 2ª revisão | 010 |
| TEIA | Sem uso no produto | | Comparação fictícia | 1 trecho em 6 | Ganho mínimo | Casos reservados |
| Universidade | Prévia estática | Não mostrava correção | Cartão interativo | Funciona no celular simulado | Uma única fonte fictícia | Levar a uma aula |
| Interface | Menu sem o ensaio | | Ficha nova e cartão | Visível | Janela do PC sem foto nova | Conferir no PC |
| Continuidade | Desenho do PC inexistente | | Desenho e critérios | Pronto para a 009 | Depende de uma escolha | Flavio decide |

Redução de trabalho manual: a conclusão é refeita sozinha quando a fonte muda, sem o aluno procurar o que dependia
dela. É um ganho dentro do ensaio, ainda não no uso diário.

## 19. Versões

| Produto | Antes | Depois |
|---|---|---|
| QUANTUM | 1.5 | 1.6 |
| Universidade | 1.4 | 1.5 |
| TEIA | 1.0 | 1.0 |
| Android (PR 50, à parte) | 0.27 | 0.27 |

## 20. Instalação por aparelho

| Item | Desenvolvido | Testado | Aprovado | Instalado | Aberto ou validado |
|---|---|---|---|---|---|
| QUANTUM 1.6 no PC | sim | suíte e 90 testes na pasta instalada | **não** (rascunho) | sim, na pasta `QUANTUM-1.5` | importado e conferido pelos testes; **não aberto em uso real** |
| Universidade 1.5 local | sim | 238 testes | **não** | sim, mesma pasta | aberta num navegador de teste, sem rede |
| Android | sem mudança | não compilado | não | não | não |

A pasta instalada manteve o nome `QUANTUM-1.5`, para a memória não sair do lugar, e está no ramo `claude/rodada-008`.
Os atalhos passaram a se chamar "QUANTUM 1.6" e "Universidade 1.5 - local", com os mesmos destinos. Usam o mesmo
ambiente Python de antes. O guardião não mudou. Nada em `dados/` foi lido, movido ou apagado. "QUANTUM teste" não mudou.

## 21. Riscos

- O módulo recusa muito: várias formas corretas de escrever não são lidas. Foi a escolha, para não concluir errado.
- A recusa de fontes com ressalva é por lista de palavras; uma ressalva escrita de outro jeito passa.
- Rodada encadeada sobre várias ainda não juntadas; quanto mais cresce, mais difícil conferir.

**Trabalho em paralelo (informado por outra conversa, não conferido):** há um trabalho de voz no PC a partir da 1.5
e versões do Android (0.28) sendo feitos fora destes ciclos. Os números de versão podem coincidir com a 1.6. Por
decisão do Flavio, a partir da 009 tudo passa por estes ciclos; a 009 precisa levantar e juntar esses ramos.

**Queixa do Flavio durante a rodada:** ainda há muito trabalho manual e o QUANTUM não entende os pedidos em linguagem
comum. **A 008 não resolve isso.** É a primeira prioridade da 009, registrada no prompt com os ramos de voz (PR 28) e
do celular (PR 18), informados por outra conversa e ainda não conferidos.

## 22. Como testar

No QUANTUM, digite:

```powershell
ensaio fontes
```

Na Universidade, abra "Laboratório · Prévia para revisão / Quando a fonte é corrigida", responda 6, toque em trocar a
versão e responda 5.

## 23. Como voltar

Na pasta instalada, volte para o ramo da 007 (a memória e o progresso não mudam):

```powershell
git -C "$env:USERPROFILE\Downloads\Documentos QUANTUM reunidos\QUANTUM-1.5" checkout codex/rodada-007
```

## 24. GitHub e CI

Ramo `claude/rodada-008`, [PR 52](https://github.com/flaaugustosilva-cell/quantum/pull/52) em rascunho contra
`codex/rodada-007`. No commit do código, `d2845f9`, o CI passou nas três conferências (QUANTUM, TEIA e Universidade),
o que inclui o teste de tempo que falhou neste PC. O commit seguinte só muda documentos.

## 25. Próximas prioridades

Na 009 (Codex): confirmação no PC pelo Windows Hello, desligada de fábrica; levar a resposta presa à fonte a uma aula
real; casos reservados; olhar o CI reprovado do PR 50. Na 010 (Claude): revisão e teste no aparelho.

## Estimativas e resultados

| Eixo | Previsto | Resultado |
|---|---|---|
| Demonstração com os casos fixados | 75% a 90% | passou, depois de 2 achados altos da revisão |
| TEIA acrescentar algo | 40% a 70% | acrescentou em 1 de 6 |
| Prévia no App | 80% a 95% | passou nos testes simulados |
| Desenho do Windows Hello | 70% a 85% | entregue, com perguntas sem resposta |
| Instalar sem criar cópias | 70% a 90% | ver o item 20 |

## O que ainda depende exclusivamente do Flavio

- **Decisão já tomada (28/12/2026):** no PC, "digital ou PIN" pelo Windows Hello. Ainda desligado.
- **Autorizações:** juntar as rodadas pendentes (verificador e frase), publicar o App, implantar a ponte.
- **Testes físicos:** usar o `ensaio fontes` e o cartão na tela real; leitor de tela; leitor Goodix na 010.
- **Celular:** gerar e instalar o APK assinado, depois de tirar a cópia da chave da conta do Windows.
- **Instalação em aparelhos:** celular e outros dispositivos.
- **Medições:** as pendentes no PC, incluindo velocidade e RAM.
- **Outros:** escrever casos novos de avaliação que nenhum agente tenha visto, se quiser uma nota independente.
