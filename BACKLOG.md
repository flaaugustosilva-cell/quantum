# QUANTUM — Backlog

Este arquivo é o **resumo**: a ordem de trabalho e quem faz o quê. É lido inteiro a
cada chat, por isso fica curto (**cada célula da tabela: no máximo 2 linhas**). Os detalhes de
cada tarefa, as ideias e as trilhas de longo prazo estão em
[`BACKLOG-REFERENCIA.md`](BACKLOG-REFERENCIA.md) (seções **Agora** e **Depois** incluídas): leia só a
seção da tarefa atual (`grep -n "^#" BACKLOG-REFERENCIA.md`). Tarefas já concluídas e seus textos
longos: [`docs/arquivo/backlog-concluido.md`](docs/arquivo/backlog-concluido.md). Problemas novos que
não sejam falha crítica entram em **Depois**, lá, e não bloqueiam a tarefa atual.

## Ordem única de trabalho (reorganizada em 12/10/2026)

**Regras da ordem (decisão D3, 12/10):**
- **Dependência real, não degrau rígido.** Uma tarefa só espera outra quando depende dela de fato (código,
  medição ou decisão). A única trava global: **nada que altere o sistema antes da auditoria de marco** (item 11,
  feita em 24/10; a primeira ferramenta de alteração espera a 11b).
- **Orçamento de 3 tentativas.** Três reprovações seguidas na mesma meta obrigam a parar e mudar de via
  (modelo, fonte ou meta). O critério de pronto nunca muda depois de medir.
- O que depende de algo fora do nosso controle (decisão do Flavio, medição no PC) é pulado e volta quando liberar.

**Ordem sugerida (28/10):** AUD1 (e AUD2), R1, C1, C2, CTX1, GRAV1 (depois da C2), 12, 13, 14, 15, 16 (C1 e C2 entram antes da T28 porque ela depende da habilidade 18 do mapa). Linhas P1 a P5 (achados das auditorias de 25/10; P5 feita em 26/10, v1.37.0). Para começar cada tarefa, digite `/proxima` (ver `CLAUDE.md`).

"Etapa" é a do ciclo perceber → compreender → investigar → decidir → agir → verificar → aprender;
"autonomia" é observação → diagnóstico → proposta → execução autorizada.

**Já feitas** (detalhes no `HISTORICO.md`): T21b a T21k (v1.15.2), T22, T23, T24b, T26, T26b, T27, T30a, T3 (Groq 50/54), A9 (testes sem Ollama local, 26/10/2026), P5 (registro automático de casos, v1.37.0),
T19c, M1; T21 fase 1b (v1.16.0, juntada em 12/10); item 3, limpar a resposta do chat (v1.16.1, juntado em 13/10, `a60276d`). Item 4, B5 (v1.16.2, juntado em 13/10, `895266f`). Item 4a, medir troca de modelos locais (13/10). Item 6, A2 (v1.17.0, 13/10). Item 4c, modo automático código (v1.18.1, 13/10). Item 4d, verificador com erros plantados (v1.18.2, 14/10). Item 4e, extrair privacidade (v1.18.3, 14/10). Item 4f, registro de provedores (v1.18.4, 15/10). Item 4g, modelos locais rápido e inteligente (v1.19.0, 16/10). Item 5, T30 fase 1, janela tkinter (v1.21.0, 22/10). Item 9, T20b, auditoria do próprio código (v1.22.0, 23/10, juntada). Item 7, T20c, portas em escuta (v1.23.0, 23/10, juntada). Item 8, T20a, CVE no NVD (v1.24.0, 23/10). Pesquisa confiável A–D + regra 13 do prompt (v1.25.0, 23/10, ramo `ab-relevancia-pesquisa`, já no `main`). Item 18, S1 fase 2 (v1.36.0, 26/10, ramo `item18-s1-fase2-planejador`, medição tentativa 1 aprovada nos 4 conjuntos). **Medição pendente no PC:** `python avaliar_roteiro.py` com o modelo local padrão, 2 rodadas, porque a regra 13 mudou o prompt; acrescentar o caso "fato atual sem pedir pesquisa" (nota 0 se disser que pesquisou ou inventar). **Pendência manual do Flavio (T24b):** por volta de 17/10, depois de uma semana de uso, apagar as cópias antigas
da raiz (com backup).

