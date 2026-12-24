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

T17 (calculadora científica): além de números e + - * / **, a lista fechada aceita
as funções de FUNCOES (sqrt, ln, log, log2, sin, cos, tan, exp, abs, rad; ângulos em
radianos) e as constantes de CONSTANTES, cada uma com a fonte. Nada além disso: sem
atributos, sem outros nomes, sem eval nem exec. Uma constante sozinha ("e", "c") não é
conta: quem decide isso é o orquestrador (ver Orchestrator._parece_expressao_matematica).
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


# Constantes aceitas pelo nome, cada uma com unidade e fonte. Valores copiados do CODATA 2018
# (https://physics.nist.gov/cuu/Constants/) e da definição do SI (2019). Esta tabela é própria:
# o gravidade.py importa o calculator.py, então o caminho contrário seria importação circular.
CONSTANTES = {
    "pi": {"nome": "pi", "valor": math.pi, "unidade": "", "fonte": "definição matemática"},
    "e": {"nome": "número de Euler", "valor": math.e, "unidade": "", "fonte": "definição matemática"},
    "c": {"nome": "velocidade da luz no vácuo", "valor": 299792458.0, "unidade": "m/s",
          "fonte": "CODATA 2018 / SI 2019 (exato)"},
    "G": {"nome": "constante gravitacional", "valor": 6.67430e-11, "unidade": "m^3 kg^-1 s^-2",
          "fonte": "CODATA 2018 (incerteza 0,00015e-11)"},
    "h": {"nome": "constante de Planck", "valor": 6.62607015e-34, "unidade": "J s",
          "fonte": "CODATA 2018 / SI 2019 (exato)"},
    "hbar": {"nome": "constante de Planck reduzida", "valor": 1.054571817e-34, "unidade": "J s",
             "fonte": "CODATA 2018 (h / 2 pi)"},
    "k_B": {"nome": "constante de Boltzmann", "valor": 1.380649e-23, "unidade": "J/K",
            "fonte": "CODATA 2018 / SI 2019 (exato)"},
    "N_A": {"nome": "constante de Avogadro", "valor": 6.02214076e23, "unidade": "1/mol",
            "fonte": "CODATA 2018 / SI 2019 (exato)"},
    "R": {"nome": "constante dos gases", "valor": 8.314462618, "unidade": "J mol^-1 K^-1",
          "fonte": "CODATA 2018 (exato: N_A * k_B)"},
    "q_e": {"nome": "carga elementar", "valor": 1.602176634e-19, "unidade": "C",
            "fonte": "CODATA 2018 / SI 2019 (exato)"},
    "m_e": {"nome": "massa do elétron", "valor": 9.1093837015e-31, "unidade": "kg",
            "fonte": "CODATA 2018 (incerteza 0,0000000028e-31)"},
    "g": {"nome": "gravidade padrão", "valor": 9.80665, "unidade": "m/s^2",
          "fonte": "CGPM 1901 (valor convencional, exato)"},
}


def _log_decimal(x):
    return math.log10(x)


# Funções de um argumento. Ângulos em radianos; rad(x) converte graus em radianos.
FUNCOES = {
    "sqrt": math.sqrt,
    "ln": math.log,
    "log": _log_decimal,
    "log2": math.log2,
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "exp": math.exp,
    "abs": abs,
    "rad": math.radians,
}

_PADRAO_NOME = re.compile(r"[A-Za-z_][A-Za-z_0-9]*")
_PADRAO_LITERAL_NAO_DECIMAL = re.compile(r"\b0[xXoObB]")


def fontes_das_constantes(texto):
    """Linhas "símbolo = valor unidade (fonte)" das constantes físicas usadas no texto."""
    linhas = []
    for nome in _PADRAO_NOME.findall(texto):
        info = CONSTANTES.get(nome)
        if info is None or info["fonte"] == "definição matemática":
            continue
        linha = f"{nome} = {info['valor']} {info['unidade']} ({info['nome']}; {info['fonte']})"
        if linha not in linhas:
            linhas.append(linha)
    return linhas


class _ErroDominioError(ValueError):
    pass


# Cerca de 3.000 dígitos decimais: abaixo do limite de conversão int -> str.
MAX_BITS_RESULTADO = 10_000


class _LimiteExponenciacaoError(OverflowError):
    pass


