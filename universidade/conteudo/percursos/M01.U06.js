// Percurso interativo de M01.U06 — PILOTO v1 (24/12/2026). Texto em teste: espera o aceite do Flavio.
// Segue o modelo de M01.U01 v3.2 e o Currículo, as Metodologias e o Guia v1.4. Fontes e limites: docs/universidade/m01u02-u08-pareceres.md.
// O guia reservado do avaliador NÃO entra no app. Formato e regras: conteudo/percursos/LEIA-ME.md.
// O bloco entre PERCURSO-INICIO e PERCURSO-FIM precisa ser JSON.
(window.UP_PERCURSOS = window.UP_PERCURSOS || []).push(
/* PERCURSO-INICIO */
{
 "codigo": "M01.U06",
 "versao": 1,
 "rotulo": "v1",
 "estado": "piloto",
 "atualizado": "2026-12-24",
 "titulo": "Hipóteses, teorias e modelos",
 "fonte": "Escrita pelo Claude em 24/12/2026 a partir do Currículo, das Metodologias e do Guia v1.4, no modelo de M01.U01 v3.2. Espera o aceite do Flavio.",
 "aviso": "Modo de teste • Seu progresso fica separado.",
 "pergunta": "Como uma ideia simplificada pode explicar o mundo, e quando devo desconfiar dela?",
 "metaDominio": "D3",
 "objetivos": [
  {
   "id": "o1",
   "texto": "Diferenciar fato, hipótese, teoria e modelo, e julgar um modelo pela finalidade dele.",
   "meta": "D3",
   "criterio": "Num caso novo, separa o que foi visto da explicação e diz para que o modelo serve e o que ele deixa de fora.",
   "critico": "Dizer que uma teoria científica é só um palpite, ou que um modelo é inútil porque simplifica.",
   "aplicar": "Dê um modelo simples e duas tarefas, uma em que ele ajuda e outra em que atrapalha."
  },
  {
   "id": "o2",
   "texto": "Reconhecer uma ideia testável e propor um teste que separe duas explicações.",
   "meta": "D3",
   "criterio": "Escreve duas explicações para um caso novo e acha uma situação em que elas preveem resultados diferentes.",
   "critico": "Propor um teste em que as duas explicações preveem o mesmo resultado.",
   "aplicar": "Dê um fato com duas explicações possíveis. Não diga onde elas discordam."
  },
  {
   "id": "o3",
   "texto": "Usar um modelo para prever, comparar com o resultado e dizer até onde ele vale.",
   "meta": "D3",
   "criterio": "Faz a previsão antes, compara com os números e, se falhar, dá mais de um motivo possível e um modo de conferir.",
   "critico": "Usar o modelo fora das condições testadas sem avisar, ou inventar uma desculpa que nenhum teste alcança.",
   "aplicar": "Dê um modelo, peça a previsão e só depois mostre um resultado que falha."
  }
 ],
 "comoEstudar": "Dê um palpite antes de ler a explicação. Diante de cada ideia, pergunte o que a derrubaria. Se mudar de ideia, escreva a correção: a primeira resposta continua guardada. Você pode dividir a unidade em duas sessões.",
 "revisoesTarefas": [
  {
   "dias": 1,
   "tarefa": "Sem olhar a aula: descreva um modelo que você usa no dia a dia. Para que ele serve? O que ele deixa de fora?"
  },
  {
   "dias": 7,
   "tarefa": "O gato da vizinha some toda tarde. Ideia 1: ele dorme no telhado. Ideia 2: ele visita outra casa.\n1. Escreva uma previsão para cada ideia.\n2. Que teste faria uma delas perder?\n3. Que resultado deixaria as duas de pé?"
  },
  {
   "dias": 30,
   "tarefa": "Uma regra diz: \"a cada 100 metros que subo, a temperatura cai cerca de 0,6 grau\". Na praia faz 26 graus. Você vai a uma cidade a 1.000 metros.\n1. Que temperatura a regra prevê?\n2. O que pode fazer a previsão falhar?",
   "depois": "No alto, fazia 23 graus, e não 20. Era meio-dia, com sol forte.\n1. A regra caiu? Dê duas explicações.\n2. O que você mediria em outro dia para escolher entre elas?"
  },
  {
   "dias": 90,
   "tarefa": "Prepare uma explicação para quem diz \"é só uma teoria\". Que exemplo você usaria? Que pergunta faria antes de explicar? Como saberia se a pessoa mudou de ideia por entender, e não por educação?"
  }
 ],
 "passos": [
  {
   "id": "u06-comeco",
   "camada": "principal",
   "tipo": "registro",
   "icone": "🗺️",
   "titulo": "Observe: o mapa que mente bem",
   "objetivo": "Notar que uma representação simples pode ser útil justamente por deixar coisas de fora.",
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
     "titulo": "A planta da casa",
     "texto": [
      "Lia vai comprar um sofá. Ela desenha a sala num papel: um retângulo de 4 por 3, com a porta marcada.",
      "Um amigo diz: \"esse desenho é falso, porque a sala não é um retângulo de papel\"."
     ],
     "itens": [
      {
       "id": "palpite",
       "texto": "O que você acha do desenho?",
       "opcoes": [
        [
         "a",
         "É falso e não serve"
        ],
        [
         "b",
         "É simples e pode servir"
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
       "texto": "Lia quer saber apenas se o sofá cabe. O que o desenho pôde deixar de fora?",
       "dica": "O que não muda se o sofá cabe ou não?",
       "opcoes": [
        [
         "a",
         "A medida da parede onde o sofá fica"
        ],
        [
         "b",
         "O lugar da porta e para onde ela abre"
        ],
        [
         "c",
         "A cor das paredes e o desenho do piso"
        ]
       ],
       "certo": "c",
       "exp": "Para saber se o sofá cabe, a cor não importa. A medida e a porta importam."
      }
     ]
    },
    {
     "id": "c",
     "titulo": "Outra tarefa",
     "texto": [
      "Agora Lia quer escolher a cor do sofá para combinar com a sala."
     ],
     "itens": [
      {
       "id": "i3",
       "texto": "O mesmo desenho ajuda nisso?",
       "dica": "A informação de que ela precisa está no papel?",
       "opcoes": [
        [
         "a",
         "Sim, porque as medidas estão certas"
        ],
        [
         "b",
         "Não, porque o papel é menor que a sala"
        ],
        [
         "c",
         "Não, porque faltam as cores da sala"
        ]
       ],
       "certo": "c",
       "exp": "O desenho não ficou pior. A pergunta mudou, e ele não guarda essa informação."
      }
     ]
    }
   ]
  },
  {
   "id": "u06-aula",
   "camada": "principal",
   "tipo": "registro",
   "icone": "📖",
   "titulo": "Aprenda: explicar, prever e simplificar",
   "objetivo": "Entender hipótese, teoria, modelo, idealização e o que torna uma ideia testável.",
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
     "titulo": "1. Teoria não é palpite",
     "texto": [
      "No dia a dia, \"tenho uma teoria\" quer dizer \"tenho um palpite\". Na ciência, é outra coisa.",
      "Uma **hipótese** é uma resposta provisória a uma pergunta. Uma **teoria** é um conjunto de ideias ligadas, que explica muitos fatos e já passou por muitos testes.",
      "Mesmo uma teoria forte pode ser corrigida. E ela não vira lei quando é bem testada: uma lei descreve uma regularidade, e uma teoria explica por quê."
     ],
     "itens": [
      {
       "id": "i1",
       "texto": "\"A ideia de que germes causam doenças é só uma teoria.\" O que há de errado nessa frase?",
       "dica": "Que sentido de \"teoria\" a pessoa usou?",
       "opcoes": [
        [
         "a",
         "Ela trata um palpite como se fosse um fato"
        ],
        [
         "b",
         "Ela trata uma explicação testada como palpite"
        ],
        [
         "c",
         "Ela esquece que toda teoria está errada"
        ]
       ],
       "certo": "b",
       "exp": "Na ciência, a palavra não quer dizer chute. A teoria dos germes explica muitos casos e foi testada de muitos modos."
      }
     ],
     "contraste": {
      "ideia": "teoria científica",
      "sim": "\"Doenças contagiosas são causadas por microrganismos.\"",
      "nao": "\"Acho que o João faltou porque está gripado.\"",
      "porque": "A segunda é uma hipótese sobre um caso. A primeira liga e explica muitos."
     }
    },
    {
     "id": "b",
     "titulo": "2. Modelos deixam coisas de fora",
     "texto": [
      "Um **modelo** representa uma parte do mundo para ajudar a pensar. Pode ser um mapa, uma maquete, uma conta ou um programa.",
      "Ele simplifica de propósito. Tratar a Terra como uma bola lisa é uma **idealização**: sabemos que há montanhas, mas a conta fica possível.",
      "A boa pergunta é: este modelo serve **para quê**?"
     ],
     "itens": [
      {
       "id": "i2",
       "texto": "Um globo mostra a Terra com 30 cm. Para que ele serve mal?",
       "dica": "O que some quando a Terra inteira cabe em 30 cm?",
       "opcoes": [
        [
         "a",
         "Ver quais oceanos ficam entre continentes"
        ],
        [
         "b",
         "Achar uma rua dentro da sua cidade"
        ],
        [
         "c",
         "Mostrar por que é dia aqui e noite no Japão"
        ]
       ],
       "certo": "b",
       "exp": "Nessa escala, uma cidade é menor que um ponto. Para oceanos e para dia e noite, ele ajuda."
      }
     ],
     "contraste": {
      "ideia": "modelo",
      "sim": "\"Um boneco para treinar primeiros socorros.\"",
      "nao": "\"Um boneco para enfeitar a estante.\"",
      "porque": "O que faz dele um modelo é o uso: representar um corpo para aprender algo."
     }
    },
    {
     "id": "c",
     "titulo": "3. Uma ideia que se arrisca",
     "texto": [
      "Uma ideia científica precisa se arriscar. Ela diz o que não deveria acontecer.",
      "Se algum resultado possível mostraria que ela está errada, dizemos que ela é **falseável**. Isso não quer dizer que ela é falsa.",
      "\"Vai chover ou não vai chover\" nunca erra. Por isso, também não informa."
     ],
     "itens": [
      {
       "id": "i3",
       "texto": "Qual destas frases se arrisca mais?",
       "dica": "Qual delas poderia ser derrubada amanhã?",
       "opcoes": [
        [
         "a",
         "Um dia destes o tempo deve mudar"
        ],
        [
         "b",
         "Amanhã pode chover ou pode fazer sol"
        ],
        [
         "c",
         "Amanhã vai chover antes do meio-dia"
        ]
       ],
       "certo": "c",
       "exp": "Se der meio-dia de amanhã sem chuva aqui, essa previsão falhou. \"Um dia destes\" não diz quando, e \"chuva ou sol\" aceita os dois resultados."
      }
     ],
     "contraste": {
      "ideia": "ideia falseável",
      "sim": "\"Este ímã levanta dez clipes.\"",
      "nao": "\"Este ímã tem uma força que nenhum aparelho detecta.\"",
      "porque": "No segundo caso, nenhum resultado contaria contra."
     }
    },
    {
     "id": "d",
     "titulo": "4. Quando a previsão falha",
     "texto": [
      "Em 1846, a órbita estranha de Urano levou à previsão de um planeta desconhecido. Procuraram, e lá estava Netuno.",
      "Mercúrio também tinha um desvio. O astrônomo Le Verrier propôs outro planeta, Vulcano. Procuraram por anos e não acharam.",
      "Desta vez, o que mudou foi a teoria. A relatividade geral, de Einstein, explicou a órbita sem planeta novo."
     ],
     "itens": [
      {
       "id": "i4",
       "texto": "O que os dois casos mostram, juntos?",
       "dica": "Nos dois a previsão falhou. O conserto foi no mesmo lugar?",
       "opcoes": [
        [
         "a",
         "O erro pode estar num detalhe ou na teoria"
        ],
        [
         "b",
         "Toda previsão que falha derruba a teoria"
        ],
        [
         "c",
         "Basta criar um planeta para salvar a teoria"
        ]
       ],
       "certo": "a",
       "exp": "Com Urano, faltava um planeta na conta. Com Mercúrio, a própria teoria precisou mudar. Só investigando se descobre."
      }
     ],
     "campos": [
      {
       "id": "falha",
       "rotulo": "Você previu que o ônibus chegaria às 8h, e ele não veio. Dê uma explicação que mantém a sua ideia e outra que a derruba. Como conferir?",
       "exemplo": "Mantém: hoje houve um acidente. Derruba: o horário mudou. Confiro olhando o aplicativo e o que acontece amanhã."
      }
     ]
    },
    {
     "id": "e",
     "titulo": "5. Duas explicações, uma pista",
     "texto": [
      "Quando duas ideias explicam o que já vimos, procure uma situação em que elas preveem coisas diferentes.",
      "A luz do corredor apaga sozinha. Ideia 1: há um sensor de movimento. Ideia 2: há um relógio que desliga às dez."
     ],
     "itens": [
      {
       "id": "i5",
       "texto": "Qual teste separa as duas ideias?",
       "dica": "Procure uma situação em que uma diz \"apaga\" e a outra diz \"fica acesa\".",
       "opcoes": [
        [
         "a",
         "Mexer-se no corredor às dez e cinco"
        ],
        [
         "b",
         "Contar as lâmpadas que há no corredor"
        ],
        [
         "c",
         "Olhar a luz apagada depois da meia-noite"
        ]
       ],
       "certo": "a",
       "exp": "Se for sensor, ela acende com o movimento. Se for relógio, continua apagada. À meia-noite, sem ninguém, as duas preveem o escuro."
      }
     ],
     "contraste": {
      "ideia": "teste que separa",
      "sim": "\"Uma prevê que sobe; a outra, que desce.\"",
      "nao": "\"As duas preveem que sobe.\"",
      "porque": "No segundo caso, ver subir não ajuda a escolher."
     }
    },
    {
     "id": "f",
     "titulo": "6. Até onde vale?",
     "texto": [
      "Um modelo funciona bem em certas condições, que os testes ajudam a descobrir. Usar fora delas é um risco. O conjunto dessas condições é o **domínio de validade**.",
      "Um bebê dobra de peso em poucos meses. Se continuasse assim, aos cinco anos pesaria mais que um caminhão.",
      "Quando dois modelos explicam igualmente bem, muitos preferem o mais simples. É um bom começo, não uma prova."
     ],
     "itens": [
      {
       "id": "i6",
       "texto": "Um programa de computador simulou o trânsito e acertou em dias úteis. Alguém o usa para o carnaval. Qual é o cuidado?",
       "dica": "As condições em que ele foi testado são as mesmas?",
       "opcoes": [
        [
         "a",
         "Confiar, porque ele já foi testado antes"
        ],
        [
         "b",
         "Trocar por um programa mais complicado"
        ],
        [
         "c",
         "Conferir se ele acerta em dias diferentes"
        ]
       ],
       "certo": "c",
       "exp": "No carnaval, as ruas fecham e os horários mudam. O acerto antigo não garante o novo."
      }
     ],
     "campos": [
      {
       "id": "limite",
       "rotulo": "Dê um exemplo de regra que funciona numa situação e falha em outra. O que muda entre as duas?",
       "exemplo": "\"Quanto mais água, melhor para a planta\" funciona na terra seca. No vaso encharcado, falha, porque a raiz fica sem ar."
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
        "Hipótese",
        "Resposta provisória",
        "\"Há um sensor no corredor\""
       ],
       [
        "Teoria",
        "Ideias ligadas que explicam muitos fatos e foram muito testadas",
        "Teoria dos germes"
       ],
       [
        "Modelo",
        "Representação simples, feita para uma finalidade",
        "Mapa do metrô"
       ],
       [
        "Idealização",
        "Simplificação que sabemos não ser exata",
        "Terra como bola lisa"
       ],
       [
        "Falseável",
        "Algum resultado possível a contrariaria",
        "\"Chove antes do meio-dia\""
       ],
       [
        "Simulação",
        "Pôr um modelo para funcionar e ver o resultado",
        "Trânsito no computador"
       ],
       [
        "Domínio de validade",
        "Condições em que o modelo funciona bem o bastante",
        "Dias úteis"
       ]
      ]
     }
    },
    {
     "id": "popper",
     "titulo": "Mais a fundo: Popper e seus críticos",
     "texto": [
      "Karl Popper defendeu que a ciência avança tentando derrubar suas próprias ideias. Mil gansos brancos não provam \"todo ganso é branco\", e um ganso negro derruba a frase.",
      "A crítica: na prática, uma previsão que falha pode ter vários culpados. Um instrumento ruim, uma conta errada ou um planeta desconhecido, como Netuno.",
      "A ideia de Copérnico tinha previsões que ninguém conseguia observar na época. Se ela fosse abandonada logo, teríamos perdido uma boa ideia.",
      "Por isso, muitos olham para o conjunto: a ideia continua fazendo previsões novas que dão certo ou só inventa desculpas?"
     ]
    },
    {
     "id": "pendulo",
     "titulo": "Mais a fundo: a conta do pêndulo",
     "texto": [
      "Um pêndulo é um peso preso num fio. O tempo de ir e voltar se chama período.",
      "Para balanços pequenos, um modelo diz: período ≈ 2 × raiz quadrada do comprimento, com o período em segundos e o comprimento em metros.",
      "Com 1 metro, dá cerca de 2 segundos. Com 25 centímetros, a raiz de 0,25 é 0,5, e dá cerca de 1 segundo.",
      "A massa não aparece na conta. O modelo ignora o ar, o peso do fio e o tamanho do objeto. São idealizações.",
      "A fórmula para balanços pequenos é T ≈ 2π√(L/g). Primeiro divida L por g, depois tire a raiz. Perto da superfície da Terra, em metros e segundos, isso dá perto de 2√L."
     ]
    },
    {
     "id": "simulacao",
     "titulo": "Mais a fundo: o que uma simulação mostra",
     "texto": [
      "Uma simulação mostra o que aconteceria se o modelo estivesse certo. Ela ajuda quando o teste real é caro, perigoso ou lento.",
      "Resultado de simulação não é observação do mundo. Ele precisa ser comparado com medidas.",
      "Três perguntas: que simplificações foram feitas? Com que dados reais ela foi comparada? O resultado muda muito se eu mexer um pouco nos números de entrada?"
     ]
    }
   ],
   "pistas": [
    "Pergunte: que resultado deixaria o autor dessa ideia sem resposta?",
    "Antes de criticar um modelo por ser simples, pergunte para que ele foi feito.",
    "Para escolher entre duas ideias, ache onde elas discordam."
   ]
  },
  {
   "id": "u06-classificar",
   "camada": "principal",
   "tipo": "classificar",
   "icone": "✎",
   "titulo": "Diferencie: o que a frase faz?",
   "objetivo": "Separar o fato observado, a explicação e a previsão que se arrisca.",
   "objetivos": [
    "o1",
    "o2"
   ],
   "duracao": 9,
   "instrucao": "Dona Iara cuida de uma horta. Para cada frase, toque em \"Fato\" se ela conta o que foi visto, em \"Explicação\" se ela diz por que aconteceu e em \"Previsão\" se ela diz o que deve ser visto depois.",
   "recurso": "Seis frases e dois desafios.",
   "ferramenta": "Seus toques e uma frase sua.",
   "evidencia": "A primeira escolha de cada frase e a sua justificativa.",
   "opcoes": [
    [
     "fato",
     "Fato"
    ],
    [
     "explicacao",
     "Explicação"
    ],
    [
     "previsao",
     "Previsão"
    ]
   ],
   "itens": [
    {
     "id": "g1",
     "texto": "1. Três pés de alface amanheceram furados.",
     "certo": "fato",
     "exp": "Foi visto. Não diz quem furou."
    },
    {
     "id": "g2",
     "texto": "2. Iara não viu o que houve à noite. Ela pensa que lagartas comeram as folhas.",
     "certo": "explicacao",
     "exp": "Diz o que causaria os furos. Ainda precisa ser testada."
    },
    {
     "id": "g3",
     "texto": "3. Se eu cobrir dois pés com tela hoje, eles vão amanhecer inteiros.",
     "certo": "previsao",
     "exp": "Diz o que deve ser visto amanhã. Pode dar errado."
    },
    {
     "id": "g4",
     "texto": "4. A cebolinha ao lado não tem nenhum furo.",
     "certo": "fato",
     "exp": "Também foi visto. É uma pista, não uma causa."
    },
    {
     "id": "g5",
     "texto": "5. Amanhã cedo vou achar rastros brilhantes na terra.",
     "certo": "previsao",
     "exp": "Rastro brilhante lembra lesma. A frase se arrisca: se não houver rastro, essa ideia perde força."
    },
    {
     "id": "g6",
     "texto": "6. O cheiro da cebolinha afasta os bichos.",
     "certo": "explicacao",
     "exp": "Tenta explicar por que a cebolinha ficou inteira. Há outras explicações possíveis."
    },
    {
     "id": "m1",
     "texto": "Eram pés parecidos. Os cobertos com tela ficaram inteiros, e vários descobertos ganharam furos novos. O que isso mostra sobre as lagartas?",
     "dica": "A tela impede só a lagarta?",
     "depois": true,
     "opcoes": [
      [
       "a",
       "A tela prova que eram mesmo lagartas"
      ],
      [
       "b",
       "A tela barrou algo, sem dizer o quê"
      ],
      [
       "c",
       "A tela mostra que não eram lagartas"
      ]
     ],
     "certo": "b",
     "exp": "A tela também impede lesma, grilo e passarinho. Para saber qual, é preciso outro teste."
    },
    {
     "id": "m2",
     "texto": "Os pés cobertos também amanheceram furados. Um vizinho diz: \"são lagartas. Com furo ou sem furo, com rastro ou sem rastro, continuo achando que são\". O que impede testar essa ideia?",
     "dica": "Que resultado poderia contrariar o vizinho agora?",
     "depois": true,
     "opcoes": [
      [
       "a",
       "Ele não consegue ver a lagarta à noite"
      ],
      [
       "b",
       "Ele não aceita resultado contrário"
      ],
      [
       "c",
       "Ele escolheu um bicho muito pequeno"
      ]
     ],
     "certo": "b",
     "exp": "Algo difícil de ver ainda pode deixar pistas e ser testado. O problema é não aceitar nenhum resultado contra. Seria melhor dizer: \"se não houver lagarta, ovo nem buraco na tela, eu mudo de ideia\"."
    }
   ],
   "depois": "Uma explicação fica mais forte quando faz uma previsão arriscada e acerta.",
   "camposDepois": [
    {
     "id": "justifique",
     "rotulo": "Ideia A: uma lagarta já vive entre as folhas. Ideia B: uma lesma chega pelo chão à noite. O que você olharia, e o que espera ver em cada caso?",
     "exemplo": "Olho as folhas à noite com uma lanterna. Se for a lagarta, espero vê-la comendo na planta. Se for a lesma, espero vê-la chegar pelo chão. Se eu achar apenas marcas na terra, ainda não sei quem comeu a folha."
    }
   ],
   "pistas": [
    "Já aconteceu e foi visto? É fato. Diz a causa? É explicação.",
    "Previsão fala de algo que ainda dá para conferir."
   ]
  },
  {
   "id": "u06-fontes",
   "camada": "principal",
   "tipo": "fontes",
   "icone": "🪐",
   "titulo": "Compare: Netuno e Vulcano",
   "objetivo": "Comparar duas previsões parecidas com finais diferentes.",
   "objetivos": [
    "o2",
    "o3"
   ],
   "duracao": 14,
   "instrucao": "Leia a tabela em \"Para consultar\" e responda. Depois, se tiver internet, leia o texto da UFMG sobre o planeta que nunca existiu.",
   "recurso": "A tabela da etapa. Funciona sem internet.",
   "ferramenta": "Os campos abaixo.",
   "evidencia": "Sua comparação antes e depois da leitura.",
   "posicaoMateriais": 1,
   "campos": [
    {
     "id": "igual",
     "rotulo": "Antes de ler mais: em que os dois casos eram iguais quando Le Verrier fez a segunda previsão? Era razoável tentar?"
    },
    {
     "id": "licao",
     "rotulo": "O que teria feito você desistir de Vulcano? Quando insistir vira desculpa?",
     "exemplo": "Eu desistiria se várias buscas boas, no lugar e na hora previstos, não achassem o planeta. Vira desculpa quando cada busca que falha ganha uma explicação nova que ninguém testa."
    }
   ],
   "consulta": [
    {
     "id": "planetas",
     "titulo": "Dois desvios",
     "sempre": true,
     "tabela": {
      "cab": [
       "Pergunta",
       "Urano",
       "Mercúrio"
      ],
      "linhas": [
       [
        "O que não batia?",
        "A órbita",
        "A órbita"
       ],
       [
        "O que propuseram?",
        "Um planeta além dele",
        "Um planeta perto do Sol"
       ],
       [
        "O que encontraram?",
        "Netuno, em 1846",
        "Relatos que não se confirmaram"
       ],
       [
        "O que resolveu?",
        "Um planeta a mais na conta",
        "Outra teoria: a relatividade geral"
       ]
      ]
     }
    }
   ],
   "materiais": [
    {
     "funcao": "Texto fácil da UFMG sobre Vulcano, o planeta que procuraram e não existia.",
     "minutos": "6",
     "extensao": "Conferência de 24/12/2026: página oficial, autoria, data e os fatos sobre Netuno, Mercúrio e Vulcano.",
     "roteiro": {
      "antes": "Como alguém pode ver um planeta que não existe?",
      "durante": "Anote quem disse ter visto Vulcano e quem acreditou.",
      "depois": "Que papel teve a teoria de Einstein no fim da história?"
     },
     "tipo": "Texto",
     "titulo": "Planeta Vulcano: realidade ou ficção?",
     "autoria": "Victória Bertoldo Rocha, Espaço do Conhecimento UFMG",
     "ano": "2022",
     "link": "https://www.ufmg.br/espacodoconhecimento/planeta-vulcano-realidade-ou-ficcao/",
     "acesso": "Acesso livre",
     "verificacao": "V2",
     "opcional": true
    },
    {
     "funcao": "Texto sobre indução, Popper e os limites do falseamento. Português de Portugal.",
     "minutos": "20",
     "extensao": "Conferência de 24/12/2026: página oficial, seções e exemplos.",
     "roteiro": {
      "antes": "Mil casos a favor provam uma regra?",
      "durante": "Leia da parte \"Falsificacionismo\" até o fim.",
      "depois": "Por que Copérnico é um problema para Popper?"
     },
     "ref": "pc-law-inducao",
     "opcional": true,
     "trecho": "Da parte \"Falsificacionismo\" até o fim."
    },
    {
     "funcao": "Texto curto sobre o método de Galileu e o de Einstein.",
     "minutos": "10",
     "extensao": "Conferência de 24/12/2026: tese do artigo e exemplos históricos.",
     "roteiro": {
      "antes": "Einstein testou suas ideias num laboratório?",
      "durante": "Procure um exemplo de previsão que se confirmou anos depois.",
      "depois": "Compare esse exemplo com o de Netuno."
     },
     "ref": "pc-comciencia-galileu",
     "opcional": true
    }
   ],
   "pistas": [
    "Na hora da previsão, ninguém sabia o final. Julgue com o que se sabia.",
    "Olhe se a ideia continuava fazendo previsões que podiam falhar."
   ]
  },
  {
   "id": "u06-laboratorio",
   "camada": "principal",
   "tipo": "laboratorio",
   "icone": "🔬",
   "titulo": "Investigue: teste um modelo de pêndulo",
   "objetivo": "Usar um modelo para prever, medir e descobrir onde ele começa a falhar.",
   "objetivos": [
    "o2",
    "o3"
   ],
   "duracao": 30,
   "instrucao": "Amarre um objeto pequeno num fio e deixe balançar. Um modelo diz que o peso não muda o tempo do balanço, mas o comprimento do fio muda. Você vai conferir.",
   "recurso": "Um fio de mais de 1 metro, dois objetos pequenos de pesos diferentes e um relógio com segundos. Prenda bem e deixe espaço livre.",
   "ferramenta": "Relógio, fita métrica e os campos abaixo.",
   "evidencia": "Suas previsões, os tempos e a conclusão.",
   "origem": "criar",
   "semIA": "Funciona sem internet e sem IA.",
   "adiavel": true,
   "blocos": [
    {
     "id": "a",
     "titulo": "1. Preveja",
     "texto": [
      "Escreva a previsão antes de medir.",
      "Depois, conte dez idas e voltas e divida o tempo por dez. Assim, o erro do dedo no relógio pesa menos."
     ],
     "campos": [
      {
       "id": "previsao",
       "rotulo": "O que você espera ver se trocar só o objeto? E se encurtar o fio de 1 metro para 25 centímetros?"
      }
     ]
    },
    {
     "id": "b",
     "titulo": "2. Mude só o peso",
     "texto": [
      "Use objetos compactos, de tamanho parecido e pesos diferentes.",
      "Ajuste o fio para dar 1 metro do apoio até o meio de cada objeto. Solte sem empurrar, da mesma altura pequena.",
      "Meça dez idas e voltas, três vezes com cada um."
     ],
     "itens": [
      {
       "id": "balanco",
       "texto": "Por que cronometrar dez balanços seguidos em vez de um só?",
       "dica": "O atraso do dedo acontece uma vez, no começo e no fim.",
       "opcoes": [
        [
         "a",
         "O atraso do dedo se divide pelos dez"
        ],
        [
         "b",
         "O pêndulo acelera depois do primeiro"
        ],
        [
         "c",
         "Dez medidas corrigem o fio mal medido"
        ]
       ],
       "certo": "a",
       "exp": "Se o dedo erra 0,2 segundo no total, em dez balanços sobra 0,02 para cada um."
      }
     ],
     "campos": [
      {
       "id": "peso",
       "rotulo": "Os tempos com cada objeto. A diferença é maior que a de uma medida para outra?"
      }
     ]
    },
    {
     "id": "c",
     "titulo": "3. Mude só o comprimento",
     "texto": [
      "Agora use um só objeto. Meça com 1 metro e com 25 centímetros, do ponto de apoio até o meio do objeto.",
      "O modelo prevê cerca de 2 segundos e cerca de 1 segundo."
     ],
     "campos": [
      {
       "id": "comprimento",
       "rotulo": "Os tempos com cada comprimento. O modelo acertou?"
      }
     ]
    },
    {
     "id": "d",
     "titulo": "4. Force o modelo",
     "texto": [
      "Procure onde ele falha. Solte de bem alto, ou troque o objeto por uma folha de papel.",
      "Sem material agora? O modelo prevê 2 segundos para 1 metro. Use este dado inventado: dez idas e voltas levaram 24 segundos."
     ],
     "campos": [
      {
       "id": "limite",
       "rotulo": "Quanto o modelo previa e quanto deu? Se foi diferente, dê duas razões possíveis e um jeito de separá-las. Em que condições você confiaria nele?"
      }
     ]
    }
   ],
   "modelo": "Um jeito possível de responder. Previsão: o objeto pesado balança mais depressa; o fio curto também. Números inventados: com 1 metro, chave 2,0 s e pilha 2,0 s; a diferença foi menor que a de uma medida para outra. Com 25 cm, 1,0 s. Então errei sobre o peso e acertei sobre o fio. Com a folha de papel, o balanço parou logo. Pode ser o ar, que o modelo ignora, ou a folha presa torta. Para separar, eu usaria a mesma folha amassada numa bolinha. Eu confiaria nele para objetos pequenos e pesados, em balanços curtos.",
   "pistas": [
    "Compare a diferença entre objetos com a diferença entre duas medidas do mesmo objeto.",
    "O modelo falhar em algum lugar não o torna inútil. Mostra até onde ele vai."
   ]
  },
  {
   "id": "u06-sintese",
   "camada": "principal",
   "tipo": "registro",
   "icone": "✍",
   "titulo": "Defenda sua ideia",
   "objetivo": "Defender o uso de um modelo, comparar explicações e dizer o que derrubaria a sua.",
   "objetivos": [
    "o1",
    "o2",
    "o3"
   ],
   "duracao": 16,
   "instrucao": "Volte ao desenho da sala e ao seu pêndulo. Escreva como se explicasse a um amigo.",
   "recurso": "Seus registros e sua memória.",
   "ferramenta": "Os campos abaixo.",
   "evidencia": "Seu texto, guardado do jeito que você escreveu.",
   "relembrar": [
    {
     "rotulo": "Meu palpite sobre o desenho",
     "de": "u06-comeco:palpite"
    },
    {
     "rotulo": "O que eu previ no pêndulo",
     "de": "u06-laboratorio:previsao"
    },
    {
     "rotulo": "Onde o modelo falhou",
     "de": "u06-laboratorio:limite"
    }
   ],
   "campos": [
    {
     "id": "modelo",
     "rotulo": "Um amigo diz: \"todo modelo é falso, então não serve\". Responda com um exemplo seu. Diga para que ele serve e onde falha.",
     "exemplo": "O mapa do metrô não mostra as distâncias certas, mas me diz onde trocar de linha. Para isso ele acerta. Se eu quiser ir a pé de uma estação a outra, ele me engana."
    },
    {
     "id": "explicacoes",
     "rotulo": "A conta de luz da sua casa subiu. Escreva duas explicações e um teste em que elas preveem resultados diferentes.",
     "exemplo": "Explicação 1: a geladeira está com defeito. Explicação 2: usamos mais o chuveiro. Desligo tudo menos a geladeira por uma hora e olho o medidor. Se ele andar muito mais que o normal, a primeira ganha força."
    },
    {
     "id": "derruba",
     "rotulo": "Escreva algo em que você acredita sobre o mundo e que resultado faria você mudar de ideia. Se nenhum resultado serviria, o que isso diz?"
    },
    {
     "id": "idiomas",
     "rotulo": "Quer treinar idiomas? Escreva \"all models are simplified\" (todo modelo é simplificado) e um exemplo.",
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
        "teoria",
        "theory",
        "理论 (lǐlùn)"
       ],
       [
        "modelo",
        "model",
        "模型 (móxíng)"
       ],
       [
        "previsão",
        "prediction",
        "预测 (yùcè)"
       ]
      ]
     }
    }
   ],
   "pistas": [
    "Diga a finalidade do modelo antes de julgar.",
    "Um teste bom faz uma das ideias perder."
   ]
  },
  {
   "id": "u06-avaliacao",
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
   "id": "u06-ap-pares",
   "camada": "aprofundamento",
   "tipo": "registro",
   "icone": "🔀",
   "titulo": "Dá para testar?",
   "objetivo": "Ver como uma palavra torna a ideia testável ou não.",
   "objetivos": [
    "o2"
   ],
   "duracao": 10,
   "instrucao": "Em cada par, só um detalhe muda. Diga se algum resultado possível poderia contrariar a frase.",
   "recurso": "Este texto. Funciona sem internet.",
   "ferramenta": "Seus toques e uma resposta curta.",
   "evidencia": "Suas escolhas e a sua frase.",
   "blocos": [
    {
     "id": "a",
     "titulo": "1. O sensitivo",
     "texto": [
      "Rafa diz que adivinha cartas."
     ],
     "textoDepois": [
      "Uma ressalva pode ser honesta. Ela vira problema quando apaga todos os testes."
     ],
     "itens": [
      {
       "id": "i1",
       "texto": "\"Acerto oito de cada dez cartas viradas para baixo.\"",
       "opcoes": [
        [
         "a",
         "Dá para contrariar"
        ],
        [
         "b",
         "Escapa de qualquer teste"
        ]
       ],
       "certo": "a",
       "exp": "Basta virar dez cartas algumas vezes e contar."
      },
      {
       "id": "i2",
       "texto": "\"Acerto as cartas, menos quando alguém está conferindo.\"",
       "opcoes": [
        [
         "a",
         "Dá para contrariar"
        ],
        [
         "b",
         "Escapa de qualquer teste"
        ]
       ],
       "certo": "b",
       "exp": "Se ele errar, a culpa será de quem confere."
      }
     ],
     "retornoDepois": true
    },
    {
     "id": "b",
     "titulo": "2. O horóscopo e o médico",
     "texto": [
      "Compare as duas frases."
     ],
     "itens": [
      {
       "id": "i3",
       "texto": "\"Hoje você terá desafios, mas também alegrias.\"",
       "opcoes": [
        [
         "a",
         "Dá para contrariar"
        ],
        [
         "b",
         "Escapa de qualquer teste"
        ]
       ],
       "certo": "b",
       "exp": "Tudo o que acontecer hoje confirma a frase. Quem acredita nela aceitaria qualquer dia como prova."
      },
      {
       "id": "i4",
       "texto": "\"Com este remédio, a febre deve baixar em seis horas.\"",
       "opcoes": [
        [
         "a",
         "Dá para contrariar"
        ],
        [
         "b",
         "Escapa de qualquer teste"
        ]
       ],
       "certo": "a",
       "exp": "Passadas seis horas com a mesma febre, a previsão falhou."
      }
     ]
    },
    {
     "id": "c",
     "titulo": "3. Agora a sua",
     "texto": [
      "Pegue uma frase vaga que você já ouviu."
     ],
     "campos": [
      {
       "id": "frase",
       "rotulo": "Reescreva a frase de um jeito que possa dar errado."
      }
     ]
    }
   ]
  },
  {
   "id": "u06-ap-semmelweis",
   "camada": "aprofundamento",
   "tipo": "registro",
   "icone": "📘",
   "titulo": "Lavar as mãos: um caso real",
   "objetivo": "Seguir hipóteses que caíram e uma que resistiu.",
   "objetivos": [
    "o2",
    "o3"
   ],
   "duracao": 35,
   "instrucao": "Em Viena, por volta de 1846, muitas mulheres morriam de febre depois do parto numa ala do hospital: 11,4% naquele ano. Semmelweis testou várias explicações. Depois que os médicos passaram a lavar as mãos com cal clorada, a taxa caiu para 1,27% em 1848. Leia o começo do artigo e anote uma hipótese que ele descartou.",
   "recurso": "pc-semmelweis (Scientiae Studia, 2007; nível médio).",
   "ferramenta": "Biblioteca.",
   "evidencia": "Uma hipótese, a previsão dela e o resultado.",
   "campos": [
    {
     "id": "caso",
     "rotulo": "Qual hipótese caiu e por quê? Por que tantos médicos resistiram à ideia que funcionava?"
    }
   ]
  },
  {
   "id": "u06-ap-simular",
   "camada": "aprofundamento",
   "tipo": "registro",
   "icone": "🎲",
   "titulo": "Uma simulação com dados",
   "objetivo": "Fazer um modelo de epidemia com papel e um dado.",
   "objetivos": [
    "o1",
    "o3"
   ],
   "duracao": 25,
   "instrucao": "1. Desenhe 30 pontos numerados. O ponto 1 está doente. 2. A cada rodada, sorteie um número de 1 a 30 para cada doente do começo da rodada. Devolva o papel depois; se sair ele mesmo, sorteie de novo. 3. Se o ponto sorteado estiver sadio, jogue o dado: com 1 ou 2, ele adoece na próxima rodada. 4. Faça cinco rodadas e conte os doentes. 5. Recomece com um doente, agora adoecendo só com 1. É um modelo, não a realidade.",
   "recurso": "Papel, lápis, um dado e 30 papeizinhos numerados.",
   "ferramenta": "Campo abaixo.",
   "evidencia": "As duas contagens.",
   "campos": [
    {
     "id": "simula",
     "rotulo": "O que mudou entre as duas contagens? Cite duas coisas que este modelo deixou de fora."
    }
   ]
  },
  {
   "id": "u06-transferencia",
   "camada": "aprofundamento",
   "tipo": "registro",
   "icone": "↗",
   "titulo": "Use em outras situações",
   "objetivo": "Usar as mesmas ideias em dinheiro, clima e convivência.",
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
    "Dinheiro: uma planilha prevê quanto você vai poupar no ano. O que ela deixa de fora? Quando ela falharia?",
    "Clima: a previsão diz 70% de chance de chuva e não chove. A previsão errou? Como saber se ela é boa?",
    "Convivência: \"ele não respondeu porque está com raiva\". Dê outra explicação e um jeito gentil de conferir."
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
   "id": "u06-rec-tipos",
   "camada": "recuperacao",
   "tipo": "registro",
   "icone": "↺",
   "titulo": "Reforço A: fato, explicação, previsão",
   "objetivo": "Separar as três.",
   "objetivos": [
    "o1"
   ],
   "duracao": 5,
   "instrucao": "O pão não cresceu. Escreva um fato, uma explicação e uma previsão que teste a explicação.",
   "recurso": "Papel ou este campo.",
   "ferramenta": "Campo abaixo.",
   "evidencia": "Sua resposta, guardada como original.",
   "campos": [
    {
     "id": "tres",
     "rotulo": "As três frases, uma por linha"
    }
   ],
   "aparecequando": "erros:u06-classificar"
  },
  {
   "id": "u06-rec-modelo",
   "camada": "recuperacao",
   "tipo": "registro",
   "icone": "↺",
   "titulo": "Reforço B: para que serve?",
   "objetivo": "Julgar um modelo pela finalidade.",
   "objetivos": [
    "o1"
   ],
   "duracao": 5,
   "instrucao": "Pense num manequim de loja. Escreva uma pergunta que ele ajuda a responder e uma em que ele engana.",
   "recurso": "Papel ou este campo.",
   "ferramenta": "Campo abaixo.",
   "evidencia": "Sua resposta, guardada como original.",
   "campos": [
    {
     "id": "duas",
     "rotulo": "Minhas duas perguntas"
    }
   ]
  },
  {
   "id": "u06-rec-risco",
   "camada": "recuperacao",
   "tipo": "registro",
   "icone": "↺",
   "titulo": "Reforço C: faça a frase se arriscar",
   "objetivo": "Tornar uma ideia testável.",
   "objetivos": [
    "o2"
   ],
   "duracao": 5,
   "instrucao": "Reescreva \"este sabonete é incrível\" como uma frase que um teste possa contrariar.",
   "recurso": "Papel ou este campo.",
   "ferramenta": "Campo abaixo.",
   "evidencia": "Sua resposta, guardada como original.",
   "campos": [
    {
     "id": "frase",
     "rotulo": "Minha frase e o teste"
    }
   ]
  },
  {
   "id": "u06-rec-limite",
   "camada": "recuperacao",
   "tipo": "registro",
   "icone": "↺",
   "titulo": "Reforço D: até onde vale?",
   "objetivo": "Dizer as condições de uma regra.",
   "objetivos": [
    "o3"
   ],
   "duracao": 5,
   "instrucao": "\"Quanto mais estudo, mais aprendo.\" Em que condição essa regra falha? Reescreva com o limite.",
   "recurso": "Papel ou este campo.",
   "ferramenta": "Campo abaixo.",
   "evidencia": "Sua resposta, guardada como original.",
   "campos": [
    {
     "id": "limite",
     "rotulo": "A regra com o limite"
    }
   ]
  }
 ],
 "termos": {
  "hipótese": "Hipótese é uma resposta provisória que podemos testar.",
  "teoria": "Na ciência, teoria é um conjunto de ideias ligadas que explica muitos fatos e foi muito testado.",
  "modelo": "Modelo é uma representação simples de parte do mundo, feita para uma finalidade.",
  "idealização": "É uma simplificação que sabemos não ser exata, usada para facilitar o raciocínio.",
  "para quê": "Todo modelo tem uma finalidade. É por ela que ele deve ser julgado.",
  "falseável": "Uma ideia é falseável quando algum resultado possível a contrariaria. Não quer dizer que ela seja falsa.",
  "domínio de validade": "São as condições em que o modelo funciona bem o bastante para a tarefa. Os testes ajudam a achar esses limites."
 },
 "sondagem": {
  "um": {
   "texto": "Uma maquete mostra o prédio com as janelas pintadas. Para que ela serve melhor?",
   "opcoes": [
    [
     "a",
     "Ver como o prédio fica na rua"
    ],
    [
     "b",
     "Saber se as janelas abrem bem"
    ],
    [
     "c",
     "Medir o barulho dentro das salas"
    ]
   ],
   "certo": "a",
   "exp": "A maquete guarda a forma e as proporções. Abrir janela e ouvir barulho, ela não mostra."
  },
  "dois": {
   "texto": "Duas ideias explicam por que o rádio parou: pilha fraca ou fio solto. Qual teste separa as duas?",
   "opcoes": [
    [
     "a",
     "Trocar a pilha e ligar de novo"
    ],
    [
     "b",
     "Ligar o rádio em outro volume"
    ],
    [
     "c",
     "Perguntar quando ele foi comprado"
    ]
   ],
   "certo": "a",
   "exp": "Com pilha nova, a primeira ideia prevê som. A segunda prevê silêncio."
  }
 }
}
/* PERCURSO-FIM */
);
