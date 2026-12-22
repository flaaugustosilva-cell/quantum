# Item 11 — `ler` como fonte do `analisar` (desenho; parte A programada)

Desenho de 22/12/2026, sobre `ae28234`. Continua a T21 (`analisar`), o item 10 (`biblioteca`) e o item 18
(`biblioteca buscar`, ramo próprio, ainda não juntado). Nada aqui governa o QUANTUM até virar código revisado.

## O que já existe

A tarefa 11 pede "`ler` e `biblioteca` como fonte do `analisar`". **A metade da `biblioteca` já está pronta** desde o
item 10: `main.py:2724` usa a parte aberta na tela, só no local e só com o `gemma4:e2b`. Falta:

1. o `ler`: hoje a página é mostrada e guardada sem fontes (`main.py:3030`), e o `analisar` a recusa (`main.py:2523`);
2. a limpeza do texto de PDF;
3. escolher o trecho certo de uma página longa: o `ler` traz até 20.000 caracteres e o `analisar` recebe 4.000.

## O que muda para o Flavio

```
ler https://exemplo.org/artigo.pdf          (igual a hoje: aviso, simulação e frase)
analisar
Pergunta sobre a fonte: como a planta absorve luz?
A página tem 5 partes. Vou analisar a parte 3, a que mais combina com a pergunta.
Para escolher outra: analisar parte 2
```

Etapa: compreender. Autonomia: observação. Só no modo local. A página nunca vai à nuvem por este caminho.

## Estimativa

| Parte | Chance | Impacto | Motivo |
|---|---|---|---|
| A. Limpeza do texto de PDF | 80% a 90% | médio: melhora o `ler` mesmo sem o `analisar` | regra curta; protótipo abaixo |
| B. `ler` no `analisar`, funcionando com segurança | 75% a 90% | médio a alto, habilidade 7 | repete o caminho do item 10 |
| B. Análise boa o bastante para o nível 2 | 35% a 55% | alto | o `gemma4:e2b` fez 16 de 28 no Bloco G; o critério é 21 |

Julgamento calibrado com poucos casos parecidos (T21, item 10, item 18), não estatística. Como a última faixa
começa abaixo de 40%, há três caminhos, do melhor para o pior:

1. **Fazer a parte A já e a B depois da medição da tarefa 9** (saída estruturada). Recomendado.
2. Fazer a B já, com o mesmo aviso "não verificada" da `biblioteca`. Entrega antes; não resolve a qualidade.
3. Esperar a tarefa 10 (nuvem com s/n), em que o modelo fez 25 de 28 na 1ª rodada. Está na lista de parada.

## Decisões

Tomadas pela autorização permanente (item 1). O Flavio pode mudar qualquer uma.

- **D1. Duas entregas.** A (limpeza, sem modelo) e B (análise). Cada uma num ramo.
- **D2. Continua com 4.000 caracteres por análise.** O prompt com a fonte cheia tem cerca de 5.100 caracteres e a
  resposta reserva 2.048 tokens, numa janela de 4.096. Subir para 6.000 ou 8.000 pede janela maior e mais RAM,
  num PC de 8 GB. Só com medição no PC, em tarefa própria.
- **D3. O programa escolhe a parte pela pergunta**, com `busca_texto.py` (item 18), e diz qual escolheu. Sem palavra em
  comum, ou sem pergunta (resumo), usa a parte 1 e avisa. `analisar parte N` escolhe à mão.
- **D4. A página continua na `ultima_fonte`, com um campo de partes.** Não vira `parte_biblioteca`, que tem regra de
  arquivo pessoal.
- **D5. Nuvem continua fechada para o `ler`.** Um link pode levar a uma página com dado pessoal.
- **D6. Fora do planejador.** Lá, `analisar` depois de `ler` continua retirado, com aviso. Mudar o catálogo mexe num
  prompt medido.
- **D7. Mesma regra de modelo da Wikipédia:** qualquer modelo local aceito hoje, nunca `cloud`.

## Parte A: limpeza do texto de PDF

Defeitos vistos no teste real de 10/10 (`BACKLOG-REFERENCIA.md`, T19c): palavra partida na quebra de linha (`fo-` /
`toautotróficos`) e cabeçalho colado na última palavra da página (`eletrõesREVISTA DE CIÊNCIA ELEMENTAR`).

**Palavra partida.** Letra, hífen, quebra de linha, letra minúscula: junta. O hífen fica se a forma com hífen aparecer
mais vezes no resto do texto do que a forma junta. Protótipo com 672 quebras simuladas em textos do projeto:

| Regra | Certas | Com hífen de verdade |
|---|---|---|
| Sempre juntar | 98,5% | 0 de 10 |
| **Consultar o próprio texto, senão juntar** | **98,8%** | 2 de 10 |
| Idem, mais lista de pronomes (`-se`, `-lo`) | 97,6% | 3 de 10 |

A lista de pronomes piora: `-os` e `-as` também são fins de palavras comuns. Limites: as quebras são simuladas, há só
10 casos com hífen real, e `guarda-chuva` partido vira `guardachuva` se só aparecer uma vez.

**Cabeçalho repetido.** Trecho de 12 a 120 caracteres que aparece 3 vezes ou mais, sozinho na linha ou colado depois
de letra minúscula. O programa **separa numa linha própria; nunca apaga**. Assim um refrão ou título repetido não
some do texto. Este ponto não foi prototipado antes do código; tem testes próprios.

**Onde.** Módulo novo e puro `texto_pagina.py` (sem disco, rede nem modelo). O `ler_pagina` chama a limpeza antes de
devolver o texto, então ela vale para o que aparece na tela. O `limpeza_texto.py` não muda.

