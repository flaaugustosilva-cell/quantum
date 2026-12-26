# A TEIA faz o Módulo 1 inteiro (medição, sem treino)

Escrito em 26/12/2026, antes de rodar. Pedido do Flavio: "Adicione o módulo 1 completo para a TEIA fazer".
Leitura seguida: a TEIA de hoje (v134, a mesma do ramo do QUANTUM) lê as unidades M01.U01 a U08 e faz as atividades.

- **Aulas:** `universidade/conteudo/percursos/` no commit `34bad93` (PR 29). São textos ainda sem o aceite do Flavio; usá-los
  aqui não vale como aceite, e nada disto entra no QUANTUM agora.
- **O que ela lê:** título e texto de cada bloco e quadro de consulta da unidade, e a lista de termos. Nunca as dicas, as explicações,
  os exemplos de resposta nem o gabarito. Nas duas perguntas de sondagem ela já leu a unidade (a v134 não responde sem texto).
- **Parte 1, questões de alternativas (184):** para cada alternativa, junta pergunta e alternativa e vê com que nota a unidade as sustenta
  (`Abertas.escolher`); marca a de maior nota, e a primeira no empate. É uma regra só, decidida agora, sem ajuste.
  Comparações: acaso, a alternativa mais longa, a mais curta, a que mais repete palavras da aula, a que evita absolutas e a v123 (25/12).
  Demonstrado só se, nas U02 a U08, passar o acaso (p < 0,05) **e** a melhor regra simples (sinal pareado, p < 0,05).
- **Parte 2, termos (97):** com as oito unidades na memória ao mesmo tempo, perguntar "O que é X?" e "Me explica o que quer dizer X".
  Certa se mostrar o texto de um termo de mesmo nome. Mede se a consulta funciona, não se ela entende.
- **Parte 3, respostas escritas (177 campos):** ela não escreve; só pode mostrar um trecho ou ficar calada. O Claude lê os trechos
  mostrados e diz quais responderiam à pergunta. É opinião, não nota. Experiências feitas com as mãos ficam de fora.
- **Limite principal:** estas questões já foram lidas pelo Claude em 25/12. É diagnóstico, não prova inédita. As
  `prova-NAO-ABRIR` seguem fechadas. Previsão: parte 1 entre 38% e 48% (acaso 37%); parte 2 acima de 90%; parte 3 quase toda calada.
- Uma execução, com PYTHONHASHSEED 1 e 2, que devem dar igual.
