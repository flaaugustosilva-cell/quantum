# P3 — Envios à nuvem com linha na auditoria, filtro na verificação cruzada e função `verificar` nas 4 consultas

Gerado em 25/10/2026 para fechar os achados médios e baixos remanescentes de `docs/auditoria_marco.md`
(M1, M2, B2 e B4) na trilha de governança antes da S1.

## Problema

Quatro lacunas apareciam na auditoria de marco (`docs/auditoria_marco.md`):

1. **M1 — Subida do modo automático fora do portão:** quando o modo `auto` decidia subir ao `Ollama Cloud`
   (`main.py`, `roteador_exec`), chamava `pedir_confirmacao_execucao` direto, sem passar por `PortaoAutorizacao.propor`
   nem gravar linha em `dados/quantum_auditoria.jsonl`.
2. **M2 — Verificação cruzada e Plano B sem trilha de auditoria:** `verificar_resposta` e `responder_pelo_plano_b`
   enviavam texto para outra nuvem quando as travas permitiam, mas não deixavam registro em
   `dados/quantum_auditoria.jsonl`.
3. **B2 — Verificação cruzada sem o filtro da P1:** `verificar_resposta` passava por `motivo_bloqueio_a_outra_nuvem`
   (fatos pessoais, conversa pessoal, frase "meu nome é..."), mas ainda não passava por
   `motivo_bloqueio_consulta_externa` (CPF, e-mail, telefone, chave/senha/token, caminho local) na pergunta e na
   resposta.
4. **B4 — As 4 ferramentas de `leitura_externa` sem `verificar`:** `pesquisar_web`, `consultar_wikipedia`,
   `buscar_artigos` e `consultar_cve` tinham `verificar=None`, não gerando evento `"verificacao"` no log de auditoria
   após a execução.

## Decisões tomadas (autorização permanente de 25/10/2026, regra 1)

### D1 — Subida do modo automático como ferramenta `subir_modo_automatico` (`leitura_externa`) com hash SHA-256 nos argumentos

- **Onde:** `modo_automatico.py` (`criar_ferramenta_subir_modo_automatico`, incluída em `registro_modo_automatico`) e
  `main.py` (`Nucleo.__init__` e `roteador_exec`).
- **Escolha:** registrar `subir_modo_automatico` como ferramenta de risco `leitura_externa`, `exige_confirmacao=True`,
  `destino="Ollama Cloud"`, com argumento obrigatório `hash_pergunta` (SHA-256 hexadecimal de 64 caracteres da pergunta,
  calculado por `hash_pergunta_nuvem`).
- **Por quê:** o `PortaoAutorizacao.propor` grava o evento `"proposta"` em `dados/quantum_auditoria.jsonl` **antes** do
  `s/n`. Se o argumento da ferramenta fosse o texto bruto da pergunta, uma pergunta da cauda que o Flavio negasse no
  `s/n` (justamente por conter algo pessoal) ficaria gravada em texto claro no log de auditoria. Passando apenas
  `hash_pergunta` nos argumentos da ferramenta:
  1. `dados/quantum_auditoria.jsonl` registra `"destino": "Ollama Cloud"`, `"argumentos": {"hash_pergunta": "..."}` e
     `"motivo"`, nunca o texto da pergunta nem da resposta;
  2. na tela, antes do `Executar? (s/n): `, `main.py` e `simular(hash_pergunta)` continuam exibindo o texto exato da
     pergunta e o prefixo do hash (`D9-b`);
  3. `simular` e `executar` revalidam que existe pergunta pendente no `Nucleo`, que o hash bate com a pergunta pendente,
     que `decidir_rota` autoriza `PORTA_NUVEM` e que `motivo_bloqueio_consulta_externa` retorna `None` (chamada avulsa a
     `portao.propor("subir_modo_automatico", ...)` sem pergunta pendente válida falha em `simular` antes do `s/n`);
  4. se o Flavio apertar `Ctrl+C` no `s/n`, `self.interrupcao_confirmacao["ocorreu"]` relança `KeyboardInterrupt` em
     `roteador_exec`, cancelando o turno sem chamar o modelo local nem gravar na memória;
  5. se o provedor de nuvem lançar `ErroProvedor`, `executar` devolve `{"success": False, ...}` (fazendo `verificar`
     registrar `"verificacao": "falhou"` na auditoria) e `roteador_exec` suspende novas subidas na sessão e desce para
     `MODELO_LOCAL_INTELIGENTE`.

### D2 — Linha na auditoria para Plano B e verificação cruzada via `autorizacao.auditar_envio_nuvem`

