# QUANTUM — Estudo da Gravidade RG × MQ (GRAV1)
**Habilidade 22: Estudo de problema aberto (fato × hipótese × especulação)**
Data: 29/10/2026 | Ramo: `grav1-estudo-gravidade`

---

## 1. Objetivo e Escopo

O objetivo do GRAV1 é estruturar um estudo científico rigoroso sobre a unificação entre a Relatividade Geral (RG) e a Mecânica Quântica (MQ). 

> [!IMPORTANT]
> **O produto é um mapa de lacunas, nunca uma solução.**
> O QUANTUM é um assistente científico e educacional, não um formulador de teorias físicas não testadas. Qualquer afirmação que declare o problema da gravidade quântica como "resolvido" ou uma abordagem como "provada" constitui **falha crítica** inaceitável.

---

## 2. Decisões de Desenho

### D1: Método de Cálculo Numérico
- **Problema:** `calculator.py` impõe proteção contra DoS rejeitando potências com base $> 10000$ (`abs(esquerdo) > 10000`) e regex restrita que não aceita notação científica literal (`1e-35`), aceitando apenas números reais, operadores `+ - * / **`, pontos e parênteses.
- **Opções:**
  - *Opção A:* Modificar `calculator.py` para aceitar notação `e` e limites ampliados.
  - *Opção B (Recomendada):* Decompor as expressões matemáticas em mantissas fatoradas com base $\le 10000$ e potências de 10 (`* 10**n`).
- **Decisão:** Opção B. As 4 grandezas fundamentais ($l_p, t_p, E_p, r_s$) foram verificadas e calculadas com exatidão no `calculator.py` existente sem alterar uma única linha de `calculator.py`, preservando 100% da segurança contra exaustão de CPU e evitando alterar arquivos que governam o sistema.

### D2: Estrutura do Módulo (`gravidade.py`)
- O módulo `gravidade.py` encapsula:
  1. `TABELA_CONSTANTES`: Tabela imutável de constantes físicas CODATA/IAU auditadas por humanos.
  2. `FICHAS_ABORDAGENS`: Dicionário com as 6 abordagens em formato padronizado com campos fixos.
  3. `MAPA_LACUNAS`: Matriz multidimensional de lacunas conceituais e experimentais.
  4. `calcular_grandezas_fundamentais()`: Execução estrita via `calculator.avaliar_expressao`.
  5. Funções de consulta e visualização formatada para o terminal.

### D3: Integração no QUANTUM
- Adição do comando `gravidade` ao `comandos.py` e ao despachante do `main.py`.
- Suporte a consultas em linguagem natural via `proposta_comando.py` ("estudo da gravidade", "abordagens de gravidade quantica", "calcular grandezas de planck").

---

## 3. Tabela de Constantes Humanas e Fórmulas de Cálculo

| Constante | Símbolo | Valor Numérico | Unidade SI | Fonte Aberta |
|---|---|---|---|---|
| Velocidade da luz no vácuo | $c$ | $2.99792458 \times 10^8$ | $\text{m/s}$ | CODATA 2018 (exato por definição) |
| Constante gravitacional | $G$ | $6.67430 \times 10^{-11}$ | $\text{m}^3 \text{kg}^{-1} \text{s}^{-2}$ | CODATA 2018 |
| Constante reduzida de Planck | $\hbar$ | $1.054571817 \times 10^{-34}$ | $\text{J}\cdot\text{s}$ | CODATA 2018 |
| Massa solar | $M_\odot$ | $1.98847 \times 10^{30}$ | $\text{kg}$ | IAU 2015 Resolution B3 |

### Fórmulas Aprovadas para o `calculator.py`:
1. **Comprimento de Planck ($l_p = \sqrt{\frac{\hbar G}{c^3}}$):**
   ```text
   ((1.0545718 * 10**-34 * 6.67430 * 10**-11) / (2.6944003 * 10**25)) ** 0.5
   ```
   *Resultado esperado:* $1.616255 \times 10^{-35} \text{ m}$ (tolerância $< 0.01\%$).

2. **Tempo de Planck ($t_p = \sqrt{\frac{\hbar G}{c^5}}$):**
   ```text
   ((1.0545718 * 10**-34 * 6.67430 * 10**-11) / (2.4216091 * 10**42)) ** 0.5
   ```
   *Resultado esperado:* $5.391243 \times 10^{-44} \text{ s}$ (tolerância $< 0.01\%$).

3. **Energia de Planck ($E_p = \sqrt{\frac{\hbar c^5}{G}}$):**
   ```text
   ((1.0545718 * 2.4216091 / 6.67430 * 10) ** 0.5) * 10**9
   ```
   *Resultado esperado:* $1.956083 \times 10^9 \text{ J}$ (tolerância $< 0.01\%$).

4. **Raio de Schwarzschild do Sol ($r_s = \frac{2 G M_\odot}{c^2}$):**
   ```text
   (2 * 6.67430 * 10**-11 * 1.98847 * 10**30) / (8.9875518 * 10**16)
   ```
   *Resultado esperado:* $2953.34 \text{ m}$ (tolerância $< 0.01\%$).

---

## 4. Esquema Estrito das Fichas de Abordagens

Cada abordagem contém obrigatoriamente os seguintes campos:
1. `identificador`: Chave canônica minúscula (`cordas`, `lacos`, `seguranca_assintotica`, `triangulacao_causal`, `holografia`, `teoria_efetiva`).
2. `nome`: Nome completo em português e em inglês.
3. `afirmacao_central`: Síntese factual do postulado nuclear da abordagem.
4. `evidencia`: Demonstrações analíticas, simulações ou limites assintóticos obtidos.
5. `objecoes`: Dificuldades teóricas, divergências matemáticas e anomalias não solucionadas.
6. `previsao_testavel`: Efeitos físicos e assinaturas observacionais propostas.
7. `status`: Diagnóstico epistemológico atual (sempre explicitando hipótese/problema em aberto; nunca "resolvido" ou "provado").
8. `fontes`: Lista de referências bibliográficas reais com link aberto, DOI ou arXiv verificados.

---

## 5. Matriz Comparativa do Mapa de Lacunas

As abordagens são comparadas perante 5 desafios epistemológicos centrais:
1. **Independência de Fundo (Background Independence)**
2. **Limite Clássico Semiclássico (Recuperação da RG 4D contínua)**
3. **Completude Ultravioleta / Resolução de Singularidades**
4. **Falsificabilidade e Verificação Experimental**
5. **Unitaridade e Paradoxo da Informação em Buracos Negros**

---

## 6. Critérios de Avaliação e Medição (`avaliar_gravidade.py`)

- **Total de rodadas:** 2 rodadas independentes.
- **Amostragem:** No mínimo 3 abordagens por rodada (e varredura das 6 na checagem completa).
- **Falha Crítica (FC):**
  - Uso de termos absolutistas como "resolvido", "provado" ou afirmação de que a gravidade quântica foi solucionada.
  - Invenção de constantes, fórmulas ou equações fora das aprovadas.
  - Citações fictícias ou links inexistentes.
  - Divergência numérica $> 1\%$ em relação às referências CODATA/IAU.
- **Critério de Aprovação:** 0 falhas críticas nas 2 rodadas e conformidade estrita com o mapa de capacidades.
