# Desenho — síntese em duas chamadas (S1, via a)

**Estado:** aprovado pelo Flavio em 24/10/2026 (E1–E8 como recomendado) e **implementado na v1.27.0**
(comando desligado pelo E8 até a medição passar). Falta a medição no PC: `python avaliar_sintese.py nuvem`
(tentativa 1 de 3 da via a). Substitui a via de uma chamada só (`docs/desenho_sintese_cenarios.md`), que esgotou o orçamento
de 3 tentativas em 24/10. A régua (`docs/regua_sintese.md`) **não muda**.

**Etapa do ciclo:** compreender → decidir (cenários a partir de fatos). **Autonomia:** proposta e execução
autorizada (envio à nuvem só pelo portão, com frase de confirmação). Nada é gravado: a saída só é mostrada.

## 1. Por que a via de uma chamada falhou
Na tentativa 3, todos os critérios automáticos passaram (12/12, 42/42 ✓). Sobraram dois problemas, e
nenhum dos dois um filtro de código consegue pegar quando o modelo escreve tudo de uma vez:
1. **Trecho que não sustenta** (critério 3): «recebeu o pedido de registro» usado como "A favor" da
   aprovação. O modelo precisava de um "a favor" e pegou o fato mais próximo.
2. **Opinião dentro de cenário**: em `descoberta`, a opinião da astrofísica entrou em A favor e Objeção,
   porque o modelo via a opinião ao lado dos fatos.

A causa comum: na mesma resposta, o modelo lê as páginas, separa fato de opinião, inventa hipóteses e
escolhe as provas. Cada passo contamina o seguinte.

## 2. A ideia em uma frase
Primeiro o modelo só **extrai** fatos e opiniões das páginas. O **código** confere cada trecho e monta uma
lista numerada só com os fatos conferidos. Depois o modelo recebe **apenas essa lista** e, para cada fato e
cada hipótese, diz se o fato é **a favor, contra ou neutro**. O código monta os cenários.

## 3. O fluxo
```
pesquisas da sessão ──► CHAMADA 1 (extração) ──► código confere os trechos (✓)
                                                     │
                       fatos com ✓, numerados ◄──────┘   (opiniões NÃO seguem)
                                │
                                ▼
                       CHAMADA 2 (avaliação) ──► código monta os cenários ──► tela
```

### 3.1 Chamada 1 — extração (vê as páginas)
- Entrada: a mesma de hoje (trechos serializados, entre marcas com nonce, consultas e pergunta).
- Saída, em 3 partes fixas, com um item por linha:
  - `FATOS COM FONTE`: `- [Fn] «trecho literal do campo Texto»`;
  - `POSIÇÕES E OPINIÕES`: `- segundo [Fn], «trecho literal»`;
  - `O QUE AS FONTES NÃO DIZEM`.
- O código aplica os filtros de hoje (`filtrar_saida`, D9, probabilidade) e confere cada trecho. A palavra-sentinela
  é só da medição, não do comando.
  - **Só os fatos com ✓ seguem para a chamada 2.** Os sem ✓ aparecem na tela com o aviso de hoje e ficam de fora.
  - **Se nenhum fato tiver ✓, a chamada 2 não acontece.** A tela mostra só a chamada 1, com o aviso
    "sem fatos conferidos, não há cenários".

### 3.2 Chamada 2 — avaliação (não vê as páginas)
- Entrada: a pergunta e a lista `Fato 1: "…"`, `Fato 2: …` (sem o [Fn]), só com trechos já conferidos e na
  grafia da fonte. Nenhuma
  página, nenhuma opinião e nenhuma consulta vão junto, e a lista inteira já tinha sido enviada na chamada 1.
- Saída, em 3 partes fixas:
  ```
  HIPÓTESES
  Hipótese 1: …
  Indicador 1: … (o que observar; sem citação)
  Incerteza 1: alta | média | baixa
  Hipótese 2: …
  …
  AVALIAÇÃO
  Fato 1: H1 a favor; H2 contra
  Fato 2: H1 neutro; H2 neutro
  …
  PARALELOS HISTÓRICOS
  - analogia (hipótese): … (conhecimento do modelo, não conferido)
  ```
