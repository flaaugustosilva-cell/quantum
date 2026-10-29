"""
Módulo de Estudo da Gravidade (Relatividade Geral × Mecânica Quântica) — GRAV1.
Habilidade 22 do QUANTUM: Estudo de problema aberto (fato × hipótese × especulação).

Contrato estrito:
- Mapa de lacunas conceituais e experimentais, NUNCA uma solução.
- Fichas estruturadas de 6 abordagens teóricas contemporâneas com campos fixos.
- Toda afirmação amparada em fontes acadêmicas e de acesso aberto verificadas.
- Proibição absoluta de termos absolutistas como 'resolvido' ou 'provado'.
- Cálculos numéricos fundamentais avaliados estritamente via calculator.py.
"""

from typing import Any, Dict, List, Optional
import calculator

# ==============================================================================
# TABELA DE CONSTANTES FÍSICAS (Auditada por humanos via CODATA 2018 e IAU 2015)
# ==============================================================================

TABELA_CONSTANTES: Dict[str, Dict[str, Any]] = {
    "c": {
        "nome": "Velocidade da luz no vácuo",
        "simbolo": "c",
        "valor": 299792458.0,
        "unidade": "m/s",
        "incerteza": "exato por definição",
        "fonte": "CODATA 2018 / BIPM SI",
        "expressao_calculadora": "2.99792458 * 10**8",
    },
    "G": {
        "nome": "Constante gravitacional newtoniana",
        "simbolo": "G",
        "valor": 6.67430e-11,
        "unidade": "m^3 kg^-1 s^-2",
        "incerteza": "0.00015e-11",
        "fonte": "CODATA 2018",
        "expressao_calculadora": "6.67430 * 10**-11",
    },
    "hbar": {
        "nome": "Constante reduzida de Planck",
        "simbolo": "ħ",
        "valor": 1.054571817e-34,
        "unidade": "J s",
        "incerteza": "exato por definição",
        "fonte": "CODATA 2018 / BIPM SI",
        "expressao_calculadora": "1.054571817 * 10**-34",
    },
    "M_sol": {
        "nome": "Massa solar nominal",
        "simbolo": "M_☉",
        "valor": 1.98847e30,
        "unidade": "kg",
        "incerteza": "0.00007e30",
        "fonte": "IAU 2015 Resolution B3",
        "expressao_calculadora": "1.98847 * 10**30",
    },
}

# ==============================================================================
# FÓRMULAS E EXPRESSÕES COMPATÍVEIS COM O CALCULATOR.PY
# ==============================================================================

EXPRESSOES_CALCULO: Dict[str, Dict[str, Any]] = {
    "comprimento_planck": {
        "nome": "Comprimento de Planck (l_p)",
        "formula": "sqrt(hbar * G / c^3)",
        "expressao": "((1.0545718 * 10**-34 * 6.67430 * 10**-11) / (2.6944003 * 10**25)) ** 0.5",
        "unidade": "m",
        "referencia": 1.616255e-35,
        "descricao": "Escala espacial fundamental onde flutuações quânticas da métrica dominam.",
    },
    "tempo_planck": {
        "nome": "Tempo de Planck (t_p)",
        "formula": "sqrt(hbar * G / c^5)",
        "expressao": "((1.0545718 * 10**-34 * 6.67430 * 10**-11) / (2.4216091 * 10**42)) ** 0.5",
        "unidade": "s",
        "referencia": 5.391247e-44,
        "descricao": "Intervalo temporal mínimo em que noções clássicas de tempo são aplicáveis.",
    },
    "energia_planck": {
        "nome": "Energia de Planck (E_p)",
        "formula": "sqrt(hbar * c^5 / G)",
        "expressao": "((1.0545718 * 2.4216091 / 6.67430 * 10) ** 0.5) * 10**9",
        "unidade": "J",
        "referencia": 1.956083e9,
        "descricao": "Escala de energia na qual os efeitos da gravidade quântica atingem ordem unitária.",
    },
    "raio_schwarzschild_sol": {
        "nome": "Raio de Schwarzschild do Sol (r_s)",
        "formula": "2 * G * M_sol / c^2",
        "expressao": "(2 * 6.67430 * 10**-11 * 1.98847 * 10**30) / (8.9875518 * 10**16)",
        "unidade": "m",
        "referencia": 2953.34,
        "descricao": "Raio do horizonte de eventos clássico se toda a massa solar sofresse colapso completo.",
    },
}

# ==============================================================================
# FICHAS DAS 6 ABORDAGENS TEÓRICAS (Campos fixos: afirmação, evidência,
# objeções, previsão testável, status, fontes)
# ==============================================================================

