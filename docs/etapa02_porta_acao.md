# Etapa 02, pacote 02.1 — porta de ação (v1.52.0, 11/12/2026)

Ciclo: decidir e agir. Nível de autonomia: nenhum muda (nível 0/1 de antes; nada novo executa sozinho).
Linha de base: `main` `a368455` (v1.51.2, 3.100 testes). Ramo: `etapa02-1-porta-acao`.

**O que a 02.1 é e o que não é.** A porta organiza o caminho entre pensar e agir num contrato único,
testável e compatível com o guardião futuro. Ela **não é** ainda uma barreira de segurança: roda no mesmo
processo do agente (R1). Quem impede de verdade é o guardião isolado (02.2 e 02.3).

## Estrutura: cognição, autorização, execução

| Camada | Onde | O que faz |
|---|---|---|
| Cognição | `main.py` (`Nucleo`), `orquestrador`, `planejador.py`, `compreensao.py`, memória | entende, planeja, decide **propor**; não executa ação protegida |
| Autorização | `porta_acao.py` → `autorizacao.py` (`PortaoAutorizacao`) | simula, pergunta `s/n` no terminal, liga a aprovação ao hash, audita, freio |
| Execução | executores das `Ferramenta` (`main.py`, `envios_reserva.py`, `notas.py`…) | só rodam dentro da ação aprovada (`exigir_autorizacao`) |

Nada da cognição foi reescrito: memória, raciocínio, planejamento e aprendizado continuam iguais (provado
pela transcrição, abaixo). A separação de comandos do `main.py` em módulos próprios (antiga 5b) **não** foi
feita: seria refatoração sem ganho de segurança nesta etapa; fica para quando o guardião existir.

## Contrato da porta (`porta_acao.py`, `VERSAO_CONTRATO = "2"` desde a revisão do Flavio)

`PortaDeAcao` (classe abstrata; a 02.2 implementa a versão que fala com o guardião):

- `propor(ferramenta, argumentos, motivo="") -> dict` com `executada` (bool), `decisao`, `resultado`,
  `erro`, `hash`, `verificacao` e `estado_execucao`. Decisões: `aprovada`, `negada`, `recusada_*`,
  `erro_execucao`, `interrompida` e, novas, `recusada_falha_porta` e `resultado_indeterminado`.
- `estado_execucao` (contrato 2): `nao_iniciada` (a única que garante "nada foi feito"), `concluida`,
  `parcial` (o executor começou e falhou no meio) e `indeterminada` (o executor rodou, mas a porta, o
  portão ou a auditoria falharam depois). Ctrl+C sobe como exceção (o portão grava `interrompida`;
  efeito indeterminado).
- `desfazer(codigo) -> dict` (mesmo formato), `recibos_pendentes() -> list`.
- `acionar_freio()`, `freio_acionado` (propriedade).
- `preparar_envio_nuvem(...)`, `auditar_envio_nuvem(...)`: a linha `envio_nuvem` da P3.
- `ferramentas()`: o registro, só leitura (`MappingProxyType`).

Regras do contrato (cada uma tem teste em `tests/test_021_porta_acao.py`):

1. **Sem fallback.** Exceção dentro da porta ou do portão, resposta que não é `dict` ou `executada` que não é
   `bool`: se o executor não começou, `recusada_falha_porta` (`nao_iniciada`); se começou,
   `resultado_indeterminado` (`parcial` ou `indeterminada`), com o aviso de que pode ter tido efeito.
   Nenhum caminho alternativo executa e **nada é repetido automaticamente** (a porta chama o portão uma vez;
   o `main.py` não tem laço de nova tentativa).
2. **Ctrl+C** sobe (o portão grava `interrompida` antes).
3. **Contexto autorizado.** Durante o executor aprovado, `acao_em_curso()` diz qual ferramenta roda;
   `exigir_autorizacao(nome, ...)` levanta `AcaoNaoAutorizada` fora dele.
4. **Sem ampliar.** A porta não acrescenta ferramenta, risco, destino nem permissão: envolve o mesmo
   registro. As 4 ferramentas novas só dão nome a envios que já existiam.
5. Só `autorizacao.py` e `porta_acao.py` usam o nome `PortaoAutorizacao` (teste estrutural).

## Caminhos levantados (execução, gravação local, rede)

