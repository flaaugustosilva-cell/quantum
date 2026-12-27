// Percurso interativo de M01.U05 — PILOTO v1 (24/12/2026). Texto em teste: espera o aceite do Flavio.
// Segue o modelo de M01.U01 v3.2 e o Currículo, as Metodologias e o Guia v1.4. Fontes e limites: docs/universidade/m01u02-u08-pareceres.md.
// O guia reservado do avaliador NÃO entra no app. Formato e regras: conteudo/percursos/LEIA-ME.md.
// O bloco entre PERCURSO-INICIO e PERCURSO-FIM precisa ser JSON.
(window.UP_PERCURSOS = window.UP_PERCURSOS || []).push(
/* PERCURSO-INICIO */
{
 "codigo": "M01.U05",
 "versao": 1,
 "rotulo": "v1",
 "estado": "piloto",
 "atualizado": "2026-12-24",
 "titulo": "Métodos de investigação",
 "fonte": "Escrita pelo Claude em 24/12/2026 a partir do Currículo, das Metodologias e do Guia v1.4, no modelo de M01.U01 v3.2. Espera o aceite do Flavio.",
 "aviso": "Modo de teste • Seu progresso fica separado.",
 "pergunta": "Como montar um teste que possa responder à minha pergunta?",
 "metaDominio": "D3",
 "objetivos": [
  {
   "id": "o1",
   "texto": "Transformar uma curiosidade em pergunta investigável, com hipótese e previsão, e escolher entre contar e conversar.",
   "meta": "D3",
   "criterio": "A partir de um tema novo, escreve uma pergunta que diz o que comparar e o que observar, dá uma hipótese e uma previsão que pode falhar, e explica se o método é quantitativo ou qualitativo.",
   "critico": "Escrever uma previsão que nenhum resultado poderia contrariar.",
   "aplicar": "Dê uma curiosidade vaga. Não diga o que medir."
  },
  {
   "id": "o2",
   "texto": "Planejar uma comparação justa: o que muda, o que se mede, o que fica igual, controle, repetição e sorteio.",
   "meta": "D3",
   "criterio": "Num caso novo, monta o plano, muda uma coisa só, inclui com quem comparar e mais de um caso por grupo.",
   "critico": "Deixar duas coisas mudarem juntas e mesmo assim atribuir o resultado a uma delas.",
   "aplicar": "Peça o plano inteiro. Depois mostre um plano com duas mudanças e pergunte o que ele permite concluir."
  },
  {
   "id": "o3",
   "texto": "Relatar um teste com seus limites e reconhecer quando ele não respeita as pessoas.",
   "meta": "D3",
   "criterio": "Conta o que fez, inclusive o que saiu do plano, conclui sem ir além e diz o que os participantes precisam saber e poder fazer.",
   "critico": "Esconder um resultado contrário ou aceitar um teste com pessoas que não foram informadas.",
   "aplicar": "Dê um estudo com pessoas e um risco escondido. Pergunte se ele pode ser feito."
  }
 ],
 "comoEstudar": "Dê um palpite antes de ler a explicação. Faça o experimento com as mãos quando puder. Se mudar de ideia, escreva a correção: a primeira resposta continua guardada. Você pode dividir a unidade em duas sessões.",
 "revisoesTarefas": [
  {
   "dias": 1,
   "tarefa": "Sem olhar a aula: escolha uma dúvida da sua cozinha. Escreva o que mudaria, o que mediria e o que deixaria igual."
  },
  {
   "dias": 7,
   "tarefa": "Um site testou duas cores de botão. O botão verde ficou no ar no sábado; o azul, na segunda. O verde teve mais cliques.\n1. O que mudou além da cor?\n2. Reescreva o teste para que a resposta seja sobre a cor."
  },
  {
   "dias": 30,
   "tarefa": "Você quer saber se regar à noite deixa o manjericão mais alto do que regar de manhã.\n1. Faça o plano: o que muda, o que mede, o que fica igual, quantas plantas.\n2. O que você espera ver? Que resultado mostraria que você está errado?",
   "depois": "Resultado em 4 semanas, com 6 plantas em cada grupo. Noite: média de 21 cm, de 14 a 27. Manhã: média de 20 cm, de 15 a 26.\n1. O que esses números permitem dizer?\n2. O que você mudaria no próximo teste?"
  },
  {
   "dias": 90,
   "tarefa": "Planeje uma oficina de 20 minutos em que outra pessoa faça um experimento simples do começo ao fim. Que pergunta ela vai testar? Que erro você espera? Como vai ajudar sem dar a resposta?"
  }
 ],
 "passos": [
  {
   "id": "u05-comeco",
   "camada": "principal",
   "tipo": "registro",
   "icone": "🌱",
   "titulo": "Observe: o feijão da janela",
   "objetivo": "Notar quando uma comparação não deixa saber o que fez diferença.",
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
     "titulo": "Dois copos de feijão",
     "texto": [
      "Tina plantou um feijão num copo e pôs na janela. Plantou outro e pôs no armário.",
      "O da janela recebeu água todo dia. O do armário, só quando ela lembrava. Em dez dias, o da janela estava verde. O do armário estava pálido e comprido.",
      "Tina quer dizer: \"a falta de luz deixou o feijão pálido\". O caso dela já mostra isso?"
     ],
     "itens": [
      {
       "id": "palpite",
       "texto": "O que você acha?",
       "opcoes": [
        [
         "a",
         "Já mostra"
        ],
        [
         "b",
         "Ainda não mostra"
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
       "texto": "O que foi diferente entre os dois copos?",
       "dica": "Releia as duas primeiras partes e conte as diferenças.",
       "opcoes": [
        [
         "a",
         "A luz e a quantidade de água"
        ],
        [
         "b",
         "A luz, porque a água foi igual"
        ],
        [
         "c",
         "A água, porque a luz foi igual"
        ]
       ],
       "certo": "a",
       "exp": "Janela e armário mudam a luz. A rega também foi diferente. O calor dos dois lugares pode ter mudado também, mas o caso não conta."
      }
     ]
    },
    {
     "id": "c",
     "titulo": "Arrume o teste",
     "texto": [
      "Tina vai plantar de novo. Ela quer saber só sobre a luz."
     ],
     "itens": [
      {
       "id": "i3",
       "texto": "O que ela deve fazer com a água desta vez?",
       "dica": "Se a água mudar junto com a luz, dá para separar as duas?",
       "opcoes": [
        [
         "a",
         "Dar mais ao copo que fica no escuro"
        ],
        [
         "b",
         "Deixar os dois copos sem água alguma"
        ],
        [
         "c",
         "Dar a mesma quantidade aos dois copos"
        ]
       ],
       "certo": "c",
       "exp": "Com a água igual, ela deixa de atrapalhar a comparação. Sem água, os dois podem morrer, e o teste não informa."
      }
     ]
    }
   ]
  },
  {
   "id": "u05-aula",
   "camada": "principal",
   "tipo": "registro",
   "icone": "📖",
   "titulo": "Aprenda: da pergunta ao teste",
   "objetivo": "Entender pergunta, hipótese, variável, controle, repetição e ética.",
   "objetivos": [
    "o1",
    "o2",
    "o3"
   ],
   "duracao": 23,
   "instrucao": "São seis partes curtas. Primeiro só toques, depois você planeja com suas palavras. Se quiser, pare no meio e volte depois.",
   "recurso": "Texto do aplicativo. Funciona sem internet.",
   "ferramenta": "Seus toques e três respostas curtas.",
   "evidencia": "Respostas guardadas do jeito que você escreveu.",
   "blocos": [
    {
     "id": "a",
     "titulo": "1. Uma pergunta que dá para investigar",
     "texto": [
      "\"Plantas são bonitas?\" pede uma opinião. \"O feijão faz mais folhas com 8 ou com 4 horas de luz?\" pede uma medida.",
      "Uma **pergunta investigável** pode ser respondida com informações que conseguimos obter. Num experimento, ela diz o que comparar e o que medir. Numa entrevista, diz quem ouvir e sobre qual experiência.",
      "Uma **hipótese** é uma resposta provisória a ela. A **previsão** diz o que você espera ver se a hipótese estiver certa."
     ],
     "itens": [
      {
       "id": "i1",
       "texto": "Qual pergunta já diz o que comparar e o que medir?",
       "dica": "Procure duas situações e uma medida.",
       "opcoes": [
        [
         "a",
         "Qual é o melhor jeito de se fazer pão?"
        ],
        [
         "b",
         "O pão cresce mais em lugar quente ou frio?"
        ],
        [
         "c",
         "Por que o pão quente deixa a gente feliz?"
        ]
       ],
       "certo": "b",
       "exp": "Ela compara dois lugares e mede quanto o pão cresce. \"Melhor\" e \"feliz\" ainda precisariam ser definidos."
      }
     ],
     "campos": [
      {
       "id": "pergunta",
       "rotulo": "Transforme em pergunta investigável: \"música ajuda a estudar?\" Diga o que comparar e o que medir.",
       "exemplo": "Leio e lembro de mais palavras de uma lista em silêncio ou com música sem letra? Comparo os dois jeitos e conto as palavras lembradas."
      }
     ],
     "contraste": {
      "ideia": "pergunta investigável",
      "sim": "\"O gelo derrete antes no prato de metal ou no de plástico?\"",
      "nao": "\"Qual prato é mais legal?\"",
      "porque": "A primeira tem uma comparação e algo para medir."
     }
    },
    {
     "id": "b",
     "titulo": "2. O que muda, o que se mede, o que fica igual",
     "texto": [
      "Uma **variável** é algo que pode mudar. Num teste, separamos três papéis.",
      "O que **você muda**: as horas de luz. O que **você mede**: o número de folhas. O que **fica igual**: água, terra, semente e copo.",
      "Manter igual o que não interessa se chama **controlar**.",
      "Cuidado com a medida. No escuro, o feijão estica à procura de luz e pode ficar mais alto, porém fino e pálido. A altura, sozinha, não mostra saúde."
     ],
     "itens": [
      {
       "id": "i2",
       "texto": "Você quer saber se o sal faz a água demorar mais para congelar. O que deve ficar igual?",
       "dica": "O sal é o que muda. O tempo é o que se mede. E o resto?",
       "opcoes": [
        [
         "a",
         "A quantidade de sal em cada copo"
        ],
        [
         "b",
         "A quantidade de água em cada copo"
        ],
        [
         "c",
         "O tempo que cada copo leva para congelar"
        ]
       ],
       "certo": "b",
       "exp": "O sal precisa mudar, e o tempo é o resultado. Se um copo tiver mais água, ele pode demorar por isso."
      }
     ],
     "contraste": {
      "ideia": "controlar uma variável",
      "sim": "\"Usei sementes do mesmo pacote nos dois copos.\"",
      "nao": "\"Contei as folhas nos dois copos.\"",
      "porque": "Usar sementes do mesmo pacote diminui as diferenças. Contar é ver o resultado."
     }
    },
    {
     "id": "c",
     "titulo": "3. Com quem comparar",
     "texto": [
      "O **grupo de controle** passa por tudo igual, menos pelo que está sendo testado.",
      "Num livro de 1753, James Lind contou um teste que fez no mar, em 1747. Eram 12 marinheiros com escorbuto. Fez seis pares, com a mesma comida de base, e deu a cada par um tratamento.",
      "O par que recebeu laranjas e limões melhorou mais depressa. Eram só dois homens, mas a comparação já ajudava."
     ],
     "itens": [
      {
       "id": "i3",
       "texto": "Se Lind desse laranja a todos os doze, o que ele não conseguiria fazer?",
       "dica": "Se todos melhorassem, o que ele ainda não saberia?",
       "opcoes": [
        [
         "a",
         "Contar quantos marinheiros melhoraram no fim"
        ],
        [
         "b",
         "Saber por quantos dias eles comeram a fruta"
        ],
        [
         "c",
         "Comparar com quem recebeu outro tratamento"
        ]
       ],
       "certo": "c",
       "exp": "Contar e marcar os dias ele conseguiria. Mas, sem outros tratamentos ao lado, a melhora poderia vir do descanso ou do tempo."
      }
     ],
     "contraste": {
      "ideia": "grupo de controle",
      "sim": "\"Dez plantas com adubo e dez sem, no mesmo sol.\"",
      "nao": "\"Dez plantas com adubo, medidas antes e depois.\"",
      "porque": "No segundo caso, elas cresceriam mesmo sem adubo."
     }
    },
    {
     "id": "d",
     "titulo": "4. Repetir e sortear",
     "texto": [
      "Um feijão pode ser fraco de nascença. Com vários em cada grupo, o acaso pesa menos. Isso é **repetição**.",
      "Quem escolhe onde cada semente vai pode, sem querer, pôr as melhores num lado. O **sorteio** evita isso.",
      "Também ajuda medir sem saber de qual grupo é a planta. Assim, a torcida não puxa a régua."
     ],
     "itens": [
      {
       "id": "i4",
       "texto": "Rita acha que o adubo é ótimo. Ela mede as plantas sabendo qual recebeu adubo. Qual mudança ajuda mais?",
       "dica": "O problema é a torcida dela na hora de medir.",
       "opcoes": [
        [
         "a",
         "Rita mede cada planta com mais cuidado"
        ],
        [
         "b",
         "Rita mede primeiro as plantas com o adubo"
        ],
        [
         "c",
         "Outra pessoa numera e Rita mede sem saber"
        ]
       ],
       "certo": "c",
       "exp": "Cuidado ajuda, mas a expectativa age sem a pessoa notar. Sem saber o grupo, ela não tem como favorecer."
      }
     ],
     "contraste": {
      "ideia": "repetição",
      "sim": "\"Oito feijões em cada grupo.\"",
      "nao": "\"Um feijão medido oito vezes.\"",
      "porque": "Medir de novo melhora a medida. Só outras plantas mostram se o resultado vale para mais de uma."
     }
    },
    {
     "id": "e",
     "titulo": "5. Contar e conversar",
     "texto": [
      "Alguns estudos trabalham com números: quantos, quanto, com que frequência. É o **método quantitativo**.",
      "Outros buscam sentidos e experiências, com entrevistas e observação atenta. É o **método qualitativo**.",
      "A escolha depende da pergunta. Os dois podem se completar, e os dois podem ser bem ou mal feitos."
     ],
     "itens": [
      {
       "id": "i5",
       "texto": "Uma escola quer entender por que os pais não vão às reuniões. Por onde é melhor começar?",
       "dica": "A escola ainda não conhece os motivos. Dá para contar o que não se conhece?",
       "opcoes": [
        [
         "a",
         "Contar quantos pais faltaram neste ano"
        ],
        [
         "b",
         "Conversar com alguns pais sobre os motivos"
        ],
        [
         "c",
         "Comparar as notas de quem faltou ou não"
        ]
       ],
       "certo": "b",
       "exp": "Contar diz quantos, não por quê. Depois de ouvir os motivos, um questionário pode mostrar quais são mais comuns."
      }
     ],
     "campos": [
      {
       "id": "metodo",
       "rotulo": "Escreva uma pergunta que pede conversa e outra que pede contagem, sobre o mesmo assunto.",
       "exemplo": "Conversa: o que faz você desistir de um livro? Contagem: quantos livros começados foram terminados neste ano?"
      }
     ]
    },
    {
     "id": "f",
     "titulo": "6. O que não se pode fazer",
     "texto": [
      "Nem todo teste possível é aceitável. A **ética** pergunta se ele respeita as pessoas e os animais.",
      "De 1932 a 1972, em Tuskegee, nos Estados Unidos, um estudo do governo acompanhou 399 homens negros com sífilis. Eles não foram informados de verdade. Quando a penicilina já curava, não a ofereceram.",
      "Hoje, a pessoa precisa dar **consentimento**: entender o estudo e os riscos, aceitar e poder sair quando quiser.",
      "Em pesquisas com pessoas no Brasil, a Lei 14.874, de 2024, pede em regra um termo assinado. Ela prevê algumas situações especiais."
     ],
     "itens": [
      {
       "id": "i6",
       "texto": "Um colega quer testar se dormir pouco piora a memória. Ele propõe não avisar os participantes. Qual é o maior problema?",
       "dica": "O que a pessoa precisa saber para poder dizer sim ou não?",
       "opcoes": [
        [
         "a",
         "O resultado seria menos exato sem o aviso"
        ],
        [
         "b",
         "O teste gastaria tempo demais dos participantes"
        ],
        [
         "c",
         "Eles não puderam decidir se aceitam o risco"
        ]
       ],
       "certo": "c",
       "exp": "Perder sono traz risco. Sem saber, a pessoa não pode aceitar nem recusar."
      }
     ],
     "campos": [
      {
       "id": "cuidado",
       "rotulo": "Você vai testar a memória de um amigo com uma lista de palavras. O que precisa dizer a ele antes?",
       "exemplo": "É um teste para eu aprender, leva cinco minutos, você pode parar quando quiser e eu não vou mostrar seu resultado a ninguém."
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
       "Exemplo do feijão"
      ],
      "linhas": [
       [
        "Pergunta investigável",
        "Dá para responder com informações que conseguimos obter",
        "Faz mais folhas com 8 ou 4 horas de luz?"
       ],
       [
        "Hipótese",
        "Resposta provisória",
        "Mais luz faz nascer mais folhas"
       ],
       [
        "Previsão",
        "O que se espera ver",
        "O de 8 horas terá mais folhas"
       ],
       [
        "Variável",
        "Algo que pode mudar",
        "Luz, água, número de folhas"
       ],
       [
        "Controlar",
        "Manter igual o que não interessa",
        "Mesma água"
       ],
       [
        "Grupo de controle",
        "Tudo igual, menos o que se testa",
        "Feijões na luz de costume"
       ],
       [
        "Repetição",
        "Vários casos em cada grupo",
        "Oito sementes por grupo"
       ],
       [
        "Sorteio",
        "O acaso decide o grupo",
        "Papéis numerados"
       ],
       [
        "Consentimento",
        "Entender e aceitar participar",
        "Só quando há pessoas"
       ]
      ]
     }
    },
    {
     "id": "plano",
     "titulo": "Modelo de plano",
     "tabela": {
      "cab": [
       "Parte",
       "Pergunte"
      ],
      "linhas": [
       [
        "Pergunta",
        "O que comparo e o que meço?"
       ],
       [
        "Hipótese e previsão",
        "O que espero ver? E se eu estiver errado?"
       ],
       [
        "O que mudo",
        "É uma coisa só?"
       ],
       [
        "O que fica igual",
        "O que mais poderia mexer no resultado?"
       ],
       [
        "Quantos casos",
        "Quantos em cada grupo?"
       ],
       [
        "Como meço",
        "Com que instrumento e em que unidade?"
       ],
       [
        "Cuidados",
        "Há risco? Alguém precisa aceitar?"
       ]
      ]
     }
    },
    {
     "id": "lind",
     "titulo": "Mais a fundo: o que sabemos do teste de Lind",
     "texto": [
      "Lind contou o teste em poucas páginas de um livro grande. Ele disse que os doze casos eram tão parecidos quanto pôde conseguir.",
      "Ele não contou como escolheu quem ficou em cada par. As frutas acabaram em seis dias.",
      "Um historiador já levantou a dúvida de que o relato pudesse ter sido inventado, porque esses doentes não aparecem na lista do navio. A dúvida continua aberta.",
      "A marinha inglesa só mandou distribuir suco de limão em 1795. Fazer um bom teste e convencer as pessoas são trabalhos diferentes."
     ]
    },
    {
     "id": "reproduzir",
     "titulo": "Mais a fundo: reproduzir e replicar",
     "texto": [
      "Os nomes variam entre áreas. Um uso comum é este:",
      "**Reproduzir** é pegar os mesmos dados, repetir as contas e chegar ao mesmo resultado.",
      "**Replicar** é fazer o estudo de novo, com dados novos.",
      "Para os dois, o registro precisa dizer o que foi feito, até o que deu errado. Você vai voltar a isso na unidade 8."
     ]
    }
   ],
   "pistas": [
    "Diga em voz alta: \"mudo isto, meço aquilo, o resto fica igual\".",
    "Imagine o resultado contrário ao que você espera. Seu plano conseguiria mostrá-lo?",
    "Se há pessoas, comece pelo que elas precisam saber."
   ]
  },
  {
   "id": "u05-classificar",
   "camada": "principal",
   "tipo": "classificar",
   "icone": "✎",
   "titulo": "Diferencie: o que cada coisa faz no teste?",
   "objetivo": "Dizer o papel de cada parte de um experimento.",
   "objetivos": [
    "o2"
   ],
   "duracao": 9,
   "instrucao": "Uma turma quer saber se a temperatura da água muda o tempo que um comprimido efervescente leva para sumir. Para cada parte, toque em \"Muda\", \"Mede\" ou \"Fica igual\".",
   "recurso": "Sete partes de um teste e dois desafios.",
   "ferramenta": "Seus toques e uma frase sua.",
   "evidencia": "A primeira escolha de cada parte e a sua justificativa.",
   "opcoes": [
    [
     "muda",
     "Muda"
    ],
    [
     "mede",
     "Mede"
    ],
    [
     "igual",
     "Fica igual"
    ]
   ],
   "itens": [
    {
     "id": "g1",
     "texto": "1. A marca do comprimido.",
     "certo": "igual",
     "exp": "Outra marca pode sumir mais depressa por ser diferente."
    },
    {
     "id": "g2",
     "texto": "2. Os segundos até o comprimido sumir.",
     "certo": "mede",
     "exp": "É o resultado que responde à pergunta."
    },
    {
     "id": "g3",
     "texto": "3. A água a 10, 25 ou 40 graus.",
     "certo": "muda",
     "exp": "É o que a turma escolhe variar para ver o que acontece."
    },
    {
     "id": "g4",
     "texto": "4. A quantidade de água no copo.",
     "certo": "igual",
     "exp": "Mais água pode mudar o tempo. Por isso, ela não pode variar junto."
    },
    {
     "id": "g5",
     "texto": "5. Agora a pergunta é outra: \"comprimido em pó some antes do inteiro?\" O comprimido em pó ou inteiro.",
     "certo": "muda",
     "exp": "A pergunta mudou, e o papel também. Agora a forma do comprimido é o que varia."
    },
    {
     "id": "g6",
     "texto": "6. Ainda na pergunta do pó: a temperatura da água.",
     "certo": "igual",
     "exp": "Antes ela mudava. Nesta pergunta, precisa ser a mesma nos dois copos."
    },
    {
     "id": "g7",
     "texto": "7. Outra pergunta: \"quanto gás o comprimido solta?\" O tamanho que o balão preso na garrafa alcança.",
     "certo": "mede",
     "exp": "O balão mostra o resultado: quanto mais gás, mais ele enche."
    },
    {
     "id": "m1",
     "texto": "A turma usou água quente num copo de vidro e água fria num copo de metal. O que essa troca de copo impede concluir?",
     "dica": "Quantas coisas mudaram de um copo para o outro?",
     "depois": true,
     "opcoes": [
      [
       "a",
       "Se a diferença veio da temperatura"
      ],
      [
       "b",
       "Em qual copo o comprimido sumiu antes"
      ],
      [
       "c",
       "Quantos segundos cada um levou"
      ]
     ],
     "certo": "a",
     "exp": "A água e o copo mudaram juntos. Dá para medir os tempos, mas a diferença pode vir de qualquer um dos dois."
    },
    {
     "id": "m2",
     "texto": "Cada temperatura foi testada uma vez. O que melhora mais o teste?",
     "dica": "O que um caso só não consegue mostrar?",
     "depois": true,
     "opcoes": [
      [
       "a",
       "Escolher as temperaturas que deram certo"
      ],
      [
       "b",
       "Repetir várias vezes em cada temperatura"
      ],
      [
       "c",
       "Usar um relógio com números maiores"
      ]
     ],
     "certo": "b",
     "exp": "Um comprimido pode estar quebrado ou velho. Repetindo, dá para ver se a diferença continua."
    }
   ],
   "depois": "O papel de cada coisa depende da pergunta. Comece por ela.",
   "camposDepois": [
    {
     "id": "justifique",
     "rotulo": "A temperatura \"muda\" num teste e \"fica igual\" no outro. Explique por quê, com suas palavras.",
     "exemplo": "No primeiro, a pergunta é sobre a temperatura, então é ela que varia. No segundo, a pergunta é sobre o pó. Se a temperatura variasse, eu não saberia qual das duas fez diferença."
    }
   ],
   "pistas": [
    "Releia a pergunta do teste. Ela cita duas coisas: a que muda e a que se mede.",
    "Todo o resto que pode mexer no resultado deve ficar igual."
   ]
  },
  {
   "id": "u05-fontes",
   "camada": "principal",
   "tipo": "fontes",
   "icone": "🧪",
   "titulo": "Compare: dois planos para a mesma pergunta",
   "objetivo": "Escolher o plano mais adequado e corrigir uma limitação dele.",
   "objetivos": [
    "o2",
    "o3"
   ],
   "duracao": 14,
   "instrucao": "Pergunta: \"ler em voz alta ajuda a lembrar?\" Leia os dois planos em \"Para consultar\". Escreva qual você prefere antes de abrir os materiais.",
   "recurso": "Os dois planos da etapa. Funciona sem internet.",
   "ferramenta": "Os campos abaixo.",
   "evidencia": "Sua escolha e o conserto.",
   "posicaoMateriais": 2,
   "campos": [
    {
     "id": "escolhi",
     "rotulo": "Qual plano responde melhor à pergunta? Aponte uma diferença que pesou."
    },
    {
     "id": "conserto",
     "rotulo": "Agora melhore o plano que você escolheu. O que ainda pode atrapalhar?",
     "exemplo": "Escolhi o B, porque as listas são sorteadas e parecidas. Ainda pode atrapalhar a ordem: na segunda lista a pessoa já está cansada. Metade começaria em voz alta e metade em silêncio."
    }
   ],
   "consulta": [
    {
     "id": "planos",
     "titulo": "Os dois planos",
     "sempre": true,
     "tabela": {
      "cab": [
       "Parte",
       "Plano A",
       "Plano B"
      ],
      "linhas": [
       [
        "Quem participa",
        "Eu",
        "Seis amigos que aceitaram"
       ],
       [
        "Listas",
        "De manhã, 10 palavras curtas em voz alta. À noite, 10 palavras longas em silêncio",
        "Duas listas de 10 palavras parecidas; um sorteio diz qual será lida em voz alta"
       ],
       [
        "Medida",
        "Se eu senti que lembrei",
        "Quantas palavras cada um escreve depois de 5 minutos"
       ]
      ]
     }
    }
   ],
   "materiais": [
    {
     "funcao": "Slides de uma aula da USP sobre método científico, com o exemplo das cobras de borracha.",
     "minutos": "25",
     "extensao": "Conferência de 24/12/2026: estrutura dos slides e os exemplos; a auditoria não leu cada página.",
     "roteiro": {
      "antes": "Por que alguém usaria cobras de borracha para testar uma hipótese?",
      "durante": "Ache a hipótese, a previsão e o resultado no exemplo das cobras coral.",
      "depois": "O que ficou igual e o que mudou nesse teste?"
     },
     "ref": "m-ime-metodo",
     "opcional": true,
     "trecho": "A parte sobre como obter conhecimento confiável."
    },
    {
     "funcao": "Reportagem em português sobre por que comparar e sortear em testes de remédios.",
     "minutos": "15",
     "extensao": "Conferência de 27/12/2026: data, autoras, sorteio e grupo controle.",
     "roteiro": {
      "antes": "Se todos os doentes tomam o remédio e melhoram, o que ainda falta saber?",
      "durante": "Procure as outras razões que podem explicar uma melhora.",
      "depois": "O que o sorteio resolve, e o que ele não garante?"
     },
     "tipo": "Artigo",
     "titulo": "As origens e a lógica do grupo controle",
     "autoria": "Letícia Naísa e Sofia Moutinho (Pesquisa FAPESP)",
     "ano": "2026",
     "link": "https://revistapesquisa.fapesp.br/as-origens-e-a-logica-do-grupo-controle/",
     "acesso": "Acesso livre",
     "verificacao": "V2",
     "opcional": true
    },
    {
     "funcao": "A história do teste de Lind, em inglês.",
     "minutos": "12",
     "extensao": "Conferência de 24/12/2026: número de marinheiros, grupos, resultado e limites do relato.",
     "roteiro": {
      "antes": "O que você faria diferente de Lind?",
      "durante": "Procure o que ele manteve igual entre os doze homens.",
      "depois": "Que informação falta no relato dele?"
     },
     "tipo": "Artigo",
     "titulo": "Who was James Lind, and what exactly did he achieve?",
     "autoria": "James Lind Library",
     "ano": "",
     "link": "https://www.jameslindlibrary.org/articles/who-was-james-lind-and-what-exactly-did-he-achieve/",
     "acesso": "Acesso livre",
     "verificacao": "V2",
     "opcional": true
    }
   ],
   "pistas": [
    "Conte quantas coisas mudam em cada plano.",
    "\"Senti que lembrei\" e \"escrevi 7 palavras\" são medidas bem diferentes."
   ]
  },
  {
   "id": "u05-laboratorio",
   "camada": "principal",
   "tipo": "laboratorio",
   "icone": "🔬",
   "titulo": "Investigue: o seu primeiro experimento",
   "objetivo": "Planejar, fazer e relatar um teste simples com uma variável.",
   "objetivos": [
    "o1",
    "o2",
    "o3"
   ],
   "duracao": 30,
   "instrucao": "Escolha um teste seguro. Sugestão: o gelo derrete mais depressa enrolado num pano ou solto no prato? Não teste comida, remédio nem sono em pessoas.",
   "recurso": "Cubos de gelo iguais, dois pratos, um pano e um relógio. Outro teste simples também serve.",
   "ferramenta": "Relógio e os campos abaixo. São cerca de 30 minutos de trabalho, mais o tempo do gelo, que pode passar de uma hora.",
   "evidencia": "O plano, os números e a conclusão.",
   "origem": "criar",
   "semIA": "Funciona sem internet e sem IA.",
   "adiavel": true,
   "blocos": [
    {
     "id": "a",
     "titulo": "1. Pergunta e previsão",
     "texto": [
      "Escreva a pergunta e a sua explicação provisória. Depois diga o que espera ver se ela estiver certa.",
      "Muita gente se surpreende com o gelo no pano. Não procure a resposta antes."
     ],
     "campos": [
      {
       "id": "previsao",
       "rotulo": "Complete: minha pergunta é… Minha hipótese é… Se ela estiver certa, espero ver… Eu desconfiaria dela se… Vou medir porque…"
      }
     ]
    },
    {
     "id": "b",
     "titulo": "2. O plano",
     "texto": [
      "Diga o que muda, o que mede e o que fica igual. Use pelo menos três cubos em cada situação, ou repita três vezes."
     ],
     "itens": [
      {
       "id": "cubos",
       "texto": "Os cubos têm tamanhos diferentes. Qual é a melhor saída?",
       "dica": "Que solução deixa os dois lados com tamanhos parecidos?",
       "opcoes": [
        [
         "a",
         "Pôr os cubos maiores no prato sem pano"
        ],
        [
         "b",
         "Formar pares parecidos e sortear cada par"
        ],
        [
         "c",
         "Medir o tempo com um relógio mais exato"
        ]
       ],
       "certo": "b",
       "exp": "Os pares aproximam os tamanhos dos dois lados. O sorteio dentro de cada par evita escolher de propósito quem vai para o pano. Sortear poucos cubos sem formar pares ainda poderia juntar os maiores."
      }
     ],
     "campos": [
      {
       "id": "plano",
       "rotulo": "O que muda, o que meço, o que fica igual e quantas vezes repito."
      }
     ]
    },
    {
     "id": "c",
     "titulo": "3. Faça e anote",
     "texto": [
      "A cada cinco minutos, olhe os dois cubos de cada par. Abra e feche o pano depressa.",
      "Anote o último momento com gelo e o primeiro sem gelo. Se pular uma olhada ou algo der errado, escreva."
     ],
     "campos": [
      {
       "id": "dados",
       "rotulo": "Os tempos de cada cubo e o que aconteceu de diferente do plano."
      }
     ]
    },
    {
     "id": "d",
     "titulo": "4. Conclua",
     "texto": [
      "Compare com a previsão. Diga o que o teste mostra e para que condições ele vale.",
      "Sem material agora? Treine com estes dados inventados. Com pano: 95, 105 e 100 minutos. Sem pano: 65, 60 e 70. Um dos panos começou molhado por engano."
     ],
     "campos": [
      {
       "id": "conclusao",
       "rotulo": "O que os números apoiam? O que saiu diferente do plano? O que este teste não mostra?"
      }
     ]
    }
   ],
   "modelo": "Um jeito possível de responder. Pergunta: o gelo derrete antes no pano ou solto? Hipótese: o pano esquenta o gelo. Previsão: o do pano some antes. Eu desconfiaria dela se o solto sumisse antes. Vou medir porque quero comparar tempos. Muda: ter pano ou não. Mede: minutos até sumir, olhando a cada cinco. Igual: três pares de cubos parecidos, pratos iguais, mesma mesa. Números inventados: no pano, entre 90 e 95, 100 e 105, 95 e 100 minutos; soltos, entre 60 e 65, 55 e 60, 65 e 70. Conclusão: o resultado contrariou a previsão. Aqui, o pano atrasou o derretimento. Uma explicação possível é que ele dificulta a passagem do calor do ar para o gelo. Desvio: esqueci uma olhada, aos 40 minutos. Limite: um só tipo de pano, um só dia.",
   "pistas": [
    "Se der para mudar duas coisas, escolha uma e guarde a outra para o próximo teste.",
    "Resultado contrário à previsão não é fracasso. Anote do mesmo jeito."
   ]
  },
  {
   "id": "u05-sintese",
   "camada": "principal",
   "tipo": "registro",
   "icone": "✍",
   "titulo": "Defenda sua ideia",
   "objetivo": "Julgar um experimento, propor outro melhor e cuidar das pessoas envolvidas.",
   "objetivos": [
    "o1",
    "o2",
    "o3"
   ],
   "duracao": 16,
   "instrucao": "Volte ao feijão de Tina e ao seu próprio teste. Escreva como se explicasse a um amigo.",
   "recurso": "Seus registros e sua memória.",
   "ferramenta": "Os campos abaixo.",
   "evidencia": "Seu texto, guardado do jeito que você escreveu.",
   "relembrar": [
    {
     "rotulo": "Meu palpite sobre o feijão",
     "de": "u05-comeco:palpite"
    },
    {
     "rotulo": "O que eu previ no meu teste",
     "de": "u05-laboratorio:previsao"
    },
    {
     "rotulo": "O que concluí",
     "de": "u05-laboratorio:conclusao"
    }
   ],
   "campos": [
    {
     "id": "tina",
     "rotulo": "Escreva para Tina o plano de um teste que responda sobre a luz. Diga por que o primeiro não bastava.",
     "exemplo": "No primeiro, a luz e a água mudaram juntas. Plante 12 feijões do mesmo pacote em copos iguais, no mesmo lugar claro. Sorteie 6 para ficar sob uma caixa escura com passagem de ar. Dê a mesma água a todos. No décimo dia, compare a cor das folhas sob a mesma luz. Se dentro da caixa ficar mais quente, anote: é um limite do teste."
    },
    {
     "id": "pessoas",
     "rotulo": "Um clube quer saber se um jogo de memória ajuda idosos. Proponha uma comparação justa e diga o que os participantes precisam saber.",
     "exemplo": "Sorteio 40 voluntários: metade joga por um mês e metade conversa em grupo pelo mesmo tempo. Testo a memória antes e depois. Todos sabem do que se trata, quanto tempo leva, que podem sair e que quem não jogou poderá jogar depois."
    }
   ],
   "pistas": [
    "Diga o que muda, o que se mede e o que fica igual.",
    "Para comparar com justiça, o outro grupo também precisa receber atenção e tempo."
   ]
  },
  {
   "id": "u05-avaliacao",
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
   "id": "u05-ap-pares",
   "camada": "aprofundamento",
   "tipo": "registro",
   "icone": "🔀",
   "titulo": "Comparação justa ou não?",
   "objetivo": "Ver como um detalhe estraga ou conserta um teste.",
   "objetivos": [
    "o2"
   ],
   "duracao": 10,
   "instrucao": "Em cada par, só um detalhe muda. Diga se o teste consegue separar o efeito do que interessa.",
   "recurso": "Este texto. Funciona sem internet.",
   "ferramenta": "Seus toques e uma resposta curta.",
   "evidencia": "Suas escolhas e o seu par.",
   "blocos": [
    {
     "id": "a",
     "titulo": "1. O sabão",
     "texto": [
      "Pergunta: qual sabão tira melhor a mancha de café?"
     ],
     "textoDepois": [
      "Um detalhe fora do lugar basta para a resposta ficar aberta."
     ],
     "itens": [
      {
       "id": "i1",
       "texto": "Sabão A em água fria e sabão B em água fria, no mesmo tecido.",
       "opcoes": [
        [
         "a",
         "Comparação justa"
        ],
        [
         "b",
         "Duas coisas mudaram"
        ]
       ],
       "certo": "a",
       "exp": "Só o sabão muda entre os dois."
      },
      {
       "id": "i2",
       "texto": "Sabão A em água quente e sabão B em água fria, no mesmo tecido.",
       "opcoes": [
        [
         "a",
         "Comparação justa"
        ],
        [
         "b",
         "Duas coisas mudaram"
        ]
       ],
       "certo": "b",
       "exp": "A temperatura pode ter tirado a mancha."
      }
     ],
     "retornoDepois": true
    },
    {
     "id": "b",
     "titulo": "2. A turma",
     "texto": [
      "Pergunta: o novo jeito de ensinar melhora a leitura?"
     ],
     "itens": [
      {
       "id": "i3",
       "texto": "Um sorteio definiu quais alunos teriam o novo jeito.",
       "opcoes": [
        [
         "a",
         "Menor risco de grupos diferentes"
        ],
        [
         "b",
         "Maior risco de grupos diferentes"
        ]
       ],
       "certo": "a",
       "exp": "O sorteio não olha para o gosto nem para as notas de antes. Ele reduz o risco, mas não garante grupos iguais."
      },
      {
       "id": "i4",
       "texto": "Quem quis teve o novo jeito. Os outros ficaram como antes.",
       "opcoes": [
        [
         "a",
         "Menor risco de grupos diferentes"
        ],
        [
         "b",
         "Maior risco de grupos diferentes"
        ]
       ],
       "certo": "b",
       "exp": "Quem se oferece pode já gostar mais de ler."
      }
     ]
    },
    {
     "id": "c",
     "titulo": "3. Agora o seu par",
     "texto": [
      "Pense numa dúvida da cozinha ou do trabalho."
     ],
     "campos": [
      {
       "id": "par",
       "rotulo": "Escreva um teste justo e depois estrague-o mudando só um detalhe."
      }
     ]
    }
   ]
  },
  {
   "id": "u05-ap-entrevista",
   "camada": "aprofundamento",
   "tipo": "registro",
   "icone": "🎤",
   "titulo": "Uma entrevista bem feita",
   "objetivo": "Praticar o método qualitativo com perguntas abertas.",
   "objetivos": [
    "o1",
    "o3"
   ],
   "duracao": 25,
   "instrucao": "Escolha alguém que aceite conversar por dez minutos sobre como aprendeu uma profissão ou um ofício. Prepare três perguntas que não se respondam com sim ou não. Não anote dados pessoais.",
   "recurso": "Uma pessoa que aceitou participar.",
   "ferramenta": "Campo abaixo.",
   "evidencia": "As perguntas e o que surgiu.",
   "campos": [
    {
     "id": "entrevista",
     "rotulo": "Minhas três perguntas. Que tema apareceu e eu não esperava?"
    }
   ]
  },
  {
   "id": "u05-ap-idiomas",
   "camada": "aprofundamento",
   "tipo": "registro",
   "icone": "文",
   "titulo": "Experimento em três línguas",
   "objetivo": "Relacionar as palavras do experimento.",
   "objetivos": [
    "o1"
   ],
   "duracao": 10,
   "instrucao": "Copie e leia: hipótese, hypothesis, 假设 (jiǎshè); experimento, experiment, 实验 (shíyàn). Escreva uma frase curta em inglês com \"compare\". Isso não conta para o domínio da unidade.",
   "recurso": "Este texto e a área Idiomas.",
   "ferramenta": "Campo abaixo.",
   "evidencia": "Frases guardadas como originais.",
   "campos": [
    {
     "id": "frases",
     "rotulo": "Minhas frases"
    }
   ]
  },
  {
   "id": "u05-transferencia",
   "camada": "aprofundamento",
   "tipo": "registro",
   "icone": "↗",
   "titulo": "Use em outras situações",
   "objetivo": "Planejar testes em casa, no trabalho e na escola.",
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
    "Casa: o café fica melhor com água mais quente? Como provar sem saber qual é qual?",
    "Trabalho: um cartaz novo aumenta os pedidos da lanchonete? Com o que você compararia?",
    "Escola: os alunos aprendem mais em dupla? O que precisa ficar igual e o que os alunos devem saber antes?"
   ],
   "campos": [
    {
     "id": "escolhida",
     "rotulo": "Escreva qual situação você escolheu e o plano."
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
   "id": "u05-rec-papeis",
   "camada": "recuperacao",
   "tipo": "registro",
   "icone": "↺",
   "titulo": "Reforço A: muda, mede, fica igual",
   "objetivo": "Dar o papel certo a cada variável.",
   "objetivos": [
    "o2"
   ],
   "duracao": 5,
   "instrucao": "Pergunta: \"bola mais cheia quica mais alto?\" Escreva o que muda, o que se mede e três coisas que ficam iguais.",
   "recurso": "Papel ou este campo.",
   "ferramenta": "Campo abaixo.",
   "evidencia": "Sua resposta, guardada como original.",
   "campos": [
    {
     "id": "papeis",
     "rotulo": "Os papéis, um por linha"
    }
   ],
   "aparecequando": "erros:u05-classificar"
  },
  {
   "id": "u05-rec-pergunta",
   "camada": "recuperacao",
   "tipo": "registro",
   "icone": "↺",
   "titulo": "Reforço B: da curiosidade à pergunta",
   "objetivo": "Escrever uma pergunta investigável.",
   "objetivos": [
    "o1"
   ],
   "duracao": 5,
   "instrucao": "Pegue \"meu celular descarrega rápido\". Transforme em pergunta com duas situações e uma medida.",
   "recurso": "Papel ou este campo.",
   "ferramenta": "Campo abaixo.",
   "evidencia": "Sua resposta, guardada como original.",
   "campos": [
    {
     "id": "pergunta",
     "rotulo": "Minha pergunta"
    }
   ]
  },
  {
   "id": "u05-rec-controle",
   "camada": "recuperacao",
   "tipo": "registro",
   "icone": "↺",
   "titulo": "Reforço C: para que serve o controle",
   "objetivo": "Explicar a falta que ele faz.",
   "objetivos": [
    "o2"
   ],
   "duracao": 5,
   "instrucao": "Vinte pessoas usaram um creme e a pele de 15 melhorou no inverno. Diga o que um grupo sem o creme mostraria.",
   "recurso": "Papel ou este campo.",
   "ferramenta": "Campo abaixo.",
   "evidencia": "Sua resposta, guardada como original.",
   "campos": [
    {
     "id": "controle",
     "rotulo": "Minha explicação"
    }
   ]
  },
  {
   "id": "u05-rec-etica",
   "camada": "recuperacao",
   "tipo": "registro",
   "icone": "↺",
   "titulo": "Reforço D: antes de testar com pessoas",
   "objetivo": "Listar o que a pessoa precisa saber.",
   "objetivos": [
    "o3"
   ],
   "duracao": 5,
   "instrucao": "Você quer medir em quanto tempo colegas resolvem um quebra-cabeça. Escreva o convite em três frases, com o direito de parar.",
   "recurso": "Papel ou este campo.",
   "ferramenta": "Campo abaixo.",
   "evidencia": "Sua resposta, guardada como original.",
   "campos": [
    {
     "id": "convite",
     "rotulo": "Meu convite"
    }
   ]
  }
 ],
 "termos": {
  "pergunta investigável": "É uma pergunta que dá para responder com informações que conseguimos obter, por medida ou por relatos.",
  "hipótese": "Hipótese é uma resposta provisória que podemos testar.",
  "previsão": "Previsão é o que você espera observar se a hipótese estiver certa.",
  "variável": "Variável é algo que pode mudar, como a luz, a água ou o número de folhas.",
  "você muda": "É o que você varia de propósito. Também se chama variável independente.",
  "você mede": "É o resultado que você observa. Também se chama variável dependente.",
  "fica igual": "É o que poderia mexer no resultado e, por isso, não pode variar.",
  "controlar": "Controlar é manter igual tudo o que não é a sua pergunta.",
  "grupo de controle": "É o grupo que passa por tudo igual, menos pelo que está sendo testado.",
  "repetição": "É ter vários casos em cada grupo, para o acaso pesar menos.",
  "sorteio": "É deixar o acaso decidir quem fica em cada grupo.",
  "método quantitativo": "É o que trabalha com medidas e contagens.",
  "método qualitativo": "É o que busca sentidos e experiências, com entrevistas e observação.",
  "ética": "Aqui, ética é cuidar para que a pesquisa respeite as pessoas e os animais.",
  "consentimento": "É entender o que vai acontecer e aceitar, podendo sair quando quiser.",
  "reproduzir": "É repetir as contas com os mesmos dados.",
  "replicar": "É fazer o estudo de novo, com dados novos."
 },
 "sondagem": {
  "um": {
   "texto": "Você quer saber se a pilha cara dura mais. Qual teste compara melhor?",
   "opcoes": [
    [
     "a",
     "Pilha cara na lanterna e barata no rádio"
    ],
    [
     "b",
     "Lanternas iguais, uma com cada pilha"
    ],
    [
     "c",
     "Pilha cara hoje e anotar quanto ela dura"
    ]
   ],
   "certo": "b",
   "exp": "Com lanternas iguais, a pilha é o que muda. Rádio e lanterna gastam de jeitos diferentes."
  },
  "dois": {
   "texto": "Alunos que escolheram o clube de xadrez têm notas melhores. O que falta para dizer que o xadrez melhora as notas?",
   "opcoes": [
    [
     "a",
     "Mais partidas de xadrez para cada aluno"
    ],
    [
     "b",
     "Um professor que também jogue xadrez"
    ],
    [
     "c",
     "Grupos parecidos antes de o clube começar"
    ]
   ],
   "certo": "c",
   "exp": "Quem escolhe o clube pode já ter notas melhores. Sorteio ou notas de antes ajudariam a separar."
  }
 }
}
/* PERCURSO-FIM */
);
