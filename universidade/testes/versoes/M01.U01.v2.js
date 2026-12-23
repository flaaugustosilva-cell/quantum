// Percurso interativo de M01.U01 — PILOTO v2 (21/12/2026).
// Conteúdo: caderno do estudante do ChatGPT (21/12/2026), auditado contra a pesquisa do Gemini e conferido nas fontes
// abertas (parecer: docs/universidade/m01u01-pareceres.md, só no repositório privado). Os itens corrigidos estão
// marcados no parecer; o guia reservado do avaliador NÃO entra no app (casos, chaves e rubricas ficam fora).
// v1 (19/12/2026) era estrutura de teste com textos provisórios; os registros dela continuam guardados em
// percursoPiloto["M01.U01@v1"] e aparecem em "Registros de piloto guardados". Nada é copiado nem apagado.
// IDs das 7 etapas principais foram mantidos; campos e itens novos têm IDs novos.
// Formato e regras: conteudo/percursos/LEIA-ME.md. O bloco entre PERCURSO-INICIO e PERCURSO-FIM precisa ser JSON.
(window.UP_PERCURSOS = window.UP_PERCURSOS || []).push(
/* PERCURSO-INICIO */
{
  "codigo": "M01.U01",
  "versao": 2,
  "estado": "piloto",
  "atualizado": "2026-12-21",
  "titulo": "Percepção, atenção e inferência",
  "fonte": "Caderno do estudante M01.U01 (ChatGPT, 21/12/2026), auditado com a pesquisa do Gemini (21/12/2026); Currículo, Metodologias e Guia v1.3",
  "aviso": "Piloto v2 para testes. Os registros desta versão ficam separados e não contam como registro acadêmico oficial.",
  "pergunta": "O que podemos concluir a partir do que percebemos?",
  "metaDominio": "D3",
  "objetivos": [
    { "id": "o1", "texto": "Distinguir estímulo, percepção e inferência.", "meta": "D3" },
    { "id": "o2", "texto": "Explicar como a atenção e a experiência prévia afetam o relato.", "meta": "D3" },
    { "id": "o3", "texto": "Planejar uma verificação com um instrumento, reconhecendo seus limites.", "meta": "D3" }
  ],
  "comoEstudar": "Faça uma previsão. Leia ou observe um trecho curto. Feche a fonte e explique com suas palavras. Confira, mantenha o original e acrescente uma correção com o motivo. Registre qualquer pista recebida.",
  "revisoesTarefas": [
    { "dias": 1, "tarefa": "Desenhe de memória o percurso da luz até o relato. Marque onde uma hipótese entra na explicação." },
    { "dias": 7, "tarefa": "Um colega procura um livro pela cor e ignora o título certo. Explique como a tarefa e a lembrança da capa podem interferir. Como separar os efeitos?" },
    { "dias": 30, "tarefa": "Uma foto faz duas prateleiras paralelas parecerem convergentes. Planeje uma comparação, escolha um instrumento e identifique um limite." },
    { "dias": 90, "tarefa": "Crie uma demonstração para uma turma. Recolha previsões, separe sinal, experiência e inferência, proponha um controle e diga como avaliaria uma explicação rival." }
  ],
  "passos": [
    {
      "id": "u01-diagnostico", "camada": "principal", "tipo": "registro", "icone": "?",
      "titulo": "Diagnóstico: o lápis que parece dobrado",
      "objetivo": "Mostrar o que você já pensa antes da aula (diagnóstico, sem nota).",
      "objetivos": ["o1", "o3"], "duracao": 5,
      "instrucao": "Pare aqui antes de abrir a aula. Imagine um lápis reto parcialmente mergulhado em um copo transparente com água. De lado, ele parece dobrado na altura da superfície. Responda sem consultar nada. Se estiver só imaginando a cena, diga que é uma previsão.",
      "recurso": "Copo transparente com água e um lápis, ou a imaginação da cena.",
      "ferramenta": "Os campos abaixo, ou papel. Não precisa de internet nem de IA.",
      "evidencia": "Respostas guardadas como originais. O domínio continua NA: o diagnóstico não é avaliação.",
      "campos": [
        { "id": "vejo", "rotulo": "1. O que você consegue descrever sem propor uma causa?" },
        { "id": "explicacao", "rotulo": "2. Que explicação tentaria primeiro? Que outra possibilidade existe?" },
        { "id": "teste", "rotulo": "3. O que faria para distinguir essas possibilidades? Qual resultado faria você mudar de ideia?" },
        { "id": "nao-sei", "rotulo": "Uma coisa que ainda não sei" },
        { "id": "desenho", "rotulo": "Desenhe no papel como espera ver o lápis de lado e de cima. Descreva aqui onde imagina que as duas partes se encontram.", "opcional": true }
      ],
      "pistas": [
        "Separe o que outra pessoa conseguiria verificar da mesma posição daquilo que você está concluindo.",
        "Pense em duas coisas diferentes que poderiam ter mudado: o lápis ou o caminho da luz até seus olhos.",
        "Que mudança simples (tirar o lápis, mudar de lugar) daria resultados diferentes para cada explicação?"
      ]
    },
    {
      "id": "u01-aula", "camada": "principal", "tipo": "registro", "icone": "📖",
      "titulo": "Aula: do estímulo à inferência",
      "objetivo": "Diferenciar estímulo, percepção, atenção, experiência prévia e inferência.",
      "objetivos": ["o1", "o2", "o3"], "duracao": 10,
      "instrucao": "A aula tem cinco blocos curtos e os fundamentos. Abra um bloco por vez, responda a pergunta do bloco sem voltar ao texto e só então siga. Os fundamentos científicos ficam por último: leia depois de registrar suas previsões.",
      "recurso": "Texto da aula neste app (funciona sem internet). Glossário, mapa e história ficam em \"Para consultar\".",
      "ferramenta": "Leitura ativa: prever, ler um trecho, fechar e explicar, conferir.",
      "evidencia": "Respostas de cada bloco e a explicação final, guardadas como originais.",
      "blocos": [
        { "id": "a", "titulo": "A · O que chegou até você?",
          "texto": [
            "Um celular vibra dentro de uma mochila. A vibração se transmite pelo tecido, você sente um tremor e pensa \"chegou uma mensagem\". Uma chamada ou um alarme também poderiam produzir esse efeito.",
            "A vibração que alcança sua pele é o **estímulo**. A experiência de sentir um tremor é a **percepção**. A conclusão de que chegou uma mensagem é uma **inferência**.",
            "Conferir a tela pode mudar a última frase sem apagar o que você sentiu. Essa é uma pista importante para investigar erros."
          ],
          "campos": [{ "id": "a-recupere", "rotulo": "Feche e recupere: se o celular estivesse sem rede, qual parte da sua explicação você reconsideraria? Por quê?" }] },
        { "id": "b", "titulo": "B · Como transformar uma impressão em observação?",
          "texto": [
            "\"Tem alguém no quarto\" e \"da porta, com a luz apagada, vejo um contorno alto e escuro\" têm compromissos diferentes. A segunda frase informa onde e como olhar para conferir. A primeira atribui identidade ao contorno.",
            "Ao acender a luz, você reconhece um casaco. A nova iluminação mudou a informação disponível. A familiaridade com a forma de ombros pode ter contribuído para a primeira leitura. Só com esse relato, seria precipitado afirmar qual fator pesou mais."
          ],
          "campos": [{ "id": "b-tente", "rotulo": "Tente: reescreva \"a janela está suja\" como uma observação que um colega possa verificar. Depois proponha duas causas para o aspecto descrito." }] },
        { "id": "c", "titulo": "C · Para onde foi sua atenção?",
          "texto": [
            "Sem ler adiante, conte quantas vezes aparece a letra A na linha seguinte. Leia uma vez e cubra a linha.",
            "**A  O  A  E  U  A  I  O  A  E  A**",
            "Qual letra veio imediatamente depois do U? Agora confira. Você pode acertar as duas tarefas. O ponto é investigar como o objetivo de contar orientou sua busca.",
            "A atenção seleciona parte da informação para processamento prioritário. Algo presente na cena pode não entrar no relato. A ausência de uma palavra no relato também pode vir do esquecimento ou da escolha de palavras."
          ],
          "campos": [{ "id": "c-pergunta", "rotulo": "Pergunta: como distinguir \"ele não percebeu\" de \"ele percebeu, mas não achou importante contar\"?" }] },
        { "id": "d", "titulo": "D · O que você já sabia?",
          "texto": [
            "Complete mentalmente \"A _ C\" e \"12 _ 14\". Imagine agora o mesmo sinal manuscrito, ambíguo entre B e 13, nos dois espaços. As sequências aprendidas oferecem interpretações diferentes para o sinal.",
            "Compare os mecanismos. Na tarefa das letras, a instrução orientou **o que procurar**. Nas sequências, a experiência ofereceu uma expectativa sobre **o que o sinal poderia significar**. Os dois processos podem atuar juntos.",
            "Uma pessoa experiente pode identificar um padrão rapidamente e também esperar um padrão onde ele não existe. Para investigar, mantenha o sinal igual e varie o contexto. Para estudar atenção, mantenha a cena e varie a tarefa."
          ],
          "campos": [{ "id": "d-explique", "rotulo": "Feche e explique: dê um exemplo seu em que duas pessoas têm a mesma informação disponível e produzem relatos diferentes. Proponha uma maneira de verificar sua explicação." }] },
        { "id": "e", "titulo": "E · Que evidência faria diferença?",
          "texto": [
            "Volte ao lápis. Uma hipótese é que o objeto mudou de forma. Outra é que mudou o caminho da luz que chega aos olhos. Se ambas explicam a primeira impressão, ver a mesma cena novamente pode ajudar pouco.",
            "Preveja, para cada hipótese, o que aconteceria ao mudar só o ponto de vista e ao examinar o lápis fora da água. Pergunte se uma deformação temporária poderia desaparecer ao retirar o lápis. Um bom teste precisa considerar essa alternativa."
          ],
          "campos": [{ "id": "e-previsao", "rotulo": "Previsão: para cada hipótese, o que acontece ao mudar só o ponto de vista e ao examinar o lápis fora da água?" }] },
        { "id": "f", "titulo": "Fundamentos · Da luz ao relato",
          "texto": [
            "**Leia depois de registrar as previsões.** A luz do ambiente incide no lápis. Parte dela é espalhada em várias direções. Alguns raios chegam ao olho. A córnea e o cristalino ajudam a focalizar a luz na retina. A pupila é a abertura por onde a luz entra.",
            "Na retina, bastonetes e cones respondem à luz. A energia luminosa desencadeia alterações químicas que modificam a atividade elétrica dessas células. Essa conversão é a **transdução**. Circuitos da retina já transformam os sinais. Os axônios das células ganglionares formam o nervo óptico.",
            "A principal via visual passa pelo tálamo e chega ao córtex visual. Redes interligadas participam da análise de contrastes, bordas, posição e movimento. Reconhecer um lápis também mobiliza experiência anterior. Não existe um pequeno observador dentro da cabeça olhando uma fotografia."
          ],
          "campos": [{ "id": "f-confira", "rotulo": "Confira sua compreensão: em que ponto entram os fótons? Em que ponto há sinais nervosos? Em que ponto você já está propondo uma identidade para o objeto?" }] },
        { "id": "g", "titulo": "Fundamentos · Por que a parte submersa pode parecer deslocada?",
          "texto": [
            "A luz se propaga com velocidades diferentes no ar e na água. Ao atravessar obliquamente uma interface entre esses meios, ela muda de direção. Chamamos esse fenômeno de **refração**.",
            "Imagine uma linha perpendicular à superfície no ponto de passagem. Essa linha é a normal. Ao sair da água para o ar, um raio oblíquo transmitido se afasta da normal. Na incidência perpendicular, atravessa sem desvio angular. Portanto, mudar de meio não garante uma mudança de direção. Se a inclinação dentro da água for grande demais, a luz nem sai para o ar: ela é refletida de volta para a água (reflexão interna total).",
            "Para construir a posição aparente, prolongue para trás, em linha reta, os raios que chegaram ao observador. Num modelo simples com superfície plana e observação quase perpendicular, eles parecem vir de um ponto mais próximo da superfície. Pontos fora da água têm outro percurso óptico. As partes podem parecer desalinhadas.",
            "**Cuidado com o copo.** Olhando pela lateral, a luz pode passar por água, vidro e ar. A curvatura da parede também altera a imagem. O modelo de uma superfície plana ajuda a pensar, mas não prevê sozinho a fotografia exata do seu copo.",
            "**Uma conta que dá sentido ao modelo.** Para um ponto visto do ar, quase na vertical, através de uma superfície plana: profundidade aparente ≈ profundidade real × índice do ar ÷ índice da água. Com 12 cm, índice do ar ≈ 1,00 e da água ≈ 1,33, obtemos 12 ÷ 1,33 ≈ 9,0 cm. A diferença aparente é de cerca de 3 cm. É um exemplo calculado, não uma medida do seu experimento."
          ],
          "campos": [{ "id": "g-limite", "rotulo": "Teste o limite: a conta continuaria sendo uma boa previsão para uma foto lateral através de vidro curvo? Qual hipótese do modelo mudou?" }] },
        { "id": "h", "titulo": "Fundamentos · Como saber o que a experiência demonstra?",
          "texto": [
            "**Observação:** \"Deste lugar, os contornos parecem desalinhados junto à água.\" **Hipótese:** \"A mudança do percurso da luz contribui para o desalinhamento.\" **Modelo:** raios que mudam de direção nas interfaces permitem prever posições aparentes. **Previsão:** alterar o ponto de vista pode alterar o desalinhamento aparente. **Evidência:** registros comparáveis obtidos nas condições descritas, inclusive resultados inesperados. **Conclusão:** afirmação limitada ao que os registros permitem decidir entre as alternativas.",
            "Uma câmera também recebe luz que já percorreu o sistema óptico. Se a foto mostrar o desalinhamento, isso indica que o padrão pode ser registrado por outro detector. Para decidir se o lápis mudou fisicamente, convém obter uma medida da sua forma por outro procedimento.",
            "**O que ainda se discute?** Há evidências de que tarefa e contexto influenciam respostas. Localizar o efeito é mais difícil: uma expectativa pode orientar o olhar, alterar uma decisão, influenciar uma lembrança ou, em certas condições, afetar o processamento perceptivo. Um relato isolado não separa essas alternativas. Modelos de inferência perceptiva descrevem como sinais ambíguos e regularidades aprendidas podem sustentar interpretações, sem exigir contas conscientes. A extensão em que crenças alteram diretamente a experiência visual continua em debate."
          ] }
      ],
      "campos": [
        { "id": "explique", "rotulo": "Registro do passo 2 (sem consultar): explique a diferença entre perceber e inferir com um exemplo diferente dos apresentados. Diga como testaria sua inferência." }
      ],
      "consulta": [
        { "id": "historia", "titulo": "Uma breve história do problema",
          "texto": [
            "**Século X.** Ibn Sahl usou uma relação geométrica equivalente à lei da refração, séculos antes da formulação europeia.",
            "**Século XI.** Ibn al-Haytham estudou como a luz que vem dos objetos chega ao olho. Perguntar pelo caminho da luz abriu a possibilidade de variar iluminação e abertura para investigar a visão.",
            "**Século XVII.** A relação matemática associada a Snell e Descartes permitiu calcular ângulos de refração. A pergunta passou a incluir \"quanto o raio muda de direção?\".",
            "**Século XIX.** Helmholtz propôs que a experiência participa de inferências inconscientes sobre as causas dos sinais sensoriais. A ideia ajuda a formular hipóteses sobre sinais ambíguos.",
            "**1999.** Simons e Chabris estudaram a detecção de eventos inesperados durante uma tarefa de atenção. Omissões em tarefas específicas não autorizam concluir que toda pessoa ignorará o mesmo evento.",
            "Investigue: qual dessas abordagens ajuda a explicar a imagem registrada por uma câmera? Qual ajuda a explicar por que duas pessoas descrevem detalhes diferentes da mesma foto?"
          ] },
        { "id": "mapa", "titulo": "Mapa conceitual",
          "fluxo": [
            ["Objeto e iluminação", "Luz que chega ao olho"], ["Meios e ângulo", "Luz que chega ao olho"],
            ["Luz que chega ao olho", "Transdução na retina"], ["Transdução na retina", "Processamento visual"],
            ["Atenção", "Processamento visual"], ["Processamento visual", "Percepção"],
            ["Percepção", "Relato em condições descritas"], ["Percepção", "Interpretação"],
            ["Experiência e expectativas", "Interpretação"], ["Interpretação", "Hipótese e previsão"],
            ["Relato em condições descritas", "Comparação com novos registros"], ["Hipótese e previsão", "Comparação com novos registros"],
            ["Instrumento e limites", "Comparação com novos registros"], ["Comparação com novos registros", "Conclusão revisável"]
          ],
          "texto": [
            "Leitura sem diagrama: a cena e o caminho da luz condicionam o estímulo. O sistema visual transforma sinais. Atenção e experiência podem influenciar vários pontos do processo. Comparamos o relato e as previsões com novos registros para revisar a interpretação. As setas simplificam uma rede com influências recíprocas."
          ] },
        { "id": "glossario", "titulo": "Glossário de bolso",
          "texto": ["As raízes ajudam a lembrar os termos; o uso científico atual pode ser diferente do sentido antigo. A separação entre sensação e percepção é didática: manuais introdutórios chamam de sensação a detecção pelos receptores e de percepção a organização e interpretação, mas no sistema nervoso o processamento é contínuo. Raízes latinas e gregas conferidas no Online Etymology Dictionary em 22/12/2026; o caminho de cada palavra até o português não foi conferido em dicionário de língua portuguesa."],
          "tabela": { "cab": ["Termo", "Raiz", "Uso na unidade"], "linhas": [
            ["Estímulo", "Latim stimulus, aguilhão (vara pontuda)", "Variação física ou química capaz de atuar num receptor."],
            ["Sensação", "Latim medieval sensatio, de sensus, sentido", "Experiência sensorial elementar, distinguida aqui para fins didáticos."],
            ["Percepção", "Latim perceptio, de percipere, tomar por inteiro", "Organização e experiência de informação sensorial."],
            ["Atenção", "Latim attentio, de attendere, estender em direção a", "Priorização de informação ou tarefa."],
            ["Observação", "Latim observare, vigiar, notar", "Registro deliberado de algo sob condições descritas."],
            ["Inferência", "Latim inferre, levar para dentro; concluir", "Passagem de indícios a uma conclusão."],
            ["Hipótese", "Grego hypóthesis, o que se põe por baixo; base, suposição", "Explicação provisória que orienta previsões."],
            ["Modelo", "Italiano modello, do latim modulus, pequena medida", "Representação seletiva usada para explicar ou prever."],
            ["Evidência", "Latim evidentia, clareza; de videre, ver", "Informação relevante para avaliar uma afirmação."],
            ["Refração", "Latim tardio refractio, de refringere, quebrar", "Mudança de propagação da luz ao passar entre meios."],
            ["Transdução", "Latim transducere, conduzir através", "Conversão de um estímulo em alteração de sinal biológico."],
            ["Ilusão", "Latim illusio, zombaria, engano; de illudere, brincar com", "Experiência que diverge de uma propriedade definida por comparação independente."]
          ] } },
        { "id": "oito", "titulo": "Uma cena, oito perguntas",
          "texto": [
            "Filosofia: o que justifica passar de \"parece\" para \"é\"? · Física: por quais meios a luz viajou? · Biologia: que células respondem à luz? · Neurociência: que transformações separam a retina do reconhecimento? · Psicologia cognitiva: que detalhe sua tarefa favoreceu? · Matemática: que grandeza você comparou e com que unidade? · História da ciência: que pergunta se tornou mensurável com um modelo? · Linguagem e método científico: como escrever uma frase que outra pessoa consiga testar?",
            "Escolha duas perguntas e conecte as respostas em uma explicação de quatro linhas (opcional)."
          ] }
      ],
      "pistas": [
        "Qual parte chegou aos sentidos? Qual parte você concluiu?",
        "Pense na vibração do celular: estímulo, o que você sentiu e o que concluiu. Faça o mesmo com o seu exemplo.",
        "Para testar uma inferência, procure uma informação que seria diferente se ela estivesse errada."
      ]
    },
    {
      "id": "u01-relato-causa", "camada": "principal", "tipo": "classificar", "icone": "✎",
      "titulo": "Exercício: registro ou interpretação?",
      "objetivo": "Separar o relato do que aparece da causa ou interpretação proposta.",
      "objetivos": ["o1", "o2"], "duracao": 8,
      "instrucao": "Classifique cada frase: R se descreve uma aparência ou um registro, I se interpreta ou atribui causa. Escreva suas justificativas antes. O retorno aparece só depois que você responder as seis frases.",
      "recurso": "Seis frases sobre o lápis na água.",
      "ferramenta": "Os botões abaixo. A primeira escolha fica guardada.",
      "evidencia": "Justificativas e primeira escolha em cada frase. Errou alguma? A recuperação aparece na trilha.",
      "retornoAoFinal": true,
      "campos": [
        { "id": "justificativas", "rotulo": "Antes de escolher: escreva em poucas palavras por que cada frase é R ou I (1 a 6)" }
      ],
      "opcoes": [["registro", "R · Aparência ou registro"], ["interpretacao", "I · Interpreta ou atribui causa"]],
      "itens": [
        { "id": "g1", "texto": "1. Da esquerda, vejo dois trechos do lápis que parecem não se encontrar.", "certo": "registro", "exp": "R. O ponto de vista está informado e a frase trata da aparência." },
        { "id": "g2", "texto": "2. A pressão da água entortou o lápis.", "certo": "interpretacao", "exp": "I. Atribui uma deformação e uma causa. Como verificaria a forma real?" },
        { "id": "g3", "texto": "3. Na segunda foto, a ponta aparece duas quadrículas à direita da marca.", "certo": "registro", "exp": "R. É possível conferir a posição na imagem. Quadrículas na foto não medem diretamente o deslocamento real." },
        { "id": "g4", "texto": "4. A ponta mudou de lugar porque o lápis escorregou.", "certo": "interpretacao", "exp": "I. Escorregar é uma explicação possível. Procure uma marca de referência no apoio." },
        { "id": "g5", "texto": "5. Depois que mudei de cadeira, a quebra pareceu menor.", "certo": "registro", "exp": "R. Registrar uma sequência temporal ainda deixa aberta a causa da mudança." },
        { "id": "g6", "texto": "6. Minha colega não mencionou a ponta porque estava contando reflexos.", "certo": "interpretacao", "exp": "I. A tarefa pode ter influenciado o relato. Compare instruções e pergunte o que a colega lembra." }
      ],
      "depois": "Se confundiu as categorias, faça a recuperação A. Se acertou, transforme uma interpretação em hipótese testável e escreva uma previsão que poderia falhar (campo opcional abaixo).",
      "camposDepois": [
        { "id": "hipotese-testavel", "rotulo": "Opcional: uma interpretação reescrita como hipótese testável e uma previsão que poderia falhar", "opcional": true }
      ],
      "pistas": [
        "Pergunte: outra pessoa, do mesmo lugar, conseguiria conferir isso olhando ou medindo?",
        "Palavras como \"porque\", \"entortou\" ou \"escorregou\" costumam indicar uma causa proposta."
      ]
    },
    {
      "id": "u01-fontes", "camada": "principal", "tipo": "fontes", "icone": "📚",
      "titulo": "Materiais selecionados: pesquisa e leitura ativa",
      "objetivo": "Estudar um texto e uma demonstração e registrar o que a fonte acrescentou.",
      "objetivos": ["o1", "o2", "o3"], "duracao": 27,
      "instrucao": "Reserve cerca de 15 minutos para o texto, 8 para a demonstração e 4 para recuperar as ideias. Antes, recupere seus desenhos e escreva a previsão. Se a fonte for longa, divida a sessão. Registre apenas a parte realmente consultada. Sem internet, use as alternativas internas indicadas em cada material e diga que usou a alternativa.",
      "recurso": "Texto de Baldo e Haddad (trecho indicado) e a demonstração de Müller-Lyer, ou as alternativas sem internet. Complementares são opcionais.",
      "ferramenta": "Roteiro antes, durante e depois de cada material. Ficha do recurso nos campos abaixo.",
      "evidencia": "Previsão guardada antes da consulta, ficha de cada recurso, medidas da demonstração e status de cada material.",
      "campos": [
        { "id": "previsao", "rotulo": "Antes: o que você prevê ao mudar o ângulo de visão? Qual parte da previsão depende do copo usado?" },
        { "id": "ficha-texto", "rotulo": "Ficha do texto: título e trecho lido (ou \"alternativa interna: seção Fundamentos\") · uma afirmação · a evidência apresentada · uma limitação" },
        { "id": "texto-perguntas", "rotulo": "Feche o texto e responda: o que separa o estímulo da percepção? Que informação distinguiria uma mudança no objeto de uma mudança na imagem? O que sua primeira explicação deixou de considerar?" },
        { "id": "ml-estimativa", "rotulo": "Müller-Lyer, antes de medir: qual trecho central parece maior (ou iguais)? Estime a diferença em mm" },
        { "id": "ml-medidas", "rotulo": "Medidas entre as junções das hastes (superior e inferior, em mm) e o erro: diferença estimada menos diferença medida, na ordem superior menos inferior" },
        { "id": "ml-explique", "rotulo": "Sem olhar: o que a régua resolveu e o que segue sem explicação? A conclusão mudaria se você soubesse antes que os segmentos deviam ser iguais?" },
        { "id": "acrescentou", "rotulo": "Depois: o que as fontes acrescentaram ao que você pensava e a qual objetivo (O1, O2 ou O3) isso contribui?" }
      ],
      "posicaoMateriais": 1,
      "materiais": [
        { "ref": "pc-ilusoes", "funcao": "Texto essencial: percepção como construção ativa, inferências inconscientes (Helmholtz) e três tipos de ilusão (ópticas, sensoriais e cognitivas).", "minutos": "12–15 (trecho)",
          "extensao": "Auditoria de 21/12/2026: página oficial na SciELO, títulos das seções, licença CC BY-NC 4.0 e as frases sobre Helmholtz e sobre os três tipos de ilusão. A auditoria não leu o texto inteiro.",
          "trecho": "Resumo, Introdução e \"Ilusões e a fenomenologia da percepção\". Pule, nesta etapa, as seções sobre filosofia do conhecimento e arte.",
          "alternativaManual": "Sem internet ou sem acesso: use os blocos de Fundamentos da Aula (neste app) como texto interno e registre na ficha que usou a alternativa interna.",
          "roteiro": { "antes": "Quando vemos uma ilusão, o erro está na luz lá fora, no olho ou na interpretação de sinais ambíguos? Escreva sua previsão.", "durante": "Anote só três coisas: uma afirmação sobre como expectativas participam da percepção, os três tipos de ilusão e uma limitação ou ponto em aberto.", "depois": "Feche o texto. Como a classificação dos autores ajuda a comparar o lápis no copo com uma ilusão desenhada no papel? Que informação faltaria para decidir se dois relatos diferentes vieram da expectativa ou da atenção?" } },
        { "ref": "pc-muller-lyer", "funcao": "Demonstração essencial: medir o próprio erro numa ilusão de comprimento.", "minutos": "8",
          "extensao": "Auditoria de 21/12/2026: página oficial (interação \"Show result\", atualização de 27/11/2026, citação de Amir e Firestone, 2025). Sem aviso de licença: só o link, nada é copiado para o app.",
          "alternativaManual": "Em papel, sem internet: peça a alguém que trace dois segmentos horizontais de mesmo comprimento, com pequenas hastes inclinadas nas pontas, voltadas para dentro em um e para fora no outro, sem revelar as medidas. Estime, depois meça entre as junções das hastes. Se os desenhos saíram desiguais, use os valores reais.",
          "roteiro": { "antes": "Você acha que vai acertar o comprimento só olhando? Quanto de erro espera?", "durante": "Arraste a seta até onde parece o meio e toque em \"Show result\". Anote o erro. Ou faça a versão em papel.", "depois": "Um único resultado não mostra como todas as pessoas perceberiam as figuras. Esta demonstração investiga julgamento de comprimento; o lápis envolve também uma mudança física no percurso da luz." } },
        { "ref": "pc-simons-atencao", "opcional": true, "funcao": "Complementar (O2): microdemonstração de atenção seletiva com um evento inesperado.", "minutos": "2",
          "extensao": "Auditoria de 21/12/2026: existência e duração (cerca de 1 min 21 s) conferidas em páginas que indicam o vídeo; o vídeo em si não foi assistido pela auditoria (reconferência pendente).",
          "roteiro": { "antes": "Se você já conhece este vídeo, registre isso: o efeito depende de não saber o que vai acontecer.", "durante": "Siga a instrução do vídeo (contar passes) e anote a contagem.", "depois": "O que você deixou de relatar? Isso mostra que você não percebeu, ou que percebeu e não guardou? O que faltaria para separar as duas coisas?" } },
        { "ref": "pc-bach-mascara", "opcional": true, "funcao": "Complementar (O2): conhecimento prévio sobre rostos numa máscara côncava que parece convexa.", "minutos": "5",
          "extensao": "Auditoria de 21/12/2026: página oficial e descrição da demonstração (atualizada em 24/01/2026).",
          "roteiro": { "antes": "Saber que a máscara é côncava vai mudar o que você vê?", "durante": "Observe a máscara girar. Quando ela parece um rosto normal?", "depois": "Separe o estímulo, a percepção e a inferência neste caso. Que papel teve a experiência com rostos?" } },
        { "ref": "pc-bach-adelson", "opcional": true, "funcao": "Complementar (O1): inferência sobre luz e sombra (quadrados A e B).", "minutos": "5",
          "extensao": "Auditoria de 21/12/2026: página oficial e interações (\"Draw cover\", \"Animate\").",
          "roteiro": { "antes": "Os quadrados A e B têm o mesmo tom? Escreva sua resposta antes de testar.", "durante": "Ligue \"Draw cover\" e compare os dois quadrados isolados.", "depois": "O que a cobertura funcionou como instrumento? O que ela não explica sobre a sua experiência?" } }
      ],
      "pistas": [
        "Na ficha, separe o que a fonte afirma da evidência que ela apresenta.",
        "Na demonstração, a régua mede o comprimento físico. O que ela não mede?"
      ]
    },
    {
      "id": "u01-laboratorio", "camada": "principal", "tipo": "laboratorio", "icone": "🔬",
      "titulo": "Laboratório: o desalinhamento acompanha o quê?",
      "objetivo": "Planejar e fazer uma verificação com instrumento, mudando um fator por vez e reconhecendo os limites.",
      "objetivos": ["o3", "o1"], "duracao": 25,
      "instrucao": "Pergunta: o desalinhamento aparente acompanha a forma do lápis, o meio atravessado pela luz ou a posição de observação? Planeje (5 min), compare (10 min) e interprete (10 min). Registre cada condição antes de passar à próxima. Se a dobra não aparecer, preserve o registro: verifique o ângulo e o contraste e faça uma segunda série mudando um fator por vez. Não invente resultados.",
      "recurso": "Copo transparente, água, lápis, papel, régua e fita para marcar posições. Câmera opcional. Use uma superfície estável e mantenha o celular longe da água.",
      "ferramenta": "Seus olhos, a régua e, se quiser, a câmera. A foto fica no seu aparelho; o app guarda só o que você escrever.",
      "evidencia": "Hipóteses, registro de cada condição, interpretação e conclusão limitada, guardados como originais; revisão depois de conferir.",
      "origem": "criar",
      "semIA": "Funciona sem IA e sem internet: copo, água, lápis, régua e papel. Sem materiais, analise uma demonstração equivalente identificada e diga que são dados de terceiros.",
      "campos": [
        { "id": "hipoteses", "rotulo": "Planeje: duas hipóteses. Para cada uma, um resultado esperado e outro que a enfraqueceria" },
        { "id": "condicoes", "rotulo": "Montagem: marca da base do copo, ponto de observação A, altura e inclinação do lápis, como comparou a aparência (desenho no quadriculado ou foto com referência fixa) e alinhamento do lápis fora do copo conferido com a régua" },
        { "id": "a-seco", "rotulo": "1. A seco (copo vazio): o que observei · medida ou desenho · luz, altura e direção do olhar · o que pode ter interferido" },
        { "id": "a-agua", "rotulo": "2. A com água (mesma câmera, enquadramento, zoom e luz): o que observei · medida ou desenho · o que pode ter interferido" },
        { "id": "b-agua", "rotulo": "3. B com água (mudei só a posição de observação): o que mudou e o que permaneceu" },
        { "id": "retorno-a", "rotulo": "4. Retorno a A: o padrão reaparece? Se algo se moveu, qual comparação ficou comprometida?" },
        { "id": "fora-copo", "rotulo": "5. Fora do copo: alinhamento do lápis conferido com a régua" },
        { "id": "interprete", "rotulo": "Interprete: o que a comparação A seco × A com água variou? E A × B com água? Qual resultado contrariou sua previsão (ou qual contrariaria)?" },
        { "id": "limites", "rotulo": "Limites: o que a régua informa sobre a forma antes e depois? O que fica incerto durante a imersão? Por que importa que a foto repita parte do caminho óptico do olho?" },
        { "id": "conclusao", "rotulo": "Conclusão usando \"nas condições testadas\", \"os dados favorecem\" e \"ainda não consegui distinguir\"" }
      ],
      "modelo": "Para conferir depois de registrar (não é a única resposta aceitável): sem água, o lápis aparece contínuo. Com água, vista de lado, a parte submersa costuma parecer deslocada na linha da água, e o deslocamento muda quando só a posição de observação muda. Ao voltar a A, o padrão deve reaparecer; fora do copo, a régua mostra o lápis reto. Os dados favorecem a hipótese do percurso da luz (refração nas interfaces água, vidro e ar; num copo redondo, a curvatura da parede também altera a imagem). A foto confirma que o padrão existe na luz que chega à câmera, não que o lápis mudou de forma. A régua não mede a forma durante a imersão: uma deformação temporária só fica improvável, não descartada por esse instrumento. Um resultado nulo bem registrado também é evidência.",
      "pistas": [
        "O que permaneceu igual entre as duas condições que você comparou?",
        "O que o instrumento realmente registrou: a forma do lápis ou a luz que chegou até ele?",
        "Proponha um resultado que, se aparecesse, contrariaria a sua hipótese."
      ]
    },
    {
      "id": "u01-sintese", "camada": "principal", "tipo": "registro", "icone": "✍",
      "titulo": "Síntese, dúvida, debate e idiomas",
      "objetivo": "Explicar sem consulta o que mudou, o que ainda está em aberto, e ligar o conceito ao inglês e ao mandarim.",
      "objetivos": ["o1", "o2", "o3"], "duracao": 15,
      "instrucao": "Sem consultar, complete a síntese (cerca de 8 minutos). Depois reabra o diagnóstico: preserve o que escreveu antes e destaque uma mudança de raciocínio. Se manteve a hipótese, diga qual evidência aumentou ou diminuiu sua confiança. Idiomas (4 min) e debate (3 min) vêm no fim; o desempenho linguístico fica separado de O1–O3.",
      "recurso": "Suas respostas anteriores (só depois de escrever a síntese). Tabela de idiomas em \"Para consultar\".",
      "ferramenta": "Campos abaixo. Debate opcional com o Q; sem IA, escreva você mesmo a melhor objeção.",
      "evidencia": "Síntese autoral, mudança de raciocínio e dúvida guardadas como originais; ajudas registradas à parte.",
      "debate": true,
      "campos": [
        { "id": "sintese", "rotulo": "Eu pensava que… · Ao comparar ___ com ___, observei… · A explicação que agora considero mais plausível é… porque…" },
        { "id": "atencao-experiencia", "rotulo": "Minha atenção foi dirigida a… · Minha experiência anterior pode ter…" },
        { "id": "instrumento", "rotulo": "O instrumento ajudou a… mas não conseguiu…" },
        { "id": "mudaria", "rotulo": "Eu mudaria de ideia se…" },
        { "id": "mudanca", "rotulo": "Reabra o diagnóstico: que mudança de raciocínio você destaca (ou que evidência mudou sua confiança)?" },
        { "id": "duvida", "rotulo": "A pergunta que levo comigo (minha dúvida)" },
        { "id": "debate", "rotulo": "Debate (opcional): escolha uma pergunta, formule uma tese, uma evidência, a melhor objeção e a tese revisada", "opcional": true },
        { "id": "idiomas", "rotulo": "Idiomas (opcional): uma frase em inglês e uma em mandarim, e a diferença entre looks e is", "opcional": true }
      ],
      "consulta": [
        { "id": "debate-perguntas", "titulo": "Perguntas para o debate",
          "texto": [
            "Duas pessoas podem ser honestas e discordar sobre o que viram? Como investigar sem presumir que uma mentiu?",
            "Se todos viram a mesma dobra, que explicações ainda são possíveis?",
            "Uma câmera que registra a dobra é uma testemunha independente para qual pergunta?",
            "Um professor deve mostrar a explicação antes da demonstração? Que diferença isso pode fazer nos relatos da turma?"
          ] },
        { "id": "idiomas", "titulo": "Idiomas em contexto: percepção, perception, 知觉",
          "texto": [
            "Inglês: I see a pencil. (Eu vejo um lápis.) It looks bent. (Ele parece torto.) Is it really bent? (Ele está mesmo torto?) Em looks bent, a palavra looks marca aparência.",
            "Mandarim: 我看见一支铅笔。 Wǒ kànjiàn yì zhī qiānbǐ. (Vejo um lápis.) 铅笔看起来是弯的。 Qiānbǐ kàn qǐlai shì wān de. (O lápis parece torto.) 看起来 indica como algo parece. 支 é o classificador usado para um lápis. 一 (yī) é pronunciado yì antes de 支; em 看起来, o 来 costuma ser átono.",
            "Pratique: cubra as traduções, leia em voz alta, diga em inglês \"vejo água\" e escreva o caractere de água. Confira com I see water e 水. Isto não dá XP nem conta como domínio acadêmico; a prática ampliada fica na área Idiomas."
          ],
          "tabela": { "cab": ["Português", "Inglês", "Mandarim"], "linhas": [
            ["percepção", "perception", "知觉 · zhījué"], ["atenção", "attention", "注意力 · zhùyìlì"], ["água", "water", "水 · shuǐ"],
            ["lápis", "pencil", "铅笔 · qiānbǐ"], ["ver", "see", "看见 · kànjiàn"], ["dobrado ou curvo", "bent", "弯的 · wān de"]
          ] } }
      ],
      "pistas": [
        "Comece pelo que você pensava no diagnóstico e diga o que o fez mudar (ou manter).",
        "Para a objeção: qual resultado do laboratório outra pessoa poderia explicar de outro jeito?"
      ]
    },
    {
      "id": "u01-avaliacao", "camada": "principal", "tipo": "avaliacao", "icone": "✓",
      "titulo": "Pronto, estudei: resumo e devolutiva",
      "objetivo": "Levar à conversa de avaliação um resumo fiel do que foi feito e registrar a devolutiva antes de seguir.",
      "objetivos": ["o1", "o2", "o3"], "duracao": 5,
      "instrucao": "Formativa: escolha uma evidência para cada objetivo e confira se consegue separar sinal e interpretação, explicar duas influências sobre o relato e propor uma comparação com instrumento. Corrija lacunas antes. Final: copie o resumo, envie ao professor (ChatGPT) com \"Pronto, estudei\", aguarde uma situação inédita e responda sem consultar a aula nem receber pistas. Depois registre aqui a devolutiva.",
      "recurso": "Resumo gerado a partir dos seus registros, sem chaves, senhas ou configurações.",
      "ferramenta": "Botão \"Copiar resumo para avaliação\".",
      "evidencia": "Devolutiva registrada com data. D3 exige explicar, justificar e aplicar corretamente em situação inédita, sem ajuda relevante; um objetivo não compensa outro. Conclusão da tela e tempo de estudo não demonstram domínio."
    }
  ],
  "aprofundamento": [
    {
      "id": "u01-ap-relatos", "camada": "aprofundamento", "tipo": "registro", "icone": "🎬",
      "titulo": "Dois relatos da mesma cena",
      "objetivo": "Ver como a tarefa de atenção muda relatos da mesma cena.",
      "objetivos": ["o2"], "duracao": 20,
      "instrucao": "Mostre a mesma cena por igual tempo a duas pessoas. Peça a uma que procure cores e à outra que procure formas. Colete relatos independentes e depois uma descrição livre. Compare detalhes comuns, omissões e interpretações. Troque as tarefas em outra cena. Com duas pessoas, diferenças individuais continuam sendo uma explicação possível.",
      "recurso": "Uma foto ou cena qualquer e duas pessoas. Opcional: o filme Rashomon (pc-f-rashomon; ficção, não é evidência).",
      "ferramenta": "Tabela simples: detalhe, relato 1, relato 2, hipótese.",
      "evidencia": "Lista de divergências com hipóteses, guardada como original.",
      "campos": [{ "id": "divergencias", "rotulo": "Detalhes comuns, omissões e interpretações de cada relato, e uma hipótese para cada divergência" }]
    },
    {
      "id": "u01-ap-optica", "camada": "aprofundamento", "tipo": "registro", "icone": "🔍",
      "titulo": "Óptica: copo de faces planas × copo redondo",
      "objetivo": "Ver o que a geometria do recipiente muda na imagem.",
      "objetivos": ["o3"], "duracao": 20,
      "instrucao": "Compare um recipiente de faces planas com um cilíndrico. Mantenha o nível da água e a posição do lápis tão próximos quanto possível. Liste o que a troca de recipiente mudou além da curvatura. Leitura opcional: o artigo de Macedo Junior e de Jesus (Biblioteca), seção 1.",
      "recurso": "Dois recipientes transparentes, água, lápis. Opcional: pc-macedo-refracao (Revista Brasileira de Ensino de Física, 2017).",
      "ferramenta": "Desenho ou foto das duas montagens.",
      "evidencia": "Comparação registrada, com o que mudou além da curvatura.",
      "campos": [{ "id": "comparacao", "rotulo": "O que mudou entre os recipientes e o que mais mudou além da curvatura" }]
    },
    {
      "id": "u01-ap-idiomas", "camada": "aprofundamento", "tipo": "registro", "icone": "文",
      "titulo": "Percepção, perception, 知觉 (zhījué)",
      "objetivo": "Relacionar o conceito nas três línguas.",
      "objetivos": ["o1"], "duracao": 10,
      "instrucao": "Escreva uma frase curta com percepção, uma com perception e copie 知觉 (zhījué). Se quiser, pratique na área Idiomas. O desempenho linguístico não conta para O1–O3 e o XP fica só em Idiomas.",
      "recurso": "Tabela de idiomas da etapa de Síntese e a área Idiomas.",
      "ferramenta": "Campo abaixo e a área Idiomas.",
      "evidencia": "Frases guardadas como originais.",
      "campos": [{ "id": "frases", "rotulo": "Minhas frases" }]
    },
    {
      "id": "u01-ap-abath", "camada": "aprofundamento", "tipo": "registro", "icone": "📘",
      "titulo": "Leitura avançada: crença e percepção",
      "objetivo": "Ligar percepção e crença (ponte para M01.U02).",
      "objetivos": ["o2"], "duracao": 30,
      "instrucao": "Leia o resumo e uma seção do verbete. Reconstrua um argumento em duas premissas e uma conclusão. Qual passo exige justificação adicional? Guarde a dúvida para M01.U02. Trecho indicado: a seção 1 (Preliminares, define os termos) e, na seção 2, a parte sobre a ilusão de Müller-Lyer, que continua aparecendo mesmo quando sabemos que é ilusão. Registre o trecho que leu.",
      "recurso": "pc-abath, Crença e Percepção (Compêndio em Linha; nível alto para o início).",
      "ferramenta": "Biblioteca.",
      "evidencia": "Argumento reconstruído, com a seção lida.",
      "campos": [{ "id": "ideia", "rotulo": "Seção lida, duas premissas, conclusão e o passo que exige justificação" }]
    },
    {
      "id": "u01-transferencia", "camada": "aprofundamento", "tipo": "registro", "icone": "↗",
      "titulo": "Transferência para outros contextos (treino)",
      "objetivo": "Usar as mesmas distinções em som, astronomia e docência.",
      "objetivos": ["o1", "o2", "o3"], "duracao": 20,
      "instrucao": "Treino de transferência. Como você já viu estas situações, elas não servem de prova inédita na avaliação.",
      "recurso": "As três situações abaixo.",
      "ferramenta": "Campos abaixo.",
      "evidencia": "Respostas guardadas como originais.",
      "pontos": [
        "Som: você escuta um estrondo e conclui que começou a chover. Descreva o estímulo, o que ouviu e duas origens possíveis. Como uma previsão do tempo anterior influenciaria sua leitura? Que registro ajudaria?",
        "Astronomia: durante a tarde, o Sol parece mudar de posição. Use a sombra de uma haste fixa em horários diferentes. Nunca olhe diretamente para o Sol. O que as marcas permitem concluir sobre o movimento aparente? Que informação adicional seria necessária para escolher entre modelos de movimento?",
        "Docência: um aluno diz que um objeto mais distante \"ficou menor\". Escreva uma pergunta que preserve a observação dele e uma atividade com régua que distinga tamanho físico e tamanho aparente."
      ],
      "campos": [
        { "id": "som", "rotulo": "Som" },
        { "id": "astronomia", "rotulo": "Astronomia", "opcional": true },
        { "id": "docencia", "rotulo": "Docência", "opcional": true }
      ]
    }
  ],
  "recuperacao": [
    {
      "id": "u01-rec-relato", "camada": "recuperacao", "tipo": "registro", "icone": "↺",
      "titulo": "Recuperação A: aparência confundida com causa",
      "objetivo": "Corrigir a confusão entre aparência e causa.",
      "objetivos": ["o1"], "duracao": 5,
      "aparecequando": "erros:u01-relato-causa",
      "instrucao": "Reescreva seu diagnóstico em duas frases. Comece com \"da posição…\" e depois \"uma hipótese é…\". Sublinhe (ou marque com *) o que outra pessoa poderia conferir diretamente. Depois explique o erro com suas palavras e peça um caso diferente.",
      "recurso": "Sua resposta original do diagnóstico.",
      "ferramenta": "Campo abaixo.",
      "evidencia": "Relato reescrito e explicação do erro, guardados como originais.",
      "campos": [{ "id": "duas-frases", "rotulo": "Minhas duas frases" }, { "id": "erro", "rotulo": "O erro, com minhas palavras", "opcional": true }]
    },
    {
      "id": "u01-rec-estimulo", "camada": "recuperacao", "tipo": "registro", "icone": "↺",
      "titulo": "Recuperação B: estímulo confundido com objeto",
      "objetivo": "Separar a fonte, o que se propaga, o que se sente e o que se conclui.",
      "objetivos": ["o1"], "duracao": 5,
      "instrucao": "Pense numa campainha. Desenhe a fonte, o que se propaga até o ouvido, o que você ouve e o que conclui. Repita com uma fonte de luz.",
      "recurso": "Papel.", "ferramenta": "Campo abaixo.", "evidencia": "As duas cadeias, guardadas como originais.",
      "campos": [{ "id": "cadeias", "rotulo": "Campainha e fonte de luz: fonte → o que se propaga → o que sinto → o que concluo" }]
    },
    {
      "id": "u01-rec-atencao", "camada": "recuperacao", "tipo": "registro", "icone": "↺",
      "titulo": "Recuperação C: atenção confundida com experiência",
      "objetivo": "Separar o efeito da tarefa do efeito do que você já sabia.",
      "objetivos": ["o2"], "duracao": 5,
      "instrucao": "Observe uma estante procurando cores e depois autores. O que a instrução mudou? Agora escolha uma sigla conhecida por você. O que um iniciante teria dificuldade de interpretar?",
      "recurso": "Uma estante ou prateleira.", "ferramenta": "Campo abaixo.", "evidencia": "Comparação guardada como original.",
      "campos": [{ "id": "estante", "rotulo": "O que a instrução mudou e o exemplo da sigla" }]
    },
    {
      "id": "u01-rec-variaveis", "camada": "recuperacao", "tipo": "registro", "icone": "↺",
      "titulo": "Recuperação D: teste com variáveis misturadas",
      "objetivo": "Mudar um fator por vez.",
      "objetivos": ["o3"], "duracao": 5,
      "instrucao": "Se mudou água, cadeira e luz ao mesmo tempo, desenhe dois pares de condições. Altere apenas um fator em cada par. Diga qual hipótese cada par testa.",
      "recurso": "Seu registro do laboratório.", "ferramenta": "Campo abaixo.", "evidencia": "Pares de condições guardados como originais.",
      "campos": [{ "id": "pares", "rotulo": "Par 1 e par 2, com o fator alterado e a hipótese testada" }]
    },
    {
      "id": "u01-rec-instrumento", "camada": "recuperacao", "tipo": "registro", "icone": "↺",
      "titulo": "Recuperação E: instrumento tratado como infalível",
      "objetivo": "Reconhecer o limite de um instrumento.",
      "objetivos": ["o3"], "duracao": 5,
      "instrucao": "Fotografe uma régua inclinada e de frente. Compare distâncias aparentes entre marcas. Diga como posicionaria a câmera para reduzir a distorção.",
      "recurso": "Régua e câmera do celular.", "ferramenta": "Campo abaixo.", "evidencia": "Comparação guardada como original.",
      "campos": [{ "id": "regua", "rotulo": "O que mudou entre as fotos e onde eu poria a câmera" }]
    },
    {
      "id": "u01-rec-conclusao", "camada": "recuperacao", "tipo": "registro", "icone": "↺",
      "titulo": "Recuperação F: conclusão ampla demais",
      "objetivo": "Limitar a conclusão ao que os dados permitem.",
      "objetivos": ["o3"], "duracao": 5,
      "instrucao": "Troque \"sempre acontece\" por uma descrição de quem observou, em que condições e quantas vezes. Proponha uma nova coleta.",
      "recurso": "Sua conclusão do laboratório.", "ferramenta": "Campo abaixo.", "evidencia": "Conclusão reescrita guardada como original.",
      "campos": [{ "id": "reescrita", "rotulo": "Conclusão reescrita e nova coleta" }]
    }
  ]
}
/* PERCURSO-FIM */
);
