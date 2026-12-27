# v120 — entender o português do Flavio com poucas frases (relatório)

**A v120 foi aprovada no segundo candidato (fim deste relatório).** Primeiro candidato:

**Resultado: primeiro candidato reprovado, por um portão e por pouco.** Acertou 75,0% das 236 frases guardadas e
superou a estrutura da v116 e a regra escrita à mão, mas a vantagem sobre o Bayes complementar não ficou provada:
4,7 pontos, com intervalo de −0,4 a 10,6. O portão exigia limite inferior acima de zero.

Protocolo: [PROTOCOLO.md](PROTOCOLO.md), registrado antes de abrir a prova. O segundo candidato exige frases novas.

## Números (551 frases de treino, 236 de prova, seis tipos de mensagem)

| Quem lê | Acerto | Diferença para a v120 (intervalo de 95%) |
|---|---|---|
| **v120** | **75,0%** (69,5 a 80,5) | |
| Bayes complementar | 70,3% | +4,7 (−0,4 a 10,6) |
| Receita da v116, mesmas frases | 66,9% | +8,1 (3,0 a 13,1) |
| Regra escrita à mão | 65,3% | +9,7 (3,4 a 16,1) |
| Rótulos embaralhados | 27,5% | |

| Portão | Resultado |
|---|---|
| 1. Limite inferior de 65% | passou (69,5%) |
| 2. Melhor que os três | **não passou** (Bayes) |
| 3. "Não sei" honesto | passou: responde 61,4% e erra 11,7% delas |
| 4. Controle | passou |
| 5. Computador fraco | passou: treino de 6,5 s, 0,16 ms (p95), 70 KB, 3 MB |
| 6. Salvo igual e `PYTHONHASHSEED` 1 e 2 | passou |

## O que aprendemos

- **Mais frases ajudam:** 58,1% com 100 frases, 66,5% com 200, 73,3% com 400 e 75,0% com 551. Um sorteio só de cada tamanho.

- Ela entende bem perguntas sobre um assunto (62 de 68) e pedidos de algo novo (39 de 46). Confunde pergunta sobre o
  projeto com pergunta de assunto (13 vezes) e "mudar" com "criar" (9 vezes).
- Uma prova de 236 frases só enxerga diferenças acima de uns 5 pontos.

## Limites

- Os rótulos são meus (Claude), sem conferência de outra pessoa. Várias frases cabem em dois tipos.
- Frases de uma pessoa só. Entender o tipo da mensagem ainda não é conversar.
- As frases e o modelo treinado não estão no repositório. Aqui só há códigos, tipos e números.

Técnico: suíte da TEIA com 436 testes nas duas modalidades (6 ignorados na de Python puro). Recontagem:
[revisao_separada.py](revisao_separada.py) e [revisao.log](revisao.log).

---

# Segundo candidato

**Resultado: aprovado nos seis portões, sem mudar nenhum.** Com as mensagens do Flavio ao Gemini, a TEIA acertou
76,9% de 458 frases novas e a vantagem sobre o Bayes ficou provada. A v120 fecha como aprovada.

Adendo: fim do [PROTOCOLO.md](PROTOCOLO.md), registrado antes de abrir a prova nova. Treino com 1.283 frases.

| Quem lê | Acerto | Média por tipo | Diferença para a v120 (intervalo de 95%) |
|---|---|---|---|
| **v120** | **76,9%** (72,9 a 80,6) | **70,2%** | |
| Bayes complementar | 69,9% | 62,3% | +7,0 (3,1 a 10,7) |
| Receita da v116, mesmas frases | 69,7% | 63,2% | +7,2 (3,7 a 10,9) |
| Regra escrita à mão | 61,1% | 52,4% | +15,7 (11,1 a 20,5) |
| Sempre `perguntar` | 46,1% | 16,7% | |
| Rótulos embaralhados | 29,5% | 19,1% | |

- **"Não sei":** responde 58,5% das frases e erra 11,9% delas (limite 15%).
- **Custo:** treino de 17,4 s, resposta em 0,14 ms (p95), 130 KB no disco, 6 MB de memória. Salvo e reaberto, responde igual; `PYTHONHASHSEED` 1 e 2 iguais.
- **Mais frases ajudam:** 66,8% com 300, 70,7% com 600, 74,9% com 900 e 76,9% com 1.283.
- **Por tipo:** `perguntar` 185 de 211, `criar` 61 de 81, `contar` 46 de 65, `mudar` 29 de 43, `seguir` 11 de 15 e
  `trabalho` 20 de 43. Pergunta sobre o projeto ainda é o ponto fraco: 16 viraram pergunta de assunto.

## Limites

Valem os do primeiro candidato. Os rótulos são só meus e quase metade da prova é de um tipo só, por isso a média por
tipo (70,2%) é a leitura mais justa. As duas provas têm frases de origens diferentes: 75,0% e 76,9% não medem o ganho
de um candidato para o outro. Acertar o tipo da mensagem não é responder nem conversar.

Recontagem: `revisao_separada.py 2` e [revisao2.log](revisao2.log). Testes: 437 nas duas modalidades.