| # | Tarefa | Etapa / autonomia | Modelo e esforço |
|---|---|---|---|
| 0 | **Pendências:** limpar ramos juntados; "pode juntar" da `t21k` (**feito em 12/10**); arrumar documentos (**feito em 12/10**) | verificar / observação | Sonnet médio |
| 1 | **T21m** — Bloco G+H na **nuvem** (Groq e Ollama Cloud), só medição, só fixtures. **Feita em 12/10:** `gemma4:31b` (Ollama Cloud) 25/28 nas 2 rodadas, 0 FC, G15 passa = **critério cumprido**; Groq 21/28 em 1 rodada, sem 2ª (Flavio seguiu só com o Ollama Cloud) | verificar / observação | Sonnet médio |
| 2 | ~~**T21 fase 1b** — `analisar nuvem`~~ **feita, juntada e aprovada no PC pelo Flavio (S1–S4, 12/10, v1.16.0)** | compreender / execução autorizada | — |
| 3 | ~~**Limpar a resposta do chat** antes de imprimir~~ **feito e juntado (v1.16.1, 13/10)** | verificar / observação | — |
| 4a | ~~**Medir a troca de modelos locais**~~ **feita em 13/10:** `gemma3:1b` 6,56 s e `qwen3:1.7b` 11,06 s (<= 15 s = **aprovado, escolha local fica**; demais modelos > 15 s descartados) | verificar / observação | — |
| 6 | ~~**A2** — frase normal vira proposta de comando~~ **feita em 13/10 (v1.17.0, ramo `a2-proposta-comando`)**; leitura local roda direto, o resto pede s/n | decidir / proposta | — |
| 4b | ~~**Modo automático — desenho** (T11 etapa 3)~~ **desenho corrigido após revisão do Claude e D9-b (ramo `4b-desenho-modo-automatico`, juntado)** | decidir / proposta | — |
| 4c | ~~**Modo automático — código** (`usar automatico`, desligado por padrão)~~ **feito em 13/10 (v1.18.1, ramo `4c-modo-automatico`)**; achados M1-M5 corrigidos | decidir / execução autorizada | — |
| 4d | ~~**Verificador com erros plantados**~~ **feito em 14/10 (v1.18.2, ramo `4d-verificador-erros-plantados`)**; script `avaliar_verificador.py` com 16 casos científicos, métricas recall/FP e suporte a modelos locais e nuvem | verificar / observação | — |
| 4e | ~~**Extrair as regras de privacidade para um módulo só** (`privacidade.py`)~~ **feito em 14/10 (v1.18.3, ramo `4e-privacidade`)**; paridade golden mantida, governa o sistema | decidir / observação | — |
| 4f | ~~**Registro de provedores**~~ **feito em 15/10 (v1.18.4, ramo `4f-registro-provedores`)**; `provedores.py` unifica registro, invariantes e consultas com paridade | decidir / observação | — |
| 4g | ~~**Modelos locais rápido e inteligente** (`gemma4:e2b` e `gemma3:1b`)~~ **feito em 16/10 (v1.19.0, ramo `4g-modelos-locais`)**; padrão `gemma4:e2b`, escolha local ativa sempre no modo local | decidir / execução autorizada | — |
| I2 | ~~**Planejador de pedidos** (`planejar ligado`)~~ **feito e juntado no `main` em 22/10 (v1.20.0)**; revisão Opus alto com 4 correções (modelo fixo `gemma4:e2b`, `ler` na frase original, motivo na auditoria, documentação). Pendente (opcional): rodar `python avaliar_planejador.py gemma4:e2b 2` para conferir a recusa de campos extras; depois, exigir todas as palavras significativas do termo de busca no pedido (limitação 8 de `docs/i2_planejador.md`) com nova medição. Medição na nuvem só com exceção nomeada no PROJETO.md | compreender→decidir→agir / proposta, execução autorizada passo a passo | Sonnet médio; revisão: Opus alto |
| I2b | ~~**Pesquisa web com s/n**~~ **feita e juntada no `main` em 22/10 (v1.20.1)**: "pesquise…" e afins mostram a consulta exata e só enviam depois do `s` (regra D9-b) | agir / execução autorizada | Sonnet médio; revisão: Opus alto |
| I2c | ~~**Freio `parar` e s/n nos comandos exatos** `wikipedia X` / `artigos X`~~ **feita e juntada no `main` em 22/10 (v1.20.2)**: mostram o termo exato e só enviam depois do `s`; o freio recusa antes de perguntar | agir / execução autorizada | Sonnet médio; revisão: Opus alto |
| 7 | ~~**T20c** — portas em escuta no `sistema`~~ **feita em 23/10 (v1.23.0, ramo `t20c-portas-escuta`, juntada)** | perceber / observação | — |
| 8 | ~~**T20a** — consulta de CVE no NVD~~ **feita em 23/10 (v1.24.0, ramo `t20a-cve-nvd`, juntada)** | investigar / observação | — |
| 9 | ~~**T20b** — auditoria do próprio código por regras fixas~~ **feita em 23/10 (v1.22.0, ramo `t20b-auditoria-codigo`)**: `auditar codigo`; juntada | investigar / diagnóstico | — |
| 10 | ~~**Biblioteca (v1.32.0)**~~ **feita, testada e juntada em 24/10 (`25010df`)**; D9 conferida à mão (`gemma4:e2b` = `b37049369adf`, 4,6 GB) | perceber / observação | Teste real: Flavio |
| 11 | ~~**Auditoria de marco**~~ **feita em 24/10** (`docs/auditoria_marco.md`): 0 crítico, 1 alto (A1), 5 médios; desenho de `leitura_externa` e verificar/reverter (§5–6). Decisões D1–D6 aprovadas pelo Flavio em 24/10 | verificar / proposta | — |
| 11a | ~~**Proxy do sistema** (A1)~~ **feita em 24/10 (v1.32.1, ramo `item11a-proxy`, juntada)** | verificar / observação | — |
| 11b1 | ~~**Portão v2, o portão** (`autorizacao.py`)~~ **feito em 25/10 (v1.32.2, ramo `item11b1-portao-v2`, juntado)** | verificar→agir / execução autorizada | — |
| 11b2 | ~~**Portão v2, a ligação**~~ **feito em 25/10 (v1.33.0, ramo `item11b2-portao-v2-ligacao`, juntado)** | verificar→agir / execução autorizada | — |
| P3 | ~~**Envios à nuvem com linha na auditoria**, filtro na verificação cruzada e função `verificar` nas 4 consultas~~ **feita em 25/10 (v1.33.3, ramo `p3-envios-nuvem-auditoria`, juntada)** | agir→verificar / execução autorizada | — |
| 17 | **S1 — Síntese em cenários** (`sintetizar nuvem`). D1–D10 aprovadas e **fase 1 implementada em 23/10 (v1.26.0)**. **Tentativa 1 (23/10, 23h06): reprovada (1 de 3)** — automáticos OK (35/37 ✓, 4,7 s), à mão 4 marcas leves. **Tentativa 2 (23/10, 23h49): reprovada (2 de 3)** — 4 de 12 descartadas (1 cenário só), 16/18 ✓ (título citado), à mão 5 marcas (confirmadas em 24/10). **Tentativa 3 (24/10, 00h40, v1.26.1): reprovada (3 de 3, orçamento esgotado)** — automáticos 8/8 OK (12/12 aprovadas, 42/42 ✓, 1,7 s), à mão 2 marcas leves (critério 3 em `saude` r1 e r2: «recebeu o pedido de registro» como A favor de aprovação; confirmadas pelo Flavio em 24/10). **Não adotar; a via muda.** Via a (duas chamadas: extração, depois avaliação fato × hipótese) escolhida em 24/10; E1–E8 aprovadas e **implementada na v1.27.0** (comando desligado pelo E8; 2 temas novos). **Tentativa 1 da via a (24/10, 02h14): reprovada (1 de 3)** — automáticos 10/10 OK (16/16 aprovadas, 38/38 ✓), à mão 6 marcas confirmadas: critério 3 ×5 (a mesma pesquisa "a favor" dos dois candidatos ×3; "estudo de 400 páginas entregue" a favor da licença ×2) e critério 4 ×1 (par r1); critério 2 = 0 ("analogia (H1)" aceita pelo sentido, decisão do Flavio). **Tentativa 2 (v1.27.1):** cada fato aponta para UMA hipótese alternativa ou "nenhuma"; etapa do processo = nenhuma; rótulo da analogia pelo código. **Rodada em 24/10, 02h33: APROVADA (2 de 3)** — automáticos 10/10 OK (16/16 aprovadas, 38/38 ✓), à mão 0 marcas (confirmado pelo Flavio). **v1.28.0 liga `SINTESE_LIBERADA`.** Falta: teste com pesquisa real (limite: só temas fictícios; rodadas quase idênticas; regra "etapa = nenhuma" pode estar ajustada à prova). O filtro de opinião em cenário foi tratado na v1.27.0. **Teste real (24/10, vacina do Butantan): síntese enganosa** (unilateral, "Incerteza: baixa" com cautela nas fontes, objeção repetida, épocas misturadas, trecho cortado). **S1.1 implementada na v1.28.1** (§7c do desenho; tema `ressalva` + 2 critérios automáticos novos; revisão independente: 9 achados corrigidos). **Tentativa 1 da S1.1 (24/10, 12h08): reprovada (1 de 3)**: 11/12 automáticos OK; falhou "ressalva vira objeção" (r2: a ressalva foi para "nenhuma" com a Hipótese 2 escrita mais forte que ela). 2 marcas leves candidatas no critério 3 (sem confirmação). **Tentativa 2 (v1.28.2):** a hipótese ampla ganha a versão limitada, e o fato que restringe o alcance aponta para ela. Tentativa 2 (24/10, 12h43): 12/12 automáticos, **reprovada à mão** (2 marcas confirmadas: `saude` r1 e `ressalva` r2). **Decisão do Flavio: S1-simples (v1.29.0)**, sem atribuição fato → hipótese (código preservado e desligado); chave desligada até medir. **S1-simples, tentativa 1 (24/10, 13h10): APROVADA** — 12/12 automáticos, 50/50 ✓, 0 marcas à mão (confirmado pelo Flavio); **v1.30.0 liga a chave.** **Teste real feito em 26/10 (v1.34.0, vacina Butantan): a mecânica passou, o conteúdo dos cenários não; achados na linha 19b.** Continua dependendo do modelo: extrair a ressalva, não inventar hipótese espantalho, não usar número fraco como apoio | compreender→decidir / proposta e execução autorizada | Código: Sonnet alto; revisão: Opus alto; medição no PC |
| 19 | ~~**S1 — limites vistos no teste real (24/10, v1.30.0)**~~ **feita em 25/10 (v1.34.0, ramo `s1-limites-teste-real`)**: definição sem cenários, nota de fonte do próprio assunto, nota de data suspeita e "onde" na trava de dado pessoal; (e) ficou em "Depois" | compreender→decidir / proposta | — |
| 19b | ~~**S1 — achados do teste real de 26/10**~~ **feita em 26/10 (v1.35.0, ramo `s1-19b-teste-real`, juntada)**: medição aprovada na tentativa 1 (12/12, 0 marcas à mão) | compreender→decidir / proposta | — |
| P5 | ~~**Registro automático de casos em `dados/`** (só metadados), pré-requisito da T28~~ **feito em 26/10 (v1.37.0, ramo `p5-registro-casos`)** | aprender / observação | — |
| I2d | ~~**Leva 1** e **Leva 2** do catálogo do planejador~~ **feitas e juntadas** (Leva 1: 27/10, v1.38.2; Leva 2, `cve` e `analisar nuvem`: 28/10, v1.39.1, medição aprovada na tentativa 2) | compreender→decidir→agir / proposta, execução autorizada passo a passo | Desenho: Opus alto; código: Gemini Flash alto; revisão: Opus alto |
| AUD1 | **Diagnóstico de áudio, só leitura** (`estado_audio`, risco leitura, no portão, estilo `percepcao.py`; regras fixas, modelo local só explica; nada vai à nuvem). **AUD2:** roteiro manual do Flavio. Detalhes: `BACKLOG-REFERENCIA.md`, "AUD1/AUD2" | perceber→investigar / observação e diagnóstico | Desenho curto: Sonnet médio; código: Sonnet médio; revisão: Opus alto |
| R1 | **"Pesquise…" passa pelo planejador** (com `planejar ligado`): frases em linguagem natural ("pesquise…", "procure na internet…") vão ao planejador antes da regra fixa; sem plano seguro, caem na regra antiga. O comando exato `pesquisar <consulta>` continua direto. Mexe no roteamento do `main.py` (governa o sistema). Detalhes: `BACKLOG-REFERENCIA.md`, "R1 e CTX1" | decidir→agir / execução autorizada | Código: Sonnet médio; revisão: Opus alto |
| C1 | **Registrar casos com desfecho e correção** (habilidade 18, nível 1 para 2): guardar a rota escolhida, o resultado do verificador e a correção do Flavio (comando `corrigir rota`). Novo local de gravação em `dados/`: **lista de parada (c), perguntar antes**. Detalhes: `BACKLOG-REFERENCIA.md`, "C1 e C2" | aprender / observação | Desenho: Opus alto; código: Sonnet médio; revisão: Opus alto |
| C2 | **Reaproveitar casos antigos por similaridade, medindo** (critério de pronto da habilidade 18); só mostra os casos ao modelo como contexto, sem mexer em pesos. Depende da C1 | investigar→aprender / proposta | Sonnet alto |
| CTX1 | **Contexto da conversa para o planejador** (desenho primeiro): resolver "e a de ontem?", "analise isso" com as últimas frases digitadas pelo Flavio, só no modelo local e nunca texto de ferramenta nem da rede. Privacidade: **lista de parada (c)**; Flavio disse SIM em 28/10 para as travas descritas na referência. Depois da C2. Detalhes: `BACKLOG-REFERENCIA.md`, "R1 e CTX1" | compreender→decidir / proposta | Desenho: Opus alto; código: Sonnet alto; medição: Flavio; revisão: Opus alto |
| GRAV1 | **Estudo da gravidade RG × MQ** (habilidade 22): fichas de 6 abordagens com fonte aberta; mapa de lacunas, nunca solução. Só depois da C1 e da C2. Detalhes: `BACKLOG-REFERENCIA.md`, "GRAV1" | investigar / proposta | Formato das fichas: Opus alto; código: Sonnet médio; medição: Flavio; revisão: Opus alto |
| 12 | **T28** — autoaperfeiçoamento fase 3a: propor melhorias em linguagem natural, sem ler nem enviar o código | aprender / proposta | Desenho: Opus alto |
| 13 | **T29** — primeira ferramenta de alteração: criar um arquivo numa pasta restrita, reversível (só depois da 11b) | agir / execução autorizada | Desenho: Opus alto; código: Sonnet alto |
| 14 | **T30 fase 2** — aprovar ações pela interface (só depois da T29, com desenho Opus alto) | agir / execução autorizada | Desenho: Opus alto; código: Sonnet alto |
| 15 | **T31 — Segurança contra malware** (pedido do Flavio, 22/10; depois da 14): defesa em camadas para quem faz muitas buscas e pesquisas; desenho primeiro, reaproveita 7–9. Detalhes: `BACKLOG-REFERENCIA.md`, "T31" | perceber→investigar / observação, diagnóstico e proposta | Desenho: Opus alto; código: Sonnet médio + revisão Opus |
| 16 | **T32 — QUANTUM sempre disponível** (pedido do Flavio, 22/10; depois da 14 e da 15): inicia com o Windows, sem abrir janela, app nem terminal; desenho primeiro. Detalhes: `BACKLOG-REFERENCIA.md`, "T32" | perceber / observação (a aprovação de ações exige a 14) | Desenho: Opus alto; código: Sonnet alto + revisão Opus |