| Caminho | Antes (v1.51.2) | Agora (v1.52.0) |
|---|---|---|
| Plano B entre nuvens (`responder_pelo_plano_b`) | enviava direto, só avisava | ferramenta `plano_b_*` do portão, `s/n`; sem porta/recusa/freio nada sai |
| Verificação cruzada (`verificar_resposta`) | enviava direto | ferramenta `verificacao_cruzada_*`, `s/n`; recusa = `nao_verificada` |
| `_executar_cve`, `_executar_fonte_cientifica` (rede) | "só pelo portão" por convenção | `exigir_autorizacao` no início |
| Pesquisa web guardada no orquestrador (`web_searcher`) | segurava `pesquisar_web` (alcançável só no aviso de erro) | `_pesquisar_web_pela_porta`: fora da porta o envio recusa |
| Pesquisar/wikipedia/artigos/cve/ler/subida automática, notas, desfazer | portão | portão, pela porta |
| Chat no modo `usar nuvem` / `usar groq` | cada mensagem vai à nuvem; o consentimento é o comando de modo | cada troca mostra o que passa a sair; com freio, porta ausente ou porta que não responde, nada é enviado nem gravado (delegação por categoria: 02.4) |
| Chat local (Ollama em `127.0.0.1`) | sem rede externa | igual; ver risco "Authorization" |
| Gravações em `dados/` (memória, fatos, experiências, casos, medidas, rotas, auditoria, arquivo bruto da Tavily) | lista R4 aceita | igual |
| `subprocess`/`os.system`/`eval`/`exec` | nenhum | nenhum |

## Transcrição de referência (diretriz E)

`tests/transcricao_021.py` roda 37 cenários pelo `main.main()` com entradas fixas, rede simulada (nada sai),
chaves falsas, pasta temporária e nonce fixo. A referência `tests/fixtures_021/transcricao_v1.51.2.txt`
(SHA-256 `f4f0d163…61b8`) foi gravada e enviada no commit `ce061aa`, **antes** de mudar código, e continua
intacta. A revisada é `transcricao_v1.52.0.txt` (SHA-256 `b0acb258…2efa`).
`tests/test_021_transcricao.py` reprova qualquer diferença que não esteja declarada.

Classificação:

1. **Idênticos (30 de 35 cenários antigos):** segurança, áudio, conferir arquivo, link,
   auditar código, melhorias, biblioteca, pesquisar (sim, não, sem resposta), wikipedia, artigos, cve, ler
   página (frase e recusa), analisar (nuvem e local), sintetizar, modo automático (frase, recusa, perguntas
   local/subida sim/não), criar nota e desfazer, recusa de nota, parar, chat local, chat nuvem sem verificação,
   melhorar frase, cálculo.
2. **Normalizações documentadas** (em todos): tempo de resposta, data/hora ISO, data, hora, UUID, pasta
   temporária e o nonce; o campo `hora` sai da auditoria.
3. **Mudanças intencionais (5):** `sistema` (só a linha da versão); `chat_nuvem_com_verificacao` e `chat_groq`
   (aparece o `s/n` da verificação; sem resposta, nada vai à outra nuvem e a resposta fica "não verificada");
   `plano_b_nuvem_falha` e `plano_b_groq_falha` (aparece "proponho enviar", o bloco do portão e o `s/n`).
   Mais 2 cenários novos aprovando com `s`: o texto enviado tem o mesmo tamanho e o mesmo SHA-256 da v1.51.2
   (2.855 e 2.864 caracteres; Plano B 1.868), ou seja, o propósito cognitivo não mudou.
4. **Regressões:** nenhuma.

Efeito de uso a saber: na verificação cruzada, o `s/n` aparece **antes** da resposta (a verificação sempre
rodou antes de mostrar a resposta). Delegar por categoria (sem `s/n` a cada mensagem) é da 02.4.
O `avaliar_roteiro.py` (medição) agora só verifica na nuvem se a autorização da rodada for dada.

## Riscos residuais

- **R1:** porta e portão no mesmo processo do agente; código que o agente altere pode passar por cima. Só a 02.2/02.3 resolve.
- **R2:** auditoria não encadeada (02.3).
- Manifesto e verificador detectam, não impedem; a frase é digitada num terminal que um agente alcança.
- **Chat no modo nuvem** sem `s/n` por mensagem: o comando `usar nuvem`/`usar groq` é o consentimento da
  sessão (agora com aviso do que sai). Autorização por categoria aprovada pelo Flavio para a 02.4.
- **Cabeçalho `Authorization` no Ollama local:** a biblioteca `ollama` manda `OLLAMA_API_KEY` do ambiente também para `127.0.0.1:11434`. Não sai da máquina; risco baixo; corrigir depois (cliente local sem chave).
- `exigir_autorizacao` usa `contextvars`: protege contra chamada acidental, não contra código malicioso no mesmo processo.

## Revisão independente (Opus, uma rodada, 11/12/2026)

Veredito: aprovar com ressalvas; 0 crítico, 0 alto, 1 médio, 9 baixos. Corrigidos no ramo:

- **M1:** a simulação do Plano B dizia "Sem nome, fatos nem memória", mas o contexto da reserva pode levar o
  histórico e o nome já dados a esse mesmo serviço. O texto agora diz isso (a verificação continua "sem nome").
