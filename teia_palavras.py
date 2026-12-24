"""Quanto cada palavra é usada no português comum: tabela que a TEIA usa para não sugerir comando à toa (v121).

São só contagens de começos de palavra (até 5 letras) vistos 2 vezes ou mais em textos públicos; não há frases
nem nada do Flavio. Gerada por programa a partir de `teia/teia1210.py`: não editar à mão.

Fontes, todas CC BY 4.0: MASSIVE pt-PT (Amazon), UD Portuguese Porttinari (jornal) e UD Portuguese
DANTEStocks (tweets), partes de treino. Mudança feita aqui: só a contagem dos começos de palavra; menções a contas (@)
ficaram de fora. Descrição em `teia/auditoria121/`.
Licença: https://creativecommons.org/licenses/by/4.0/
Origem: https://github.com/alexa/massive, https://github.com/UniversalDependencies/UD_Portuguese-Porttinari
e https://github.com/UniversalDependencies/UD_Portuguese-DANTEStocks
"""

TOTAL = 224318  # palavras lidas

# (quantas vezes, começos de palavra separados por espaço)
GRUPOS = (
    (9082, 'de'),
    (8066, 'a'),
    (6782, 'o'),
    (6275, 'e'),
    (4567, 'que'),
    (3543, 'da'),
    (3358, 'para'),
    (3133, 'do'),
    (2758, 'em'),
    (2369, 'um'),
    (2133, 'as'),
    (2091, 'no'),
    (1871, 'na'),
    (1775, 'com'),
    (1680, 'por'),
    (1554, 'uma'),
    (1430, 'os'),
    (1330, 'http:'),
    (1272, 'nao'),
    (1199, 'mais'),
    (1146, 'esta'),
    (1092, 'se'),
    (920, 'como'),
    (918, 'ao'),
    (911, '-'),
    (909, 'hoje'),
    (904, 'minha'),
    (836, 'favor'),
    (779, 'me'),
    (717, 'email'),
    (699, 'music'),
    (697, 'meu'),
    (696, 'qual'),
    (691, 'sobre'),
    (641, 'dos'),
    (636, 'sao'),
    (625, 'lista'),
    (613, 'eu'),
    (585, 'dia'),
    (561, 'event'),
    (542, 'das'),
    (536, 'foi'),
    (532, 'compr proxi'),
    (523, 'ultim'),
    (516, '#petr'),
    (510, 'mas'),
    (497, 'petr4'),
    (493, 'algum'),
    (470, 'r$'),
    (462, 'tempo'),
    (459, 'tem'),
    (458, 'agora'),
    (456, 'lembr'),
    (455, 'horas'),
    (450, 'acoes'),
    (448, 'seman'),
    (429, 'entre'),
    (421, 'reuni'),
    (412, 'preci'),
    (401, 'ha'),
    (399, 'nos'),
    (393, 'diz'),
    (386, 'quand'),
    (380, 'tenho'),
    (374, 'sua'),
    (373, 'calen'),
    (368, 'ou'),
    (366, 'indic'),
    (359, 'vai'),
    (353, 'notic'),
    (352, 'defin'),
    (346, 'conta'),
    (345, 'alarm'),
    (344, 'manha'),
    (337, 'brasi ser'),
    (333, 'quant'),
    (321, 'segun toca'),
    (316, 'envia'),
    (312, 'olly'),
    (308, '#vale'),
    (307, 'ele'),
    (306, 'ja'),
    (300, 'nova'),
    (299, 'mostr'),
    (295, 'petro'),
    (294, 'ate'),
    (293, 'amanh muito'),
    (288, 'quero'),
    (286, 'fazer'),
    (284, 'empre'),
    (283, 'contr'),
    (280, 'anali'),
    (276, 'ainda'),
    (273, 'pode'),
    (270, 'encon'),
    (266, 'tambe todos'),
    (265, 'dois'),
    (263, 'anos luzes'),
    (260, 'onde quais'),
    (256, 'isso novo passa'),
    (255, 'quem'),
    (252, 'combo'),
    (250, 'adici'),
    (248, 'pesso'),
    (246, 'diari resul'),
    (241, 'podes'),
    (240, 'parti'),
    (239, 'melho tarde'),
    (238, 'inter'),
    (234, 'inves'),
    (233, 'publi'),
    (232, 'traba'),
    (231, 'nas'),
    (229, 'este'),
    (228, 'confi'),
    (225, 'acont rt'),
    (223, 'comec'),
    (222, 'pelo tres'),
    (218, 'finan preco'),
    (214, 'casa'),
    (211, 'desli poe'),
    (210, 'estao noite pela'),
    (209, 'respo'),
    (208, 'marco'),
    (207, 'cinco'),
    (204, 'vale5'),
    (202, 'seu volum'),
    (200, 'atual'),
    (198, 'estar'),
    (197, 'mesmo'),
    (196, 'depoi'),
    (194, 'ano receb'),
    (191, 'aumen'),
    (190, 'prime'),
    (189, 'maior so'),
    (188, 'conse disse infor'),
    (186, 'radio vale'),
    (185, 'apaga ela'),
    (184, 'porto'),
    (183, 'marca ter'),
    (181, 'mim'),
    (176, 'essa'),
    (175, 'cidad desta sem'),
    (174, 'paulo'),
    (173, 'meus'),
    (172, 'outro trans'),
    (170, 'ponto rompe venda'),
    (169, 'foram hora super'),
    (168, 'inici'),
    (167, 'diz-m entra'),
    (165, 'era lisbo'),
    (164, 'merca'),
    (162, 'todas'),
    (161, 'esse'),
    (160, 'dias'),
    (159, 'chega progr'),
    (158, 'afirm produ recen'),
    (156, 'ativo'),
    (155, 'ouvir'),
    (154, 'antes coisa dizer'),
    (153, 'aos procu'),
    (152, 'presi'),
    (151, 'rastr'),
    (150, 'ameri conti neste'),
    (148, 'estad gover polit ver'),
    (147, 'duas'),
    (146, 'resta'),
    (145, 'bilhe'),
    (144, 'estav vez'),
    (143, 'consu mundo'),
    (142, 'dez'),
    (141, 'local sera'),
    (140, 'alta quart'),
    (139, '% momen'),
    (138, 'valor'),
    (137, 'cafe histo'),
    (136, 'remov sexta'),
    (135, 'agend consi verif'),
    (134, 'aqui'),
    (133, 'bom dolar faz segui sete'),
    (132, '#info quatr'),
    (131, 'anive pouco'),
    (130, 'baixa'),
    (129, 'pais vinte'),
    (128, 'luz'),
    (127, 'alexa bem opera podca poder'),
    (126, 'grand horar parte'),
    (125, 'apos ontem porqu'),
    (124, 'joao'),
    (123, 'criar desde fim novos'),
    (121, 'forma mil numer tocar'),
    (120, 'la ligar mes'),
    (119, 'volta'),
    (118, 'acord algun corre'),
    (117, 'coloc ir recom'),
    (116, 'compa repro'),
    (115, 'filme fundo'),
    (114, 'estac posso'),
    (113, 'tudo'),
    (112, 'chama outra pra saber'),
    (110, 'apena jogo playl'),
    (109, 'reser'),
    (108, 'centr seus'),
    (107, 'econo feira'),
    (106, 'capit data domin menos tinha voce'),
    (105, 'servi supor'),
    (104, 'exist previ'),
    (103, 'estou gosta'),
    (102, 'dar tweet vem'),
    (101, 'c/ mensa negoc perto resis'),
    (100, 'seis'),
    (99, 'banco nome'),
    (98, 'cozin deve escol mudar'),
    (97, 'eletr oito q'),
    (96, 'divid episo nesta'),
    (95, 'abrir cada comer vou'),
    (94, 'final prefe vol'),
    (93, 'difer espec'),
    (92, 'deixa grafi liga mm21- quint'),
    (91, 'dispo fecha nem taxa vamos'),
    (90, 'festa guard impor pesqu princ queda recei relac socia'),
    (89, 'boa cance clien const segur'),
    (88, 'grupo possi ta'),
    (87, 'milho suas'),
    (86, 'duran estud meio'),
    (85, 'acao assim googl polic popul probl vende'),
    (84, 'bilho fora levar ola'),
    (83, 'cambi caso estra mae minut rio terca teve'),
    (82, 'esper faceb famil jogar'),
    (81, 'propr vezes'),
    (80, 'artig perde quase recla twitt zona'),
    (79, 'anunc busca jorna nada seria'),
    (78, 'algo aspir conce conhe cresc havia sempr'),
    (77, 'desco diret parec'),
    (76, 'class conve expli pergu quer'),
    (75, 'area fez franc repet'),
    (74, 'ajuda deste escre ficar nossa'),
    (73, 'alto bbas3 daqui n pedid portu signi'),
    (72, 'comid dific dimin eles elimi entao esque ganha nove'),
    (71, 'apres intra pizza prote quest rock'),
    (70, 'abert alem carro meses prepa proje reali seja'),
    (69, 'demon fica gente houve podem regia telef'),
    (68, 'lado lider medic proce qualq sala tenta trata'),
    (67, 'camin quao'),
    (66, 'abre aprov discu estre todo'),
    (65, 'alter amigo conte dinhe enqua objet petr3 regis tomad'),
    (64, 'audio bolsa lugar ocorr oibr4 taxi tempe'),
    (63, 'autor causa desse falta justi'),
    (62, 'descr eua gosto ibov liber minis pedir sabad trump'),
    (61, '(petr actua dever enten equip lucro mante mulhe notif palav peque tao'),
    (60, 'accoe colun dilma eleic recor'),
    (59, 'abril cerca feder forte funci papel propo'),
    (58, 'ajust c compo filho m repre vao vida'),
    (57, 'ai dentr distr estc3 exemp livro media merce passo silen titul'),
    (56, 'avali insta relat sendo senti siste'),
    (55, 'comun convi exibi folha forca lula manda tanto tecni'),
    (54, '20 aplic apoio atras janta maria mudan num perio plano selec temer viage'),
    (53, 'assun compl fecho sobe takea'),
    (52, 'bvmf3 desen inclu jbs monta nacio neces norte sido som toda torna usar usim5'),
    (51, 'acomp aquel assis carte diver fala fato porta prega'),
    (50, 'cor crian da-me direi disso falar isto muita nesse novas pensa retir t uber verda'),
    (49, '2014 algue almoc apare carre cotac deu eleit itub4 nenhu nosso nunca perce serie'),
    (48, '#ibov abaix baixo caixa candi chego chuva devo estat ganho guerr olho pelos porem situa'),
    (47, '12 acred espan exerc feito funda futur ibove impre mesma pagam quere recur tenha toque'),
    (46, '#bbas 2013 acima comig despe espac longo posta refor temos tipo troca'),
    (45, 'conco escri ficou ideia intel jose liqui ningu organ p sabe subir'),
    (44, 'chine decla deles detal fuso impos muda termi veja'),
    (43,
     '10 china crise divul e-mai ender hj locai meia papei permi plane posit premi quent serao setor stop '
     'trint'),
    (42, '5 ating dessa idade lanca ler limpa modo movim preju prova unido'),
    (41,
     '$petr 1 acess artis claro corpo doria elet3 energ geral goll4 lojas paise posic queri redes tende '
     'teria'),
    (40, 'admin anter atenc decis maio maqui pagar prese profe pt senad silva siri'),
    (39, 'cai criti ei esses futeb gesta mater morad opcoe pede quinz rapid santa suces time'),
    (38,
     '1º 30 alert arrob cara cento corri cria d dados facil ggbr4 grava insti janei light maxim numa opini '
     'pai prazo r trein varia'),
    (37,
     '"a ) 15 2016 anedo azul b braga casos cobra csna3 decid delac estam euro europ fosse fui gener julho '
     'mundi nasce patri priva profi real resol saiba saude sim suspe trime vc vendi'),
    (36,
     'acho anima branc caind canta canto catal corte credi denun direc ident inten natur nivel retom sair '
     'sinal tribu verme'),
    (35,
     '#elet agua avisa camar ccro3 cinem comen custa defen dispu envio gol menor mm morte pelas press '
     'quadr renda sai tecno vitor'),
    (34,
     '$ligt 2018 50 acion ander anton arran barat brade coimb demor enfre entro execu f frang graca human '
     'india junto milit morre notas obrig prati risco s.a sabes segue sofre sul terce total'),
    (33,
     '#oibr 31/12 advog aleat alema alime amazo avanc boves chave crist decad encer expre image indus '
     'ingle parqu pn rede ve video'),
    (32,
     '3 acusa batis bbdc4 brml3 carne chefe dele dezas dista educa essas estas ferna festi fever lei loja '
     'marce metro motiv p/ pauli recon robot rsrsr sinto taref torno x'),
    (31,
     '/ apesa atuai basta bi brilh cabec cargo cenar chanc debat entan estiv explo frequ gfsa3 janot jogos '
     'levan logo manei medid minim mrve3 nessa norma noven olha onda orien preoc recup reduz repor repub '
     'santo sei sob terra vence'),
    (30,
     '"o (vale abev3 acaba afaze agrad album ana apost clima crime custo desem ex-pr fazen feria hospi '
     'itau jbss3 joga linha livre motor multi perda respe rober show solar subiu us$ venez visit |'),
    (29,
     '#usim 4 altas amore base bateu campo canal celeb ciel3 cima coman concl defes desig devem dispa '
     'encom eram feita filha frio homen imagi incen joana juros limit medio mexic moeda nota novam outub '
     'piada pior quali rever rodri sara subin'),
    (28,
     '31/03 acres argen ataqu atend benef brfs3 carta comum corru desej elet6 garan indep jazz junta mal '
     'manch massa pedro preve regra relev s salva separ subst timp3 to unive viole'),
    (27,
     '13 14 2010 aceit apont ativa campa campe casam certa clube compe copa cultu diga- estim exter fabri '
     'feliz gerai gmail haver i igual irma king leila ligad miner novid oport perma pois pop prete rui '
     'tiver tomar topo utili via'),
    (26,
     '(indi acha aerop alll3 cadei cinqu coleg cpi crimi cumpr cyre3 danca deput desti doze elas embor '
     'ficha frent hype3 irmao junho meio- milha obras obser perso pront qual3 refer rua vista'),
    (25,
     '6 = agost antig arqui bola briga caiu canad chove compu condu confo dezem dizen eleva embal epoca '
     'escla evita ex-di fazia ingre ira jogad onze palco roupa tive vir'),
    (24,
     '"nao (mens 2015 40 acerc ameac asses assin assoc assum canco circu colab condi congr de-me disco '
     'dizem envie expec exper front menin model mplu3 ofere olive pando pasad pcar4 perdi preso prest '
     'promo quebr rent3 revis setem soluc tal tirar tom unico vale3 vivt4 …'),
    (23,
     '#csna #itub (cons ambie antec apren aprox banda bbse3 casac cerve dela deman docum dodge donal engra '
     'estab expos extra fazem fisca forne gatil globa iorqu jeito mudou natu3 ocupa parla po possa regul '
     'roman saida simpl socie sou sousa taman te tera unica verde virar'),
    (22,
     '#mrve 2 calcu calor canca carac carlo cient costa delat demai denti diant ecor3 exclu extre ferro '
     'for ilumi itali legis leite levou lhe libra longa manif marid mcdon merke obj oi ponta provo r$13, '
     'rebel shell smle3 sol start stf talve teste texto trem vi vivo'),
    (21,
     '#bove 11 17 acide acumu alvo amor deixo depen divis domic embr3 enbr3 faixa longe lusia marti min '
     'morto obra peca peso ponte poten prisa prome psdb queix quilo r$15, radl3 resid rodad rsid3 sergi '
     'terre testa treze tuita veicu vira volto –'),
    (20,
     '"e 100 16 apanh arbit atrav banho bndes cair certo che comba corin cpfe3 criad cruz3 cuida danie '
     'decor democ diga droga envol ferra fizer hambu homem imigr integ jorge julga metad miche micro munic '
     'namor natal nomes novem ok ordem ouvid parad pdgr3 pediu possu revel rompi sanb1 site teu traze '
     'tucan usimi vizin'),
    (19,
     '#elpl (elet 7 absol acabo agenc bar bater bbdc3 boas br cmig4 conju curto deixe derro desca desce '
     'destr devid dirig ensin escal escan esfor estru fale- gerac imped indiv jato joesl jovem lava leva '
     'linda mao marke membr monit muros obter padra parce pf placa prato proib pssa3 quise rap rebai refin '
     'ricar rp saind sobem surgi taxas tens terri valid vanta vario viu'),
    (18,
     '#goll (17) 2017 8 acabe ali alugu amare andar arte ataca ativi atriz autom bruno capac cober contu '
     'count ctip3 delas desaf doce eduar efeit escur estej estil falou fisic foste g gasto intei judic le '
     'letra londr lren3 lucra mar mau migue monte naque ofici oposi pacie paris pegar perfe perfi predi '
     'reais revol saiu surpr tema tives trafi uniao visto voto xadre york'),
    (17,
     '$elet 23 acuca adver alvos andre angel atuac barra bolso cabel camis capta categ cedo celul cesp6 '
     'colet comis conde cp descu despo deter devol drama duvid embra emiss errad expan faca faro fator '
     'ferid ficam figur formu geren gesto haja hey ligt3 medo merec moder negat neve o.o orcam ouvi parei '
     'pende pessi pgr queij quis rocin saira salta sbsp3 secre senho serra supre tble3 torre tua tv ugpa3 '
     'usuar virou'),
    (16,
     '#bbdc #krot (rent 2% 25 advfn afast afeta agent alckm alias ambev areas aveni bacia bairr bomba bons '
     'bova1 corei david digit dizia embar falam fique fiz foto furac gabri geogr hgtx3 hotel infla joven '
     'leia memor mmxm3 mrfg3 orgao pacot parar pena plata ronal russi socio spoti telev the tradi ultra '
     'uns usand viaja vinho vitim votar wesle ze'),
    (15,
     '#abev #embr $bbdc $rent 10% 200 21 26,30 3% 60 abrac abriu adota aedu3 altur ampli anten anual apple '
     'apree armad arroz assas assem at atlet bande boliv bonit brita confr cores criac curso delet ensai '
     'entid fatur faz-m femin fogo fraca garot ginas gueva habit igrej in incom instr julia krot3 leito '
     'limpe menti mesa oibr3 ovos padro palme parab passe petis posto quimi refei rejei renta resum rfm '
     'rupia secul serem serve simul sitio sozin sr suger sula1 tanta telep times vendo vlid3 voz'),
    (14,
     '-e 28 [news accao aguar alber alcan all alsc3 aluno ambos apoia app argum ator atrib banan breve '
     'brinc brkm5 cadas cade caem calha candl cao capaz cena chile cienc civil clara colom criou cruz '
     'csmg3 dedic deses equiv evide expor frase gap goldm gols gravi igta3 incri ingla japao l levad lima '
     'matem mende migra ofert opcao origi pacif paran penal podia pomo4 prota pudes quare queim sorte '
     'supos suzb5 temas termo tim topic trafe trech uniba uso vaga vice- vila vonta'),
    (13,
     '"the #br #ichi #mrfg (18) 15% 18 24 30% 300 aband abord abra acade acele afric alegr almas and ato '
     'austr avise batat caro cia codig confl confu corta costu cunha curio dado dai dando derru desap '
     'edito efici elpl4 empat empur enorm erro escut estev euros ex-ju ex-mi exata excel famos fico flore '
     'foco frank gas hein ia ignor impac influ iphon irrit jacks joaqu justa km llxl3 luiz ma manut maos '
     'mario micha mille minei multa museu nasci odpv3 paga pagin pao pe pfrm3 plana plant plena pobre pq '
     'profu propa regio resto retor rosa rossi ruim sapat sejam sessa si suste telem tocad trade usa v '
     'velho versa vive viver wege3 wemo'),
    (12,
     '#cmig (bbas 12,50 19 20% achar achas aecio aliad amiga arris artr3 atrai aula aviso balan barre '
     'barul bbrk3 belo boca brin3 brpr3 calca caril casca cator cerim chamo chao checa ciclo comem confe '
     'cpfl daque dasa deleg depar diplo doenc el eleme essen evolu falan fatos fila fonte gerar grave '
     'heheh honra hut inser item itub3 jurid laran latin lidos ligue lixo lumin meo mi miami mobil mult3 '
     'obama odebr olhos perei pre-s prend prior prove quato racio ratin razao reage redon regim restr '
     'retra ribei rita roger roubo ruas rumo sabia sabor seque sic sinai sofri sp sufic talen terem toman '
     'unida urban usada usado valia vento vesti virtu voces ||apr'),
    (11,
     '#alll (9) (psdb (r$ + 2008 2012 35 500 9 > admit afina afund agita anhan apose apura arrec artes '
     'atent aulas aveir basea basic batal bate bilha bloqu cansa casad catar claud colon combi deriv deus '
     'dezan emiti espor etica faco fala- fanta fenom flry3 fotos gerda globo golpe grnd3 habil horri ida '
     'ideal ilust imove inaug indig insis irreg itsa4 lame4 mackt madri marfr marqu max mglu3 mistu moro '
     'morum moura muro novec oeste oiten olimp on ora padre palac paz pedra perig perna pesad porte povo '
     'praia prego radar ranki reaju recic refle refug repar repas repiq ressa rota rouba rs semel sensa '
     'seten teatr telec tira tras tri trist turis usp va visao volat votos xutos youtu zero'),
    (10,
     '#ggbr #jbss #llxl #ogxp #rsid (alll (cyre 2000 26 29 31 36 4% 5% =) acert adult ago ago/e andam '
     'aquil aquis armaz bandi barce basqu bb bebe bife bilio bisa3 bolo caira calma cem certe comet comit '
     'cotad cuba cyrel dar-m dasa3 dava demas desat desga desvi dialo diogo disto dor dormi ecoro edica '
     'enxer equil esqui estup exame fhc fim-d fizem fraco frust fruto funca fusao goau4 guima guita heroi '
     'ilega inque inspi juiz kong le-me legal leiri leve liter livra lopes louis lpsb3 luxo madre mecan '
     'menci metod moda molho morei mrv nela nevar neyma nisso nuno ocide of olhar onibu oscil paloc pasta '
     'patro pista pouca praca prima privi provi qdo r$16, r$17, realm realt remed reper rocha russo s/a '
     'sabem salar sandr senta sente sesse somos sopa souza starb statu suges tarif tatic tesou tgma3 tiago '
     'tio tite top torce torne traz tu twain vagas viera viseu voos webca'),
    (9,
     '#pdgr #sbsp $aedu $cyre $dasa $sbsp ( (14) (aedu (bbdc (dasa (sanb 0 1% 14/03 15,10 22 25% 45 abre1 '
     'acost adequ agres aguen alves amist ar artif aspec autm3 braco brap4 brf brsr6 btow3 ca cabo cande '
     'capa certi cgas5 colec conge conqu conso conto coord corac cple6 crite cruza csan3 csn cuban decep '
     'defic delic demis depre desab detid dinam edifi elabo emmy encar eqtl3 espet ester estor fase fibr3 '
     'flumi forno gasta gigan golei graus grito herin hits hrtp3 ibope iene imedi indo inver irao itens '
     'john jslg3 julio junio kkkk lados licen licit ltb luis luta malls mando manti manue mapa marci marge '
     'marin mariz messi midia miste moral n/d|| narra ne nele nomea nucle orige parci part paula pauta '
     'pegou penso pingo piore plate posse poupa prost ptbl3 puxad raio raque rdni3 regre relog renov reque '
     'respi reune rir rosto rsrs russa samsu shopp sider slce3 sober sonha soube subsi suica sujei tenis '
     'tots3 umas varej vejo verao visua volun voo yahoo'),
    (8,
     "#pcar $bbas $embr $vale & (cpfe (embr (mrve (sbsp (tx 15' 18,30 19/03 1985 1990 2.000 2003 2005 2006 "
     '2007 2011 2019 22,25 34 40% 8,5 90 achan adoca amaro amiza anula apart aquec asia atrac atrap auxil '
     'aviao barba bebid belem berli bibli bitco bolac bolet bombe btc buroc caes calif cama castr cente '
     'chape cheia clini colhe combu convo coope cuja curit decre depos despr desva dezoi douto dtex3 duro '
     'embai encam engen eslov espar eurfu fado falei falso favel fiche firma forum fotog fresc gabin galer '
     'gasol georg gilma gradu grama grita hahah horiz http… icon indx infan infra inova inscr inseg invis '
     'isola jardi jessi jo jonat kim lagos later lidar limpo lindo logic long los marav march meia- melod '
     'metal mils3 morga morro morta movel mp netfl nocao nuzma ocean optar orgul otimo ovo pagan par paral '
     'pausa peixe perfo persp pisci porce post poste preta preto pro psico r$0,3 r$10, rapt4 recua reduc '
     'refri regin reino relig remet rendi revog rivai rodov rotin s&p satis sede segme senso sexo shows '
     'silvi simbo smart smto3 solo somen sonae sor subme surge sushi tb tcsa3 teori terao tipos tivem '
     'tomou traje tranc trilh troux vd veio veloc vergo vinha viola virad vital votac votad'),
    (7,
     '#brfs #rent $cpfe $estc (16) (24) (brml (de (estc (valo -o 1,5 13,13 157 18/03 1t14 27 30/4/ 31,25 '
     '50% 8,04 80 abrun achou adoro adqui aerea ah albun alega alici anota ante arauj arzz3 astro atala '
     'atira auton bacal bbtg1 beber beef3 belez bicic bloco bm&fb boato brook bueno burac cabe calad calmo '
     'casas cegue ceu chegu choco cielo cobri color comed conec cor-d corag cotid cript crono curti danos '
     'datas demit depor desfa dimen dirr3 discr dispe ditad dito dobro dona elect elege engan espal espir '
     'estan etapa exces exten fabio facto facul fales falha fara feed fgts fican fifa filos filtr forta '
     'fraud funco galp gomes gratu guar3 guilh hadda henri hip hop https imch3 imobi imper indfu infer '
     'inoce intim iria jaime japon jesus kkk klabi klbn4 lance laura lavar leste leva- levam ligac lingu '
     'loss macro mail mascu matar mbl mdia3 monic movei nazar negro neves new nobre nogue objec obstr '
     'olhad onlin opa orden ouco paisa pasto pedin percu peru petr play pm pmdb pontu prefi presa primo '
     'pronu puxar r$0,5 r$14, r$33, radic raiz razoe recol remot repic reput retro rios rival robo roma '
     'rombo rotei saint scar3 serio setub sever sigla sintr sirio smll sobra socop softw solic solid sonho '
     'sony ssbr3 st steph stj suave susan taee1 taxac tendo terro tiros tirot tomas tomat trato trava '
     'tripl troco turno u usim3 vaca vagr3 valen valer velos verba verso vespe vigia vincu virus vivem '
     'vodaf yoga'),
    (6,
     '"as "foi "muit "os "refa #cruz #csn #deal #hype #inve #klbn #mmxm #timp $alll $cruz $dtex $goll '
     '$mrve (15) (cruz (dtex (e (ecor (itub (ligt -que 13,90 16,40 1970 1980 2009 2020 22,11 30/04 32 '
     '43,95 46,56 => abate achei adapt adele adian ajudo alcoo algar alpa4 aluga amada amer andan anorm '
     'ansel anti- arma ascen atore audie ausen bagun bahia baile bando barro batid batti bela berna blues '
     'blusa bonus botas bpha3 btg caber cabra cagad call caoti carva casar caste caval ccr cenas cesar cha '
     'chefi chequ choqu civis coadj coali coinc coloq corda cosan crech creme cura cvm deben delib deram '
     'desdo desis dez/2 dezen dica dicas diria disti doses durac durat duzen edita elisa emoci engol equac '
     'erros esgot espel estes evang even ex excec exige exigi faria fatia ferve fesa4 fev ficav fidel '
     'filia filip fixa flavi flori fluxo fnam1 folga food frita fruta gelad gerou geti4 gil gomez gross '
     'gusta hamas homic ideol ima-c impla imple impul incon insat jcp jeron jogue jr justo juven kepl3 '
     'lacos lame3 larga lat lavag lavan leia- leona liga- link logis loure lucas magg3 malho maluc manga '
     'manob maris mente mergu milio minor modif monum morar mosco nivei nubla oitav olga onu ordin otimi '
     'pacae pagou paixa palma panel pared paren patio pedac peppe perca pesos petre picar piza plast pode- '
     'podre porco prado pre pre-c proba propi prot proto puder r$12, racha reagi reaqu recem recus redor '
     'reele reina relax renat renne resga resti reves richa roda ruins rumor rural sa saia sanco sigil '
     'sled4 sobri solit solta sonor sorri sport sub subor suici swing tabel tapet tava terco teres thiag '
     'ti tipic titan trama tranq tremo trens tupy3 turma usara varga vasco vazam venha vidas vies vindo '
     'viva washi whats world'),
    (5,
     '"dire "eu "para "sem #anal #bvmf #ciel #cyre #ecor #gfsa #goau #lame #natu #oil #onda #suzb $ecor '
     '$even (6) (7) (bisa (bove (brfs (even (hgtx (lren (mrfg (nyse (o (reut (usim 10h 11h00 12% 13,00 '
     '13,70 13,75 14,00 15,70 17:19 18% 18,01 18,61 18,65 19,19 2001 2002 2022 20h 2301, 45% 48 48,15 4º '
     '53 6% 7% 70 72 80% =/ abalo abast abcb4 abrah acend aderi adesa adivi adole agron agulh alex alinh '
     'altos alup1 amar3 amost animo anne anote anuai apagu apoca armas arrep asiat assad asseg atitu atrat '
     'atua augus banca barri benfi bento biebe biogr bisco black bono bosto brinq bruta bruto bunda cacho '
     'cafet camer carec carga carin carto cassi catol caute celso cemig censu chef cheio chica chips choca '
     'chora churr chuvo cirio coelh comi concr concu consa consc copia coro criat criei cruze cuca cujo '
     'culpa curta dao dataf decol defei degus denom derre deser deten devia dj doent dono dores doriv dt '
     'durar efeti einst elenc elite ella ellio emerg encan endiv enfer enfim epide equad escon esfri etano '
     'exato exito exped eztc3 facca falav fas figue finte firme fitch flame flech folhe fox fria fugir '
     'funar funk furto garag gedde gerad gov graos grau green guate guia hacke hamil herna hibri hipot ido '
     'ifnc ifr ilha imens imob impea incer incre indis inedi inefi infel injus intro invad invas inven '
     'israe j&f jack janel jobim jogou kkkkk lamen lanch leal legen leis leitu lenie lenin leo lhes libid '
     'lido ligou like litro lote macas macha madur magis maia major malas marga marle marta masca mega '
     'menu mete milag minas mira ml) monop mpf nacar natac naveg nega nervo neto nicho nicol norde nyse '
     'obvia ofens ogx oleo olhan on-li ondas opost otima ouro pablo padar pales parai passi pau pb pegue '
     'pense perco perte pezao pican pilot pinta pipoc pivot poes porca porra pos postu prata praze preda '
     'presu pross psiqu punk qgep3 queen queir rabel racia rafae ramos rascu raul reaca reaco recep recru '
     'refre rei remun renan renun repen repit requi resci rico rodas rowen sachs sacol saido sal sampa '
     'sangr sauda senao setim setup short sindi somar sombr sra stree subtr subwa sujo sul-a sunse surfi '
     'swift tale" tampo tando tatua tavar tecn3 tenso tento teri3 teto texas tia tido timid togad toler '
     'toron tortu tradu trave trian trio tsu turqu unite urgen usam usou vais van vazio velha veter vette '
     'villa viram viveu volks votou walma willi zeran'),
    (4,
     '"big "como "ele "eles "esta "inte "um "west #brkm #brml #ccro #cesp #dasa #hgtx #ibol #ligt #visa '
     '$brml $csan $ctip $hgtx $lren $mrfg $rsid $timp (#bvm (ate (bvmf (csan (ctip (natu (oibr (pmdb (que '
     '(supr (tble (timp * -a -aind -como -um 02/04 05/03 07/03 10,03 10,43 10,69 100% 10h00 11/ab 11h '
     '12,90 12/03 13,15 14,45 14/04 15,90 15,97 150 16,43 16,54 16,70 16,97 16,98 17,48 17,79 17/03 17:18 '
     '18,00 18h 1992 1995 19h 20,40 20,46 2030 21% 21,24 22,01 22/04 27,00 27,38 27,53 27,87 27,90 27/02 '
     '28/03 28/04 29,30 3,63 3,81 30,00 350 36% 400 41 44,54 49638 51 54 600 70% 9,18 9,32 90% 900 99% '
     'abbas aborr abrin achav acore acust ada adr afd afons age agir alego alfre algor alian almei almon '
     'alval ambas amd ameli ampla amplo anbim angar anoto anp ansie ansio antho antic apeli apert apete '
     'aprim arabe arman arras artic assal atrop atuan atuar audib autoa autoe bad barac batem baten bbpo1 '
     'belis bem-v berti bicho biolo bloom blue blume bolt bondu boys brad brand brax1 brexi brunc bruxa '
     'burge cacad cafes campi cap cappu capri car caras carda cario carla carna carol carpe carri carti '
     'casai casal cavan cbf cebol ceder cenou centa centi ceo cessa cetip chacr cheir cla claus cocai '
     'coce5 cogum colap colbe commo conex copo corit coroa corpu corro cosme cotas cozer cppu crenc crer '
     'crick crie cromo cruis cueva curri dario debit delta deoli desfe desma desmo despa devas deve- di '
     'diese digam digo disne doaco doido dom domes donci dotad dr dupla dupli eats edson efica elogi elpl '
     'emanc embat empir encor enev3 enfra ensol enter epa eroti escap escor escul espum esten estic estoq '
     'etf evere expul extin facei falad falca falo farao farma fatim fazes fe ferim ferre fibon fibri '
     'fiduc fisio flagr flutu fo foda fogao foleg folk fonse forem fraqu frigo frito fu fumac furta gado '
     'galin galo garde gastr gato geran gille gordu grana grati gring guine habea haiti hallo hbo higie '
     'hip-h hipoc holdi holly hondu hones hoque hospe hotei house icone idiv ilhas impli impro inaci inacr '
     'incap incid incli incor infil infom inva ioga irmas ironi isee itine ivbx jamai jean johns juan keys '
     'krk labor lady lanco lange legad legum leilo lesao levav lidas lies" ligei linco lixei lo long& '
     'louco lucia luisa lulis lutar maca machi madon mafal magal magic mais" mala malha malin mande manip '
     'margi mata matou meado medal megac mendo metas meteo mexe mexer mianm mildr minuc miser misso misto '
     'miudo ml modal money mosca movid msm mudad mude mural nacao nazis negam negar negra nesto neuro '
     'niger nike notur nova- nutri nº obede objs obsta obtid obvio ocasi oculo ocupo odive ogxp3 orelh '
     'oscar ouviu pagos panam panic paola papa papai param parou parto pasco paste patam patin patra pecas '
     'pecua pedem pedi peeme pegad pegan pele peran peter pib picad pico piket pila pimen pine4 pinhe '
     'pinot pinto pisto pitt plebi pleit poema polon poltr ponha preca preen pregu prolo prope prumo pude '
     'pure put putin puts quinh r$0,1 r$0,8 r$1,6 r$11, rainh raios rapaz raro razoa rebec recal reces '
     'reche recib reenc ref reini reito rende revit ricos rigor rio-2 rique rosar rsss ruth saben safet '
     'salao salas samue sandu sanga sangu sanit sarne seco seer3 segre semin seren seres serpe sexua shoot '
     'sigo simao sinon siria siriu solda solto soma star state stbp1 subid subje suced suzan taca tacos '
     'taila tais taxis tecla tel tela tese textu tille timbe tiro toma tomei tony trail treme trofe tropa '
     'trpl4 ts turbi unani unas unila units usina uteis vacin valeu vamu vanda varie vcs ve-lo veem vegan '
     'veget venti verea vida" vidro vieir vietn vigor visib vladi vocal w weber y yield you youss zague '
     'zeca'),
    (3,
     '"agor "aqui "conv "corr "de "deu "ela "espe "fora "game "ha "ja "mas "meu "nos "noss "novo "now" '
     '"pode "quem "quer "reco "se "toda "todo #brap #brpr #euap #fibr #indj #medi #prop #prov #pt #sanb '
     "#uol #whok $13 $bisa $brfs $ciel $csna $fibr $jbss $tble ' 'desc 'inve 'top (+ (-0,7 (10) (13) (1º) "
     '(4) (8) (amig (asso (ccro (ciel (com (cont (em (form (go) (hoje (inst (jbss (pcar (por (pt) (rsid '
     '(ult (unid (vivt +2,64 -0.73 -1.36 -3,04 -> -fora -mas 0,08 0.44 03/20 04/04 04/ab 1,7% 1.000 1.500 '
     '10,32 10/03 101,1 11,64 119 12,80 120 1202, 13,03 13,28 13,45 13,50 13,67 13,79 13,93 13/03 14,04 '
     '14,06 14/ma 14h 15,35 15,46 15,50 15,83 15,89 15,96 15/5/ 15h 16,68 16,71 16,72 16,94 16h 17,14 '
     '17,61 17/04 170 18,05 18,23 18,35 18,40 18,99 1859 19,13 1950 1960 1967 1987 1999 1ª 2,4% 2,5% 2,7 '
     '20-f 20-f) 20/03 21,19 22,85 222 2242, 22h00 24/4/ 25,78 25/04 25/4/ 26,22 26,26 26,56 27,45 27,62 '
     '27-03 27/3/ 28,00 28/02 28/4/ 28/ma 29,31 29,90 29/4/ 2a 2x 3,00 3,29 3,30 3,5 30,11 32% 32,11 32,97 '
     "33 34,16 34,83 34,95 37,01 37,27 38% 38,17 39 4,42 4,7% 4.000 42 45,01 49 5' 5,5 52 540 58,72 59 627 "
     '63% 65 68 6899, 7,03 7,09 7,77 70,2 8,41 9,89 [ [a ] abala abort abran abria abrig absor abuso acalm '
     'accio acede acent ache aco aditi adorm adoto aeron afeto agata aguia ajude al ala alban albuf ale '
     'alent alfab algod alivi alpen altif altis alver alvim amado amali amar amara amarg amarr amem amend '
     'amori anapo ancor andou anel anfit angul anist anos" aplau aport aprof aqui. ar-co arco arizo aroma '
     'arreg arroj arthu artur arvor asfal atrae atuad atuou audic aureo auste avo bach baian baixi baker '
     'balad balea banhe bao barao barbo barbu barco bares barue basti batiz be beatr beira beja bema3 bens '
     'berbe bermu bioco birya bob boi bonif borda borra botao botoe bovin bowie brcr1 brech breta broke '
     'brown buffe burri busco caca cacet caeta calco caldo caled calhe camoe canti captu carat carbo cardo '
     'cargu casa" catas catia cauda cbs cbss cedeu celin censo cerco cereb cesp cesta ceus chame charl '
     'chico chili chita chope chris chute cibel circo citad citar citou clari clark clica clint cnt cofre '
     'coi coita colar come conci condo congo coxas cozid cris crive cru cruel culin cupul curad da-lh dada '
     'dadiv damas damia dance decer decim dei delga delir depri desag desal deseq desfr deslo deslu desov '
     'detec detes devor dezes diagn diego difte difus digna dion divin divor div|| doada dobra doca docas '
     'docen doces dolfu donch donos doura dow duplo dura durad dutra ecra edico egito eita eixo ele" elefa '
     'eliza elvis emble emili emine emoco empen empol encai enche enfor engat engre enigm enred enriq '
     'enrol entus enume envel errar errei es escas escoc escra esmae espes espos estag estop estri esvaz '
     'etc ether etiqu eugen eurom even3 evora ex-co ex-so exage exced excet exibe expir expoe faca- facam '
     'facco fad falec falsa falto fast fatai faust faze- fech. feche felic fibo fidal filas fins fio fitzg '
     'focad focan fogue fome ford formo fragi fragm frald freir fribo fuga furad futsa fuzis gafis gaga '
     'gaivo galva gandh gardo garra gaste gauch gay gaza gera geres ggbr3 giro giuli glauc glori godin '
     'gondo gonzo gravo grelh gremi gryne guaru guisa guzma handm harmo harry harve havid hbor3 hecta '
     'helen heran hit homos horro hosti humid humil humor ibge idiom idolo ilici impec impoe imuni incha '
     'indet induz infec infin infle infog insin intit inusi inute invej invia ipes irlan isenc islam itr '
     'itub itune ivani j jaja jazid jogam jolie jones jong- jucil julie juri juris k kakay karda kroto '
     'kuait lampa lar lasan lavad leand legit lenda ler-m letal levas levei lewis lida ligo lindi lione '
     'liste littl liver llx lotac lotar lp luthe luvas lux machu macon madru magni mahat mama manau marcu '
     'markl maroo marse massi mateu mathe matin mato mauri mazel mcken meios melo merda meren merit meryl '
     'messe mestr meta meter milic minic miran misse mmx moaci mochi monet monst mora morai moram morav '
     'moren mosqu moveu mt mudam musa muscu mutuo mw my nacoe nba negli negou nelso neoli neutr newel '
     'newto nome" nova" novel odeio odio ofend old olhe olhei olhem ombro omele omiss omiti optou oq oraca '
     'oral orque ousad outlo outor ouve ouvia ouvin ovaci p.acu pactu pagad palad pale palha pande parag '
     'pater pato patru pcar pedag pedes pendu penis per perfu perol perpe perse pertu pes pesa pesca pesq '
     'pet petrd petrp phili piano pica pig pinte pintu placi playe pneus poco poker polar polem polo polui '
     'porno portf pos-v pouqu pqp pragm prate praxe prece proli promi prosp psg ptral pts puc puc-r pular '
     'punid punit pura puxam qto qu quesi r$1,3 r$18, r$19, r$20, r$24, r$35, r$44, racis raize rajoy '
     'rappe reapr reava recad recap recre recuo reenv reite relem remem renas repes ressu reus rex rh ri '
     'rica ricci rindo risca ritmo rocho rohin rolo rotas rotul roxa roxo ruben ruido ryan s&p50 s/ saem '
     'salda salto sanda sapo saud schul sean sebas sebra sec seduz selic senha sensu sermo sesc sesta seta '
     'sex shaza show3 silve simil simpa sinis sirva sky snapc soa sofis soja solte sorve sovie spd sprea '
     'stand steve subia subsc sudbr sudes sueci suiss suite suja table tadin takat tanza tapac taylo tcu '
     'tecid telao temat temem temor templ tente testo teus thoma thron ticke tikka tire tirou tisso toa '
     'toca- tocan tonal tonya topou torci tou tov tract traga trage trara trenc trico triun tropi tubo '
     'tunel turbu turne ue ufsc unir urna urnas us$8, util valdi valec valio valua vamo varan varen vazar '
     'veiga venci ventu verte verti viabi viajo viam viana vibra vice victo vigil ville vim vinic viral '
     'viran virge visiv vivia vivid vivos volte vovo vox vulne walt warne wille xi xp yan zoolo €'),
    (2,
     '" "ah "ai "amar "ante "apro "aque "atin "bala "cida "comp "conf "conh "desc "dial "disc "dumb "em '
     '"entr "essa "fica "gost "gree "hand "hoje "home "i "ir "isso "k" "like "mais "moll "move "na "negr '
     '"no "onde "pare "perd "plan "por "port "prat "prec "prof "quee "revo "semp "sint "stra "temp "this '
     '"tres "tril "tudo "vida "voce #aedu #banc #bbse #bisa #brac #cbd #cpi #csan #dayt #dilm #enbr #face '
     '#fb #fica #fune #gpa #head #intr #lava #lren #mglu #ogx #penn #qual #riva #tode #tots #ugpa #winj '
     "$$$ $28,0 $abev $ccro $enbr $gfsa $itub $natu $qual 'apag 'apos 'ativ 'blue 'cont 'de 'o 'paz' 'sem "
     "'sepa 'sust 'vale 'vene (#das (+0,6 (+0,8 (-1,3 (20) (2008 (22) (22h0 (26) (28%) (3 (5) (a (agen "
     '(alem (alug (aman (as (casa (chin (comi (como (comp (csna (des) (enbr (eua) (fibr (gfsa (ggbr (goau '
     '(gran (juro (klbn (llxl (movi (n) (nao (ou (part (pr) (prec (regi (resp (sd-r (se (secr (sp) (tome '
     '(univ (veja (zona *** +0,58 +1,53 +11,5 +12% +2,09 +2,66 +2,84 +2,98 +3,11 +3,50 +3,64 +4,2% +4,33 '
     '+4,59 +4,84 +5,07 +5,29 +6,45 +6,5% +6,71 +6,82 +6,9% +6,96 +7,16 +7,2% +8,46 -0,12 -0.11 -0.13 '
     '-0.28 -0.78 -1,60 -1,76 -1.29 -2,12 -2,25 -2,61 -23% -3,14 -3,28 -3.25 -3.90 -algu -alia -assi -de '
     '-eles -em -fato -para -sem -uma // 0,07 0,28% 0,3% 0,40 0,454 0,48% 0,60 0,89 0,899 0,91% 0,92% 0,98 '
     '0.23 0.56% 0.84 0.85 01 03/01 07/05 1) 1,1 1,18% 1,2 1,2% 1,23% 1,45 1,46 1,75 1,9 1,93% 1,95% 1,99% '
     '1.200 1/2 10,59 10,62 10/04 100" 104,2 105,6 10:00 10ª 11% 11,55 11,9% 110 114 11598 12,39 12,53 '
     '12,57 12,66 12,82 12,88 12,91 12,93 12,94 12,97 12/20 1260, 12:11 12:20 12ª 13,05 13,11 13,26 13,29 '
     '13,41 13,43 13,49 13,57 13,60 13,87 13:29 14,09 14,16 14,20 14,30 14,40 14,60 14,61 14,68 14,80 '
     '14,88 14,9 14,95 14,97 140 145 14:30 15,36 15,40 15,45 15,51 15,56 15,84 15,87 15,93 15/9) 15:26 '
     '16,02 16,07 16,18 16,21 16,23 16,26 16,32 16,47 16,57 16,82 16/4/ 17,02 17,04 17,05 17,09 17,19 '
     '17,20 17,30 17,31 17,42 17,70 17,74 17,76 17,85 17/4/ 17:03 17:20 18,0% 18,10 18,15 18,16 18,27 '
     '18,33 18,38 18,75 18,79 18,80 18,xx 18/02 180 180d) 19% 19,01 19,03 19,05 19,14 19,25 19,50 19,51 '
     '19,87 19/02 19/05 190 1940 1948 1957 1974 1978 1979 1982 1988 1993 1998 2,10% 2,2 2,40% 2,80 2,943 '
     '20,00 20,10 20,63 201 2050 21,35 21/03 21/3 213 215 22,16 22,31 225 227 23,25 23,40 24/04 24ª 25,22 '
     '25,47 25,62 25,76 25,91 250 26% 26,01 26,20 26,28 26,37 26,39 26,45 26,74 26,91 26,92 26,93 26,99 '
     '26/3/ 268 27% 27,21 27,25 27,28 27,34 27,35 27,54 27,59 27,60 27,66 27,77 27,85 27,91 27,94 27/03 '
     '28,10 28,18 28,20 28,38 28,52 28,67 28,68 28,71 28,72 28/8/ 29,00 29,24 29,50 29,57 29,67 29.52 297 '
     '2ª 2º 3,187 3,33 3,4 3,473 3,5% 3,56% 3,57 3,67 3,8 3,8% 3.000 30,06 30,68 30,83 31,49 31,72 31,77 '
     '31.05 31.37 32,21 32,59 32,73 33% 33,37 34% 34,54 35,80 36) 36,50 37% 38 38,03 3bi 3h 3º 4,04% 4,17 '
     '4,35% 4,40% 4,63% 4,91 40,23 40,57 4025, 41% 41,03 43 44,36 44,91 46 46% 46,36 46,39 46,44 46,75 47 '
     '47.27 4h30 4q13 4° 5,10 5,43% 5,64% 5,9 50,33 51% 51,06 51.39 52344 53.32 54% 55 55% 56,44 5º 6,28% '
     '6,61% 6,7% 6,81 60% 61 61,8% 64 64% 673,1 69 7,13 7,20 7,26 7,83 7.12 700 72% 73 76 77% 8% 8,13% '
     '8,61 8.298 81% 84 85 9,03 9,30 9,33 9,37 91 92 95 950 97,80 98,83 98,92 9h [18h3 [corr [de [ex-p '
     '[guim [no [o [os \\\\ abati abc abdel abdic abdom abenc abreu absur acaso acerv acom acons activ adept '
     'adere adeus adia adiad adiar adica adora adria advis aedes afeti afetu afora after ageis agili agiu '
     'agrav agreg agric agrip aguas agudo ai" aids airba airbu aires ajzen albuq alcat aldei aleix alfa '
     'alice aliqu aliss alma almej aloul alpa3 altam altco altin aluci alugo alumi alvar ama amant amar" '
     'amber ambit ambro ambul amigu amo amo-t amput an anast anda andas andra anenc anexo angry anhem '
     'aniba anjo anjos anoes anvis apaix apara apari apega apela apelo apime apito aprec aprop apuro aqui) '
     'aragu araut areia arena arepa aritm armar arref arrog asilo asinh asnei aspet assed assom assop '
     'assus ata atena atenh atenu atos atrel atrit atuam atum atura audi audit auge aurea auscu autoc '
     'autod autof autoi avers aves aviac avian azeve b.do bacan bacon badmi bagag baila bainh baita bambu '
     'bangl barbe bases bate- bated bc beatl bebad beija belga berro besta bette bhgr3 bicb4 bicha bico '
     'biels bigma bilat bill billi biodi bird birma bisse bitri bizar bjork blind block blog blz bmw bocad '
     'bocas boein bogot boico bolch bolha bolic bone bonsm boqui borge borgh bota botle braca brap3 brasa '
     'brase brief broad bruce bruzu bryan btgpa bufan build bull bulld bulli busqu butan by ca) cagan '
     'caido caio cairi cai… calci camas camba cambo cambu camil camio canai canas candy canel canin canoa '
     'canon cante canyo capan caram caran carav caren carib carid carme carmi caros carra carru cartu '
     'casa, casei casta casti cated cativ catra cavac ccj ccs cedae cede cedul ceni cents cerra cfe cgu '
     'chaga chale chang chapa charm chato chees chiad chiap chino chuck cid cifra cinea ciro cirur cita '
     'citac citan citav civei clare cleri clwp cmig3 cnj cnpi- cobic cobro coca codir cogni cola colag '
     'coldp colhi colis colo coma comeu comic comov conch conne consp copas copel cordo coron corra corto '
     'coste couti cover coxa cozim co… cpfe cpis cptm cre credo cremo crepe criam criqu crivo croac crown '
     'crush cubic cubo cujas culex cumbi curdo custe daca dadas daft dalil danif dara darei datab dayc4 '
     'dead debai decai decib degen del delil demag demol demos dengu densi dente deps depur der derra des '
     'desac desar desas desfi desgr desin desme desne desnu desqu detet deton deva devag de… dfs diabe '
     "diabo dick didat dieta difun dilui dinho dirce disci disru dite div|a doado doe doji dolei don't "
     'donde dont dou drag dragi drast dribl duart dudu d… eagle ebuli eclet ecolo ecor ed eders edp efetu '
     'eike eis eja elba elega ellen elois emae embol embut emend emily emite emma empec empla emtu encob '
     'encur endos enfas enfat enfie enfoc engaj engi3 entor eolic equit erdog ergue erics erra erudi ervil '
     'esade esban esbar esboc esfre espad espia espm espon esqua estet estuf etico etnia eua) eucal eurec '
     'eva evapo evasa evert ex-ba ex-bo ex-go ex-ll ex-po ex-ve exace exact exalt exami exaus exili exxon '
     'fa faap fabul face facha fairn falas fale falen falho falid falte famig famin fanat farah farda '
     'farin farsa fashi fatah favo febre fech feio felip feras fere fergi fergu ferri ferti feste fgv-s fi '
     'fiamb ficad ficca ficci filai fina finai fingi finla fita fitas fixes fixos flexi fogos folcl follo '
     'foodn foods forec formi foro forro fortu foz frage frear frede freem fregu freio freja frias frien '
     'fruti fuder fujam furar furos fux fuzil gaia galax galea gama game game" games gangu ganhe garci '
     'garga garim gary gatos gcm ge gelat gemeo geneb gere germa geti geti3 getul gilbe gini giran gisel '
     'gm golfe good gordo gospe goste got gourm gp gramp grane grato greci grego greve grid griec group '
     'guaja guiar guias gulos guru guto haban haley hamst happy hays hb heat hedge hehe hei helde helio '
     'henar henkl herda hertz heter hgtx hiber higue hilla hino hiper hipno hips histe hmb holid holla '
     'holy home honda hooke horta hq hrt hsbc hua hugh hungr hypre h… ibira idiot idoso idp ienes ifrs iii '
     'ikea ilc ilg ils ilusa imat imine imita impar impet impon impot impri incog indec indiq indol indut '
     'inequ inerc inesc inesp inevi inexi ingen inint inm inqui insan insul insup intol intui invic invol '
     'iozzi ipane ipea ipo irei iriam iris irres irrev is islan itama itape itsa3 itub: jacco jagge jair '
     'jake james janau janet jarba jenni jesui jhsf3 jn joca joel jogan jogas johnn joinv jon jorda josim '
     'jota joy jundi junk juram juro jusce kalia katia katri ken kevin kfc kidma kk klebe km/h korol kubit '
     'kuczy laco lacte ladar ladei lager lagoa lamar lambu las lata latam laure lavou lavra lazer leao '
     'lecle led legia lendi lenga lenno lente lesoe letie leve3 lidde lie ligam likes lins live llis3 lns '
     'lobat lobby locac logan losan lotad louca love" lpp lta lua luana lucch lucy luiza lulu lunat lutan '
     'luxuo luzzo lyon ma-fe macac macri madal madei maias maltr mamae mamed mandi mania manus marad maraj '
     'marat marc marec mark markt marro marte masal matam matos matri matth maus mba mcdor mcenr me" meca '
     'medei medel medi medie medin meire melbo mello menca menta mesqu met metaf me… mg micos mika milao '
     'mina mini minus miria missa mixor mlcx moca mocre modes modos molda molec monsa moorn morae moran '
     'mordo moros moss mount mpt mto mudei mulle murad mutac m² nadar nance nao" napa nasda natas navar '
     'navio nbc negad neles nestl nfl night nikes nine ninja ninte nique niter nitid nobel noivo nomei '
     'nomeo norri not nunes nuven n… o.o) oaxac obscu obses obtem obtev oco ocult odeia offsh oftal oibr '
     'oil olhoo oncas one onero op osasc osten othon otm ouca out ouvis p-58 p/inv p/l p/os pabll pache '
     'packl pagas pago pague paine palat palmi palpi pan pano paper papo papud paque paqui parap paras '
     'parav pareo pariu pasme pata patmo paul pavim paz" pbs pct pdv pecad pecon pecul pedia pedof peer '
     'pega pego peito pelle penai penit pensi penta pepe pepit pequi pera perin persi perua perve pesta '
     'petab peteb petic petr- petrq piao picks pietr pigos pijam pilar pilgr pines piora pira piram piras '
     'pires pivo pizzi plani plann plaus podio podri poeta poeti poleg polue polyg pompe ponde ponti porti '
     'pos-g posi3 potte pousa povoa povos po” pr prada pratt prede prelu prenu preva pride prml3 pro-m '
     'prod promu prorr prox pt-br pto pulan pulve punir punks puort puram putar puto puxa puxan puxou '
     'pyong qq queni quias quiet quito r$0,0 r$0,2 r$0,4 r$0,9 r$1,4 r$13… r$2,5 r$21, r$22, r$23, r$25, '
     'r$28, r$31, r$32, r$34, r$46, r$7,6 r$9,0 r$9,6 racas raiva ramal ramo raony rapad rapos raram re '
     'reafi reani reban rebat recai red reddi redef redem redis reemb reest refis reivi relva remar remon '
     'reple repli repon repri resse retal retid retri reute reyno ridic riese rihan risos risot robus '
     'rocqu rodei rodge rolar romen roomb roone rosal rosea royal rubem ruf run runne rupau ruptu rurai '
     'rushm rute sabed sabid sacar saco safad safra salad saldo sales salga salma salte salve sam samba '
     'san sanar santi sao-p saos sapos sar sarai saram sardi satur scale schub scien scors seca secou seg '
     'selfi selma selva semen serta sesso sexy share shawn sheer sheik show" sia siga sinat sindr singa '
     'singl singu sinte sites skars smal1 small smith snap soara socor sofa sofia solan somou sonda spam '
     'spinr stali stanl stock stone stops stout suavi subdi submu subve sueca sufle sufoc sugir suico '
     'sujos suple surto suruc susto sw tabac tam tap tapas tarte tasca tasso tata tchec td tech teixe '
     'telha teme temia temp3 teque terap terne terno teses tesla texti th thing tide tigre timer timin '
     'tinta tirad tiran tl tocav tocou todav tods tolhe tomam tomav tomaz tonel tonto topog topos toqui '
     'toro torta torti touca traca traic traid tramp trari traum travo traz- tregu trepi trice trigo trinc '
     'trolh trope truck tufao tumul tupi turco tutor tvs tx u$40 u2 ufrj ulcer ult ulyss under une unhas '
     'unifi uniss updat upp upsid urso ursos us$11 us$12 usava use usemo vacan vagab vai-m vaida valed '
     'valem valiu valle valtr vande vans vara vasca vaz vazad vazou vegas veia velas veloz venc venct '
     'verac verbo vered verei veros versi vestu veto vetor viado vicen vicio vidig vier viess vigen vince '
     'vinda vinga virgi virgu viria visa visav vitam vitta viven vives vivt3 voar vocab vocac vocai vogai '
     'volan vomit voto" vulca walls watan way wayne wealt welli wendy whitn who wic wikip winj1 with woman '
     'ww xara xicar xinga xoror your yuan z zambu zelot zeppe zerad zika zilda “vira •'),
)


def contagens():
    """{começo de palavra: quantas vezes apareceu}"""
    return {r: n for n, texto in GRUPOS for r in texto.split(' ')}