**Referência para a T32/T30 (26/10):** ler `referencias/agentes-autonomos-abertos-seguranca.md` antes do desenho. Itens a conferir: serviço local só em 127.0.0.1 com autenticação; entrada de estranhos sempre como dado; origem e validade na memória; permissões dos arquivos em `dados/`; extensões do VS Code só do publicador oficial; autonomia sempre ligada = só leitura local. Desenho: Opus, esforço máximo se o limite sobrar (alto se não).

**Cancelado em 12/10 e reaberto na mesma noite (pedido do Flavio):** T11 etapa 2, agora como 4a/4b/4c, com os modelos que sobraram. O provedor NVIDIA foi para "Depois".
**Congelado em 12/10 (D1):** a trilha local do Bloco G (T21l guardada no ramo `t21l-viabilidade`, sem juntar). Volta só se a T21m falhar.

**Soltos (sem dependência, a qualquer hora, 13/10; A10 da auditoria de marco em 24/10, D6):** captura da saída em testes que quebram sem UTF-8 (Sonnet médio, ver `BACKLOG-REFERENCIA.md`, "Depois"); registro local só de números (tempos e tokens, nunca texto) em `dados/` (Sonnet médio); aviso de janela de contexto cheia no chat (Sonnet baixo). Origem: avaliação externa de 13/10, ver `BACKLOG-REFERENCIA.md`, "Depois".