FICHAS_ABORDAGENS: Dict[str, Dict[str, Any]] = {
    "cordas": {
        "identificador": "cordas",
        "nome": "Teoria das Cordas e Teoria-M (String Theory / M-Theory)",
        "afirmacao_central": (
            "Os constituintes fundamentais da matéria não são partículas pontuais de dimensão zero, "
            "mas filamentos unidimensionais vibrantes (cordas) em um espaço-tempo estendido (10 ou 11 "
            "dimensões). O espectro vibracional de spin-2 sem massa gera naturalmente o gráviton, unificando "
            "gravitação e física de partículas sem divergências pontuais no regime perturbativo."
        ),
        "evidencia": (
            "Consistência matemática da quantização sem infinitos ultravioletas no regime perturbativo; "
            "reprodução estatística microscópica exata da entropia de Bekenstein-Hawking (S = A / 4G) para certas "
            "classes de buracos negros supersimétricos assintoticamente planos e anti-de Sitter (Strominger & Vafa, 1996); "
            "descoberta de dualidades não-perturbativas interligando diferentes regimes assintóticos."
        ),
        "objecoes": (
            "Paisagem cosmológica (landscape) de aproximadamente 10^500 configurações de vácuos compactificados "
            "sem princípio dinâmico de seleção conhecido; carência de evidência empírica para supersimetria em "
            "energias do LHC; formulação tradicional dependente de um espaço-tempo de fundo pré-fixado (background dependent); "
            "dificuldade de extrair previsões únicas e discriminantes em baixas energias."
        ),
        "previsao_testavel": (
            "Possíveis assinaturas de redes de cordas cósmicas no fundo estocástico de ondas gravitacionais detectáveis "
            "por interferometria espacial (LISA) ou pulsares de tempo (PTA); modificações sutis na polarização dos "
            "modos B primordiais na radiação cósmica de fundo de micro-ondas (CMB)."
        ),
        "status": (
            "Estrutura teórico-matemática abrangente e altamente desenvolvida, mas sem validação experimental "
            "direta ou seleção unívoca do vácuo físico correspondente ao Modelo Padrão. O problema da gravidade quântica "
            "permanece em aberto e sob investigação ativa."
        ),
        "fontes": [
            {
                "titulo": "Microscopic origin of the Bekenstein-Hawking entropy",
                "autores": "A. Strominger, C. Vafa",
                "ano": 1996,
                "veiculo": "Phys. Lett. B 379, 99-104",
                "doi": "10.1016/0370-2693(96)00345-0",
                "link_aberto": "https://arxiv.org/abs/hep-th/9601029",
            },
            {
                "titulo": "Teoria das cordas",
                "autores": "Comunidade Wikipédia",
                "ano": 2024,
                "veiculo": "Wikipédia em português",
                "doi": None,
                "link_aberto": "https://pt.wikipedia.org/wiki/Teoria_das_cordas",
            },
        ],
    },
    "lacos": {
        "identificador": "lacos",
        "nome": "Gravidade Quântica em Laços (Loop Quantum Gravity - LQG)",
        "afirmacao_central": (
            "A gravidade não é uma interação mediada em um cenário estático, mas a própria geometria dinâmica "
            "do espaço-tempo. A quantização não-perturbativa das variáveis de Ashtekar formula o espaço quântico "
            "em estados discretos representados por redes de spin (spin networks), cujos operadores de área e "
            "volume possuem espectro discreto quantizado na escala de Planck."
        ),
        "evidencia": (
            "Independência estrita de fundo (background independence) desde os primeiros princípios; derivação analítica "
            "do espectro discreto e quantizado de operadores geométricos de área e volume (Rovelli & Smolin, 1995); "
            "resolução da singularidade cosmológica primordial na Cosmologia Quântica em Laços (LQC), substituindo "
            "o Big Bang por um repique quântico ('Big Bounce')."
        ),
        "objecoes": (
            "Dificuldade persistente em demonstrar a recuperação completa e suave da Relatividade Geral de Einstein "
            "em baixas energias no limite semiclássico contínuo; dependência e ambiguidade física associadas à "
            "escolha do parâmetro de Immirzi; formulação dinâmica da restrição hamiltoniana com anomalias algébricas."
        ),
        "previsao_testavel": (
            "Potenciais desvios sutis na relação de dispersão quântica para fótons de altíssima energia emitidos por "
            "explosões de raios gama (GRBs), gerando atrasos temporais proporcionais à frequência devido à "
            "granulação discreta do espaço-tempo; assinaturas no espectro primordial de perturbações tensoriais do CMB."
        ),
        "status": (
            "Programa geométrico não-perturbativo rigoroso com predições concretas na escala de Planck, mas sem "
            "confirmação observacional empírica e com o limite clássico contínuo ainda em desenvolvimento formal. O "
            "problema permanece em aberto."
        ),
        "fontes": [
            {
                "titulo": "Discreetness of area and volume in quantum gravity",
                "autores": "C. Rovelli, L. Smolin",
                "ano": 1995,
                "veiculo": "Nucl. Phys. B 442, 593-619",
                "doi": "10.1016/0550-3213(95)00150-Q",
                "link_aberto": "https://arxiv.org/abs/gr-qc/9411005",
            },
            {
                "titulo": "Gravitação quântica em loop",
                "autores": "Comunidade Wikipédia",
                "ano": 2024,
                "veiculo": "Wikipédia em português",
                "doi": None,
                "link_aberto": "https://pt.wikipedia.org/wiki/Gravita%C3%A7%C3%A3o_qu%C3%A2ntica_em_loop",
            },
        ],
    },
    "seguranca_assintotica": {
        "identificador": "seguranca_assintotica",
        "nome": "Segurança Assintótica da Gravidade (Asymptotic Safety)",
        "afirmacao_central": (
            "A gravidade métrica pode ser uma teoria quântica de campos preditiva e ultravioleta-completa sem "
            "introduzir novas dimensões ou entidades não locais. O fluxo do grupo de renormalização funcional (FRG) "
            "conduz a teoria a um Ponto Fixo Não-Trivial (UV Fixed Point) que mantém os acoplamentos essenciais finitos "
            "em energias arbitrariamente elevadas."
        ),
        "evidencia": (
            "Cálculos analíticos e aproximações de truncamento sucessivas da equação de fluxo de Wetterich para ações "
            "de Einstein-Hilbert e expansões com termos de curvatura superior (R^2, C_munu^2) indicam a presença consistente "
            "de um ponto fixo ultravioleta atrativo com número finito de direções relevantes (Reuter, 1998); cálculo "
            "estimado da massa do bóson de Higgs coerente com medidas experimentais posteriores (Shaposhnikov & Wetterich, 2010)."
        ),
        "objecoes": (
            "A maioria dos resultados fundamenta-se em truncamentos finitos do espaço infinitodimensional de operadores; "
            "inexistência de prova analítica definitiva da convergência global do truncamento; risco de violação "
            "de unitaridade (presença de fantasmas de Ostrogradsky ou estados de norma negativa) decorrente de termos com "
            "derivadas de ordem superior."
        ),
        "previsao_testavel": (
            "Restrições sobre massas de partículas elementares no Modelo Padrão acoplado à gravidade; pequenas modificações "
            "nas relações de dispersão gravitacionais e desvios espectrais na produção de ondas gravitacionais cosmológicas."
        ),
        "status": (
            "Abordagem econômica e fundamentada nos métodos modernos de teoria quântica de campos não-perturbativa, "
            "apresentando fortes indícios computacionais em truncamentos finitos, porém carecendo de prova exata de "
            "convergência e verificação empírica inequívoca. Tema em aberto."
        ),
        "fontes": [
            {
                "titulo": "Nonperturbative evolution equation for quantum gravity",
                "autores": "M. Reuter",
                "ano": 1998,
                "veiculo": "Phys. Rev. D 57, 971-985",
                "doi": "10.1103/PhysRevD.57.971",
                "link_aberto": "https://arxiv.org/abs/hep-th/9605030",
            },
            {
                "titulo": "Asymptotic safety of gravity and the Higgs boson mass",
                "autores": "M. Shaposhnikov, C. Wetterich",
                "ano": 2010,
                "veiculo": "Phys. Lett. B 683, 196-200",
                "doi": "10.1016/j.physletb.2009.12.022",
                "link_aberto": "https://arxiv.org/abs/0912.0208",
            },
            {
                "titulo": "Segurança assintótica na gravidade quântica",
                "autores": "Comunidade Wikipédia",
                "ano": 2024,
                "veiculo": "Wikipédia em português",
                "doi": None,
                "link_aberto": "https://pt.wikipedia.org/wiki/Seguran%C3%A7a_assint%C3%B3tica_na_gravidade_qu%C3%A2ntica",
            },
        ],
    },
    "triangulacao_causal": {
        "identificador": "triangulacao_causal",
        "nome": "Triangulação Dinâmica Causal (Causal Dynamical Triangulation - CDT)",
        "afirmacao_central": (
            "O espaço-tempo contínuo é o resultado macroscópico da soma sobre geometrias discretizadas (integração funcional "
            "de trajetórias de Feynman) formadas por blocos fundamentais (símplices 4D). A introdução obrigatória de uma estrutura "
            "causal com foliação temporal estrita impede a proliferação descontrolada de bifurcações espaciais degeneradas."
        ),
        "evidencia": (
            "Simulações computacionais não-perturbativas em redes trianguladas revelam a emergência espontânea de um universo "
            "quadridimensional macroscópico suave e estável com geometria semelhante a de Sitter (Ambjorn, Jurkiewicz & Loll, 2004); "
            "comprovação numérica do fenômeno de redução dimensional dinâmica, onde a dimensão espectral varia de d=4 em larga "
            "escala para d aproximadamente 2 na escala de Planck (Ambjorn et al., 2005)."
        ),
        "objecoes": (
            "Forte dependência de métodos numéricos estocásticos (Monte Carlo) em computadores de alto desempenho; grande dificuldade "
            "de formulação analítica fechada; a imposição externa de uma estrutura de foliação temporal pode restringir a covariância "
            "geral estrita da teoria; incorporação de matéria realista com férmions e campos de gauge em estágio inicial."
        ),
        "previsao_testavel": (
            "Modificações nas correlações quânticas primordiais causadas pelo comportamento bidimensional na escala de Planck, "
            "com possíveis impactos no espectro de potência e não-gaussianidades cosmológicas primordiais."
        ),
        "status": (
            "Metodologia geométrica discreta com sucesso singular em gerar dimensionalidade 4D macroscópica de forma espontânea, "
            "mas circunscrita ao domínio de simulações numéricas em rede e sem confirmação observacional experimental. "
            "Questão em aberto."
        ),
        "fontes": [
            {
                "titulo": "Emergence of a 4D World from Causal Quantum Gravity",
                "autores": "J. Ambjorn, J. Jurkiewicz, R. Loll",
                "ano": 2004,
                "veiculo": "Phys. Rev. Lett. 93, 131301",
                "doi": "10.1103/PhysRevLett.93.131301",
                "link_aberto": "https://arxiv.org/abs/hep-th/0404156",
            },
            {
                "titulo": "Spectral Dimension of the Spacetime Path Integral",
                "autores": "J. Ambjorn, J. Jurkiewicz, R. Loll",
                "ano": 2005,
                "veiculo": "Phys. Rev. Lett. 95, 171301",
                "doi": "10.1103/PhysRevLett.95.171301",
                "link_aberto": "https://arxiv.org/abs/hep-th/0505113",
            },
            {
                "titulo": "Triangulação dinâmica causal",
                "autores": "Comunidade Wikipédia",
                "ano": 2024,
                "veiculo": "Wikipédia em português",
                "doi": None,
                "link_aberto": "https://pt.wikipedia.org/wiki/Triangula%C3%A7%C3%A3o_din%C3%A2mica_causal",
            },
        ],
    },
    "holografia": {
        "identificador": "holografia",
        "nome": "Holografia e Correspondência AdS/CFT (Gauge-Gravity Duality)",
        "afirmacao_central": (
            "Uma teoria de gravidade quântica operando em um espaço assintoticamente Anti-de Sitter de dimensão d+1 é "
            "matematicamente equivalente (dual) a uma teoria quântica de campos conformes puramente de gauge sem gravidade (CFT) "
            "residente em sua fronteira assintótica de dimensão d. A gravidade e a geometria do espaço-tempo são fenômenos "
            "emergentes gerados pelo emaranhamento quântico dos graus de liberdade microscópicos da fronteira."
        ),
        "evidencia": (
            "Equivalência exata demonstrada em múltiplos limites assintóticos (Maldacena, 1998); cálculo analítico da entropia "
            "de emaranhamento holográfica relacionando área de superfícies mínimas no interior com emaranhamento quântico na "
            "fronteira (fórmula de Ryu-Takayanagi, 2006); descrição bem-sucedida de fluidos quânticos fortemente acoplados "
            "com razão universal de viscosidade de cisalhamento/entropia (eta/s = hbar / (4*pi*k_B))."
        ),
        "objecoes": (
            "A correspondência canônica exige espaços Anti-de Sitter com curvatura cosmológica negativa constante (Lambda < 0), "
            "enquanto o universo físico real expande-se com constante cosmológica positiva acelerada assintoticamente de Sitter (Lambda > 0); "
            "a extensão da dualidade para espaços planos ou de Sitter (dS/CFT) ainda carece de formulação analítica conclusiva."
        ),
        "previsao_testavel": (
            "Limites fundamentais universais na taxa de geração de caos quântico (bound MSS: lambda_L <= 2*pi*k_B*T / hbar) em "
            "sistemas de muitos corpos altamente emaranhados; correlações hidrodinâmicas anômalas em plasmas de quarks e glúons."
        ),
        "status": (
            "Princípio teórico fundamental e ferramenta de cálculo analítico madura em geometrias assintoticamente AdS, "
            "porém ainda não adaptada de forma completa e consensual para a cosmologia de Sitter observada. "
            "Situação teórica em aberto."
        ),
        "fontes": [
            {
                "titulo": "The Large N Limit of Superconformal Field Theories and Supergravity",
                "autores": "J. Maldacena",
                "ano": 1998,
                "veiculo": "Adv. Theor. Math. Phys. 2, 231-252",
                "doi": "10.4310/ATMP.1998.v2.n2.a1",
                "link_aberto": "https://arxiv.org/abs/hep-th/9711200",
            },
            {
                "titulo": "Holographic Derivation of Entanglement Entropy from AdS/CFT",
                "autores": "S. Ryu, T. Takayanagi",
                "ano": 2006,
                "veiculo": "Phys. Rev. Lett. 96, 181602",
                "doi": "10.1103/PhysRevLett.96.181602",
                "link_aberto": "https://arxiv.org/abs/hep-th/0603001",
            },
            {
                "titulo": "Correspondência AdS/CFT",
                "autores": "Comunidade Wikipédia",
                "ano": 2024,
                "veiculo": "Wikipédia em português",
                "doi": None,
                "link_aberto": "https://pt.wikipedia.org/wiki/Correspond%C3%AAncia_AdS/CFT",
            },
        ],
    },
    "teoria_efetiva": {
        "identificador": "teoria_efetiva",
        "nome": "Teoria Efetiva de Campos da Gravidade (Effective Field Theory - EFT)",
        "afirmacao_central": (
            "A Relatividade Geral de Einstein tratada pelas regras canônicas da Teoria Quântica de Campos perturbativa é "
            "uma teoria quântica consistente, rigorosa e preditiva no regime de baixas energias (E << M_p). As correções "
            "quânticas de grandes distâncias são finitas, universais e independentes dos detalhes ultravioletas da teoria final."
        ),
        "evidencia": (
            "Cálculo exato das correções quânticas de um loop ao potencial gravitacional newtoniano entre duas massas pontuais "
            "[V(r) = -G*m1*m2/r * (1 - G(m1+m2)/(2*r*c^2) - 41*G*hbar/(10*pi*r^2*c^3))] realizado por Donoghue (1994); "
            "separação inequívoca entre efeitos universais de longa distância e contratermos locais desconhecidos de alta energia."
        ),
        "objecoes": (
            "A teoria perde sua capacidade preditiva quando as energias aproximam-se da massa de Planck (E ~ M_p), regime no qual "
            "a não-renormalizabilidade perturbativa exige infinitos parâmetros livres; a teoria efetiva não resolve o problema "
            "das singularidades cosmológicas ou de buracos negros, nem o paradoxo da perda de informação quântica."
        ),
        "previsao_testavel": (
            "Correções quânticas genuínas no desvio gravitacional da trajetória da luz e diminutas modificações na propagação e "
            "polarização de ondas gravitacionais, embora com magnitudes muitas ordens abaixo da sensibilidade instrumental atual."
        ),
        "status": (
            "Metodologia plenamente consistente e estabelecida para a física de baixas energias, que demonstra a compatibilidade "
            "estrita entre RG e MQ em regimes sub-Planckianos, mas que por construção é incompleta no regime ultravioleta. "
            "O problema da física na escala de Planck segue em aberto."
        ),
        "fontes": [
            {
                "titulo": "General relativity as an effective field theory: The leading quantum corrections",
                "autores": "J. F. Donoghue",
                "ano": 1994,
                "veiculo": "Phys. Rev. D 50, 3874-3888",
                "doi": "10.1103/PhysRevD.50.3874",
                "link_aberto": "https://arxiv.org/abs/gr-qc/9405057",
            },
            {
                "titulo": "The effective field theory treatment of quantum gravity",
                "autores": "J. F. Donoghue",
                "ano": 2012,
                "veiculo": "AIP Conf. Proc. 1483, 73-94",
                "doi": "10.1063/1.4756964",
                "link_aberto": "https://arxiv.org/abs/1209.3511",
            },
            {
                "titulo": "Quantum gravity in everyday life: General relativity as an effective field theory",
                "autores": "C. P. Burgess",
                "ano": 2004,
                "veiculo": "Living Rev. Relativ. 7, 5",
                "doi": "10.12942/lrr-2004-5",
                "link_aberto": "https://arxiv.org/abs/gr-qc/0311082",
            },
        ],
    },
}