- **Onde:** `autorizacao.py` (`hash_pergunta_nuvem` e `auditar_envio_nuvem`) e `main.py` (`responder_pelo_plano_b`, `verificar_resposta` e `Nucleo._processar`).
- **Escolha:** concentrar a gravação na função de módulo `auditar_envio_nuvem` em `autorizacao.py` (único módulo autorizado pela regra R4 de `auditoria_codigo.py` a gravar em `dados/quantum_auditoria.jsonl`, mantendo inalterado o conjunto de métodos públicos de `PortaoAutorizacao` exigido por `test_t12_autorizacao.py`), exigindo `hash_pergunta` em formato SHA-256 hexadecimal de 64 caracteres (`^[0-9a-f]{64}$`).
- **Por quê:** garante por construção que nenhum texto claro de pergunta ou resposta entre em
  `dados/quantum_auditoria.jsonl` (qualquer string que não seja um SHA-256 hex de 64 chars levanta `ValueError`),
  respeita o freio (`se _freio` ativo, levanta `RuntimeError`) e mantém a regra "sem auditoria, nada executa": quando
  `portao` é fornecido a `responder_pelo_plano_b` ou `verificar_resposta`, uma falha de disco ao gravar a auditoria
  (`OSError`) aborta o envio antes de chamar a outra nuvem. O registro grava `"evento": "envio_nuvem"`, `"origem"`
  (`"plano_b"` ou `"verificacao_cruzada"`), `"destino"`, `"hash_pergunta"`, `"motivo"` e `"resultado"`.

### D3 — Filtro da P1 na verificação cruzada (`motivo_bloqueio_verificacao_cruzada`)

- **Onde:** `privacidade.py` (`motivo_bloqueio_verificacao_cruzada`) e `main.py` (`verificar_resposta` e
  `Nucleo._processar`).
- **Escolha:** criar `motivo_bloqueio_verificacao_cruzada(fatos, pergunta, resposta=None, historico=None)` que executa:
  1. `motivo_bloqueio_a_outra_nuvem(fatos, pergunta, resposta, historico)` (mantendo intactos os motivos e textos da
     T4e e da B5);
  2. `motivo_bloqueio_consulta_externa(fatos, texto)` sobre `pergunta` e sobre `resposta`, devolvendo
     `"a pergunta ou a resposta parece ter <motivo>"` (CPF, e-mail, telefone, chave/senha/token, caminho local, valor de
     fato pessoal).
- **Por quê:** fecha a assimetria apontada no achado B2 sem alterar o contrato das funções existentes
  (`motivo_bloqueio_a_outra_nuvem` e `bloqueia_envio_a_outra_nuvem`), preservando 100% dos testes golden de T4e e B5 e
  exibindo ao Flavio `ℹ️ Verificação pulada: a pergunta ou a resposta parece ter <motivo>; nada foi enviado à outra nuvem.` (texto reescrito na v1.50.4 para `ℹ️ Não pedi a conferência de outra nuvem: a pergunta ou a resposta parece ter <motivo>. Não mandei nada para lá.`).

### D4 — Função `verificar` nas 4 ferramentas de `leitura_externa`

- **Onde:** `main.py` (`_executar_pesquisa_web`, `_executar_fonte_cientifica`, `_executar_cve` e
  `registro_leituras_externas`).
- **Escolha:** fazer os executores devolverem o dicionário `resultado` e adicionar `verificar(args, resultado)` nas 4
  ferramentas (`pesquisar_web`, `consultar_wikipedia`, `buscar_artigos`, `consultar_cve`), conferindo:
  1. `isinstance(resultado, dict)` e `resultado.get("success") is True`;
  2. `isinstance(resultado.get("answer"), str)` não vazia;
  3. correspondência entre o argumento aprovado (`consulta`, `termo` ou `normalizar_codigo(codigo)`) e
     `resultado.get("query")`;
  4. em `pesquisar_web`, se `resultado.get("relevancia")` for dicionário, `relevancia.get("ok", True) is True`.
- **Por quê:** toda execução das 4 consultas externas passa a gerar o evento `"verificacao"` (`"ok"` ou `"falhou"`) em
  `dados/quantum_auditoria.jsonl`, completando o ciclo `proposta → confirmacao → resultado → verificacao` do portão v2.

## Limites conhecidos

- O hash SHA-256 em `dados/quantum_auditoria.jsonl` permite correlacionar um turno quando já se conhece a pergunta exata,
  mas não expõe o conteúdo da pergunta nem da resposta em texto claro no arquivo de auditoria.
- Em chamadas diretas de teste unitário a `responder_pelo_plano_b` ou `verificar_resposta` sem passar `portao`, usa-se
  o helper `auditar_envio_nuvem` apontando para o arquivo padrão (protegido pelo sentinela de testes em `tests/`).