**Adiado de propósito** (só com decisão do Flavio e medição): multiagente, execução
concorrente e `contratos.py`; a "QUANTUM Linguagem" completa; voz; redes sociais;
fine-tuning; servidor remoto.

Trilhas e ideias de longo prazo (econômica, automação, conhecimento amplo, ideias com travas) e a lista
**Depois** não entram na ordem: são consultadas quando uma tarefa da tabela tocar no assunto.

## Quem faz o quê

Desde 09/10/2026 o Copilot está aposentado e o Flavio decide o merge. **Desde 13/10/2026 o Gemini
programa em teste** (`GEMINI.md`, `docs/teste_gemini.md`); o Claude Code revisa as tarefas de risco, só
leitura. Onde o texto antigo diz "Copilot" ou "Claude Code", leia o agente que programa; "Sonnet" e "Opus"
nos campos de modelo valem como nível: o Gemini usa o mais forte do plano nas tarefas de risco e o rápido
nas simples, e "Opus alto" para revisão fica com o Claude.

| Responsável | Tipo de tarefa |
|---|---|
| **Flavio** | Medições reais no PC, "pode juntar" |
| **Claude Code** | Planejar, implementar, testar, revisar, documentar e fazer o Git |
| **GPT** | Opcional: conteúdo e casos de teste em português; não escreve código |