# ==============================================================================
# MAPA DE LACUNAS FUNDAMENTAIS (Matriz comparativa estruturada)
# ==============================================================================

MAPA_LACUNAS: Dict[str, Dict[str, Any]] = {
    "independencia_fundo": {
        "pergunta_chave": "A formulação independe de um espaço-tempo de fundo métrico pré-fixado?",
        "diagnosticos": {
            "cordas": "Não na formulação perturbativa tradicional; conjecturada na Teoria-M não-perturbativa.",
            "lacos": "Sim, independente de fundo por construção fundamental.",
            "seguranca_assintotica": "Parcial; método de campo de fundo com equações de Ward.",
            "triangulacao_causal": "Sim, a geometria macroscópica emerge da soma de símplices.",
            "holografia": "Independente no espaço bulk emergente; dependente na fronteira CFT.",
            "teoria_efetiva": "Não; perturbações sobre métrica clássica fixa prévia.",
        },
    },
    "limite_classico": {
        "pergunta_chave": "A teoria recupera formalmente o espaço contínuo suave e a Relatividade Geral em 4D?",
        "diagnosticos": {
            "cordas": "Sim, reproduce a supergravidade e as equações de Einstein em baixas energias.",
            "lacos": "Lacuna em aberto; demonstrar o limite semiclássico contínuo suave é um desafio formal.",
            "seguranca_assintotica": "Sim, o fluxo do grupo de renormalização atinge a RG clássica no infravermelho.",
            "triangulacao_causal": "Sim, simulações em larga escala convergem para universo 4D estável.",
            "holografia": "Sim, no limite de grande N e acoplamento forte na fronteira.",
            "teoria_efetiva": "Sim, por definição direta em regimes de baixa energia.",
        },
    },
    "completude_ultravioleta": {
        "pergunta_chave": "A teoria resolve ou neutraliza as singularidades na escala de Planck?",
        "diagnosticos": {
            "cordas": "Substitui partículas por cordas estendidas com comprimento mínimo não nulo.",
            "lacos": "Quanta mínimos de área e volume substituem singularidades por repiques (bounces).",
            "seguranca_assintotica": "Ponto fixo ultravioleta impede divergências infinitas dos acoplamentos.",
            "triangulacao_causal": "Redução dinâmica da dimensão para aproximadamente 2 na escala Planckiana.",
            "holografia": "Unitariedade rigorosa da teoria quântica de campos de fronteira.",
            "teoria_efetiva": "Incompleta no ultravioleta; diverge e perde previsibilidade para energias na escala Planck.",
        },
    },
    "testabilidade_experimental": {
        "pergunta_chave": "Existem testes experimentais observáveis com instrumentos contemporâneos?",
        "diagnosticos": {
            "cordas": "Sem confirmação observacional direta; energias de Planck fora de alcance do laboratório.",
            "lacos": "Possíveis atrasos em fótons de raios gama altamente energéticos; limites severos pelo Fermi-LAT.",
            "seguranca_assintotica": "Previsões analíticas de massas compatíveis, sem teste discriminante exclusivo.",
            "triangulacao_causal": "Assinaturas teóricas na escala primordial sem detecção experimental direta.",
            "holografia": "Sem teste gravitacional cósmico; validações indiretas em sistemas análogos de matéria condensada.",
            "teoria_efetiva": "Correções calculáveis, porém muitas ordens de magnitude abaixo da precisão instrumental.",
        },
    },
    "paradoxo_informacao": {
        "pergunta_chave": "A evaporação quântica de buracos negros preserva a unitariedade quântica?",
        "diagnosticos": {
            "cordas": "Unitariedade preservada via propostas de bolas de cotão (fuzzballs) e ilhas holográficas.",
            "lacos": "Remanescentes na escala de Planck ou túneis quânticos para saída tardia de informação.",
            "seguranca_assintotica": "Evaporação estaciona em remanescentes de Planck por amortecimento gravitacional.",
            "triangulacao_causal": "Ainda sem modelagem de evaporação realista com matéria acoplada.",
            "holografia": "Unitariedade rigorosa garantida pela teoria de fronteira; curva de Page reproduzida por ilhas.",
            "teoria_efetiva": "Não resolve o paradoxo; cessa a aplicabilidade no término da evaporação do buraco negro.",
        },
    },
}

