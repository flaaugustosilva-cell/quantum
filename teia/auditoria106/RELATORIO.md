# v106 — perguntas da aula de ondas viram relações

**Resultado negativo.** Os dois candidatos permitidos reprovaram no portão principal (11 acertos em 12 por condição). O primeiro foi cauteloso demais: 61,9% de acerto, nenhum erro calado e 38,1% de "não sei". O segundo leu mais frases, mas passou a errar calado: 81,3% de acerto e 18,7% de erro calado, com 9 conclusões obsoletas. Os dois ficaram bem acima das duas configurações sem a TEIA.

Problemas sintéticos da aula de ondas, em português escrito por mim. Isso mede se a TEIA lê frases com palavras em volta novas, não português livre.

## Resultados no teste retido

Acerto / erro calado / não sei, em %. 30 instâncias, 12 problemas por condição.

| Condição | 1º candidato (`RETIDAS`) | 2º candidato (`RETIDAS2`) | busca | regras |
|---|---|---|---|---|
| Suficiente | 58,1 / 0 / 41,9 | 76,9 / 23,1 / 0 | 8,9 / 91,1 / 0 | 28,6 / 16,1 / 55,3 |
| Insuficiente | 68,6 / 0 / 31,4 | 87,5 / 12,5 / 0 | 75,8 / 24,2 / 0 | 53,3 / 0 / 46,7 |
| Revisão | 59,2 / 0 / 40,8 | 79,4 / 20,6 / 0 | 19,4 / 80,6 / 0 | 40,0 / 9,4 / 50,6 |
| **Média** | **61,9 / 0 / 38,1** | **81,3 / 18,7 / 0** | 34,7 / 65,3 / 0 | 40,6 / 8,5 / 50,8 |

Busca e regras na tabela são da medição do 2º candidato; na do 1º ficaram parecidas (regras 40,1 / 10,1 / 49,8).

## Portões do segundo candidato

| Portão | Limite | Medido |
|---|---|---|
| 1. Acerto por condição | ≥ 91,7% nas três | 76,9%, 87,5% e 79,4% ✗ |
| 2. Erro calado | ≤ 3% | 18,7% ✗ |
| 3. Conclusão obsoleta | 0 | 9 ✗ |
| 4. Utilidade | acima da busca; não abaixo das regras mais de 5 pontos | +93,1 (86,5 a 100) e +30,5 (24,3 a 36,7) ✓ |
| 5. Controle | acerto ≤ 20%, erro calado ≤ 10% | 0,3% e 0% ✓ |
| 6. Custo | 64 KiB, 2 s, 20 ms | 9,3 KiB, 19 ms, 0,5 ms ✓ |
| Suíte | sem regressão | 335 testes nas duas modalidades ✓ |

O primeiro candidato reprovou só no portão 1; todos os outros passaram.

## Como funciona

`teia1060.Aprendiz(problemas)` aprende, das frases anotadas do treino, as unidades e seus fatores (como "cm/s" é velocidade dividida por 100), o papel de cada frase, a grandeza de que ela fala e o fator de uma mudança. Os classificadores usam pedaços de quatro letras, não palavras. As relações (λ·f = v, T = 1/f e as derivadas) são descobertas procurando produtos, razões e inversos que valem em todos os estados do treino. Um raciocínio fixo junta os fatos: correção vale mais que o dado anterior, premissa retirada deixa de valer, e se a grandeza pedida não sai, a resposta diz qual dado falta.

O segundo candidato acrescentou três regras de coerência. Uma frase com número só pode ser dado. Uma premissa só pode ser retirada se foi dita. Uma premissa não se repete. Ele também passou a decidir pelos pedaços que só aparecem numa classe, em vez de exigir metade da frase conhecida.

## Por que falhou

- **1º candidato:** qualquer frase com mais da metade dos pedaços desconhecidos virava "não sei". As palavras em volta novas ("Inicialmente", "Logo depois", "Considere que") bastavam para isso.
- **2º candidato:** quase todos os erros vieram de duas frases. "Faça a conta com calma." foi lida como pergunta (156 vezes) e "A fonte continua a mesma." também (67 vezes), por pedaços como " a c" e "cont" que no treino só apareciam em perguntas. A segunda "pergunta" trocava a grandeza pedida e a resposta saía errada sem aviso. Uma regra de coerência que faltou: no treino, todo problema tem uma pergunta só.
- **Lição:** decidir por poucos pedaços próprios lê mais, mas confia demais. O certo é combinar as duas coisas: aceitar a leitura só quando ela também é coerente com o problema inteiro (uma pergunta, um dado por grandeza e estado) e dizer "não sei" no resto.

## O que foi aprendido mesmo assim

- As unidades, os fatores e as quatro relações da física saíram certos em todas as instâncias, só dos dados.
- O controle (anotações embaralhadas) ficou em "não sei" quase sempre, como deveria.
- No desenvolvimento, incluindo as frases `RETIDAS` depois de conhecidas, o segundo candidato acertou 99,8%. A distância entre isso e o teste com frases novas mostra o tamanho do problema de generalizar com só 96 problemas de treino.

## Decisão

A v106 fica registrada como negativa. O módulo fica opcional e não é usado por nenhuma outra parte; os anteriores não mudaram. Previsões: 35% a 55% (1º) e 40% a 60% (2º). Resultado: negativo nos dois. Pelo limite do lote, este é o primeiro negativo seguido depois da v105 aprovada; a v107 pode ser tentada, e se ela também falhar o lote para.

## Evidências

- [Protocolo e adendo](PROTOCOLO.md) em `d832036` e `edde24c`; 1º candidato em `7d461bf` ([saída](bruto-candidato1.json)); 2º candidato em `ba8bf11` ([saída](bruto.json)). As duas medições do 2º, com `PYTHONHASHSEED` 1 e 2, deram as mesmas respostas.
- [Contas refeitas à parte](revisao_separada.py) e [saída](revisao.log); suítes [nativa](testes-nativos.log) e [Python puro](testes-python.log).
- Autoavaliação: a mesma IA escreveu as frases, os candidatos e a avaliação. Só Linux e Python 3.13.
