# v136 — aprender um pedido novo com menos exemplos (protocolo, escrito antes da prova)

Autorização do Flavio no cartão de 27/12/2026: "A. TEIA própria, treinar a v136" (frases abertas do TaPaCo, só `teia/`, até 2 tentativas,
nada ligado nem juntado). Candidata: `teia1360.py` e `palavras136.json.gz`, congelados neste commit.

**Ideia:** a estrutura da v116 passa a saber, pelo TaPaCo, quais palavras são comuns e quais se parecem.

**Desenvolvimento (já visto):** 26 intenções do MASSIVE pt-PT (parte de treino). v116 57,6%; só frequência 64,1%; v136 65,2%.
Umas 30 variações foram comparadas ali.

**Prova:** as outras 26 intenções, nunca usadas para ajustar a v136, sementes 500 a 531. Em cada sorteio, 12 intenções com 8 exemplos cada,
60 frases de conversa, cerca de 480 pedidos novos e 600 frases que não pedem nada das 12. As frases já foram usadas em versões anteriores.

**Portões (32 sorteios; intervalo de 95% por reamostragem dos sorteios):**
1. Acerto pelo menos 4 pontos acima da v116, com o intervalo todo acima de zero.
2. Com 5% de sugestões erradas para as duas, pelo menos 2 pontos acima, com o intervalo todo acima de zero.
3. As palavras parecidas ajudam: acerto acima do controle só com frequência e do controle com a tabela trocada, os dois intervalos acima de zero.
4. Tabela até 1 MB, resposta até 1 ms na nuvem, e respostas iguais com `PYTHONHASHSEED` 1 e 2.

Se só o 3 falhar, a versão é reprovada como está, e o relatório diz que o ganho vem só da frequência.
Chance estimada (julgamento, poucos casos parecidos): 55% a 75%, agora que o desenvolvimento foi bem.