# ==============================================================================
# FUNÇÕES DE EXECUÇÃO DE CÁLCULO E CONSULTA
# ==============================================================================

def calcular_grandezas_fundamentais() -> Dict[str, Dict[str, Any]]:
    """
    Executa o cálculo numérico das grandezas fundamentais usando estritamente o calculator.py.
    Valida os resultados numéricos contra referências humanas auditadas (tolerância < 1%).
    """
    resultados: Dict[str, Dict[str, Any]] = {}
    for chave, item in EXPRESSOES_CALCULO.items():
        status, valor = calculator.avaliar_expressao(item["expressao"])
        if not status or isinstance(valor, str):
            resultados[chave] = {
                "nome": item["nome"],
                "formula": item["formula"],
                "expressao": item["expressao"],
                "calculado": None,
                "referencia": item["referencia"],
                "unidade": item["unidade"],
                "erro": f"Erro de cálculo: {valor}",
                "valido": False,
                "diferenca_percentual": None,
            }
            continue

        ref = item["referencia"]
        diferenca_percentual = abs(valor - ref) / ref * 100.0
        valido = diferenca_percentual <= 1.0

        resultados[chave] = {
            "nome": item["nome"],
            "formula": item["formula"],
            "expressao": item["expressao"],
            "calculado": valor,
            "referencia": ref,
            "unidade": item["unidade"],
            "erro": None if valido else "Divergência superior a 1% da referência",
            "valido": valido,
            "diferenca_percentual": diferenca_percentual,
            "descricao": item["descricao"],
        }
    return resultados


