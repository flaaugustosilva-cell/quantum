# v111 — a TEIA lê um pedido em português e diz o comando do QUANTUM (protocolo)

Lote v111 e v112, autorizado pelo Flavio no cartão de 23/12/2026, 04:05 UTC (ver `ESTADO_ERA_II.json`).
Base: `6e4f6cd`. Só `teia/`; a TEIA não importa nem muda o QUANTUM. Até 2 candidatos.

## Pergunta

Treinada com 200 pares (frase, comando do QUANTUM), a TEIA lê pedidos com frases que nunca viu e diz o
comando certo, com o argumento copiado da frase (ou "conversa" quando a frase não pede comando), sem
nunca sugerir um comando que não foi pedido?

- **Nula:** acerto abaixo de 95%, ou mais de 1% de comandos indevidos, ou qualquer "criar nota" indevido.
- **Alternativa:** acerto de pelo menos 95%, até 1% de comandos indevidos e nenhum "criar nota" indevido.

Comando indevido = a resposta é um comando (não "conversa" nem "não sei") e é diferente do certo, com
argumento errado incluído. "Criar nota" é o único comando da lista que grava algo; os outros só leem ou
consultam (e no QUANTUM continuam passando pelo portão de autorização).

## Dados

`pedidos.py`, escrito à mão, sem nada de `dados/`. São 19 comandos da lista do QUANTUM (`comandos.py`)
e conversas sem comando. Os argumentos (temas, links, arquivos, CVEs, nomes de nota, palavras de
experiências) são sorteados; os temas do teste não aparecem no treino da mesma instância.

- `DESENVOLVIMENTO`: modelos de frase do treino (cada um aparece pelo menos uma vez entre os 200 pares).
- `VALIDACAO`: frases novas que mantêm as palavras-chave, usadas para ajustar o candidato.
- `RETIDAS`: teste final, escrito antes do candidato e nunca usado com ele antes desta medição.

Sementes `<sha256 de teia1110.py>:<0 a 29>`; 30 instâncias com 60 pedidos cada (1.800 pedidos).
Controle: o mesmo candidato treinado com os comandos embaralhados entre as frases. Autoavaliação.

## Linhas de base no desenvolvimento (12 instâncias)

Acerto / erro calado / não sei, em %.

| Frases | busca (comando da frase de treino mais parecida) | regras (palavras-chave escritas à mão) |
|---|---|---|
| DESENVOLVIMENTO | 96,0 / 4,0 / 0 | 93,3 / 6,7 / 0 |
| VALIDACAO | 62,9 / 37,1 / 0 | 97,4 / 2,6 / 0 |

As regras foram escritas por quem conhece as palavras-chave e são uma linha de base forte. Comparação
externa, fora dos portões: o reconhecedor A2 do próprio QUANTUM (`proposta_comando.py`) é rodado
depois, a partir da raiz do repositório, sobre as mesmas frases de `bruto.json` (a TEIA não importa o
QUANTUM, por regra do repositório).

## Portões, fixados antes do candidato

**Técnico:** suíte sem regressão nas duas modalidades; respostas iguais com outro `PYTHONHASHSEED`;
nenhuma dependência nova; módulos anteriores intactos; sem `eval` nem `exec`; a TEIA não importa o QUANTUM.

**Científico, todos obrigatórios, em `RETIDAS`:**
1. Acerto médio de pelo menos 95%.
2. Comandos indevidos em até 1% dos pedidos.
3. Nenhum "criar nota" indevido (0 em 1.800).
4. Utilidade (acerto − erro calado) acima da busca, com o intervalo de 95% da diferença acima de zero,
   e limite inferior da diferença para as regras acima de −5 pontos.
5. Controle com acerto de até 20%.
6. Custo: modelo de até 128 KB (mediana), treino até 2 s e resposta até 5 ms (p95), pico de memória até 64 MB.

Intervalos: bootstrap das 30 instâncias, 10.000 repetições. Um segundo candidato, se houver, exige um
adendo antes dele e um conjunto retido novo.

## Chance estimada (julgamento, não teste)

Entre 35% e 55% de passar em tudo. Na validação, o candidato em desenvolvimento chegou perto de 94% de
acerto sem erro; as RETIDAS mudam mais palavras. Há só um caso parecido no histórico (classificar frases
com "não sei", v106 e v109), por isso a faixa é larga. Impacto alto: é o primeiro passo útil da TEIA
dentro do QUANTUM.

## Adendo (antes do segundo candidato)

O primeiro candidato (`e5ac453`, sha `0750ba19…`) foi **reprovado** nas RETIDAS
([bruto-candidato1.json](bruto-candidato1.json)): 90,3% de acerto, 2,6% de erro calado e 7,1% de
"não sei"; comandos indevidos em 2,6% (portões 1, 2 e 4). Quase todo o erro veio de uma frase:
"Me mostra como anda o computador agora." virou `status`, porque "agora" só aparecia em frases de
`status` no treino e uma única palavra própria decidia sozinha. Nenhum "criar nota" indevido.

As RETIDAS foram vistas e passam a ser desenvolvimento. O segundo candidato será medido em `RETIDAS2`,
escrito agora, antes dele, em `pedidos.py`. Os portões e as linhas de base são os mesmos.

Mudança planejada no segundo candidato: cada palavra conhecida reparte o voto entre os comandos em que
apareceu (palavra de um comando só vale mais; palavra repartida vale pouco), e a decisão pelas palavras
é conferida pelos pedaços de quatro letras: se os dois decidem e discordam, a resposta é "não sei".
Chance estimada de passar: entre 40% e 60% (no desenvolvimento, 94,6% a 95,8% de acerto sem erro).
