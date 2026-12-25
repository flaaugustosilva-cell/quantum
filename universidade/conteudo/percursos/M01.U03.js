// Percurso interativo de M01.U03 — PILOTO v1 (24/12/2026). Texto em teste: espera o aceite do Flavio.
// Segue o modelo de M01.U01 v3.2 e o Currículo, as Metodologias e o Guia v1.4. Fontes e limites: docs/universidade/m01u02-u08-pareceres.md.
// O guia reservado do avaliador NÃO entra no app. Formato e regras: conteudo/percursos/LEIA-ME.md.
// O bloco entre PERCURSO-INICIO e PERCURSO-FIM precisa ser JSON.
(window.UP_PERCURSOS = window.UP_PERCURSOS || []).push(
/* PERCURSO-INICIO */
{
 "codigo": "M01.U03",
 "versao": 1,
 "rotulo": "v1",
 "estado": "piloto",
 "atualizado": "2026-12-24",
 "titulo": "Lógica e argumentação",
 "fonte": "Escrita pelo Claude em 24/12/2026 a partir do Currículo, das Metodologias e do Guia v1.4, no modelo de M01.U01 v3.2. Espera o aceite do Flavio.",
 "aviso": "Modo de teste • Seu progresso fica separado.",
 "pergunta": "Quando uma conclusão realmente sai das razões dadas?",
 "metaDominio": "D3",
 "objetivos": [
  {
   "id": "o1",
   "texto": "Identificar premissas, conclusão e premissa escondida, e diferenciar validade, solidez e verdade.",
   "meta": "D3",
   "criterio": "Num argumento novo, separa as partes e responde a duas perguntas: as premissas são verdadeiras? Se fossem, a conclusão teria de ser?",
   "critico": "Dizer que um argumento é bom só porque a conclusão é verdadeira, ou ruim só porque ela é falsa.",
   "aplicar": "Use um argumento ruim com conclusão verdadeira. Não diga que a conclusão é verdadeira."
  },
  {
   "id": "o2",
   "texto": "Testar um argumento com um contraexemplo e reconhecer falácias comuns.",
   "meta": "D3",
   "criterio": "Cria um caso com premissas verdadeiras e conclusão falsa, na mesma forma. Diante de uma falácia, explica o que falha, mesmo sem lembrar o nome.",
   "critico": "Dar como contraexemplo um caso em que uma premissa é falsa.",
   "aplicar": "Peça um contraexemplo sem explicar de novo o que é. Aceite o erro explicado sem o nome técnico."
  },
  {
   "id": "o3",
   "texto": "Construir um argumento, dizer se é dedução, indução ou abdução e responder a uma objeção com justiça.",
   "meta": "D3",
   "criterio": "Escreve premissas e conclusão, diz quanta certeza elas dão, apresenta a melhor objeção e responde ao que ela diz.",
   "critico": "Tratar uma indução ou abdução como prova certa, ou responder atacando a pessoa.",
   "aplicar": "Dê um tema novo e peça o argumento e a objeção mais forte."
  }
 ],
 "comoEstudar": "Dê um palpite antes de ler a explicação. Teste cada argumento trocando as palavras. Se mudar de ideia, escreva a correção: a primeira resposta continua guardada. Você pode dividir a unidade em duas sessões.",
 "revisoesTarefas": [
  {
   "dias": 1,
   "tarefa": "Sem olhar a aula: escreva um argumento válido com uma premissa falsa. Depois diga por que ele é válido."
  },
  {
   "dias": 7,
   "tarefa": "\"Se o alarme toca, alguém abriu a janela. O alarme não tocou. Logo, ninguém abriu a janela.\"\n1. Quais são as premissas e a conclusão?\n2. A conclusão tem de ser verdadeira se as premissas forem? Mostre com a forma ou com um caso."
  },
  {
   "dias": 30,
   "tarefa": "\"Os três restaurantes caros em que comi eram bons. Logo, restaurante caro é bom.\"\n1. É dedução, indução ou abdução?\n2. Que resultado no próximo restaurante caro enfraqueceria a conclusão? Um restaurante barato e bom enfraquece?",
   "depois": "Resultado: o quarto restaurante caro era ruim. O barato da esquina era ótimo.\n1. Qual dos dois atinge a conclusão? Por quê?\n2. Reescreva a conclusão para caber no que foi visto."
  },
  {
   "dias": 90,
   "tarefa": "Prepare uma explicação para ensinar a diferença entre argumento válido e conclusão verdadeira. Que dois exemplos você usaria? Que confusão espera encontrar? Que pergunta mostraria que a pessoa entendeu?"
  }
 ],
 "passos": [
  {
   "id": "u03-comeco",
   "camada": "principal",
   "tipo": "registro",
   "icone": "🧩",
   "titulo": "Observe: a conclusão vem das frases?",
   "objetivo": "Notar que uma conclusão pode ser verdadeira e, mesmo assim, não sair das razões dadas.",
   "objetivos": [
    "o1"
   ],
   "duracao": 5,
   "instrucao": "Leia e toque no que achar melhor. Aqui ninguém dá nota. Seu palpite fica guardado para você conferir depois.",
   "recurso": "Este texto. Funciona sem internet.",
   "ferramenta": "Seus toques na tela.",
   "evidencia": "Seu palpite, guardado com a data.",
   "blocos": [
    {
     "id": "a",
     "titulo": "Duas razões e uma conclusão",
     "texto": [
      "Bia diz: \"Toda baleia vive na água. O golfinho vive na água. Logo, o golfinho é uma baleia.\"",
      "Ainda sem explicação: as duas primeiras frases obrigam a aceitar a última?"
     ],
     "itens": [
      {
       "id": "palpite",
       "texto": "O que você acha?",
       "opcoes": [
        [
         "a",
         "Sim, obrigam"
        ],
        [
         "b",
         "Não obrigam"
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
       "texto": "O que Bia usa como razão?",
       "dica": "Procure as frases que vêm antes de \"logo\".",
       "opcoes": [
        [
         "a",
         "Que o golfinho é uma baleia"
        ],
        [
         "b",
         "Que os dois animais são mamíferos"
        ],
        [
         "c",
         "Que os dois animais vivem na água"
        ]
       ],
       "certo": "c",
       "exp": "As duas primeiras frases são as razões. A última é aonde ela quer chegar. Ser mamífero nem foi dito."
      }
     ]
    },
    {
     "id": "c",
     "titulo": "Troque só o animal",
     "texto": [
      "Use a mesma montagem com outro bicho: \"Toda baleia vive na água. A sardinha vive na água.\""
     ],
     "itens": [
      {
       "id": "i3",
       "texto": "Se a montagem fosse boa, o que teríamos de concluir?",
       "dica": "Repita o que Bia fez, trocando golfinho por sardinha.",
       "opcoes": [
        [
         "a",
         "Que a sardinha é uma baleia"
        ],
        [
         "b",
         "Que a baleia é uma sardinha"
        ],
        [
         "c",
         "Que a sardinha sai da água"
        ]
       ],
       "certo": "a",
       "exp": "A mesma montagem leva a uma conclusão falsa, com razões verdadeiras. É um jeito forte de testar um raciocínio."
      }
     ]
    }
   ]
  },
  {
   "id": "u03-aula",
   "camada": "principal",
   "tipo": "registro",
   "icone": "📖",
   "titulo": "Aprenda: razões, conclusões e testes",
   "objetivo": "Entender premissa, conclusão, validade e solidez, e três jeitos de raciocinar.",
   "objetivos": [
    "o1",
    "o2",
    "o3"
   ],
   "duracao": 22,
   "instrucao": "São seis partes curtas. Primeiro só toques, depois você monta seus exemplos. Se quiser, pare no meio e volte depois.",
   "recurso": "Texto do aplicativo. Funciona sem internet.",
   "ferramenta": "Seus toques e duas respostas curtas.",
   "evidencia": "Respostas guardadas do jeito que você escreveu.",
   "blocos": [
    {
     "id": "a",
     "titulo": "1. As peças de um argumento",
     "texto": [
      "Na vida, argumentar parece brigar. Aqui, um **argumento** é um conjunto de razões que apoiam uma conclusão.",
      "Cada razão é uma **premissa**. Aquilo que se quer apoiar é a **conclusão**.",
      "\"Leve o guarda-chuva, porque a previsão é de chuva.\" A previsão é a premissa, mesmo vindo no fim."
     ],
     "itens": [
      {
       "id": "i1",
       "texto": "\"O bolo deve estar pronto, pois o palito saiu limpo.\" Qual razão a pessoa disse para achar que o bolo está pronto?",
       "dica": "A palavra \"pois\" apresenta uma razão. O que vem depois dela?",
       "opcoes": [
        [
         "a",
         "O bolo já deve estar pronto"
        ],
        [
         "b",
         "O palito saiu limpo do bolo"
        ],
        [
         "c",
         "O palito serve para testar bolos"
        ]
       ],
       "certo": "b",
       "exp": "O palito limpo é a razão dada. Que o teste do palito funciona também é usado, mas não foi dito."
      }
     ],
     "contraste": {
      "ideia": "argumento",
      "sim": "\"Hoje é feriado; logo, o banco está fechado.\"",
      "nao": "\"O banco está fechado e a rua está cheia.\"",
      "porque": "A primeira frase tem uma razão para uma conclusão. A segunda só conta duas coisas."
     }
    },
    {
     "id": "b",
     "titulo": "2. A forma que não falha",
     "texto": [
      "\"Todo ônibus desta linha passa na praça. Este é um ônibus desta linha. Logo, ele passa na praça.\"",
      "Se as duas premissas forem verdadeiras, a conclusão também tem de ser. Um argumento assim tem **validade**.",
      "A validade fala da ligação entre as frases. Ela não diz se as premissas são verdadeiras."
     ],
     "itens": [
      {
       "id": "i2",
       "texto": "\"Todo peixe voa. A tilápia é um peixe. Logo, a tilápia voa.\" O que se pode dizer?",
       "dica": "Imagine por um momento que as duas premissas são verdadeiras. A conclusão escaparia?",
       "opcoes": [
        [
         "a",
         "A ligação é ruim, porque tilápia não voa"
        ],
        [
         "b",
         "A ligação é boa, mas uma premissa é falsa"
        ],
        [
         "c",
         "As premissas são boas, mas falta uma razão"
        ]
       ],
       "certo": "b",
       "exp": "Se todo peixe voasse, a tilápia voaria. A montagem é válida; o problema está em \"todo peixe voa\"."
      }
     ],
     "contraste": {
      "ideia": "argumento válido",
      "sim": "\"Todo A é B. X é A. Logo, X é B.\"",
      "nao": "\"Todo A é B. X é B. Logo, X é A.\"",
      "porque": "No segundo, X pode ser B por outro motivo, como a sardinha que vive na água."
     }
    },
    {
     "id": "c",
     "titulo": "3. Válido e com premissas verdadeiras",
     "texto": [
      "Um argumento válido com todas as premissas verdadeiras tem **solidez**.",
      "Para derrubar um argumento, há dois caminhos. Mostre que uma premissa é falsa ou que a conclusão não sai delas.",
      "No segundo caminho, ajuda um **contraexemplo**: a mesma forma, com premissas verdadeiras e conclusão falsa."
     ],
     "itens": [
      {
       "id": "i3",
       "texto": "\"Se chove, a rua molha. A rua está molhada. Logo, choveu.\" Qual caso serve de contraexemplo?",
       "dica": "Precisa manter a rua molhada, mas sem chuva.",
       "opcoes": [
        [
         "a",
         "Não choveu; um caminhão-pipa molhou a rua"
        ],
        [
         "b",
         "A chuva foi fraca, e a rua já secou toda"
        ],
        [
         "c",
         "Choveu muito, e a rua ainda está molhada"
        ]
       ],
       "certo": "a",
       "exp": "Com o caminhão, as duas premissas continuam verdadeiras e a conclusão é falsa. Então a conclusão não sai delas."
      }
     ],
     "contraste": {
      "ideia": "argumento sólido",
      "sim": "\"Todo gato é mamífero. Mimi é um gato. Logo, Mimi é mamífero.\"",
      "nao": "\"Todo gato late. Mimi é um gato. Logo, Mimi late.\"",
      "porque": "Os dois são válidos. O segundo tem uma premissa falsa."
     }
    },
    {
     "id": "d",
     "titulo": "4. Três jeitos de raciocinar",
     "texto": [
      "Na **dedução**, tentamos mostrar que a conclusão é obrigatória. Se o argumento é válido e as premissas são verdadeiras, ela tem de ser verdadeira.",
      "Na **indução**, casos observados apoiam algo mais geral ou o próximo caso. \"O ônibus passou às 8h em vinte dias; amanhã deve passar às 8h.\"",
      "Na **abdução**, procuramos a explicação que melhor combina com a pista. \"O vaso caiu e há pelo no tapete; deve ter sido o gato.\"",
      "Indução e abdução podem ser boas e ainda errar."
     ],
     "itens": [
      {
       "id": "i4",
       "texto": "O médico ouve a tosse, vê a febre e pensa: \"talvez seja gripe\". Que raciocínio é esse?",
       "dica": "Ele parte de pistas. Aonde ele quer chegar: a uma regra ou a uma causa?",
       "opcoes": [
        [
         "a",
         "Dedução: aplica uma regra que garante a gripe"
        ],
        [
         "b",
         "Abdução: propõe uma causa para os sinais"
        ],
        [
         "c",
         "Indução: junta muitos casos e tira uma regra"
        ]
       ],
       "certo": "b",
       "exp": "Ele vai das pistas à explicação mais provável. Outras doenças também causam febre, por isso ele ainda confere."
      }
     ],
     "contraste": {
      "ideia": "indução",
      "sim": "\"As dez uvas que provei são doces; as outras devem ser.\"",
      "nao": "\"Todas as uvas são doces; esta também é.\"",
      "porque": "A primeira vai além do que foi provado. A segunda só aplica uma regra já dita."
     }
    },
    {
     "id": "e",
     "titulo": "5. Quando o argumento desvia",
     "texto": [
      "Uma **falácia** é um raciocínio que parece apoiar a conclusão, mas falha.",
      "**Ataque à pessoa**: responder a quem fala, e não ao que foi dito.",
      "**Espantalho**: trocar a ideia do outro por uma mais fácil de derrubar.",
      "**Falso dilema**: dar só duas saídas quando há mais."
     ],
     "itens": [
      {
       "id": "i5",
       "texto": "Ana pede menos sal na comida da escola. Beto responde: \"Então você quer que as crianças comam sem gosto!\" O que ele fez?",
       "dica": "Compare o pedido de Ana com a frase que Beto pôs na boca dela.",
       "opcoes": [
        [
         "a",
         "Atacou a pessoa em vez da ideia"
        ],
        [
         "b",
         "Mostrou um caso contra a ideia dela"
        ],
        [
         "c",
         "Trocou a ideia dela por outra pior"
        ]
       ],
       "certo": "c",
       "exp": "Ana pediu menos sal, não comida sem gosto. Beto responde a algo que ela não disse."
      }
     ],
     "campos": [
      {
       "id": "consertar",
       "rotulo": "Reescreva a resposta de Beto para que ela discuta o pedido de Ana de verdade.",
       "exemplo": "Menos sal pode fazer algumas crianças deixarem comida no prato. Dá para testar por uma semana e ver quanto sobra?"
      }
     ],
     "contraste": {
      "ideia": "ataque à pessoa",
      "sim": "\"Você nem cozinha, então está errada sobre o sal.\"",
      "nao": "\"Você disse que mediu o sal, mas a balança está quebrada.\"",
      "porque": "A segunda fala de como a informação foi obtida. Isso importa para a conclusão."
     }
    },
    {
     "id": "f",
     "titulo": "6. A premissa escondida",
     "texto": [
      "Muitas vezes falta uma premissa. \"Ele é jovem; logo, não entende de política.\"",
      "Para a conclusão sair com certeza, a **premissa escondida** seria: \"nenhum jovem entende de política\". Escrita assim, dá para examinar.",
      "Uma versão mais justa é: \"a maioria dos jovens não entende\". Aí a conclusão fica só provável.",
      "Achar essa frase ajuda a discutir com justiça. Escolha a versão mais razoável que a pessoa aceitaria."
     ],
     "itens": [
      {
       "id": "i6",
       "texto": "\"Este remédio é natural; logo, não faz mal.\" Que premissa escondida liga \"natural\" a \"não faz mal\"?",
       "dica": "Que frase fala das duas coisas ao mesmo tempo e vale para todos os casos?",
       "opcoes": [
        [
         "a",
         "Tudo que é natural não faz mal"
        ],
        [
         "b",
         "Alguns remédios naturais não fazem mal"
        ],
        [
         "c",
         "Este remédio natural vem de uma planta"
        ]
       ],
       "certo": "a",
       "exp": "\"Alguns\" não basta, porque este remédio pode ficar de fora. Escrita, a regra fica fácil de testar: há plantas e cogumelos naturais que são venenosos."
      }
     ],
     "campos": [
      {
       "id": "meu-argumento",
       "rotulo": "Escreva um argumento curto seu, com duas premissas e uma conclusão. Há alguma premissa escondida?",
       "exemplo": "Meu ônibus leva 40 minutos. Preciso chegar às 9h. Logo, devo sair até 8h20. Premissa escondida: não vou esperar no ponto."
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
        "Premissa",
        "Razão usada para apoiar",
        "\"O palito saiu limpo\""
       ],
       [
        "Conclusão",
        "O que se quer apoiar",
        "\"O bolo está pronto\""
       ],
       [
        "Validade",
        "Se as premissas forem verdadeiras, a conclusão tem de ser",
        "Todo A é B; X é A; logo, X é B"
       ],
       [
        "Solidez",
        "Válido e com premissas verdadeiras",
        "Mimi é mamífero"
       ],
       [
        "Contraexemplo",
        "Caso que mostra a falha",
        "Rua molhada pelo caminhão-pipa"
       ],
       [
        "Dedução",
        "Tenta mostrar que a conclusão é obrigatória",
        "Ônibus da linha passa na praça"
       ],
       [
        "Indução",
        "Dos casos vistos para outros casos",
        "Vinte dias às 8h"
       ],
       [
        "Abdução",
        "Das pistas para a melhor explicação",
        "Pelo no tapete: foi o gato"
       ],
       [
        "Falácia",
        "Raciocínio que parece bom e falha",
        "Atacar a pessoa"
       ]
      ]
     }
    },
    {
     "id": "se-entao",
     "titulo": "Mais a fundo: quatro formas com \"se… então\"",
     "texto": [
      "A primeira se chama modus ponens. A segunda, modus tollens. A terceira é a afirmação do consequente. A quarta, a negação do antecedente.",
      "P é **suficiente** para Q: basta P para ter Q. Q é **necessário** para P: sem Q, não há P."
     ],
     "tabela": {
      "cab": [
       "Forma",
       "Vale?",
       "Exemplo com \"se é cão, então é animal\""
      ],
      "linhas": [
       [
        "Se P, então Q. P. Logo, Q.",
        "Sim",
        "É cão; logo, é animal"
       ],
       [
        "Se P, então Q. Não Q. Logo, não P.",
        "Sim",
        "Não é animal; logo, não é cão"
       ],
       [
        "Se P, então Q. Q. Logo, P.",
        "Não",
        "É animal; logo, é cão. Pode ser gato"
       ],
       [
        "Se P, então Q. Não P. Logo, não Q.",
        "Não",
        "Não é cão; logo, não é animal. Pode ser gato"
       ]
      ]
     }
    },
    {
     "id": "ciencia",
     "titulo": "Mais a fundo: argumentos na ciência",
     "texto": [
      "Uma hipótese faz uma previsão: \"se H for verdadeira, vamos observar O\".",
      "Se O não aparece, algo está errado: H ou alguma condição do teste. Essa é a forma \"não Q, logo, não P\".",
      "Se O aparece, H ganha apoio, mas não fica provada. Outra explicação também poderia prever O.",
      "Por isso, um bom teste procura algo que só uma das explicações prevê."
     ]
    },
    {
     "id": "tradicoes",
     "titulo": "Mais a fundo: tradições da lógica",
     "texto": [
      "**Grécia.** Aristóteles, no século IV a.C., estudou formas como \"todo A é B; todo B é C; logo, todo A é C\".",
      "**Índia.** A escola Nyāya estudou como uma razão apoia uma conclusão e exigia um exemplo conhecido. O caso clássico: há fogo no monte, porque há fumaça, como na cozinha.",
      "**China.** Os seguidores de Mozi analisaram nomes, comparações e modos de discutir.",
      "**Mundo islâmico.** Ibn Sina, conhecido como Avicena, ampliou a lógica herdada dos gregos, incluindo frases sobre tempo e possibilidade.",
      "Esta parte é um resumo de conhecimento geral. As datas e obras não foram conferidas uma a uma."
     ]
    }
   ],
   "pistas": [
    "Procure \"porque\", \"pois\", \"logo\" e \"portanto\". Elas mostram o papel de cada frase.",
    "Para testar a ligação, imagine as premissas verdadeiras e tente tornar a conclusão falsa.",
    "Conclusão falsa não quer dizer forma ruim. Olhe também as premissas."
   ]
  },
  {
   "id": "u03-classificar",
   "camada": "principal",
   "tipo": "classificar",
   "icone": "✎",
   "titulo": "Diferencie: onde está o problema?",
   "objetivo": "Dizer se falha a ligação, se falha uma premissa ou se o argumento se sustenta.",
   "objetivos": [
    "o1",
    "o2"
   ],
   "duracao": 10,
   "instrucao": "Em cada argumento, toque em \"Ligação\" se a conclusão não sai das premissas. Toque em \"Premissa\" se a ligação é boa, mas uma razão é falsa. Toque em \"Sustenta\" se os dois vão bem.",
   "recurso": "Seis argumentos e dois desafios.",
   "ferramenta": "Seus toques e uma frase sua.",
   "evidencia": "A primeira escolha de cada argumento e a sua justificativa.",
   "opcoes": [
    [
     "ligacao",
     "Ligação"
    ],
    [
     "premissa",
     "Premissa"
    ],
    [
     "sustenta",
     "Sustenta"
    ]
   ],
   "itens": [
    {
     "id": "g1",
     "texto": "1. Todo quadrado tem quatro lados. Esta figura tem quatro lados. Logo, é um quadrado.",
     "certo": "ligacao",
     "exp": "Um retângulo comprido também tem quatro lados. As premissas podem ser verdadeiras e a conclusão, falsa."
    },
    {
     "id": "g2",
     "texto": "2. Toda ave voa. O avestruz é uma ave. Logo, o avestruz voa.",
     "certo": "premissa",
     "exp": "A conclusão sairia das premissas. Mas \"toda ave voa\" é falso."
    },
    {
     "id": "g3",
     "texto": "3. Todo mês tem pelo menos 28 dias. Junho é um mês. Logo, junho tem pelo menos 28 dias.",
     "certo": "sustenta",
     "exp": "As duas premissas são verdadeiras, e a conclusão não tem como escapar."
    },
    {
     "id": "g4",
     "texto": "4. Se é quadrado, então tem ângulos retos. Esta figura é um triângulo com três ângulos de 60 graus, nenhum reto. Logo, não é um quadrado.",
     "certo": "sustenta",
     "exp": "Sem algo que todo quadrado tem, a figura não pode ser um quadrado."
    },
    {
     "id": "g5",
     "texto": "5. O gelo é feito de água. Tudo que é feito de água é líquido. Logo, o gelo é líquido.",
     "certo": "premissa",
     "exp": "A montagem é boa. A segunda premissa é que falha: a água também pode ser sólida."
    },
    {
     "id": "g6",
     "texto": "6. Se a lâmpada queimou, a sala fica escura. A sala está escura. Logo, a lâmpada queimou.",
     "certo": "ligacao",
     "exp": "A sala também fica escura com a luz desligada."
    },
    {
     "id": "m1",
     "texto": "\"São Paulo fica no Brasil. O Brasil fica na América. Logo, abril tem 30 dias.\" A conclusão é verdadeira. O argumento é bom?",
     "dica": "A verdade da última frase veio das duas primeiras?",
     "depois": true,
     "opcoes": [
      [
       "a",
       "Sim, pois todas as frases são verdadeiras"
      ],
      [
       "b",
       "Não, pois ela não sai das premissas"
      ],
      [
       "c",
       "Não, pois uma das premissas é falsa"
      ]
     ],
     "certo": "b",
     "exp": "Frases verdadeiras em fila não formam um bom argumento. É preciso haver ligação."
    },
    {
     "id": "m2",
     "texto": "\"Ou você corre todo dia, ou vai ficar doente.\" Qual resposta ataca melhor o ponto fraco?",
     "dica": "A frase oferece duas saídas. Existem outras?",
     "depois": true,
     "opcoes": [
      [
       "a",
       "Há quem caminhe e tenha boa saúde"
      ],
      [
       "b",
       "Você também não corre todos os dias"
      ],
      [
       "c",
       "Correr todos os dias cansa bastante"
      ]
     ],
     "certo": "a",
     "exp": "O ponto fraco é dar só duas saídas. Mostrar uma terceira responde ao argumento."
    }
   ],
   "depois": "Ao ouvir um argumento, pergunte duas coisas: as premissas são verdadeiras? Se fossem, a conclusão teria de ser?",
   "camposDepois": [
    {
     "id": "justifique",
     "rotulo": "Escolha um argumento com problema na ligação. Escreva um contraexemplo: premissas verdadeiras e conclusão falsa.",
     "exemplo": "No 1: um retângulo de 2 por 5 tem quatro lados e não é um quadrado."
    }
   ],
   "pistas": [
    "Primeiro finja que as premissas são verdadeiras. A conclusão ainda poderia ser falsa?",
    "Se não poderia, a ligação é boa. Aí sim, examine se cada premissa é verdadeira."
   ]
  },
  {
   "id": "u03-fontes",
   "camada": "principal",
   "tipo": "fontes",
   "icone": "🃏",
   "titulo": "Compare: os quatro cartões",
   "objetivo": "Comparar a sua escolha com a que a regra exige.",
   "objetivos": [
    "o2"
   ],
   "duracao": 14,
   "instrucao": "Um teste famoso. Há quatro cartões na mesa: A, B, 4 e 7. Cada um tem letra de um lado e número do outro. Regra: \"se há vogal de um lado, há número par do outro\". Quais cartões você precisa virar para saber se a regra foi quebrada?",
   "recurso": "O texto acima ou quatro papéis. Funciona sem internet.",
   "ferramenta": "Papel, se quiser, e os campos abaixo.",
   "evidencia": "Sua escolha antes e depois de testar.",
   "posicaoMateriais": 2,
   "campos": [
    {
     "id": "escolha",
     "rotulo": "Antes de testar: quais cartões você viraria e por quê?"
    },
    {
     "id": "teste",
     "rotulo": "Agora pense em cada cartão: o que atrás dele quebraria a regra? Você mudou a escolha?",
     "exemplo": "A: um número ímpar atrás quebraria a regra; viro. B: a regra não fala de consoante; não viro. 4: com vogal ou consoante, a regra continua de pé; não viro. 7: uma vogal atrás quebraria a regra; viro."
    }
   ],
   "materiais": [
    {
     "funcao": "Texto essencial: por que forma válida não garante premissas nem conclusão verdadeiras. Português de Portugal.",
     "minutos": "20",
     "extensao": "Conferência de 24/12/2026: página oficial, definição de forma válida e os cinco argumentos usados como exemplo. O texto não trata de solidez.",
     "roteiro": {
      "antes": "Uma forma válida pode ter premissas falsas? Dê um palpite.",
      "durante": "Escolha um dos argumentos e troque as palavras por outras suas.",
      "depois": "Explique o contraexemplo do texto sem olhar."
     },
     "ref": "pc-validade-verdade",
     "opcional": true
    },
    {
     "funcao": "O estudo brasileiro que usa o teste dos cartões. Leia só depois de responder.",
     "minutos": "15",
     "extensao": "Ficha do catálogo (V1), sem nova leitura em 24/12/2026.",
     "roteiro": {
      "antes": "Quantas pessoas você acha que escolhem o cartão 4?",
      "durante": "Procure como o teste foi apresentado.",
      "depois": "Por que o 4 atrai tanta gente?"
     },
     "ref": "pc-wason",
     "opcional": true
    },
    {
     "funcao": "Vídeo curto que compara dedução, indução e abdução.",
     "minutos": "7",
     "extensao": "Ficha do catálogo (V1); o vídeo não foi assistido nesta conferência.",
     "roteiro": {
      "antes": "Qual dos três você mais usa no dia a dia?",
      "durante": "Pause e crie um exemplo para cada um.",
      "depois": "Diga os três sem olhar. Qual deles pode errar?"
     },
     "ref": "pc-v-cortiz",
     "opcional": true
    }
   ],
   "pistas": [
    "Não pergunte o que confirmaria a regra. Pergunte o que a quebraria.",
    "A regra diz algo sobre quem tem vogal. Ela não diz que todo par tem vogal."
   ]
  },
  {
   "id": "u03-laboratorio",
   "camada": "principal",
   "tipo": "laboratorio",
   "icone": "🔬",
   "titulo": "Investigue: desmonte um argumento real",
   "objetivo": "Reconstruir um argumento de verdade, com justiça, e testar as suas partes.",
   "objetivos": [
    "o1",
    "o2",
    "o3"
   ],
   "duracao": 22,
   "instrucao": "Escolha um texto curto que tente convencer: um anúncio, uma opinião ou uma mensagem de grupo. Não copie nomes nem dados de pessoas.",
   "recurso": "Um texto curto. Sem texto à mão, use o anúncio do primeiro bloco.",
   "ferramenta": "Papel ou os campos abaixo.",
   "evidencia": "O argumento desmontado, o teste e a versão melhorada.",
   "origem": "criar",
   "semIA": "Funciona sem internet e sem IA.",
   "adiavel": true,
   "blocos": [
    {
     "id": "a",
     "titulo": "1. Ache a conclusão",
     "texto": [
      "Pergunte: do que este texto quer me convencer? Essa é a conclusão.",
      "Sem texto à mão, use este: \"Nove em cada dez clientes voltam. Nosso curso funciona. Matricule-se!\""
     ],
     "campos": [
      {
       "id": "conclusao",
       "rotulo": "Qual é a conclusão do texto?"
      }
     ]
    },
    {
     "id": "b",
     "titulo": "2. Liste as premissas",
     "texto": [
      "Escreva as razões que o texto dá. Depois escreva a que ele esconde.",
      "Seja justo: escolha a versão que o autor aceitaria."
     ],
     "campos": [
      {
       "id": "premissas",
       "rotulo": "As premissas ditas e a escondida."
      }
     ]
    },
    {
     "id": "c",
     "titulo": "3. Teste as partes",
     "texto": [
      "Examine cada premissa. Depois veja se a conclusão sai delas."
     ],
     "itens": [
      {
       "id": "cliente",
       "texto": "\"Nove em cada dez clientes voltam; logo, o curso ensina bem.\" Qual caso mais enfraquece essa passagem?",
       "dica": "Mantenha a premissa verdadeira. O que mais faria os clientes voltarem?",
       "opcoes": [
        [
         "a",
         "Um cliente voltou e gostou das aulas"
        ],
        [
         "b",
         "O curso existe há mais de dez anos"
        ],
        [
         "c",
         "Eles voltam porque é o único da cidade"
        ]
       ],
       "certo": "c",
       "exp": "Assim, a premissa continua verdadeira e a conclusão pode ser falsa. Voltar não mostra, sozinho, que aprenderam."
      }
     ],
     "campos": [
      {
       "id": "teste",
       "rotulo": "O problema está numa premissa, na ligação ou em nenhuma das duas? Mostre com um caso."
      }
     ]
    },
    {
     "id": "d",
     "titulo": "4. Melhore",
     "texto": [
      "Agora ajude o autor. Que informação deixaria o argumento mais forte?"
     ],
     "campos": [
      {
       "id": "melhor",
       "rotulo": "Escreva a versão mais forte do argumento. Você se convenceria?"
      }
     ]
    }
   ],
   "modelo": "Um jeito possível de responder. Conclusão: devo me matricular. Premissa dita: nove em cada dez clientes voltam. Escondidas: quem volta aprendeu; se funciona para eles, funciona para mim. Teste: as pessoas podem voltar por ser o único curso da cidade; então a ligação é fraca. Versão melhor: \"Antes do curso, os alunos acertavam 4 de 10 na prova; depois, 8 de 10. Quem esperou sem curso continuou em 4.\" Ainda falta saber quantos alunos eram e quem fez a prova.",
   "pistas": [
    "A conclusão nem sempre vem no fim. Em anúncio, ela pode ser um pedido.",
    "Para achar a premissa escondida, pergunte: o que eu teria de aceitar para isto funcionar?"
   ]
  },
  {
   "id": "u03-sintese",
   "camada": "principal",
   "tipo": "registro",
   "icone": "✍",
   "titulo": "Defenda sua ideia",
   "objetivo": "Construir um argumento, prever a objeção e responder a ela.",
   "objetivos": [
    "o1",
    "o2",
    "o3"
   ],
   "duracao": 16,
   "instrucao": "Compare o seu palpite com o que aprendeu. Depois construa um argumento sobre algo que importa para você.",
   "recurso": "Seus registros e sua memória.",
   "ferramenta": "Os campos abaixo.",
   "evidencia": "Seu texto, guardado do jeito que você escreveu.",
   "relembrar": [
    {
     "rotulo": "Meu palpite sobre a baleia",
     "de": "u03-comeco:palpite"
    },
    {
     "rotulo": "Os cartões que escolhi primeiro",
     "de": "u03-fontes:escolha"
    },
    {
     "rotulo": "O argumento que escrevi na aula",
     "de": "u03-aula:meu-argumento"
    }
   ],
   "campos": [
    {
     "id": "baleia",
     "rotulo": "Um amigo diz: \"o golfinho é uma baleia, porque os dois vivem na água\". Mostre que o argumento falha, sem discutir se a conclusão é verdadeira.",
     "exemplo": "A sardinha também vive na água e não é baleia. Então viver na água não basta para ser baleia. Pode até haver outra razão sobre o golfinho, mas esta não serve."
    },
    {
     "id": "argumento",
     "rotulo": "Escreva duas razões e a conclusão de algo que você defende. É dedução, indução ou abdução? As razões garantem a conclusão ou só a apoiam?",
     "exemplo": "Premissas: a rua da escola não tem faixa de pedestres. Muitas crianças atravessam ali. Conclusão: uma faixa deve diminuir os sustos ali. Eu me baseio em outras ruas, onde a faixa ajudou. É indução: as razões apoiam, mas não garantem."
    },
    {
     "id": "objecao",
     "rotulo": "Qual é a melhor objeção de quem discorda? Responda a ela sem atacar a pessoa nem trocar a ideia dela.",
     "exemplo": "Objeção: motoristas podem não respeitar a faixa. Resposta: é verdade que a faixa sozinha não garante. Por isso eu pediria também uma placa e veria se menos carros passam sem parar."
    },
    {
     "id": "idiomas",
     "rotulo": "Quer treinar idiomas? Escreva \"therefore\" (portanto) numa frase curta em inglês.",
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
        "argumento",
        "argument",
        "论证 (lùnzhèng)"
       ],
       [
        "premissa",
        "premise",
        "前提 (qiántí)"
       ],
       [
        "conclusão",
        "conclusion",
        "结论 (jiélùn)"
       ]
      ]
     }
    }
   ],
   "pistas": [
    "Para mostrar a falha, use a mesma forma com outro assunto.",
    "A melhor objeção é a que você tem mais dificuldade de responder."
   ]
  },
  {
   "id": "u03-avaliacao",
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
   "id": "u03-ap-pares",
   "camada": "aprofundamento",
   "tipo": "registro",
   "icone": "🔀",
   "titulo": "Uma palavra muda tudo",
   "objetivo": "Ver como um detalhe torna o argumento válido ou não.",
   "objetivos": [
    "o1",
    "o2"
   ],
   "duracao": 10,
   "instrucao": "Em cada par, só uma palavra ou frase muda. Diga se a conclusão tem de ser verdadeira quando as premissas são.",
   "recurso": "Este texto. Funciona sem internet.",
   "ferramenta": "Seus toques e uma resposta curta.",
   "evidencia": "Suas escolhas e o seu par.",
   "blocos": [
    {
     "id": "a",
     "titulo": "1. Todo ou alguns",
     "texto": [
      "Conclusão dos dois casos: \"Léo joga xadrez.\""
     ],
     "textoDepois": [
      "\"Todos\" prende a conclusão. \"Alguns\" deixa uma saída."
     ],
     "itens": [
      {
       "id": "i1",
       "texto": "Todos os alunos da turma jogam xadrez. Léo é aluno da turma.",
       "opcoes": [
        [
         "a",
         "Tem de ser verdadeira"
        ],
        [
         "b",
         "Pode ser falsa"
        ]
       ],
       "certo": "a",
       "exp": "Se todos jogam e Léo é um deles, não há saída."
      },
      {
       "id": "i2",
       "texto": "Alguns alunos da turma jogam xadrez. Léo é aluno da turma.",
       "opcoes": [
        [
         "a",
         "Tem de ser verdadeira"
        ],
        [
         "b",
         "Pode ser falsa"
        ]
       ],
       "certo": "b",
       "exp": "Léo pode estar entre os que não jogam."
      }
     ],
     "retornoDepois": true
    },
    {
     "id": "b",
     "titulo": "2. Se e só se",
     "texto": [
      "Conclusão dos dois casos: \"A porta está trancada.\""
     ],
     "itens": [
      {
       "id": "i3",
       "texto": "Se a luz vermelha acende, a porta está trancada. A luz vermelha está acesa.",
       "opcoes": [
        [
         "a",
         "Tem de ser verdadeira"
        ],
        [
         "b",
         "Pode ser falsa"
        ]
       ],
       "certo": "a",
       "exp": "A premissa liga a luz à tranca, e a luz está acesa."
      },
      {
       "id": "i4",
       "texto": "Se a porta está trancada, a luz vermelha acende. A luz vermelha está acesa.",
       "opcoes": [
        [
         "a",
         "Tem de ser verdadeira"
        ],
        [
         "b",
         "Pode ser falsa"
        ]
       ],
       "certo": "b",
       "exp": "A luz pode acender por outro motivo. A regra só diz o que ocorre quando a porta tranca."
      }
     ]
    },
    {
     "id": "c",
     "titulo": "3. Agora o seu par",
     "texto": [
      "Crie dois argumentos com a mesma conclusão."
     ],
     "campos": [
      {
       "id": "par",
       "rotulo": "Um deve ser válido e o outro não. Mude só uma palavra ou inverta uma frase."
      }
     ]
    }
   ]
  },
  {
   "id": "u03-ap-tabela",
   "camada": "aprofundamento",
   "tipo": "registro",
   "icone": "🔢",
   "titulo": "Tabela-verdade",
   "objetivo": "Conferir uma forma examinando todos os casos.",
   "objetivos": [
    "o1"
   ],
   "duracao": 25,
   "instrucao": "Para duas frases P e Q, há quatro combinações de verdadeiro e falso. Escreva os pares VV, VF, FV e FF. Nesta tabela, \"se P, então Q\" só é falso no par VF. Procure a linha em que a regra e Q são verdadeiros, mas P é falso.",
   "recurso": "Papel. Opcional: gerador de tabelas de Stanford (pc-tabela-verdade, em inglês) ou slides da UFMG (pc-ufmg-logica).",
   "ferramenta": "Papel e campo abaixo.",
   "evidencia": "A linha que mostra a falha.",
   "campos": [
    {
     "id": "linha",
     "rotulo": "Em \"se P, então Q; Q; logo, P\", qual linha mostra a falha?"
    }
   ]
  },
  {
   "id": "u03-ap-hume",
   "camada": "aprofundamento",
   "tipo": "registro",
   "icone": "📘",
   "titulo": "Leitura difícil: por que confiar na indução?",
   "objetivo": "Conhecer a pergunta de Hume sobre o futuro parecer com o passado.",
   "objetivos": [
    "o3"
   ],
   "duracao": 30,
   "instrucao": "O Sol nasceu todos os dias até hoje. Isso garante amanhã? Leia o texto e procure por que responder \"sempre funcionou\" anda em círculo.",
   "recurso": "pc-sober-hume, A tese céptica de Hume acerca da indução (Crítica na Rede; nível alto).",
   "ferramenta": "Biblioteca.",
   "evidencia": "O argumento reconstruído com suas palavras.",
   "campos": [
    {
     "id": "circulo",
     "rotulo": "Por que a resposta anda em círculo? Você continua confiando no Sol de amanhã? Por quê?"
    }
   ]
  },
  {
   "id": "u03-transferencia",
   "camada": "aprofundamento",
   "tipo": "registro",
   "icone": "↗",
   "titulo": "Use em outras situações",
   "objetivo": "Usar as mesmas ferramentas em propaganda, família e ciência.",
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
    "Propaganda: \"Quem ama cuida. Compre o seguro.\" Qual é a premissa escondida?",
    "Família: \"Se você me respeitasse, faria o que eu digo.\" Que saídas a frase apaga?",
    "Ciência: \"Se a vacina funciona, os casos caem. Os casos caíram. Logo, a vacina funciona.\" O que falta para reforçar a conclusão?"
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
   "id": "u03-rec-ligacao",
   "camada": "recuperacao",
   "tipo": "registro",
   "icone": "↺",
   "titulo": "Reforço A: ligação ou premissa",
   "objetivo": "Separar as duas perguntas.",
   "objetivos": [
    "o1",
    "o2"
   ],
   "duracao": 5,
   "instrucao": "Argumento: \"Todo carro é azul. Isto é um carro. Logo, é azul.\" Responda separado: se as premissas fossem verdadeiras, a conclusão seria? As premissas são verdadeiras?",
   "recurso": "Papel ou este campo.",
   "ferramenta": "Campo abaixo.",
   "evidencia": "Sua resposta, guardada como original.",
   "campos": [
    {
     "id": "duas",
     "rotulo": "As duas respostas"
    }
   ],
   "aparecequando": "erros:u03-classificar"
  },
  {
   "id": "u03-rec-contra",
   "camada": "recuperacao",
   "tipo": "registro",
   "icone": "↺",
   "titulo": "Reforço B: como fazer um contraexemplo",
   "objetivo": "Trocar as palavras e manter a forma.",
   "objetivos": [
    "o2"
   ],
   "duracao": 5,
   "instrucao": "Forma: \"Todo A é B. X é B. Logo, X é A.\" Use A = cachorro e B = animal. Escolha um X que torne a conclusão falsa.",
   "recurso": "Papel ou este campo.",
   "ferramenta": "Campo abaixo.",
   "evidencia": "Sua resposta, guardada como original.",
   "campos": [
    {
     "id": "x",
     "rotulo": "Meu contraexemplo completo"
    }
   ]
  },
  {
   "id": "u03-rec-tres",
   "camada": "recuperacao",
   "tipo": "registro",
   "icone": "↺",
   "titulo": "Reforço C: dedução, indução ou abdução",
   "objetivo": "Reconhecer o ponto de partida e o de chegada.",
   "objetivos": [
    "o3"
   ],
   "duracao": 5,
   "instrucao": "Em quatro dias de chuva apareceram pegadas na cozinha. O que você prevê para o próximo dia de chuva (indução)? O que pode explicar as marcas (abdução)? Se toda entrada deixa marcas e alguém entrou, o que se conclui (dedução)?",
   "recurso": "Papel ou este campo.",
   "ferramenta": "Campo abaixo.",
   "evidencia": "Sua resposta, guardada como original.",
   "campos": [
    {
     "id": "dois",
     "rotulo": "Minhas três frases"
    }
   ]
  },
  {
   "id": "u03-rec-justica",
   "camada": "recuperacao",
   "tipo": "registro",
   "icone": "↺",
   "titulo": "Reforço D: responder ao que foi dito",
   "objetivo": "Evitar o espantalho.",
   "objetivos": [
    "o3"
   ],
   "duracao": 5,
   "instrucao": "Alguém diz: \"seria bom ter menos carros no centro\". Repita a ideia de um jeito que a pessoa aceite. Só depois discorde ou concorde.",
   "recurso": "Papel ou este campo.",
   "ferramenta": "Campo abaixo.",
   "evidencia": "Sua resposta, guardada como original.",
   "campos": [
    {
     "id": "repete",
     "rotulo": "A ideia repetida e a minha resposta"
    }
   ]
  }
 ],
 "termos": {
  "argumento": "Argumento é um conjunto de razões que apoiam uma conclusão. Aqui não quer dizer briga.",
  "premissa": "Premissa é uma razão usada para apoiar a conclusão.",
  "conclusão": "Conclusão é o que as razões querem apoiar. Pode vir no começo, no meio ou no fim.",
  "validade": "Um argumento é válido quando, se as premissas forem verdadeiras, a conclusão tem de ser verdadeira.",
  "solidez": "Um argumento é sólido quando é válido e todas as premissas são verdadeiras.",
  "contraexemplo": "É um caso que mostra a falha: premissas verdadeiras e conclusão falsa.",
  "dedução": "Na dedução, tentamos mostrar que a conclusão é obrigatória. Quando ela é válida, premissas verdadeiras garantem a conclusão.",
  "indução": "Na indução, casos observados apoiam outros casos ou uma regra. Pode errar.",
  "abdução": "Na abdução, escolhemos a explicação que melhor combina com as pistas. Pode errar.",
  "falácia": "Falácia é um raciocínio que parece bom, mas falha. Às vezes falha a ligação; às vezes, uma premissa.",
  "ataque à pessoa": "É responder a quem fala, e não ao que foi dito. Também se chama ad hominem.",
  "espantalho": "É trocar a ideia do outro por uma versão mais fácil de derrubar.",
  "falso dilema": "É apresentar só duas saídas quando existem outras. Falha a premissa de que não há mais nenhuma.",
  "premissa escondida": "É uma razão que a pessoa usa sem dizer.",
  "suficiente": "P é suficiente para Q quando basta P para haver Q.",
  "necessário": "Q é necessário para P quando sem Q não há P."
 },
 "sondagem": {
  "um": {
   "texto": "Todo sabiá é uma ave. Pingo é um sabiá. O que sai dessas duas frases?",
   "opcoes": [
    [
     "a",
     "Pingo sabe cantar"
    ],
    [
     "b",
     "Toda ave é um sabiá"
    ],
    [
     "c",
     "Pingo é uma ave"
    ]
   ],
   "certo": "c",
   "exp": "A ave vem das premissas. Cantar é provável, mas não foi dito."
  },
  "dois": {
   "texto": "\"Se estudo, passo. Não estudei. Logo, não passo.\" Qual caso mostra que a ligação falha?",
   "opcoes": [
    [
     "a",
     "Alguém estuda bastante e passa na prova"
    ],
    [
     "b",
     "Alguém não estuda e acaba reprovado"
    ],
    [
     "c",
     "Alguém não estuda, já sabe tudo e passa"
    ]
   ],
   "certo": "c",
   "exp": "A pessoa não estudou e passou. A premissa \"se estudo, passo\" continua verdadeira."
  }
 }
}
/* PERCURSO-FIM */
);