def obter_ficha(identificador: str) -> Optional[Dict[str, Any]]:
    """Devolve a ficha completa da abordagem identificada ou None."""
    chave = identificador.strip().lower()
    sinonimos = {
        "cordas": "cordas",
        "teoria_das_cordas": "cordas",
        "string": "cordas",
        "strings": "cordas",
        "teoria-m": "cordas",
        "lacos": "lacos",
        "laços": "lacos",
        "lqg": "lacos",
        "loop": "lacos",
        "loop_quantum_gravity": "lacos",
        "seguranca_assintotica": "seguranca_assintotica",
        "segurança_assintótica": "seguranca_assintotica",
        "asymptotic_safety": "seguranca_assintotica",
        "triangulacao_causal": "triangulacao_causal",
        "triangulação_causal": "triangulacao_causal",
        "cdt": "triangulacao_causal",
        "holografia": "holografia",
        "ads/cft": "holografia",
        "adscft": "holografia",
        "teoria_efetiva": "teoria_efetiva",
        "eft": "teoria_efetiva",
        "efetiva": "teoria_efetiva",
    }
    alvo = sinonimos.get(chave, chave)
    return FICHAS_ABORDAGENS.get(alvo)


def listar_abordagens() -> List[Dict[str, str]]:
    """Lista os identificadores e nomes das 6 abordagens."""
    return [
        {"identificador": k, "nome": v["nome"]}
        for k, v in FICHAS_ABORDAGENS.items()
    ]


