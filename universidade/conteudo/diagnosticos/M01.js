// Diagnóstico do módulo inteiro, de alternativas (22/12/2026, pedido do Flavio). Um por módulo, antes da primeira unidade.
// Não é avaliação: não dá nota nem domínio, e as respostas ficam em percursoPiloto["M01.U00@v3"] (U00 = o módulo).
// "Ainda não sei" é incluído pelo app em toda pergunta. O bloco entre DIAGNOSTICO-INICIO e DIAGNOSTICO-FIM precisa ser JSON.
// v2 (23/12/2026): reescrito pela matriz das Metodologias v1.4 (erros plausíveis, tamanhos parecidos, ordem sem padrão).
// v3 (24/12/2026): q01 e q02 com casos que a aula não usa e erros mais plausíveis (pareceres, seção 19). Espera o aceite do Flavio.
(window.UP_DIAGNOSTICOS = window.UP_DIAGNOSTICOS || []).push(
/* DIAGNOSTICO-INICIO */
{
 "modulo": "M01",
 "versao": 3,
 "titulo": "Diagnóstico do Módulo 01",
 "minutos": 10,
 "atualizado": "2026-12-24",
 "instrucao": "16 perguntas • cerca de 10 minutos • sem nota. Se não souber, escolha \"Ainda não sei\".",
 "perguntas": [
  {
   "id": "q01",
   "unidade": "M01.U01",
   "texto": "Você prova uma colher de sopa e faz careta. O que dá para registrar só com essa colherada?",
   "opcoes": [
    [
     "a",
     "O sal foi posto duas vezes"
    ],
    [
     "b",
     "O gosto está bem salgado"
    ],
    [
     "c",
     "A receita pede menos sal"
    ]
   ],
   "certo": "b",
   "exp": "O gosto salgado é o que você percebeu. Quanto sal foi posto e o que a receita pede, uma colherada não mostra."
  },
  {
   "id": "q02",
   "unidade": "M01.U01",
   "texto": "Dois amigos assistem à mesma transmissão. Um acompanha o goleiro; o outro, a torcida. O primeiro nota que o goleiro manca; o segundo, não. Qual explicação usa o que a história conta?",
   "opcoes": [
    [
     "a",
     "Cada um prestou atenção em uma parte da cena"
    ],
    [
     "b",
     "O primeiro conhece melhor aquele goleiro"
    ],
    [
     "c",
     "O segundo já esqueceu o que viu na jogada"
    ]
   ],
   "certo": "a",
   "exp": "A história diz o que cada um acompanhava. Conhecer o goleiro ou esquecer a jogada também seriam possíveis, mas nada aqui informa isso."
  },
  {
   "id": "q03",
   "unidade": "M01.U02",
   "texto": "Qual destas frases pode ser verdadeira ou falsa?",
   "opcoes": [
    [
     "a",
     "Feche a janela da sala"
    ],
    [
     "b",
     "Que horas a loja abre?"
    ],
    [
     "c",
     "A loja abre às nove horas"
    ]
   ],
   "certo": "c",
   "exp": "A última afirma algo que dá para conferir. As outras são uma ordem e uma pergunta."
  },
  {
   "id": "q04",
   "unidade": "M01.U02",
   "texto": "Ana acertou uma resposta. O que falta saber para dizer que ela sabia, e não que teve sorte?",
   "opcoes": [
    [
     "a",
     "Quantas pessoas também acertaram"
    ],
    [
     "b",
     "Quanto tempo ela levou para responder"
    ],
    [
     "c",
     "Em que ela se baseou para responder"
    ]
   ],
   "certo": "c",
   "exp": "O acerto, sozinho, não mostra que ela sabia. Precisamos descobrir as razões da resposta."
  },
  {
   "id": "q05",
   "unidade": "M01.U03",
   "texto": "Todo gato é um animal. Mimi é um gato. O que decorre só dessas duas frases?",
   "opcoes": [
    [
     "a",
     "Mimi é um animal"
    ],
    [
     "b",
     "Mimi vive numa casa"
    ],
    [
     "c",
     "Todo animal é um gato"
    ]
   ],
   "certo": "a",
   "exp": "A conclusão segue das duas frases. Viver numa casa pode até ser provável, mas não está nelas."
  },
  {
   "id": "q06",
   "unidade": "M01.U03",
   "texto": "Pedro mostra uma conta. Carla responde: \"você nem penteou o cabelo\". Qual é o problema da resposta?",
   "opcoes": [
    [
     "a",
     "Ela aponta um erro que não está na conta"
    ],
    [
     "b",
     "Ela fala de Pedro e não examina a conta"
    ],
    [
     "c",
     "Ela troca a conta de Pedro por outra conta"
    ]
   ],
   "certo": "b",
   "exp": "A aparência de quem calculou não diz se a conta está certa. É preciso examinar a conta."
  },
  {
   "id": "q07",
   "unidade": "M01.U04",
   "texto": "No verão aumentam a venda de sorvete e os acidentes em piscinas. O que pode explicar os dois aumentos juntos?",
   "opcoes": [
    [
     "a",
     "O calor pode influenciar as duas coisas"
    ],
    [
     "b",
     "O sorvete pode atrapalhar quem vai nadar"
    ],
    [
     "c",
     "Os acidentes podem dar vontade de sorvete"
    ]
   ],
   "certo": "a",
   "exp": "O calor é uma possível causa comum. Estes dados, sozinhos, ainda não demonstram a causa."
  },
  {
   "id": "q08",
   "unidade": "M01.U04",
   "texto": "Qual estudo ajuda mais a saber se um remédio funciona?",
   "opcoes": [
    [
     "a",
     "Um com muita gente, em que todos tomam o remédio"
    ],
    [
     "b",
     "Um com relatos bem detalhados de quem melhorou"
    ],
    [
     "c",
     "Um com grupos parecidos, com e sem o remédio"
    ]
   ],
   "certo": "c",
   "exp": "Sem um grupo parecido para comparar, não dá para saber quem melhoraria de qualquer jeito. Muita gente, sozinho, não resolve."
  },
  {
   "id": "q09",
   "unidade": "M01.U05",
   "texto": "Você quer saber se mais luz ajuda uma planta a crescer. Qual comparação é mais justa?",
   "opcoes": [
    [
     "a",
     "Uma planta no sol e outra na sombra, com água à vontade"
    ],
    [
     "b",
     "Várias plantas em cada luz, com a mesma água e o mesmo solo"
    ],
    [
     "c",
     "Várias plantas no sol, medidas no começo e no fim do mês"
    ]
   ],
   "certo": "b",
   "exp": "Várias plantas parecidas em cada grupo e só a luz mudando. Com uma planta de cada, a diferença pode ser dela mesma."
  },
  {
   "id": "q10",
   "unidade": "M01.U05",
   "texto": "Qual frase é uma hipótese sobre o crescimento das plantas?",
   "opcoes": [
    [
     "a",
     "Mais luz pode aumentar o crescimento"
    ],
    [
     "b",
     "Esta planta mede dez centímetros"
    ],
    [
     "c",
     "Quanto esta planta cresceu no mês?"
    ]
   ],
   "certo": "a",
   "exp": "Ela propõe uma resposta que dá para investigar. As outras são uma medida já registrada e uma pergunta."
  },
  {
   "id": "q11",
   "unidade": "M01.U06",
   "texto": "Um mapa de metrô não mostra todas as ruas. Para que ele continua sendo útil?",
   "opcoes": [
    [
     "a",
     "Escolher em qual estação trocar de linha"
    ],
    [
     "b",
     "Calcular a distância exata entre dois bairros"
    ],
    [
     "c",
     "Achar o caminho a pé até uma padaria"
    ]
   ],
   "certo": "a",
   "exp": "Um modelo deixa coisas de fora para servir bem a uma tarefa. Aqui, a tarefa é andar de metrô."
  },
  {
   "id": "q12",
   "unidade": "M01.U06",
   "texto": "Qual afirmação permite preparar um teste com resultado observável?",
   "opcoes": [
    [
     "a",
     "Este ímã tem uma energia que nada detecta"
    ],
    [
     "b",
     "Este ímã é mais bonito que o outro ímã"
    ],
    [
     "c",
     "Este ímã levanta um clipe de aço de um grama"
    ]
   ],
   "certo": "c",
   "exp": "Dá para fazer o teste e o resultado pode contrariar a frase. Nas outras não há um resultado que decida."
  },
  {
   "id": "q13",
   "unidade": "M01.U07",
   "texto": "Uma comunidade sem escrita conhece plantas que servem de remédio. Como esse saber pode durar por gerações?",
   "opcoes": [
    [
     "a",
     "Cada geração descobre tudo de novo, sozinha"
    ],
    [
     "b",
     "Os mais velhos mostram e os mais novos praticam"
    ],
    [
     "c",
     "O saber fica guardado no nome de cada planta"
    ]
   ],
   "certo": "b",
   "exp": "Mostrar, praticar e ensinar também conserva conhecimento. O nome ajuda a lembrar, mas não ensina o uso."
  },
  {
   "id": "q14",
   "unidade": "M01.U07",
   "texto": "Uma ideia foi registrada na Índia, desenvolvida em terras de língua árabe e estudada depois na Europa. O que isso mostra?",
   "opcoes": [
    [
     "a",
     "Que a ideia ficou igual em todo o caminho"
    ],
    [
     "b",
     "Que a versão mais recente é a original"
    ],
    [
     "c",
     "Que a ideia pode mudar enquanto circula"
    ]
   ],
   "certo": "c",
   "exp": "O conhecimento circula, e cada povo pode acrescentar ou mudar algo."
  },
  {
   "id": "q15",
   "unidade": "M01.U08",
   "texto": "Uma explicação científica foi mudada depois de novas observações. O que vale examinar primeiro?",
   "opcoes": [
    [
     "a",
     "Se as novas evidências justificam a mudança"
    ],
    [
     "b",
     "Se a explicação nova é mais fácil de entender"
    ],
    [
     "c",
     "Se a explicação antiga era aceita há mais tempo"
    ]
   ],
   "certo": "a",
   "exp": "O que pesa é a evidência. Ser simples ou antiga não decide."
  },
  {
   "id": "q16",
   "unidade": "M01.U08",
   "texto": "Outro grupo repetiu um experimento e o resultado foi diferente. Qual é o melhor próximo passo?",
   "opcoes": [
    [
     "a",
     "Ficar com o resultado do grupo mais conhecido"
    ],
    [
     "b",
     "Comparar os métodos e as condições dos dois"
    ],
    [
     "c",
     "Tirar a média dos dois e encerrar a questão"
    ]
   ],
   "certo": "b",
   "exp": "A diferença pode vir do modo de fazer, das condições ou da incerteza das medidas. Primeiro se compara isso."
  }
 ]
}
/* DIAGNOSTICO-FIM */
);
