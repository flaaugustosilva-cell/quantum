# v110 — o problema de ondas completo, da pergunta à resposta em português

**Resultado negativo, sem nenhuma resposta errada.** O segundo candidato lê o problema com frases novas e escreve a resposta inteira em português. Acertou, letra por letra, 92,9% das respostas: 90,0% com dados suficientes, 95,8% com informação insuficiente e 92,8% na revisão. Nunca escreveu uma resposta errada; no resto, disse "não sei". Reprovou por dois motivos: ficou 1,7 ponto abaixo da meta de 11 em 12 numa condição e não superou a simples junção da v109 com a v108, porque as frases novas não tinham o tipo de armadilha que as regras novas corrigem.

Como a v109 também foi negativa, são duas negativas seguidas e **o lote v108 a v110 para aqui**.

## Resultados no teste retido

Resposta certa / resposta errada (erro calado) / não sei, em %. 30 instâncias, 12 problemas por condição.

| Condição | 1º candidato (`RETIDAS5`) | 2º candidato (`RETIDAS6`) | v109+v108 | regras | busca |
|---|---|---|---|---|---|
| Suficiente | 73,6 / 0 / 26,4 | 90,0 / 0 / 10,0 | 90,0 / 0 / 10,0 | 30,6 / 20,3 / 49,2 | 3,1 / 96,9 / 0 |
| Insuficiente | 75,0 / 0 / 25,0 | 95,8 / 0 / 4,2 | 95,8 / 0 / 4,2 | 45,6 / 0 / 54,4 | 29,2 / 70,8 / 0 |
| Revisão | 75,6 / 0 / 24,4 | 92,8 / 0 / 7,2 | 92,8 / 0 / 7,2 | 41,7 / 8,6 / 49,7 | 3,1 / 96,9 / 0 |
| **Média** | **74,7 / 0 / 25,3** | **92,9 / 0 / 7,1** | 92,9 / 0 / 7,1 | 39,3 / 9,6 / 51,1 | 11,8 / 88,2 / 0 |

v109+v108, regras e busca são da medição do 2º candidato. As regras usam a montagem e a escrita do próprio gerador, o que as favorece.

## Portões do segundo candidato

| Portão | Limite | Medido |
|---|---|---|
| 1. Acerto por condição | ≥ 91,7% nas três | 90,0%, 95,8% e 92,8% ✗ |
| 2. Erro calado | ≤ 3% | 0% ✓ |
| 3. Conclusão obsoleta | 0 | 0 ✓ |
| 4. Utilidade | acima da busca e da v109+v108; não abaixo das regras mais de 5 | +169, 0 (0 a 0) e +63 ✗ |
| 5. Controle | acerto ≤ 20%, erro calado ≤ 10% | 0% e 0% ✓ |
| 6. Custo | 128 KiB, 2 s, 50 ms, 64 MiB | 49 KiB, 68 ms, 1,7 ms, 4,2 MiB ✓ |
| Suíte | sem regressão | 358 testes nas duas modalidades ✓ |

## Como funciona

`teia1100.Aprendiz(problemas, pares)` junta três partes aprendidas. A leitura é a da v109, com regras novas de apoio por parte. A montagem aprende das respostas do treino o molde da conta de cada grandeza pedida, trocando cada número pela grandeza cujo valor final ele é: `igual(div(q({v};m/s);q({f};Hz));q({λ};m))`. A escrita é a da v108. Uma pergunta como "O que acontece com o comprimento de onda?" vira "Com a velocidade constante, o comprimento de onda final é 20 m/s ÷ 10 Hz = 2 m." sem nenhuma palavra escolhida por probabilidade.

## Por que falhou

- **1º candidato:** todos os "não sei" vieram de "Leia com cuidado.". Os pedaços "uida" (de "Em seguida") e "ia c" (de "frequência cai") faziam essa frase parecer ter conteúdo.
- **2º candidato:** passou a exigir pedaços de nome de grandeza vistos em pelo menos dois papéis; isso resolveu a frase acima. Os "não sei" que sobraram vieram de outras duas fontes. "No fim, o que acontece com o comprimento de onda?" foi lida como pergunta sobre a frequência, e a montagem, sem molde para isso, disse "não sei". "Acontece que a frequência dobra." foi lida como segunda pergunta, por causa de "acontece", e o empate deu "não sei".
- **Por que empatou com a v109+v108:** as regras novas consertam armadilhas que não estavam nas frases novas. É o risco que o protocolo previu.

**Lição:** a regra de apoio por parte precisa valer para todas as partes da leitura, inclusive a grandeza da pergunta, e não só para o fator de uma mudança. Palavras da moldura ("acontece", "no fim", "em seguida") são o problema que se repete desde a v106.

## O que deu certo

- **Nenhuma resposta errada em 2.160** (dois candidatos). Quando a TEIA não tem certeza, diz "não sei".
- Pela primeira vez, a TEIA vai da pergunta em português à resposta em português com a conta, num problema da aula de ondas, com 92,9% de acerto em frases que nunca viu.
- Leve: 49 KiB, treino em 68 ms e resposta em 0,4 ms (mediana).

## Decisão

A v110 fica registrada como negativa; o módulo é opcional e os anteriores não mudaram. Previsões: 40% a 60% (1º) e 35% a 55% (2º). Resultado: negativo nos dois. Com duas negativas seguidas (v109 e v110), o lote para. Uma nova versão precisa de nova autorização do Flavio.

## Evidências

- [Protocolo e adendo](PROTOCOLO.md) em `b9544dc` e `8d9b9c9`; 1º candidato em `b1c9d29` ([saída](bruto-candidato1.json)); 2º candidato em `09b8ca9` ([saída](bruto.json)). As duas medições do 2º, com `PYTHONHASHSEED` 1 e 2, deram as mesmas respostas.
- Dois testes de unidade tinham a expectativa errada e foram corrigidos depois das medições, sem mudar o candidato: um valor esperado (4 m em vez de 2 m) e uma checagem que olhava a regra de frase sem conteúdo numa frase que é lida normalmente.
- [Contas refeitas à parte](revisao_separada.py) e [saída](revisao.log); suítes [nativa](testes-nativos.log) e [Python puro](testes-python.log).
- Autoavaliação: a mesma IA escreveu as frases, os candidatos e a avaliação. Só Linux e Python 3.13.