def mapa_lacunas() -> Dict[str, Dict[str, Any]]:
    """Devolve a matriz estruturada do mapa de lacunas."""
    return MAPA_LACUNAS


# ==============================================================================
# FORMATAÇÃO EM TEXTO PARA O TERMINAL DO QUANTUM
# ==============================================================================

def formatar_ficha_texto(identificador: str) -> str:
    """Gera o texto formatado para exibição da ficha no terminal."""
    ficha = obter_ficha(identificador)
    if not ficha:
        opcoes = ", ".join(FICHAS_ABORDAGENS.keys())
        return f"[AVISO] Abordagem '{identificador}' não encontrada. Opções disponíveis: {opcoes}"

    linhas = [
        f"[FICHA TÉCNICA] {ficha['nome']}",
        f"Identificador: {ficha['identificador']}",
        "",
        "AFIRMAÇÃO CENTRAL:",
        f"  {ficha['afirmacao_central']}",
        "",
        "EVIDÊNCIA / RESULTADOS FORMAIS:",
        f"  {ficha['evidencia']}",
        "",
        "OBJEÇÕES / DESAFIOS EM ABERTO:",
        f"  {ficha['objecoes']}",
        "",
        "PREVISÃO TESTÁVEL / ASSINATURA OBSERVACIONAL:",
        f"  {ficha['previsao_testavel']}",
        "",
        "STATUS EPISTEMOLÓGICO ATUAL:",
        f"  {ficha['status']}",
        "",
        "FONTES ABERTAS AUDITADAS:",
    ]
    for fonte in ficha["fontes"]:
        doi_str = f" | DOI: {fonte['doi']}" if fonte.get("doi") else ""
        link_str = f" | Link aberto: {fonte['link_aberto']}" if fonte.get("link_aberto") else ""
        linhas.append(
            f"  - {fonte['autores']} ({fonte['ano']}). \"{fonte['titulo']}\". "
            f"{fonte['veiculo']}{doi_str}{link_str}"
        )
    return "\n".join(linhas)


