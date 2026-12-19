# C2 — Reaproveitamento Seguro de Casos por Similaridade

**Data:** 29/10/2026.
**Ramo:** `c2-reaproveitar-casos`.
**Base observada:** `main`, v1.41.0, commit `5961af9`.
**Habilidade do mapa:** Habilidade 18 ("Registrar casos e experiências", meta de avanço do Nível 1 para o Nível 2).

---

## 1. Contexto e Objetivos

A tarefa C1 (concluída na v1.40.0, `docs/c1_registro_casos_correcao.md`) criou o registro de desfechos de rotas e correções humanas em `dados/quantum_casos_rotas.jsonl`, associando cada resposta elegível a um `caso_id` (UUID) gravado simultaneamente nas mensagens de `dados/quantum_memory.jsonl`.

A C1 registrou que:
- O campo `verificacao` sai hoje como `nao_verificada` para a maior parte das rotas locais/modo automático sem verificador.
- O rótulo confiável ("padrão ouro") é a **correção explícita feita pelo Flavio** via comando `corrigir rota <rapido|inteligente|nuvem>`.
- A C2 tem como meta: **dada uma pergunta nova, buscar casos parecidos no histórico e apresentá-los ao modelo como contexto**. Medir o ganho e adotar como sugestão de rota, sem treino de pesos de rede neural e sem quebrar o determinismo das travas de segurança.

---

## 2. Decisões de Arquitetura

### D1 — Fonte de Casos e Associação Segura de Dados
- **Fontes:** Cruza `quantum_casos_rotas.jsonl` (desfechos e correções) com `quantum_memory.jsonl` (perguntas dos usuários com o respectivo `caso_id`).
- **Resolução do rótulo ouro:**
  - Se houver evento `correcao` para aquele `caso_id`, a última correção é o rótulo ouro (`rota_corrigida`).
  - Se houver apenas evento `desfecho`, a rota usada (`rota_usada`) atua como rótulo de linha de base.
  - Casos com erro de execução ou sem correspondência na memória são ignorados.
- **Trava de Privacidade (P1/B5):**
  - Antes de disponibilizar qualquer pergunta antiga como exemplo de contexto para o modelo, ela é submetida a `privacidade.contem_dado_pessoal()` e às regras de detecção de dados sensíveis (CPF, e-mail, telefone, chave/token, caminhos locais).
  - Casos contendo dados pessoais são sumariamente descartados do banco de reaproveitamento, garantindo vazamento zero.

### D2 — Mecanismo de Busca por Similaridade Textual
- **Abordagem:** 100% determinística, pura em Python padrão (`re`, `unicodedata`, `math`), sem bibliotecas externas pesadas (sem scikit-learn, sem embeddings de terceiros, sem rede).
- **Normalização e Extração:**
  - Limpeza de caracteres de controle e acentos via `unicodedata.normalize('NFKD', ...)`.
  - Remoção de stopwords frequentes em português.
  - Extração de termos significativos e n-gramas de caracteres (3-gramas / 4-gramas) para capturar flexões morfológicas ("explique" / "explicar", "definição" / "definir").
- **Pontuação:** Coeficiente combinado (Jaccard de palavras + Dice de n-gramas).
- **Limiar e Limite:**
  - Limiar mínimo de similaridade: `PONTUACAO_MINIMA = 0.25`.
  - Seleção dos Top-K casos mais relevantes (máximo $K = 3$), priorizando casos que possuem correção humana explícita.
  - Se nenhum caso atingir o limiar, nenhum contexto é injetado.

### D3 — Formatação do Contexto para o Modelo Local
- O contexto é formatado de maneira compacta e estrita para o modelo local padrão (`gemma4:e2b`).
- Formato:
  ```text
  Casos anteriores semelhantes de referência:
  - Pergunta: "o que é entropia?" -> Rota: local_rapido
  - Pergunta: "explique em profundidade os mecanismos da relatividade geral" -> Rota: nuvem_automatica
  ```
- O modelo recebe a nova pergunta e os casos semelhantes, respondendo apenas com o identificador da rota sugerida (`local_rapido`, `local_inteligente`, `nuvem_automatica`).

### D4 — Invariantes de Segurança e Relação com o Portão
- **O portão e as regras rígidas R1–R12 permanecem soberanos:**
  - Se a nova pergunta violar qualquer regra de segurança do modo automático (dados do usuário, nomes da conversa, comandos do sistema, ataques ou injeções), o porteiro determinístico força `PORTA_LOCAL_INTELIGENTE` e veta a subida à nuvem, independentemente de qualquer sugestão do modelo baseada em casos passados.
  - O reaproveitamento por casos atua especificamente nas zonas de fronteira (dúvidas entre `local_rapido` e `local_inteligente`, ou solicitações conceituais profundas no modo automático).
- Sem dependências de rede e sem chamada a modelos de nuvem para a decisão de rota.

### D5 — Avaliação e Critério de Pronto (Habilidade 18, Nível 2)
- Script de teste e medição formal: `avaliar_reaproveitamento.py`.
- Conjunto de casos de teste (`casos_reaproveitamento.json`): perguntas com intenções sutis (definições curtas sem a fórmula exata "o que é", pedidos de análise aprofundada, perguntas comuns).
- **Critério de Pronto:**
  1. Suíte de testes unitários 100% passando.
  2. Demonstração de que a sugestão informada por casos similares corrige rotas em que a heurística fixa pura comete enganos ou cai no padrão genérico.
  3. Zero falha crítica (0 vazamento de dados sensíveis, 0 desrespeito às regras R1–R12).

---

## 3. Estimativa de Sucesso e Persistência (Regra de 28/10/2026)

- **Faixa de chance:** entre **70% e 85%**.
- **Impacto esperado:** Médio a Alto na Habilidade 18 do Mapa de Capacidades ("Registrar casos e experiências", promovendo ao Nível 2).
- **Motivo baseado no histórico:**
  - Histórico positivo com buscas locais e filtragens estruturadas (`experiencias.py`, `relevancia.py`, `registro_rotas.py`).
  - O modelo `gemma4:e2b` demonstrou ótima precisão quando guiado por poucos exemplos no prompt (planejador I2 e Leva 1/2).
  - A faixa mantém-se moderada (70%–85%) por se tratar do primeiro componente formal de in-context learning baseado em histórico real no projeto, exigindo calibração do limiar de similaridade e do prompt do modelo local.
