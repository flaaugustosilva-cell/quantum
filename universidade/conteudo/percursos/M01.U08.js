// Percurso interativo de M01.U08 — PILOTO v1 (24/12/2026). Texto em teste: espera o aceite do Flavio.
// Segue o modelo de M01.U01 v3.2 e o Currículo, as Metodologias e o Guia v1.4. Fontes e limites: docs/universidade/m01u02-u08-pareceres.md.
// O guia reservado do avaliador NÃO entra no app. Formato e regras: conteudo/percursos/LEIA-ME.md.
// O bloco entre PERCURSO-INICIO e PERCURSO-FIM precisa ser JSON.
(window.UP_PERCURSOS = window.UP_PERCURSOS || []).push(
/* PERCURSO-INICIO */
{
 "codigo": "M01.U08",
 "versao": 1,
 "rotulo": "v1",
 "estado": "piloto",
 "atualizado": "2026-12-24",
 "titulo": "Limites e transformação do conhecimento",
 "fonte": "Escrita pelo Claude em 24/12/2026 a partir do Currículo, das Metodologias e do Guia v1.4, no modelo de M01.U01 v3.2. Espera o aceite do Flavio.",
 "aviso": "Modo de teste • Seu progresso fica separado.",
 "pergunta": "Como mudar de ideia por boas razões, sem duvidar de tudo?",
 "metaDominio": "D3",
 "objetivos": [
  {
   "id": "o1",
   "texto": "Explicar por que uma conclusão foi revista e decidir se uma novidade pede mudar, esperar ou manter.",
   "meta": "D3",
   "criterio": "Num caso novo, compara a evidência nova com a antiga e escolhe uma mudança do tamanho certo, com a razão.",
   "critico": "Dizer que mudar prova que nada é confiável, ou que ser recusado prova que se está certo.",
   "aplicar": "Dê uma conclusão bem apoiada e uma novidade fraca. Depois, uma novidade forte."
  },
  {
   "id": "o2",
   "texto": "Analisar uma controvérsia ou uma replicação que falhou, separando fatos, método e valores.",
   "meta": "D3",
   "criterio": "Diz sobre o que é o desacordo, dá mais de uma razão para resultados diferentes e aponta que informação ajudaria.",
   "critico": "Concluir fraude ou mentira só porque dois resultados diferem.",
   "aplicar": "Dê dois estudos que discordam, com uma diferença de método escondida no texto."
  },
  {
   "id": "o3",
   "texto": "Avaliar o próprio conhecimento: dizer quanta certeza tem, por quê e o que faria mudar.",
   "meta": "D3",
   "criterio": "Dá uma nota de confiança com razão, aponta um limite do que sabe e reconhece um erro sem escondê-lo.",
   "critico": "Dizer que tem certeza total sem razão, ou esconder que a primeira resposta estava errada.",
   "aplicar": "Peça a confiança antes de dar o retorno. Depois pergunte o que a pessoa mudaria."
  }
 ],
 "comoEstudar": "Dê um palpite antes de ler a explicação. Diga quanta certeza você tem. Se mudar de ideia, escreva a correção: a primeira resposta continua guardada. Esta unidade fecha o módulo; divida em duas ou três sessões.",
 "revisoesTarefas": [
  {
   "dias": 1,
   "tarefa": "Sem olhar a aula: conte por que a ideia de Wegener demorou a ser aceita. O que faltava e o que apareceu depois?"
  },
  {
   "dias": 7,
   "tarefa": "Uma manchete diz: \"Novo estudo derruba tudo o que se sabia sobre o café\".\n1. Que três perguntas você faz antes de mudar de ideia?\n2. O estudo teve 25 pessoas, e há dezenas de estudos maiores. O que você conclui?"
  },
  {
   "dias": 30,
   "tarefa": "Um grupo diz que ouvir chuva gravada ajuda a dormir. Outro grupo vai repetir o estudo.\n1. Se a ideia estiver certa, o que você espera ver?\n2. Dê sua confiança, de 0 a 100%, e a razão.",
   "depois": "Na repetição, não houve diferença. O primeiro estudo foi feito com 30 estudantes em época de provas. O segundo, com 300 adultos em férias.\n1. O que pode explicar a diferença?\n2. Qual é a sua confiança agora? O que você pediria?"
  },
  {
   "dias": 90,
   "tarefa": "Escolha a ideia do Módulo 1 que mais mudou o seu jeito de pensar. Ensine essa ideia a alguém com um caso novo. Depois anote: o que a pessoa perguntou que você não soube responder?"
  }
 ],
 "passos": [
  {
   "id": "u08-comeco",
   "camada": "principal",
   "tipo": "registro",
   "icone": "🔄",
   "titulo": "Observe: a explicação que mudou",
   "objetivo": "Notar que mudar de ideia pode ser sinal de que o método funciona.",
   "objetivos": [
    "o1"
   ],
   "duracao": 5,
   "instrucao": "Leia o caso e toque no que achar melhor. Aqui ninguém dá nota. Seu palpite fica guardado para você conferir depois.",
   "recurso": "Este texto. Funciona sem internet.",
   "ferramenta": "Seus toques na tela.",
   "evidencia": "Seu palpite, guardado com a data.",
   "blocos": [
    {
     "id": "a",
     "titulo": "A úlcera",
     "texto": [
      "Por muito tempo, a explicação mais aceita para a úlcera no estômago era o estresse e o modo de vida.",
      "Em 1982, Robin Warren e Barry Marshall ligaram muitas úlceras a uma bactéria. Vieram mais testes, e o tratamento passou a usar antibióticos.",
      "Alguém diz: \"a medicina vive mudando de ideia, então não dá para confiar nela\"."
     ],
     "itens": [
      {
       "id": "palpite",
       "texto": "O que você acha?",
       "opcoes": [
        [
         "a",
         "Concordo"
        ],
        [
         "b",
         "Discordo"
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
       "texto": "O que fez a explicação mudar?",
       "dica": "O que apareceu entre a ideia antiga e a nova?",
       "opcoes": [
        [
         "a",
         "A opinião do médico mais conhecido"
        ],
        [
         "b",
         "O cansaço com a explicação antiga"
        ],
        [
         "c",
         "Novas evidências, testadas várias vezes"
        ]
       ],
       "certo": "c",
       "exp": "No começo, muitos duvidaram. O que pesou foi o conjunto de testes, inclusive a cura com antibióticos."
      }
     ]
    },
    {
     "id": "c",
     "titulo": "E quem nunca muda?",
     "texto": [
      "Imagine um guia de saúde que não mudou uma linha em 50 anos."
     ],
     "itens": [
      {
       "id": "i3",
       "texto": "O que vale perguntar sobre ele?",
       "dica": "Surgiram informações novas nesses 50 anos?",
       "opcoes": [
        [
         "a",
         "Se ele tem mais páginas que os outros"
        ],
        [
         "b",
         "Se foi escrito por alguém muito respeitado"
        ],
        [
         "c",
         "Se alguém conferiu com os estudos novos"
        ]
       ],
       "certo": "c",
       "exp": "Não mudar pode ser acerto ou descuido. É preciso ver se ele foi conferido."
      }
     ]
    }
   ]
  },
  {
   "id": "u08-aula",
   "camada": "principal",
   "tipo": "registro",
   "icone": "📖",
   "titulo": "Aprenda: mudar bem de ideia",
   "objetivo": "Entender revisão, paradigma, controvérsia, replicação, ciência aberta e metacognição.",
   "objetivos": [
    "o1",
    "o2",
    "o3"
   ],
   "duracao": 23,
   "instrucao": "São seis partes curtas. Primeiro só toques, depois você pensa sobre o seu próprio jeito de aprender. Se quiser, pare no meio e volte depois.",
   "recurso": "Texto do aplicativo. Funciona sem internet.",
   "ferramenta": "Seus toques e três respostas curtas.",
   "evidencia": "Respostas guardadas do jeito que você escreveu.",
   "blocos": [
    {
     "id": "a",
     "titulo": "1. Incerteza não é ignorância",
     "texto": [
      "\"Não sei nada\" e \"sei com uma margem\" são coisas diferentes. A **incerteza** diz o tamanho da margem.",
      "A mesa mede 120 cm, com um erro de até 1 cm. Isso é informação boa: ela com certeza passa numa porta de 150.",
      "Há perguntas bem respondidas, outras em disputa e outras quase sem resposta. Convém não tratá-las do mesmo jeito."
     ],
     "itens": [
      {
       "id": "i1",
       "texto": "O serviço de tempo prevê 80% de chance de chuva aqui amanhã. O que os 80% descrevem?",
       "dica": "A previsão fala deste lugar e deste período. O que ela mede?",
       "opcoes": [
        [
         "a",
         "A chance de chover aqui nesse período"
        ],
        [
         "b",
         "A parte do dia em que vai chover aqui"
        ],
        [
         "c",
         "A parte da cidade que vai ter chuva"
        ]
       ],
       "certo": "a",
       "exp": "Quando o serviço acerta bem o tamanho da confiança, chove em cerca de 80% dos muitos dias assim. Em dez dias, o número pode variar."
      }
     ],
     "contraste": {
      "ideia": "incerteza bem dita",
      "sim": "\"Chega entre 8h e 8h15.\"",
      "nao": "\"Chega quando chegar.\"",
      "porque": "A primeira diz a margem e pode ser conferida."
     }
    },
    {
     "id": "b",
     "titulo": "2. Revisar não é trocar por gosto",
     "texto": [
      "Em 1912, Alfred Wegener defendeu que os continentes se movem. Mostrou costas que se encaixam e fósseis iguais em lados opostos do mar.",
      "Muitos geólogos recusaram, porque as causas que ele propôs para o movimento não convenceram. Nos anos 1960, medidas do fundo do oceano mostraram um modo possível.",
      "Uma **revisão** tem razões que outros podem examinar."
     ],
     "itens": [
      {
       "id": "i2",
       "texto": "Rejeitar Wegener no começo foi sempre má-fé?",
       "dica": "Que parte da explicação dele faltava?",
       "opcoes": [
        [
         "a",
         "Não, faltava uma causa convincente"
        ],
        [
         "b",
         "Sim, os fósseis já provavam tudo"
        ],
        [
         "c",
         "Não, faltava qualquer evidência"
        ]
       ],
       "certo": "a",
       "exp": "Ele tinha pistas fortes e uma lacuna séria. Alguns zombaram dele, e isso foi injusto. Pedir a explicação que faltava era correto."
      }
     ],
     "contraste": {
      "ideia": "revisão com razão",
      "sim": "\"Mudei porque a medida nova contraria a antiga.\"",
      "nao": "\"Mudei porque a ideia nova está na moda.\"",
      "porque": "A moda não diz nada sobre os continentes."
     }
    },
    {
     "id": "c",
     "titulo": "3. Óculos que a gente não vê",
     "texto": [
      "Thomas Kuhn chamou de **paradigma** o conjunto de ideias, exemplos e métodos que uma comunidade usa sem discutir a toda hora.",
      "Ele ajuda a trabalhar, porque ninguém recomeça do zero. Também pode esconder o que não cabe nele.",
      "Quando os problemas se acumulam, pode vir uma mudança grande. Nem toda novidade é uma dessas."
     ],
     "itens": [
      {
       "id": "i3",
       "texto": "Alguém diz: \"riram de Wegener e ele estava certo; estão rindo de mim, logo estou certo\". Qual é a falha?",
       "dica": "Quantos outros também foram recusados?",
       "opcoes": [
        [
         "a",
         "Wegener estava errado sobre os continentes"
        ],
        [
         "b",
         "Muita gente recusada estava mesmo errada"
        ],
        [
         "c",
         "Riem mais de quem apresenta evidências"
        ]
       ],
       "certo": "b",
       "exp": "Ser recusado não é evidência. O que contou a favor de Wegener foram as medidas."
      }
     ],
     "contraste": {
      "ideia": "paradigma",
      "sim": "\"Todos aqui começam supondo que germes causam infecções.\"",
      "nao": "\"Hoje medi a febre de um paciente.\"",
      "porque": "O primeiro é um ponto de partida comum. O segundo é um dado."
     }
    },
    {
     "id": "d",
     "titulo": "4. Fazer de novo",
     "texto": [
      "Em 2015, um grupo publicou a repetição de 100 estudos de psicologia. Entre os originais, 97% atingiam o critério estatístico usado. Nas repetições, 36%.",
      "Esse critério compara os dados com o que se esperaria se não houvesse efeito. Ele não mede se o efeito é grande nem decide sozinho se o estudo está certo.",
      "Repetir um estudo com dados novos é uma **replicação**. Falhar uma vez não prova que o original era falso. Mas pede cautela.",
      "Uma das causas: revistas preferiam publicar resultados positivos, e os outros ficavam na gaveta."
     ],
     "itens": [
      {
       "id": "i4",
       "texto": "Vinte grupos testam uma ideia falsa. Um acha efeito por acaso, e só esse é publicado. O que o leitor vê?",
       "dica": "O que aconteceu com os outros dezenove?",
       "opcoes": [
        [
         "a",
         "Vinte resultados que se contradizem"
        ],
        [
         "b",
         "Uma ideia que já foi bem testada"
        ],
        [
         "c",
         "Um resultado que parece melhor do que é"
        ]
       ],
       "certo": "c",
       "exp": "Os dezenove ficaram na gaveta. Sem saber deles, o leitor dá peso demais ao que sobrou."
      }
     ],
     "campos": [
      {
       "id": "gaveta",
       "rotulo": "Onde, no seu dia a dia, só os casos de sucesso aparecem? O que fica na gaveta?",
       "exemplo": "Nas redes, vejo quem abriu um negócio e ficou rico. Não vejo os que fecharam em seis meses."
      }
     ]
    },
    {
     "id": "e",
     "titulo": "5. Mostrar o caminho",
     "texto": [
      "Na **ciência aberta**, os pesquisadores mostram dados, métodos e textos, para que outros confiram. Alguns registram o plano antes de começar.",
      "Há limites: dados pessoais de pacientes precisam de proteção.",
      "Numa **controvérsia**, separe o tipo de desacordo. É sobre fatos? Sobre método? Ou sobre valores, como o que é justo?"
     ],
     "itens": [
      {
       "id": "i5",
       "texto": "Duas pessoas concordam que a obra custa 2 milhões e reduz 10 acidentes por ano. Discordam se vale a pena. O desacordo é sobre quê?",
       "dica": "Elas discordam dos números?",
       "opcoes": [
        [
         "a",
         "Fatos: quantos acidentes haverá"
        ],
        [
         "b",
         "Valores: o que é mais importante"
        ],
        [
         "c",
         "Método: como contar os acidentes"
        ]
       ],
       "certo": "b",
       "exp": "Os números são aceitos pelos dois. Mais uma medida não resolveria; é preciso discutir prioridades."
      }
     ],
     "contraste": {
      "ideia": "desacordo sobre fatos",
      "sim": "\"Quantas pessoas usam a ponte?\"",
      "nao": "\"A ponte deve ser grátis?\"",
      "porque": "A primeira se resolve contando. A segunda envolve o que achamos justo."
     }
    },
    {
     "id": "f",
     "titulo": "6. Pensar sobre o próprio pensar",
     "texto": [
      "**Metacognição** é notar como você pensa e aprende. \"Eu entendi mesmo ou só reconheço as palavras?\"",
      "Reler dá sensação de saber. Fechar o texto e explicar mostra o que ficou.",
      "**Calibrar** é acertar o tamanho da confiança. Se você diz \"90% de certeza\", deveria acertar perto de 9 em cada 10."
     ],
     "itens": [
      {
       "id": "i6",
       "texto": "Davi releu o capítulo três vezes e acha que sabe tudo. Qual é o melhor teste para ele?",
       "dica": "O que ele ainda não fez com o livro fechado?",
       "opcoes": [
        [
         "a",
         "Reler o capítulo mais uma vez com calma"
        ],
        [
         "b",
         "Marcar as frases que já parecem conhecidas"
        ],
        [
         "c",
         "Explicar o capítulo sem olhar o livro"
        ]
       ],
       "certo": "c",
       "exp": "Reconhecer é mais fácil que lembrar. Explicar sem olhar mostra os buracos."
      }
     ],
     "campos": [
      {
       "id": "buraco",
       "rotulo": "Escolha uma ideia do Módulo 1 que você acha que sabe. Explique em duas frases, sem olhar.",
       "exemplo": "Validade: se as premissas fossem verdadeiras, a conclusão teria de ser. Um argumento pode ser válido e ter uma premissa falsa."
      },
      {
       "id": "confere",
       "rotulo": "Agora confira na aula. O que faltou ou saiu errado?"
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
        "Incerteza",
        "O tamanho da margem de erro",
        "120 cm, mais ou menos 1"
       ],
       [
        "Revisão",
        "Mudar por razões que outros podem examinar",
        "A causa das úlceras"
       ],
       [
        "Paradigma",
        "Ideias e métodos que uma comunidade usa como base",
        "Germes causam infecções"
       ],
       [
        "Replicação",
        "Fazer o estudo de novo, com dados novos",
        "Os 100 estudos de 2015"
       ],
       [
        "Ciência aberta",
        "Mostrar dados e métodos para conferência",
        "Plano registrado antes"
       ],
       [
        "Controvérsia",
        "Desacordo público e sério",
        "Fatos, método ou valores"
       ],
       [
        "Metacognição",
        "Notar como você pensa e aprende",
        "\"Entendi ou só reconheci?\""
       ],
       [
        "Calibrar",
        "Acertar o tamanho da confiança",
        "90% de certeza, 9 em 10 certas"
       ]
      ]
     }
    },
    {
     "id": "responsabilidade",
     "titulo": "Antes de afirmar ou repassar",
     "tabela": {
      "cab": [
       "Pergunta",
       "De qual unidade vem"
      ],
      "linhas": [
       [
        "Vi ou concluí?",
        "1"
       ],
       [
        "Que razão eu tenho?",
        "2"
       ],
       [
        "A conclusão sai das razões?",
        "3"
       ],
       [
        "Comparado com quê?",
        "4"
       ],
       [
        "O teste mudou uma coisa só?",
        "5"
       ],
       [
        "O que derrubaria esta ideia?",
        "6"
       ],
       [
        "Quem ficou sem voz?",
        "7"
       ],
       [
        "Quanta certeza eu tenho, e o que me faria mudar?",
        "8"
       ]
      ]
     }
    },
    {
     "id": "wegener",
     "titulo": "Mais a fundo: do fundo do mar à aceitação",
     "texto": [
      "Wegener usou o encaixe das costas, rochas parecidas no Brasil e na África, sinais de gelo antigo e fósseis como o do Mesosaurus, um réptil achado dos dois lados do Atlântico.",
      "Em 1928, numa palestra, Arthur Holmes propôs que o calor move lentamente o interior da Terra. O texto completo saiu em 1931. Poucos aceitaram na época. Em 1962, Harry Hess propôs que o fundo do oceano se abre e cresce.",
      "Em 1963, Vine e Matthews mostraram que as faixas magnéticas do fundo do mar combinavam com essa ideia. No fim da década, a maioria já aceitava as placas.",
      "Repare: a ideia aceita não é igual à de Wegener. São placas que se movem, e não só continentes deslizando."
     ]
    },
    {
     "id": "pares",
     "titulo": "Mais a fundo: a revisão por pares",
     "texto": [
      "Antes de publicar um estudo, muitas revistas pedem que outros especialistas da área o leiam. Isso é a **revisão por pares**.",
      "Eles podem achar erros, pedir mudanças ou recomendar que o estudo não saia.",
      "Mas ela não garante que o estudo está certo. Quem revisa pode não ver um erro. Em geral, também não refaz o estudo.",
      "Depois de publicado, outros ainda podem conferir, criticar e repetir.",
      "Cuidado com a palavra: na parte 2, revisão era mudar de ideia com razões. Aqui, é a leitura feita por outros especialistas."
     ]
    },
    {
     "id": "replicar",
     "titulo": "Mais a fundo: por que uma replicação pode falhar",
     "texto": [
      "**O original era um acaso.** Com muitos testes, alguns dão positivo por sorte.",
      "**A repetição foi diferente.** Outro lugar, outra época, outras pessoas.",
      "**O efeito é menor do que parecia.** O estudo novo precisa de mais gente para notá-lo.",
      "**Houve erro ou fraude.** Existe, mas não é a primeira conclusão a tirar.",
      "O número 36% é daqueles 100 estudos, tirados de três revistas. Ele não diz que 64% de toda a ciência é falsa."
     ]
    }
   ],
   "pistas": [
    "Pergunte o que mudou: o fato, a evidência ou só a opinião?",
    "Para saber se você sabe, feche a aula e explique.",
    "Confiança boa tem tamanho. Diga quanto e por quê."
   ]
  },
  {
   "id": "u08-classificar",
   "camada": "principal",
   "tipo": "classificar",
   "icone": "✎",
   "titulo": "Diferencie: é hora de mudar?",
   "objetivo": "Decidir se uma notícia nova pede mudar, esperar ou manter a conclusão.",
   "objetivos": [
    "o1",
    "o2"
   ],
   "duracao": 10,
   "instrucao": "Notícias inventadas. Muitos estudos indicam que uma vacina protege. Cada notícia fala da proteção, da duração, da dose ou de uma reação. Toque em \"Rever\" se ela dá razão forte para mudar uma conclusão. Em \"Esperar\" se é um sinal que pede mais estudo. Em \"Manter\" se não traz informação que conte.",
   "recurso": "Seis notícias inventadas e dois desafios.",
   "ferramenta": "Seus toques e uma frase sua.",
   "evidencia": "A primeira escolha de cada notícia e a sua justificativa.",
   "opcoes": [
    [
     "rever",
     "Rever"
    ],
    [
     "esperar",
     "Esperar"
    ],
    [
     "manter",
     "Manter"
    ]
   ],
   "itens": [
    {
     "id": "g1",
     "texto": "1. Um ator famoso diz que não acredita na vacina.",
     "certo": "manter",
     "exp": "É a opinião de alguém conhecido. Não traz informação sobre a vacina."
    },
    {
     "id": "g2",
     "texto": "2. Um estudo pequeno, com 20 pessoas, sugere que a proteção cai depois de um ano.",
     "certo": "esperar",
     "exp": "É um sinal que merece atenção. Com 20 pessoas, o acaso ainda pesa muito."
    },
    {
     "id": "g3",
     "texto": "3. Quatro estudos grandes, de grupos diferentes, mostram que a proteção cai depois de um ano.",
     "certo": "rever",
     "exp": "São estudos independentes e grandes. Revemos a ideia de quanto tempo a proteção dura, e não a de que ela existe."
    },
    {
     "id": "g4",
     "texto": "4. Uma mensagem sem autor diz que \"a verdade sobre a vacina está sendo escondida\".",
     "certo": "manter",
     "exp": "Não diz qual verdade nem como se soube. Não há o que avaliar."
    },
    {
     "id": "g5",
     "texto": "5. Uma revisão de muitos estudos mostra que uma dose menor protege igual e dá menos febre.",
     "certo": "rever",
     "exp": "Revemos a ideia de que a dose maior é necessária. Isto é treino e não orienta a vacinação de ninguém."
    },
    {
     "id": "g6",
     "texto": "6. Um hospital relata três casos de uma reação rara, ainda sem saber a causa.",
     "certo": "esperar",
     "exp": "Precisa ser investigado logo. Três casos não dizem se a vacina foi a causa nem com que frequência ocorre."
    },
    {
     "id": "m1",
     "texto": "\"Os cientistas mudaram a dose; logo, antes estavam mentindo.\" Qual resposta é melhor?",
     "dica": "O que mudou entre a primeira recomendação e a segunda?",
     "depois": true,
     "opcoes": [
      [
       "a",
       "A mudança, por si, não prova mentira"
      ],
      [
       "b",
       "A mudança prova que a dose era falsa"
      ],
      [
       "c",
       "A mudança mostra que cederam a queixas"
      ]
     ],
     "certo": "a",
     "exp": "Mentir é dizer algo sabendo que é falso. Pergunte que evidência havia antes e qual surgiu depois."
    },
    {
     "id": "m2",
     "texto": "Ler em voz alta ajuda a lembrar? Um estudo com 20 alunos mediu logo após a leitura e achou vantagem. Outro, com 100, mediu no dia seguinte e não achou. O que dá para dizer?",
     "dica": "Compare o tamanho dos grupos e a hora da medida.",
     "depois": true,
     "opcoes": [
      [
       "a",
       "Os dois podem estar certos, cada um na sua hora"
      ],
      [
       "b",
       "O maior prova que o primeiro inventou os dados"
      ],
      [
       "c",
       "O menor vale mais, porque foi ele que achou efeito"
      ]
     ],
     "certo": "a",
     "exp": "A hora da medida mudou, e o tamanho também. O efeito pode passar em um dia, ou o primeiro pode ter sido acaso. Para separar, eu igualaria a hora e o número de alunos."
    }
   ],
   "depois": "O tamanho da mudança deve combinar com o peso da evidência nova.",
   "camposDepois": [
    {
     "id": "justifique",
     "rotulo": "Volte aos dois estudos da leitura. Dê duas razões para a diferença e diga o que você igualaria. Que parte da discussão é de valor, e não de fato?",
     "exemplo": "Pode ser a hora da medida ou o acaso, pois 20 alunos são poucos. Eu mediria os dois grupos na mesma hora e com o mesmo número de alunos. É de valor decidir o que importa mais na escola: lembrar logo ou lembrar no dia seguinte."
    }
   ],
   "pistas": [
    "Primeiro pergunte: há evidência aqui, ou só opinião?",
    "Se há, ela é grande, independente e bem comparada?"
   ]
  },
  {
   "id": "u08-fontes",
   "camada": "principal",
   "tipo": "fontes",
   "icone": "🌍",
   "titulo": "Compare: três ideias que mudaram",
   "objetivo": "Achar o que três mudanças têm em comum e o que têm de diferente.",
   "objetivos": [
    "o1",
    "o2"
   ],
   "duracao": 15,
   "instrucao": "Leia a tabela em \"Para consultar\". Escreva a sua comparação antes de abrir os materiais.",
   "recurso": "A tabela da etapa. Funciona sem internet.",
   "ferramenta": "Os campos abaixo.",
   "evidencia": "Sua comparação e a sua regra.",
   "posicaoMateriais": 2,
   "campos": [
    {
     "id": "comum",
     "rotulo": "O que as três mudanças têm em comum? O que uma delas tem de diferente?"
    },
    {
     "id": "regra",
     "rotulo": "Escreva a sua regra: quando vale a pena mudar de ideia?",
     "exemplo": "Vale mudar quando aparece uma evidência que eu não conseguiria explicar com a ideia antiga e que outras pessoas também conferiram."
    }
   ],
   "consulta": [
    {
     "id": "tres",
     "titulo": "Três mudanças",
     "sempre": true,
     "tabela": {
      "cab": [
       "Caso",
       "Ideia anterior",
       "O que pesou",
       "O que ficou aberto"
      ],
      "linhas": [
       [
        "Úlcera",
        "Estresse e modo de vida",
        "Bactéria encontrada, cura com antibióticos",
        "Nem toda úlcera vem da bactéria"
       ],
       [
        "Continentes",
        "Ficam parados",
        "Medidas do fundo do mar",
        "Detalhes de como as placas se movem"
       ],
       [
        "Estudos de psicologia",
        "Publicado é confiável",
        "Repetição de 100 estudos",
        "Quais efeitos valem, e onde"
       ]
      ]
     }
    }
   ],
   "materiais": [
    {
     "funcao": "Notícia curta sobre o Nobel de 2005 e a bactéria da úlcera.",
     "minutos": "4",
     "extensao": "Conferência de 24/12/2026: página oficial, data e fatos principais.",
     "roteiro": {
      "antes": "Por que um pesquisador engoliria uma bactéria?",
      "durante": "Ache o que Marshall fez e o que isso mostrou.",
      "depois": "O teste com uma pessoa só bastaria? O que mais foi preciso?"
     },
     "tipo": "Texto",
     "titulo": "Australianos ganham Nobel de Medicina",
     "autoria": "Agência FAPESP",
     "ano": "2005",
     "link": "https://agencia.fapesp.br/australianos-ganham-nobel-de-medicina/4432",
     "acesso": "Acesso livre",
     "verificacao": "V2",
     "opcional": true
    },
    {
     "funcao": "Capítulo da USP sobre Wegener e as placas. Mais longo e técnico.",
     "minutos": "25",
     "extensao": "Conferência de 24/12/2026: autoria, evidências de Wegener, motivo da rejeição e datas da aceitação.",
     "roteiro": {
      "antes": "Que tipo de prova convenceria você de que um continente se move?",
      "durante": "Leia a parte sobre Wegener. Anote uma evidência e uma objeção.",
      "depois": "Quanto tempo passou entre a ideia e a aceitação? O que apareceu nesse tempo?"
     },
     "tipo": "Livro",
     "titulo": "Histórico e evolução do conceito de placas tectônicas",
     "autoria": "Umberto G. Cordani (USP)",
     "ano": "",
     "link": "https://midia.atp.usp.br/impressos/lic/modulo02/evolucao_PLC0014/evolucao_top07.pdf",
     "acesso": "Acesso livre",
     "verificacao": "V2",
     "opcional": true,
     "trecho": "A parte sobre a deriva continental."
    },
    {
     "funcao": "Reportagem em português sobre estudos que ninguém consegue repetir e o que fazer.",
     "minutos": "6",
     "extensao": "Conferência de 27/12/2026: data, números, causas e propostas.",
     "roteiro": {
      "antes": "De 100 estudos repetidos, quantos você espera que deem certo?",
      "durante": "Procure as razões para uma repetição falhar.",
      "depois": "O que você diria a quem conclui que \"psicologia é mentira\"?"
     },
     "tipo": "Artigo",
     "titulo": "Para prevenir novas crises",
     "autoria": "Pesquisa FAPESP",
     "ano": "2018",
     "link": "https://revistapesquisa.fapesp.br/para-prevenir-novas-crises/",
     "acesso": "Acesso livre",
     "verificacao": "V2",
     "opcional": true
    }
   ],
   "pistas": [
    "Procure, em cada caso, a evidência que a ideia antiga não explicava.",
    "Compare o tempo que cada mudança levou."
   ]
  },
  {
   "id": "u08-laboratorio",
   "camada": "principal",
   "tipo": "laboratorio",
   "icone": "🔬",
   "titulo": "Investigue: o tamanho da sua certeza",
   "objetivo": "Medir se a sua confiança combina com os seus acertos.",
   "objetivos": [
    "o3"
   ],
   "duracao": 22,
   "instrucao": "Você vai responder a dez frases, dizer quanta certeza tem e depois conferir. Não procure as respostas: aqui o que importa é a comparação. Elas aparecem na parte 4.",
   "recurso": "As dez frases do segundo bloco. Funciona sem internet.",
   "ferramenta": "Os campos abaixo.",
   "evidencia": "Suas respostas, suas notas e a comparação.",
   "origem": "criar",
   "semIA": "Funciona sem internet e sem IA.",
   "adiavel": true,
   "blocos": [
    {
     "id": "a",
     "titulo": "1. Preveja",
     "texto": [
      "Para cada frase, você vai dizer verdadeiro ou falso e dar uma nota de certeza.",
      "50% quer dizer \"estou chutando\". 100% quer dizer \"não há dúvida\"."
     ],
     "campos": [
      {
       "id": "previsao",
       "rotulo": "Das dez frases, quantas você acha que vai acertar? Por quê?"
      }
     ]
    },
    {
     "id": "b",
     "titulo": "2. Responda",
     "texto": [
      "1. A Austrália, de leste a oeste, é mais larga que a Lua.",
      "2. A Muralha da China pode ser vista da Lua a olho nu.",
      "3. O Brasil faz fronteira com o Chile.",
      "4. Em Vênus, o planeta demora mais para girar em torno de si do que para dar a volta no Sol.",
      "5. O tomate é originário da Itália.",
      "6. Manaus fica mais perto de Caracas do que de Brasília, em linha reta.",
      "7. Um ano-luz é uma medida de tempo.",
      "8. O corpo de um adulto costuma ter mais de 300 ossos.",
      "9. O som anda mais depressa na água do que no ar.",
      "10. Santos Dumont voou com o 14-Bis em Paris, em 1906."
     ],
     "campos": [
      {
       "id": "respostas",
       "rotulo": "Escreva assim: 1 V 70%, 2 F 90% e assim por diante."
      }
     ]
    },
    {
     "id": "c",
     "titulo": "3. Antes de conferir",
     "texto": [
      "Escolha a resposta em que você tem mais certeza. Procure uma razão para estar errado."
     ],
     "itens": [
      {
       "id": "contrario",
       "texto": "Para que serve procurar uma razão contra a própria resposta?",
       "dica": "O que costumamos procurar sem que ninguém peça?",
       "opcoes": [
        [
         "a",
         "Para trocar a resposta em todos os casos"
        ],
        [
         "b",
         "Para notar o que a pressa deixou passar"
        ],
        [
         "c",
         "Para mostrar que ninguém sabe de verdade"
        ]
       ],
       "certo": "b",
       "exp": "Nossa cabeça junta razões a favor com facilidade. Procurar uma contra equilibra a conta. Às vezes, a resposta continua a mesma."
      }
     ],
     "campos": [
      {
       "id": "contra",
       "rotulo": "A resposta com mais certeza e a melhor razão contra ela. A nota mudou?"
      }
     ]
    },
    {
     "id": "d",
     "titulo": "4. Confira",
     "texto": [
      "Confira com as respostas abaixo. Some as suas notas e divida por dez: essa é a certeza média. Cada acerto vale 10%. Use as notas que você deu no começo.",
      "1. Verdadeiro (a Austrália tem cerca de 4.000 km; a Lua, cerca de 3.474 km de diâmetro).",
      "2. Falso (ela é estreita demais para ser vista dessa distância).",
      "3. Falso (o Brasil não faz fronteira com o Chile nem com o Equador).",
      "4. Verdadeiro (cerca de 243 dias para girar e 225 para dar a volta no Sol).",
      "5. Falso (veio das Américas).",
      "6. Verdadeiro (em linha reta, cerca de 1.700 km até Caracas e 1.900 km até Brasília).",
      "7. Falso (é a distância que a luz percorre em um ano).",
      "8. Falso (costuma ter 206).",
      "9. Verdadeiro (cerca de 1.500 metros por segundo na água e 340 no ar).",
      "10. Verdadeiro."
     ],
     "campos": [
      {
       "id": "resultado",
       "rotulo": "Minha certeza média e a porcentagem de acertos. Qual resposta mais me surpreendeu e o que corrigi? Se acertei todas, que dúvida ainda resta?"
      }
     ]
    }
   ],
   "modelo": "Um jeito possível de responder. Previsão: acerto 7. Somei as notas e dividi por dez: certeza média de 85%. Acertei 6, ou 60%. A minha confiança estava maior que o acerto. A que mais me surpreendeu foi a do ano-luz: eu tinha posto 95% e errei. Corrigi: é distância, não tempo. Se eu tivesse média de 60% e 9 acertos, a confiança estaria menor que o acerto. Dez frases são apenas um primeiro sinal; vou repetir outro dia, com outras.",
   "pistas": [
    "Se a frase parece óbvia, pergunte de onde você tirou isso.",
    "O objetivo não é acertar tudo. É saber quando você sabe."
   ]
  },
  {
   "id": "u08-sintese",
   "camada": "principal",
   "tipo": "registro",
   "icone": "✍",
   "titulo": "Defenda sua ideia: o Módulo 1 inteiro",
   "objetivo": "Reconstruir e avaliar um argumento real, dizendo o quanto a evidência pesa.",
   "objetivos": [
    "o1",
    "o2",
    "o3"
   ],
   "duracao": 25,
   "instrucao": "Esta é a síntese do módulo. Escolha um argumento real: uma notícia, uma propaganda ou uma opinião que circula. Use a tabela das oito perguntas como guia. Não exponha dados de pessoas.",
   "recurso": "Seus registros e a tabela \"Antes de afirmar ou repassar\", na etapa Aprenda.",
   "ferramenta": "Os campos abaixo.",
   "evidencia": "Sua análise, guardada do jeito que você escreveu.",
   "relembrar": [
    {
     "rotulo": "Meu palpite sobre a medicina que muda",
     "de": "u08-comeco:palpite"
    },
    {
     "rotulo": "Quantas eu previ acertar",
     "de": "u08-laboratorio:previsao"
    },
    {
     "rotulo": "Minha regra para mudar de ideia",
     "de": "u08-fontes:regra"
    }
   ],
   "campos": [
    {
     "id": "argumento",
     "rotulo": "Qual é o argumento? Escreva a conclusão, as premissas ditas e a escondida.",
     "exemplo": "Notícia: \"Escolas com uniforme têm menos brigas; toda escola deveria usar\". Conclusão: toda escola deveria usar. Premissa: onde há uniforme, há menos brigas. Escondida: o uniforme é a causa e serve para qualquer escola."
    },
    {
     "id": "evidencia",
     "rotulo": "Que evidência ele traz e de onde ela veio? O que ela não mostra? Dê outra explicação possível e a comparação que você faria.",
     "exemplo": "Vem de uma pesquisa citada na notícia, sem o nome. Mostra que as duas coisas andam juntas. Não mostra a causa: escolas com uniforme podem ter também mais funcionários. Eu compararia escolas parecidas, com e sem uniforme."
    },
    {
     "id": "julgamento",
     "rotulo": "Quanto você confia na conclusão, de 0 a 100%? O que faria você mudar? Separe o que os dados mostram daquilo que você acha importante.",
     "exemplo": "Uns 30%. Eu mudaria se escolas parecidas fossem sorteadas para usar ou não, e as brigas caíssem só nas que usam. Os dados falam de brigas. Se a liberdade de escolher a roupa vale mais, isso é questão de valor."
    },
    {
     "id": "caminho",
     "rotulo": "Volte ao seu palpite sobre a medicina. O que mudou no seu jeito de pensar desde a unidade 1? Se nada mudou, diga por quê."
    },
    {
     "id": "idiomas",
     "rotulo": "Quer treinar idiomas? Escreva \"I changed my mind because…\" (mudei de ideia porque…) e complete.",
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
        "incerteza",
        "uncertainty",
        "不确定性 (bùquèdìngxìng; na fala, búquèdìngxìng)"
       ],
       [
        "mudar de ideia",
        "to change one's mind",
        "改变主意 (gǎibiàn zhǔyi)"
       ],
       [
        "erro",
        "mistake",
        "错误 (cuòwù)"
       ]
      ]
     }
    }
   ],
   "pistas": [
    "Comece pela conclusão: do que querem me convencer?",
    "Pergunte \"comparado com quê?\" e \"o que mais explicaria?\".",
    "Diga a confiança com um número e uma razão."
   ]
  },
  {
   "id": "u08-avaliacao",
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
   "id": "u08-ap-pares",
   "camada": "aprofundamento",
   "tipo": "registro",
   "icone": "🔀",
   "titulo": "Um detalhe pede mudança?",
   "objetivo": "Ver qual detalhe dá força a uma evidência nova.",
   "objetivos": [
    "o1",
    "o2"
   ],
   "duracao": 10,
   "instrucao": "Em cada par, só um detalhe muda. Diga se a notícia dá uma razão forte para rever a conclusão.",
   "recurso": "Este texto. Funciona sem internet.",
   "ferramenta": "Seus toques e uma resposta curta.",
   "evidencia": "Suas escolhas e o seu exemplo.",
   "blocos": [
    {
     "id": "a",
     "titulo": "1. A balança",
     "texto": [
      "Você acredita que sua mala pesa 20 quilos."
     ],
     "textoDepois": [
      "O número é o mesmo. O que muda é o quanto dá para confiar nele."
     ],
     "itens": [
      {
       "id": "i1",
       "texto": "A balança do aeroporto marca 24. Ela foi conferida hoje.",
       "opcoes": [
        [
         "a",
         "Ainda não é razão forte"
        ],
        [
         "b",
         "Razão forte para rever"
        ]
       ],
       "certo": "b",
       "exp": "O instrumento é confiável e mede a coisa certa."
      },
      {
       "id": "i2",
       "texto": "A balança do aeroporto marca 24. Vazia, ela já marcava 4.",
       "opcoes": [
        [
         "a",
         "Ainda não é razão forte"
        ],
        [
         "b",
         "Razão forte para rever"
        ]
       ],
       "certo": "a",
       "exp": "Descontando os 4, sobram os 20 que você esperava."
      }
     ],
     "retornoDepois": true
    },
    {
     "id": "b",
     "titulo": "2. O estudo",
     "texto": [
      "Muitos estudos dizem que caminhar faz bem ao sono."
     ],
     "itens": [
      {
       "id": "i3",
       "texto": "Cinco grupos independentes repetiram o melhor estudo e não acharam efeito.",
       "opcoes": [
        [
         "a",
         "Ainda não é razão forte"
        ],
        [
         "b",
         "Razão forte para rever"
        ]
       ],
       "certo": "b",
       "exp": "Várias repetições independentes pesam muito."
      },
      {
       "id": "i4",
       "texto": "Cinco sites comentaram o mesmo estudo que não achou efeito.",
       "opcoes": [
        [
         "a",
         "Ainda não é razão forte"
        ],
        [
         "b",
         "Razão forte para rever"
        ]
       ],
       "certo": "a",
       "exp": "Continua sendo um estudo só, repetido cinco vezes."
      }
     ]
    },
    {
     "id": "c",
     "titulo": "3. Agora o seu",
     "texto": [
      "Pense numa opinião sua que mudou nos últimos anos."
     ],
     "campos": [
      {
       "id": "mudou",
       "rotulo": "O que fez você mudar: uma evidência, uma pessoa, uma experiência? Foi uma boa razão?"
      }
     ]
    }
   ]
  },
  {
   "id": "u08-ap-diario",
   "camada": "aprofundamento",
   "tipo": "registro",
   "icone": "📓",
   "titulo": "Diário de previsões",
   "objetivo": "Treinar a calibração durante uma semana.",
   "objetivos": [
    "o3"
   ],
   "duracao": 15,
   "instrucao": "Todo dia, anote uma previsão pequena e a sua certeza. Exemplo: \"o pacote chega até quinta, 70%\". No fim da semana, compare.",
   "recurso": "Papel ou o campo abaixo.",
   "ferramenta": "Campo abaixo.",
   "evidencia": "As previsões e os resultados.",
   "campos": [
    {
     "id": "diario",
     "rotulo": "Minhas previsões, a certeza de cada uma e o que aconteceu"
    }
   ]
  },
  {
   "id": "u08-ap-metodo",
   "camada": "aprofundamento",
   "tipo": "registro",
   "icone": "📘",
   "titulo": "Leitura difícil: tipos de erro na ciência",
   "objetivo": "Conhecer um jeito de separar os erros científicos.",
   "objetivos": [
    "o2"
   ],
   "duracao": 35,
   "instrucao": "Leia o resumo e a parte que apresenta os tipos de erro. Escolha um tipo e dê um exemplo de outra unidade.",
   "recurso": "pc-ensaio-erros (Ensaio, 2026; nível médio).",
   "ferramenta": "Biblioteca.",
   "evidencia": "Um tipo de erro com exemplo seu.",
   "campos": [
    {
     "id": "tipo",
     "rotulo": "O tipo de erro, com minhas palavras, e um exemplo"
    }
   ]
  },
  {
   "id": "u08-transferencia",
   "camada": "aprofundamento",
   "tipo": "registro",
   "icone": "↗",
   "titulo": "Use em outras situações",
   "objetivo": "Usar revisão e calibração em família, trabalho e política.",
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
    "Família: você defendeu algo com força e descobriu que estava errado. Escreva o que diria.",
    "Trabalho: a equipe só relata os projetos que deram certo. Que problema isso traz? O que propor?",
    "Política: duas pessoas discutem um imposto. Separe o que é fato, o que é método e o que é valor."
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
   "id": "u08-rec-peso",
   "camada": "recuperacao",
   "tipo": "registro",
   "icone": "↺",
   "titulo": "Reforço A: o peso da novidade",
   "objetivo": "Combinar a mudança com a evidência.",
   "objetivos": [
    "o1"
   ],
   "duracao": 5,
   "instrucao": "Você acha que um restaurante é bom. Escreva uma notícia que não muda nada, uma que pede atenção e uma que faria você mudar de ideia.",
   "recurso": "Papel ou este campo.",
   "ferramenta": "Campo abaixo.",
   "evidencia": "Sua resposta, guardada como original.",
   "campos": [
    {
     "id": "tres",
     "rotulo": "As três notícias, uma por linha"
    }
   ],
   "aparecequando": "erros:u08-classificar"
  },
  {
   "id": "u08-rec-desacordo",
   "camada": "recuperacao",
   "tipo": "registro",
   "icone": "↺",
   "titulo": "Reforço B: fato, método ou valor",
   "objetivo": "Separar tipos de desacordo.",
   "objetivos": [
    "o2"
   ],
   "duracao": 5,
   "instrucao": "\"A escola deve ter aula no sábado?\" Escreva três perguntas dessa discussão: uma sobre o que acontece (fato), uma sobre como medir (método) e uma sobre o que é justo (valor).",
   "recurso": "Papel ou este campo.",
   "ferramenta": "Campo abaixo.",
   "evidencia": "Sua resposta, guardada como original.",
   "campos": [
    {
     "id": "duas",
     "rotulo": "As três perguntas"
    }
   ]
  },
  {
   "id": "u08-rec-explicar",
   "camada": "recuperacao",
   "tipo": "registro",
   "icone": "↺",
   "titulo": "Reforço C: fechar e explicar",
   "objetivo": "Testar se você sabe ou só reconhece.",
   "objetivos": [
    "o3"
   ],
   "duracao": 5,
   "instrucao": "Escolha uma palavra da tabela desta unidade. Feche o aplicativo e explique em voz alta para alguém ou para você. Volte e anote o que travou.",
   "recurso": "Papel ou este campo.",
   "ferramenta": "Campo abaixo.",
   "evidencia": "Sua resposta, guardada como original.",
   "campos": [
    {
     "id": "travou",
     "rotulo": "A palavra e o que travou"
    }
   ]
  },
  {
   "id": "u08-rec-replicar",
   "camada": "recuperacao",
   "tipo": "registro",
   "icone": "↺",
   "titulo": "Reforço D: por que deu diferente?",
   "objetivo": "Dar razões antes de acusar.",
   "objetivos": [
    "o2"
   ],
   "duracao": 5,
   "instrucao": "Você e um amigo fizeram o mesmo bolo e o dele murchou. Escreva três razões possíveis e como conferir uma delas.",
   "recurso": "Papel ou este campo.",
   "ferramenta": "Campo abaixo.",
   "evidencia": "Sua resposta, guardada como original.",
   "campos": [
    {
     "id": "razoes",
     "rotulo": "Minhas três razões"
    }
   ]
  }
 ],
 "termos": {
  "incerteza": "Incerteza é o tamanho da margem em que a resposta ainda pode mudar.",
  "revisão": "Revisar é mudar uma conclusão por razões que outras pessoas podem examinar.",
  "paradigma": "É o conjunto de ideias, exemplos e métodos que uma comunidade usa como base.",
  "replicação": "É fazer um estudo de novo, com dados novos.",
  "ciência aberta": "É mostrar dados, métodos e textos para que outros possam conferir.",
  "controvérsia": "É um desacordo sério, em que os dois lados apresentam razões.",
  "metacognição": "É notar como você pensa e aprende.",
  "calibrar": "É ajustar a confiança para que ela combine com os seus acertos."
 },
 "sondagem": {
  "um": {
   "texto": "Um aviso confirmado diz que uma estrada fechou por duas semanas. O que registrar no mapa?",
   "opcoes": [
    [
     "a",
     "O fechamento definitivo dessa estrada"
    ],
    [
     "b",
     "O trecho fechado e o prazo informado"
    ],
    [
     "c",
     "O fechamento de todas as rotas perto"
    ]
   ],
   "certo": "b",
   "exp": "Uma informação nova pede uma correção do tamanho dela. O resto do mapa continua valendo."
  },
  "dois": {
   "texto": "Para o mesmo lugar e dia, uma previsão deu 60% de chance de chuva e outra, 99%. Não choveu. Para qual delas isso era mais inesperado?",
   "opcoes": [
    [
     "a",
     "Para a que deu 60% de chance"
    ],
    [
     "b",
     "Para as duas, na mesma medida"
    ],
    [
     "c",
     "Para a que deu 99% de chance"
    ]
   ],
   "certo": "c",
   "exp": "As chances de não chover eram 1% e 40%. Mesmo assim, um dia não basta para dizer qual serviço prevê melhor."
  }
 }
}
/* PERCURSO-FIM */
);
