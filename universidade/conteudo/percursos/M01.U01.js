// Percurso interativo de M01.U01 — PILOTO v3.2 (23/12/2026). É a v3 corrigida depois da avaliação externa do GPT e dos
// documentos v1.4: palpite antes da explicação, figuras que funcionam sem internet, alternativas plausíveis e sem padrão,
// relatos misturados, prática que pode ficar pendente e uma argumentação que usa os registros do próprio estudante.
// v3.2: menos escrita repetida, objetivo 2 cobrado por escrito, exemplos para comparar e casos novos no exercício (seção 14).
// 23/12/2026, depois de conferir a pesquisa: "dica" própria na segunda tentativa. Perguntas, opções e respostas não mudaram, por isso
// a versão continua 5 e nenhum registro se perde.
// 24/12/2026: casos escritos nas revisões de 7 e 30 dias e critério por objetivo (pareceres, seção 19). Esperam o aceite do Flavio.
// 24/12/2026: contraexemplos na aula e o extra "A mesma pista, outra causa", que também servem à TEIA (pareceres, seção 20).
// No registro do aparelho a v3.2 é "versao": 5 (o campo é sempre inteiro); "rotulo" é o nome que aparece na tela.
// As versões anteriores estão em testes/versoes/; os registros da anteriores continuam em percursoPiloto["M01.U01@vN"].
// O que foi aceito, adaptado ou recusado da avaliação: docs/universidade/m01u01-pareceres.md, seção 13.
// O guia reservado do avaliador NÃO entra no app. Formato e regras: conteudo/percursos/LEIA-ME.md.
// O bloco entre PERCURSO-INICIO e PERCURSO-FIM precisa ser JSON.
(window.UP_PERCURSOS = window.UP_PERCURSOS || []).push(
/* PERCURSO-INICIO */
{
 "codigo": "M01.U01",
 "versao": 5,
 "rotulo": "v3.2",
 "estado": "piloto",
 "atualizado": "2026-12-24",
 "titulo": "Percepção, atenção e inferência",
 "fonte": "Piloto v3 corrigido (v3.1) pela avaliação externa do GPT e pelos documentos v1.4 (Currículo, Metodologias e Guia), encaminhados pelo Flavio em 23/12/2026. v3.2: releitura pedida pelo Flavio e revisão de pedagogia, no mesmo dia.",
 "aviso": "Modo de teste • Seu progresso fica separado.",
 "pergunta": "Como separar o que percebemos do que concluímos?",
 "metaDominio": "D3",
 "objetivos": [
  {
   "id": "o1",
   "texto": "Diferenciar estímulo, sensação, percepção e inferência, e separar o que foi observado do que foi concluído.",
   "meta": "D3",
   "criterio": "Numa cena nova, aponta o estímulo, a sensação, a percepção e a inferência, e explica a diferença entre eles. Vale com outras palavras. Sensação e percepção andam juntas: aceite se a pessoa explicar o que cada uma acrescenta.",
   "critico": "Apresentar uma conclusão como se fosse algo observado.",
   "aplicar": "Use uma cena que dê informação para os quatro."
  },
  {
   "id": "o2",
   "texto": "Explicar como a atenção e a experiência anterior influenciam o que uma pessoa percebe e conta.",
   "meta": "D3",
   "criterio": "Explica dois efeitos separados, cada um com um exemplo da cena: a atenção ajuda a notar um detalhe; a experiência anterior influencia o sentido dado ao que foi notado.",
   "critico": "Usar a mesma explicação para as duas, ou só repetir os nomes.",
   "aplicar": "Faça uma pergunta para a atenção e outra para a experiência, sem alternativas."
  },
  {
   "id": "o3",
   "texto": "Fazer uma previsão, planejar uma comparação e defender uma conclusão, dizendo os limites dela.",
   "meta": "D3",
   "criterio": "Antes do resultado, prevê algo que dá para observar, escolhe uma coisa para mudar e diz o que fica igual. Depois do resultado, diz o que a comparação apoia e o que ela ainda não mostra.",
   "critico": "Afirmar uma causa que a comparação não permite.",
   "aplicar": "Peça a previsão e o plano primeiro. Só mostre o resultado depois de recebê-los. Não sugira o que mudar nem o que manter."
  }
 ],
 "comoEstudar": "Dê um palpite antes de ler a explicação. Responda com suas palavras. Se mudar de ideia, escreva a correção: a primeira resposta continua guardada. Você pode dividir a unidade em duas sessões.",
 "revisoesTarefas": [
  {
   "dias": 1,
   "tarefa": "Sem olhar a aula: crie um exemplo com som. Diga qual é o estímulo, o que você percebeu e o que concluiu."
  },
  {
   "dias": 7,
   "tarefa": "Ana diz: \"Um homem correu com uma sacola na mão.\" Beto diz: \"Um homem atrasado fugiu com uma sacola.\"\n1. O que os dois contam igual? Que palavras de Beto acrescentam um motivo ou uma intenção?\n2. Ana reparou na sacola e Beto, no rosto do homem. Que detalhe cada um notaria com mais facilidade?\n3. Agora os dois repararam no mesmo detalhe. Beto já viu muita gente correr ali para pegar o ônibus. Como isso pode mudar o que ele conclui? O que ainda falta saber?"
  },
  {
   "dias": 30,
   "tarefa": "Numa foto, uma torre parece inclinada para trás. Talvez a torre esteja inclinada. Talvez parte disso venha da inclinação da câmera.\nVocê vai tirar outra foto do mesmo lugar, na mesma altura e com o mesmo zoom. Só muda uma coisa: a câmera fica nivelada.\n1. Se a câmera estiver influenciando, o que você espera ver na segunda foto?\n2. Esse teste, sozinho, mostra que a torre está reta? Por quê?",
   "depois": "O resultado: com a câmera nivelada, a torre parece menos inclinada, mas ainda um pouco inclinada.\n1. O que a diferença entre as duas fotos permite concluir?\n2. O que ainda falta medir na própria torre?"
  },
  {
   "dias": 90,
   "tarefa": "Planeje uma demonstração para ensinar isto a outra pessoa. O que ela vai ver? O que pode concluir errado? Como vocês vão conferir?"
  }
 ],
 "passos": [
  {
   "id": "u01-comeco",
   "camada": "principal",
   "tipo": "registro",
   "icone": "👀",
   "titulo": "Observe: o lápis no copo",
   "objetivo": "Aprender a separar o que percebemos daquilo que concluímos a partir dessa percepção.",
   "objetivos": [
    "o1",
    "o3"
   ],
   "duracao": 4,
   "instrucao": "Olhe a imagem e toque no que achar melhor. Aqui ninguém dá nota. Seu palpite fica guardado para você conferir depois.",
   "recurso": "A imagem e este texto. Funciona sem internet.",
   "ferramenta": "Seus toques na tela.",
   "evidencia": "O que você percebeu e o seu palpite, guardados com a data.",
   "blocos": [
    {
     "id": "a",
     "titulo": "O que aparece?",
     "texto": [
      "Um lápis está dentro de um copo com água.",
      "Dependendo de onde você olha, ele pode parecer dobrado ou deslocado."
     ],
     "figura": "lapis",
     "itens": [
      {
       "id": "i1",
       "texto": "Qual frase conta só o que aparece na imagem?",
       "dica": "Procure a frase que não diz o que causou aquilo.",
       "opcoes": [
        [
         "a",
         "A água deformou a parte de baixo do lápis"
        ],
        [
         "b",
         "As partes do lápis parecem desencontradas"
        ],
        [
         "c",
         "O lápis foi quebrado antes de entrar no copo"
        ]
       ],
       "certo": "b",
       "exp": "\"Parecem desencontradas\" conta só o que aparece. As outras frases dizem como aquilo aconteceu, e isso a imagem não mostra."
      }
     ]
    },
    {
     "id": "b",
     "titulo": "Seu palpite",
     "texto": [
      "Ainda sem explicação: o que você acha que aconteceu?",
      "Você pode mudar de ideia depois. Isso faz parte de aprender."
     ],
     "itens": [
      {
       "id": "palpite",
       "texto": "O que você acha que aconteceu com o lápis?",
       "opcoes": [
        [
         "a",
         "A forma do lápis mudou"
        ],
        [
         "b",
         "Só a aparência dele mudou"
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
     "id": "c",
     "titulo": "O que você espera ver?",
     "texto": [
      "Um palpite fica mais útil quando diz o que deve acontecer.",
      "Se a forma do lápis mudou e ficou assim, isso deixa uma pista."
     ],
     "itens": [
      {
       "id": "i3",
       "texto": "Nesse caso, o que você espera ver ao tirar o lápis da água?",
       "dica": "Releia: a ideia é que a forma mudou e ficou assim. O que sair da água mudaria?",
       "opcoes": [
        [
         "a",
         "Um lápis torto também fora da água"
        ],
        [
         "b",
         "Um lápis reto enquanto a luz estiver forte"
        ],
        [
         "c",
         "Um lápis torto só enquanto está molhado"
        ]
       ],
       "certo": "a",
       "exp": "Isso é uma previsão: o que deve aparecer se a ideia estiver certa. Você vai conferir na etapa 5."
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
   "titulo": "Aprenda: ver, perceber e concluir",
   "objetivo": "Entender estímulo, sensação, percepção e inferência, e como a luz chega aos olhos.",
   "objetivos": [
    "o1",
    "o2",
    "o3"
   ],
   "duracao": 18,
   "instrucao": "São seis partes curtas. Primeiro só toques, depois você completa uma frase e explica um exemplo seu. Se quiser, pare no meio e volte depois.",
   "recurso": "Texto e figuras do aplicativo. Funciona sem internet.",
   "ferramenta": "Seus toques e duas respostas curtas.",
   "evidencia": "Respostas guardadas do jeito que você escreveu.",
   "blocos": [
    {
     "id": "a",
     "titulo": "1. O celular vibrou",
     "texto": [
      "O celular vibra na mochila. Para entender melhor, vamos separar essa experiência em partes.",
      "A vibração é um **estímulo**. Os sentidos detectam essa mudança: isso é a **sensação**.",
      "Seu cérebro organiza os sinais e você percebe um tremor. Isso é a **percepção**.",
      "Pensar \"chegou uma mensagem\" é uma **inferência**. Poderia ser o alarme.",
      "Na vida real essas partes trabalham juntas. Toque numa palavra sublinhada para ver o que ela quer dizer."
     ],
     "itens": [
      {
       "id": "i1",
       "texto": "Em casa, você pensa: \"o arroz queimou\". Qual destas partes é a inferência?",
       "dica": "A inferência vem depois de perceber. Ela vai além do que os sentidos detectaram.",
       "opcoes": [
        [
         "a",
         "As substâncias que se espalham pelo ar"
        ],
        [
         "b",
         "Perceber um cheiro forte de queimado"
        ],
        [
         "c",
         "Concluir que foi o arroz que queimou"
        ]
       ],
       "certo": "c",
       "exp": "\"Foi o arroz\" é a conclusão. O cheiro poderia ter outra origem, como o pão ou a casa ao lado."
      }
     ],
     "contraste": {
      "ideia": "inferência",
      "sim": "\"Chegou uma mensagem.\"",
      "nao": "\"O celular tremeu duas vezes.\"",
      "porque": "A primeira vai além do tremor. A segunda conta o que você sentiu."
     }
    },
    {
     "id": "b",
     "titulo": "2. O que dá para registrar?",
     "texto": [
      "Um quarto está escuro. Olhe a figura antes de acender a luz."
     ],
     "figura": "forma",
     "textoDepois": [
      "Uma **observação** descreve o que você percebeu ou mediu, e em que condições.",
      "\"Ouvi três batidas\" descreve um som. \"Alguém quer entrar\" já interpreta o som.",
      "Outra pessoa pode observar nas mesmas condições e comparar com o seu relato."
     ],
     "itens": [
      {
       "id": "i2",
       "texto": "Antes de acender a luz, qual registro era uma observação?",
       "dica": "Com pouca luz, o que dava mesmo para ver? Desconfie da frase que já diz quem é ou o que quer.",
       "opcoes": [
        [
         "a",
         "Há uma forma alta e escura ao lado da porta"
        ],
        [
         "b",
         "Há uma pessoa bem alta parada ao lado da porta"
        ],
        [
         "c",
         "Há alguém querendo entrar pela porta"
        ]
       ],
       "certo": "a",
       "exp": "A forma escura é o que dava para ver com aquela luz. Pessoa ou visita já eram interpretações."
      }
     ],
     "contraste": {
      "ideia": "observação",
      "sim": "\"O cartaz diz: fechado porque choveu.\"",
      "nao": "\"A loja fechou por causa da chuva.\"",
      "porque": "Não é a palavra \"porque\" que decide. A primeira conta o que está escrito. A segunda dá a causa como certa."
     }
    },
    {
     "id": "c",
     "titulo": "3. A atenção escolhe prioridades",
     "texto": [
      "Conte quantas letras A aparecem. Elas somem depois de alguns segundos."
     ],
     "figura": "letras",
     "textoDepois": [
      "A **atenção** dá prioridade a algumas informações. Por isso, podemos deixar de perceber ou de lembrar outras."
     ],
     "itens": [
      {
       "id": "letra",
       "texto": "Sem olhar de novo: qual letra vinha logo depois do I?",
       "opcoes": [
        [
         "a",
         "E"
        ],
        [
         "b",
         "O"
        ],
        [
         "c",
         "Não lembro"
        ]
       ],
       "palpite": true,
       "exp": "Era o O. Procurar a letra A pode ter dificultado a lembrança das outras. A memória também participa desta tarefa: errar aqui não diz, sozinho, qual foi a causa."
      },
      {
       "id": "i3",
       "texto": "Na mesma festa, Bia ficou de reparar na música e Caio, na comida. O que pode explicar relatos tão diferentes?",
       "dica": "Volte ao que a história conta sobre cada um. Qual opção usa essa informação?",
       "opcoes": [
        [
         "a",
         "A memória de um deles é mais fraca"
        ],
        [
         "b",
         "A tarefa de cada um guiou a atenção"
        ],
        [
         "c",
         "Um deles resolveu mudar a história"
        ]
       ],
       "certo": "b",
       "exp": "A tarefa é uma boa explicação para começar. Memória ou mentira também são possíveis em outros casos, mas nada aqui aponta para elas."
      }
     ],
     "retornoDepois": true,
     "contraste": {
      "ideia": "efeito da atenção",
      "sim": "\"Eu contava as letras A e não reparei no O.\"",
      "nao": "\"A luz apagou e não vi as letras.\"",
      "porque": "No segundo caso faltou luz. Prestar atenção não resolveria."
     }
    },
    {
     "id": "d",
     "titulo": "4. O que você já sabe também conta",
     "texto": [
      "Veja o desenho do meio entre duas letras. Depois veja entre dois números."
     ],
     "figura": "simbolo",
     "textoDepois": [
      "O desenho é o mesmo. O que estava em volta e o que você já conhece ajudaram a decidir como ler.",
      "Isso é a **experiência anterior**. Ela ajuda a interpretar, mas não garante o acerto."
     ],
     "itens": [
      {
       "id": "i4",
       "texto": "Um mecânico e um iniciante ouvem a mesma gravação de um motor, no mesmo volume. Só o mecânico suspeita de uma falha. O que pode explicar isso?",
       "dica": "A gravação e o volume são iguais. Então, o que é diferente entre os dois? E note: suspeitar não é ter certeza.",
       "opcoes": [
        [
         "a",
         "Ele já ouviu sons parecidos em carros com defeito"
        ],
        [
         "b",
         "Ele recebeu um som mais completo e nítido que o iniciante"
        ],
        [
         "c",
         "Ele já tem certeza de qual peça está quebrada"
        ]
       ],
       "certo": "a",
       "exp": "O som era igual para os dois. A experiência ajudou o mecânico a suspeitar, e agora ele precisa conferir."
      }
     ],
     "retornoDepois": true,
     "contraste": {
      "ideia": "efeito da experiência anterior",
      "sim": "\"Quem tem gato reconhece o miado de fome.\"",
      "nao": "\"Quem estava mais perto ouviu o miado mais alto.\"",
      "porque": "No segundo caso o som chegou diferente. Não foi o que a pessoa já sabia."
     }
    },
    {
     "id": "e",
     "titulo": "5. A luz muda de caminho",
     "texto": [
      "Para enxergar o lápis, seus olhos recebem a luz que vem dele.",
      "A luz tem velocidades diferentes na água, no vidro e no ar. Quando cruza a superfície entre eles de modo inclinado, ela pode mudar de direção. Isso faz parte da **refração**.",
      "Mova o controle e compare. O que acontece com a luz que sobe reta?"
     ],
     "figura": "luz",
     "textoDepois": [
      "A luz que vem da parte de baixo do lápis faz um caminho diferente da que vem de cima. O vidro curvo do copo também altera a imagem."
     ],
     "campos": [
      {
       "id": "refracao",
       "rotulo": "Complete a frase com suas palavras.",
       "inicio": "O lápis pode parecer dobrado porque a luz",
       "exemplo": "O lápis pode parecer dobrado porque a luz que vem da parte de baixo muda de direção ao sair da água, e a que vem de cima não faz esse caminho."
      }
     ]
    },
    {
     "id": "f",
     "titulo": "6. Agora um exemplo seu",
     "texto": [
      "Pense em algo do seu dia: um som, um cheiro, uma mensagem, uma sombra.",
      "Diga o que chegou aos seus sentidos, o que você percebeu e o que concluiu."
     ],
     "campos": [
      {
       "id": "explique",
       "rotulo": "Conte o seu exemplo. Que outra conclusão também seria possível?",
       "exemplo": "Ouvi um som agudo na cozinha. O estímulo foi o som. Percebi um apito. Concluí que a água tinha fervido. Também poderia ser o alarme do forno."
      }
     ]
    }
   ],
   "consulta": [
    {
     "id": "palavras",
     "sempre": true,
     "titulo": "As palavras desta unidade",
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
        "Estímulo",
        "Mudança que os sentidos podem detectar: luz, som, vibração",
        "A vibração do celular"
       ],
       [
        "Sensação",
        "A detecção do estímulo pelos sentidos",
        "A pele detecta a vibração"
       ],
       [
        "Percepção",
        "Organizar e interpretar essas informações",
        "Perceber um tremor na mochila"
       ],
       [
        "Inferência",
        "Uma conclusão a partir de pistas",
        "\"Chegou uma mensagem\""
       ],
       [
        "Observação",
        "Perceber e registrar, pelos sentidos ou com instrumentos",
        "\"Ouvi três batidas\""
       ],
       [
        "Atenção",
        "Dar prioridade a algumas informações",
        "Contar só as letras A"
       ],
       [
        "Hipótese",
        "Resposta provisória que podemos investigar",
        "\"O lápis mudou de forma\""
       ],
       [
        "Previsão",
        "O que você espera observar se a hipótese estiver certa",
        "\"Fora da água ele continua torto\""
       ],
       [
        "Refração",
        "A luz passa entre materiais em que tem velocidades diferentes; a direção também pode mudar",
        "Da água para o ar"
       ]
      ]
     }
    },
    {
     "id": "fundo-olho",
     "titulo": "Mais a fundo: da luz ao cérebro",
     "texto": [
      "A luz do ambiente chega ao lápis e se espalha em várias direções. Alguns raios chegam ao olho. A córnea e o cristalino ajudam a focalizar a luz na **retina**. A pupila é a abertura por onde a luz entra.",
      "Na retina, células chamadas bastonetes e cones respondem à luz. A luz provoca mudanças químicas que alteram a atividade elétrica dessas células. Essa transformação é a **transdução**. A própria retina já trabalha os sinais. Algumas células dela, chamadas ganglionares, têm prolongamentos que conduzem sinais. Esses prolongamentos, os **axônios**, formam o nervo óptico.",
      "Grande parte dos sinais visuais passa pelo **tálamo** e chega ao **córtex visual**. Várias regiões ligadas entre si participam da análise de contrastes, bordas, posição e movimento. Reconhecer um lápis também usa a experiência anterior. Não existe um pequeno observador dentro da cabeça olhando uma fotografia."
     ]
    },
    {
     "id": "fundo-refracao",
     "titulo": "Mais a fundo: a refração e uma conta",
     "texto": [
      "A luz se propaga com velocidades diferentes no ar e na água. A superfície que separa dois meios, como a água e o ar, recebe o nome de **interface**. Ao cruzar essa superfície de modo inclinado, a luz muda de direção.",
      "Imagine uma linha perpendicular à superfície, no ponto de passagem. Essa linha é a normal. Ao sair da água para o ar de modo inclinado, o raio se afasta da normal. Na passagem perpendicular não há desvio. Se a inclinação dentro da água for grande demais, a luz nem sai para o ar: ela é refletida de volta (reflexão interna total).",
      "Para achar a posição aparente, prolongue para trás, em linha reta, os raios que chegaram ao observador. Num modelo simples, com superfície plana e olhar quase perpendicular, eles parecem vir de um ponto mais perto da superfície.",
      "**Cuidado com o copo.** Olhando pela lateral, a luz pode passar por água, vidro e ar. A curva da parede também altera a imagem. O modelo da superfície plana ajuda a pensar, mas não prevê a imagem exata do seu copo.",
      "O **índice de refração** é um número que compara a velocidade da luz no vácuo com a velocidade dela no material. No ar ele é cerca de 1,00. Na água, cerca de 1,33.",
      "**Uma conta que dá sentido ao modelo.** Para um ponto visto do ar, quase na vertical, através de uma superfície plana: profundidade aparente ≈ profundidade real × índice do ar ÷ índice da água. Com 12 cm, dá 12 ÷ 1,33 ≈ 9,0 cm. A diferença aparente é de cerca de 3 cm. É um exemplo calculado, não uma medida do seu experimento."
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
      "**1999.** Simons e Chabris estudaram a detecção de eventos inesperados durante uma tarefa de atenção. Entre os 192 participantes incluídos na análise final, 46% não notaram o evento. Omissões em tarefas específicas não autorizam concluir que toda pessoa ignorará o mesmo evento.",
      "Investigue: qual dessas abordagens ajuda a explicar a imagem registrada por uma câmera? Qual ajuda a explicar por que duas pessoas descrevem detalhes diferentes da mesma foto?"
     ]
    },
    {
     "id": "glossario",
     "titulo": "Mais a fundo: de onde vêm as palavras",
     "texto": [
      "Estas são raízes históricas ligadas aos termos. Elas ajudam a lembrar, mas o uso científico atual pode ser diferente do sentido antigo.",
      "A origem específica das palavras em português ainda precisa ser conferida num dicionário etimológico da língua portuguesa. As raízes abaixo vieram do Online Etymology Dictionary, que conta a história de palavras inglesas (consulta de 22/12/2026)."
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
        "Detecção de estímulos pelos sentidos. Separar sensação e percepção ajuda a estudar processos que trabalham juntos."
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
        "Resposta provisória que pode ser investigada e orienta previsões."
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
    "Pense em três momentos: a mudança que chegou aos sentidos, o que você percebeu e o que pensou depois.",
    "No celular: vibração, tremor, \"chegou uma mensagem\". Faça igual com o seu exemplo.",
    "Para achar outra conclusão, pergunte: o que mais poderia causar a mesma percepção?"
   ]
  },
  {
   "id": "u01-relato-causa",
   "camada": "principal",
   "tipo": "classificar",
   "icone": "✎",
   "titulo": "Diferencie: descrição ou conclusão?",
   "objetivo": "Separar a parte percebida da parte acrescentada para interpretar.",
   "objetivos": [
    "o1"
   ],
   "duracao": 8,
   "instrucao": "Agora pratique com relatos novos. Toque em \"Descreve\" se ele conta algo percebido. Toque em \"Conclui\" se ele acrescenta uma interpretação que ainda precisa ser conferida.",
   "recurso": "Seis relatos curtos e dois relatos misturados.",
   "ferramenta": "Seus toques e uma frase sua.",
   "evidencia": "A primeira escolha de cada relato e a sua justificativa.",
   "opcoes": [
    [
     "registro",
     "Descreve"
    ],
    [
     "interpretacao",
     "Conclui"
    ]
   ],
   "itens": [
    {
     "id": "g1",
     "texto": "1. Senti cheiro de fumaça ao entrar na cozinha.",
     "certo": "registro",
     "exp": "O relato fica no que foi percebido. Não diz de onde vem a fumaça."
    },
    {
     "id": "g2",
     "texto": "2. A porta está fechada, mas há uma pessoa do outro lado.",
     "certo": "interpretacao",
     "exp": "Com a porta fechada, ninguém viu a pessoa. Isso foi concluído a partir de alguma pista."
    },
    {
     "id": "g3",
     "texto": "3. O lápis continuará torto amanhã.",
     "certo": "interpretacao",
     "exp": "É uma previsão. Ainda não aconteceu, então não foi observado."
    },
    {
     "id": "g4",
     "texto": "4. A imagem do lápis mudou quando troquei de lugar.",
     "certo": "registro",
     "exp": "Conta o que apareceu antes e depois. Não explica o motivo."
    },
    {
     "id": "g5",
     "texto": "5. Minha amiga deve ter se enganado.",
     "certo": "interpretacao",
     "exp": "Diz o que se passou com a amiga sem mostrar o que foi visto ou ouvido."
    },
    {
     "id": "g6",
     "texto": "6. O relógio da parede marcava dez horas quando ouvi o barulho.",
     "certo": "registro",
     "exp": "A hora veio da leitura de um instrumento. O barulho foi ouvido. Nada foi explicado."
    },
    {
     "id": "m1",
     "texto": "Muitos relatos misturam as duas coisas: \"Ouvi passos na escada, deve ser o meu irmão.\" Onde termina a descrição?",
     "dica": "Qual parte a pessoa ouviu? Qual parte ela imaginou a partir disso?",
     "opcoes": [
      [
       "a",
       "Depois de \"passos\""
      ],
      [
       "b",
       "Depois de \"na escada\""
      ],
      [
       "c",
       "Depois de \"meu irmão\""
      ]
     ],
     "certo": "b",
     "exp": "Até \"na escada\" é o que foi ouvido. \"Deve ser o meu irmão\" interpreta os passos.",
     "depois": true
    },
    {
     "id": "m2",
     "texto": "\"O lápis parece torto, então deve ter quebrado.\" Qual parte ainda precisa ser conferida?",
     "dica": "Uma parte conta a aparência. A outra tenta explicar por quê.",
     "opcoes": [
      [
       "a",
       "A parte \"parece torto\""
      ],
      [
       "b",
       "A frase inteira, do começo ao fim"
      ],
      [
       "c",
       "A parte \"deve ter quebrado\""
      ]
     ],
     "certo": "c",
     "exp": "\"Parece torto\" descreve a aparência. \"Deve ter quebrado\" é uma explicação possível para ela.",
     "depois": true
    }
   ],
   "depois": "Ao ler ou ouvir um relato, pergunte: isto foi percebido, ou foi acrescentado para interpretar?",
   "camposDepois": [
    {
     "id": "justifique",
     "rotulo": "Escolha um dos relatos. Em uma frase, explique por que ele descreve, conclui ou faz as duas coisas.",
     "exemplo": "\"Minha amiga deve ter se enganado\" conclui, porque diz o que aconteceu com ela sem contar o que foi visto ou ouvido."
    }
   ],
   "pistas": [
    "Qual parte da frase foi percebida diretamente? Qual parte foi acrescentada para explicar ou interpretar?",
    "Procure o que ainda não foi visto, ouvido ou medido. Previsões também entram aí."
   ]
  },
  {
   "id": "u01-fontes",
   "camada": "principal",
   "tipo": "fontes",
   "icone": "📏",
   "titulo": "Compare: o que você vê e o que mede",
   "objetivo": "Comparar uma estimativa com uma medida e dizer o que a medida acrescentou.",
   "objetivos": [
    "o3"
   ],
   "duracao": 8,
   "instrucao": "A percepção também pode ser conferida com uma medida. Mova a seta rosa até onde parece ser o meio da linha. Só depois mostre a medida.",
   "recurso": "A figura do aplicativo. Funciona sem internet e sem régua.",
   "ferramenta": "A figura e os campos abaixo.",
   "evidencia": "A diferença, com a unidade, e sua comparação.",
   "figura": "linhas",
   "posicaoMateriais": 2,
   "campos": [
    {
     "id": "ml-resultado",
     "rotulo": "Qual foi a diferença entre sua estimativa e a medida? Escreva o valor e a unidade. Se acertou, escreva zero."
    },
    {
     "id": "acrescentou",
     "rotulo": "O que a medida mostrou? Ela confirmou ou contrariou sua primeira impressão?"
    }
   ],
   "materiais": [
    {
     "ref": "pc-muller-lyer",
     "funcao": "Uma versão na internet da mesma atividade, com outros controles (em inglês).",
     "minutos": "8",
     "extensao": "Auditoria de 21/12/2026: página oficial (interação \"Show result\", atualização de 27/11/2026, citação de Amir e Firestone, 2025). Sem aviso de licença: só o link, nada é copiado para o app.",
     "roteiro": {
      "antes": "Na figura do app, para que lado foi a sua diferença? Será igual aqui?",
      "durante": "Ajuste a seta do meio até as duas partes parecerem iguais. Toque em \"Show result\" (mostrar resultado) e veja a diferença em %.",
      "depois": "Compare com o resultado do app. Mesmo sabendo a medida, a linha ainda parece igual?"
     },
     "opcional": true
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
     "alternativaManual": "Sem internet: leia \"Mais a fundo: da luz ao cérebro\", na etapa Aprenda.",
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
    "Aqui a unidade é \"% do comprimento da linha\". Com uma régua, seria centímetro ou milímetro.",
    "A medida mostra o tamanho da diferença. Ela não explica, sozinha, por que a linha parece assim."
   ]
  },
  {
   "id": "u01-laboratorio",
   "camada": "principal",
   "tipo": "laboratorio",
   "icone": "🔬",
   "titulo": "Investigue: o lápis no copo",
   "objetivo": "Prever, comparar situações mudando uma coisa por vez e dizer o que o teste permite concluir.",
   "objetivos": [
    "o3",
    "o1"
   ],
   "duracao": 20,
   "instrucao": "Hora de testar o seu palpite da etapa 1. São uma previsão, quatro registros curtos e uma conclusão. Anote também o que não saiu como esperava.",
   "recurso": "Copo transparente, água, lápis e régua. Deixe o celular longe da água.",
   "ferramenta": "Seus olhos e a régua. Foto é opcional.",
   "evidencia": "Sua previsão, os quatro registros e sua conclusão.",
   "origem": "criar",
   "semIA": "Funciona sem internet e sem IA.",
   "adiavel": true,
   "blocos": [
    {
     "id": "a",
     "titulo": "1. Antes de começar",
     "texto": [
      "Há duas explicações possíveis. Cada uma é uma **hipótese**.",
      "**Hipótese 1:** a forma do lápis mudou. **Hipótese 2:** só a aparência mudou.",
      "Um bom teste procura uma diferença entre elas. Às vezes, é preciso mais de um teste."
     ],
     "campos": [
      {
       "id": "previsao",
       "rotulo": "O que você espera ver se a hipótese 1 estiver certa? E se for a 2?"
      }
     ]
    },
    {
     "id": "b",
     "titulo": "2. Prepare a comparação",
     "texto": [
      "Confira na régua se o lápis está reto antes de começar.",
      "Apoie o lápis inclinado no copo vazio. Marque onde ficam o copo e você. Não mude a luz.",
      "Se o lápis se mexer ao colocar água, anote e repita."
     ],
     "campos": [
      {
       "id": "seco",
       "rotulo": "Registro 1. Copo vazio: descreva os contornos do lápis."
      }
     ]
    },
    {
     "id": "c",
     "titulo": "3. Coloque a água",
     "texto": [
      "Coloque a água devagar. Mantenha o lápis, o copo, a luz e o seu lugar iguais."
     ],
     "campos": [
      {
       "id": "agua",
       "rotulo": "Registro 2. Com água, do mesmo lugar: o que mudou na aparência?"
      }
     ]
    },
    {
     "id": "d",
     "titulo": "4. Mude só o ponto de vista",
     "texto": [
      "Agora mude apenas o lugar de onde você olha."
     ],
     "campos": [
      {
       "id": "lado",
       "rotulo": "Registro 3. De outro lugar: o que mudou? Se nada mudou, escreva isso."
      }
     ]
    },
    {
     "id": "e",
     "titulo": "5. Confira fora da água",
     "texto": [
      "Tire o lápis e compare com a régua. Ela mostra se ficou alguma deformação.",
      "Ela não mede a forma enquanto o lápis estava dentro da água."
     ],
     "campos": [
      {
       "id": "regua",
       "rotulo": "Registro 4. Fora da água, na régua: como está o alinhamento?"
      }
     ]
    },
    {
     "id": "f",
     "titulo": "6. O que o teste permite concluir?",
     "texto": [
      "Compare os registros com as suas previsões.",
      "Um objeto dobrado de verdade também pode mudar de aparência quando você troca de lugar."
     ],
     "itens": [
      {
       "id": "sem-dobra",
       "texto": "Imagine que alguém fez tudo isso e não percebeu nenhuma dobra. Qual é o melhor próximo passo?",
       "dica": "Um teste só pode decidir? Pense também se o registro conta o que a pessoa viu de verdade.",
       "opcoes": [
        [
         "a",
         "Descartar a explicação da luz e procurar outra"
        ],
        [
         "b",
         "Registrar a dobra mesmo assim, para bater com a aula"
        ],
        [
         "c",
         "Anotar as condições e repetir de outro ponto de vista"
        ]
       ],
       "certo": "c",
       "exp": "Um resultado diferente é informação. As condições podem não ter favorecido o efeito, e um teste só não decide."
      }
     ],
     "campos": [
      {
       "id": "conclusao",
       "rotulo": "Qual hipótese os seus registros apoiam? O que este teste não conseguiu mostrar?"
      }
     ]
    }
   ],
   "modelo": "Um jeito possível de responder. No copo vazio, os contornos aparecem alinhados. Com água, do mesmo lugar, a parte de baixo pode parecer deslocada. Ao mudar de lugar, o desalinhamento pode mudar; registre o que aconteceu no seu caso, mesmo que não perceba diferença. Fora da água, se a régua mostrar o lápis alinhado, não ficou deformação. Juntos, esses registros dão mais apoio à mudança de aparência. Limite: a régua não mediu a forma durante a imersão, e a mudança de ângulo sozinha não decide, porque um objeto dobrado também muda de aparência.",
   "pistas": [
    "Para cada hipótese, complete: \"se isso for verdade, eu devo ver…\".",
    "Se duas coisas mudarem juntas, você não sabe qual delas fez diferença.",
    "Separe: o que a régua mostrou fora da água e o que ela não pôde medir dentro."
   ]
  },
  {
   "id": "u01-sintese",
   "camada": "principal",
   "tipo": "registro",
   "icone": "✍",
   "titulo": "Defenda sua ideia",
   "objetivo": "Usar observações para defender uma conclusão, responder a uma objeção e reconhecer limites.",
   "objetivos": [
    "o1",
    "o2",
    "o3"
   ],
   "duracao": 14,
   "instrucao": "Compare o que você pensava com o que registrou. Escreva como se explicasse a um amigo. Se a prática ficou pendente, use a figura da luz e a comparação das linhas.",
   "recurso": "Seus registros e sua memória.",
   "ferramenta": "Os campos abaixo.",
   "evidencia": "Seu texto, guardado do jeito que você escreveu.",
   "relembrar": [
    {
     "rotulo": "O que eu pensava",
     "de": "u01-comeco:palpite"
    },
    {
     "rotulo": "O que eu previ",
     "de": "u01-laboratorio:previsao"
    },
    {
     "rotulo": "O que observei com água",
     "de": "u01-laboratorio:agua"
    },
    {
     "rotulo": "O que observei de outro lugar",
     "de": "u01-laboratorio:lado"
    },
    {
     "rotulo": "O que a régua mostrou",
     "de": "u01-laboratorio:regua"
    },
    {
     "rotulo": "O que a medida das linhas mostrou",
     "de": "u01-fontes:acrescentou"
    }
   ],
   "campos": [
    {
     "id": "sintese",
     "rotulo": "O que você pensava antes? O que mudou? Se manteve sua ideia, explique por quê."
    },
    {
     "id": "defesa",
     "rotulo": "Um amigo diz: \"esta foto da dobra prova que o lápis entortou\". Você concorda? Use duas observações e diga o que a foto não consegue mostrar.",
     "exemplo": "A foto mostra a aparência daquele lugar e daquele momento. Sem água, os contornos pareciam alinhados. Fora da água, a régua mostrou o lápis reto. Isso apoia mais a mudança de aparência. A foto não mostra a forma do lápis nem o caminho da luz."
    },
    {
     "id": "atencao-experiencia",
     "rotulo": "Duas pessoas honestas contam a mesma cena de jeitos diferentes. Explique como a atenção e a experiência anterior podem causar isso, com um exemplo seu.",
     "exemplo": "Na rua, quem procura um táxi repara nos carros e pode não ver um conhecido. Isso é a atenção. Quem já trabalhou com carros reconhece um som estranho que os outros só ouvem como barulho. Isso é a experiência anterior."
    },
    {
     "id": "duvida",
     "rotulo": "O que você ainda não conseguiria explicar com segurança? Se não tiver dúvida, diga o que investigaria a seguir."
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
    "Comece por uma observação sua. Depois diga qual das duas ideias ela apoia.",
    "Uma câmera também recebe luz que já passou pela água, pelo vidro e pelo ar.",
    "Para a atenção e a experiência, lembre das letras que sumiram e do desenho que parecia B ou 13."
   ]
  },
  {
   "id": "u01-avaliacao",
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
   "duracao": 12,
   "instrucao": "1. Copie o resumo. 2. Cole na conversa com o professor (ChatGPT) e escreva \"Pronto, estudei\". 3. Resolva o caso novo sem olhar a aula. 4. Volte aqui e anote o retorno do professor.",
   "recurso": "O resumo do que você fez. Ele não leva senhas nem chaves.",
   "ferramenta": "Botão \"Copiar resumo para avaliação\".",
   "evidencia": "O retorno do professor, com data. Estudar e praticar não dão nota: o domínio vem de resolver um caso novo sem ajuda."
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
   "recurso": "Tabela de idiomas da etapa Defenda sua ideia e a área Idiomas.",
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
   "id": "u01-ap-causas",
   "camada": "aprofundamento",
   "tipo": "registro",
   "icone": "🔀",
   "titulo": "A mesma pista, outra causa",
   "objetivo": "Procurar mais de uma causa e ver qual detalhe ajuda a escolher.",
   "objetivos": [
    "o1",
    "o3"
   ],
   "duracao": 10,
   "instrucao": "São quatro partes curtas. Em cada par de casos, só um detalhe muda. Descubra o que ele muda na resposta.",
   "recurso": "Este texto. Funciona sem internet.",
   "ferramenta": "Seus toques e uma resposta curta.",
   "evidencia": "Suas escolhas e o seu exemplo, guardados do jeito que você escreveu.",
   "blocos": [
    {
     "id": "a",
     "titulo": "1. A mesma frase, duas situações",
     "texto": [
      "Leia a situação antes da frase. A mesma frase pode contar o que você percebeu ou ir além."
     ],
     "itens": [
      {
       "id": "i1",
       "texto": "Você sente um cheiro forte vindo da cozinha do vizinho e diz: \"O bolo queimou.\" O que a frase faz?",
       "opcoes": [
        [
         "a",
         "Conta o que você percebeu"
        ],
        [
         "b",
         "Tira uma conclusão do cheiro"
        ]
       ],
       "certo": "b",
       "exp": "Pelo cheiro, dá para suspeitar. Se era bolo, e se queimou, você ainda não viu."
      },
      {
       "id": "i2",
       "texto": "Você abre o forno, vê o bolo preto por cima e diz: \"O bolo queimou.\" E agora?",
       "opcoes": [
        [
         "a",
         "Conta o que você percebeu"
        ],
        [
         "b",
         "Tira uma conclusão do cheiro"
        ]
       ],
       "certo": "a",
       "exp": "A frase é a mesma. Agora ela conta o que você está vendo."
      }
     ],
     "textoDepois": [
      "Não adianta decorar a frase. Pergunte sempre: o que a pessoa percebeu antes de falar?"
     ],
     "retornoDepois": true
    },
    {
     "id": "b",
     "titulo": "2. Um detalhe muda a causa",
     "texto": [
      "As folhas de uma planta estão amarelas. Alguém diz: \"Puseram veneno nela.\"",
      "Antes de aceitar, procure outra causa que combine com todas as pistas."
     ],
     "itens": [
      {
       "id": "i3",
       "texto": "A terra está seca e rachada. Qual causa combina melhor com as duas pistas?",
       "dica": "Uma das causas deixaria a terra diferente. Qual?",
       "opcoes": [
        [
         "a",
         "Sobrou água no vaso"
        ],
        [
         "b",
         "Faltou água no vaso"
        ],
        [
         "c",
         "As duas combinam igual"
        ]
       ],
       "certo": "b",
       "exp": "Terra seca combina com falta de água. Com água demais, ela não estaria seca."
      },
      {
       "id": "i4",
       "texto": "Agora a terra está encharcada e cheira mal. E então?",
       "dica": "Olhe o detalhe que mudou. Com qual causa ele não combina?",
       "opcoes": [
        [
         "a",
         "Sobrou água no vaso"
        ],
        [
         "b",
         "Faltou água no vaso"
        ],
        [
         "c",
         "As duas combinam igual"
        ]
       ],
       "certo": "a",
       "exp": "Só a terra mudou, e a causa mais provável mudou junto."
      }
     ],
     "textoDepois": [
      "Combinar com as pistas não prova a causa. Ainda falta conferir."
     ],
     "retornoDepois": true
    },
    {
     "id": "c",
     "titulo": "3. Como conferir?",
     "texto": [
      "Uma foto saiu com o menino borrado e a parede nítida. Talvez o menino tenha se mexido."
     ],
     "itens": [
      {
       "id": "i5",
       "texto": "Qual teste ajuda mais a conferir essa ideia?",
       "dica": "Procure o teste que muda só uma coisa, a que você quer conferir.",
       "opcoes": [
        [
         "a",
         "Trocar a câmera, a luz e o lugar da foto"
        ],
        [
         "b",
         "Olhar a mesma foto numa tela bem maior"
        ],
        [
         "c",
         "Repetir a foto igual, com ele bem parado"
        ]
       ],
       "certo": "c",
       "exp": "Só uma coisa muda: o movimento do menino. Se ele sair nítido, a ideia ganha força."
      }
     ]
    },
    {
     "id": "d",
     "titulo": "4. Agora com uma pista sua",
     "texto": [
      "Pense em algo que aconteceu nesta semana e que você explicou depressa."
     ],
     "campos": [
      {
       "id": "duas-causas",
       "rotulo": "Conte a pista. Escreva duas causas possíveis e um detalhe que faria você preferir uma delas."
      }
     ]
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
   "instrucao": "Escolha uma das três situações e responda só a ela. É treino: não serve como prova, porque você já viu as perguntas.",
   "recurso": "As três situações abaixo.",
   "ferramenta": "Campo abaixo.",
   "evidencia": "Resposta guardada como original.",
   "pontos": [
    "Som: você ouve um estrondo e pensa que vai chover. O que você ouviu? O que você concluiu? Dê outra explicação possível.",
    "Céu: o Sol parece andar durante a tarde. Marque a sombra de uma vareta em horários diferentes. O que as marcas mostram? **Nunca olhe direto para o Sol.**",
    "Sala de aula: uma criança diz que um objeto longe \"ficou menor\". Que pergunta você faria? Como usaria a régua?"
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
   "id": "u01-rec-relato",
   "camada": "recuperacao",
   "tipo": "registro",
   "icone": "↺",
   "titulo": "Reforço A: separar o que percebi do que concluí",
   "objetivo": "Separar a descrição da interpretação.",
   "objetivos": [
    "o1"
   ],
   "duracao": 5,
   "aparecequando": "erros:u01-relato-causa",
   "instrucao": "Escreva duas frases sobre o lápis. A primeira começa com \"Do meu ponto de vista, o lápis parece…\". A segunda começa com \"Eu acho que isso acontece porque…\".",
   "recurso": "O exercício da etapa Diferencie.",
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
   "objetivo": "Separar estímulo, sensação, percepção e inferência.",
   "objetivos": [
    "o1"
   ],
   "duracao": 5,
   "instrucao": "Pense numa campainha tocando. Que mudança chega ao ouvido? O que o ouvido detecta? O que você percebe? O que você conclui?",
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
 ],
 "termos": {
  "estímulo": "Estímulo é uma mudança que os sentidos podem detectar, como luz, som ou vibração.",
  "sensação": "Sensação é a detecção de um estímulo pelos sentidos.",
  "percepção": "Percepção é organizar e interpretar as informações dos sentidos. Sensação e percepção trabalham juntas; separamos as duas para estudar.",
  "inferência": "Inferência é uma conclusão tirada a partir de pistas. Ela pode estar certa ou errada.",
  "observação": "Observação é perceber e registrar informações, pelos sentidos ou com instrumentos.",
  "atenção": "Atenção é dar prioridade a algumas informações. Outras podem passar despercebidas ou ser esquecidas.",
  "experiência anterior": "É o que você já viveu e aprendeu. Ajuda a interpretar o que percebe, mas não garante o acerto.",
  "hipótese": "Hipótese é uma resposta provisória que podemos investigar e comparar com evidências.",
  "previsão": "Previsão é o que você espera observar se uma hipótese estiver certa.",
  "evidência": "Evidência é uma informação que ajuda a avaliar uma afirmação, a favor ou contra.",
  "refração": "Refração acontece quando a luz passa entre materiais em que sua velocidade é diferente. A direção dela também pode mudar.",
  "interface": "Interface é a superfície que separa dois materiais, como a água e o ar.",
  "índice de refração": "É um número que compara a velocidade da luz no vácuo com a velocidade dela naquele material.",
  "retina": "Retina é a camada no fundo do olho que responde à luz.",
  "transdução": "Transdução é transformar um estímulo, como a luz, em sinais do corpo.",
  "axônios": "Axônios são prolongamentos de células nervosas que conduzem sinais.",
  "tálamo": "Tálamo é uma região do cérebro que recebe e encaminha muitas informações dos sentidos.",
  "córtex visual": "Córtex visual é uma região do cérebro que participa do processamento da visão."
 },
 "sondagem": {
  "um": {
   "texto": "Você ouve um miado atrás do muro e diz: \"o gato do vizinho está ali\". O que você ouviu, sem interpretar?",
   "opcoes": [
    [
     "a",
     "Um som parecido com miado"
    ],
    [
     "b",
     "O gato do vizinho"
    ],
    [
     "c",
     "Um gato preso no muro"
    ]
   ],
   "certo": "a",
   "exp": "O som veio de trás do muro. De quem é o gato, ou se ele está preso, você ainda não conferiu."
  },
  "dois": {
   "texto": "O termômetro marca 39 °C. Lia diz: \"ele marca 39\". Rui diz: \"você está com gripe\". Quem interpretou?",
   "opcoes": [
    [
     "a",
     "Só Lia"
    ],
    [
     "b",
     "Os dois do mesmo jeito"
    ],
    [
     "c",
     "Só Rui"
    ]
   ],
   "certo": "c",
   "exp": "Lia leu o instrumento. Rui foi além da medida: a temperatura, sozinha, não mostra a causa. Se tudo isso já é fácil, tente explicar por quê."
  }
 }
}
/* PERCURSO-FIM */
);
