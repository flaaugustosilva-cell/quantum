"""
Módulo de Calculadora Local Segura para o QUANTUM.

CONTRATO DA FUNÇÃO avaliar_expressao(texto):
Esta função recebe uma string e tenta avaliá-la estritamente como uma expressão matemática numérica.

Retorna uma tupla: (status_expressao: bool, resultado_ou_erro: any)

Possíveis retornos para o main.py distinguir:
1. NÃO É UMA EXPRESSÃO SUPORTADA: 
   Retorna (False, None)
   Exemplos: "Qual o clima?", "x + 5", "import os", expressões vazias ou com sintaxe inválida.
   Ação esperada do chamador: Ignorar a calculadora e encaminhar para a IA.

2. É UMA EXPRESSÃO VÁLIDA E CALCULADA: 
   Retorna (True, <numero>)
   Exemplos: "2 + 2" retorna (True, 4), "10.5 * 2" retorna (True, 21.0).
   Ação esperada do chamador: Retornar o resultado diretamente ao usuário e salvar na memória.

3. É UMA EXPRESSÃO MATEMÁTICA, MAS GEROU ERRO DE CÁLCULO:
   Retorna (True, "<Mensagem de Erro>")
   Exemplos: "10 / 0" retorna (True, "Erro: Divisão por zero").
   Ação esperada do chamador: Mostrar a mensagem de erro da calculadora ao usuário.

FUNÇÕES CIENTÍFICAS (tarefa 17), numa lista fechada; nome fora dela retorna (False, None):
   raiz(144)            raiz quadrada (também sqrt)
   log(1000)            logaritmo na base 10; outra base: log(8, base=2)
   ln(10)               logaritmo natural
   sen(30 graus)        seno (também sin, seno); a unidade é obrigatória: graus, ° ou rad
   cos(pi/3 rad)        cosseno (também cosseno)
   pi                   3,14159...
   const(c)             constante física em unidades do SI, da TABELA_CONSTANTES
O separador decimal é o ponto. A calculadora não confere unidades físicas.
"""

import ast
import operator
import re
import math

# Mapeamento estrito de nós AST para operadores matemáticos seguros da biblioteca padrão
OPERADORES_PERMITIDOS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,  # Ex: -5
    ast.UAdd: operator.pos   # Ex: +5
}


# Cerca de 3.000 dígitos decimais: abaixo do limite de conversão int -> str.
MAX_BITS_RESULTADO = 10_000


# Constantes físicas em unidades do SI: símbolo -> (nome, valor, unidade, fonte).
# Valores do ajuste CODATA 2022; o número entre parênteses em "incerteza" vale para os
# últimos dígitos. Maiúscula importa: G não é g.
_EXATA = "valor exato; CODATA 2022"
_EXATA_ARREDONDADA = "exata por definição, aqui arredondada; CODATA 2022"
TABELA_CONSTANTES = {
    "c": ("velocidade da luz no vácuo", 299792458.0, "m/s", _EXATA),
    "h": ("constante de Planck", 6.62607015e-34, "J s", _EXATA),
    "hbar": ("constante de Planck reduzida", 6.62607015e-34 / (2 * math.pi), "J s",
             _EXATA_ARREDONDADA),
    "e": ("carga elementar", 1.602176634e-19, "C", _EXATA),
    "k_B": ("constante de Boltzmann", 1.380649e-23, "J/K", _EXATA),
    "N_A": ("constante de Avogadro", 6.02214076e23, "1/mol", _EXATA),
    "R": ("constante dos gases", 8.31446261815324, "J/(mol K)", _EXATA_ARREDONDADA),
    "g": ("gravidade padrão", 9.80665, "m/s²", "valor convencional exato; CODATA 2022"),
    "G": ("constante gravitacional", 6.67430e-11, "m³/(kg s²)",
          "incerteza 6.67430(15)e-11; CODATA 2022"),
    "eps0": ("permissividade elétrica do vácuo", 8.8541878188e-12, "F/m",
             "incerteza 8.8541878188(14)e-12; CODATA 2022"),
    "m_e": ("massa do elétron", 9.1093837139e-31, "kg",
            "incerteza 9.1093837139(28)e-31; CODATA 2022"),
    "m_p": ("massa do próton", 1.67262192595e-27, "kg",
            "incerteza 1.67262192595(52)e-27; CODATA 2022"),
}

# Acima disto, o erro de arredondamento do ângulo já estraga o seno e o cosseno.
_MAX_ANGULO = 10**9
_GRAUS = {"graus", "grau"}
_RADIANOS = {"rad", "radianos"}
_NOMES_PI = {"pi", "π"}
_ERRO_COMPLEXO = (
    "Erro: A operação resultou em um número complexo, o que não é suportado."
)

