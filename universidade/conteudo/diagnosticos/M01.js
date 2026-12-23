// Diagnóstico do módulo inteiro, de alternativas (22/12/2026, pedido do Flavio). Um por módulo, antes da primeira unidade.
// Não é avaliação: não dá nota nem domínio, e as respostas ficam em percursoPiloto["M01.U00@v1"] (U00 = o módulo).
// "Ainda não sei" é incluído pelo app em toda pergunta. O bloco entre DIAGNOSTICO-INICIO e DIAGNOSTICO-FIM precisa ser JSON.
(window.UP_DIAGNOSTICOS = window.UP_DIAGNOSTICOS || []).push(
/* DIAGNOSTICO-INICIO */
{
 "modulo": "M01",
 "versao": 1,
 "titulo": "Diagnóstico do Módulo 01",
 "minutos": 8,
 "atualizado": "2026-12-22",
 "instrucao": "São 16 perguntas de toque, duas para cada unidade do módulo. Não vale nota. Se não souber, toque em \"Ainda não sei\".",
 "perguntas": [
  {
   "id": "q01",
   "unidade": "M01.U01",
   "texto": "No quarto escuro você vê uma sombra e pensa: \"tem alguém ali\". O que você realmente viu?",
   "opcoes": [
    [
     "a",
     "Uma pessoa"
    ],
    [
     "b",
     "Uma forma escura"
    ],
    [
     "c",
     "Um ladrão"
    ]
   ],
   "certo": "b",
   "exp": "A forma escura é o que apareceu. \"Tem alguém ali\" é uma conclusão e pode estar errada."
  },
  {
   "id": "q02",
   "unidade": "M01.U01",
   "texto": "Duas pessoas viram a mesma cena e contaram coisas diferentes. O que isso mostra?",
   "opcoes": [
    [
     "a",
     "Que uma delas mentiu"
    ],
    [
     "b",
     "Que a cena mudou"
    ],
    [
     "c",
     "Que cada uma pode ter prestado atenção em algo diferente"
    ]
   ],
   "certo": "c",
   "exp": "Ninguém repara em tudo. Pessoas honestas podem contar partes diferentes."
  },
  {
   "id": "q03",
   "unidade": "M01.U02",
   "texto": "Qual destas frases pode ser verdadeira ou falsa?",
   "opcoes": [
    [
     "a",
     "\"Hoje choveu em Recife.\""
    ],
    [
     "b",
     "\"Feche a porta.\""
    ],
    [
     "c",
     "\"Que horas são?\""
    ]
   ],
   "certo": "a",
   "exp": "Só a primeira afirma alguma coisa. As outras são um pedido e uma pergunta."
  },
  {
   "id": "q04",
   "unidade": "M01.U02",
   "texto": "Ana chutou o placar do jogo e acertou. Dá para dizer que ela sabia?",
   "opcoes": [
    [
     "a",
     "Sim, porque ela acertou"
    ],
    [
     "b",
     "Não, porque foi sorte"
    ],
    [
     "c",
     "Sim, porque ela acreditava no palpite"
    ]
   ],
   "certo": "b",
   "exp": "Para dizer que alguém sabe, acertar por sorte não basta. É preciso ter um bom motivo."
  },
  {
   "id": "q05",
   "unidade": "M01.U03",
   "texto": "Todo gato é um animal. Mimi é um gato. O que dá para concluir?",
   "opcoes": [
    [
     "a",
     "Mimi é um animal"
    ],
    [
     "b",
     "Todo animal é um gato"
    ],
    [
     "c",
     "Mimi é mansa"
    ]
   ],
   "certo": "a",
   "exp": "Se todo gato é animal e Mimi é gato, então Mimi é animal. O resto não foi dito."
  },
  {
   "id": "q06",
   "unidade": "M01.U03",
   "texto": "\"Não acredite no que o Pedro diz sobre a conta de luz. Ele se veste mal.\" Qual é o problema dessa fala?",
   "opcoes": [
    [
     "a",
     "Ela é curta demais"
    ],
    [
     "b",
     "Faltam números"
    ],
    [
     "c",
     "Ela ataca a pessoa e não responde ao que ela disse"
    ]
   ],
   "certo": "c",
   "exp": "A roupa do Pedro não mostra se ele está certo ou errado sobre a conta."
  },
  {
   "id": "q07",
   "unidade": "M01.U04",
   "texto": "No verão aumentam a venda de sorvete e os afogamentos. O que explica melhor?",
   "opcoes": [
    [
     "a",
     "Sorvete causa afogamento"
    ],
    [
     "b",
     "O calor aumenta as duas coisas"
    ],
    [
     "c",
     "Afogamentos fazem vender sorvete"
    ]
   ],
   "certo": "b",
   "exp": "Duas coisas podem aumentar juntas sem uma causar a outra."
  },
  {
   "id": "q08",
   "unidade": "M01.U04",
   "texto": "O que ajuda mais a saber se um remédio funciona?",
   "opcoes": [
    [
     "a",
     "Um vizinho que tomou e melhorou"
    ],
    [
     "b",
     "A propaganda do remédio"
    ],
    [
     "c",
     "Um estudo que comparou muitas pessoas, com e sem o remédio"
    ]
   ],
   "certo": "c",
   "exp": "O vizinho podia melhorar sozinho. A comparação com muita gente ajuda a separar uma coisa da outra."
  },
  {
   "id": "q09",
   "unidade": "M01.U05",
   "texto": "Você quer saber se uma planta cresce mais com luz. Qual teste é melhor?",
   "opcoes": [
    [
     "a",
     "Duas plantas iguais, com a mesma água: uma na luz e outra no escuro"
    ],
    [
     "b",
     "Uma planta na luz com água e outra no escuro sem água"
    ],
    [
     "c",
     "Uma planta só, na luz"
    ]
   ],
   "certo": "a",
   "exp": "Mudando só a luz, você sabe que a diferença veio dela."
  },
  {
   "id": "q10",
   "unidade": "M01.U05",
   "texto": "O que é uma hipótese?",
   "opcoes": [
    [
     "a",
     "Uma certeza já provada"
    ],
    [
     "b",
     "Uma resposta possível, que ainda vai ser testada"
    ],
    [
     "c",
     "Uma opinião que ninguém pode testar"
    ]
   ],
   "certo": "b",
   "exp": "A hipótese é o ponto de partida do teste, não o fim."
  },
  {
   "id": "q11",
   "unidade": "M01.U06",
   "texto": "Um mapa não mostra cada árvore da cidade. Por que ele ainda é útil?",
   "opcoes": [
    [
     "a",
     "Porque é igual à cidade"
    ],
    [
     "b",
     "Porque nunca tem erro"
    ],
    [
     "c",
     "Porque mostra só o que importa para se localizar"
    ]
   ],
   "certo": "c",
   "exp": "Um modelo simplifica. O mapa deixa coisas de fora para ajudar em uma tarefa."
  },
  {
   "id": "q12",
   "unidade": "M01.U06",
   "texto": "Qual destas ideias dá para testar?",
   "opcoes": [
    [
     "a",
     "\"Este ímã levanta um clipe de aço.\""
    ],
    [
     "b",
     "\"Um dia vai acontecer alguma coisa.\""
    ],
    [
     "c",
     "\"Existe um motivo que ninguém nunca vai descobrir.\""
    ]
   ],
   "certo": "a",
   "exp": "Basta aproximar o ímã do clipe. As outras frases combinam com qualquer resultado."
  },
  {
   "id": "q13",
   "unidade": "M01.U07",
   "texto": "Antes da escrita, como o conhecimento passava de uma geração para outra?",
   "opcoes": [
    [
     "a",
     "Não passava"
    ],
    [
     "b",
     "Pela fala, pela memória e pela prática"
    ],
    [
     "c",
     "Por livros"
    ]
   ],
   "certo": "b",
   "exp": "Histórias, cantos e o fazer junto guardaram muito conhecimento. Ainda guardam."
  },
  {
   "id": "q14",
   "unidade": "M01.U07",
   "texto": "Quem construiu o conhecimento que usamos hoje?",
   "opcoes": [
    [
     "a",
     "Só cientistas da Europa"
    ],
    [
     "b",
     "Só as universidades"
    ],
    [
     "c",
     "Muitos povos, em épocas e lugares diferentes"
    ]
   ],
   "certo": "c",
   "exp": "Muitos povos contribuíram, trocaram ideias e aprenderam uns com os outros."
  },
  {
   "id": "q15",
   "unidade": "M01.U08",
   "texto": "Uma teoria aceita mudou depois de novas evidências. O que isso quer dizer?",
   "opcoes": [
    [
     "a",
     "Que o conhecimento pode ser corrigido"
    ],
    [
     "b",
     "Que a ciência não serve para nada"
    ],
    [
     "c",
     "Que alguém mentiu antes"
    ]
   ],
   "certo": "a",
   "exp": "Corrigir com base em evidências é parte do trabalho da ciência."
  },
  {
   "id": "q16",
   "unidade": "M01.U08",
   "texto": "Por que outros cientistas repetem um experimento?",
   "opcoes": [
    [
     "a",
     "Porque perderam as anotações"
    ],
    [
     "b",
     "Para ver se o resultado aparece de novo"
    ],
    [
     "c",
     "Para o resultado ficar maior"
    ]
   ],
   "certo": "b",
   "exp": "Se outras pessoas repetem e encontram o mesmo, a confiança aumenta."
  }
 ]
}
/* DIAGNOSTICO-FIM */
);
