# v108 — escrever todas as formas de resposta

**Todos os portões foram cumpridos no primeiro candidato.** Com 60 respostas alinhadas de treino, a v108 escreveu certo, letra por letra, 100% das frases nas três formas (valor, com premissa e falta), com as grandezas em papéis que o treino nunca mostrou. Não escreveu nenhuma frase errada. A v107, no mesmo teste, ficou em 64,7% na forma "falta".

Tudo em respostas sintéticas da aula de ondas. Isso mede se a TEIA compõe frases certas a partir da relação, não se escreve português livre.

## Resultados no teste retido

Frase certa / frase errada / não sei, em %. 30 instâncias, 12 respostas por forma.

| Forma | v108 | v107 | troca | copia |
|---|---|---|---|---|
| Valor | 100 / 0 / 0 | 100 / 0 / 0 | 0 / 100 / 0 | 0 / 100 / 0 |
| Com premissa | 100 / 0 / 0 | 100 / 0 / 0 | 0 / 100 / 0 | 0 / 100 / 0 |
| Falta | 100 / 0 / 0 | 64,7 / 0 / 35,3 | 0 / 100 / 0 | 0 / 100 / 0 |

## Portões

| Portão | Limite | Medido |
|---|---|---|
| 1. Frases certas por forma | ≥ 91,7% | 100%, 100% e 100% |
| 2. Erro calado | ≤ 3% | 0% |
| 3. Utilidade | acima da copia, da troca e da v107 | +200, +200 e +11,8 pontos (10,1 a 13,5) |
| 4. Controle (textos embaralhados) | acerto ≤ 5% | 0% |
| 5. Custo | 64 KiB, 2 s, 20 ms, 32 MiB | 27 KiB, 28 ms, 4,3 ms, 2,3 MiB |
| Suíte | sem regressão | 347 testes nas duas modalidades |

A utilidade vai de −100 a +100 por forma; por isso a diferença para quem erra tudo chega a 200 pontos.

## O que mudou

A v107 não aprendia o molde geral da forma "falta" porque, dentro dela, a segunda frase começa com maiúscula ("... final. Supondo que ...") e a mesma parte, sozinha, começa com minúscula. A v108 escreve essa maiúscula como um sinal separado ("⇑s" quer dizer "S"), aprende os moldes nesse formato e devolve a maiúscula no fim. A generalização de itens do léxico da v107 agora se repete até não surgir molde novo. Nenhuma palavra é escolhida por probabilidade.

## Limites

- **Frases de forma fixa.** São três formas de resposta, sem concordância de gênero ("ela"/"ele") e sem variar a ordem das palavras.
- **Teste fácil para o mecanismo, depois do conserto.** 100% quer dizer que as combinações novas de papéis não pegaram a TEIA; não quer dizer que ela escreve qualquer resposta. Uma forma nova (duas premissas, uma explicação mais longa) precisaria de exemplos.
- **Treino com as partes alinhadas.** Cada resposta do treino vem com o português de cada parte, como na v105.
- **Autoavaliação**, só Linux e Python 3.13.

## Decisão

O módulo fica opcional; os anteriores não mudaram. Previsão: 55% a 75%. Resultado: positivo. O lote segue para a v109.

## Evidências

- [Protocolo](PROTOCOLO.md) em `75af81f`; candidato em `2d118e2`; SHA-256 de `teia1080.py` em [bruto.json](bruto.json). Duas medições com `PYTHONHASHSEED` 1 e 2 deram as mesmas respostas.
- [Contas refeitas à parte](revisao_separada.py) e [saída](revisao.log); suítes [nativa](testes-nativos.log) e [Python puro](testes-python.log).