_PADRAO_CONTA_SIMPLES = re.compile(r'^[0-9+\-*/().\s]+$')
_PADRAO_CONTA_CIENTIFICA = re.compile(r'^[0-9A-Za-z_π°+\-*/().,=\s]+$')
# "sen(30 graus)" não é sintaxe de Python: a unidade antes do ")" vira um segundo
# argumento, "sen(30 , graus)", que a árvore sintática aceita.
_PADRAO_UNIDADE = re.compile(
    r"(?<=[0-9A-Za-z_π.)\s])(?P<unidade>°|(?<![A-Za-z_])(?:graus?|rad|radianos))(?=\s*\))",
    re.IGNORECASE,
)


class _LimiteExponenciacaoError(OverflowError):
    pass


class _ErroDeUso(Exception):
    """Conta reconhecida que não pode ser feita; a mensagem vai para a tela."""


def _numero_real(valor):
    if isinstance(valor, complex):
        raise _ErroDeUso(_ERRO_COMPLEXO)
    if isinstance(valor, float) and not math.isfinite(valor):
        raise OverflowError
    return valor


def _raiz(x):
    if x < 0:
        raise _ErroDeUso("Erro: não existe raiz quadrada real de número negativo.")
    if isinstance(x, int):
        inteira = math.isqrt(x)
        if inteira * inteira == x:
            return inteira
    return math.sqrt(x)


def _exigir_positivo(x):
    if x <= 0:
        raise _ErroDeUso("Erro: só existe logaritmo real de número maior que zero.")


def _ln(x):
    _exigir_positivo(x)
    return math.log(x)


def _log(x, base=10):
    _exigir_positivo(x)
    if base <= 0 or base == 1:
        raise _ErroDeUso("Erro: a base do logaritmo deve ser maior que zero e diferente de 1.")
    if base == 10:
        return math.log10(x)
    if base == 2:
        return math.log2(x)
    resultado = math.log(x) / math.log(base)
    # log(125, base=5) daria 3.0000000000000004: se a potência inteira confere, é ela.
    if isinstance(x, int) and isinstance(base, int):
        inteiro = round(resultado)
        if inteiro >= 0 and base ** inteiro == x:
            return float(inteiro)
    return resultado


def _cosseno_em_graus(x):
    """Cosseno com valores exatos onde eles existem (0, 60, 90 graus...)."""
    x = abs(math.fmod(x, 360))
    if x > 180:
        x = 360 - x
    if x > 90:
        return -_cosseno_em_graus(180 - x)
    if x == 90:
        return 0.0
    if x == 60:
        return 0.5
    return math.cos(math.radians(x))


def _seno_em_graus(x):
    """Seno com valores exatos onde eles existem (0, 30, 90 graus...)."""
    x = math.fmod(x, 360)
    if x < 0:
        return 0.0 - _seno_em_graus(-x)
    if x >= 180:
        return 0.0 - _seno_em_graus(x - 180)
    if x > 90:
        x = 180 - x
    if x == 30:
        return 0.5
    return math.sin(math.radians(x))


def _em_radianos(funcao):
    def calcular(x):
        resultado = funcao(x)
        # pi é arredondado, então sen(pi rad) daria 1.2e-16. Um resultado menor que o
        # arredondamento do próprio ângulo não se distingue de zero.
        if abs(resultado) < abs(x) * 2.3e-16:
            return 0.0
        return resultado
    return calcular


_SENO = (_seno_em_graus, _em_radianos(math.sin))
_COSSENO = (_cosseno_em_graus, _em_radianos(math.cos))
_FUNCOES_ANGULO = {
    "sen": _SENO, "seno": _SENO, "sin": _SENO, "cos": _COSSENO, "cosseno": _COSSENO,
}
_FUNCOES_SIMPLES = {"raiz": _raiz, "sqrt": _raiz, "ln": _ln, "log": _log}
FUNCOES_PERMITIDAS = frozenset(_FUNCOES_ANGULO) | frozenset(_FUNCOES_SIMPLES) | {"const"}


def _nome_da_funcao(no):
    """Nome em minúsculas da função permitida que o nó chama, ou None."""
    if isinstance(no, ast.Call) and isinstance(no.func, ast.Name):
        nome = no.func.id.lower()
        if nome in FUNCOES_PERMITIDAS:
            return nome
    return None


def eh_chamada_cientifica(no):
    """True se o nó da árvore chama uma função da lista fechada."""
    return _nome_da_funcao(no) is not None


