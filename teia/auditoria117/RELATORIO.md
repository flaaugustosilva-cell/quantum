# v117 — tirar os detalhes do pedido (relatório)

**Resultado: aprovada em todos os portões, na primeira tentativa.** No teste oficial do MASSIVE pt-PT, a TEIA
separa os detalhes do pedido (54 tipos: data, hora, nome, lugar, música...) com F1 de **72,5** (intervalo de 95%: 70,8 a
74,1). Um dicionário de palavras faz 47,5. Ela entende o **pedido inteiro**, com intenção e todos os detalhes exatos,
em **59,6%** das vezes (57,8 a 61,2).

Protocolo: [PROTOCOLO.md](PROTOCOLO.md) (`3a57089`, com o candidato, antes da medição).

| | v117 | Dicionário | XLM-R Base (publicado, não medido aqui) |
|---|---|---|---|
| F1 dos detalhes | **72,5** | 47,5 | 73,3 |
| Pedido inteiro certo | **59,6%** | 43,9% | 64,6% |
| Pesos | 399 mil | | cerca de 270 milhões |

- **"Não sei" honesto:** com os limites aprendidos na validação, ela dá a leitura inteira de 51,6% dos pedidos e erra
  16,1% dessas leituras. Isso é demais para agir sozinha; serve para sugerir.
- **Controle** com marcas embaralhadas: 1,4 de F1.
- **Custo** (nuvem, Python puro; falta medir no PC do Flavio): treino de 57 s com duas provas rodando juntas, resposta de
  0,5 ms (p95 de 0,9 ms), 1,4 MB em disco, 43 MB de memória.

Técnico: respostas iguais com `PYTHONHASHSEED` 1 e 2; modelo salvo e reaberto igual; suíte da TEIA nas duas
modalidades. Recontagem com leitor próprio da anotação: [revisao_separada.py](revisao_separada.py) e
[revisao.log](revisao.log).

## Como funciona

A mesma correção com folga da v116, palavra por palavra. A TEIA olha a palavra, as vizinhas, a forma, o começo e o fim
dela, a marca da palavra anterior e a intenção lida pela v116. Por isso ela acha detalhes que nunca viu: em testes
pequenos, aprendeu com "telefona ao rui" e leu "telefona ao pedro".

## O que isto não mostra

- Português de Portugal, pedidos curtos a um assistente. Não é conversa livre.
- O teste oficial já foi aberto duas vezes (v116 e v117). As próximas versões precisam de outra prova.
- As intenções e os detalhes são os do MASSIVE, não os comandos do QUANTUM. Nada foi ligado ao QUANTUM.