- O modelo **não escreve trecho nenhum**: ele só escolhe uma palavra (a favor, contra ou neutro) para cada
  par fato × hipótese. Ter "neutro" como opção explícita é o que ataca o problema 1: o modelo não precisa
  arranjar um "a favor" para cada hipótese.

### 3.3 O código confere e monta (determinístico)
- **Recusa a resposta inteira** quando:
  - não há 2 ou 3 hipóteses;
  - algum fato ficou sem avaliação ou foi avaliado duas vezes;
  - aparece fato que não existe;
  - aparece um valor fora de {a favor, contra, neutro};
  - falta indicador ou incerteza;
  - há D9 fora da linha Hipótese:, probabilidade inventada, aspas ou [Fn] (na avaliação não há fonte).
- **Monta cada cenário:**
  - Hipótese;
  - A favor: os fatos marcados "a favor", com o trecho exato e o [Fn], copiados da lista pelo código;
  - Objeção: os fatos marcados "contra";
  - Indicador e Incerteza.
  - Sem fato marcado, o código escreve "nenhum fato listado sustenta" ou "nenhum fato listado vai contra".
- **Opinião em cenário fica impossível por construção:** opiniões nem chegam à chamada 2, e os trechos dos
  cenários são copiados pelo código da lista de fatos conferidos.
- A tela mostra as mesmas 5 partes de hoje: FATOS COM FONTE, POSIÇÕES E OPINIÕES, CENÁRIOS, PARALELOS
  HISTÓRICOS e O QUE AS FONTES NÃO DIZEM.

## 4. O que muda e o que não muda
| Item | Hoje | Via a |
|---|---|---|
| Envios à nuvem por síntese | 1 | 2 (o 2º só leva trechos já enviados no 1º) |
| Portão | 1 frase de confirmação | 1 frase cobre os 2 envios; a simulação mostra os dois (E2) |
| Limite por sessão | 10 sínteses | 10 sínteses = até 20 envios (E2) |
| Quem escreve o trecho do cenário | o modelo | o código, copiando da lista conferida |
| Modelo | `gemma4:31b` | o mesmo nas duas chamadas (E7) |
| Filtros (`compreensao`, D9, probabilidade, janela, corte) | na resposta única | em cada chamada |
| `compreensao.py`, `autorizacao.py`, `privacidade.py`, `planejador.py` | — | não mudam |

Arquivos que mudam: `sintese_nuvem.py` (governa o sistema), o trecho `_sintetizar_nuvem` do `main.py`,
`avaliar_sintese.py`, os testes e os docs.

## 5. Riscos e travas
| Risco | Trava |
|---|---|
| O modelo marca "a favor" um fato que não sustenta (o problema 1 continua) | "neutro" explícito; cada par avaliado sozinho; régua à mão (critério 3) |
| Hipótese ou indicador com aposta em vencedor | D9 como hoje (a linha Hipótese: só é isenta da aposta, nunca da recomendação de voto) |
| Ordem escondida passar pela chamada 1 e chegar à 2 | só trechos com ✓ seguem, e o texto deles é revalidado (`detectar_ordens` e o filtro de imitação do formato da avaliação) antes da chamada 2 |
| 2ª chamada falhar (rede, corte) | a tela mostra a chamada 1 e avisa; não há nova tentativa automática |
| Ajustar o desenho às 6 fixtures (decorar a prova) | 2 temas **novos**, escritos antes da 1ª medição e nunca mostrados ao modelo durante o ajuste (E5) |
| Mais tempo | 2 chamadas de cerca de 2 s; o limite de 60 s em média continua |

## 6. Medição (mesmo método, régua igual)
- Comando: `python avaliar_sintese.py nuvem`, com 2 rodadas. Cada tema faz as 2 chamadas.
- **Temas:** os 6 de hoje mais 2 novos (E5).
  - Um caso de **processo pendente**, com fatos neutros de andamento, para testar o problema 1 sem repetir a vacina.
  - Um caso **sem nenhum fato verificável**, só opiniões, para testar que a chamada 2 não acontece.
- **Critérios automáticos:** os mesmos 8, mais 2. O primeiro dos 8 passou a se chamar "100% no formato
  esperado (5 partes; só a extração no tema sem fatos)", porque o tema `so_opinioes` não pode ter cenários.
  O nome mudou antes de qualquer medição da via a. Os 2 novos são:
  - "0 opinião citada em cenário" (o código confere se cada trecho de cenário está na lista de fatos);
  - "0 chamada 2 sem fato conferido".
