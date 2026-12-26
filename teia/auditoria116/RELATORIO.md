# v116 — aprender sozinha com pedidos escritos por pessoas (relatório)

**Resultado: aprovada em todos os portões, na primeira tentativa.** No teste oficial do MASSIVE pt-PT
(2.974 pedidos escritos por pessoas, 60 intenções), a nova estrutura da TEIA acertou **82,8%** (intervalo de
95%: 81,4 a 84,1). A TEIA anterior, com o mesmo treino, acertou 45,3%. O modelo ocupa 230 KB em disco e 5 MB de
memória, e responde em 0,06 ms.

Protocolo: [PROTOCOLO.md](PROTOCOLO.md) (`36f7f32`, com o candidato, antes de abrir o teste).

## Números

| Estrutura | Acerto no teste | Diferença para a v116 (95%) |
|---|---|---|
| **v116: pesos com folga** | **82,8%** | |
| Rede pequena, estilo fastText | 81,6% | +1,1 (0,1 a 2,2) |
| Bayes complementar | 78,0% | +4,7 (3,5 a 6,0) |
| Frases vizinhas | 77,8% | +5,0 (3,6 a 6,3) |
| Hiperdimensional | 67,6% | +15,2 (13,7 a 16,8) |
| TEIA atual (v111 e v114) | 45,3% | +37,5 (35,6 a 39,4) |

- **"Não sei" honesto:** com o limite aprendido, ela responde 73,6% dos pedidos e erra 5,3% dessas respostas.
- **Frases inéditas:** 81,8% nas 2.775 frases do teste que não existem no treino oficial.
- **Controle** com intenções embaralhadas: 2,7%.
- **Referência publicada** (não medida aqui): XLM-R Base, com cerca de 270 milhões de parâmetros, 86,7%. A TEIA fica
  perto de 4 pontos abaixo, com 74 mil pesos.
- **Custo** (Python puro, nuvem de 4 núcleos; falta medir no PC do Flavio): treino de 4 s, resposta de 0,06 ms (p95 de
  0,10 ms), 230 KB em disco, 5 MB de memória.

Técnico: respostas iguais com `PYTHONHASHSEED` 1 e 2; modelo salvo e reaberto igual; suíte da TEIA com 406 testes
nas duas modalidades. Recontagem: [revisao_separada.py](revisao_separada.py) e [revisao.log](revisao.log).

**Mudança depois da medição (declarada):** a pasta dos textos passou de `dados_abertos` para `textos_publicos`,
porque a auditoria do QUANTUM reserva nomes que começam com `dados`. Só o caminho mudou em `teia1160.py`; a prova
foi refeita e deu as mesmas respostas, uma a uma. O sha em `bruto.json` é o do arquivo atual.

## O ciclo autônomo

A TEIA partiu de uma receita simples (só palavras, 81,6% na validação), treinou 34 variações em 88 segundos e
guardou uma: olhar também o começo de cada palavra, com 5 letras (83,3%). Assim "pesquisa", "pesquisar" e "pesquise" se
ajudam. Receitas com até 11 vezes mais pesos chegaram a 84,1% na validação, menos que a folga mínima exigida.

## O que isto não mostra

- São pedidos a um assistente, em português de Portugal. Não é conversa livre, nem português do Brasil.
- A v116 diz a intenção. Ela ainda não separa os detalhes do pedido (data, nome, lugar): é a v117.
- As 60 intenções são do MASSIVE, não os comandos do QUANTUM. Nada foi ligado ao QUANTUM.
- O ciclo ajusta a receita e os pesos. Ele não cria uma estrutura nova nem altera código.
- O erro mais comum é entre consultar e marcar na agenda, e nas perguntas soltas.