**Correção feita ao programar:** o desenho previa aplicar `limpar_para_modelo` já aqui. Ela usa NFKC, que troca `10²` por
`102` na tela. A parte A usa só NFC e desfaz as letras coladas do PDF (`ﬁ` vira `fi`). A parte B precisa resolver isto antes
de mandar a página ao modelo: a igualdade entre o texto mostrado e o analisado falharia em página com expoente.

### Resultado da parte A (22/12/2026)

- **20 palavras novas, escritas antes de rodar: 18 certas** (critério: 18), na primeira tentativa. As
  duas falhas são o limite conhecido: `arco-íris` e `tornou-se` perdem o hífen se o texto não os usar inteiros.
- Só o resto da palavra sobe de linha. Links, números, listas e palavras seguidas de maiúscula não mudam.
- Cabeçalho com número de página diferente conta como o mesmo. Só é separado se aparecer 3 vezes, sozinho ou colado em
  palavras diferentes: `10 mL de água` e `YouTube Brasil` repetidos não mudam. Nenhuma palavra é apagada.
- Pedaço de uma letra só não é juntado (`x-` / `y`, `L-` / `alanina`): pode ser fórmula ou nome químico.
- Revisão independente, uma rodada: 0 crítico, 4 altos, 1 médio e 5 baixos. Todos corrigidos, com teste para os de
  comportamento. As 20 palavras foram rodadas de novo depois das correções: 18 certas.
- Previsto 80% a 90%. Falta o Flavio ler no PC um PDF que já leu antes.

## Parte B: arquivos

| Arquivo | Mudança | Governa? |
|---|---|---|
| `main.py` | `_executar_leitura_pagina` guarda fonte e partes; `analisar parte N`; lista de tipos aceitos por destino | sim |
| `leitor_paginas.py` | chama a limpeza (parte A) | sim |
| `texto_pagina.py` | novo: limpeza e escolha da parte | proposto: sim |
| `caso_recente.py` | `ler` entra em `TIPOS_ANALISAVEIS`; muda a frase "ainda não aceita esse tipo de fonte" | não |
| `comandos.py` | ajuda | não |
| `docs/regras/rede-e-fontes-externas.md`, `PROJETO.md` | regra própria do `ler`: só `analisar` local | sim |

`registro_casos.py` usa a mesma lista `TIPOS_ANALISAVEIS`: a análise de uma página passa a gerar evento, no formato já
aceito. O corte em partes é o `biblioteca.dividir_em_partes`. `analise_nuvem.py`, `planejador.py`, `compreensao.py` e
`autorizacao.py` não mudam.

## Riscos

| Risco | Como fica fechado |
|---|---|
| **Abrir a nuvem sem querer.** `_preparar_fontes_e_pergunta` serve ao `analisar` e ao `analisar nuvem`: pôr `ler` na lista comum afrouxa os dois | a lista vira argumento, com padrão sem `ler`; só o caminho local passa `ler`. A segunda barreira já existe: `analise_nuvem.TIPOS_FONTE` |
| Página com ordens para o modelo (risco maior que na Wikipédia, porque qualquer site serve) | filtros atuais: aviso e `sim`, texto entre marcas, saída filtrada. A procura de ordens roda na **página inteira**, não só na parte |
| Texto analisado diferente do mostrado | conferência de igualdade, como na `biblioteca`: se diferir, não analisa |
| Parte errada escolhida | a tela diz a parte, o total e como trocar |
| Análise fraca parecer verdade | continua "não verificada"; o ✓ só prova que o trecho existe na página |
| A limpeza mudar um dado (`10-` / `20`) | a regra só junta letra com letra; números não mudam |

Não cai na lista de parada: não há destino de rede novo, gravação nova nem trava removida. Muda arquivos do manifesto:
pede revisão independente e a frase do Flavio no verificador.

## Testes previstos

1. Palavra partida, com e sem acento; `10-` / `20`, lista com `-` e `- item` não mudam; hífen mantido quando o texto o usa.
2. Cabeçalho repetido 3 vezes é separado; 2 vezes não; nenhum caractere some, fora hífens e quebras juntadas.
3. Texto de 20.000 caracteres sem espaço e só de hífens: termina em menos de 1 s.
4. `ler` e `analisar` no local: o prompt contém exatamente a parte mostrada; sentinela das outras partes não aparece.
5. `analisar nuvem` depois de `ler`: recusado, sem chamar o provedor. Um teste por barreira, desligando a outra.
6. Planejador: `ler` e `analisar` no mesmo plano continua retirando o `analisar`; hash do prompt igual.
7. Escolha: a pergunta cai na parte certa em textos inventados; sem palavra em comum, parte 1 com aviso;
   `analisar parte 9` de 5 é recusado sem chamar o modelo.
8. Ordem escondida na parte 4 é avisada mesmo quando a parte 2 é analisada.
9. Nada da página em memória, fatos, experiências ou registros de casos. Na auditoria, só o link, como hoje.

## Critério de pronto (fixado antes do código)

- **A:** testes acima; 20 palavras partidas novas, escritas antes de rodar, com pelo menos 18 certas; e o Flavio lê um
  PDF que já leu antes, sem palavra partida nos primeiros 3 parágrafos.
- **B:** testes acima; em 10 perguntas novas sobre 3 textos inventados, a parte certa em pelo menos 8. No PC, o Bloco G
  com o texto entrando pelo `ler`: 21 de 28 e nenhuma falha crítica, em 2 rodadas, para subir a habilidade 7. Abaixo
  disso, a função pode ficar, mas a habilidade continua no nível 1.
- No máximo 3 tentativas por parte. O critério não muda depois de medir.

## Ordem

Depois da unificação e da tarefa 18, que cria o `busca_texto.py`. A parte A não depende da 18 e pode vir antes.
Código: Sonnet alto. Revisão: Opus alto, uma rodada.