- **B3:** doc da recusa ajustado (`indisponivel` em falha da porta/auditoria; `nao_verificada` com `n`).
- **B4:** Ctrl+C no `s/n` do Plano B ou da verificação volta a ser interrupção, como na v1.51.2.
- **B5:** verificador trocado entre proposta e execução não grava linha `envio_nuvem` (nada saiu).
- **B6:** a autorização da Wikipédia não serve para buscar artigos, e o contrário.
- **B7:** o teste estrutural também pega `autorizacao.PortaoAutorizacao` e não exclui mais `avaliar_*`.
- **B8:** o verificador lê a linha final do unittest com `-cmatch` e roda o Python sem buffer.
- **B10:** pasta temporária de teste apagada no fim; teste novo confere que a `origem_resposta` dada à porta
  chega à linha da auditoria.

Ficam para depois (registrados): **B2** o `s/n` da verificação aparece antes da resposta e a simulação não a
mostra (02.4: delegação por categoria ou mostrar trecho); **B9** o bloco do portão diz que "vai sair" o hash, mas
sai o texto descrito na simulação logo abaixo (02.2: campo de exibição próprio); o rótulo "✓ Verificação:
resposta recebida" do portão pode ser confundido com "Verificada pelo Groq".

## Revisão do Flavio (11/12/2026, sobre o commit a2f679a)

1. **Estados de execução** (corrigido antes do merge): contrato 2 com `estado_execucao`; falha depois do
   início nunca vira "nada foi executado"; Plano B e verificação gravam `envio_nuvem` com
   `resultado="indeterminado"` e não repetem; `criar nota` e `desfazer` não dizem "nada foi criado/desfeito"
   quando a ação começou. Limite: a porta não grava sozinha a linha de auditoria do estado indeterminado
   das outras ferramentas (o portão já grava `erro: <tipo>` quando o executor falha); auditoria própria da
   porta fica para o guardião (02.2).
2. **Integridade da autorização** (corrigido antes do merge): a proposta do Plano B e da verificação leva
   `hash_pergunta`, `hash_conteudo` (SHA-256 do texto INTEIRO que sai) e `modelo`; o destino é fixo pela
   ferramenta. Como o hash da ação aprovado pelo portão cobre os argumentos, a aprovação fica presa a
   esses valores. O executor recalcula o SHA-256 do texto e o modelo na hora de enviar e não envia
   (`nao_enviado`) se algo mudou. Exigência registrada para o contrato do guardião: a aprovação deve cobrir
   o conteúdo exato, o destino e os parâmetros, conferidos do lado do guardião.
3. **Chat direto na nuvem:** `usar nuvem`/`usar groq` é consentimento explícito (comando digitado) e agora
   informado (diz o que sai, para onde e como parar). O freio e a porta ausente ou sem resposta bloqueiam
   novos envios (antes, o freio NÃO parava o chat direto: corrigido). Privacidade: nome e histórico do modo
   local não vão à nuvem (teste). O `s/n` que aparece no modo nuvem é só o da verificação cruzada; a
   mensagem em si não pede `s/n`. Testes em `TestChatDiretoNaNuvem` e cenário `chat_nuvem_com_freio`.
4. **Refatoração adiada:** aceita pelo Flavio; segue registrada como a tarefa 5b do `BACKLOG.md`.
5. **Verificador:** aprovado; compatibilidade a confirmar no Windows PowerShell 5.1 do Flavio.
6. **Preservação:** a referência v1.51.2 e a revisada anterior (`transcricao_v1.52.0.txt`) ficam congeladas
   com SHA-256 nos testes; a revisada atual é `transcricao_v1.52.0-r2.txt`. O texto enviado à nuvem no chat,
   no Plano B e na verificação é o mesmo da v1.51.2. Nenhuma permissão foi ampliada: as mudanças só
   bloqueiam ou informam.

Revisão independente das correções (Opus, uma rodada): 0 crítico/alto; corrigidos M1 (`criar nota` e
`desfazer` voltam a mostrar a frase da T29 para erros conhecidos, que já diz o que ficou no disco), M2 (a
subida automática não diz "não executada" quando começou), B1 (testes dos ramos novos), B2 (testes de
Ctrl+C não rodam duas vezes), B3 (com o freio, `usar nuvem` avisa que nada vai à nuvem), B5 (doc do hash na
auditoria) e B6 (tipo do erro quando a auditoria do envio falha). Fica registrado para o contrato do
guardião (B4): URL, temperatura e tempo limite são constantes do código e ficam fora do hash; o Flavio vê o
tamanho e o SHA-256 do texto, não o texto inteiro (junto com B2/B9 da primeira revisão, para a 02.2/02.4).