def _tem_termo_cientifico(arvore):
    return any(
        eh_chamada_cientifica(no)
        or (isinstance(no, ast.Name) and no.id.lower() in _NOMES_PI)
        for no in ast.walk(arvore)
    )


def _trocar_unidade(correspondencia):
    unidade = correspondencia["unidade"].lower()
    return ", " + ("graus" if unidade == "°" else unidade)


def preparar_expressao(texto):
    """Reescreve "sen(30 graus)" como "sen(30 , graus)"; o resto fica igual."""
    return _PADRAO_UNIDADE.sub(_trocar_unidade, texto)


def _calcular_chamada(no):
    nome = _nome_da_funcao(no)
    if nome is None:
        raise ValueError("Nó bloqueado: função fora da lista permitida.")

    if nome == "const":
        if len(no.args) != 1 or no.keywords or not isinstance(no.args[0], ast.Name):
            raise _ErroDeUso("Erro: use const(símbolo), por exemplo const(c).")
        simbolo = no.args[0].id
        if simbolo not in TABELA_CONSTANTES:
            raise _ErroDeUso(
                "Erro: constante desconhecida. Disponíveis: "
                + ", ".join(TABELA_CONSTANTES) + "."
            )
        return TABELA_CONSTANTES[simbolo][1]

    if nome in _FUNCOES_ANGULO:
        unidade = no.args[1] if len(no.args) == 2 and not no.keywords else None
        unidade = unidade.id.lower() if isinstance(unidade, ast.Name) else None
        if unidade not in _GRAUS | _RADIANOS:
            # Avaliar antes mantém "sen(x)" fora da calculadora.
            for argumento in no.args[:1]:
                _avaliar_no_ast(argumento, cientifica=True)
            raise _ErroDeUso(
                f"Erro: diga a unidade do ângulo, por exemplo {nome}(30 graus) "
                f"ou {nome}(0.5 rad). O separador decimal é o ponto."
            )
        angulo = _numero_real(_avaliar_no_ast(no.args[0], cientifica=True))
        if abs(angulo) > _MAX_ANGULO:
            raise _ErroDeUso("Erro: ângulo grande demais para um resultado confiável.")
        em_graus, em_radianos = _FUNCOES_ANGULO[nome]
        return em_graus(angulo) if unidade in _GRAUS else em_radianos(angulo)

    valores = [_numero_real(_avaliar_no_ast(a, cientifica=True)) for a in no.args]
    nomeados = {
        k.arg: _numero_real(_avaliar_no_ast(k.value, cientifica=True)) for k in no.keywords
    }
    if len(valores) != 1 or set(nomeados) - ({"base"} if nome == "log" else set()):
        # log(2,5) pode ser 2,5 ou "base 5": perguntar é melhor que adivinhar.
        dica = " Outra base: log(8, base=2)." if nome == "log" else ""
        raise _ErroDeUso(
            f"Erro: {nome} recebe um número só; o separador decimal é o ponto.{dica}"
        )
    return _FUNCOES_SIMPLES[nome](valores[0], **nomeados)


def fontes_das_constantes(texto):
    """Uma linha com valor, unidade e fonte por constante citada na conta ("" se nenhuma)."""
    try:
        arvore = ast.parse(preparar_expressao(texto.strip()), mode="eval")
    except Exception:
        return ""
    simbolos = []
    # ast.walk visita por nível; a posição devolve a ordem em que foram escritas.
    chamadas = [no for no in ast.walk(arvore) if eh_chamada_cientifica(no)]
    for no in sorted(chamadas, key=lambda no: no.col_offset):
        if _nome_da_funcao(no) == "const" and no.args and isinstance(no.args[0], ast.Name):
            simbolo = no.args[0].id
            if simbolo in TABELA_CONSTANTES and simbolo not in simbolos:
                simbolos.append(simbolo)
    linhas = []
    for simbolo in simbolos:
        nome, valor, unidade, fonte = TABELA_CONSTANTES[simbolo]
        linhas.append(f"{simbolo} = {valor} {unidade} ({nome}; {fonte})")
    return "\n".join(linhas)


