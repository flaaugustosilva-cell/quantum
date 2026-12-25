// Percurso interativo de M01.U02 — PILOTO v1 (24/12/2026). Texto em teste: espera o aceite do Flavio.
// Segue o modelo de M01.U01 v3.2 e o Currículo, as Metodologias e o Guia v1.4. Fontes e limites: docs/universidade/m01u02-u08-pareceres.md.
// O guia reservado do avaliador NÃO entra no app. Formato e regras: conteudo/percursos/LEIA-ME.md.
// O bloco entre PERCURSO-INICIO e PERCURSO-FIM precisa ser JSON.
(window.UP_PERCURSOS = window.UP_PERCURSOS || []).push(
/* PERCURSO-INICIO */
{
 "codigo": "M01.U02",
 "versao": 1,
 "rotulo": "v1",
 "estado": "piloto",
 "atualizado": "2026-12-24",
 "titulo": "Crença, verdade e conhecimento",
 "fonte": "Escrita pelo Claude em 24/12/2026 a partir do Currículo, das Metodologias e do Guia v1.4, no modelo de M01.U01 v3.2. Espera o aceite do Flavio.",
 "aviso": "Modo de teste • Seu progresso fica separado.",
 "pergunta": "O que falta para uma crença virar conhecimento?",
 "metaDominio": "D3",
 "objetivos": [
  {
   "id": "o1",
   "texto": "Diferenciar proposição, crença, verdade e justificação, e distinguir \"saber que\" de \"saber como\".",
   "meta": "D3",
   "criterio": "Num caso novo, diz o que a pessoa acredita, se é verdade e qual é a razão dela, sem misturar. Dá um exemplo de saber que e um de saber como.",
   "critico": "Tratar uma crença forte, ou de muita gente, como se fosse prova de verdade.",
   "aplicar": "Use um caso em que a pessoa tem certeza e está enganada."
  },
  {
   "id": "o2",
   "texto": "Avaliar se a razão de alguém sustenta a crença e reconhecer quando o acerto foi por sorte.",
   "meta": "D3",
   "criterio": "Num caso novo, diz se a razão tem ligação com o que torna a frase verdadeira e explica com um detalhe do caso.",
   "critico": "Dizer que a pessoa sabia só porque acertou.",
   "aplicar": "Use um acerto com razão aparente, mas sem ligação. Não use a palavra sorte na pergunta."
  },
  {
   "id": "o3",
   "texto": "Escolher entre afirmar, negar e suspender o juízo, dizendo a razão e o que faria mudar de ideia.",
   "meta": "D3",
   "criterio": "Diante de uma afirmação nova, escolhe uma das três atitudes, dá a razão e diz que informação mudaria a escolha.",
   "critico": "Afirmar ou negar sem nenhuma razão, ou suspender o juízo para não examinar nada.",
   "aplicar": "Dê uma afirmação com poucas informações. Pergunte o que a pessoa diria e o que procuraria."
  }
 ],
 "comoEstudar": "Dê um palpite antes de ler a explicação. Teste cada ideia com um caso. Se mudar de ideia, escreva a correção: a primeira resposta continua guardada. Você pode dividir a unidade em duas sessões.",
 "revisoesTarefas": [
  {
   "dias": 1,
   "tarefa": "Sem olhar a aula: conte um caso em que alguém acredita, tem uma boa razão e mesmo assim se engana."
  },
  {
   "dias": 7,
   "tarefa": "Noel ouve a campainha tocar na televisão e diz: \"Tem gente na porta.\" Naquele momento, há mesmo alguém na porta, que ainda não tocou.\n1. Noel acreditava? Era verdade? Ele tinha uma razão?\n2. Ele sabia? Mude um detalhe do caso para mostrar por quê."
  },
  {
   "dias": 30,
   "tarefa": "Um colega diz: \"O elevador do prédio vai quebrar nesta semana.\" Ele não explica.\n1. Você afirma, nega ou suspende o juízo? Por quê?\n2. Que resposta dele daria uma boa razão? Que resposta não ajudaria?",
   "depois": "O elevador quebrou na quinta. O colega conta: \"Eu disse porque sonhei com isso.\"\n1. Ele sabia? Explique.\n2. O que mudaria se ele tivesse lido o aviso de um técnico?"
  },
  {
   "dias": 90,
   "tarefa": "Prepare uma conversa de cinco minutos para ensinar a alguém a diferença entre acertar e saber. Que caso você usaria? Que erro a pessoa pode cometer? Como você vai perceber que ela entendeu?"
  }
 ],
 "passos": [
  {
   "id": "u02-comeco",
   "camada": "principal",
   "tipo": "registro",
   "icone": "🔑",
   "titulo": "Observe: quem sabia?",
   "objetivo": "Perceber que acertar e saber podem ser coisas diferentes.",
   "objetivos": [
    "o1",
    "o2"
   ],
   "duracao": 5,
   "instrucao": "Leia o caso e toque no que achar melhor. Aqui ninguém dá nota. Seu palpite fica guardado para você conferir depois.",
   "recurso": "Este texto. Funciona sem internet.",
   "ferramenta": "Seus toques na tela.",
   "evidencia": "Seu palpite, guardado com a data.",
   "blocos": [
    {
     "id": "a",
     "titulo": "A chave na gaveta",
     "texto": [
      "A chave sumiu. Rui e Lia dizem a mesma frase: \"Está na gaveta.\"",
      "Rui escolheu um lugar ao acaso. Lia guardou a chave ali ontem à noite.",
      "Alguém abre a gaveta. A chave está lá.",
      "Ainda sem explicação: quem sabia onde estava a chave?"
     ],
     "itens": [
      {
       "id": "palpite",
       "texto": "O que você acha?",
       "opcoes": [
        [
         "a",
         "Os dois sabiam"
        ],
        [
         "b",
         "Só a Lia sabia"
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
       "texto": "O que os dois têm em comum?",
       "dica": "Compare a frase que cada um disse com o que havia na gaveta.",
       "opcoes": [
        [
         "a",
         "Os dois disseram algo verdadeiro"
        ],
        [
         "b",
         "Os dois tinham o mesmo motivo"
        ],
        [
         "c",
         "Os dois viram a chave ontem"
        ]
       ],
       "certo": "a",
       "exp": "A frase era a mesma, e a chave estava lá. O motivo de cada um era diferente."
      }
     ]
    },
    {
     "id": "c",
     "titulo": "E se a gaveta estivesse vazia?",
     "texto": [
      "Mude um detalhe. De madrugada, alguém tirou a chave da gaveta. Lia não ficou sabendo."
     ],
     "itens": [
      {
       "id": "i3",
       "texto": "De manhã, Lia diz: \"Está na gaveta.\" O que mudou?",
       "dica": "O que Lia fez ontem continua igual. Compare a frase dela com a gaveta de agora.",
       "opcoes": [
        [
         "a",
         "A frase ainda é verdadeira, porque ela acredita"
        ],
        [
         "b",
         "A frase agora é falsa, mas o motivo é o mesmo"
        ],
        [
         "c",
         "O motivo dela sumiu junto com a chave da gaveta"
        ]
       ],
       "certo": "b",
       "exp": "Lia ainda tem um bom motivo. Mesmo assim, a frase não combina mais com a realidade."
      }
     ]
    }
   ]
  },
  {
   "id": "u02-aula",
   "camada": "principal",
   "tipo": "registro",
   "icone": "📖",
   "titulo": "Aprenda: acreditar, acertar e saber",
   "objetivo": "Entender proposição, crença, verdade e justificação, e ver onde a sorte atrapalha.",
   "objetivos": [
    "o1",
    "o2",
    "o3"
   ],
   "duracao": 20,
   "instrucao": "São seis partes curtas. Primeiro só toques, depois você explica com suas palavras. Se quiser, pare no meio e volte depois.",
   "recurso": "Texto do aplicativo. Funciona sem internet.",
   "ferramenta": "Seus toques e duas respostas curtas.",
   "evidencia": "Respostas guardadas do jeito que você escreveu.",
   "blocos": [
    {
     "id": "a",
     "titulo": "1. Frases que afirmam",
     "texto": [
      "\"A farmácia está aberta.\" Essa frase pode ser verdadeira ou falsa. O que ela afirma é uma **proposição**.",
      "\"Feche a porta\" é um pedido. \"Que horas são?\" é uma pergunta. Nenhuma das duas é verdadeira ou falsa.",
      "Você pode não saber a resposta. Mesmo assim, a frase continua afirmando algo."
     ],
     "itens": [
      {
       "id": "i1",
       "texto": "Qual destas frases afirma algo que pode ser verdadeiro ou falso?",
       "dica": "Teste cada uma: faz sentido responder \"isso é falso\"?",
       "opcoes": [
        [
         "a",
         "Há vida em outro planeta"
        ],
        [
         "b",
         "Tomara que haja vida lá"
        ],
        [
         "c",
         "Procurem vida em Marte"
        ]
       ],
       "certo": "a",
       "exp": "Ninguém sabe ainda se há, mas a frase afirma algo. As outras são um desejo e um pedido."
      }
     ],
     "contraste": {
      "ideia": "proposição",
      "sim": "\"O número de estrelas é par.\"",
      "nao": "\"Quantas estrelas existem?\"",
      "porque": "A primeira afirma algo, mesmo que ninguém consiga conferir. A segunda pergunta."
     }
    },
    {
     "id": "b",
     "titulo": "2. Acreditar não torna verdade",
     "texto": [
      "Uma **crença** é algo que a pessoa aceita como verdadeiro. A **verdade** depende de como as coisas são.",
      "Nina acredita que a loja abre às oito. A placa e o dono dizem nove. A crença existe, mas é falsa.",
      "Uma verdade também pode existir sem ninguém acreditar nela."
     ],
     "itens": [
      {
       "id": "i2",
       "texto": "Todos no ônibus acham que hoje é feriado. Não é. O que se pode dizer?",
       "dica": "Separe duas perguntas: o que eles aceitam? E o que o calendário mostra?",
       "opcoes": [
        [
         "a",
         "A frase é verdadeira para esse grupo"
        ],
        [
         "b",
         "A crença deles não existe, pois é falsa"
        ],
        [
         "c",
         "A crença é de todos, e a frase é falsa"
        ]
       ],
       "certo": "c",
       "exp": "O número de pessoas não muda o calendário. Eles acreditam mesmo, e estão enganados."
      }
     ],
     "contraste": {
      "ideia": "crença falsa",
      "sim": "\"Ele acha que o copo está cheio. Está vazio.\"",
      "nao": "\"Ele mente que o copo está cheio.\"",
      "porque": "Quem mente não acredita no que diz. Quem tem uma crença falsa se engana."
     }
    },
    {
     "id": "c",
     "titulo": "3. As razões contam",
     "texto": [
      "Voltemos à chave. Rui e Lia acertaram, mas só Lia tinha uma boa razão.",
      "Uma razão que apoia a crença é a **justificação**. Ela pode vir do que você viu, mediu, lembrou ou ouviu de alguém confiável.",
      "Uma ideia antiga diz: conhecer é ter uma crença, que é verdadeira, e com justificação."
     ],
     "itens": [
      {
       "id": "i3",
       "texto": "Téo diz que o rio subiu. Qual razão apoia melhor essa frase?",
       "dica": "Qual delas mudaria se o rio não tivesse subido?",
       "opcoes": [
        [
         "a",
         "O rio costuma subir nesta época do ano"
        ],
        [
         "b",
         "Um vizinho viu chuva rio acima ontem"
        ],
        [
         "c",
         "A régua da ponte marca mais que ontem"
        ]
       ],
       "certo": "c",
       "exp": "A medida depende do rio de hoje. O costume e a chuva de ontem ajudam a suspeitar, mas não mostram que ele subiu."
      }
     ],
     "contraste": {
      "ideia": "justificação",
      "sim": "\"Sei o preço: acabei de ler na etiqueta.\"",
      "nao": "\"Sei o preço: tenho muita certeza.\"",
      "porque": "Sentir certeza não é uma razão sobre o preço. A etiqueta é."
     }
    },
    {
     "id": "d",
     "titulo": "4. Quando a sorte entra",
     "texto": [
      "Dora vê o carro do irmão na garagem. Ela conclui: \"Meu irmão está em casa.\"",
      "O irmão está mesmo em casa. Só que ele emprestou o carro, voltou a pé, e o amigo acabou de devolver o carro.",
      "Dora acreditou, acertou e tinha uma razão. Mas o carro não estava ali por causa do irmão."
     ],
     "textoDepois": [
      "Casos assim são chamados de **casos de Gettier**. Edmund Gettier publicou dois deles em 1963.",
      "Eles mostram que crença, verdade e justificação podem não bastar. O que falta ainda é discutido."
     ],
     "itens": [
      {
       "id": "i4",
       "texto": "Por que muita gente diria que Dora não sabia?",
       "dica": "Pergunte: a razão dela tem ligação com o irmão estar em casa?",
       "opcoes": [
        [
         "a",
         "A crença dela era falsa desde o começo"
        ],
        [
         "b",
         "A Dora acertou, mas por coincidência"
        ],
        [
         "c",
         "A Dora não tinha nenhuma razão para crer"
        ]
       ],
       "certo": "b",
       "exp": "Dora acreditava que o irmão estava em casa, e era verdade. O carro parecia uma boa pista. Desta vez, porém, ele não tinha ligação com o irmão estar ali."
      }
     ],
     "retornoDepois": true,
     "contraste": {
      "ideia": "acerto por sorte",
      "sim": "\"O carro estava lá porque um amigo o devolveu.\"",
      "nao": "\"O carro estava lá porque o irmão chegou nele.\"",
      "porque": "No segundo caso, a pista e a verdade estão ligadas."
     }
    },
    {
     "id": "e",
     "titulo": "5. Saber que e saber como",
     "texto": [
      "Você pode saber **que** a bicicleta tem duas rodas. Também pode saber **como** andar nela.",
      "O primeiro é **conhecimento proposicional**: dá para dizer em uma frase. O segundo é **conhecimento prático**: aparece quando você faz.",
      "Um pode existir sem o outro."
     ],
     "itens": [
      {
       "id": "i5",
       "texto": "Vó Zefa faz um pão ótimo, mas não consegue explicar o ponto da massa. O que ela mostra?",
       "dica": "Ela não diz em frases. Onde o saber dela aparece?",
       "opcoes": [
        [
         "a",
         "Que sabe fazer, mesmo sem saber explicar"
        ],
        [
         "b",
         "Que tem sorte toda vez que faz a receita"
        ],
        [
         "c",
         "Que não sabe fazer, pois não sabe explicar"
        ]
       ],
       "certo": "a",
       "exp": "Acertar sempre não parece sorte. O saber dela aparece no fazer."
      }
     ],
     "campos": [
      {
       "id": "pratico",
       "rotulo": "Escreva algo que você sabe fazer e uma frase que você sabe sobre isso.",
       "exemplo": "Sei amarrar o sapato (saber como). Sei que o laço solta se eu puxar a ponta (saber que)."
      }
     ]
    },
    {
     "id": "f",
     "titulo": "6. Quanta certeza é preciso?",
     "texto": [
      "\"E se tudo for um sonho?\" Perguntas assim fazem parte do **ceticismo**. Ele pergunta se temos razões suficientes para dizer que sabemos.",
      "Duvidar de tudo ao mesmo tempo é difícil. Mas uma dúvida com motivo ajuda a conferir.",
      "Quando faltam razões para os dois lados, dá para **suspender o juízo**: dizer \"ainda não sei\"."
     ],
     "itens": [
      {
       "id": "i6",
       "texto": "Um áudio sem autor diz que a ponte caiu. O que é melhor fazer primeiro?",
       "dica": "Você tem alguma razão para confiar no áudio? E para dizer que é mentira?",
       "opcoes": [
        [
         "a",
         "Repassar logo, para avisar a todos"
        ],
        [
         "b",
         "Responder que é mentira de alguém"
        ],
        [
         "c",
         "Procurar quem viu antes de repassar"
        ]
       ],
       "certo": "c",
       "exp": "Ainda não há razão boa para nenhum dos lados. Procurar uma fonte vem antes de afirmar ou negar."
      }
     ],
     "campos": [
      {
       "id": "duvida-boa",
       "rotulo": "Escreva uma dúvida que ajuda a conferir algo e diga como você conferiria.",
       "exemplo": "Será que esta conta já foi paga? Eu procuraria o comprovante no aplicativo do banco."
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
        "Proposição",
        "O que uma frase afirma; pode ser verdadeira ou falsa",
        "\"A farmácia está aberta\""
       ],
       [
        "Crença",
        "Algo que a pessoa aceita como verdadeiro",
        "Nina acha que a loja abre às oito"
       ],
       [
        "Verdade",
        "Quando o que se afirma combina com o que é",
        "A loja abre mesmo às nove"
       ],
       [
        "Justificação",
        "Razões que apoiam uma crença",
        "A placa mostra o horário"
       ],
       [
        "Caso de Gettier",
        "Crença verdadeira e justificada que acerta por sorte",
        "O carro devolvido na garagem"
       ],
       [
        "Conhecimento prático",
        "Saber fazer",
        "Andar de bicicleta"
       ],
       [
        "Ceticismo",
        "Perguntar se as razões bastam para dizer que sabemos",
        "\"Como você sabe?\""
       ],
       [
        "Suspender o juízo",
        "Não afirmar nem negar enquanto faltam razões",
        "\"Ainda não sei\""
       ]
      ]
     }
    },
    {
     "id": "fundo-gettier",
     "titulo": "Mais a fundo: o artigo de Gettier",
     "texto": [
      "O artigo tem cerca de três páginas. Num dos casos, Smith tem boas razões para crer que Jones vai conseguir o emprego e que Jones tem dez moedas no bolso.",
      "Smith conclui: \"Quem vai conseguir o emprego tem dez moedas no bolso.\" No fim, o próprio Smith consegue o emprego. E, sem saber, também tinha dez moedas.",
      "A frase era verdadeira e Smith tinha razões. Mesmo assim, ele acertou por outro caminho.",
      "**Respostas que já foram propostas:** exigir que a razão não passe por nada falso; exigir que a crença venha de um processo confiável; exigir que a crença mudasse se a verdade mudasse. Cada uma resolve alguns casos e recebe objeções em outros."
     ]
    },
    {
     "id": "fundo-verdade",
     "titulo": "Mais a fundo: o que é verdade?",
     "texto": [
      "**Correspondência:** uma frase é verdadeira se combina com os fatos. É a ideia usada nesta aula.",
      "**Coerência:** uma frase é verdadeira se se encaixa bem com o conjunto das outras que aceitamos.",
      "**Pragmatismo:** a verdade tem ligação com o que funciona e resiste à investigação.",
      "\"Verdade para mim\" costuma querer dizer \"é no que eu acredito\". Trocar uma expressão pela outra evita confusão."
     ]
    },
    {
     "id": "mundo",
     "titulo": "Mais a fundo: outras tradições",
     "texto": [
      "Povos diferentes fizeram a mesma pergunta e chegaram a listas diferentes. Compare as listas antes de escolher uma.",
      "As linhas sobre a Índia vieram da Stanford Encyclopedia of Philosophy (consulta parcial, 24/12/2026)."
     ],
     "tabela": {
      "cab": [
       "Tradição",
       "De onde vem o conhecimento?"
      ],
      "linhas": [
       [
        "Platão (Grécia)",
        "Separou a opinião verdadeira do conhecimento e perguntou o que falta à primeira"
       ],
       [
        "Nyāya (Índia)",
        "Aceita quatro fontes: percepção, inferência, analogia e testemunho de alguém confiável"
       ],
       [
        "Budistas como Dignāga (Índia)",
        "Aceitam percepção e inferência; não tratam o testemunho como fonte à parte"
       ],
       [
        "Cārvāka (Índia)",
        "Aceita só a percepção, porque a inferência vai além do que foi visto"
       ],
       [
        "Descartes (França)",
        "Usou a dúvida como método para procurar algo que resistisse a ela"
       ]
      ]
     }
    }
   ],
   "pistas": [
    "Separe três perguntas: a pessoa acredita? A frase é verdadeira? Que razão ela tem?",
    "Para achar a sorte, pergunte o que tornou a frase verdadeira. A razão da pessoa tem ligação com isso?",
    "Saber fazer aparece na ação. Saber que aparece numa frase."
   ]
  },
  {
   "id": "u02-classificar",
   "camada": "principal",
   "tipo": "classificar",
   "icone": "✎",
   "titulo": "Diferencie: o que falta?",
   "objetivo": "Achar a condição que falta em cada caso.",
   "objetivos": [
    "o1",
    "o2"
   ],
   "duracao": 9,
   "instrucao": "Em cada caso, a pessoa diz que sabe. Siga esta ordem. A frase é falsa? Toque em \"Verdade\". É verdadeira, mas veio de um chute, gosto ou pressentimento? \"Boa razão\". Havia uma pista razoável, e o acerto veio por outro caminho? \"Ligação\".",
   "recurso": "Seis casos curtos e dois mais difíceis.",
   "ferramenta": "Seus toques e uma frase sua.",
   "evidencia": "A primeira escolha de cada caso e a sua justificativa.",
   "opcoes": [
    [
     "verdade",
     "Verdade"
    ],
    [
     "razao",
     "Boa razão"
    ],
    [
     "ligacao",
     "Ligação"
    ]
   ],
   "itens": [
    {
     "id": "g1",
     "texto": "1. Caio leu no site oficial que o jogo é às 16h. O horário mudou, e o site ainda não avisou.",
     "certo": "verdade",
     "exp": "Caio tinha uma boa razão. Mesmo assim, a frase dele ficou falsa."
    },
    {
     "id": "g2",
     "texto": "2. Bel tem um pressentimento de que a prova foi adiada. A prova foi mesmo adiada.",
     "certo": "razao",
     "exp": "A frase é verdadeira. Um pressentimento não mostra nada sobre a prova."
    },
    {
     "id": "g3",
     "texto": "3. Ivo vê fumaça e diz: \"Há fogo no quintal.\" A fumaça é de uma máquina de festa. Atrás dela, sem ele ver, há mesmo uma fogueira.",
     "certo": "ligacao",
     "exp": "Fumaça é uma pista razoável de fogo. Mas esta não vinha da fogueira."
    },
    {
     "id": "g4",
     "texto": "4. Ana escolhe a alternativa C porque gosta da letra. A certa era a C.",
     "certo": "razao",
     "exp": "Gostar da letra não é razão sobre a pergunta."
    },
    {
     "id": "g5",
     "texto": "5. O termômetro parou em 38 graus na semana passada. Hoje, Léo o usa, lê 38 e está com 38.",
     "certo": "ligacao",
     "exp": "O número bate, mas não mediu a febre de hoje. Se Léo estivesse sem febre, leria 38 do mesmo jeito."
    },
    {
     "id": "g6",
     "texto": "6. Todos os mapas antigos de uma vila mostram uma ponte. Rosa lê os mapas e diz que a ponte está lá. Ela caiu ontem.",
     "certo": "verdade",
     "exp": "Vários mapas eram uma boa razão até ontem. A ponte não está mais lá."
    },
    {
     "id": "m1",
     "texto": "A sala tem doze cadeiras, e os três acreditam que são doze. Quem tem uma razão ligada à verdade?",
     "dica": "O que tornou a frase verdadeira? A razão da pessoa tem ligação com isso?",
     "depois": true,
     "opcoes": [
      [
       "a",
       "Eva contou cada cadeira uma única vez"
      ],
      [
       "b",
       "Gil chutou um número e acertou por acaso"
      ],
      [
       "c",
       "Davi leu doze num aviso de outra sala"
      ]
     ],
     "certo": "a",
     "exp": "Contar tem ligação direta com o número. Se fossem onze, Eva teria dito onze."
    },
    {
     "id": "m2",
     "texto": "\"Eu sabia que ia chover!\", diz Pedro, que fala isso todos os dias. Hoje choveu. O que pesa contra ele?",
     "dica": "Pense nos outros dias em que ele disse a mesma frase.",
     "depois": true,
     "opcoes": [
      [
       "a",
       "Ele diria o mesmo se não fosse chover"
      ],
      [
       "b",
       "Ele não acreditava na própria frase"
      ],
      [
       "c",
       "Ele errou a previsão do dia de hoje"
      ]
     ],
     "certo": "a",
     "exp": "Hoje ele acertou. Mas a frase dele não muda com o tempo, então não serve de pista."
    }
   ],
   "depois": "Diante de um \"eu sei\", faça três perguntas: é verdade? Qual é a razão? Essa razão tem ligação com o que torna a frase verdadeira? Mudar um detalhe ajuda a ver a ligação, mas não decide todos os casos. Lia tinha uma boa razão, mesmo podendo se enganar se alguém tirasse a chave.",
   "camposDepois": [
    {
     "id": "justifique",
     "rotulo": "Escolha um dos casos. Mude um detalhe para que a pessoa passe a saber e explique por que agora ela sabe.",
     "exemplo": "No caso 5, Léo usa um termômetro que funciona e lê 38. Agora o número vem da febre dele. Se ele não tivesse febre, leria outro número."
    }
   ],
   "pistas": [
    "Comece pela verdade: o que a pessoa disse combina com o que aconteceu?",
    "Se é verdade, olhe a razão. Ela fala do assunto ou de outra coisa?"
   ]
  },
  {
   "id": "u02-fontes",
   "camada": "principal",
   "tipo": "fontes",
   "icone": "📚",
   "titulo": "Compare: três jeitos de responder",
   "objetivo": "Comparar a sua resposta com a de quem estudou o assunto.",
   "objetivos": [
    "o2",
    "o3"
   ],
   "duracao": 15,
   "instrucao": "Primeiro escreva a sua resposta. Depois leia um texto, se tiver internet, ou a parte \"Mais a fundo\" da aula. No fim, compare.",
   "recurso": "Texto curto da Biblioteca ou a aula, sem internet.",
   "ferramenta": "Os campos abaixo.",
   "evidencia": "Sua definição antes e depois da leitura.",
   "posicaoMateriais": 1,
   "campos": [
    {
     "id": "minha-definicao",
     "rotulo": "Sem consultar: complete com suas palavras.",
     "inicio": "Uma pessoa sabe alguma coisa quando"
    },
    {
     "id": "comparei",
     "rotulo": "Depois de ler: o que você mudaria na sua definição? Se não mudaria nada, que caso difícil ela resolve?",
     "exemplo": "Eu tinha escrito \"quando acerta e tem certeza\". Agora trocaria certeza por uma razão ligada ao que é verdade, por causa do carro na garagem."
    }
   ],
   "materiais": [
    {
     "funcao": "Texto principal: três condições para saber e por que elas podem não bastar. Português de Portugal.",
     "minutos": "25",
     "extensao": "Conferência de 24/12/2026: página oficial, as sete seções e os exemplos (relógio parado e Smith e Jones).",
     "roteiro": {
      "antes": "Com a sua definição, quem olha um relógio parado na hora certa sabe que horas são?",
      "durante": "Marque o exemplo que mais incomoda a sua definição.",
      "depois": "Explique esse exemplo sem olhar. Qual condição falta?"
     },
     "ref": "pc-sober-conhecimento",
     "opcional": true,
     "trecho": "Da parte \"Dois requisitos para o conhecimento\" até o fim.",
     "alternativaManual": "Sem internet: leia \"Mais a fundo: o artigo de Gettier\", na etapa Aprenda."
    },
    {
     "funcao": "O artigo original de Gettier, com cerca de 3 páginas, traduzido no Brasil. Mais difícil.",
     "minutos": "15",
     "extensao": "Ficha do catálogo (V1), sem nova leitura em 24/12/2026.",
     "roteiro": {
      "antes": "O que você espera: uma definição nova ou um problema na antiga?",
      "durante": "No caso das moedas, anote quem consegue o emprego e quem tem as moedas.",
      "depois": "Em que ponto a razão de Smith se separa da verdade?"
     },
     "ref": "m-gettier-pt",
     "opcional": true
    },
    {
     "funcao": "Vídeo curto de entrada sobre Platão e a definição antiga.",
     "minutos": "5",
     "extensao": "Ficha do catálogo (V1); o vídeo não foi assistido nesta conferência.",
     "roteiro": {
      "antes": "Para você, qual é a diferença entre opinião certa e conhecimento?",
      "durante": "Pause quando aparecer a terceira condição.",
      "depois": "Diga as três condições sem olhar."
     },
     "ref": "pc-v-platao",
     "opcional": true
    }
   ],
   "pistas": [
    "Teste a sua definição com Rui, que acertou por acaso.",
    "Depois teste com Dora, que tinha uma razão."
   ]
  },
  {
   "id": "u02-laboratorio",
   "camada": "principal",
   "tipo": "laboratorio",
   "icone": "🔬",
   "titulo": "Investigue: o que você diz que sabe",
   "objetivo": "Examinar três crenças suas e conferir uma delas.",
   "objetivos": [
    "o2",
    "o3"
   ],
   "duracao": 20,
   "instrucao": "Você vai escolher três coisas que diz saber, dar uma nota de confiança e conferir uma. Escolha assuntos simples, sem dados pessoais.",
   "recurso": "Papel ou o celular. Dá para fazer em qualquer lugar.",
   "ferramenta": "Uma forma de conferir: medir, olhar, perguntar ou procurar uma fonte.",
   "evidencia": "Suas três frases, a conferência e a conclusão.",
   "origem": "criar",
   "semIA": "Funciona sem internet e sem IA.",
   "adiavel": true,
   "blocos": [
    {
     "id": "a",
     "titulo": "1. Três frases",
     "texto": [
      "Escreva três proposições simples. Por exemplo: \"O mercado fecha às 20h\" ou \"Minha mesa tem mais de um metro\".",
      "Ao lado, dê uma nota de confiança de 0 a 10."
     ],
     "campos": [
      {
       "id": "frases",
       "rotulo": "Três frases, cada uma com a nota de confiança."
      }
     ]
    },
    {
     "id": "b",
     "titulo": "2. De onde veio?",
     "texto": [
      "Para cada frase, diga de onde veio a crença. Você viu, mediu, lembrou, ouviu ou deduziu?"
     ],
     "campos": [
      {
       "id": "razoes",
       "rotulo": "A razão de cada frase. Qual é a mais fraca?"
      }
     ]
    },
    {
     "id": "c",
     "titulo": "3. Escolha o teste",
     "texto": [
      "Escolha uma frase para conferir. Antes de conferir, diga que resultado mostraria que você se enganou."
     ],
     "itens": [
      {
       "id": "teste",
       "texto": "A frase é \"o mercado fecha às 20h\". Qual conferência ajuda mais?",
       "dica": "Qual delas daria outro resultado se o horário tivesse mudado?",
       "opcoes": [
        [
         "a",
         "Lembrar de quando foi lá à noite"
        ],
        [
         "b",
         "Ligar hoje e perguntar o horário"
        ],
        [
         "c",
         "Perguntar a quem ouviu isso de você"
        ]
       ],
       "certo": "b",
       "exp": "Ligar mostra o horário de agora. A lembrança pode estar velha, e quem ouviu de você só devolve a sua frase."
      }
     ],
     "campos": [
      {
       "id": "plano",
       "rotulo": "Qual frase você vai conferir e como? Que resultado mostraria que ela é falsa?"
      }
     ]
    },
    {
     "id": "d",
     "titulo": "4. Confira e registre",
     "texto": [
      "Faça a conferência. Escreva o que encontrou, mesmo que confirme o que você já pensava."
     ],
     "campos": [
      {
       "id": "achei",
       "rotulo": "O que você encontrou? A nota de confiança mudou? Por quê?"
      }
     ]
    }
   ],
   "modelo": "Um jeito possível de responder. Frase: \"a mesa tem mais de um metro\", confiança 7, porque parece grande. É a razão mais fraca, pois vem só do olhar. Plano: medir com a trena; se der 100 cm ou menos, a frase é falsa. Resultado: 94 cm. A crença era falsa, embora eu tivesse alguma razão. A confiança nessa frase caiu para 0. Em \"tem mais de 90 cm\", agora é alta, porque medi. Limite: medi uma vez só.",
   "pistas": [
    "Escolha uma frase que possa dar errado. Se nada pode mostrar que ela é falsa, o teste não ajuda.",
    "Confiança é o que você sente. Justificação é o que você consegue mostrar."
   ]
  },
  {
   "id": "u02-sintese",
   "camada": "principal",
   "tipo": "registro",
   "icone": "✍",
   "titulo": "Defenda sua ideia",
   "objetivo": "Usar um caso para defender o que é saber, responder a uma objeção e reconhecer um limite.",
   "objetivos": [
    "o1",
    "o2",
    "o3"
   ],
   "duracao": 16,
   "instrucao": "Compare o que você pensava com o que descobriu. Escreva como se explicasse a um amigo.",
   "recurso": "Seus registros e sua memória.",
   "ferramenta": "Os campos abaixo.",
   "evidencia": "Seu texto, guardado do jeito que você escreveu.",
   "relembrar": [
    {
     "rotulo": "Quem sabia da chave, no meu palpite",
     "de": "u02-comeco:palpite"
    },
    {
     "rotulo": "Minha primeira definição",
     "de": "u02-fontes:minha-definicao"
    },
    {
     "rotulo": "O que encontrei ao conferir",
     "de": "u02-laboratorio:achei"
    }
   ],
   "campos": [
    {
     "id": "defesa",
     "rotulo": "Um amigo diz: \"se eu acertei, então eu sabia\". Responda com um caso seu, em que alguém acerta sem saber.",
     "exemplo": "Meu primo disse que o ônibus ia atrasar porque era dia 13. Atrasou, mas por causa de uma obra. Ele acertou, só que o dia 13 não tem ligação com a obra. Se não houvesse obra, ele diria o mesmo."
    },
    {
     "id": "tres-casos",
     "rotulo": "Use a mesma frase em três casos: a pessoa sabe, se engana e acerta por sorte. Uma linha para cada: em que ela se baseou e o que aconteceu?",
     "exemplo": "A frase é \"o gato está na sala\". Rita acabou de ver o gato ali: ela sabe. Rita ouviu um miado e achou que vinha da sala, mas ele está no quintal: ela se engana. Rita vê um pano no sofá, pensa que é o gato e diz: \"o gato está na sala\". Ele está mesmo na sala, escondido atrás do sofá: ela acerta por sorte."
    },
    {
     "id": "duvida",
     "rotulo": "Volte a uma das frases que você disse saber, ou escolha outra. Hoje você afirma, nega ou ainda não decide? Dê a razão e diga o que mudaria sua escolha."
    },
    {
     "id": "idiomas",
     "rotulo": "Quer treinar idiomas? Escreva \"I think so\" (acho que sim) e \"I know\" (eu sei) e diga a diferença.",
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
        "crença",
        "belief",
        "信念 (xìnniàn)"
       ],
       [
        "verdade",
        "truth",
        "真理 (zhēnlǐ)"
       ],
       [
        "conhecimento",
        "knowledge",
        "知识 (zhīshi)"
       ]
      ]
     }
    }
   ],
   "pistas": [
    "Diga qual foi a razão da pessoa. Depois diga o que tornou a frase verdadeira.",
    "Se as duas coisas não têm ligação, você achou a sorte."
   ]
  },
  {
   "id": "u02-avaliacao",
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
   "id": "u02-ap-razoes",
   "camada": "aprofundamento",
   "tipo": "registro",
   "icone": "🔀",
   "titulo": "A mesma frase, outra razão",
   "objetivo": "Ver como um detalhe separa saber de acertar.",
   "objetivos": [
    "o1",
    "o2"
   ],
   "duracao": 10,
   "instrucao": "São três partes curtas. Em cada par, só um detalhe muda. Descubra o que ele muda na resposta.",
   "recurso": "Este texto. Funciona sem internet.",
   "ferramenta": "Seus toques e uma resposta curta.",
   "evidencia": "Suas escolhas e o seu exemplo.",
   "blocos": [
    {
     "id": "a",
     "titulo": "1. O ovo cozido",
     "texto": [
      "Marta diz: \"O ovo está cozido.\" E está."
     ],
     "textoDepois": [
      "A frase e o acerto são iguais. O que muda é a ligação entre a razão e a verdade."
     ],
     "itens": [
      {
       "id": "i1",
       "texto": "Ela marcou dez minutos de fervura no relógio. E então?",
       "opcoes": [
        [
         "a",
         "Ela acertou por sorte"
        ],
        [
         "b",
         "Ela sabia"
        ]
       ],
       "certo": "b",
       "exp": "O tempo de fervura tem ligação com o ovo ficar cozido."
      },
      {
       "id": "i2",
       "texto": "Ela marcou dez minutos, mas o fogo tinha apagado. Alguém trocou o ovo por outro já cozido.",
       "opcoes": [
        [
         "a",
         "Ela acertou por sorte"
        ],
        [
         "b",
         "Ela sabia"
        ]
       ],
       "certo": "a",
       "exp": "A razão parecia boa, mas não foi ela que tornou a frase verdadeira."
      }
     ],
     "retornoDepois": true
    },
    {
     "id": "b",
     "titulo": "2. A fonte",
     "texto": [
      "Um amigo diz que o museu está fechado hoje. Está."
     ],
     "itens": [
      {
       "id": "i3",
       "texto": "Ele passou agora na porta e leu o aviso. Você acreditou nele. O que você tem?",
       "opcoes": [
        [
         "a",
         "Uma boa razão, vinda de outra pessoa"
        ],
        [
         "b",
         "Um chute, porque você não foi ao museu"
        ]
       ],
       "certo": "a",
       "exp": "Aprendemos muita coisa pelo testemunho. Ele vale mais quando a pessoa teve como saber."
      },
      {
       "id": "i4",
       "texto": "Ele inventou, para não sair de casa. Por acaso, o museu está fechado. E agora?",
       "opcoes": [
        [
         "a",
         "Você acertou, mas a fonte não sabia"
        ],
        [
         "b",
         "Você sabia, porque um amigo contou"
        ]
       ],
       "certo": "a",
       "exp": "A frase é verdadeira por coincidência. Quem contou não tinha como saber."
      }
     ]
    },
    {
     "id": "c",
     "titulo": "3. Agora o seu par",
     "texto": [
      "Invente uma frase verdadeira e duas pessoas que a dizem."
     ],
     "campos": [
      {
       "id": "par",
       "rotulo": "Uma sabe e a outra acerta por sorte. Escreva os dois casos mudando só um detalhe."
      }
     ]
    }
   ]
  },
  {
   "id": "u02-ap-tradicoes",
   "camada": "aprofundamento",
   "tipo": "registro",
   "icone": "🌏",
   "titulo": "Testemunho conta?",
   "objetivo": "Comparar tradições que discordam sobre o que os outros nos contam.",
   "objetivos": [
    "o3"
   ],
   "duracao": 15,
   "instrucao": "Leia a tabela \"outras tradições\", na etapa Aprenda. Escolha duas linhas que discordam sobre o testemunho.",
   "recurso": "Tabela da aula. Opcional, em inglês: Epistemology in Classical Indian Philosophy (Stanford).",
   "ferramenta": "Campo abaixo.",
   "evidencia": "Sua comparação, com um exemplo.",
   "campos": [
    {
     "id": "comparo",
     "rotulo": "O que cada uma diria sobre a data do seu nascimento, que você só sabe porque contaram? Com qual você concorda e por quê?"
    }
   ]
  },
  {
   "id": "u02-ap-idiomas",
   "camada": "aprofundamento",
   "tipo": "registro",
   "icone": "文",
   "titulo": "Saber em três línguas",
   "objetivo": "Notar que cada língua separa os tipos de saber de um jeito.",
   "objetivos": [
    "o1"
   ],
   "duracao": 10,
   "instrucao": "Em mandarim, 知道 (zhīdào) é saber um fato e 会 (huì) é saber fazer algo que se aprendeu. Escreva uma frase em português para cada um. Isso não conta para o domínio da unidade.",
   "recurso": "Este texto e a área Idiomas.",
   "ferramenta": "Campo abaixo.",
   "evidencia": "Frases guardadas como originais.",
   "campos": [
    {
     "id": "frases",
     "rotulo": "Minhas duas frases e qual palavra eu usaria em cada uma"
    }
   ]
  },
  {
   "id": "u02-transferencia",
   "camada": "aprofundamento",
   "tipo": "registro",
   "icone": "↗",
   "titulo": "Use em outras situações",
   "objetivo": "Usar as mesmas perguntas em saúde, trabalho e notícias.",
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
    "Saúde: alguém tomou um chá e a dor passou. A pessoa diz: \"eu sei que o chá cura\". O que ela sabe? O que ela acredita?",
    "Trabalho: um técnico troca uma peça por palpite e a máquina volta. Ele sabia qual era o defeito? Como descobrir?",
    "Notícia: dez páginas repetem a mesma frase, e todas copiaram a primeira. Quantas razões você tem?"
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
   "id": "u02-rec-tres",
   "camada": "recuperacao",
   "tipo": "registro",
   "icone": "↺",
   "titulo": "Reforço A: as três perguntas",
   "objetivo": "Separar crença, verdade e razão.",
   "objetivos": [
    "o1"
   ],
   "duracao": 5,
   "instrucao": "Pense em \"vai faltar água amanhã\". Escreva quem acredita nisso, como saber se é verdade e qual seria uma boa razão.",
   "recurso": "Papel ou este campo.",
   "ferramenta": "Campo abaixo.",
   "evidencia": "Sua resposta, guardada como original.",
   "campos": [
    {
     "id": "tres",
     "rotulo": "As três respostas, uma por linha"
    }
   ],
   "aparecequando": "erros:u02-classificar"
  },
  {
   "id": "u02-rec-sorte",
   "camada": "recuperacao",
   "tipo": "registro",
   "icone": "↺",
   "titulo": "Reforço B: achar a sorte",
   "objetivo": "Testar se a razão tem ligação com a verdade.",
   "objetivos": [
    "o2"
   ],
   "duracao": 5,
   "instrucao": "Um colega chutou a resposta. Um aluno copiou dele, e ela estava certa. A razão do aluno tem ligação com a resposta certa? O que isso mostra?",
   "recurso": "Papel ou este campo.",
   "ferramenta": "Campo abaixo.",
   "evidencia": "Sua resposta, guardada como original.",
   "campos": [
    {
     "id": "sorte",
     "rotulo": "Minha resposta"
    }
   ]
  },
  {
   "id": "u02-rec-certeza",
   "camada": "recuperacao",
   "tipo": "registro",
   "icone": "↺",
   "titulo": "Reforço C: certeza não é razão",
   "objetivo": "Separar o que sinto do que posso mostrar.",
   "objetivos": [
    "o2",
    "o3"
   ],
   "duracao": 5,
   "instrucao": "Complete duas frases sobre o mesmo assunto. \"Tenho certeza de que…\" e \"Posso mostrar que… porque…\". Qual das duas ajuda outra pessoa a conferir?",
   "recurso": "Papel ou este campo.",
   "ferramenta": "Campo abaixo.",
   "evidencia": "Sua resposta, guardada como original.",
   "campos": [
    {
     "id": "frases",
     "rotulo": "Minhas duas frases"
    }
   ]
  },
  {
   "id": "u02-rec-suspender",
   "camada": "recuperacao",
   "tipo": "registro",
   "icone": "↺",
   "titulo": "Reforço D: quando dizer \"ainda não sei\"",
   "objetivo": "Reconhecer quando faltam razões.",
   "objetivos": [
    "o3"
   ],
   "duracao": 5,
   "instrucao": "Escreva uma pergunta para a qual hoje você não tem razão boa para sim nem para não. Diga o que procuraria primeiro.",
   "recurso": "Papel ou este campo.",
   "ferramenta": "Campo abaixo.",
   "evidencia": "Sua resposta, guardada como original.",
   "campos": [
    {
     "id": "naosei",
     "rotulo": "Minha pergunta e o que eu procuraria"
    }
   ]
  }
 ],
 "termos": {
  "proposição": "Proposição é o que uma frase afirma. Ela pode ser verdadeira ou falsa.",
  "crença": "Crença é algo que a pessoa aceita como verdadeiro. Aqui a palavra não quer dizer religião.",
  "verdade": "Nesta aula, uma frase é verdadeira quando combina com o que as coisas são.",
  "justificação": "Justificação são as razões que apoiam uma crença.",
  "casos de gettier": "São casos em que alguém acredita, acerta e tem razões, mas o acerto parece sorte.",
  "conhecimento proposicional": "É saber que algo é verdade. Dá para dizer em uma frase.",
  "conhecimento prático": "É saber fazer. Aparece na ação, mesmo quando a pessoa não consegue explicar.",
  "ceticismo": "Ceticismo é perguntar se temos razões suficientes para dizer que sabemos.",
  "suspender o juízo": "É não afirmar nem negar enquanto faltam razões para os dois lados.",
  "correspondência": "É a ideia de que uma frase é verdadeira quando combina com os fatos.",
  "coerência": "É a ideia de que uma frase é verdadeira quando se encaixa com as outras que aceitamos.",
  "pragmatismo": "É a corrente que liga a verdade ao que funciona e resiste à investigação."
 },
 "sondagem": {
  "um": {
   "texto": "Sua vizinha diz que o ônibus atrasou. O que ajuda a saber se é verdade?",
   "opcoes": [
    [
     "a",
     "Notar se a vizinha falou com firmeza"
    ],
    [
     "b",
     "Perguntar se outros confiam na vizinha"
    ],
    [
     "c",
     "Comparar a chegada com o horário previsto"
    ]
   ],
   "certo": "c",
   "exp": "Para haver atraso, é preciso comparar duas horas: a prevista e a real. A firmeza e a fama falam da vizinha, não do ônibus."
  },
  "dois": {
   "texto": "Um rádio quebrado repete a notícia de ontem: \"trânsito parado na ponte\". Hoje a ponte também está parada. Quem ouviu e acreditou…",
   "opcoes": [
    [
     "a",
     "sabia, porque o rádio falou a verdade"
    ],
    [
     "b",
     "acertou, sem que a notícia fosse de hoje"
    ],
    [
     "c",
     "errou, porque o rádio estava quebrado"
    ]
   ],
   "certo": "b",
   "exp": "A frase é verdadeira hoje, mas a razão veio de ontem. O rádio diria o mesmo com a ponte livre."
  }
 }
}
/* PERCURSO-FIM */
);