def _avaliar_no_ast(no):
    """
    Função recursiva que avalia APENAS os nós da Árvore Sintática Abstrata (AST) permitidos.
    Qualquer nó fora da lista de permissões levanta um ValueError, bloqueando a execução.
    """
    if isinstance(no, ast.Expression):
        return _avaliar_no_ast(no.body)
        
    elif isinstance(no, ast.Constant):
        # Permite apenas números reais (int e float). Bloqueia booleanos, strings, etc.
        if isinstance(no.value, (int, float)) and not isinstance(no.value, bool):
            return no.value
        raise ValueError("Nó bloqueado: Apenas números reais são permitidos.")
        
    elif isinstance(no, ast.BinOp):
        esquerdo = _avaliar_no_ast(no.left)
        direito = _avaliar_no_ast(no.right)
        operacao = type(no.op)
        
        if operacao not in OPERADORES_PERMITIDOS:
            raise ValueError(f"Operador binário não suportado: {operacao}")
            
        # Proteção contra exaustão de CPU/Memória (nega potências absurdamente grandes)
        if operacao == ast.Pow:
            if abs(esquerdo) > 10000 or abs(direito) > 100:
                raise _LimiteExponenciacaoError
                
        return OPERADORES_PERMITIDOS[operacao](esquerdo, direito)
        
    elif isinstance(no, ast.UnaryOp):
        operando = _avaliar_no_ast(no.operand)
        operacao = type(no.op)
        
        if operacao not in OPERADORES_PERMITIDOS:
            raise ValueError(f"Operador unário não suportado: {operacao}")
            
        return OPERADORES_PERMITIDOS[operacao](operando)
        
    elif isinstance(no, ast.Name):
        # Só as constantes da tabela; qualquer outro nome (variável, builtin) é bloqueado.
        if no.id in CONSTANTES:
            return CONSTANTES[no.id]["valor"]
        raise ValueError("Nó bloqueado: nome desconhecido.")

    elif isinstance(no, ast.Call):
        # Só funções da lista fechada, chamadas pelo nome, com 1 argumento posicional.
        if (
            not isinstance(no.func, ast.Name)
            or no.func.id not in FUNCOES
            or no.keywords
            or len(no.args) != 1
            or isinstance(no.args[0], ast.Starred)
        ):
            raise ValueError("Nó bloqueado: chamada não permitida.")
        argumento = _avaliar_no_ast(no.args[0])
        if isinstance(argumento, complex):
            raise ValueError("Nó bloqueado: argumento complexo.")
        try:
            return FUNCOES[no.func.id](argumento)
        except ValueError:
            raise _ErroDominioError(
                f"Erro: argumento fora do domínio da função {no.func.id}."
            )

    else:
        # Rejeita variáveis, atributos, listas, imports, etc.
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
    # Só permite números, letras e "_" (nomes de funções e constantes, checados depois pela
    # lista fechada), operadores básicos (+ - * / **), ponto, vírgula, parênteses e espaços.
    if not re.match(r'^[0-9A-Za-z_+\-*/().,\s]+$', texto):
        return False, None

    # Só decimais: 0x10, 0o7 e 0b1 não são contas.
    if _PADRAO_LITERAL_NAO_DECIMAL.search(texto):
        return False, None

    # Camada de Defesa 3: Parsing e Avaliação de AST (Lista Branca)
    try:
        arvore = ast.parse(texto, mode='eval')
        resultado = _avaliar_no_ast(arvore)
        
        # --- VALIDAÇÕES PÓS-CÁLCULO ---
        
        # 1. Bloqueia números complexos resultantes de operações como (-1) ** 0.5
        if isinstance(resultado, complex):
            return True, "Erro: A operação resultou em um número complexo, o que não é suportado."
            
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
        
    except _ErroDominioError as erro:
        return True, str(erro)

    except ValueError:
        # Algum nó não autorizado tentou ser executado ou um limite foi atingido
        return False, None
        
    except ZeroDivisionError:
        return True, "Erro: Divisão por zero."
        
    except _LimiteExponenciacaoError:
        return True, "Erro: Limite de exponenciação excedido."

    except OverflowError:
        return True, "Erro: resultado numérico fora dos limites suportados."
        
    except Exception:
        # Qualquer outro erro imprevisível
        return False, None