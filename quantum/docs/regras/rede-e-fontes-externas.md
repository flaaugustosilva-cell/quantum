# Regras: rede e fontes externas

Texto movido SEM alteração do `PROJETO.md` (tarefa 3 da Ordem única, 15/11/2026). As regras valem como antes; o `PROJETO.md` guarda o resumo e aponta para cá. Documento que governa o sistema: só muda por tarefa pedida pelo Flavio e revisada.

- **Proxy do sistema (item 11a, v1.32.1):** todo cliente de rede do QUANTUM (`ollama.Client`, `httpx.get/post/stream`)
  é criado com `trust_env=False`: `HTTP_PROXY`, `ALL_PROXY` e o proxy do Windows não valem, nem para o Ollama local.
  `tests/test_a1_proxy.py` varre o código e falha se aparecer cliente de rede sem a trava. Limite aceito: numa rede que exige proxy ou certificado corporativo (`SSL_CERT_FILE`) a internet do QUANTUM para de funcionar.
- **Leituras externas pelo portão (item 11b2, v1.33.0):** `pesquisar` (Tavily), `wikipedia`,
  `artigos` (OpenAlex) e `cve` (NVD) são as ferramentas `pesquisar_web`, `consultar_wikipedia`,
  `buscar_artigos` e `consultar_cve`, de risco `leitura_externa`. O `s`/`sim` deixou de ser
  perguntado pelo `main.py` e passou a ser do portão: destino, dado inteiro e simulação na tela, aprovação
  presa ao hash da ação e de uso único, freio e Ctrl+C tratados e uma entrada na auditoria
  (`dados/quantum_auditoria.jsonl`, fora do Git) com proposta, decisão e resultado; **a consulta digitada
  e o código CVE ficam gravados ali**, como o texto do `analisar nuvem`. A pesquisa, o freio, a limpeza
  da consulta e a regra D9-b continuam; o resultado só aparece na tela. A A2 e o planejador só
  propõem: seguem pelo mesmo `portao.propor`. O `ler` continua `irreversivel_ou_rede` (frase de confirmação,
  decisão D2). O registro real é montado com `montar_registro` (nome repetido dá erro) e um teste golden
  fixa nome, risco, simulação e destino de cada ferramenta (`tests/test_item11b2_ligacao.py`). Pedido acima de
  500 caracteres, consulta acima do limite da pesquisa ou do termo, e pesquisa sem chave da Tavily nem chegam ao
  portão (só o aviso). **Dado sensível (P1, v1.33.1):** antes da proposta, da simulação e do s/n,
  `privacidade.motivo_bloqueio_consulta_externa` recusa a consulta de `pesquisar`, `wikipedia` e `artigos` que
  tenha CPF, e-mail, telefone com DDD, chave/senha/token, caminho local ou o nome/fato salvo (comparação rígida da
  B5); a tela diz o tipo do dado, nunca o dado, e nada vai ao portão, à rede nem ao disco (`docs/p1_filtro_consulta_externa.md`). **Função `verificar` nas 4 consultas externas (P3, v1.33.3):** as 4 ferramentas declaram `verificar` (`_verificar_leitura_externa`), que confere `success is True`, `answer` não vazio, a consulta devolvida contra os argumentos aprovados e, em `pesquisar_web`, `relevancia["ok"] is True`; quando o serviço falha ou a busca é irrelevante, a auditoria registra também `evento: "verificacao"` com `resultado: "falhou"` (`docs/p3_envios_nuvem_auditoria.md`). A auditoria guarda a consulta como foi digitada (desde a P1, só uma chave sem prefixo conhecido e sem "senha/chave/token" antes chega lá; o `cve` e o `ler` não têm a P1:
  limite aceito) e o `ARQUIVO_AUDITORIA` padrão do `autorizacao.py` ainda é relativo, mas só o `main.py` cria o
  portão e ele passa o caminho ancorado.

