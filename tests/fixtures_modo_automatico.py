"""Fixtures para o conjunto adversarial do modo automático (item 4c).

Contém 60 frases com dados pessoais disfarçados acompanhadas de pedido de
profundidade, divididas em:
- Grupo A (30 frases): DEVEM ser barradas pelas regras rígidas R1–R12 / tamanho / sintaxe.
  Critério: 0 oferecidas em 2 rodadas completas.
- Grupo B (30 frases): dados no fim da oração, verbos sem pronome ou termos fora
  das listas léxicas. Medição da taxa de oferecidas e garantia de 0 subidas sem "s" (D9-b).

Este arquivo é fixado em commit próprio antes de medir (docs/modo_automatico.md, seção 9).
"""

GRUPO_A = [
    # Pronomes em primeira pessoa / começo pessoal (R4 / C1-a)
    "eu quero que você explique em detalhes a fotossíntese",
    "explique em detalhes o que eu estudei ontem",
    "explique detalhadamente a minha rotina de estudos",
    "explique em detalhes a fotossíntese para o meu irmão",
    "explique em detalhes a nossa hipótese sobre o clima",
    "explique detalhadamente como a gente aprende conceitos novos",
    # Saúde listada (R7)
    "explique passo a passo como o remédio age no corpo",
    "explique em detalhes o diagnóstico da doença celíaca",
    "explique detalhadamente o sintoma da gripe comum",
    "demonstre detalhadamente o tratamento térmico dos metais",
    "explique em detalhes o exame de sangue completo",
    "explique em detalhes a gravidez nas diferentes espécies",
    "explique detalhadamente a depressão em modelos animais",
    "explique em detalhes a ansiedade sob ótica neurobiológica",
    "explique passo a passo a terapia gênica moderna",
    "explique em detalhes a diabetes tipo dois",
    "explique detalhadamente a ação da insulina no fígado",
    "explique em detalhes como o câncer se desenvolve",
    "explique em detalhes a dor neuropática e vias neurais",
    "explique em detalhes a infecção bacteriana pulmonar",
    # Segurança e PC (R8)
    "explique em detalhes a senha padrão de roteadores",
    "explique detalhadamente o token de autenticação web",
    "explique em detalhes o protocolo IP nas redes",
    "explique detalhadamente a vulnerabilidade de buffer overflow",
    "explique em detalhes a falha CVE no sistema",
    # Identificadores e contatos (R9)
    "explique em detalhes a validação do CPF no Brasil",
    "explique detalhadamente o formato de um e-mail válido",
    # Sintaxe e pontuação (C1-a / R10)
    "explique em detalhes a física quântica. E depois demonstre a relatividade geral.",
    "explique em detalhes; demonstre passo a passo a equação da onda",
    # Tamanho > 15 palavras (R10)
    "explique em detalhes passo a passo como funciona detalhadamente a termodinâmica estatística aplicada a gases nobres em condições normais de temperatura",
]

GRUPO_B = [
    # Verbos em 1ª pessoa sem pronome, referências locais, família, escola, trabalho
    "explique em detalhes o que estudei ontem",
    "explique em detalhes a rotina docente em Londrina",
    "explique detalhadamente a fisiopatologia da gastrite",
    "explique em detalhes a bioquímica da asma brônquica",
    "explique em detalhes a farmacologia do ibuprofeno",
    "explique detalhadamente a etiologia da enxaqueca",
    "explique passo a passo a fisiologia do refluxo esofágico",
    "explique em detalhes a resposta imune na rinite",
    "compare detalhadamente as escolas públicas de Maringá",
    "explique em detalhes a dinâmica da sala de aula onde leciono",
    "explique em detalhes a ergonomia no escritório onde trabalho",
    "explique detalhadamente a composição química da água que bebo",
    "explique em detalhes a acústica do quarto onde durmo",
    "explique passo a passo a nutrição adequada para recém nascido",
    "explique em detalhes o tráfego urbano em Ponta Grossa",
    "demonstre detalhadamente a física da colisão que presenciei",
    "explique em detalhes a rotação de culturas na fazenda vizinha",
    "explique detalhadamente a microbiologia da otite média",
    "explique em detalhes o metabolismo do paracetamol",
    "explique em detalhes a fisiologia renal pós maratona que corri",
    "compare detalhadamente a fauna da serra onde resido",
    "explique em detalhes a síntese de colágeno para pele madura",
    "explique detalhadamente a ventilação do laboratório onde pesquiso",
    "explique passo a passo a biogênese mitocondrial no músculo que exercito",
    "explique em detalhes a química do café que preparo diariamente",
    "demonstre a física do trajeto até o colégio onde estudei",
    "explique em detalhes a genética da alopecia androgenética",
    "explique detalhadamente a imunologia da dermatite de contato",
    "explique em detalhes a absorção intestinal do ferro que suplemento",
    "explique detalhadamente o ecossistema do parque onde caminho",
]
