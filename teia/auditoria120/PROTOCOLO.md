# v120 — entender o português do Flavio com poucas frases (protocolo)

Autorização: cartão de 23/12/2026 (lote v117 a v121). Frases enviadas por ele em 23/12/2026 (17:01 UTC),
"para treinar meu modelo de linguagem TEIA". Só em `teia/`. Base: `994375a`.

## Pergunta

Com cerca de 550 frases de uma pessoa, sem tokens e em Python puro, a TEIA reconhece o que ela quer
melhor que a estrutura da v116 treinada nas mesmas frases?

## Frases

- 787 frases de 828 registros (ChatGPT, Muse e projeto), sem repetidas, anexos, links, contas de outras pessoas,
  textos colados do suporte do Instagram e mensagens com mais de 300 letras (`preparar.py`).
- **São pessoais e não ficam no repositório**, nem o modelo treinado, que guarda palavras delas. Aqui só há
  códigos (origem e linha) e rótulos (`rotulos.json`). Para repetir é preciso ter os arquivos dele.
- Seis tipos: `perguntar` (sobre um assunto), `trabalho` (pergunta sobre o projeto, o programa ou a própria IA),
  `criar` (pede algo novo), `mudar` (pede mexer em algo que existe), `seguir` (autoriza ou manda avançar) e
  `contar` (dá um fato, resultado ou opinião).
- Prova: 236 frases, sorteadas pelas quatro primeiras palavras, para frases quase iguais ficarem do mesmo lado.
  Treino: 551. O modelo e a receita foram escolhidos só no treino, por validação cruzada.

**Declarado:** eu (Claude) dei os rótulos, lendo cada frase, antes de treinar e sem olhar em que parte ela caiu. É
autoavaliação: ninguém conferiu. Várias frases cabem em dois tipos, então o teto é menor que 100%. Eu li as
frases da prova ao rotular. As frases são de uma pessoa só, e o resultado não vale para outras.

## Candidato

`teia1200.py`: v116 mais o modo como a frase abre, os finais de palavra, a forma (pergunta, tamanho), a escrita de
conversa igualada, cinco aprendizes somados e uma parte de contagem para traços raros. No treino (validação
cruzada): entre 74,8% e 75,9% conforme o sorteio, contra 67,7% da receita da v116 e 67,5% da regra escrita à mão.

## Portões, fixados antes de abrir a prova

1. Acerto com limite inferior de 95% de pelo menos 65%.
2. Diferença para a receita da v116, o Bayes complementar e a regra escrita à mão com limite inferior acima de zero.
3. "Não sei" honesto (limite aprendido para 10% de erro): até 15% de erro entre as respostas, respondendo pelo
   menos 40%. No treino: 9,4% de erro em 52,1% respondidas.
4. Controle com rótulos embaralhados: até 35% de acerto.
5. Computador fraco: resposta até 5 ms (p95), treino completo até 30 s, arquivo até 1 MB, memória até 64 MB.
6. Modelo salvo e reaberto responde igual; mesmas respostas com outro `PYTHONHASHSEED`.
Técnico: suíte sem regressão nas duas modalidades, sem dependência, `eval`, `exec` ou rede.

Informação, sem portão: acerto com 100, 200 e 400 frases de treino. Bootstrap das frases, 2.000 repetições.
A prova é aberta uma vez. Um segundo candidato exige adendo e frases novas.

## Chance estimada (julgamento, não teste)

Entre 55% e 75%. O maior risco é o portão 2: a prova é pequena.

## Mudança antes de abrir a prova

O primeiro registro (commit anterior) não tinha a parte de contagem. Ela entrou depois de um ensaio feito só
com o treino, em que a regra à mão ficou perto demais. Portões iguais. A prova continuava fechada.