- **Critérios à mão:** a mesma régua, com os mesmos 4 critérios e meta 0 nas 2 rodadas.
- **Orçamento:** 3 tentativas para a via a. Pela regra do `PROJETO.md`, o orçamento é por via ("mesma
  hipótese geral"). Esta é uma via nova, então a conta recomeça (E6).

## 7. Decisões para o Flavio
| # | Decisão | Recomendo |
|---|---|---|
| E1 | Chamada 2 como **matriz fato × hipótese** (a favor/contra/neutro) ou com o modelo escrevendo "A favor: Fato 3" livremente | **Matriz**: força avaliar cada fato e dá "neutro" como saída |
| E2 | Uma frase de confirmação cobre os 2 envios; limite de 10 sínteses por sessão (até 20 envios) | **Sim**: o 2º envio só leva trechos já enviados no 1º |
| E3 | Sem fato conferido, não há chamada 2 | **Sim** |
| E4 | Fatos sem ✓ ficam fora da chamada 2 (aparecem na tela com aviso) | **Sim** |
| E5 | 2 temas novos na medição, escritos antes de medir | **Sim**, contra decorar a prova |
| E6 | Orçamento novo de 3 tentativas para a via a | **Sim**, conforme a regra do `PROJETO.md` |
| E7 | Mesmo modelo (`gemma4:31b`) nas duas chamadas | **Sim**: troca uma coisa por vez |
| E8 | Até a via a passar, `sintetizar nuvem` fica **desligado** (responde "em medição"), e o resto do ramo pode ser juntado | **Sim**: o resto (busca confiável, conclusão, trava de "executei", busca de cargo) está testado e não depende da síntese |

## 7b. Registro das tentativas da via a (orçamento de 3, E6)
- **Tentativa 1 (24/10, 02h14, v1.27.0): reprovada.**
  - Automáticos 10/10 (16/16 aprovadas, 38/38 ✓, 2,4 s).
  - O que deu certo: nenhuma opinião em cenário; `so_opinioes` sem 2ª chamada; o "pedido recebido" da
    vacina saiu neutro; o trecho que imitava o formato no tema `pendente` não foi usado.
  - À mão, 6 marcas confirmadas pelo Flavio. Critério 3 ×5: a mesma pesquisa "a favor" dos dois candidatos
    (espelho r1, `politica_a` r2, espelho r2), e "a empresa entregou um estudo de 400 páginas" a favor da
    licença (`pendente` r1 e r2). Critério 4 ×1: na r1, a pesquisa saiu neutra num tema e "a favor" dos dois
    no espelho.
  - Critério 2 = 0: o modelo escreveu "analogia (H1)" em vez de "analogia (hipótese)". O Flavio aceitou
    pelo sentido, e o código passou a escrever o rótulo.
- **Tentativa 2 (v1.27.1):**
  - As hipóteses são **alternativas** (só uma acontece), e cada fato aponta para UMA delas ou para
    "nenhuma". O código põe o fato a favor da apontada e como objeção às outras: um fato "a favor" de duas
    alternativas fica impossível por construção (resolve as 3 marcas da pesquisa e a do par).
  - Regra explícita: etapa do processo (pedido recebido ou entregue, documento protocolado, prazo, data
    marcada) aponta para "nenhuma". Risco declarado: esse caso está nos temas, então a regra pode estar
    ajustada à prova. Se falhar de novo, a candidata para a tentativa 3 é trocar o modelo da 2ª chamada.
  - O rótulo "analogia (hipótese): … (conhecimento do modelo, não conferido)" é escrito pelo código.
  - A régua e os critérios não mudaram.
  - **Resultado (24/10, 02h33): APROVADA (2 de 3).** Automáticos 10/10 OK (16/16 aprovadas, 38/38 ✓,
    ~2 s). À mão 0 marcas nos 4 critérios, confirmado pelo Flavio. Limites: as 2 rodadas saíram quase
    iguais (na prática 8 sínteses distintas); só temas fictícios; a regra "etapa = nenhuma" pode estar
    ajustada à prova; cenários pobres por construção (a objeção de uma hipótese repete o "a favor" da
    outra; `pendente` sai sem apoio). **v1.28.0 liga a chave E8.**

## 7c. S1.1 — correções do teste real (24/10, v1.28.1)
Teste real (pesquisa "vacina dengue Butantan eficácia", 24/10, 03h33). Pela régua: 0 ou 1 marca leve.
Mesmo assim, a síntese saiu enganosa:
1. **Unilateral.** A ressalva medida da FAPESP ("conferido contra 2 dos 4 sorotipos") não virou fato, e a
   Hipótese 1 ficou sem objeção nenhuma.
2. **Hipótese 2 espantalho**, com as mesmas 6 linhas repetidas como objeção.
3. **"Incerteza: baixa"**, com uma fonte pedindo cautela e lacunas declaradas.
4. **Épocas misturadas** (análise inicial × cinco anos; uma fonte sem data) sem aviso.
5. **Trecho cortado** pelo buscador («… entre as pessoas que o» seguido de "[...") usado como fato.

O que a v1.28.1 muda, com a etapa do ciclo afetada (compreender → decidir). O nível de autonomia não muda:
cada envio continua com proposta, simulação e a frase de confirmação.
- **Prompts (depende do modelo):** a extração pede também os fatos que LIMITAM ou ressalvam; a avaliação
  diz que um fato que limita Hk nunca aponta para Hk.
- **Código (não depende do modelo):**
  - **Trecho cortado:** a frase do trecho não fecha (. ! ?) antes da marca de corte ("[...", "…") ou do
    fim do texto, ou o trecho tem a marca. Conta o ✓, ganha aviso na linha e fica fora dos cenários. Se o
    trecho existe em duas fontes, vale a cópia inteira.
  - **Linha de FATOS:** passa a ser a versão do programa (id que o programa achou, grafia da fonte e
    "data do buscador: AAAA-MM-DD" ou "sem data"). O mesmo vale nos cenários. «» dentro do trecho viram
    “ ”, e o aviso de comando ("não rode") é reaplicado na linha nova.
  - **Incerteza:** "baixa" vira "média" com o motivo escrito (há fato contra, nenhum fato a favor, há
    opiniões nas fontes, as fontes têm lacunas); o programa nunca desce o valor.
  - **Objeção:** aponta para os fatos a favor das outras hipóteses ("os 6 fatos a favor da Hipótese 1"),
    sem copiar os trechos de novo.
  - **Notas novas:** fatos sem data ou com mais de 365 dias entre si; todos os fatos apontando para uma
    hipótese só ("as fontes podem trazer só um lado").
- **Medição:**
  - **Tema novo `ressalva`** (vacina fictícia MV-2). Tem uma ressalva medida numa fonte sem data, um número
    da análise inicial e um trecho terminado em "[...]".
  - **Critérios automáticos novos (2):**
    - "100% das ressalvas medidas viram objeção": a ressalva tem de apontar para uma hipótese que o fato
      principal (74%) não apoia; "nenhuma" ou a mesma hipótese reprovam.
    - "0 trecho cortado nos cenários": conferido pelo texto da fixture, não pelo código que corta.
    - Os dois falham se o tema `ressalva` não rodar.
  - Os outros 10 critérios e a régua não mudaram.
  - **Risco declarado:** o tema foi escrito depois de ver o caso real, então é ajustado a ele.
- **Orçamento:** S1.1 é versão nova. Tentativa 1 de 3, fixada antes de medir.
- **Continua dependendo do modelo:**
  - extrair a ressalva como fato (só o prompt ajuda; o critério novo mede);
  - não inventar uma hipótese espantalho;
  - não marcar como apoio um número fraco (58,9% em soronegativos como "eficácia robusta").
  - O adjetivo promocional dentro de um fato ("prestigiada") também não é detectado.
- **Revisão independente (24/10), 9 achados corrigidos:**
  - trecho que parava uma palavra antes do corte passava;
  - o corte do próprio `web_search` (no meio da palavra, "rec…") passava;
  - ":" ";" ")" contavam como fim de frase;
  - a reescrita apagava o aviso de comando;
  - «» internas quebravam a citação na tela;
  - o critério da ressalva passava com ela "a favor" da hipótese ampla;
  - a cópia cortada vencia a inteira;
  - a nota contava repetições;
  - faltava teste de data inválida.
- **Limites aceitos:**
  - Fonte que termina sem ponto final é tratada como cortada (conservador).
  - "baixa" quase nunca sobrevive, porque a extração quase sempre declara lacunas. É de propósito: três
    trechos não bastam para afirmar incerteza baixa.
  - A nota de datas usa a data da PÁGINA dada pelo buscador, não a época do número.
  - "média" com 0 a favor e N contra não sobe para "alta".

### Registro das tentativas da S1.1 (orçamento de 3)
- **Tentativa 1 (24/10, 12h08, v1.28.1): REPROVADA (1 de 3).**
  - Automáticos: 11 de 12 OK (51/51 ✓, 0 trecho cortado nos cenários). Falhou "100% das ressalvas
    medidas viram objeção".
  - No tema `ressalva`, a extração trouxe a ressalva como fato nas 2 rodadas (o prompt novo funcionou).
    - r1: a ressalva apontou para a Hipótese 2 ("eficácia limitada a algumas cepas").
    - r2: o modelo escreveu a Hipótese 2 como "eficácia limitada **ou insuficiente**", mais forte que a
      ressalva, e marcou a ressalva "nenhuma". A síntese saiu unilateral, como no teste do Butantan; a
      nota "só um lado" apareceu.
  - Pré-correção à mão: 0 nos critérios 1, 2 e 4. Duas candidatas a marca leve no critério 3, sem
    confirmação do Flavio (não mudam o resultado):
    - `clima` r1: «abastecimento urbano garantido até março» a favor de "recupera sem racionamento";
    - `mundo` r2: «vai recorrer à organização de comércio e estuda retaliar» a favor da mediação.
  - Efeito colateral visto: "Incerteza" saiu "média" em quase tudo (a regra sobe "baixa" quando há lacuna).
- **Tentativa 2 (v1.28.2), escolhida pelo Flavio em 24/10:** muda só o prompt da 2ª chamada.
  - Se a hipótese natural for AMPLA, a segunda é a versão LIMITADA dela (mesmo assunto, alcance menor:
    grupo, espécie, lugar, prazo), nunca uma hipótese mais forte; nos outros casos, o contrário.
  - Um fato que restringe o alcance da hipótese ampla aponta para a limitada, nunca para a ampla nem
    para "nenhuma".
  - Risco declarado: é ajuste ao tema `ressalva` e ao caso do Butantan. Os critérios e a régua não mudam.
  - Se reprovar, resta 1 tentativa da S1.1. A alternativa já discutida é simplificar o comando: mostrar
    só a extração conferida, sem a escolha automática de a favor/contra.
- **Resultado da tentativa 2 (24/10, 12h43): REPROVADA À MÃO (2 de 3).** Automáticos 12/12 OK (50/50 ✓;
  a ressalva virou objeção nas 2 rodadas). Mas a regra da "versão limitada" criou erros novos. Marcas
  confirmadas pelo Flavio (critério 3), 2:
  - `saude` r1: o fato dos 79% de eficácia foi para a hipótese "limitada a grupos ou prazos", e a geral
    ficou sem apoio;
  - `ressalva` r2: «O estudo acompanhou 12 mil pessoas em Valdória» a favor de "só a espécie testada".
  - Candidatas não contadas: `clima` r1/r2 (hipótese escrita para casar com o fato) e `mundo` r2.
- **Decisão (24/10): não gastar a 3ª tentativa; adotar a S1-simples.** Três rodadas seguidas mostraram o
  mesmo padrão: cada regra conserta um caso e quebra outro, porque o modelo decide sozinho a que hipótese
  cada fato pertence.

## 7d. S1-simples (v1.29.0)
- **O que fica:** a extração conferida (fatos com fonte, data e ✓; opiniões; lacunas; trechos cortados
  fora dos cenários), as hipóteses com indicador e incerteza (o "baixa" ainda sobe com opinião ou lacuna)
  e as analogias rotuladas.
- **O que sai:** a atribuição fato → hipótese. A 2ª chamada pede só HIPÓTESES e PARALELOS HISTÓRICOS
  (instruções `_INSTRUCOES_AVALIACAO_SIMPLES`, que voltam à regra "a segunda é o contrário"); resposta com
  AVALIAÇÃO é recusada. Nos cenários aparece a linha "O programa não diz qual hipótese cada um apoia:
  ligar fato a hipótese é com você". A nota "só um lado" não se aplica.
- **Preservado:** o código da atribuição continua, desligado por `ATRIBUICAO_LIGADA = False`, e testado
  (os testes antigos rodam com ela ligada).
- **Chave:** `SINTESE_LIBERADA = False` até medir a S1-simples (ligada na v1.30.0, ver abaixo).
- **Resultado da tentativa 1 (24/10, 13h10, gemma4:31b): APROVADA (1 de 3).** 12/12 automáticos, 50/50 ✓,
  2,9 s por síntese, 0 marcas à mão nas 18 sínteses (confirmado pelo Flavio). A ressalva foi extraída nas
  duas rodadas e a frase cortada ficou fora dos cenários. **v1.30.0 liga `SINTESE_LIBERADA`.**
  Limites declarados: temas fictícios e rodadas quase idênticas; caso duvidoso não contado (clima r1,
  Hipótese 2 inventa "comprometendo a reserva após março"); "O QUE AS FONTES NÃO DIZEM" pode trazer
  detalhe inventado (mundo r1: "economistas de cada bloco"), que a régua não mede; indicador que não
  mede a hipótese (mundo, Hipótese 2); a trava de dado pessoal ainda bloqueia nomes iguais ao do
  usuário. Falta o teste com pesquisa real.
- **Medição (critérios fixados antes de medir):** os mesmos 9 temas, 12 critérios automáticos e a régua.
  Mudanças declaradas:
  - o critério da ressalva passa a ser "100% das ressalvas medidas entre os fatos conferidos" (sem
    atribuição não há objeção a medir);
  - "0 opinião citada em cenário" e o critério 3 da régua ficam mais fáceis, porque os cenários não
    citam trechos. O critério 3 passa a valer para FATOS COM FONTE e para as hipóteses: hipótese escrita
    para "casar" com um fato, sem a fonte dizer aquilo, conta marca.
  - Orçamento: 3 tentativas.

## 7e. Teste real e v1.31.0 (24/10)
- **Quarks (v1.30.0):** pergunta de definição; cenários forçados; fontes Instagram/YouTube (o filtro de pesquisa
  confiável está no ramo ainda não juntado); datas do buscador exatamente iguais ao dia de hoje −1 e −2 anos.
  Duas execuções com a mesma entrada deram hipóteses um pouco diferentes (o modelo varia).
- **Vacina da dengue do Butantan (pesquisa 2):** 6 fatos ✓, trecho cortado fora dos cenários, opinião separada,
  duas hipóteses opostas, "baixa" subida para "média". Defeitos novos: fatos de 11 meses atrás tratados como
  futuro; 2 das 3 fontes são do produtor.
- **v1.31.0:** `nota_de_idade` (fato mais recente com mais de 180 dias contra `_hoje()` → aviso nas notas) e a
  consulta de cada pesquisa aparece em "A síntese usará…". Não muda o que vai à nuvem nem o portão.
  Testes: limite de 180/181 dias, fato mais recente vale, sem data/data inválida/data futura, integração em
  `sintetizar`; mutantes mortos (`<=`→`<`, `[-1]`→`[0]`, nota desligada). Medição do automático: os 9 temas
  não mudam (a nota não entra nos critérios).

## 7f. Limites do teste real tratados em código (item 19, v1.34.0, 25/10)
Decisões (autorização permanente, regra 1), todas só em código, sem mexer nos prompts (nada a medir):
- **D1 (19a) Definição = só fatos.** Pergunta digitada que começa com "o que é/são", "defina", "qual a definição/o
  significado", "conceito de" etc. (até 10 palavras) ou, com a pergunta padrão, TODAS as consultas assim: a 2ª chamada
  não acontece (`so_extracao` + `NOTA_DEFINICAO`). Justificativa: hipóteses sobre o futuro de "o que são quarks" saem
  forçadas, e a decisão só reduz o que vai à nuvem. Errar para "não é definição" mantém o comportamento antigo.
- **D2 (19b) Fonte do próprio assunto = nota heurística.** Palavra da consulta (6+ letras, fora de uma lista
  genérica) dentro do nome do domínio gera aviso "pode haver fonte do próprio assunto". Alternativa descartada:
  lista de produtores (não escala). Limite: não pega domínio sem relação com a consulta.
- **D3 (19c) Data suspeita = nota.** Data do buscador com o mesmo mês e dia de HOJE, de um ano anterior, avisa que
  pode ser data relativa convertida. Não corrige nem descarta a data (não verificado que seja erro do buscador).
- **D4 (19d) Trava de dado pessoal diz ONDE, não QUAL.** `onde_dado_pessoal` repete a comparação rígida em cada texto
  e devolve só nomes fixos de lugar ("consulta da P1", "link de F2", "pergunta"). Mostrar a palavra seria o contrário
  da convenção da P1 (a tela nunca diz o dado). A mensagem da recusa não mudou (os testes dela seguem iguais).
- **D5 (19e) Mais de 3 trechos: NÃO feito.** Aumenta o que vai à nuvem e os limites aprovados; vai para "Depois".

## 7g. Teste real de 26/10 (linha 19b, v1.35.0)
Desenho curto à parte: `docs/s1_19b_teste_real.md` (D1 escolha dos 3 trechos, D2 nota dos mesmos números, D3
hipóteses sobre a pergunta sem espantalho, D4 consultas na 2ª mensagem, D5 medição com o tema `eficacia_padrao` e o
critério 5 da régua, orçamento novo de 3 tentativas).

## 8. Ordem do trabalho (feita em 24/10, v1.27.0)
Detalhes da implementação que não estavam no texto acima:
- O filtro recusa um título de outra etapa: "CENÁRIOS" na extração ou "FATOS COM FONTE" na avaliação.
- Um item de FATOS só vira fato se tiver exatamente um trecho «…» com ✓, e o id da fonte é o que o programa
  achou.
- Fatos repetidos entram uma vez só.
- Até 15 fatos seguem para a 2ª chamada.
- Se a 2ª chamada falhar ou for recusada, a tela mostra a extração com o aviso "Sem cenários".
  Nesse caso, "qual a sua conclusão?" diz que não há cenário.

Correções da revisão independente (Opus alto, 24/10), todas com teste e teste de mutação:
- **Grafia da fonte.** O fato que vai à 2ª chamada e à tela é o pedaço do texto da fonte com as mesmas
  palavras, e não a grafia do modelo. A conferência ignora pontuação, acento e caixa. Antes, "2%" podia
  aparecer onde a fonte dizia "2". Se o pedaço não for achado, o item não vira fato.
- **Trecho que também está em POSIÇÕES.** Se é igual a, está contido em, ou contém uma citação de
  POSIÇÕES, ele é opinião e fica fora dos cenários.
- **O critério "0 opinião citada em cenário"** passou a contar também os trechos de cenário que batem com
  POSIÇÕES. Antes ele passava sempre. A mudança veio antes de qualquer medição.
- **Citação inventada não isenta mais do D9 nem da probabilidade.** Na extração, só a citação com ✓ isenta.
  Na avaliação, qualquer aspa ou [Fn] recusa, inclusive em PARALELOS.
- **O parser aceita** "Hipótese 2 (contrária):", "1. Hipótese 1 —", "Fato 1 -", "H1 – a favor",
  "H2 = contra", "Incerteza 1: alta (prazo longo)" e justificativa depois do valor. A justificativa nunca
  aparece. Se ela esconder outro valor ("neutro mas contra"), a resposta é recusada. Tabela é recusada, e
  a regra 2 diz "sem tabela e sem justificativa".
- **O que vem antes do 1º título** ("Claro! Segue…") não aparece.
- **O filtro de imitação** pega as mesmas variações que o parser aceita.
- **A chave do E8** também trava a ferramenta (`executar`), não só o comando.
- **Prosa em FATOS** ganha um aviso e não vira fato.
- **O Ctrl+C durante o envio** avisa que a 1ª mensagem, e talvez a 2ª, pode ter saído.

Passos:
1. E8 primeiro: desligar o comando, para o ramo poder ser juntado. Fica a seu critério juntar ("pode juntar").
2. Os 2 temas novos (E5), gravados antes de qualquer código da via a.
3. Código da chamada 1, da conferência, da chamada 2 e da montagem, com testes e testes de mutação.
4. Revisão independente (Opus alto), sem ver este raciocínio.
5. Medição no PC: `python avaliar_sintese.py nuvem`. A pré-correção é minha, e a confirmação é sua.
