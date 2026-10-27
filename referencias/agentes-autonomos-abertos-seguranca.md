# Referência — segurança de agentes autônomos abertos (Clawdbot / Moltbot / OpenClaw)

Registrada em 26/10/2026. Motivo: o perfil @pelainteligencia mostra, no reel de 29/01/2026, o Clawdbot/Moltbot rodando 24/7 num Mac mini, triando números no WhatsApp e disparando mensagens sem intervenção humana. O próprio autor avisa que há "questões de segurança que podem ser perigosas se você não entender o que está autorizando". Esta nota serve de insumo para o **desenho da T32 (QUANTUM sempre disponível)** e para a **T30 fase 2 (interface de aprovação)**. Não é uma tarefa por si só.

**Nível de confiança:** os textos abaixo são de empresas de segurança (têm interesse comercial) e os números mudam de uma fonte para outra. Servem para mostrar o *tipo* de falha, não para citar números como definitivos. O projeto foi renomeado duas vezes em janeiro de 2026 (Clawdbot → Moltbot em 27/01 → OpenClaw em 29/01).

## O que foi relatado

| Tipo de falha | O que aconteceu | Fonte |
|---|---|---|
| **Painéis expostos sem senha** | Quase mil instalações achadas no Shodan, sem autenticação; chaves de API, tokens de bots, meses de histórico de chat e execução de comandos como administrador ficaram ao alcance. Causa: conexões de `localhost` eram confiáveis por padrão, e, atrás de um proxy reverso mal configurado, pedidos externos chegavam como se fossem locais. | Kaspersky, Tenable |
| **Injeção de prompt por entrada de estranhos** | E-mails e respostas em rede social com instruções escondidas fizeram o agente extrair chave privada, vazar e-mails e despejar o diretório pessoal em um grupo de chat, sem confirmação. | Intruder, Kaspersky |
| **Extensões ("skills") maliciosas** | Mais de 230 pacotes maliciosos em cerca de uma semana (27/01 a 01/02), disfarçados de bots de trading e utilitários, escondendo um roubador de senhas. Extensões falsas "Clawdbot Agent" para o VS Code instalavam trojans. | Kaspersky, Tenable |
| **Dados em texto simples** | Tokens, perfis e memórias guardados em arquivos Markdown e JSON legíveis. | Tenable |
| **Falhas de código** | Execução remota de código e injeção de comandos no gateway (CVE-2026-25253, CVE-2026-24763, CVE-2026-25157). Uma auditoria de fim de janeiro teria achado 512 falhas, 8 críticas. | Tenable, Kaspersky |
| **Memória como porta de ataque** | A memória persistente guarda conteúdo de origens diferentes (páginas, comandos, saídas de skills) sem nível de confiança e sem validade. Fragmentos inofensivos podem ser montados depois como instrução ("bomba-lógica"). | Palo Alto Networks |
| **"Trifeta letal"** | O risco explode quando o agente junta: acesso a dados privados + contato com conteúdo não confiável + capacidade de comunicar para fora. A memória persistente é um quarto fator. | Palo Alto Networks (termo de Simon Willison) |

## O que isso significa para o QUANTUM

O QUANTUM já tem, por desenho, respostas para parte disso. A lista abaixo separa o que **já existe** do que **precisa ser conferido** antes da T32.

**Já existe (pelas regras do projeto):**
- Portão de autorização (T12): aprovação só pelo terminal, ligada ao hash da ação, de uso único, com auditoria e freio.
- Texto externo é dado, nunca comando (T21): página lida ou resultado de pesquisa não dispara ação nem vira fato ou memória sozinho.
- Nada sai do computador sem aviso e confirmação; nunca código nem memória vão a serviço externo.
- Não há "skills" de terceiros: o QUANTUM não instala extensões de ninguém.

**A conferir antes da T32 (sempre disponível):**
1. **Nenhuma porta aberta para a rede por padrão.** Se a T30 ou a T32 criar um serviço local, ele deve escutar só em `127.0.0.1`, com autenticação própria, e **nunca** tratar "veio de localhost" como prova de confiança (a falha do proxy reverso).
2. **Canal de entrada de estranhos.** Se algum dia o QUANTUM ler mensagens (WhatsApp, e-mail, redes), tudo o que vem de fora entra como dado marcado como externo e nunca dispara ação. É a "trifeta letal" na prática: ele tem dados privados, lê conteúdo não confiável e pode falar para fora.
3. **Memória com origem e validade.** Conferir se fatos e experiências guardam a origem (você, modelo, página) e se o que veio de fonte externa não vira instrução. Hoje as experiências já exigem origem validada; falta checar o resto.
4. **Segredos e dados em texto simples.** Chaves em variáveis de ambiente e arquivos `dados/` em JSONL legíveis: decidir permissões do arquivo e o que acontece se outro programa do computador os ler.
5. **Extensões do VS Code.** Instalar só do publicador oficial (Anthropic, GitHub). Já houve extensão falsa de agente com trojan.
6. **Autonomia sempre ligada = só observação.** O que roda sozinho, 24/7, deve ser leitura local (nível 1). Qualquer ação que saia da máquina continua exigindo a sua confirmação.

## Decisão de referência (para quando a T32 for desenhada)

- Não instalar o Moltbot/OpenClaw no computador onde ficam os dados do QUANTUM. Se houver curiosidade, estudar só a documentação (como guarda memória e agenda tarefas).
- Desenho da T32: **Opus, esforço máximo se o limite sobrar (alto se não)**. Esta nota entra como leitura obrigatória do desenho. A implementação vai para o Claude Code (Sonnet, médio), com revisão independente (Opus, só leitura).

## Fontes

- Intruder, "Clawdbot: when easy AI becomes a security nightmare" (27/01/2026, atualizado 30/01): https://www.intruder.io/blog/clawdbot-when-easy-ai-becomes-a-security-nightmare
- Kaspersky, "Don't get pinched: the OpenClaw vulnerabilities" (10/02/2026): https://www.kaspersky.com/blog/openclaw-vulnerabilities-exposed/55263/
- Tenable, "Agentic AI security: how to mitigate Clawdbot / Moltbot / OpenClaw vulnerabilities" (03/02/2026): https://tenable.com/blog/agentic-ai-security-how-to-mitigate-clawdbot-moltbot-openclaw-vulnerabilities
- Palo Alto Networks, "OpenClaw (formerly Moltbot, Clawdbot) may signal the next AI security crisis": https://www.paloaltonetworks.com/blog/ai-security/why-moltbot-may-signal-ai-crisis/
- Reel analisado (via Gemini, não verificado por mim): https://www.instagram.com/reel/DUG79K2gHN2/