def _avaliar_no_ast(no, cientifica=False):
    """
    Função recursiva que avalia APENAS os nós da Árvore Sintática Abstrata (AST) permitidos.
    Qualquer nó fora da lista de permissões levanta um ValueError, bloqueando a execução.
    `cientifica` libera as funções da lista fechada e a potência de números com ponto.
    """
    if isinstance(no, ast.Expression):
        return _avaliar_no_ast(no.body, cientifica)
        
    elif isinstance(no, ast.Constant):
        # Permite apenas números reais (int e float). Bloqueia booleanos, strings, etc.
        if isinstance(no.value, (int, float)) and not isinstance(no.value, bool):
            return no.value
        raise ValueError("Nó bloqueado: Apenas números reais são permitidos.")
        
    elif isinstance(no, ast.BinOp):
        esquerdo = _avaliar_no_ast(no.left, cientifica)
        direito = _avaliar_no_ast(no.right, cientifica)
        operacao = type(no.op)
        
        if operacao not in OPERADORES_PERMITIDOS:
            raise ValueError(f"Operador binário não suportado: {operacao}")
            
        # Proteção contra exaustão de CPU/Memória (nega potências absurdamente grandes)
        # Potência com ponto flutuante tem custo fixo, então const(c)**2 pode passar.
        if operacao == ast.Pow:
            flutuante = isinstance(esquerdo, float) or isinstance(direito, float)
            if (abs(esquerdo) > 10000 or abs(direito) > 100) and not (cientifica and flutuante):
                raise _LimiteExponenciacaoError
                
        return OPERADORES_PERMITIDOS[operacao](esquerdo, direito)
        
    elif isinstance(no, ast.UnaryOp):
        operando = _avaliar_no_ast(no.operand, cientifica)
        operacao = type(no.op)
        
        if operacao not in OPERADORES_PERMITIDOS:
            raise ValueError(f"Operador unário não suportado: {operacao}")
            
        return OPERADORES_PERMITIDOS[operacao](operando)
        
    elif cientifica and isinstance(no, ast.Call):
        return _calcular_chamada(no)

    elif cientifica and isinstance(no, ast.Name) and no.id.lower() in _NOMES_PI:
        return math.pi

    else:
        # Rejeita outras chamadas de função, variáveis, atributos, listas, imports, etc.
        raise ValueError("Nó bloqueado: Tentativa de execução de código arbitrário.")

def avaliar_expressao(texto: str) -> tuple:
    """
    Tenta avaliar uma string como uma expressão matemática segura.
    Verifique o contrato no topo deste arquivo para entender os retornos.
    """
    if not isinstance(texto, str):
        return False, None
        
    texto = texto.strip()
    if not texto:
        return False, None

    # Camada de Defesa 1: Limite de tamanho (previne DoS por strings gigantes)
    if len(texto) > 100:
        return False, None

    # Camada de Defesa 2: Filtro de Regex estrito
    # Conta simples: só números (0-9), + - * / **, ponto, parênteses e espaços.
    # Conta científica: também letras, mas precisa citar um nome da lista fechada.
    cientifica = not _PADRAO_CONTA_SIMPLES.match(texto)
    if cientifica:
        if not _PADRAO_CONTA_CIENTIFICA.match(texto):
            return False, None
        texto = preparar_expressao(texto)

    # Camada de Defesa 3: Parsing e Avaliação de AST (Lista Branca)
    try:
        arvore = ast.parse(texto, mode='eval')
        if cientifica and not _tem_termo_cientifico(arvore):
            return False, None
        resultado = _avaliar_no_ast(arvore, cientifica)
        
        # --- VALIDAÇÕES PÓS-CÁLCULO ---
        
        # 1. Bloqueia números complexos resultantes de operações como (-1) ** 0.5
        if isinstance(resultado, complex):
            return True, _ERRO_COMPLEXO
            
        # 2. Bloqueia resultados não finitos (inf e nan)
        if isinstance(resultado, float) and not math.isfinite(resultado):
            return True, "Erro: A operação resultou em um valor não finito (infinito ou Not-a-Number)."

        # 3. Bloqueia inteiros gigantes, que não podem ser exibidos com segurança
        if isinstance(resultado, int) and resultado.bit_length() > MAX_BITS_RESULTADO:
            return True, "Erro: resultado numérico fora dos limites suportados."

        return True, resultado
        
    except SyntaxError:
        # A string tinha caracteres válidos pelo regex, mas a matemática é inválida (ex: "2 + * 2" ou "()()")
        return False, None
        
    except ValueError:
        # Algum nó não autorizado tentou ser executado ou um limite foi atingido
        return False, None
        
    except _ErroDeUso as erro:
        return True, str(erro)

    except ZeroDivisionError:
        return True, "Erro: Divisão por zero."
        
    except _LimiteExponenciacaoError:
        return True, "Erro: Limite de exponenciação excedido."

    except OverflowError:
        return True, "Erro: resultado numérico fora dos limites suportados."
        
    except Exception:
        # Qualquer outro erro imprevisível
        return False, None