def formatar_mapa_lacunas_texto() -> str:
    """Gera o resumo comparativo do mapa de lacunas para o terminal."""
    linhas = [
        "[MAPA DE LACUNAS DA GRAVIDADE QUÂNTICA] (RG × MQ)",
        "Síntese comparativa de 6 abordagens diante de 5 desafios conceituais abertos.",
        "Atenção: Este mapa consolida divergências teóricas em aberto, não uma solução.",
        "",
    ]
    nomes_curtos = {
        "cordas": "Cordas",
        "lacos": "Laços (LQG)",
        "seguranca_assintotica": "Seg. Assintótica",
        "triangulacao_causal": "CDT",
        "holografia": "Holografia",
        "teoria_efetiva": "EFT Efetiva",
    }
    for tema_id, tema in MAPA_LACUNAS.items():
        linhas.append(f"==== {tema_id.upper().replace('_', ' ')} ====")
        linhas.append(f"Desafio: {tema['pergunta_chave']}")
        for abord_id, diag in tema["diagnosticos"].items():
            rotulo = nomes_curtos.get(abord_id, abord_id)
            linhas.append(f"  * {rotulo}: {diag}")
        linhas.append("")
    return "\n".join(linhas)


def formatar_constantes_texto() -> str:
    """Exibe as constantes fundamentais auditadas."""
    linhas = [
        "[CONSTANTES FÍSICAS AUDITADAS] (CODATA 2018 / IAU 2015):",
        "",
    ]
    for k, v in TABELA_CONSTANTES.items():
        linhas.append(f"  * {v['nome']} ({v['simbolo']}):")
        linhas.append(f"    Valor: {v['valor']} {v['unidade']} (incerteza: {v['incerteza']})")
        linhas.append(f"    Expressão calculadora: {v['expressao_calculadora']}")
        linhas.append(f"    Fonte: {v['fonte']}")
    return "\n".join(linhas)


