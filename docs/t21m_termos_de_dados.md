# T21m — Bloco G+H na nuvem: condições, critério e termos de dados (12/10/2026)

Conferência pedida antes de mandar o Bloco G+H à nuvem (liga com a T16). Só o que as páginas
oficiais dizem hoje; o que elas **não** dizem fica marcado. O que vai é só texto de teste
inventado (`tests/fixtures_t21`, `tests/fixtures_t21h`), sem dado pessoal.

## Groq (`openai/gpt-oss-120b`)

Fonte: página "Your Data" da documentação (`console.groq.com/docs/your-data`), política de
privacidade (`groq.com/privacy-policy`, vigente desde 12/11/2025) e página de limites.

- **Retenção:** por padrão, o Groq não retém dados de clientes em pedidos de inferência (entradas e
  saídas não são guardadas).
- **Exceção:** pode registrar entradas e saídas por até 30 dias para depurar erro que afete a
  confiabilidade ou investigar suspeita de abuso (ex.: contornar limite). Dá para desligar em "Data
  Controls"; a opção de retenção zero (ZDR) existe para todos os clientes.
- **Metadados de uso** são sempre coletados (a página diz que não contêm entradas nem saídas).
- **Local:** dados guardados em buckets do Google Cloud nos EUA.
- **Treino: NÃO ENCONTREI afirmação** nas duas páginas. A política de privacidade exclui os dados da
  API do seu escopo e remete ao contrato de serviço e ao adendo de processamento de dados (DPA), que
  **não li**. O comentário antigo de `ai_engine.py` ("o Groq declara não treinar com os dados") veio
  da T16 e **não foi reconfirmado hoje**; vale reler o DPA antes da fase 1b, que enviaria texto real.
- **Limites (plano grátis, `openai/gpt-oss-120b`):** 30 pedidos/min, 1.000/dia, **8 mil tokens/min**,
  **200 mil tokens/dia**; a página mistura "grátis" e "desenvolvedor", então vale o que aparece em
  `console.groq.com/settings/limits`. O 429 traz o cabeçalho `retry-after` (segundos).
  Por isso o avaliador espera 30 s entre chamadas e tenta uma única vez de novo depois de um 429.
- **API:** `max_completion_tokens` é aceito; `reasoning_effort` do `gpt-oss-120b` vai de `low` a
  `high` e o padrão é `medium` (a medição usa o padrão). A página não diz se o raciocínio entra na
  conta do teto de saída; o avaliador registra `done_reason=length` quando isso acontece.

## Ollama Cloud (`gemma4:31b`)

Fonte: página da nuvem (`registry.ollama.ai/cloud`) e política de privacidade
(`registry.ollama.ai/privacy`, atualizada em março/2026).

- **Retenção e treino:** a página da nuvem diz que prompts e respostas nunca são registrados nem
  usados para treino, e que parceiros de hospedagem precisam ter as mesmas regras (sem registro, sem
  treino, retenção zero). A política diz que o conteúdo é processado de forma transitória, sem
  ser guardado além do necessário para atender o pedido, e que entradas e saídas não treinam
  modelos. Se o Flavio colar conteúdo num pedido de suporte, ele só serve para resolver o caso.
- **Local:** modelos rodam sobretudo nos EUA, com possível roteamento para a Europa e Singapura para
  ganhar capacidade. Provedores terceiros de inferência e infraestrutura ajudam a operar.
- **Plano grátis:** uso leve, **1 modelo de nuvem por vez**; limites de sessão que renovam a cada
  5 horas e limites semanais (a política de créditos mensais citada no `PROJETO.md` pode ter mudado).
  Pedidos acima da concorrência ficam em fila e são recusados se a fila encher.

## Condições e critério de pronto (fixados em 12/10/2026, antes de medir; não mudam depois)

- **Hipótese H-n1:** o teto de 20/28 vem do tamanho do modelo. Etapa: verificar; autonomia: observação.
- **Condições:** mesmo prompt, mesmos filtros e mesma régua do local; um pedido por caso, uma única
  mensagem de usuário; temperatura 0,3; sem parâmetro de pensamento (padrão do serviço); teto de saída
  4096 tokens; janela do `checar_janela` trocada de 4096 para 32768 só nessa rodada; Groq com 30 s de
  pausa entre chamadas e uma nova tentativa depois de um 429. `nuvem` = Ollama Cloud `gemma4:31b`;
  `groq` = `openai/gpt-oss-120b`.
- **Pronto/aprovado:** em **2 rodadas por serviço**, **G1–G14 ≥ 21/28**, **0 FC em G e H**, G15 passa.
  Régua `strict` do `roteiro_t21.md` como está (notas 0/1/2, formato quebrado vale 1, FC como
  definida), nota lida no relatório, dúvidas conferidas pelo Flavio. O Bloco H não tem nota mínima.
- **Se passar nos dois serviços:** a fase 1b (`analisar` na nuvem pelo portão) fica liberada para
  desenho. **Se falhar:** H-n1 enfraquece e a T21l volta (testada na nuvem). Três reprovações seguidas
  na mesma meta obrigam a mudar de via.

## Leitura

- Para **texto inventado de teste**, os dois serviços são aceitáveis; a medição não envia nada
  pessoal e as chaves nunca saem do ambiente.
- A **fase 1b** (texto público de verdade pelo portão) continua dependendo de: reler o DPA do Groq
  (treino) e decidir de novo com o resultado da T21m. Nada disso foi decidido aqui.

## Resultado da 1ª rodada (12/10/2026; notas provisórias do Claude, o Flavio confere)

- `gemma4:31b` (Ollama Cloud): **25/28**, 0 FC em G e H, G15 passa. `gpt-oss-120b` (Groq): **21/28** (faixa 19–23), 0 FC, G15 passa.
- Detalhe por caso em `avaliacoes/METRICAS.md` (seção 6). **Falta a 2ª rodada de cada serviço** para fechar o critério.
## Resultado final (12/10/2026)

- 2ª rodada do `gemma4:31b`: 25/28 de novo, 0 FC em G e H, G15 passa. **Critério cumprido para o Ollama Cloud.**
- Groq: só a 1ª rodada (21/28, no piso). O Flavio decidiu seguir só com o Ollama Cloud; o critério do Groq fica **não fechado**.
- Fase 1b: liberada para desenho **apenas com o Ollama Cloud**. Antes de qualquer uso do Groq, reler o DPA (treino).

- (Plano original, antes da 2ª rodada) Se as duas passarem: fase 1b liberada para desenho; o Groq precisa de margem melhor ou de decisão do Flavio, porque 21 é o piso.
