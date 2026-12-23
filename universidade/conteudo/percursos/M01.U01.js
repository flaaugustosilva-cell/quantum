// Percurso interativo de M01.U01 — PILOTO v3 (22/12/2026), em linguagem simples (pedido do Flavio).
// Mesmo conteúdo auditado do piloto v2, reescrito do básico para o avançado: primeiro só toques, depois respostas curtas;
// o que é mais difícil ficou em "Mais a fundo". O diagnóstico saiu da unidade e virou um só, do módulo inteiro, de
// alternativas (conteudo/diagnosticos/M01.js). A v2 inteira está em testes/versoes/M01.U01.v2.js; os registros da v1 e da v2
// continuam guardados em percursoPiloto["M01.U01@v1"] e ["M01.U01@v2"]. Nada é copiado nem apagado.
// O guia reservado do avaliador NÃO entra no app. Formato e regras: conteudo/percursos/LEIA-ME.md.
// O bloco entre PERCURSO-INICIO e PERCURSO-FIM precisa ser JSON.
(window.UP_PERCURSOS = window.UP_PERCURSOS || []).push(
/* PERCURSO-INICIO */
{
 "codigo": "M01.U01",
 "versao": 3,
 "estado": "piloto",
 "atualizado": "2026-12-22",
 "titulo": "Percepção, atenção e inferência",
 "fonte": "Mesmo conteúdo do piloto v2 (caderno do ChatGPT auditado com a pesquisa do Gemini, 21/12/2026), reescrito em linguagem simples a pedido do Flavio em 22/12/2026; Currículo, Metodologias e Guia v1.3",
 "aviso": "Piloto v3, em teste. O que você fizer aqui não conta como registro oficial.",
 "pergunta": "O que eu vi e o que eu concluí são a mesma coisa?",
 "metaDominio": "D3",
 "objetivos": [
  {
   "id": "o1",
   "texto": "Separar o que chega aos sentidos, o que você percebe e o que você conclui.",
   "meta": "D3"
  },
  {
   "id": "o2",
   "texto": "Explicar como a atenção e a experiência mudam o que uma pessoa conta.",
   "meta": "D3"
  },
  {
   "id": "o3",
   "texto": "Planejar um teste com um instrumento e dizer o que ele não mostra.",
   "meta": "D3"
  }
 ],
 "comoEstudar": "Leia uma parte curta. Responda com suas palavras. Confira. Se mudar de ideia, escreva a correção: a primeira resposta continua guardada.",
 "revisoesTarefas": [
  {
   "dias": 1,
   "tarefa": "Sem olhar a aula: explique estímulo, percepção e inferência com um exemplo novo."
  },
  {
   "dias": 7,
   "tarefa": "Um amigo procura um livro pela cor da capa e não vê o título certo na frente dele. Como a atenção atrapalhou? E a lembrança que ele tinha da capa?"
  },
  {
   "dias": 30,
   "tarefa": "Numa foto, duas prateleiras retas parecem tortas. Como você conferiria? Que instrumento usaria? O que ele não mostraria?"
  },
  {
   "dias": 90,
   "tarefa": "Invente uma demonstração para ensinar isto a outra pessoa. Diga o que ela vai ver, o que ela pode concluir errado e como vocês dois vão conferir."
  }
 ],
 "passos": [
  {
   "id": "u01-comeco",
   "camada": "principal",
   "tipo": "registro",
   "icone": "👋",
   "titulo": "Comece aqui: o lápis que parece dobrado",
   "objetivo": "Ver que os olhos mostram uma coisa e a cabeça conclui outra.",
   "objetivos": [
    "o1"
   ],
   "duracao": 3,
   "instrucao": "Leia com calma e toque na resposta que achar melhor. Pode errar: aqui ninguém dá nota.",
   "recurso": "Só este texto.",
   "ferramenta": "Seus toques na tela.",
   "evidencia": "A primeira resposta de cada pergunta fica guardada.",
   "blocos": [
    {
     "id": "a",
     "titulo": "Um lápis no copo",
     "texto": [
      "Coloque um lápis num copo com água e olhe de lado. Ele parece dobrado.",
      "Tire o lápis da água. Ele está reto, como sempre esteve.",
      "Seus olhos não falharam. Mas o que você **viu** e o que **aconteceu de verdade** não são a mesma coisa. Esta unidade é sobre isso."
     ],
     "itens": [
      {
       "id": "i1",
       "texto": "O que os olhos mostraram?",
       "opcoes": [
        [
         "a",
         "Um lápis que parece dobrado"
        ],
        [
         "b",
         "Um lápis que quebrou"
        ],
        [
         "c",
         "Um lápis que derreteu"
        ]
       ],
       "certo": "a",
       "exp": "Isso. \"Parece dobrado\" conta só o que apareceu. \"Quebrou\" já é uma explicação."
      }
     ]
    },
    {
     "id": "b",
     "titulo": "O que você vai aprender",
     "texto": [
      "São três coisas:",
      "**1.** Separar o que você viu do que você concluiu.",
      "**2.** Entender por que duas pessoas contam a mesma cena de jeitos diferentes.",
      "**3.** Conferir uma ideia com um teste simples."
     ],
     "itens": [
      {
       "id": "i2",
       "texto": "Para saber se o lápis entortou mesmo, o que ajuda mais?",
       "opcoes": [
        [
         "a",
         "Olhar de novo do mesmo lugar"
        ],
        [
         "b",
         "Tirar o lápis da água e encostar numa régua"
        ],
        [
         "c",
         "Perguntar a alguém que olhou do mesmo lugar"
        ]
       ],
       "certo": "b",
       "exp": "A régua dá uma informação nova. Olhar de novo do mesmo lugar repete a mesma imagem."
      }
     ]
    }
   ]
  },
  {
   "id": "u01-aula",
   "camada": "principal",
   "tipo": "registro",
   "icone": "📖",
   "titulo": "Aula: ver, perceber e concluir",
   "objetivo": "Aprender três palavras: estímulo, percepção e inferência.",
   "objetivos": [
    "o1",
    "o2",
    "o3"
   ],
   "duracao": 12,
   "instrucao": "São seis partes curtas. As quatro primeiras são só de toque. Nas duas últimas você escreve um pouco.",
   "recurso": "Texto da aula. Funciona sem internet.",
   "ferramenta": "Seus toques e respostas curtas.",
   "evidencia": "Respostas guardadas do jeito que você escreveu.",
   "blocos": [
    {
     "id": "a",
     "titulo": "1. O celular vibrou",
     "texto": [
      "O celular vibra na mochila. Você sente o tremor e pensa: \"chegou mensagem\".",
      "Aconteceram três coisas, uma depois da outra:",
      "**Estímulo** é o que chega até você. Aqui, a vibração.",
      "**Percepção** é o que você sente. Aqui, o tremor.",
      "**Inferência** é o que você conclui. Aqui, \"chegou mensagem\".",
      "A conclusão pode estar errada: talvez fosse o alarme. O tremor que você sentiu continua igual."
     ],
     "itens": [
      {
       "id": "i1",
       "texto": "Você sente cheiro de queimado e pensa: \"o arroz queimou\". Qual parte é a inferência?",
       "opcoes": [
        [
         "a",
         "O cheiro no ar"
        ],
        [
         "b",
         "Sentir o cheiro"
        ],
        [
         "c",
         "Pensar que o arroz queimou"
        ]
       ],
       "certo": "c",
       "exp": "O arroz queimado é uma conclusão. Podia ser o pão, ou algo no vizinho."
      }
     ]
    },
    {
     "id": "b",
     "titulo": "2. Primeiro conte o que viu",
     "texto": [
      "No quarto escuro você diz: \"tem alguém ali\". Acende a luz: era um casaco.",
      "Seria mais seguro dizer: \"vejo uma forma alta e escura perto da porta\".",
      "Essa segunda frase conta só o que apareceu. Outra pessoa pode olhar e conferir. Isso se chama **observação**."
     ],
     "itens": [
      {
       "id": "i2",
       "texto": "Qual frase é uma observação?",
       "opcoes": [
        [
         "a",
         "O vizinho não lavou a janela"
        ],
        [
         "b",
         "O vidro tem marcas brancas no canto de baixo"
        ],
        [
         "c",
         "A chuva sujou a janela"
        ]
       ],
       "certo": "b",
       "exp": "As marcas brancas dá para ver e conferir. As outras frases já dizem quem ou o que causou."
      }
     ]
    },
    {
     "id": "c",
     "titulo": "3. Você não vê tudo",
     "texto": [
      "Conte quantas letras A existem nesta linha. Leia uma vez só:",
      "**A  O  A  E  U  A  I  O  A  E  A**",
      "São cinco. Agora, sem olhar: qual letra vinha depois do I?",
      "Se não lembrou, é normal. Você estava procurando A. A **atenção** escolhe uma parte e deixa o resto de lado."
     ],
     "itens": [
      {
       "id": "i3",
       "texto": "Numa festa, Bia reparou na música e Caio reparou na comida. Os dois contam histórias diferentes. Por quê?",
       "opcoes": [
        [
         "a",
         "Cada um prestou atenção numa coisa"
        ],
        [
         "b",
         "Um deles está mentindo"
        ],
        [
         "c",
         "A festa foi diferente para cada um"
        ]
       ],
       "certo": "a",
       "exp": "A festa foi a mesma. O que mudou foi onde cada um pôs a atenção."
      }
     ]
    },
    {
     "id": "d",
     "titulo": "4. O que você já sabe também conta",
     "texto": [
      "Complete na cabeça: **A _ C**. E agora: **12 _ 14**.",
      "Se no espaço houver um rabisco parecido com B e com 13, você lê \"B\" na primeira linha e \"13\" na segunda. O rabisco é o mesmo.",
      "O que você já sabia ajudou a decidir. Isso é a **experiência**. Ela costuma ajudar, mas às vezes engana."
     ],
     "itens": [
      {
       "id": "i4",
       "texto": "Um mecânico ouve um barulho no carro e já sabe o que é. Quem não entende de carro só ouve um barulho. O que faz a diferença?",
       "opcoes": [
        [
         "a",
         "O volume do barulho"
        ],
        [
         "b",
         "O tipo de carro"
        ],
        [
         "c",
         "A experiência de cada um"
        ]
       ],
       "certo": "c",
       "exp": "O som é o mesmo. O mecânico já aprendeu o que ele costuma significar."
      }
     ]
    },
    {
     "id": "e",
     "titulo": "5. Por que o lápis parece dobrado",
     "texto": [
      "Agora um passo a mais.",
      "A luz bate no lápis e uma parte dela vai até os seus olhos. É assim que você o vê. Nada sai dos olhos.",
      "A luz não anda na água com a mesma velocidade que anda no ar. Ao sair da água inclinada, ela **muda de direção**. O nome disso é **refração**.",
      "A parte de cima do lápis manda luz só pelo ar. A parte de baixo manda luz pela água, pelo vidro e pelo ar. As duas partes parecem desencontradas.",
      "O lápis não mudou. Mudou o caminho da luz."
     ],
     "campos": [
      {
       "id": "refracao",
       "rotulo": "Com suas palavras: por que o lápis parece dobrado?"
      }
     ]
    },
    {
     "id": "f",
     "titulo": "6. Como conferir uma ideia",
     "texto": [
      "Uma ideia que ainda vai ser testada se chama **hipótese**. Temos duas:",
      "**Hipótese 1:** a água entortou o lápis.",
      "**Hipótese 2:** a luz mudou de caminho.",
      "Um bom teste dá resultados diferentes para cada uma. E muda **uma coisa por vez**, para você saber o que fez diferença."
     ],
     "campos": [
      {
       "id": "teste",
       "rotulo": "O que você faria para descobrir qual das duas hipóteses está certa?"
      }
     ]
    }
   ],
   "campos": [
    {
     "id": "explique",
     "rotulo": "Para fechar: conte algo do seu dia. O que você percebeu? O que você concluiu?"
    }
   ],
   "consulta": [
    {
     "id": "palavras",
     "sempre": true,
     "titulo": "As palavras desta unidade",
     "texto": [
      "Volte aqui quando esquecer alguma."
     ],
     "tabela": {
      "cab": [
       "Palavra",
       "O que quer dizer",
       "Exemplo"
      ],
      "linhas": [
       [
        "Estímulo",
        "O que chega até os sentidos",
        "A vibração do celular"
       ],
       [
        "Percepção",
        "O que você sente ou vê",
        "O tremor"
       ],
       [
        "Inferência",
        "O que você conclui",
        "\"Chegou mensagem\""
       ],
       [
        "Observação",
        "O que dá para ver e conferir",
        "\"O vidro tem marcas brancas\""
       ],
       [
        "Atenção",
        "Escolher uma parte e deixar o resto",
        "Contar só as letras A"
       ],
       [
        "Hipótese",
        "Uma ideia que ainda vai ser testada",
        "\"A água entortou o lápis\""
       ],
       [
        "Refração",
        "A luz muda de direção ao passar da água para o ar",
        "O lápis parece dobrado"
       ]
      ]
     }
    },
    {
     "id": "fundo-olho",
     "titulo": "Mais a fundo: da luz ao cérebro",
     "texto": [
      "A luz do ambiente incide no lápis. Parte dela é espalhada em várias direções. Alguns raios chegam ao olho. A córnea e o cristalino ajudam a focalizar a luz na retina. A pupila é a abertura por onde a luz entra.",
      "Na retina, bastonetes e cones respondem à luz. A energia luminosa desencadeia alterações químicas que modificam a atividade elétrica dessas células. Essa conversão é a **transdução**. Circuitos da retina já transformam os sinais. Os axônios das células ganglionares formam o nervo óptico.",
      "A principal via visual passa pelo tálamo e chega ao córtex visual. Redes interligadas participam da análise de contrastes, bordas, posição e movimento. Reconhecer um lápis também mobiliza experiência anterior. Não existe um pequeno observador dentro da cabeça olhando uma fotografia."
     ]
    },
    {
     "id": "fundo-refracao",
     "titulo": "Mais a fundo: a refração e uma conta",
     "texto": [
      "A luz se propaga com velocidades diferentes no ar e na água. Ao atravessar obliquamente uma interface entre esses meios, ela muda de direção. Chamamos esse fenômeno de **refração**.",
      "Imagine uma linha perpendicular à superfície no ponto de passagem. Essa linha é a normal. Ao sair da água para o ar, um raio oblíquo transmitido se afasta da normal. Na incidência perpendicular, atravessa sem desvio angular. Portanto, mudar de meio não garante uma mudança de direção. Se a inclinação dentro da água for grande demais, a luz nem sai para o ar: ela é refletida de volta para a água (reflexão interna total).",
      "Para construir a posição aparente, prolongue para trás, em linha reta, os raios que chegaram ao observador. Num modelo simples com superfície plana e observação quase perpendicular, eles parecem vir de um ponto mais próximo da superfície. Pontos fora da água têm outro percurso óptico. As partes podem parecer desalinhadas.",
      "**Cuidado com o copo.** Olhando pela lateral, a luz pode passar por água, vidro e ar. A curvatura da parede também altera a imagem. O modelo de uma superfície plana ajuda a pensar, mas não prevê sozinho a fotografia exata do seu copo.",
      "**Uma conta que dá sentido ao modelo.** Para um ponto visto do ar, quase na vertical, através de uma superfície plana: profundidade aparente ≈ profundidade real × índice do ar ÷ índice da água. Com 12 cm, índice do ar ≈ 1,00 e da água ≈ 1,33, obtemos 12 ÷ 1,33 ≈ 9,0 cm. A diferença aparente é de cerca de 3 cm. É um exemplo calculado, não uma medida do seu experimento."
     ]
    },
    {
     "id": "fundo-evidencia",
     "titulo": "Mais a fundo: o que uma experiência mostra",
     "texto": [
      "**Observação:** \"Deste lugar, os contornos parecem desalinhados junto à água.\" **Hipótese:** \"A mudança do percurso da luz contribui para o desalinhamento.\" **Modelo:** raios que mudam de direção nas interfaces permitem prever posições aparentes. **Previsão:** alterar o ponto de vista pode alterar o desalinhamento aparente. **Evidência:** registros comparáveis obtidos nas condições descritas, inclusive resultados inesperados. **Conclusão:** afirmação limitada ao que os registros permitem decidir entre as alternativas.",
      "Uma câmera também recebe luz que já percorreu o sistema óptico. Se a foto mostrar o desalinhamento, isso indica que o padrão pode ser registrado por outro detector. Para decidir se o lápis mudou fisicamente, convém obter uma medida da sua forma por outro procedimento.",
      "**O que ainda se discute?** Há evidências de que tarefa e contexto influenciam respostas. Localizar o efeito é mais difícil: uma expectativa pode orientar o olhar, alterar uma decisão, influenciar uma lembrança ou, em certas condições, afetar o processamento perceptivo. Um relato isolado não separa essas alternativas. Modelos de inferência perceptiva descrevem como sinais ambíguos e regularidades aprendidas podem sustentar interpretações, sem exigir contas conscientes. A extensão em que crenças alteram diretamente a experiência visual continua em debate."
     ]
    },
    {
     "id": "historia",
     "titulo": "Mais a fundo: uma breve história",
     "texto": [
      "**Século X.** Ibn Sahl usou uma relação geométrica equivalente à lei da refração, séculos antes da formulação europeia.",
      "**Século XI.** Ibn al-Haytham estudou como a luz que vem dos objetos chega ao olho. Perguntar pelo caminho da luz abriu a possibilidade de variar iluminação e abertura para investigar a visão.",
      "**Século XVII.** A relação matemática associada a Snell e Descartes permitiu calcular ângulos de refração. A pergunta passou a incluir \"quanto o raio muda de direção?\".",
      "**Século XIX.** Helmholtz propôs que a experiência participa de inferências inconscientes sobre as causas dos sinais sensoriais. A ideia ajuda a formular hipóteses sobre sinais ambíguos.",
      "**1999.** Simons e Chabris estudaram a detecção de eventos inesperados durante uma tarefa de atenção. Dos 192 participantes, 46% não notaram o evento. Omissões em tarefas específicas não autorizam concluir que toda pessoa ignorará o mesmo evento.",
      "Investigue: qual dessas abordagens ajuda a explicar a imagem registrada por uma câmera? Qual ajuda a explicar por que duas pessoas descrevem detalhes diferentes da mesma foto?"
     ]
    },
    {
     "id": "glossario",
     "titulo": "Mais a fundo: de onde vêm as palavras",
     "texto": [
      "As raízes ajudam a lembrar os termos; o uso científico atual pode ser diferente do sentido antigo. A separação entre sensação e percepção é didática: manuais introdutórios chamam de sensação a detecção pelos receptores e de percepção a organização e interpretação, mas no sistema nervoso o processamento é contínuo. Raízes latinas e gregas conferidas no Online Etymology Dictionary em 22/12/2026; o caminho de cada palavra até o português não foi conferido em dicionário de língua portuguesa."
     ],
     "tabela": {
      "cab": [
       "Termo",
       "Raiz",
       "Uso na unidade"
      ],
      "linhas": [
       [
        "Estímulo",
        "Latim stimulus, aguilhão (vara pontuda)",
        "Variação física ou química capaz de atuar num receptor."
       ],
       [
        "Sensação",
        "Latim medieval sensatio, de sensus, sentido",
        "Experiência sensorial elementar, distinguida aqui para fins didáticos."
       ],
       [
        "Percepção",
        "Latim perceptio, de percipere, tomar por inteiro",
        "Organização e experiência de informação sensorial."
       ],
       [
        "Atenção",
        "Latim attentio, de attendere, estender em direção a",
        "Priorização de informação ou tarefa."
       ],
       [
        "Observação",
        "Latim observare, vigiar, notar",
        "Registro deliberado de algo sob condições descritas."
       ],
       [
        "Inferência",
        "Latim inferre, levar para dentro; concluir",
        "Passagem de indícios a uma conclusão."
       ],
       [
        "Hipótese",
        "Grego hypóthesis, o que se põe por baixo; base, suposição",
        "Explicação provisória que orienta previsões."
       ],
       [
        "Modelo",
        "Italiano modello, do latim modulus, pequena medida",
        "Representação seletiva usada para explicar ou prever."
       ],
       [
        "Evidência",
        "Latim evidentia, clareza; de videre, ver",
        "Informação relevante para avaliar uma afirmação."
       ],
       [
        "Refração",
        "Latim tardio refractio, de refringere, quebrar",
        "Mudança de propagação da luz ao passar entre meios."
       ],
       [
        "Transdução",
        "Latim transducere, conduzir através",
        "Conversão de um estímulo em alteração de sinal biológico."
       ],
       [
        "Ilusão",
        "Latim illusio, zombaria, engano; de illudere, brincar com",
        "Experiência que diverge de uma propriedade definida por comparação independente."
       ]
      ]
     }
    }
   ],
   "pistas": [
    "Pense em três momentos: o que chegou até você, o que você sentiu e o que você pensou.",
    "No celular: vibração, tremor, \"chegou mensagem\". Faça igual com o seu exemplo.",
    "Para testar uma conclusão, procure algo que seria diferente se ela estivesse errada."
   ]
  },
  {
   "id": "u01-relato-causa",
   "camada": "principal",
   "tipo": "classificar",
   "icone": "✎",
   "titulo": "Exercício: vi ou concluí?",
   "objetivo": "Separar o que apareceu do que foi concluído.",
   "objetivos": [
    "o1",
    "o2"
   ],
   "duracao": 5,
   "instrucao": "Seis frases sobre o lápis no copo. Toque em \"Vi\" se a frase só conta o que apareceu. Toque em \"Concluí\" se ela já explica o motivo.",
   "recurso": "Seis frases curtas.",
   "ferramenta": "Dois botões por frase.",
   "evidencia": "A primeira escolha de cada frase fica guardada.",
   "opcoes": [
    [
     "registro",
     "Vi"
    ],
    [
     "interpretacao",
     "Concluí"
    ]
   ],
   "itens": [
    {
     "id": "g1",
     "texto": "1. O lápis parece dobrado perto da água.",
     "certo": "registro",
     "exp": "A frase só conta o que aparece."
    },
    {
     "id": "g2",
     "texto": "2. A água entortou o lápis.",
     "certo": "interpretacao",
     "exp": "A frase diz o motivo. Ninguém viu a água entortar nada."
    },
    {
     "id": "g3",
     "texto": "3. Na foto, a ponta do lápis está à direita da marca.",
     "certo": "registro",
     "exp": "Dá para olhar a foto e conferir."
    },
    {
     "id": "g4",
     "texto": "4. A ponta mudou de lugar porque o lápis escorregou.",
     "certo": "interpretacao",
     "exp": "Escorregar é um motivo possível. Ainda falta conferir."
    },
    {
     "id": "g5",
     "texto": "5. Mudei de cadeira e a dobra pareceu menor.",
     "certo": "registro",
     "exp": "Conta o que apareceu antes e depois. Não diz o motivo."
    },
    {
     "id": "g6",
     "texto": "6. Minha amiga não falou da ponta porque estava distraída.",
     "certo": "interpretacao",
     "exp": "Talvez ela tenha visto e não quis contar. \"Distraída\" é uma conclusão."
    }
   ],
   "depois": "Dica para a vida: quando uma frase tem \"porque\", quase sempre há uma conclusão ali.",
   "camposDepois": [
    {
     "id": "hipotese-testavel",
     "rotulo": "Quer ir além? Escolha uma conclusão da lista e diga como você faria para conferir.",
     "opcional": true
    }
   ],
   "pistas": [
    "Pergunte: outra pessoa, no mesmo lugar, veria isso também?",
    "Procure palavras como \"porque\", \"entortou\" ou \"escorregou\". Elas costumam indicar um motivo."
   ]
  },
  {
   "id": "u01-fontes",
   "camada": "principal",
   "tipo": "fontes",
   "icone": "📚",
   "titulo": "Teste seu olho",
   "objetivo": "Medir o próprio engano e ver para que serve um instrumento.",
   "objetivos": [
    "o2",
    "o3"
   ],
   "duracao": 10,
   "instrucao": "Faça só o primeiro. Os outros são opcionais, para quando quiser ir mais fundo.",
   "recurso": "Uma demonstração na internet, ou papel e régua.",
   "ferramenta": "Seu olho e uma régua.",
   "evidencia": "Seu palpite, o resultado e o que você aprendeu.",
   "campos": [
    {
     "id": "previsao",
     "rotulo": "Antes de começar: você acha que vai acertar o tamanho só olhando?"
    },
    {
     "id": "ml-resultado",
     "rotulo": "Quanto você errou? (Anote o número. Se fez no papel, as duas medidas.)"
    },
    {
     "id": "acrescentou",
     "rotulo": "O que a régua mostrou que o olho não mostrou?"
    }
   ],
   "posicaoMateriais": 1,
   "materiais": [
    {
     "ref": "pc-muller-lyer",
     "funcao": "Teste com duas linhas: seu olho acerta o tamanho?",
     "minutos": "8",
     "extensao": "Auditoria de 21/12/2026: página oficial (interação \"Show result\", atualização de 27/11/2026, citação de Amir e Firestone, 2025). Sem aviso de licença: só o link, nada é copiado para o app.",
     "alternativaManual": "Sem internet: peça a alguém que desenhe duas linhas do mesmo tamanho. Numa, pontas de seta para dentro; na outra, para fora. Diga qual parece maior. Depois meça com a régua.",
     "roteiro": {
      "antes": "Você acha que acerta o tamanho só olhando?",
      "durante": "Arraste a seta até onde parece ser o meio. Toque em \"Show result\" (mostrar resultado). Anote quanto você errou.",
      "depois": "Mesmo sabendo a resposta, a linha ainda parece diferente? Isso é normal."
     }
    },
    {
     "ref": "pc-invivo-ilusoes",
     "opcional": true,
     "funcao": "Leitura fácil: cinco imagens que enganam o cérebro.",
     "minutos": "8",
     "extensao": "Conferência de 23/12/2026: página oficial da Fiocruz, autoria, data e as cinco ilusões. Só o link, nada é copiado para o app.",
     "trecho": "O começo e as imagens 3 (esposa ou sogra) e 5 (linhas paralelas).",
     "roteiro": {
      "antes": "Na imagem 3, quem você acha que vai ver primeiro: uma moça ou uma senhora?",
      "durante": "Na imagem 5, as linhas parecem tortas? Diga o que você vê e o que a régua mostraria.",
      "depois": "Na imagem 3 não há resposta certa. Por que duas pessoas podem ver coisas diferentes?"
     }
    },
    {
     "ref": "pc-ufmg-lua",
     "opcional": true,
     "funcao": "Por que a Lua parece maior perto do horizonte? Um teste para fazer no céu.",
     "minutos": "6",
     "extensao": "Conferência de 23/12/2026: página oficial da UFMG, autoria, data, seções e os três testes. Só o link, nada é copiado para o app.",
     "trecho": "\"Ilusão de Ebbinghaus\" e \"Como provar que esse fenômeno realmente é uma ilusão?\".",
     "roteiro": {
      "antes": "A Lua fica maior quando está perto do horizonte? Dê um palpite.",
      "durante": "Ache os três jeitos de conferir: com o dedo, com um tubo de papel e com fotos.",
      "depois": "Qual dos três você faria hoje? O que precisa ficar igual nas duas vezes?"
     }
    },
    {
     "ref": "pc-ilusoes",
     "funcao": "Para ir mais fundo: um texto sobre por que somos enganados pelos sentidos. A linguagem é mais difícil; pode pular e voltar depois.",
     "minutos": "8 (só o começo)",
     "extensao": "Auditoria de 21/12/2026: página oficial na SciELO, títulos das seções, licença CC BY-NC 4.0 e as frases sobre Helmholtz e sobre os três tipos de ilusão. A auditoria não leu o texto inteiro.",
     "trecho": "Só o Resumo e a Introdução.",
     "alternativaManual": "Sem internet: leia \"Mais a fundo: da luz ao cérebro\", na etapa da Aula.",
     "roteiro": {
      "antes": "Quando vemos uma ilusão, o engano está na luz, no olho ou no cérebro? Dê um palpite.",
      "durante": "Marque uma frase que você entendeu bem e uma que não entendeu.",
      "depois": "Conte a frase que você entendeu para outra pessoa, com suas palavras."
     },
     "opcional": true
    },
    {
     "ref": "pc-simons-atencao",
     "opcional": true,
     "funcao": "Vídeo curto sobre atenção, em inglês. Dá para acompanhar sem entender tudo.",
     "minutos": "2",
     "extensao": "Auditoria de 21/12/2026: existência e duração (cerca de 1 min 21 s) conferidas em páginas que indicam o vídeo; o vídeo em si não foi assistido pela auditoria (reconferência pendente).",
     "roteiro": {
      "antes": "Se você já conhece este vídeo, a surpresa não funciona. Anote isso.",
      "durante": "Conte os passes de bola, como o vídeo pede.",
      "depois": "Você deixou de ver alguma coisa? O quê?"
     }
    },
    {
     "ref": "pc-bach-mascara",
     "opcional": true,
     "funcao": "Uma máscara vista por dentro que parece um rosto normal.",
     "minutos": "5",
     "extensao": "Auditoria de 21/12/2026: página oficial e descrição da demonstração (atualizada em 24/01/2026).",
     "roteiro": {
      "antes": "Saber que é uma máscara vai mudar o que você vê?",
      "durante": "Olhe a máscara girar. Quando ela parece um rosto comum?",
      "depois": "Você já viu milhares de rostos. Como isso ajudou a enganar você?"
     }
    },
    {
     "ref": "pc-bach-adelson",
     "opcional": true,
     "funcao": "Dois quadrados que parecem de cores diferentes.",
     "minutos": "5",
     "extensao": "Auditoria de 21/12/2026: página oficial e interações (\"Draw cover\", \"Animate\").",
     "roteiro": {
      "antes": "Os quadrados A e B têm a mesma cor? Dê um palpite.",
      "durante": "Ligue \"Draw cover\" (cobrir o resto) e compare os dois.",
      "depois": "O que mudou quando o resto do desenho sumiu?"
     }
    }
   ],
   "pistas": [
    "O olho compara a linha com o que está em volta dela.",
    "A régua mede só o comprimento. Ela não explica por que a linha parece maior."
   ]
  },
  {
   "id": "u01-laboratorio",
   "camada": "principal",
   "tipo": "laboratorio",
   "icone": "🔬",
   "titulo": "Experiência: o lápis no copo",
   "objetivo": "Fazer um teste mudando uma coisa por vez.",
   "objetivos": [
    "o3",
    "o1"
   ],
   "duracao": 15,
   "instrucao": "Você vai olhar o lápis em quatro situações. Anote cada uma antes de passar para a próxima. Se algo não sair como esperava, anote também: isso vale.",
   "recurso": "Copo transparente, água, lápis e régua. Deixe o celular longe da água.",
   "ferramenta": "Seus olhos e a régua. Foto é opcional.",
   "evidencia": "Seu palpite, o que viu em cada situação e sua conclusão.",
   "origem": "criar",
   "semIA": "Funciona sem internet e sem IA. Não tem os materiais? Faça depois, sem pressa.",
   "campos": [
    {
     "id": "previsao",
     "rotulo": "Palpite: o que faz o lápis parecer dobrado? O que você espera ver?"
    },
    {
     "id": "seco",
     "rotulo": "1. Copo vazio, olhando de lado: como o lápis aparece?"
    },
    {
     "id": "agua",
     "rotulo": "2. Copo com água, do mesmo lugar: o que mudou?"
    },
    {
     "id": "lado",
     "rotulo": "3. Ainda com água, olhando de outro lugar: o que mudou?"
    },
    {
     "id": "regua",
     "rotulo": "4. Fora da água, encostado na régua: o lápis está reto?"
    },
    {
     "id": "conclusao",
     "rotulo": "Conclusão: o que faz o lápis parecer dobrado? E o que a régua não conseguiu mostrar?"
    }
   ],
   "modelo": "Um jeito possível de responder. Sem água, o lápis aparece inteiro. Com água, a parte de baixo parece fora do lugar. Quando você muda de posição, a dobra muda também. Fora da água, a régua mostra que ele está reto. Isso combina com a ideia de que a luz mudou de caminho. A régua tem um limite: ela não mediu o lápis enquanto ele estava dentro da água.",
   "pistas": [
    "Entre a situação 1 e a 2, o que você mudou? Só a água.",
    "Se a água entortasse o lápis, a dobra mudaria só porque você trocou de lugar?"
   ]
  },
  {
   "id": "u01-sintese",
   "camada": "principal",
   "tipo": "registro",
   "icone": "✍",
   "titulo": "Conte o que você aprendeu",
   "objetivo": "Explicar e defender uma ideia com suas palavras.",
   "objetivos": [
    "o1",
    "o2",
    "o3"
   ],
   "duracao": 10,
   "instrucao": "Escreva como se explicasse a um amigo. Frases curtas bastam. Só depois volte à aula para conferir.",
   "recurso": "Sua memória.",
   "ferramenta": "Os campos abaixo.",
   "evidencia": "Seu texto, guardado do jeito que você escreveu.",
   "campos": [
    {
     "id": "sintese",
     "rotulo": "Antes eu achava que… Agora eu entendo que…"
    },
    {
     "id": "atencao-experiencia",
     "rotulo": "Por que duas pessoas podem contar a mesma cena de jeitos diferentes? Dê dois motivos."
    },
    {
     "id": "defesa",
     "rotulo": "Desafio: um amigo diz \"eu vi, então é verdade\". Você concorda? Dê um motivo e um exemplo."
    },
    {
     "id": "duvida",
     "rotulo": "Que dúvida ficou? (Pode escrever \"nenhuma\".)"
    },
    {
     "id": "idiomas",
     "rotulo": "Quer treinar idiomas? Escreva \"It looks bent\" (parece torto) e diga a diferença entre looks (parece) e is (é).",
     "opcional": true
    }
   ],
   "consulta": [
    {
     "id": "idiomas",
     "titulo": "Idiomas em contexto: percepção, perception, 知觉",
     "texto": [
      "Inglês: I see a pencil. (Eu vejo um lápis.) It looks bent. (Ele parece torto.) Is it really bent? (Ele está mesmo torto?) Em looks bent, a palavra looks marca aparência.",
      "Mandarim: 我看见一支铅笔。 Wǒ kànjiàn yì zhī qiānbǐ. (Vejo um lápis.) 铅笔看起来是弯的。 Qiānbǐ kàn qǐlai shì wān de. (O lápis parece torto.) 看起来 indica como algo parece. 支 é o classificador usado para um lápis. 一 (yī) é pronunciado yì antes de 支; em 看起来, o 来 costuma ser átono.",
      "Pratique: cubra as traduções, leia em voz alta, diga em inglês \"vejo água\" e escreva o caractere de água. Confira com I see water e 水. Isto não dá XP nem conta como domínio acadêmico; a prática ampliada fica na área Idiomas."
     ],
     "tabela": {
      "cab": [
       "Português",
       "Inglês",
       "Mandarim"
      ],
      "linhas": [
       [
        "percepção",
        "perception",
        "知觉 · zhījué"
       ],
       [
        "atenção",
        "attention",
        "注意力 · zhùyìlì"
       ],
       [
        "água",
        "water",
        "水 · shuǐ"
       ],
       [
        "lápis",
        "pencil",
        "铅笔 · qiānbǐ"
       ],
       [
        "ver",
        "see",
        "看见 · kànjiàn"
       ],
       [
        "dobrado ou curvo",
        "bent",
        "弯的 · wān de"
       ]
      ]
     }
    }
   ],
   "pistas": [
    "Comece pelo lápis: o que você viu e o que você concluiu?",
    "Para os dois motivos, lembre da linha de letras A e do rabisco entre 12 e 14."
   ]
  },
  {
   "id": "u01-avaliacao",
   "camada": "principal",
   "tipo": "avaliacao",
   "icone": "✓",
   "titulo": "Pronto, estudei",
   "objetivo": "Mostrar o que você aprendeu numa situação nova.",
   "objetivos": [
    "o1",
    "o2",
    "o3"
   ],
   "duracao": 5,
   "instrucao": "1. Copie o resumo. 2. Cole na conversa com o professor (ChatGPT) e escreva \"Pronto, estudei\". 3. Responda à pergunta nova sem olhar a aula. 4. Volte aqui e anote o que o professor disse.",
   "recurso": "O resumo do que você fez. Ele não leva senhas nem chaves.",
   "ferramenta": "Botão \"Copiar resumo para avaliação\".",
   "evidencia": "O retorno do professor, com data. Terminar as etapas não dá nota: o domínio vem de resolver uma situação nova sem ajuda."
  }
 ],
 "aprofundamento": [
  {
   "id": "u01-ap-relatos",
   "camada": "aprofundamento",
   "tipo": "registro",
   "icone": "🎬",
   "titulo": "Duas pessoas, a mesma cena",
   "objetivo": "Ver como a atenção muda o que cada um conta.",
   "objetivos": [
    "o2"
   ],
   "duracao": 20,
   "instrucao": "Mostre a mesma foto a duas pessoas, pelo mesmo tempo. Peça a uma que repare nas cores e à outra nas formas. Depois peça que cada uma conte o que viu, sem ouvir a outra. Compare. Lembre: com só duas pessoas, a diferença também pode ser do jeito de cada uma.",
   "recurso": "Uma foto ou cena qualquer e duas pessoas. Opcional: o filme Rashomon (pc-f-rashomon; ficção, não é evidência).",
   "ferramenta": "Tabela simples: detalhe, relato 1, relato 2, hipótese.",
   "evidencia": "Lista de divergências com hipóteses, guardada como original.",
   "campos": [
    {
     "id": "divergencias",
     "rotulo": "O que as duas contaram igual? O que só uma contou? Por quê, na sua opinião?"
    }
   ]
  },
  {
   "id": "u01-ap-optica",
   "camada": "aprofundamento",
   "tipo": "registro",
   "icone": "🔍",
   "titulo": "Copo redondo e copo reto",
   "objetivo": "Ver se o formato do copo muda a imagem.",
   "objetivos": [
    "o3"
   ],
   "duracao": 20,
   "instrucao": "Faça a experiência do lápis num copo redondo e num pote de lados retos. Tente deixar a água na mesma altura e o lápis na mesma posição.",
   "recurso": "Dois recipientes transparentes, água, lápis. Opcional: pc-macedo-refracao (Revista Brasileira de Ensino de Física, 2017).",
   "ferramenta": "Desenho ou foto das duas montagens.",
   "evidencia": "Comparação registrada, com o que mudou além da curvatura.",
   "campos": [
    {
     "id": "comparacao",
     "rotulo": "O que mudou na imagem? O que mais mudou além do formato?"
    }
   ]
  },
  {
   "id": "u01-ap-idiomas",
   "camada": "aprofundamento",
   "tipo": "registro",
   "icone": "文",
   "titulo": "Percepção, perception, 知觉 (zhījué)",
   "objetivo": "Relacionar o conceito nas três línguas.",
   "objetivos": [
    "o1"
   ],
   "duracao": 10,
   "instrucao": "Escreva uma frase curta com percepção, outra com perception e copie 知觉 (zhījué). Isso não conta para o domínio da unidade; a prática de idiomas fica na área Idiomas.",
   "recurso": "Tabela de idiomas da etapa de Síntese e a área Idiomas.",
   "ferramenta": "Campo abaixo e a área Idiomas.",
   "evidencia": "Frases guardadas como originais.",
   "campos": [
    {
     "id": "frases",
     "rotulo": "Minhas frases"
    }
   ]
  },
  {
   "id": "u01-ap-abath",
   "camada": "aprofundamento",
   "tipo": "registro",
   "icone": "📘",
   "titulo": "Leitura difícil: crença e percepção",
   "objetivo": "Ver como a filosofia trata o assunto (ponte para a próxima unidade).",
   "objetivos": [
    "o2"
   ],
   "duracao": 30,
   "instrucao": "Este texto é avançado. Leia o resumo e a seção 1. Se quiser continuar, leia na seção 2 a parte sobre as linhas que enganam (Müller-Lyer). Anote o trecho que você leu.",
   "recurso": "pc-abath, Crença e Percepção (Compêndio em Linha; nível alto para o início).",
   "ferramenta": "Biblioteca.",
   "evidencia": "Argumento reconstruído, com a seção lida.",
   "campos": [
    {
     "id": "ideia",
     "rotulo": "Uma ideia do texto, com suas palavras, e uma dúvida"
    }
   ]
  },
  {
   "id": "u01-transferencia",
   "camada": "aprofundamento",
   "tipo": "registro",
   "icone": "↗",
   "titulo": "Use em outras situações",
   "objetivo": "Usar as mesmas ideias com som, céu e sala de aula.",
   "objetivos": [
    "o1",
    "o2",
    "o3"
   ],
   "duracao": 20,
   "instrucao": "Escolha uma situação e responda. É treino: não serve como prova, porque você já viu as perguntas.",
   "recurso": "As três situações abaixo.",
   "ferramenta": "Campos abaixo.",
   "evidencia": "Respostas guardadas como originais.",
   "pontos": [
    "Som: você ouve um estrondo e pensa que vai chover. O que você ouviu? O que você concluiu? Dê outra explicação possível.",
    "Céu: o Sol parece andar durante a tarde. Marque a sombra de uma vareta em horários diferentes. O que as marcas mostram? **Nunca olhe direto para o Sol.**",
    "Sala de aula: uma criança diz que um objeto longe \"ficou menor\". Que pergunta você faria? Como usaria a régua?"
   ],
   "campos": [
    {
     "id": "som",
     "rotulo": "Som"
    },
    {
     "id": "astronomia",
     "rotulo": "Céu",
     "opcional": true
    },
    {
     "id": "docencia",
     "rotulo": "Sala de aula",
     "opcional": true
    }
   ]
  }
 ],
 "recuperacao": [
  {
   "id": "u01-rec-relato",
   "camada": "recuperacao",
   "tipo": "registro",
   "icone": "↺",
   "titulo": "Reforço A: separar o que vi do que concluí",
   "objetivo": "Separar o que apareceu do motivo.",
   "objetivos": [
    "o1"
   ],
   "duracao": 5,
   "aparecequando": "erros:u01-relato-causa",
   "instrucao": "Escreva duas frases sobre o lápis. A primeira começa com \"Eu vejo…\". A segunda começa com \"Eu acho que é porque…\".",
   "recurso": "O exercício \"Vi ou concluí?\".",
   "ferramenta": "Campo abaixo.",
   "evidencia": "Suas duas frases.",
   "campos": [
    {
     "id": "duas-frases",
     "rotulo": "Minhas duas frases"
    },
    {
     "id": "erro",
     "rotulo": "O que eu tinha confundido",
     "opcional": true
    }
   ]
  },
  {
   "id": "u01-rec-estimulo",
   "camada": "recuperacao",
   "tipo": "registro",
   "icone": "↺",
   "titulo": "Reforço B: do som até a conclusão",
   "objetivo": "Separar o que chega, o que se sente e o que se conclui.",
   "objetivos": [
    "o1"
   ],
   "duracao": 5,
   "instrucao": "Pense numa campainha tocando. O que faz o som? O que chega ao ouvido? O que você ouve? O que você conclui?",
   "recurso": "Papel.",
   "ferramenta": "Campo abaixo.",
   "evidencia": "Suas quatro respostas.",
   "campos": [
    {
     "id": "cadeias",
     "rotulo": "As quatro respostas, uma por linha"
    }
   ]
  },
  {
   "id": "u01-rec-atencao",
   "camada": "recuperacao",
   "tipo": "registro",
   "icone": "↺",
   "titulo": "Reforço C: atenção ou experiência?",
   "objetivo": "Separar onde você olhou do que você já sabia.",
   "objetivos": [
    "o2"
   ],
   "duracao": 5,
   "instrucao": "Olhe uma estante procurando a cor azul. Depois olhe de novo procurando um nome. O que mudou foi a sua atenção. Agora pense numa sigla que você conhece e um amigo não. Aí o que muda é a experiência.",
   "recurso": "Uma estante ou prateleira.",
   "ferramenta": "Campo abaixo.",
   "evidencia": "Seus dois exemplos.",
   "campos": [
    {
     "id": "estante",
     "rotulo": "Um exemplo de atenção e um de experiência"
    }
   ]
  },
  {
   "id": "u01-rec-variaveis",
   "camada": "recuperacao",
   "tipo": "registro",
   "icone": "↺",
   "titulo": "Reforço D: mudar uma coisa por vez",
   "objetivo": "Mudar um fator por vez.",
   "objetivos": [
    "o3"
   ],
   "duracao": 5,
   "instrucao": "Se você troca a água, a cadeira e a luz juntas, não sabe o que fez diferença. Monte duas comparações. Em cada uma, mude só uma coisa.",
   "recurso": "Suas anotações da experiência.",
   "ferramenta": "Campo abaixo.",
   "evidencia": "Suas duas comparações.",
   "campos": [
    {
     "id": "pares",
     "rotulo": "Comparação 1 e comparação 2"
    }
   ]
  },
  {
   "id": "u01-rec-instrumento",
   "camada": "recuperacao",
   "tipo": "registro",
   "icone": "↺",
   "titulo": "Reforço E: o instrumento também tem limite",
   "objetivo": "Ver que uma foto ou régua não mostra tudo.",
   "objetivos": [
    "o3"
   ],
   "duracao": 5,
   "instrucao": "Fotografe uma régua de frente e depois inclinada. Compare o espaço entre os números nas duas fotos.",
   "recurso": "Régua e câmera do celular.",
   "ferramenta": "Campo abaixo.",
   "evidencia": "O que mudou entre as fotos.",
   "campos": [
    {
     "id": "regua",
     "rotulo": "O que mudou? Onde é melhor colocar a câmera?"
    }
   ]
  },
  {
   "id": "u01-rec-conclusao",
   "camada": "recuperacao",
   "tipo": "registro",
   "icone": "↺",
   "titulo": "Reforço F: não exagere na conclusão",
   "objetivo": "Dizer só o que o teste mostrou.",
   "objetivos": [
    "o3"
   ],
   "duracao": 5,
   "instrucao": "Troque \"sempre acontece\" por uma frase que diga quem olhou, de onde e quantas vezes.",
   "recurso": "Sua conclusão da experiência.",
   "ferramenta": "Campo abaixo.",
   "evidencia": "Sua conclusão reescrita.",
   "campos": [
    {
     "id": "reescrita",
     "rotulo": "Minha conclusão reescrita"
    }
   ]
  }
 ]
}
/* PERCURSO-FIM */
);