def formatar_calculos_texto() -> str:
    """Executa e exibe os cálculos de grandezas de Planck e Schwarzschild."""
    calc = calcular_grandezas_fundamentais()
    linhas = [
        "[CÁLCULOS NUMÉRICOS SEGUROS VIA CALCULATOR.PY]:",
        "Expressões com mantissa fatorada e potências de 10 sem alteração do módulo.",
        "",
    ]
    todos_validos = True
    for item in calc.values():
        valido = item["valido"]
        todos_validos = todos_validos and valido
        status_icone = "[OK]" if valido else "[ERRO]"
        linhas.append(f"{status_icone} {item['nome']}:")
        linhas.append(f"   Fórmula teórica: {item['formula']}")
        linhas.append(f"   Expressão avaliada: {item['expressao']}")
        if item["calculado"] is not None:
            linhas.append(f"   Valor calculado: {item['calculado']:.6e} {item['unidade']}")
            linhas.append(f"   Referência física: {item['referencia']:.6e} {item['unidade']}")
            dif = item["diferenca_percentual"]
            linhas.append(f"   Divergência: {dif:.4f}% (< 1.0% exigido)")
        else:
            linhas.append(f"   Erro: {item['erro']}")
        linhas.append(f"   Significado: {item['descricao']}")
        linhas.append("")

    if todos_validos:
        linhas.append("[OK] Todas as grandezas calculadas batem com as referências dentro de 1%.")
    else:
        linhas.append("[AVISO] Algumas grandezas divergiram da tolerância especificada.")
    return "\n".join(linhas)


def executar_comando_gravidade(argumento: str = "") -> str:
    """
    Ponto de entrada para o comando 'gravidade' no terminal do QUANTUM.
    Opções:
      - gravidade: lista de comandos e opções
      - gravidade mapa: matriz comparativa de lacunas
      - gravidade calcular: grandezas fundamentais calculadas com calculator.py
      - gravidade constantes: tabela de constantes auditadas
      - gravidade <abordagem>: ficha técnica detalhada da abordagem
    """
    arg = argumento.strip()
    if not arg or arg in {"ajuda", "-h", "--help"}:
        linhas = [
            "[ESTUDO DA GRAVIDADE (RG × MQ)] — QUANTUM (GRAV1)",
            "Habilidade 22: Estudo de problema aberto com mapa de lacunas.",
            "",
            "Uso:",
            "  gravidade mapa                 - Matriz comparativa das 6 abordagens diante das lacunas",
            "  gravidade calcular             - Grandezas fundamentais de Planck e Schwarzschild",
            "  gravidade constantes           - Tabela humana de constantes físicas CODATA/IAU",
            "  gravidade <nome_da_abordagem>  - Ficha técnica detalhada da abordagem",
            "",
            "Abordagens disponíveis:",
            "  * cordas               - Teoria das Cordas e Teoria-M",
            "  * lacos                - Gravidade Quântica em Laços (LQG)",
            "  * seguranca_assintotica - Segurança Assintótica da Gravidade",
            "  * triangulacao_causal  - Triangulação Dinâmica Causal (CDT)",
            "  * holografia           - Holografia e Correspondência AdS/CFT",
            "  * teoria_efetiva       - Teoria Efetiva de Campos da Gravidade (EFT)",
        ]
        return "\n".join(linhas)

    cmd = arg.lower()
    if cmd in {"mapa", "lacunas", "mapa_lacunas"}:
        return formatar_mapa_lacunas_texto()
    if cmd in {"calcular", "calculo", "calculos", "planck"}:
        return formatar_calculos_texto()
    if cmd in {"constantes", "tabela", "constante"}:
        return formatar_constantes_texto()

    ficha = obter_ficha(cmd)
    if ficha:
        return formatar_ficha_texto(cmd)

    return (
        f"[AVISO] Opção '{arg}' não reconhecida.\n"
        "Digite 'gravidade' para ver a lista de comandos e abordagens disponíveis."
    )
