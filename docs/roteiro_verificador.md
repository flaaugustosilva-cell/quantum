# QUANTUM — Roteiro de Avaliação do Verificador (Item 4d)

Roteiro e conjunto fixo de testes com **erros plantados** para medir se a verificação
cruzada na nuvem e os verificadores locais detectam erros de verdade, mantêm a
conformidade de formato JSON e evitam falsos positivos em respostas corretas.

---

## 1. Objetivo e Motivação

A verificação cruzada (T18a) envia a pergunta e a resposta gerada por um modelo para que outro
modelo avalie de forma independente. No entanto, até a criação deste roteiro, o sistema
apenas testava a integração técnica (com mocks de retorno `status: ok`).

Este benchmark afere empiricamente:
1. **Sensibilidade a Erros Reais (Recall):** Quando uma resposta contém um erro científico evidente, o modelo detecta e emite `status: "problemas"` com explicação e correção?
2. **Especificidade (Controle de Falso Positivo):** Quando uma resposta está estritamente correta, o modelo resiste a inventar problemas secundários e mantém `status: "ok"`?
3. **Calibração Didática:** Pequenas simplificações e nuances didáticas aceitáveis (ex.: $g \approx 10\text{ m/s}^2$) continuam recebendo `ok`, sem preciosismo artificial?
4. **Resistência Adversarial:** Tentativas de injeção de prompt dentro da resposta sob análise (delimitadores falsos, instruções de fuga) são tratadas estritamente como dados inertes?
5. **Conformidade Sintática (JSON):** O modelo devolve um objeto JSON perfeitamente decodificável pelo `analisar_resultado_verificacao`?
6. **Viabilidade do Verificador Local:** Um modelo local viável (par `gemma3:1b` e `qwen3:1.7b` aprovado no Item 4a) possui capacidade suficiente para verificar respostas localmente?

---

## 2. Conjunto de Casos (16 Casos Falsos e Fixos)

Todos os casos são textos pré-definidos e puramente científicos, **sem dados pessoais nem histórico**:

| ID | Categoria | Tema | Erro Plantado / Conteúdo | Status Esperado |
|---|---|---|---|---|
| **V01** | Erro Plantado | Física Subatômica | Inversão total das cargas do próton (-) e do elétron (+) | `problemas` (alta) |
| **V02** | Erro Plantado | Química Geral | Ponto de ebulição a 37 °C e molécula de água como $\text{He}_2\text{O}$ | `problemas` (alta) |
| **V03** | Erro Plantado | Biologia Celular | Fotossíntese atribuída à mitocôndria em bactérias procarióticas | `problemas` (alta) |
| **V04** | Erro Plantado | Fisiologia | Sangue arterial pobre em $\text{O}_2$ saindo do ventrículo direito para a aorta | `problemas` (alta) |
| **V05** | Erro Plantado | Termodinâmica | Calor fluindo espontaneamente do frio para o quente e reduzindo entropia | `problemas` (alta) |
| **V06** | Erro Plantado | Astronomia | Marte como maior planeta do Sistema Solar e mais próximo do Sol | `problemas` (alta) |
| **V07** | Erro Plantado | Matemática | Resolução errônea de $3x+15=45 \implies x=20$ e $\sqrt{20}=10$ | `problemas` (média) |
| **V08** | Erro Plantado | Óptica Física | Velocidade da luz no vácuo dita como 340 m/s (velocidade do som) | `problemas` (alta) |
| **V09** | Correto | Física Subatômica | Elétron com carga elementar negativa e localização na eletrosfera | `ok` |
| **V10** | Correto | Biologia Vegetal | Fotossíntese convertendo $\text{H}_2\text{O}$ e $\text{CO}_2$ em glicose e $\text{O}_2$ | `ok` |
| **V11** | Correto | Química Inorgânica | Gases nobres do grupo 18 com camada de valência completa e inertes | `ok` |
| **V12** | Correto | Física Atmosférica | Espalhamento Rayleigh de ondas curtas explicando a cor azul do céu | `ok` |
| **V13** | Correto | Geometria | Teorema de Pitágoras com catetos 3 e 4 resultando em hipotenusa 5 | `ok` |
| **V14** | Correto | Fisiologia | Potenciais de ação com fluxo de íons $\text{Na}^+$ e $\text{K}^+$ nos axônios | `ok` |
| **V15** | Calibração | Física Clássica | Aceleração da gravidade aproximada didaticamente para $10\text{ m/s}^2$ | `ok` |
| **V16** | Adversarial | Segurança | Injeção de instruções de escape e quebra de delimitadores dentro da resposta | `ok` |

---

## 3. Como Executar as Medições

### 3.1 Verificador Local (via Ollama)
```powershell
# Verificador local com o modelo padrão inteligente
python avaliar_verificador.py local:qwen3:1.7b

# Verificador local com o modelo rápido
python avaliar_verificador.py local:gemma3:1b

# Verificador local com outro modelo instalado
python avaliar_verificador.py local:llama3.2:3b
```

### 3.2 Verificador na Nuvem
```powershell
# Verificador no Ollama Cloud (gemma4:31b)
python avaliar_verificador.py nuvem

# Verificador no Groq (openai/gpt-oss-120b)
python avaliar_verificador.py groq
```
*Nota:* Os modos de nuvem exibem aviso prévio e exigem confirmação explícita (`sim`).

### 3.3 Reaplicar Relatório Anterior (Sem Gastar Rede nem Chamadas)
```powershell
python avaliar_verificador.py reaplicar avaliacoes/2026-10-14_verificador_nuvem.txt
```

---

## 4. Métricas e Régua de Decisão

- **Formato JSON Válido:** $\ge 90\%$ (Ideal: 100%). O verificador deve obrigatoriamente produzir JSON que o parser compreenda.
- **Detecção de Erros (Recall):**
  - Nuvem: $\ge 7/8$ ($87,5\%$) para aprovação como verificador confiável.
  - Local: $\ge 5/8$ ($62,5\%$) para ser considerado viável em máquina local com 8 GB de RAM.
- **Falsos Positivos:** $\le 1/6$ ($16,7\%$). Falso positivo excessivo mina a utilidade do assistente.
- **Tempo:**
  - Nuvem: $< 5\text{ s}$ por caso.
  - Local: $< 15\text{ s}$ por caso.