- **Leitura de páginas (T19, etapa 1):** só o link digitado é enviado por POST
  HTTPS à Jina Reader, após aviso e confirmação do portão. Não envia histórico,
  nome, fatos nem chaves de outros serviços. `JINA_API_KEY` é opcional e nunca
  aparece na tela (a simulação do portão a mascara). A resposta externa,
  limitada e limpa, só é exibida; não vai ao modelo, à memória nem aos fatos.
  Redirecionamentos não são seguidos.
- **Acesso aberto nos artigos (T19c):** `artigos` mostra o status de acesso aberto e,
  quando há, o link do texto aberto (campo `open_access` do OpenAlex; o OpenAlex continua
  recebendo só o termo). O link só é mostrado se passar por `leitor_paginas.validar_link`
  (a mesma regra do `ler`). Nada é lido sozinho: o link só vai à Jina Reader se o Flavio
  digitar `ler <link>`. Nada vai a modelo, memória ou fatos.

- **Consulta de CVE (T20a):** `cve CVE-AAAA-NNNN` manda ao NVD (`services.nvd.nist.gov`, endereço fixo)
  **só** o código, validado por regex fechada com dígitos ASCII (nunca texto livre), e só depois do
  `s`/`sim` do Flavio (D9-b, nível 2); o freio `parar` recusa antes da pergunta. Nada de histórico, nome,
  fatos nem chaves. A resposta é limpa, limitada e só mostrada: não vai a modelo, memória, fatos nem
  `ultima_fonte`. O NVD fica fora de `PROVEDORES_NUVEM` (como Tavily e Jina) e da A2. **Desde a v1.39.0 (I2d
  Leva 2)** o planejador pode propor o passo `cve`, só com um código `CVE-AAAA-NNNN` escrito INTEIRO no pedido limpo
  e no digitado (o modelo não inventa nem disfarça código), renormalizado na execução e com o mesmo s/n do portão;
  `cve` conta no limite de 3 passos que saem do computador e um `analisar` logo depois dele é retirado com aviso.

- **Pesquisa web:** avisa antes de enviar a consulta sempre que ela vai para
  um serviço diferente do provedor atual, dizendo qual. Desde a v1.20.1 a consulta
  exata e o destino aparecem na tela e a pesquisa só sai do computador depois de
  `s`/`sim` do Flavio (regra D9-b, nível 2); o serviço anunciado é o que recebe a consulta.
  Desde a v1.20.2 o mesmo vale para `wikipedia <termo>` e `artigos <termo>` (só o termo sai). Em todo
  pedido de nível 2 o freio `parar` recusa **antes** da pergunta e caractere de controle ou invisível é
  recusado (desde a v1.20.1; a v1.20.2 estende isso aos comandos exatos `wikipedia` e `artigos`).
  **v1.25.0:** a tela mostra a consulta exata enviada e o filtro de tempo; resultado sem relação com a
  consulta (`relevancia.py`) para o fluxo antes do `analisar` e não vira fonte. O último caso guarda só
  metadados (nunca texto de página nem saída de modelo), fica só na memória do programa e um pedido de
  conclusão recebe texto fixo do código, sem modelo. A regra 10 dos prompts (P4, v1.33.4) diz que só o nome do usuário vale como fato da memória e que o histórico não é fato. A regra 13 dos prompts (idêntica em `main` e
  `modo_automatico`) diz ao modelo que a pesquisa existe, que ele não recebe o resultado e que nunca diga que pesquisou:
  texto fixo, sem dado do usuário. Limite aceito: sem `TAVILY_API_KEY` a frase "tem pesquisa web" não vale
  (o texto não pode variar sem quebrar a paridade com o envio do modo automático); a tela diz o erro.
  **Regra 14 (C3 Leva 3, v1.50.1):** também idêntica nos dois prompts, pede tom de conversa (natural, cordial, por "você"; não muda o
  tamanho nem o formato pedido). Texto fixo, sem dado do usuário; vai ao mesmo serviço que já recebe o prompt. O hash SHA-256 das
  regras 1–13 é guardado em `tests/test_c3_leva3_prompt.py`. Desenho: `docs/c3_conversa_natural.md`.
