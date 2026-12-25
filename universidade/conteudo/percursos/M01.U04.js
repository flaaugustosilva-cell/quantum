// Percurso interativo de M01.U04 — PILOTO v1 (24/12/2026). Texto em teste: espera o aceite do Flavio.
// Segue o modelo de M01.U01 v3.2 e o Currículo, as Metodologias e o Guia v1.4. Fontes e limites: docs/universidade/m01u02-u08-pareceres.md.
// O guia reservado do avaliador NÃO entra no app. Formato e regras: conteudo/percursos/LEIA-ME.md.
// O bloco entre PERCURSO-INICIO e PERCURSO-FIM precisa ser JSON.
(window.UP_PERCURSOS = window.UP_PERCURSOS || []).push(
/* PERCURSO-INICIO */
{
 "codigo": "M01.U04",
 "versao": 1,
 "rotulo": "v1",
 "estado": "piloto",
 "atualizado": "2026-12-24",
 "titulo": "Evidências e justificação",
 "fonte": "Escrita pelo Claude em 24/12/2026 a partir do Currículo, das Metodologias e do Guia v1.4, no modelo de M01.U01 v3.2. Espera o aceite do Flavio. O extra sobre física quântica resume o rascunho de 22/12/2026 (atividades/M01U04), que também espera o aceite; corrigido e com fontes em 25/12/2026.",
 "aviso": "Modo de teste • Seu progresso fica separado.",
 "pergunta": "Quanto esta evidência pesa, e até onde ela vai?",
 "metaDominio": "D3",
 "objetivos": [
  {
   "id": "o1",
   "texto": "Avaliar fontes e testemunhos: como a pessoa soube, o que ela ganha e se há fonte independente.",
   "meta": "D3",
   "criterio": "Num caso novo, segue a informação até a origem, diz se as fontes são independentes e aponta um motivo para confiar ou conferir.",
   "critico": "Contar repetições da mesma origem como várias evidências, ou descartar uma fonte só porque não gosta dela.",
   "aplicar": "Dê uma notícia repetida por várias páginas, sem avisar que têm a mesma origem."
  },
  {
   "id": "o2",
   "texto": "Reconhecer viés, falta de comparação e a diferença entre andar junto e causar.",
   "meta": "D3",
   "criterio": "Num caso novo, aponta o ponto fraco que mais pesa e dá outra explicação possível para o resultado.",
   "critico": "Afirmar uma causa só porque duas coisas aconteceram juntas.",
   "aplicar": "Use duas coisas que andam juntas e pergunte o que explica isso. Não diga a palavra causa comum."
  },
  {
   "id": "o3",
   "texto": "Pesar evidências que não combinam e escrever uma conclusão com o grau certo de certeza.",
   "meta": "D3",
   "criterio": "Compara o tamanho, o método e o que cada evidência mediu, conclui sem exagero e diz o que faria mudar de ideia.",
   "critico": "Escolher a evidência que agrada e ignorar a outra, ou dizer que nada se pode saber.",
   "aplicar": "Dê duas evidências em conflito, com qualidade diferente. Peça a conclusão e o que falta."
  }
 ],
 "comoEstudar": "Dê um palpite antes de ler a explicação. Para cada número, procure outro para comparar. Se mudar de ideia, escreva a correção: a primeira resposta continua guardada. Você pode dividir a unidade em duas sessões.",
 "revisoesTarefas": [
  {
   "dias": 1,
   "tarefa": "Sem olhar a aula: dê um exemplo de duas coisas que andam juntas sem que uma cause a outra. O que explica as duas?"
  },
  {
   "dias": 7,
   "tarefa": "Uma clínica anuncia: \"95% dos clientes que responderam à pesquisa ficaram satisfeitos.\" Um em cada dez clientes respondeu.\n1. O que a frase mostra de verdade?\n2. Quem pode ter ficado de fora? Para que lado isso puxaria o resultado?\n3. Que número você pediria?"
  },
  {
   "dias": 30,
   "tarefa": "Um município trocou as lâmpadas dos postes e quer saber se os acidentes à noite diminuíram.\n1. O que você compararia?\n2. Que resultado apoiaria a ideia de que as lâmpadas ajudaram? Que resultado a enfraqueceria?",
   "depois": "Os acidentes à noite caíram de 50 para 40 por ano. Durante o dia, caíram de 100 para 80.\n1. O que a comparação com o dia sugere?\n2. Escreva uma conclusão que caiba nesses números."
  },
  {
   "dias": 90,
   "tarefa": "Escolha uma afirmação que circula entre pessoas que você conhece. Planeje como ensinar alguém a conferi-la em dez minutos. Que passos daria? O que diria se a pessoa ficasse chateada?"
  }
 ],
 "passos": [
  {
   "id": "u04-comeco",
   "camada": "principal",
   "tipo": "registro",
   "icone": "⚖️",
   "titulo": "Observe: o chá do Seu Nilo",
   "objetivo": "Notar que uma evidência pode ser verdadeira e ainda não bastar.",
   "objetivos": [
    "o1",
    "o3"
   ],
   "duracao": 5,
   "instrucao": "Leia o caso e toque no que achar melhor. Aqui ninguém dá nota. Seu palpite fica guardado para você conferir depois.",
   "recurso": "Este texto. Funciona sem internet.",
   "ferramenta": "Seus toques na tela.",
   "evidencia": "Seu palpite, guardado com a data.",
   "blocos": [
    {
     "id": "a",
     "titulo": "O que foi contado",
     "texto": [
      "Seu Nilo ficou resfriado, tomou um chá e, cinco dias depois, estava bem. Ele diz: \"O chá cura resfriado.\"",
      "Ainda sem explicação: quanto esse caso apoia a ideia de que o chá cura?"
     ],
     "itens": [
      {
       "id": "palpite",
       "texto": "O que você acha?",
       "opcoes": [
        [
         "a",
         "Apoia muito"
        ],
        [
         "b",
         "Apoia pouco"
        ],
        [
         "c",
         "Ainda não sei dizer"
        ]
       ],
       "palpite": true,
       "exp": "Palpite guardado. Você volta a ele na etapa 6."
      }
     ]
    },
    {
     "id": "b",
     "titulo": "Volte ao caso",
     "texto": [
      "Agora olhe os detalhes. Seu palpite já está guardado."
     ],
     "itens": [
      {
       "id": "i1",
       "texto": "Qual frase conta só o que aconteceu?",
       "dica": "Deixe de fora a frase que explica por que ele melhorou.",
       "opcoes": [
        [
         "a",
         "Ele tomou o chá e melhorou em cinco dias"
        ],
        [
         "b",
         "Ele melhorou porque tomou o chá cedo"
        ],
        [
         "c",
         "Ele teria piorado se não tomasse o chá"
        ]
       ],
       "certo": "a",
       "exp": "Tomar e melhorar foram os acontecimentos. As outras frases dizem a causa ou o que teria ocorrido."
      }
     ]
    },
    {
     "id": "c",
     "titulo": "O que falta saber?",
     "texto": [
      "Muitos resfriados passam sozinhos em alguns dias."
     ],
     "itens": [
      {
       "id": "i3",
       "texto": "Que informação mais ajuda a avaliar a frase de Seu Nilo?",
       "dica": "Pense no que teria acontecido sem o chá.",
       "opcoes": [
        [
         "a",
         "Quantas xícaras de chá ele tomou por dia"
        ],
        [
         "b",
         "Quanto demora para quem não toma o chá"
        ],
        [
         "c",
         "Há quantos anos ele conhece essa receita"
        ]
       ],
       "certo": "b",
       "exp": "Sem comparar com quem não tomou, não sabemos se os cinco dias foram rápidos."
      }
     ]
    }
   ]
  },
  {
   "id": "u04-aula",
   "camada": "principal",
   "tipo": "registro",
   "icone": "📖",
   "titulo": "Aprenda: o peso de uma evidência",
   "objetivo": "Entender o que torna uma evidência mais forte e o que ela não consegue mostrar.",
   "objetivos": [
    "o1",
    "o2",
    "o3"
   ],
   "duracao": 22,
   "instrucao": "São seis partes curtas. Primeiro só toques, depois você explica com suas palavras. Se quiser, pare no meio e volte depois.",
   "recurso": "Texto do aplicativo. Os casos sem fonte indicada foram inventados para a aula.",
   "ferramenta": "Seus toques e duas respostas curtas.",
   "evidencia": "Respostas guardadas do jeito que você escreveu.",
   "blocos": [
    {
     "id": "a",
     "titulo": "1. Evidência de quê?",
     "texto": [
      "**Evidência** é uma informação que muda o peso de uma afirmação, a favor ou contra.",
      "Toda evidência é evidência de alguma coisa. Uma pegada mostra que alguém passou. Ela não mostra por quê.",
      "Para testar, pergunte: eu esperaria ver isto também se a afirmação fosse falsa?"
     ],
     "itens": [
      {
       "id": "i1",
       "texto": "Afirmação: \"o forno está quente\". O que é a evidência mais útil?",
       "dica": "Qual delas você não esperaria ver com o forno frio?",
       "opcoes": [
        [
         "a",
         "A luz do painel do forno está acesa"
        ],
        [
         "b",
         "O termômetro de dentro marca 200 graus"
        ],
        [
         "c",
         "A receita manda assar a 200 graus"
        ]
       ],
       "certo": "b",
       "exp": "A luz pode acender com o forno ainda frio, e a receita diz o que se quer. O termômetro depende do calor de agora."
      }
     ],
     "contraste": {
      "ideia": "evidência a favor",
      "sim": "\"O chão está molhado só embaixo da pia: o cano pode vazar.\"",
      "nao": "\"A pia é velha e feia.\"",
      "porque": "A poça tem ligação com o vazamento. A feiura apareceria com o cano bom ou ruim."
     }
    },
    {
     "id": "b",
     "titulo": "2. Quem disse e como soube?",
     "texto": [
      "Uma **fonte** é de onde vem a informação. Boa parte do que sabemos vem do **testemunho**: alguém nos contou.",
      "Três perguntas ajudam. A pessoa tinha como saber? Ela ganha algo com isso? Outra fonte, que soube por um caminho próprio, diz o mesmo?",
      "Ganhar algo não prova que a pessoa mente. É um motivo para conferir."
     ],
     "itens": [
      {
       "id": "i2",
       "texto": "Cinco páginas dizem que a escola vai fechar. Todas citam o mesmo áudio. Quantas fontes independentes há?",
       "dica": "Siga cada página até a origem.",
       "opcoes": [
        [
         "a",
         "Uma, porque todas repetem o áudio"
        ],
        [
         "b",
         "Cinco, porque são páginas diferentes"
        ],
        [
         "c",
         "Seis, contando as páginas e o áudio"
        ]
       ],
       "certo": "a",
       "exp": "Repetir não acrescenta informação. Se o áudio estiver errado, as cinco páginas erram juntas."
      }
     ],
     "contraste": {
      "ideia": "fontes independentes",
      "sim": "\"O vigia viu e a câmera gravou.\"",
      "nao": "\"O vigia viu e contou ao porteiro, que contou a mim.\"",
      "porque": "No segundo caso, tudo depende do que o vigia viu."
     }
    },
    {
     "id": "c",
     "titulo": "3. Quem ficou de fora?",
     "texto": [
      "Uma pesquisa pergunta na porta da academia: \"Você faz exercício?\" Quase todos dizem que sim.",
      "Isso não vale para a cidade inteira. O jeito de escolher as pessoas puxou o resultado. Esse desvio se chama **viés**.",
      "Também há viés quando guardamos os casos que nos agradam e esquecemos os outros. É o viés de confirmação."
     ],
     "itens": [
      {
       "id": "i3",
       "texto": "Um site mostra 200 elogios a um curso. Qual pergunta ajuda mais a achar um viés?",
       "dica": "Pense em quem não aparece na página.",
       "opcoes": [
        [
         "a",
         "Quem não gostou também podia aparecer?"
        ],
        [
         "b",
         "Os elogios foram escritos em bom português?"
        ],
        [
         "c",
         "O curso existe há mais tempo que o site?"
        ]
       ],
       "certo": "a",
       "exp": "Se só os elogios são publicados, o número deles diz pouco sobre o curso."
      }
     ],
     "contraste": {
      "ideia": "viés de seleção",
      "sim": "\"Perguntei só a quem terminou o curso.\"",
      "nao": "\"Sorteei nomes da lista de todos os inscritos.\"",
      "porque": "Quem desistiu ficou de fora no primeiro caso. No sorteio, todos podiam ser chamados."
     }
    },
    {
     "id": "d",
     "titulo": "4. Juntos não quer dizer causa",
     "texto": [
      "Numa cidade, os dias com mais guarda-chuvas vendidos têm mais batidas de carro. As duas coisas andam juntas: há uma **correlação**.",
      "O guarda-chuva não bate carros. A chuva pode aumentar as duas coisas. Ela é uma **causa comum**.",
      "Também pode ser acaso, ou a causa pode ir no sentido contrário."
     ],
     "itens": [
      {
       "id": "i4",
       "texto": "Crianças com pés maiores leem melhor. Qual é a explicação mais provável?",
       "dica": "O que faz o pé crescer e também dá mais tempo de escola?",
       "opcoes": [
        [
         "a",
         "O pé grande ajuda a ficar mais tempo lendo"
        ],
        [
         "b",
         "As mais velhas têm pé maior e leem melhor"
        ],
        [
         "c",
         "A leitura faz o corpo da criança crescer"
        ]
       ],
       "certo": "b",
       "exp": "A idade aumenta as duas coisas. Se compararmos crianças da mesma idade, a ligação deve quase sumir."
      }
     ],
     "campos": [
      {
       "id": "causa-comum",
       "rotulo": "Pense em duas coisas que andam juntas. Dê duas explicações diferentes para isso.",
       "exemplo": "Quem usa óculos tira notas melhores na minha turma. Talvez ler muito canse a vista. Ou talvez quem enxerga mal e usa óculos consiga ver o quadro."
      }
     ],
     "contraste": {
      "ideia": "correlação sem causa direta",
      "sim": "\"Mais sorvete e mais ventilador ligado.\"",
      "nao": "\"Mais água no copo e copo mais pesado.\"",
      "porque": "No primeiro, o calor explica os dois. No segundo, a água acrescenta peso."
     }
    },
    {
     "id": "e",
     "titulo": "5. Comparar para saber",
     "texto": [
      "Voltemos ao chá. Para saber se ele ajuda, falta um **grupo de comparação**: pessoas parecidas que não tomam.",
      "Escolher por sorteio quem toma ajuda a deixar os grupos parecidos.",
      "Exemplo inventado: 100 pessoas tomaram o chá e 80 melhoraram em uma semana. Outras 100 não tomaram, e 79 melhoraram."
     ],
     "itens": [
      {
       "id": "i5",
       "texto": "O que esses números mostram?",
       "dica": "Não olhe só para o 80. Compare com o outro grupo.",
       "opcoes": [
        [
         "a",
         "O chá curou 80 de cada 100 pessoas"
        ],
        [
         "b",
         "O chá atrapalhou quem ia melhorar"
        ],
        [
         "c",
         "Os dois grupos melhoraram quase igual"
        ]
       ],
       "certo": "c",
       "exp": "Melhoraram 80 em 100 e 79 em 100. Uma pessoa a mais pode ser acaso. Para falar do efeito do chá, falta saber como os grupos foram formados."
      }
     ],
     "contraste": {
      "ideia": "comparação útil",
      "sim": "\"80 de 100 com o chá e 79 de 100 sem ele.\"",
      "nao": "\"80 de 100 melhoraram com o chá.\"",
      "porque": "Sem o segundo número, 80 parece muito."
     }
    },
    {
     "id": "f",
     "titulo": "6. Quando as evidências brigam",
     "texto": [
      "Um estudo diz que sim, outro diz que não. Antes de escolher, compare: tamanho, método, quem ficou de fora e o que cada um mediu.",
      "Um estudo sozinho raramente encerra uma questão. O conjunto pesa mais.",
      "A **incerteza** pode ser dita com clareza: \"provável\", \"possível\", \"ainda não dá para saber\"."
     ],
     "itens": [
      {
       "id": "i6",
       "texto": "Dois estudos usaram o mesmo teste de memória e sortearam quem tomaria suco ou outra bebida. Com 12 pessoas, o suco ajudou. Com 900, não houve diferença clara. O que é mais razoável?",
       "dica": "Qual dos dois sofre mais com o acaso?",
       "opcoes": [
        [
         "a",
         "Ficar com o menor, que achou um resultado"
        ],
        [
         "b",
         "Dar mais peso ao maior, sem encerrar a questão"
        ],
        [
         "c",
         "Dizer que os dois se anulam e fica empate"
        ]
       ],
       "certo": "b",
       "exp": "O método foi o mesmo, então o tamanho decide mais: com poucas pessoas, o acaso pesa muito. Se os métodos fossem diferentes, o tamanho sozinho não bastaria."
      }
     ],
     "campos": [
      {
       "id": "pesar",
       "rotulo": "Escreva uma frase sobre esse suco que caiba nas duas evidências, sem exagerar.",
       "exemplo": "É pouco provável que o suco melhore muito a memória: o estudo maior não achou diferença. Um efeito pequeno ainda é possível."
      }
     ]
    }
   ],
   "consulta": [
    {
     "id": "palavras",
     "titulo": "As palavras desta unidade",
     "sempre": true,
     "texto": [
      "Volte aqui quando esquecer alguma. Na aula, você também pode tocar na palavra sublinhada."
     ],
     "tabela": {
      "cab": [
       "Palavra",
       "O que quer dizer",
       "Exemplo"
      ],
      "linhas": [
       [
        "Evidência",
        "Informação que muda o peso de uma afirmação",
        "Termômetro marca 200 graus"
       ],
       [
        "Fonte",
        "De onde vem a informação",
        "O aviso da escola"
       ],
       [
        "Testemunho",
        "O que alguém conta",
        "\"Eu vi o acidente\""
       ],
       [
        "Fontes independentes",
        "Cada uma soube por um caminho próprio",
        "Vigia e câmera"
       ],
       [
        "Viés",
        "Desvio que puxa o resultado para um lado",
        "Perguntar só na academia"
       ],
       [
        "Correlação",
        "Duas coisas que mudam juntas",
        "Guarda-chuvas e batidas"
       ],
       [
        "Causa comum",
        "Algo que influencia as duas",
        "A chuva"
       ],
       [
        "Grupo de comparação",
        "Pessoas parecidas sem o tratamento",
        "Quem não tomou o chá"
       ],
       [
        "Incerteza",
        "O quanto ainda pode mudar",
        "\"Provável\""
       ]
      ]
     }
    },
    {
     "id": "roteiro",
     "titulo": "Sete perguntas para uma notícia",
     "tabela": {
      "cab": [
       "Pergunta",
       "Por que ajuda"
      ],
      "linhas": [
       [
        "O que exatamente se afirma?",
        "Evita discutir outra coisa"
       ],
       [
        "O que foi observado ou medido?",
        "Separa dado de interpretação"
       ],
       [
        "Quem conta e como soube?",
        "Mostra a origem"
       ],
       [
        "Há fonte independente?",
        "Repetição não conta"
       ],
       [
        "Quem ficou de fora?",
        "Procura viés"
       ],
       [
        "Comparado com quê?",
        "Um número sozinho engana"
       ],
       [
        "O que me faria mudar de ideia?",
        "Deixa a porta aberta"
       ]
      ]
     }
    },
    {
     "id": "tipos",
     "titulo": "Mais a fundo: estudo que observa e estudo que testa",
     "texto": [
      "Num **estudo observacional**, os pesquisadores acompanham o que as pessoas já fazem. Ele acha ligações e levanta hipóteses. Mas os grupos podem ser diferentes desde o começo.",
      "Num **ensaio com sorteio**, os pesquisadores sorteiam quem recebe o tratamento. Com grupos parecidos, a diferença no fim aponta mais para o tratamento.",
      "Nem tudo pode ser sorteado. Não seria certo sortear pessoas para fumar. Aí se juntam muitos estudos diferentes, e cada um cobre um limite do outro."
     ]
    },
    {
     "id": "conta",
     "titulo": "Mais a fundo: uma conta com alarme falso",
     "texto": [
      "Imagine 1000 pessoas. Dez têm uma doença. O teste acerta em 9 das 10 doentes. Ele também dá alarme falso em 5 de cada 100 pessoas sadias.",
      "Entre as 990 sadias, 5 em cada 100 dão cerca de 50 alarmes falsos. Somando, são cerca de 59 resultados positivos, e só 9 são de doentes.",
      "Então, um positivo quer dizer cerca de 9 em 59, ou 15%. Um segundo exame, diferente do primeiro, ajuda muito.",
      "Os números são inventados. Para um exame seu, converse com um profissional de saúde."
     ]
    }
   ],
   "pistas": [
    "Pergunte: eu veria a mesma coisa se a afirmação fosse falsa?",
    "Antes de aceitar uma causa, procure outra coisa que mexa com as duas.",
    "Um número precisa de outro para comparar."
   ]
  },
  {
   "id": "u04-classificar",
   "camada": "principal",
   "tipo": "classificar",
   "icone": "✎",
   "titulo": "Diferencie: o que enfraquece?",
   "objetivo": "Reconhecer o principal ponto fraco de uma evidência.",
   "objetivos": [
    "o1",
    "o2"
   ],
   "duracao": 10,
   "instrucao": "Em cada caso, toque no ponto fraco que mais pesa. \"Comparação\" quer dizer que falta com o que comparar. \"Seleção\" quer dizer que a escolha favoreceu um tipo de pessoa ou de situação. \"Cópia\" quer dizer que as fontes não são independentes.",
   "recurso": "Seis casos inventados e dois desafios.",
   "ferramenta": "Seus toques e uma frase sua.",
   "evidencia": "A primeira escolha de cada caso e a sua justificativa.",
   "opcoes": [
    [
     "comparacao",
     "Comparação"
    ],
    [
     "selecao",
     "Seleção"
    ],
    [
     "copia",
     "Cópia"
    ]
   ],
   "itens": [
    {
     "id": "g1",
     "texto": "1. Todos os 40 pacientes tomaram o xarope, e 30 pararam de tossir em dez dias.",
     "certo": "comparacao",
     "exp": "Não sabemos quantos parariam sem o xarope. Todos tomaram, então falta o outro lado."
    },
    {
     "id": "g2",
     "texto": "2. Três jornais deram a mesma notícia, com as mesmas palavras de uma nota enviada pela empresa.",
     "certo": "copia",
     "exp": "São três jornais e uma só origem: a nota da empresa."
    },
    {
     "id": "g3",
     "texto": "3. Uma enquete na internet, num site de motos, diz que 90% dos brasileiros querem mais vagas para motos.",
     "certo": "selecao",
     "exp": "Quem visita um site de motos não representa o país."
    },
    {
     "id": "g4",
     "texto": "4. Uma escola mede a leitura dos alunos em março e em novembro, depois de usar um livro novo. A leitura melhorou.",
     "certo": "comparacao",
     "exp": "Temos o antes e o depois, mas a turma pode ter melhorado com a prática do ano. Falta uma turma parecida, com o livro antigo."
    },
    {
     "id": "g5",
     "texto": "5. Para saber se os ônibus são cheios, alguém pergunta só a quem anda às sete da manhã.",
     "certo": "selecao",
     "exp": "Ficaram de fora todos os outros horários."
    },
    {
     "id": "g6",
     "texto": "6. Ana, Rui e Davi contam que o show foi cancelado. Os três repetem o mesmo aviso de um grupo, sem ter procurado outra fonte.",
     "certo": "copia",
     "exp": "Se o aviso do grupo estiver errado, os três estarão errados."
    },
    {
     "id": "m1",
     "texto": "\"Desde que mudei de travesseiro, durmo melhor.\" Na mesma semana, a pessoa entrou de férias. O que isso muda?",
     "dica": "Quantas coisas mudaram ao mesmo tempo?",
     "depois": true,
     "opcoes": [
      [
       "a",
       "As férias mostram que o travesseiro é ruim"
      ],
      [
       "b",
       "O travesseiro novo explica as duas coisas"
      ],
      [
       "c",
       "As férias também podem explicar a melhora"
      ]
     ],
     "certo": "c",
     "exp": "Duas coisas mudaram juntas. Só com isso, não dá para separar uma da outra."
    },
    {
     "id": "m2",
     "texto": "Bairros com mais bombeiros nos incêndios têm mais prejuízo. Alguém propõe mandar menos bombeiros. Qual ideia explica as duas coisas juntas?",
     "dica": "Procure algo que aumente o número de bombeiros e também o prejuízo.",
     "depois": true,
     "opcoes": [
      [
       "a",
       "Incêndios maiores aumentam as duas"
      ],
      [
       "b",
       "Casas caras aumentam cada prejuízo"
      ],
      [
       "c",
       "A distância muda a hora da chegada"
      ]
     ],
     "certo": "a",
     "exp": "O tamanho do fogo aumenta o número de bombeiros e o prejuízo. Mandar menos gente poderia piorar."
    }
   ],
   "depois": "Diante de um número, pergunte: comparado com quê? Quem ficou de fora? De onde veio?",
   "camposDepois": [
    {
     "id": "justifique",
     "rotulo": "Escolha um dos casos. Que informação nova faria essa evidência pesar mais? Explique.",
     "exemplo": "No caso 4, medir também uma turma parecida que usou o livro antigo. Se a turma do livro novo melhorar bem mais, o livro ganha apoio."
    }
   ],
   "pistas": [
    "Tente completar: \"sem o tratamento, teria acontecido…\".",
    "Pergunte quem nunca poderia aparecer nessa contagem."
   ]
  },
  {
   "id": "u04-fontes",
   "camada": "principal",
   "tipo": "fontes",
   "icone": "📊",
   "titulo": "Compare: o número sozinho e o número comparado",
   "objetivo": "Ver como a mesma informação muda de peso quando há comparação.",
   "objetivos": [
    "o2",
    "o3"
   ],
   "duracao": 14,
   "instrucao": "Os dados abaixo são inventados. Uma loja diz: \"8 em cada 10 plantas cresceram com o nosso adubo\". Escreva o que você pensa. Depois veja a tabela completa, em \"Para consultar\".",
   "recurso": "A tabela da etapa. Funciona sem internet.",
   "ferramenta": "Os campos abaixo.",
   "evidencia": "Sua opinião antes e depois da tabela.",
   "posicaoMateriais": 2,
   "campos": [
    {
     "id": "antes",
     "rotulo": "Só com a frase da loja: você compraria o adubo? Por quê?"
    },
    {
     "id": "depois",
     "rotulo": "Veja a tabela em \"Para consultar\". O que ela muda? O que ainda falta saber?",
     "exemplo": "Sem adubo também cresceram 8 de 10, e a diferença na altura foi de 1 cm. A frase da loja era verdadeira, mas dizia pouco. Falta saber se as plantas eram iguais no começo e se a luz era a mesma."
    }
   ],
   "consulta": [
    {
     "id": "adubo",
     "titulo": "A tabela completa do adubo (dados inventados)",
     "sempre": true,
     "texto": [
      "As plantas dos dois grupos receberam a mesma água."
     ],
     "tabela": {
      "cab": [
       "Grupo",
       "Plantas",
       "Cresceram",
       "Altura média ganha"
      ],
      "linhas": [
       [
        "Com o adubo",
        "10",
        "8",
        "6 cm"
       ],
       [
        "Sem o adubo",
        "10",
        "8",
        "5 cm"
       ]
      ]
     }
    }
   ],
   "materiais": [
    {
     "funcao": "Podcast brasileiro: como saber se uma coisa causa outra.",
     "minutos": "50",
     "extensao": "Ficha do catálogo (V1); o áudio não foi ouvido nesta conferência.",
     "roteiro": {
      "antes": "Pense numa causa que você aceita sem conferir.",
      "durante": "Anote um critério que ajude a separar causa de coincidência.",
      "depois": "Aplique esse critério ao chá do Seu Nilo."
     },
     "ref": "pc-v-naruhodo",
     "opcional": true
    },
    {
     "funcao": "Artigo sobre erros de raciocínio e por que conferir em grupo ajuda. Mais difícil.",
     "minutos": "40",
     "extensao": "Ficha do catálogo (V1), sem nova leitura em 24/12/2026.",
     "roteiro": {
      "antes": "Por que uma pessoa inteligente também erra ao avaliar evidências?",
      "durante": "Leia o resumo e escolha um erro que você já cometeu.",
      "depois": "Quem poderia conferir uma decisão sua?"
     },
     "ref": "pc-andrade",
     "opcional": true
    }
   ],
   "pistas": [
    "Olhe primeiro para o grupo sem adubo.",
    "Pergunte se 1 cm de diferença, com dez plantas, pode ser acaso."
   ]
  },
  {
   "id": "u04-laboratorio",
   "camada": "principal",
   "tipo": "laboratorio",
   "icone": "🔬",
   "titulo": "Investigue: confira uma afirmação",
   "objetivo": "Seguir uma afirmação até a origem e dizer quanto ela merece de confiança.",
   "objetivos": [
    "o1",
    "o2",
    "o3"
   ],
   "duracao": 25,
   "instrucao": "Escolha uma afirmação simples que você ouviu ou leu. Evite expor pessoas. Sobre saúde, isto é só treino: não mude nenhum tratamento por causa dele.",
   "recurso": "Uma afirmação e, se tiver, internet. Sem internet, use a embalagem de um produto ou um panfleto.",
   "ferramenta": "As sete perguntas da aula e os campos abaixo.",
   "evidencia": "A afirmação, a origem, os pontos fracos e o seu julgamento.",
   "origem": "criar",
   "semIA": "Funciona sem IA. Com uma embalagem ou panfleto, funciona sem internet.",
   "adiavel": true,
   "blocos": [
    {
     "id": "a",
     "titulo": "1. Escreva a afirmação",
     "texto": [
      "Escreva a frase exata. Dê uma nota de 0 a 10 para o quanto você acredita nela agora."
     ],
     "campos": [
      {
       "id": "afirmacao",
       "rotulo": "A afirmação, onde você a encontrou e a sua nota."
      }
     ]
    },
    {
     "id": "b",
     "titulo": "2. Siga até a origem",
     "texto": [
      "Procure quem disse primeiro e como soube. Se não achar, anote até onde você chegou. Isso também é um resultado."
     ],
     "campos": [
      {
       "id": "origem",
       "rotulo": "Quem disse, como soube e o que ganha com isso? Há outra fonte com origem própria? Se ainda não pesquisou, use a loja do adubo."
      }
     ]
    },
    {
     "id": "c",
     "titulo": "3. Procure o outro lado",
     "texto": [
      "Agora procure algo que possa mostrar que a frase está errada. É mais difícil, porque gostamos de confirmar."
     ],
     "itens": [
      {
       "id": "busca",
       "texto": "Afirmação: \"café faz mal ao sono\". Qual busca dá mais chance de achar o que contraria?",
       "dica": "Qual delas não escolhe o resultado antes de olhar?",
       "opcoes": [
        [
         "a",
         "Relatos de pessoas que o café deixou acordadas"
        ],
        [
         "b",
         "Estudos que comparam sono com e sem café"
        ],
        [
         "c",
         "Motivos pelos quais o café estraga o sono"
        ]
       ],
       "certo": "b",
       "exp": "A comparação pode dar qualquer resultado. As outras duas já procuram quem concorda."
      }
     ],
     "campos": [
      {
       "id": "contra",
       "rotulo": "O que você encontrou a favor e contra?"
      }
     ]
    },
    {
     "id": "d",
     "titulo": "4. Julgue",
     "texto": [
      "Dê uma nova nota. Uma nota que não mudou também é um resultado, se você souber dizer por quê."
     ],
     "campos": [
      {
       "id": "julgamento",
       "rotulo": "Nova nota e a razão. O que ainda falta saber?"
      }
     ]
    }
   ],
   "modelo": "Um jeito possível de responder. Afirmação: \"esta escova limpa duas vezes mais\", da embalagem; nota 6. Origem: a letra miúda diz \"comparada a uma escova comum, em teste da fabricante\". É uma fonte só, e ela ganha com a venda. A favor: houve comparação. Contra: não diz quantas pessoas testaram nem como mediram. Nova nota: 4. A frase pode ser verdadeira, mas falta um teste de quem não vende a escova.",
   "pistas": [
    "Procure a letra miúda, a data e a palavra \"segundo\".",
    "Não achar a origem não prova que a frase é falsa. Diminui o peso dela."
   ]
  },
  {
   "id": "u04-sintese",
   "camada": "principal",
   "tipo": "registro",
   "icone": "✍",
   "titulo": "Defenda sua ideia",
   "objetivo": "Avaliar um caso com evidências que não combinam e chegar a uma conclusão do tamanho certo.",
   "objetivos": [
    "o1",
    "o2",
    "o3"
   ],
   "duracao": 16,
   "instrucao": "Volte ao chá do Seu Nilo e ao que você conferiu. Escreva como se explicasse a um amigo.",
   "recurso": "Seus registros e sua memória.",
   "ferramenta": "Os campos abaixo.",
   "evidencia": "Seu texto, guardado do jeito que você escreveu.",
   "relembrar": [
    {
     "rotulo": "Meu palpite sobre o chá",
     "de": "u04-comeco:palpite"
    },
    {
     "rotulo": "O que pensei do adubo antes da tabela",
     "de": "u04-fontes:antes"
    },
    {
     "rotulo": "O que concluí sobre a afirmação que conferi",
     "de": "u04-laboratorio:julgamento"
    }
   ],
   "campos": [
    {
     "id": "nilo",
     "rotulo": "Explique ao Seu Nilo, com respeito, o que o caso dele mostra e o que não mostra.",
     "exemplo": "O senhor tomou o chá e melhorou, e isso aconteceu mesmo. Só que muitos resfriados passam em poucos dias sem chá. Para saber se ele ajuda, eu compararia pessoas parecidas, com e sem o chá."
    },
    {
     "id": "conflito",
     "rotulo": "Sua rua está dividida. Vinte vizinhos dizem que a lombada diminuiu os acidentes. No mesmo trecho, os registros da prefeitura mostram 5 no mês antes e 7 no mês depois. O que cada fonte mediu? Qual pesa mais? O que você conclui e o que pediria?",
     "exemplo": "Os registros contam acidentes; os vizinhos contam a impressão deles, que pode incluir sustos sem registro. Para contar, os registros pesam mais. Mas de 5 para 7, em um mês, pode ser acaso. Ainda não dá para saber se a lombada ajuda. Pediria a contagem de vários meses e a de uma rua parecida, sem lombada."
    },
    {
     "id": "minha-regra",
     "rotulo": "Que pergunta você vai fazer da próxima vez antes de repassar uma notícia? Por que essa?"
    },
    {
     "id": "idiomas",
     "rotulo": "Quer treinar idiomas? Escreva \"compared to what?\" (comparado com quê?) numa situação sua.",
     "opcional": true
    }
   ],
   "consulta": [
    {
     "id": "idiomas",
     "titulo": "Para treinar idiomas",
     "texto": [
      "Isto não conta para o domínio da unidade."
     ],
     "tabela": {
      "cab": [
       "Português",
       "Inglês",
       "Mandarim"
      ],
      "linhas": [
       [
        "evidência",
        "evidence",
        "证据 (zhèngjù)"
       ],
       [
        "fonte",
        "source",
        "来源 (láiyuán)"
       ],
       [
        "causa",
        "cause",
        "原因 (yuányīn)"
       ]
      ]
     }
    }
   ],
   "pistas": [
    "Comece pelo que aconteceu de verdade. Só depois fale da causa.",
    "Uma conclusão pequena e correta vale mais que uma grande e insegura."
   ]
  },
  {
   "id": "u04-avaliacao",
   "camada": "principal",
   "tipo": "avaliacao",
   "icone": "✓",
   "titulo": "Avaliação: mostre o que aprendeu",
   "objetivo": "Resolver uma situação nova sem ajuda.",
   "objetivos": [
    "o1",
    "o2",
    "o3"
   ],
   "duracao": 15,
   "instrucao": "1. Copie o resumo. 2. Cole na conversa com o professor (ChatGPT) e escreva \"Pronto, estudei\". 3. Resolva o caso novo sem olhar a aula. 4. Volte aqui e anote o retorno do professor.",
   "recurso": "O resumo do que você fez. Ele não leva senhas nem chaves.",
   "ferramenta": "Botão \"Copiar resumo para avaliação\".",
   "evidencia": "O retorno do professor, com data. Estudar e praticar não dão nota: o domínio vem de resolver um caso novo sem ajuda."
  }
 ],
 "aprofundamento": [
  {
   "id": "u04-ap-pares",
   "camada": "aprofundamento",
   "tipo": "registro",
   "icone": "🔀",
   "titulo": "A evidência permite dizer isso?",
   "objetivo": "Ver como um detalhe muda o que se pode concluir.",
   "objetivos": [
    "o2",
    "o3"
   ],
   "duracao": 10,
   "instrucao": "Em cada par, só um detalhe muda. Diga se a evidência permite a conclusão ou se a conclusão vai além.",
   "recurso": "Este texto. Funciona sem internet.",
   "ferramenta": "Seus toques e uma resposta curta.",
   "evidencia": "Suas escolhas e o seu exemplo.",
   "blocos": [
    {
     "id": "a",
     "titulo": "1. A amostra",
     "texto": [
      "Conclusão dos dois casos: \"A maioria dos alunos da escola vem a pé.\""
     ],
     "textoDepois": [
      "O número de pessoas é igual. O que muda é quem podia ser escolhido."
     ],
     "itens": [
      {
       "id": "i1",
       "texto": "Sortearam 200 dos 400 alunos. Entre eles, 150 vêm a pé.",
       "opcoes": [
        [
         "a",
         "A conclusão vai além"
        ],
        [
         "b",
         "A evidência apoia bem"
        ]
       ],
       "certo": "b",
       "exp": "Foi sorteio, e metade da escola respondeu."
      },
      {
       "id": "i2",
       "texto": "Perguntaram a 200 alunos que moram na rua da escola. Entre eles, 150 vêm a pé.",
       "opcoes": [
        [
         "a",
         "A conclusão vai além"
        ],
        [
         "b",
         "A evidência apoia bem"
        ]
       ],
       "certo": "a",
       "exp": "Quem mora perto vem mais a pé. Os outros ficaram de fora."
      }
     ],
     "retornoDepois": true
    },
    {
     "id": "b",
     "titulo": "2. A comparação",
     "texto": [
      "Conclusão dos dois casos: \"A luz nova reduziu os furtos na praça.\""
     ],
     "itens": [
      {
       "id": "i3",
       "texto": "Os furtos caíram na praça. Nas praças parecidas, sem luz nova, também caíram igual.",
       "opcoes": [
        [
         "a",
         "A evidência apoia bem"
        ],
        [
         "b",
         "A conclusão vai além"
        ]
       ],
       "certo": "b",
       "exp": "Outra coisa pode ter diminuído os furtos em toda parte."
      },
      {
       "id": "i4",
       "texto": "Os furtos caíram na praça. Nas praças parecidas, sem luz nova, continuaram iguais.",
       "opcoes": [
        [
         "a",
         "A evidência apoia bem"
        ],
        [
         "b",
         "A conclusão vai além"
        ]
       ],
       "certo": "a",
       "exp": "Agora a queda aparece onde a luz mudou. Ainda não é prova, mas o apoio cresceu."
      }
     ]
    },
    {
     "id": "c",
     "titulo": "3. Agora o seu",
     "texto": [
      "Pense em uma conclusão que você ouviu nesta semana."
     ],
     "campos": [
      {
       "id": "detalhe",
       "rotulo": "Que detalhe faria a evidência apoiar bem essa conclusão? Que detalhe a derrubaria?"
      }
     ]
    }
   ]
  },
  {
   "id": "u04-ap-quantico",
   "camada": "aprofundamento",
   "tipo": "registro",
   "icone": "⚛️",
   "titulo": "A consciência muda a realidade quântica?",
   "objetivo": "Avaliar evidências numa controvérsia da física, sem precisar de contas.",
   "objetivos": [
    "o1",
    "o2",
    "o3"
   ],
   "duracao": 40,
   "instrucao": "Em física, \"observar\" costuma querer dizer medir: uma interação que deixa registro. Leia os três textos. Um relata um experimento, um conta como as teorias interpretam e um conta uma tentativa de repetição. Para cada um, responda: o que ele apoia? O que ele não permite concluir?",
   "recurso": "Os três resumos abaixo. Funciona sem internet. As fontes estão em \"Para consultar\".",
   "ferramenta": "Os campos abaixo.",
   "evidencia": "Sua análise dos três textos.",
   "pontos": [
    "**Moléculas aquecidas (2004).** Em Viena, moléculas de carbono formavam um padrão de faixas. Quanto mais quentes, mais fracas ficavam as faixas. Os autores explicam que a molécula quente emite luz, e essa luz leva informação sobre o caminho.",
    "**O que dizem as teorias.** Os físicos ainda discutem como entender a medição. Existe uma proposta em que a consciência participa. As abordagens principais não dão papel especial a ela.",
    "**Um teste com participantes.** Um grupo afirmou ter medido um efeito da atenção humana. Outro grupo encomendou uma repetição ao mesmo pesquisador e analisou os dados. O resultado previsto não se confirmou, e apareceu um resultado \"positivo\" até em testes sem participantes. O grupo original contestou essa análise."
   ],
   "consulta": [
    {
     "id": "fontes",
     "titulo": "De onde vieram os três textos",
     "tabela": {
      "cab": [
       "Texto",
       "Fonte",
       "Para achar"
      ],
      "linhas": [
       [
        "Moléculas aquecidas",
        "Hackermüller e colegas, revista Nature, 2004 (em inglês)",
        "doi.org/10.1038/nature02276"
       ],
       [
        "O que dizem as teorias",
        "Enciclopédia de Filosofia de Stanford, \"Philosophical Issues in Quantum Theory\" (em inglês)",
        "plato.stanford.edu/entries/qt-issues"
       ],
       [
        "Teste: a repetição",
        "Walleczek e von Stillfried, Frontiers in Psychology, 2019 (em inglês)",
        "doi.org/10.3389/fpsyg.2019.01891"
       ],
       [
        "Teste: a contestação",
        "Radin e colegas, Frontiers in Psychology, 2020 (em inglês)",
        "doi.org/10.3389/fpsyg.2020.00726"
       ]
      ]
     },
     "texto": [
      "O Claude leu partes dessas páginas, não os textos inteiros. Falta a revisão de alguém da física."
     ]
    }
   ],
   "campos": [
    {
     "id": "tres",
     "rotulo": "Analise os três textos, um por vez. Que conclusão ainda seria apressada?"
    },
    {
     "id": "texto-c",
     "rotulo": "Responda à pergunta do título em três a cinco frases, sem exagerar para nenhum lado."
    }
   ]
  },
  {
   "id": "u04-ap-testemunho",
   "camada": "aprofundamento",
   "tipo": "registro",
   "icone": "🎬",
   "titulo": "Quando as testemunhas discordam",
   "objetivo": "Ver o que fazer quando os relatos não combinam.",
   "objetivos": [
    "o1"
   ],
   "duracao": 25,
   "instrucao": "Peça a duas ou três pessoas que contem o mesmo acontecimento, separadas. Marque o que todas dizem, o que só uma diz e o que se contradiz.",
   "recurso": "Pessoas que viveram a mesma situação. Opcional: o filme Rashomon (pc-f-rashomon; ficção, não é evidência).",
   "ferramenta": "Campo abaixo.",
   "evidencia": "A comparação dos relatos.",
   "campos": [
    {
     "id": "relatos",
     "rotulo": "O que combina? O que você procuraria para resolver a parte que não combina?"
    }
   ]
  },
  {
   "id": "u04-transferencia",
   "camada": "aprofundamento",
   "tipo": "registro",
   "icone": "↗",
   "titulo": "Use em outras situações",
   "objetivo": "Usar as mesmas perguntas em saúde, compras e trabalho.",
   "objetivos": [
    "o1",
    "o2",
    "o3"
   ],
   "duracao": 20,
   "instrucao": "Escolha uma das três situações e responda só a ela. É treino: não serve como prova, porque você já viu as perguntas.",
   "recurso": "As três situações abaixo.",
   "ferramenta": "Campo abaixo.",
   "evidencia": "Resposta guardada como original.",
   "pontos": [
    "Saúde: uma pulseira foi usada por 20 pessoas, e 15 dormiram melhor. O que falta para dizer que ela funciona?",
    "Compras: um aparelho tem nota 4,9 com 12 opiniões; outro tem 4,5 com 3 mil. Qual você compraria? O que mais olharia?",
    "Trabalho: depois de um treinamento, as vendas subiram em dezembro. O que mais poderia explicar?"
   ],
   "campos": [
    {
     "id": "escolhida",
     "rotulo": "Escreva qual situação você escolheu e responda."
    },
    {
     "id": "outra",
     "rotulo": "Quer fazer outra?",
     "opcional": true
    }
   ]
  }
 ],
 "recuperacao": [
  {
   "id": "u04-rec-comparar",
   "camada": "recuperacao",
   "tipo": "registro",
   "icone": "↺",
   "titulo": "Reforço A: comparado com quê?",
   "objetivo": "Achar a comparação que falta.",
   "objetivos": [
    "o2"
   ],
   "duracao": 5,
   "instrucao": "\"Nove em cada dez alunos deste curso conseguiram emprego.\" Escreva dois números que você pediria antes de se impressionar.",
   "recurso": "Papel ou este campo.",
   "ferramenta": "Campo abaixo.",
   "evidencia": "Sua resposta, guardada como original.",
   "campos": [
    {
     "id": "numeros",
     "rotulo": "Os dois números e por que ajudam"
    }
   ],
   "aparecequando": "erros:u04-classificar"
  },
  {
   "id": "u04-rec-causa",
   "camada": "recuperacao",
   "tipo": "registro",
   "icone": "↺",
   "titulo": "Reforço B: três explicações para um par",
   "objetivo": "Separar correlação e causa.",
   "objetivos": [
    "o2"
   ],
   "duracao": 5,
   "instrucao": "Quem dorme com sapato acorda com dor de cabeça. Escreva três explicações: o sapato causa, a dor causa ou outra coisa causa os dois.",
   "recurso": "Papel ou este campo.",
   "ferramenta": "Campo abaixo.",
   "evidencia": "Sua resposta, guardada como original.",
   "campos": [
    {
     "id": "tres",
     "rotulo": "As três explicações e a mais provável"
    }
   ]
  },
  {
   "id": "u04-rec-fonte",
   "camada": "recuperacao",
   "tipo": "registro",
   "icone": "↺",
   "titulo": "Reforço C: seguir a fonte",
   "objetivo": "Ver se as fontes são independentes.",
   "objetivos": [
    "o1"
   ],
   "duracao": 5,
   "instrucao": "Pense numa notícia que três pessoas contaram a você. Desenhe setas de quem ouviu de quem. Quantas origens há?",
   "recurso": "Papel ou este campo.",
   "ferramenta": "Campo abaixo.",
   "evidencia": "Sua resposta, guardada como original.",
   "campos": [
    {
     "id": "origens",
     "rotulo": "O caminho da notícia"
    }
   ]
  },
  {
   "id": "u04-rec-tamanho",
   "camada": "recuperacao",
   "tipo": "registro",
   "icone": "↺",
   "titulo": "Reforço D: conclusão do tamanho certo",
   "objetivo": "Ajustar a conclusão ao que foi visto.",
   "objetivos": [
    "o3"
   ],
   "duracao": 5,
   "instrucao": "\"O remédio funciona para todos.\" Reescreva para caber nisto: 30 adultos de uma cidade, uma semana, 20 melhoraram.",
   "recurso": "Papel ou este campo.",
   "ferramenta": "Campo abaixo.",
   "evidencia": "Sua resposta, guardada como original.",
   "campos": [
    {
     "id": "reescrita",
     "rotulo": "Minha frase reescrita"
    }
   ]
  }
 ],
 "termos": {
  "evidência": "Evidência é uma informação que muda o peso de uma afirmação, a favor ou contra.",
  "fonte": "Fonte é de onde vem a informação: uma pessoa, um documento, uma medida.",
  "testemunho": "Testemunho é o que alguém conta que viu, ouviu ou sabe.",
  "viés": "Viés é um desvio que puxa o resultado para um lado, mesmo sem intenção.",
  "correlação": "Correlação é quando duas coisas mudam juntas. Isso não diz, sozinho, qual causa qual.",
  "causa comum": "É algo que influencia as duas coisas que andam juntas.",
  "grupo de comparação": "São pessoas ou coisas parecidas que não receberam o que está sendo testado.",
  "incerteza": "Incerteza é o quanto uma conclusão ainda pode mudar com novas informações.",
  "estudo observacional": "É um estudo que acompanha o que já acontece, sem decidir quem recebe o quê.",
  "ensaio com sorteio": "É um estudo em que um sorteio decide quem recebe o tratamento."
 },
 "sondagem": {
  "um": {
   "texto": "Um vizinho diz que a feira mudou de dia. O que dá mais peso ao que ele diz?",
   "opcoes": [
    [
     "a",
     "Ele fala disso com muita certeza"
    ],
    [
     "b",
     "Ele esteve lá hoje e viu o aviso"
    ],
    [
     "c",
     "Ele mora na rua há muitos anos"
    ]
   ],
   "certo": "b",
   "exp": "Ter visto o aviso tem ligação com a mudança. Certeza e tempo de casa, sozinhos, não mostram isso."
  },
  "dois": {
   "texto": "Países que comem mais chocolate ganham mais prêmios de ciência. Qual hipótese propõe uma causa comum?",
   "opcoes": [
    [
     "a",
     "Comer chocolate melhora a concentração"
    ],
    [
     "b",
     "Ganhar prêmio faz vender mais chocolate"
    ],
    [
     "c",
     "A renda do país aumenta as duas coisas"
    ]
   ],
   "certo": "c",
   "exp": "A renda pode aumentar o consumo e o dinheiro para pesquisa. As outras duas dizem que uma coisa causa a outra. Todas ainda pedem conferência."
  }
 }
}
/* PERCURSO-FIM */
);
