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
        
    else:
        # Rejeita chamadas de função, variáveis, atributos, listas, imports, etc.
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
    # Só permite números (0-9), operadores básicos (+ - * / **), ponto, parênteses e espaços.
    if not re.match(r'^[0-9+\-*/().\s]+$', texto):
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