// Percurso interativo de M01.U07 — PILOTO v1 (24/12/2026). Texto em teste: espera o aceite do Flavio.
// Segue o modelo de M01.U01 v3.2 e o Currículo, as Metodologias e o Guia v1.4. Fontes e limites: docs/universidade/m01u02-u08-pareceres.md.
// O guia reservado do avaliador NÃO entra no app. Formato e regras: conteudo/percursos/LEIA-ME.md.
// O bloco entre PERCURSO-INICIO e PERCURSO-FIM precisa ser JSON.
(window.UP_PERCURSOS = window.UP_PERCURSOS || []).push(
/* PERCURSO-INICIO */
{
 "codigo": "M01.U07",
 "versao": 1,
 "rotulo": "v1",
 "estado": "piloto",
 "atualizado": "2026-12-24",
 "titulo": "História do conhecimento",
 "fonte": "Escrita pelo Claude em 24/12/2026 a partir do Currículo, das Metodologias e do Guia v1.4, no modelo de M01.U01 v3.2. Espera o aceite do Flavio.",
 "aviso": "Modo de teste • Seu progresso fica separado.",
 "pergunta": "Como o conhecimento é guardado, circula e muda entre os povos?",
 "metaDominio": "D3",
 "objetivos": [
  {
   "id": "o1",
   "texto": "Comparar os modos de guardar e transmitir o saber: fala, prática, escrita e instituições.",
   "meta": "D3",
   "criterio": "Num caso novo, diz como o saber foi guardado, o que esse meio conserva e o que ele pode perder.",
   "critico": "Dizer que povos sem escrita não tinham conhecimento, ou que o oral é sempre melhor.",
   "aplicar": "Dê um saber prático e pergunte como guardá-lo por cem anos."
  },
  {
   "id": "o2",
   "texto": "Ler uma fonte histórica: quem fez, quando, para quem e o que não aparece.",
   "meta": "D3",
   "criterio": "Diante de uma fonte nova, diz se é da época ou posterior, o que ela apoia e que silêncio ela tem.",
   "critico": "Tratar uma fonte antiga como verdade completa, ou o silêncio dela como prova de que algo não existiu.",
   "aplicar": "Dê uma fonte com um silêncio importante. Não avise que falta alguém."
  },
  {
   "id": "o3",
   "texto": "Explicar a circulação das ideias e dar crédito com justiça, sem culpar nem idealizar o passado.",
   "meta": "D3",
   "criterio": "Conta o caminho de uma ideia por mais de um povo, corrige uma frase do tipo \"fulano inventou\" e julga com o que se sabia na época.",
   "critico": "Dar a um só herói uma obra de muitos, ou aceitar um saber sem exame só porque é antigo.",
   "aplicar": "Dê uma frase que atribui uma criação antiga a uma pessoa só, com pistas de que havia outras."
  }
 ],
 "comoEstudar": "Dê um palpite antes de ler a explicação. Diante de cada história, pergunte quem está contando. Se mudar de ideia, escreva a correção: a primeira resposta continua guardada. Você pode dividir a unidade em duas sessões.",
 "revisoesTarefas": [
  {
   "dias": 1,
   "tarefa": "Sem olhar a aula: conte como os números indianos passaram por Bagdá e chegaram à Europa. Depois dê um exemplo de zero que não faz parte desse caminho."
  },
  {
   "dias": 7,
   "tarefa": "Um diário de 1870 diz: \"os empregados da casa estão contentes\". Quem escreveu foi a dona da casa.\n1. É fonte primária ou secundária?\n2. O que ela mostra bem? O que ela não consegue mostrar?\n3. Que outra fonte você procuraria?"
  },
  {
   "dias": 30,
   "tarefa": "Um site diz: \"um médico europeu descobriu, no século XVII, que a casca de uma árvore dos Andes cura febres\".\n1. Que dúvidas essa frase levanta?\n2. O que você espera encontrar ao pesquisar quem já vivia ali?",
   "depois": "Suponha que você ache dois documentos. Um padre escreveu, na época, que moradores locais lhe mostraram a casca. Um livro de hoje diz que não se sabe quem usou primeiro.\n1. Como você reescreveria a frase do site?\n2. O que continua sem resposta?"
  },
  {
   "dias": 90,
   "tarefa": "Planeje uma pequena exposição, com três objetos, sobre um saber da sua região. O que cada objeto mostra? Quem recebe o crédito? O que você diria sobre o que não se sabe?"
  }
 ],
 "passos": [
  {
   "id": "u07-comeco",
   "camada": "principal",
   "tipo": "registro",
   "icone": "🏺",
   "titulo": "Observe: quem inventou isto?",
   "objetivo": "Notar que uma ideia pode ter muitos autores e um longo caminho.",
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
     "titulo": "A raiz venenosa",
     "texto": [
      "A mandioca-brava tem uma substância tóxica. Comida crua, pode matar.",
      "Muito antes dos europeus chegarem, povos indígenas já a transformavam em farinha: ralavam, espremiam e torravam.",
      "Esse saber não estava num livro. Ainda sem explicação: ele conta como conhecimento?"
     ],
     "itens": [
      {
       "id": "palpite",
       "texto": "O que você acha?",
       "opcoes": [
        [
         "a",
         "Conta"
        ],
        [
         "b",
         "Não conta"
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
       "texto": "O que essa farinha mostra sobre quem a criou?",
       "dica": "O que a pessoa precisa saber para não se envenenar?",
       "opcoes": [
        [
         "a",
         "Tiveram sorte de não comer a raiz crua"
        ],
        [
         "b",
         "Conheciam o perigo e um modo de reduzi-lo"
        ],
        [
         "c",
         "Aprenderam o preparo com os europeus"
        ]
       ],
       "certo": "b",
       "exp": "O preparo segue vários passos e foi repetido por gerações. Isso não combina com sorte, e ele já existia antes da chegada dos europeus."
      }
     ]
    },
    {
     "id": "c",
     "titulo": "Quem escreveu?",
     "texto": [
      "Os relatos escritos mais antigos sobre essa farinha no Brasil são de viajantes europeus do século XVI."
     ],
     "itens": [
      {
       "id": "i3",
       "texto": "Que cuidado isso pede de quem lê?",
       "dica": "Quem fala nesses textos? Quem não fala?",
       "opcoes": [
        [
         "a",
         "Lembrar que ouvimos só um dos lados"
        ],
        [
         "b",
         "Lembrar que os textos antigos mentem"
        ],
        [
         "c",
         "Lembrar que a farinha surgiu nessa data"
        ]
       ],
       "certo": "a",
       "exp": "O texto registra que alguém descreveu a farinha naquela época. Para saber se o autor viu o preparo, procure como ele diz que soube. A data do texto não é a data da invenção, e a voz indígena chega por meio de outro."
      }
     ]
    }
   ]
  },
  {
   "id": "u07-aula",
   "camada": "principal",
   "tipo": "registro",
   "icone": "📖",
   "titulo": "Aprenda: como o saber viaja no tempo",
   "objetivo": "Entender como o conhecimento é guardado, circula, muda e recebe crédito.",
   "objetivos": [
    "o1",
    "o2",
    "o3"
   ],
   "duracao": 23,
   "instrucao": "São seis partes curtas. Primeiro só toques, depois você explica com suas palavras. Se quiser, pare no meio e volte depois.",
   "recurso": "Texto do aplicativo. Funciona sem internet.",
   "ferramenta": "Seus toques e duas respostas curtas.",
   "evidencia": "Respostas guardadas do jeito que você escreveu.",
   "blocos": [
    {
     "id": "a",
     "titulo": "1. Guardar sem escrever",
     "texto": [
      "Na **transmissão oral**, o saber passa por histórias, cantos, conversas e pela prática ao lado de quem sabe.",
      "Navegadores do Pacífico cruzavam o oceano sem instrumentos. Usavam estrelas, ondas, nuvens e aves.",
      "Em 1976, a canoa Hokule'a foi do Havaí ao Taiti guiada assim por Mau Piailug, que aprendeu com os mais velhos."
     ],
     "itens": [
      {
       "id": "i1",
       "texto": "O que a viagem de 1976 ajuda a mostrar?",
       "dica": "Separe o que é possível do que aconteceu há séculos.",
       "opcoes": [
        [
         "a",
         "Que essa rota era muito usada no passado"
        ],
        [
         "b",
         "Que a travessia é possível com esse saber"
        ],
        [
         "c",
         "Que os antigos usavam os mesmos sinais ali"
        ]
       ],
       "certo": "b",
       "exp": "Ela mostrou que o método funciona. Sozinha, não prova quais viagens foram feitas há séculos; para isso há outras evidências."
      }
     ],
     "contraste": {
      "ideia": "transmissão oral",
      "sim": "\"Minha avó me ensinou a benzer cantando.\"",
      "nao": "\"Li a letra num livro da biblioteca.\"",
      "porque": "No segundo caso, a memória foi guardada no papel."
     }
    },
    {
     "id": "b",
     "titulo": "2. O que a escrita muda",
     "texto": [
      "Os primeiros sistemas de escrita ajudaram a registrar contas, bens e leis. Com o tempo, guardaram também histórias e ciência.",
      "A escrita leva o saber a quem está longe. Mas ela se perde, queima, é copiada com erro e depende de quem sabe ler.",
      "A fala se adapta a quem ouve, mas pode mudar sem ninguém notar. Cada meio guarda umas coisas e perde outras."
     ],
     "itens": [
      {
       "id": "i2",
       "texto": "Uma receita traz nome, ingredientes e quantidades. Para assar, diz apenas \"até ficar no ponto\". O que ainda falta ensinar?",
       "dica": "O que a avó mostraria com o dedo na massa?",
       "opcoes": [
        [
         "a",
         "Como reconhecer a hora de tirar do forno"
        ],
        [
         "b",
         "Quais ingredientes entram na massa do bolo"
        ],
        [
         "c",
         "Que quantidade usar de cada ingrediente"
        ]
       ],
       "certo": "a",
       "exp": "O papel guardou as palavras. O olhar e o toque se aprendem fazendo, como você viu na unidade 2."
      }
     ],
     "campos": [
      {
       "id": "meio",
       "rotulo": "Pense em algo que você aprendeu vendo alguém fazer. O que se perderia se fosse só escrito?",
       "exemplo": "Aprendi a trocar o pneu vendo meu tio. No papel caberiam os passos, mas não a força certa no parafuso."
      }
     ]
    },
    {
     "id": "c",
     "titulo": "3. Ler uma fonte antiga",
     "texto": [
      "Uma **fonte primária** vem da época ou de quem viveu o fato: carta, objeto, foto, diário. Uma **fonte secundária** estuda isso depois.",
      "A fonte da época não é sempre mais verdadeira. Quem escreveu também tinha interesses e limites.",
      "Pergunte: quem fez? Quando? Para quem? O que não aparece?"
     ],
     "itens": [
      {
       "id": "i3",
       "texto": "Você estuda uma enchente de 1920. Qual é a fonte primária?",
       "dica": "Qual delas nasceu junto com o acontecimento?",
       "opcoes": [
        [
         "a",
         "Um livro de 2015 sobre as enchentes"
        ],
        [
         "b",
         "Um filme recente que imagina a enchente"
        ],
        [
         "c",
         "Uma carta de moradora escrita em 1920"
        ]
       ],
       "certo": "c",
       "exp": "A carta é da época. O livro pode ter mais informações que ela, porque compara muitas fontes."
      }
     ],
     "contraste": {
      "ideia": "fonte primária",
      "sim": "\"A lista de compras de um navio de 1750.\"",
      "nao": "\"Um artigo de hoje sobre navios de 1750.\"",
      "porque": "A lista foi feita na época. O artigo a estuda depois."
     }
    },
    {
     "id": "d",
     "titulo": "4. As ideias viajam",
     "texto": [
      "O zero é um bom exemplo. Na Babilônia, já se marcava o lugar vazio num número. Os maias também usaram um sinal para o zero.",
      "No século VII, na Índia, Brahmagupta escreveu regras para fazer contas com ele. Em Bagdá, al-Khwarizmi explicou os números indianos.",
      "Por volta de 1200, Fibonacci os apresentou a leitores da Europa. Essa troca entre povos é a **circulação** do conhecimento."
     ],
     "itens": [
      {
       "id": "i4",
       "texto": "\"Fibonacci inventou o zero.\" Qual correção é a melhor?",
       "dica": "Onde Fibonacci entra nesse caminho?",
       "opcoes": [
        [
         "a",
         "Ele ajudou a divulgar o que já existia"
        ],
        [
         "b",
         "Ele copiou o zero direto da Babilônia"
        ],
        [
         "c",
         "Ele criou as regras para contar com zero"
        ]
       ],
       "certo": "a",
       "exp": "Divulgar também é importante. Mas as regras já estavam escritas na Índia séculos antes."
      }
     ],
     "contraste": {
      "ideia": "circulação",
      "sim": "\"Uma ideia passou de um povo a outro e mudou.\"",
      "nao": "\"Dois povos tiveram a mesma ideia sem contato.\"",
      "porque": "O zero maia surgiu longe dos outros. Nem toda semelhança vem de uma viagem."
     }
    },
    {
     "id": "e",
     "titulo": "5. Revoluções e instituições",
     "texto": [
      "Em 1543, Copérnico publicou a ideia de que a Terra gira em torno do Sol. Em 1610, Galileu publicou o que viu com o telescópio, como luas em volta de Júpiter.",
      "Mudanças grandes assim são chamadas de **revoluções científicas**. Elas levaram décadas e muitas mãos: quem fez lentes, tabelas, traduções e críticas.",
      "Escolas, bibliotecas, universidades e academias são **instituições**. Elas guardam, ensinam e escolhem o que é aceito. Também já deixaram muita gente de fora."
     ],
     "itens": [
      {
       "id": "i5",
       "texto": "\"Galileu mudou tudo sozinho.\" Qual fato mais enfraquece a palavra \"sozinho\"?",
       "dica": "Qual deles mostra o trabalho de outras pessoas?",
       "opcoes": [
        [
         "a",
         "Ele anotou o que viu com os próprios olhos"
        ],
        [
         "b",
         "Ele usou ideias e ferramentas de outros"
        ],
        [
         "c",
         "Ele publicou suas observações em 1610"
        ]
       ],
       "certo": "b",
       "exp": "O telescópio e a ideia de Copérnico vieram antes dele. Isso não diminui o que ele fez."
      }
     ]
    },
    {
     "id": "f",
     "titulo": "6. Saber de quem? Crédito para quem?",
     "texto": [
      "**Saberes tradicionais** são conhecimentos criados e cuidados por uma comunidade. Eles mudam com o tempo, como a ciência.",
      "Eles merecem as mesmas perguntas: como se soube? Funciona em que condições? Nem tudo que é antigo está certo, e nem tudo que não foi publicado está errado.",
      "Também merecem **crédito**. Se uma empresa usa um saber da floresta, a comunidade que o criou deve ser ouvida e reconhecida."
     ],
     "itens": [
      {
       "id": "i6",
       "texto": "Uma planta usada por um povo indígena vai ser estudada em laboratório. Qual atitude é a mais justa?",
       "dica": "Pense no crédito e no teste, sem largar nenhum dos dois.",
       "opcoes": [
        [
         "a",
         "Combinar com o povo, dar crédito e testar"
        ],
        [
         "b",
         "Testar primeiro e contar ao povo se der certo"
        ],
        [
         "c",
         "Aceitar o uso sem teste, por ser tradicional"
        ]
       ],
       "certo": "a",
       "exp": "Respeitar inclui pedir, reconhecer e também investigar com cuidado o que funciona e o que faz mal."
      }
     ],
     "campos": [
      {
       "id": "credito",
       "rotulo": "Conte um saber da sua família ou da sua região. Quem deveria receber o crédito? Como você conferiria se ele funciona?",
       "exemplo": "Minha avó guarda o feijão com folhas de louro para não dar caruncho. O crédito é dela e de quem a ensinou. Eu guardaria dois potes iguais, um com louro e um sem, e olharia depois de três meses."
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
        "Transmissão oral",
        "O saber passa pela fala e pela prática",
        "Navegadores do Pacífico"
       ],
       [
        "Fonte primária",
        "Vem da época ou de quem viveu",
        "Carta de 1920"
       ],
       [
        "Fonte secundária",
        "Estuda o fato depois",
        "Livro de 2015"
       ],
       [
        "Circulação",
        "Ideias passam de um povo a outro e mudam",
        "O caminho do zero"
       ],
       [
        "Revolução científica",
        "Mudança grande no modo de explicar",
        "A Terra gira em torno do Sol"
       ],
       [
        "Instituição",
        "Lugar ou grupo que guarda e ensina",
        "Universidade, academia"
       ],
       [
        "Saber tradicional",
        "Criado e cuidado por uma comunidade",
        "Farinha de mandioca"
       ],
       [
        "Anacronismo",
        "Julgar o passado com ideias que ainda não existiam",
        "\"Por que não usaram vacina em 1500?\""
       ]
      ]
     }
    },
    {
     "id": "linha",
     "titulo": "Mais a fundo: uma linha do tempo",
     "texto": [
      "Uma linha do tempo escolhe o que mostrar. Esta ainda mostra pouco da África, da América e das mulheres. Que linha você acrescentaria?"
     ],
     "tabela": {
      "cab": [
       "Quando",
       "O que aconteceu"
      ],
      "linhas": [
       [
        "c. 400 a.C.",
        "Na Babilônia, um sinal marca o lugar vazio nos números"
       ],
       [
        "Século VII",
        "Na Índia, Brahmagupta escreve regras para o zero"
       ],
       [
        "Até 665",
        "Os maias já usavam um sinal para o zero, em seu sistema de base 20"
       ],
       [
        "Século IX",
        "Em Bagdá, al-Khwarizmi explica os números indianos"
       ],
       [
        "c. 1200",
        "Fibonacci apresenta esses números a leitores europeus"
       ],
       [
        "1247",
        "Na China, Qin Jiushao usa um círculo para o zero"
       ],
       [
        "1543",
        "Copérnico publica a ideia da Terra em movimento"
       ],
       [
        "Século XVI",
        "Viajantes europeus descrevem a farinha de mandioca indígena"
       ],
       [
        "1610",
        "Galileu publica observações com o telescópio"
       ],
       [
        "Século XVIII",
        "Em Minas Gerais, africanos e africanas escravizados usam técnicas próprias para achar e separar o ouro"
       ],
       [
        "1976",
        "A Hokule'a navega do Havaí ao Taiti sem instrumentos"
       ]
      ]
     }
    },
    {
     "id": "filosofias",
     "titulo": "Mais a fundo: perguntas antigas em muitos lugares",
     "texto": [
      "Entre os séculos VI e III a.C., pensadores da Grécia, da Índia e da China escreveram ou inspiraram textos sobre como viver, como argumentar e do que o mundo é feito.",
      "Na Grécia, Aristóteles classificou seres vivos e formas de argumento. Na China, textos ligados a Confúcio trataram da vida em comum. Na Índia, escolas budistas, jainistas e bramânicas debateram o que é conhecer.",
      "Dizer que a filosofia nasceu num lugar só depende do que chamamos de filosofia.",
      "Esta parte é um resumo de conhecimento geral, sem fonte conferida uma a uma."
     ]
    },
    {
     "id": "bagda",
     "titulo": "Mais a fundo: traduzir também é criar",
     "texto": [
      "Em Bagdá, a partir do século VIII, estudiosos traduziram para o árabe textos gregos, persas e indianos. Eles também corrigiram e ampliaram esses textos.",
      "Mais tarde, muitos foram traduzidos do árabe para o latim, em cidades como Toledo.",
      "A palavra algoritmo vem do nome de al-Khwarizmi. A palavra álgebra vem do título de um livro dele.",
      "Quem traduz precisa escolher palavras para ideias novas. Por isso, a tradução também muda o conhecimento."
     ]
    }
   ],
   "pistas": [
    "Para cada saber, pergunte: como ele foi guardado e quem pôde aprender?",
    "Para cada texto antigo, pergunte quem não aparece nele.",
    "\"Primeiro a publicar\" e \"primeiro a saber\" podem ser pessoas diferentes."
   ]
  },
  {
   "id": "u07-classificar",
   "camada": "principal",
   "tipo": "classificar",
   "icone": "✎",
   "titulo": "Diferencie: que fonte é esta?",
   "objetivo": "Reconhecer fontes primárias e secundárias e o que cada uma mostra.",
   "objetivos": [
    "o2"
   ],
   "duracao": 9,
   "instrucao": "Você estuda a vida numa fazenda de café por volta de 1880. Toque em \"Primária\" se a fonte vem da época ou de quem viveu. Toque em \"Secundária\" se ela estuda a época depois.",
   "recurso": "Seis fontes imaginadas e dois desafios.",
   "ferramenta": "Seus toques e uma frase sua.",
   "evidencia": "A primeira escolha de cada fonte e a sua justificativa.",
   "opcoes": [
    [
     "primaria",
     "Primária"
    ],
    [
     "secundaria",
     "Secundária"
    ]
   ],
   "itens": [
    {
     "id": "g1",
     "texto": "1. O caderno de contas da fazenda, de 1882.",
     "certo": "primaria",
     "exp": "Foi feito na época, para controlar o dinheiro. Mostra o que alguém da fazenda decidiu anotar."
    },
    {
     "id": "g2",
     "texto": "2. Um livro escolar de 2020 com fotos antigas.",
     "certo": "secundaria",
     "exp": "As fotos são da época. O livro, que escolhe e explica as fotos, é de hoje."
    },
    {
     "id": "g3",
     "texto": "3. Uma tese de 1995 baseada em 200 cartas.",
     "certo": "secundaria",
     "exp": "Ela estuda as cartas depois. Pode saber mais que cada carta sozinha."
    },
    {
     "id": "g4",
     "texto": "4. Uma enxada achada na terra da fazenda, da mesma época.",
     "certo": "primaria",
     "exp": "Objetos também são fontes. A marca do uso conta algo sobre o trabalho."
    },
    {
     "id": "g5",
     "texto": "5. A gravação de uma senhora que trabalhou ali quando criança, feita aos 90 anos.",
     "certo": "primaria",
     "exp": "Ela viveu o fato. A gravação é posterior, então a memória pode ter mudado."
    },
    {
     "id": "g6",
     "texto": "6. Um vídeo da internet que resume a vida nas fazendas.",
     "certo": "secundaria",
     "exp": "Foi feito depois, a partir de outras fontes. Vale perguntar quais."
    },
    {
     "id": "m1",
     "texto": "O caderno de 1882 não cita as pessoas escravizadas que trabalhavam ali. O que concluir?",
     "dica": "A escravidão só acabou no Brasil em 1888. Para que servia um caderno de contas?",
     "depois": true,
     "opcoes": [
      [
       "a",
       "Não havia pessoas escravizadas na fazenda"
      ],
      [
       "b",
       "O caderno é falso e deve ser jogado fora"
      ],
      [
       "c",
       "A ausência pode vir da finalidade do caderno"
      ]
     ],
     "certo": "c",
     "exp": "A falta de registro não prova que não havia. Pergunte quem escrevia, o que anotava e para quê. Outras fontes podem mostrar o resto."
    },
    {
     "id": "m2",
     "texto": "\"Quem dizia que a Terra ficava parada era incapaz. Já devia conhecer as medidas de hoje.\" Qual é o erro dessa frase?",
     "dica": "Essas medidas existiam naquela época?",
     "depois": true,
     "opcoes": [
      [
       "a",
       "Diz que as medidas de hoje estão erradas"
      ],
      [
       "b",
       "Usa o céu para provar que a Terra para"
      ],
      [
       "c",
       "Exige do passado dados que não existiam"
      ]
     ],
     "certo": "c",
     "exp": "O céu visto daqui parece girar, e as medidas boas vieram depois. Era preciso medir melhor e pensar diferente para mudar."
    }
   ],
   "depois": "Toda fonte mostra algo e esconde algo. Por isso, compare mais de uma.",
   "camposDepois": [
    {
     "id": "justifique",
     "rotulo": "Carta inventada, de 1882. O administrador escreve ao dono da fazenda: \"A colheita terminou no prazo\". Quem escreveu, quando e para quem? O que ela mostra? De quem falta ouvir a versão?",
     "exemplo": "O administrador escreveu, em 1882, para o dono. Ela mostra o que ele quis informar sobre a colheita. Ele tinha interesse em parecer eficiente. Falta ouvir quem colheu: em que condições e com que descanso."
    }
   ],
   "pistas": [
    "Pergunte quando a fonte foi feita e por quem.",
    "Um livro novo pode mostrar uma foto velha. Olhe o que está sendo classificado."
   ]
  },
  {
   "id": "u07-fontes",
   "camada": "principal",
   "tipo": "fontes",
   "icone": "📜",
   "titulo": "Compare: duas versões da mesma história",
   "objetivo": "Comparar uma versão curta com uma que mostra o caminho.",
   "objetivos": [
    "o2",
    "o3"
   ],
   "duracao": 15,
   "instrucao": "Versão curta: \"A farinha de mandioca foi inventada pelos portugueses para alimentar os navios\". Escreva o que você perguntaria. Depois leia \"Para consultar\" ou o documento da Embrapa.",
   "recurso": "O resumo da etapa. Funciona sem internet.",
   "ferramenta": "Os campos abaixo.",
   "evidencia": "Suas perguntas e a versão corrigida.",
   "posicaoMateriais": 2,
   "campos": [
    {
     "id": "perguntas",
     "rotulo": "Que duas perguntas você faria a quem contou a versão curta?"
    },
    {
     "id": "versao",
     "rotulo": "Escreva uma versão melhor, em até três frases, dizendo de onde vem a informação.",
     "exemplo": "Povos indígenas já faziam farinha antes de os portugueses chegarem, segundo um documento da Embrapa. Viajantes do século XVI deixaram descrições do preparo. Os portugueses passaram a usá-la também."
    }
   ],
   "consulta": [
    {
     "id": "farinha",
     "titulo": "O que diz um documento da Embrapa",
     "texto": [
      "Em 2025, a Embrapa Amazônia Oriental publicou um estudo sobre a história da farinha. Ele reúne relatos de viajantes do século XVI, como Hans Staden, Jean de Léry e Gandavo.",
      "Staden conta que a raiz era ralada numa pedra, espremida num tubo trançado de palmeira, o tipiti, e torrada numa vasilha de barro.",
      "Os autores concluem que a farinha já era feita pelos indígenas e não foi invenção dos portugueses.",
      "Note: o estudo é uma fonte secundária. Os relatos de Staden e Léry são da época, escritos por europeus. Um relato também pode repetir outro.",
      "Use este texto como documento de história. Não prepare mandioca-brava com estas informações."
     ]
    }
   ],
   "materiais": [
    {
     "funcao": "Documento da Embrapa sobre a farinha como tecnologia indígena.",
     "minutos": "20",
     "extensao": "Conferência de 24/12/2026: título, autoria, ano, relatos do preparo e conclusão (p. 19).",
     "roteiro": {
      "antes": "Quem são as testemunhas citadas? De que lado elas estavam?",
      "durante": "Leia a parte dos relatos de viajantes. Anote as etapas do preparo.",
      "depois": "Que partes do preparo o relato descreve? O que ele não permite concluir sobre a segurança da farinha?"
     },
     "tipo": "Livro",
     "titulo": "Farinha de mandioca: a tecnologia que os indígenas desenvolveram para a humanidade",
     "autoria": "Raimundo Nonato Brabo Alves, Alfredo Homma e Moisés Modesto Junior (Embrapa)",
     "ano": "2025",
     "link": "https://www.infoteca.cnptia.embrapa.br/infoteca/bitstream/doc/1175171/1/farinhademandioca-do499.pdf",
     "acesso": "Acesso livre",
     "verificacao": "V2",
     "opcional": true,
     "trecho": "A parte dos relatos de viajantes e a conclusão, na página 19."
    },
    {
     "funcao": "A história do zero, em inglês, da Universidade de St Andrews.",
     "minutos": "15",
     "extensao": "Conferência de 24/12/2026: fatos e datas usados na linha do tempo. A página é de 2000.",
     "roteiro": {
      "antes": "Você acha que o zero apareceu uma vez só?",
      "durante": "Marque cada povo citado.",
      "depois": "Por que foi difícil tratar o zero como número?"
     },
     "tipo": "Artigo",
     "titulo": "A history of Zero",
     "autoria": "J. J. O'Connor e E. F. Robertson (MacTutor)",
     "ano": "2000",
     "link": "https://mathshistory.st-andrews.ac.uk/HistTopics/Zero/",
     "acesso": "Acesso livre",
     "verificacao": "V2",
     "opcional": true
    }
   ],
   "pistas": [
    "Pergunte \"como você sabe?\" e \"quem já fazia isso antes?\".",
    "Dizer a origem da informação deixa a sua versão mais forte."
   ]
  },
  {
   "id": "u07-laboratorio",
   "camada": "principal",
   "tipo": "laboratorio",
   "icone": "🔬",
   "titulo": "Investigue: o saber que viaja",
   "objetivo": "Testar o que se perde quando um saber passa só por palavras.",
   "objetivos": [
    "o1",
    "o3"
   ],
   "duracao": 30,
   "instrucao": "Você vai ensinar a mesma dobradura de dois modos: só com palavras e mostrando. Se estiver sem ninguém, grave a sua voz e tente seguir as instruções amanhã.",
   "recurso": "Folhas de papel e uma ou duas pessoas que aceitem participar.",
   "ferramenta": "Os campos abaixo.",
   "evidencia": "As instruções, o que saiu de cada modo e a conclusão.",
   "origem": "criar",
   "semIA": "Funciona sem internet e sem IA.",
   "adiavel": true,
   "blocos": [
    {
     "id": "a",
     "titulo": "1. Escolha e escreva",
     "texto": [
      "Escolha uma dobradura simples, como um barco ou um avião. Escreva as instruções só com palavras, sem desenho."
     ],
     "campos": [
      {
       "id": "instrucoes",
       "rotulo": "Minhas instruções. Em que passo acho que alguém vai errar?"
      }
     ]
    },
    {
     "id": "b",
     "titulo": "2. Só palavras",
     "texto": [
      "Leia as instruções para a pessoa. Não mostre nada nem corrija."
     ],
     "itens": [
      {
       "id": "mesma",
       "texto": "Depois você vai ensinar mostrando. Por que é melhor usar outra pessoa nessa segunda vez?",
       "dica": "O que a primeira pessoa já leva para a segunda tentativa?",
       "opcoes": [
        [
         "a",
         "A primeira já aprendeu um pouco ao tentar"
        ],
        [
         "b",
         "A primeira pode não gostar de dobraduras"
        ],
        [
         "c",
         "A segunda vai entender melhor as palavras"
        ]
       ],
       "certo": "a",
       "exp": "Se a mesma pessoa acerta na segunda vez, pode ser pela prática, e não pelo modo de ensinar."
      }
     ],
     "campos": [
      {
       "id": "palavras",
       "rotulo": "O que saiu? Onde a pessoa travou?"
      }
     ]
    },
    {
     "id": "c",
     "titulo": "3. Mostrando",
     "texto": [
      "Agora ensine a mesma dobradura fazendo junto. Outra pessoa é melhor; se for a mesma, anote isso."
     ],
     "campos": [
      {
       "id": "mostrando",
       "rotulo": "O que saiu desta vez? O que o gesto disse que as palavras não disseram?"
      }
     ]
    },
    {
     "id": "d",
     "titulo": "4. Pense no tempo",
     "texto": [
      "Imagine que esse saber precise durar cem anos."
     ],
     "campos": [
      {
       "id": "cem-anos",
       "rotulo": "Como uma escola ou biblioteca guardaria essa dobradura por cem anos? O que precisaria ser ensinado na prática? Se você fez sem outra pessoa, diga o que sua memória pode ter completado."
      }
     ]
    }
   ],
   "modelo": "Um jeito possível de responder. Escrevi oito passos para um barco. Só com palavras, a pessoa parou no passo 5, porque \"abra o fundo\" não dizia para que lado. Mostrando, outra pessoa terminou em dois minutos. Limite: foram só duas pessoas, e a segunda pode ter mais jeito. Para cem anos, a biblioteca guardaria desenho e texto, e a escola teria uma turma que ensina a cada ano. O papel guarda os passos, e a turma guarda o gesto.",
   "pistas": [
    "Escreva como se a pessoa nunca tivesse visto uma dobradura.",
    "Anote as palavras que não funcionaram. Elas mostram onde estava o saber prático."
   ]
  },
  {
   "id": "u07-sintese",
   "camada": "principal",
   "tipo": "registro",
   "icone": "✍",
   "titulo": "Defenda sua ideia",
   "objetivo": "Contar a história de um saber com justiça e com fontes.",
   "objetivos": [
    "o1",
    "o2",
    "o3"
   ],
   "duracao": 16,
   "instrucao": "Volte à farinha e ao que você testou. Escreva como se explicasse a um amigo.",
   "recurso": "Seus registros e sua memória.",
   "ferramenta": "Os campos abaixo.",
   "evidencia": "Seu texto, guardado do jeito que você escreveu.",
   "relembrar": [
    {
     "rotulo": "Meu palpite sobre a farinha",
     "de": "u07-comeco:palpite"
    },
    {
     "rotulo": "O saber da minha família ou região",
     "de": "u07-aula:credito"
    },
    {
     "rotulo": "O que o gesto disse",
     "de": "u07-laboratorio:mostrando"
    }
   ],
   "campos": [
    {
     "id": "defesa",
     "rotulo": "Um amigo diz: \"só é conhecimento o que está escrito e publicado\". Responda com dois casos desta unidade e diga um limite do saber oral.",
     "exemplo": "Povos indígenas aprenderam a transformar uma raiz tóxica em farinha sem nenhum livro. Os navegadores cruzavam o oceano olhando estrelas e ondas. O limite é que, se os mais novos param de aprender, o saber pode sumir sem deixar registro."
    },
    {
     "id": "silencio",
     "rotulo": "Pense numa história que você aprendeu na escola. Quem não aparece nela? Que fonte você procuraria?",
     "exemplo": "Na história da minha cidade só aparecem os prefeitos. Eu procuraria fotos de família e gravações com quem trabalhou na fábrica."
    },
    {
     "id": "idiomas",
     "rotulo": "Quer treinar idiomas? Escreva \"Who is missing?\" (quem está faltando?) sobre uma foto antiga.",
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
        "história",
        "history",
        "历史 (lìshǐ)"
       ],
       [
        "fonte histórica",
        "historical source",
        "史料 (shǐliào)"
       ],
       [
        "tradição",
        "tradition",
        "传统 (chuántǒng)"
       ]
      ]
     }
    }
   ],
   "pistas": [
    "Use um caso em que o saber funcionava sem estar no papel.",
    "Dizer um limite não diminui o saber. Mostra que você pensou nele com seriedade."
   ]
  },
  {
   "id": "u07-avaliacao",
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
   "id": "u07-ap-pares",
   "camada": "aprofundamento",
   "tipo": "registro",
   "icone": "🔀",
   "titulo": "O que esta fonte permite dizer?",
   "objetivo": "Ver como a data e o autor mudam o peso de uma fonte.",
   "objetivos": [
    "o2"
   ],
   "duracao": 10,
   "instrucao": "Em cada par, só um detalhe muda. Escolha o que a fonte permite.",
   "recurso": "Este texto. Funciona sem internet.",
   "ferramenta": "Seus toques e uma resposta curta.",
   "evidencia": "Suas escolhas e o seu exemplo.",
   "blocos": [
    {
     "id": "a",
     "titulo": "1. A carta",
     "texto": [
      "Você quer saber como era o preço do pão numa cidade em 1910."
     ],
     "textoDepois": [
      "A carta de 1910 também pode exagerar. Ser da época não basta."
     ],
     "itens": [
      {
       "id": "i1",
       "texto": "Uma carta de 1910 reclama do preço do pão.",
       "opcoes": [
        [
         "a",
         "Lembrança escrita bem depois"
        ],
        [
         "b",
         "Testemunho escrito na época"
        ]
       ],
       "certo": "b",
       "exp": "Foi escrita enquanto o fato acontecia."
      },
      {
       "id": "i2",
       "texto": "Quem viveu em 1910 escreve, em 1960, sobre o preço do pão.",
       "opcoes": [
        [
         "a",
         "Lembrança escrita bem depois"
        ],
        [
         "b",
         "Testemunho escrito na época"
        ]
       ],
       "certo": "a",
       "exp": "Ainda é fonte primária, porque a pessoa viveu o fato. Mas cinquenta anos podem mudar a lembrança."
      }
     ],
     "retornoDepois": true
    },
    {
     "id": "b",
     "titulo": "2. O primeiro",
     "texto": [
      "Alguém diz: \"foi a primeira escola da região\"."
     ],
     "itens": [
      {
       "id": "i3",
       "texto": "O livro comparou as datas de abertura de todas as escolas conhecidas, até as fechadas. A desta é a mais antiga.",
       "opcoes": [
        [
         "a",
         "Apoia bem a frase"
        ],
        [
         "b",
         "Não mostra que foi a primeira"
        ]
       ],
       "certo": "a",
       "exp": "Para dizer \"primeira\", é preciso comparar com as outras. Ainda pode haver uma sem registro."
      },
      {
       "id": "i4",
       "texto": "O livro traz a data de abertura dessa escola e de nenhuma outra.",
       "opcoes": [
        [
         "a",
         "Apoia bem a frase"
        ],
        [
         "b",
         "Não mostra que foi a primeira"
        ]
       ],
       "certo": "b",
       "exp": "Pode ter havido outra antes, e o livro não procurou."
      }
     ]
    },
    {
     "id": "c",
     "titulo": "3. Agora a sua",
     "texto": [
      "Pense numa frase com \"o primeiro\" ou \"o único\"."
     ],
     "campos": [
      {
       "id": "primeiro",
       "rotulo": "Que fontes seriam necessárias para apoiar essa frase?"
      }
     ]
    }
   ]
  },
  {
   "id": "u07-ap-ouvir",
   "camada": "aprofundamento",
   "tipo": "registro",
   "icone": "🎙️",
   "titulo": "Ouvir quem sabe",
   "objetivo": "Registrar um saber com respeito e crédito.",
   "objetivos": [
    "o1",
    "o3"
   ],
   "duracao": 40,
   "instrucao": "Converse com alguém mais velho sobre um saber prático. Peça licença para anotar e pergunte se a pessoa quer ser citada. Pergunte: com quem aprendeu? O que mudou? O que faz dar errado?",
   "recurso": "Uma pessoa que aceitou conversar.",
   "ferramenta": "Campo abaixo. Não escreva dados pessoais sem permissão.",
   "evidencia": "O registro do saber, com o crédito combinado.",
   "campos": [
    {
     "id": "registro",
     "rotulo": "O saber, como a pessoa aprendeu e como quer ser citada"
    }
   ]
  },
  {
   "id": "u07-ap-navegar",
   "camada": "aprofundamento",
   "tipo": "registro",
   "icone": "🧭",
   "titulo": "Navegar sem instrumentos",
   "objetivo": "Aprofundar o caso do Pacífico.",
   "objetivos": [
    "o1",
    "o2"
   ],
   "duracao": 20,
   "instrucao": "Leia, em inglês, o texto do Smithsonian \"How the Voyage of the Kon-Tiki Misled the World About Navigating the Pacific\". Procure as pistas que Mau Piailug usava. Sem internet, escreva quais sinais do céu e do vento você usaria para voltar para casa.",
   "recurso": "https://www.smithsonianmag.com (Doug Herman, 2014; consulta parcial em 24/12/2026).",
   "ferramenta": "Campo abaixo.",
   "evidencia": "As pistas e o que cada uma informa.",
   "campos": [
    {
     "id": "pistas-mar",
     "rotulo": "Três pistas e o que cada uma informa"
    }
   ]
  },
  {
   "id": "u07-transferencia",
   "camada": "aprofundamento",
   "tipo": "registro",
   "icone": "↗",
   "titulo": "Use em outras situações",
   "objetivo": "Usar as mesmas perguntas em museu, trabalho e internet.",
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
    "Museu: a placa de um objeto diz \"descoberto em 1905 por um explorador\". Quem já o conhecia? Reescreva a placa.",
    "Trabalho: a funcionária mais antiga vai se aposentar, e só ela sabe consertar a máquina. Como guardar esse saber?",
    "Internet: \"os egípcios não podiam construir as pirâmides, foram extraterrestres\". O que essa frase supõe sobre os egípcios? Que fontes você procuraria?"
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
   "id": "u07-rec-fontes",
   "camada": "recuperacao",
   "tipo": "registro",
   "icone": "↺",
   "titulo": "Reforço A: da época ou depois?",
   "objetivo": "Separar os dois tipos de fonte.",
   "objetivos": [
    "o2"
   ],
   "duracao": 5,
   "instrucao": "Sobre o dia do seu nascimento, escreva uma fonte primária e uma secundária. O que cada uma mostra?",
   "recurso": "Papel ou este campo.",
   "ferramenta": "Campo abaixo.",
   "evidencia": "Sua resposta, guardada como original.",
   "campos": [
    {
     "id": "duas",
     "rotulo": "As duas fontes"
    }
   ],
   "aparecequando": "erros:u07-classificar"
  },
  {
   "id": "u07-rec-meio",
   "camada": "recuperacao",
   "tipo": "registro",
   "icone": "↺",
   "titulo": "Reforço B: o que cada meio guarda",
   "objetivo": "Comparar fala, escrita e prática.",
   "objetivos": [
    "o1"
   ],
   "duracao": 5,
   "instrucao": "Escolha andar de bicicleta ou uma lista de telefones. Qual se guarda melhor no papel? E na prática? Por quê?",
   "recurso": "Papel ou este campo.",
   "ferramenta": "Campo abaixo.",
   "evidencia": "Sua resposta, guardada como original.",
   "campos": [
    {
     "id": "meios",
     "rotulo": "Minha comparação"
    }
   ]
  },
  {
   "id": "u07-rec-caminho",
   "camada": "recuperacao",
   "tipo": "registro",
   "icone": "↺",
   "titulo": "Reforço C: de \"inventou\" para \"participou\"",
   "objetivo": "Evitar o gênio sozinho.",
   "objetivos": [
    "o3"
   ],
   "duracao": 5,
   "instrucao": "Reescreva \"Fulano inventou o telefone celular\" lembrando quem veio antes, quem fabricou e quem usou.",
   "recurso": "Papel ou este campo.",
   "ferramenta": "Campo abaixo.",
   "evidencia": "Sua resposta, guardada como original.",
   "campos": [
    {
     "id": "frase",
     "rotulo": "Minha frase"
    }
   ]
  },
  {
   "id": "u07-rec-epoca",
   "camada": "recuperacao",
   "tipo": "registro",
   "icone": "↺",
   "titulo": "Reforço D: julgar com o que se sabia",
   "objetivo": "Evitar o anacronismo.",
   "objetivos": [
    "o2",
    "o3"
   ],
   "duracao": 5,
   "instrucao": "Daqui a cem anos, alguém vai rir de algo que hoje parece certo. Escolha um exemplo e explique por que hoje pensamos assim.",
   "recurso": "Papel ou este campo.",
   "ferramenta": "Campo abaixo.",
   "evidencia": "Sua resposta, guardada como original.",
   "campos": [
    {
     "id": "exemplo",
     "rotulo": "Meu exemplo"
    }
   ]
  }
 ],
 "termos": {
  "transmissão oral": "É passar o saber pela fala, pelo canto e pela prática, sem depender da escrita.",
  "fonte primária": "É uma fonte da época ou de quem viveu o fato.",
  "fonte secundária": "É uma fonte que estuda ou conta o fato depois, usando outras.",
  "circulação": "É a passagem de ideias entre povos. No caminho, elas podem mudar.",
  "revoluções científicas": "São mudanças grandes no modo de explicar o mundo. Costumam levar tempo e envolver muita gente.",
  "instituições": "São organizações que guardam, ensinam e avaliam o saber, como escolas e academias.",
  "saberes tradicionais": "São conhecimentos criados e cuidados por uma comunidade ao longo do tempo.",
  "crédito": "Dar crédito é dizer de quem veio a ideia e reconhecer seu trabalho.",
  "anacronismo": "É julgar o passado com ideias ou meios que ainda não existiam."
 },
 "sondagem": {
  "um": {
   "texto": "Um povo ensina a pescar levando as crianças ao rio. Como esse saber é guardado?",
   "opcoes": [
    [
     "a",
     "Nos nomes que o rio já teve"
    ],
    [
     "b",
     "No número de peixes pescados"
    ],
    [
     "c",
     "Na prática, ao lado de quem sabe"
    ]
   ],
   "certo": "c",
   "exp": "As crianças veem, tentam e são corrigidas. É assim que o saber continua."
  },
  "dois": {
   "texto": "Duas cidades distantes fazem potes parecidos. Isso prova que uma aprendeu com a outra?",
   "opcoes": [
    [
     "a",
     "Sim, porque potes parecidos têm um só autor"
    ],
    [
     "b",
     "Não, elas podem ter criado cada uma o seu"
    ],
    [
     "c",
     "Não, porque potes velhos não servem de prova"
    ]
   ],
   "certo": "b",
   "exp": "A semelhança levanta a hipótese. Falta achar sinais de contato, como barro de uma cidade na outra."
  }
 }
}
/* PERCURSO-FIM */
);