| Modelo e esforço | Para quê |
|---|---|
| **Sonnet, médio** (padrão) | Implementar e testar a maioria das tarefas; analisar medições |
| **Sonnet, baixo** | Documentação, scripts simples, ajustes mecânicos |
| **Sonnet, alto** | Mudança grande em vários módulos |
| **Opus, alto, uma rodada** | Só desenho de segurança e privacidade (portão, T11, T20, T23) e auditoria de marco |

**Onde economizar:** ver "Economia do limite do plano" no `PROJETO.md`.

Ao pedir algo ao GPT, comece com: *"Leia o PROJETO.md e o BACKLOG.md do
repositório flaaugustosilva-cell/quantum antes de responder. Sua tarefa é a
[código da tarefa] do BACKLOG.md (detalhes em BACKLOG-REFERENCIA.md)."*

## Feito

O histórico das tarefas concluídas fica em [`HISTORICO.md`](HISTORICO.md). Ao concluir uma tarefa, acrescente o item no topo de lá (com a versão, **no máximo 3 linhas**) e tire a tarefa do `BACKLOG.md` e do `BACKLOG-REFERENCIA.md`.

**Limites conhecidos da biblioteca (revisão independente, 24/10/2026, v1.32.0):**
- Corrida entre `lstat`, `realpath` e `open`: quem puder trocar a pasta `biblioteca` por atalho/junção nesses milissegundos faria o QUANTUM ler um arquivo de fora (só local, nunca nuvem). Exige escrita na pasta do projeto. Correção futura: abrir a pasta por handle (`dir_fd` no POSIX; sem `FILE_SHARE_DELETE` no Windows). Opus, esforço alto.
- D9: o `analisar` confia no NOME `gemma4:e2b`; um `ollama cp <modelo>-cloud gemma4:e2b` enviaria o texto à nuvem. ID conferido à mão em 24/10 (`b37049369adf`, 4,6 GB, local); se o modelo for reinstalado, conferir de novo com `ollama list`. Verificação automática (`show()` sem `remote_host`) continua como melhoria.
- O comando `biblioteca` engole frases como "Bibliotecas públicas…" e "biblioteca de Alexandria…" (não vão à conversa). Dois arquivos que só diferem por maiúscula (Linux) ficam recusados como ambíguos.
- Sem teste: atributo de reparse do Windows (`_eh_reparse`), troca real entre `lstat` e `open`.
