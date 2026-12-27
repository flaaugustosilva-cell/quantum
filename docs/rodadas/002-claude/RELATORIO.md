# Rodada 002 · O caminho do modelo em módulo próprio

**27/12/2026 · Claude → Codex · QUANTUM 1.1, TEIA 1.0 e Universidade 1.0 · Proposta para revisão**

## O que muda para você

- **`status` mostra o que saiu do computador.** Depois de uma pergunta, o comando `status` (menu **Ajustes → Como estou
  funcionando**) diz quem respondeu, por quê, o que saiu e para onde, e como terminou a conferência por outra IA.
- **O plano B ficou mais cuidadoso.** Se você disse um nome só na conversa com um serviço e repete esse nome na pergunta,
  o QUANTUM não propõe mais mandar a pergunta à outra nuvem.
- **O resto deve funcionar igual.** A maior parte do trabalho foi arrumar o código por dentro.

## Objetivo, base e configuração

- **Objetivo:** prioridade 5c do backlog. Separar a escolha da rota, o plano de reserva e a verificação das respostas em
  módulo próprio, com testes antes e depois, e tratar o que a auditoria mostrasse nesse caminho.
- **Base:** `e2f5122fc508502f755b83a93dd15b7cd3b03297`, ramo `codex/rodada-001-comandos`, PR 43, ainda em revisão. A `main`
  conferida é `431d050`. **Ramo:** `claude/wonderful-franklin-7hm1d4`. O hash final fica no PR e no chat.
- **Dependência:** este PR sai contra o ramo da 001. Depois que a 001 entrar, redirecionar para a `main` e validar de novo.
- **Configuração pedida:** modelo mais capaz disponível e esforço máximo. O que pôde ser confirmado foi dito no chat.
- **Estimativa feita antes:** 55% a 75% de separar sem mudar o comportamento (a faixa do backlog; julgamento, com dois
  casos parecidos no histórico: a porta de ação e a 5a/5b). **Resultado:** separação igual em tudo o que foi comparado.

## Auditoria das atualizações da 001

Comparação de `431d050` com `e2f5122`: 2 commits, 27 arquivos, 1.085 linhas a mais e 674 a menos.

| Ponto pedido | Como foi conferido | Resultado |
|---|---|---|
| Tabelas de comandos, confirmações, freio | 1.418 sequências de comandos rodadas nas duas versões, com rede simulada | 8 diferenças, todas no texto de `ajuda`, como planejado |
| Busca da ajuda e buscas incompletas | As mesmas sequências e os testes da 001 | Local, sem executar comando nem ir à conversa |
| C4 (`melhorar frase`) e T28 (`propor melhorias`) | Leitura do código e sequências próprias | Tratamento explícito preservado |
| Commits e hashes | Git e API do GitHub | PR 43 aberto, em rascunho, cabeça `e2f5122` |
| CI | Trabalhos e anotação do GitHub | **Não rodou.** O GitHub recusou iniciar os trabalhos por pagamento ou limite de gasto da conta |

### Parecer de governança da 001

Feito pelo Claude, como o prompt pediu. **Nenhum achado crítico ou alto.** Observações baixas, sem bloqueio:

1. "Revisada pelo Claude Opus" saiu de `docs/regras/fluxo-e-limpeza.md` e continua em `docs/regras/governa-o-sistema.md`.
   Vale a mais restritiva.
2. A autorização permanente do `CLAUDE.md` agora cita os agentes do `AGENTS.md`, o que inclui o Codex. O Flavio deve saber disso
   ao digitar a frase.
3. O número mínimo de testes do manifesto (3.590) está bem abaixo do total atual. Perder uns 300 testes não seria notado por ele.
4. A conferência de versão aceita agora o formato X.Y. Coerente com a nova numeração.
5. Há títulos antigos ("v1.51.2") em `docs/regras/arquitetura-resumo.md`.

Este parecer não substitui a frase do Flavio no verificador.

## Achados desta rodada

| Gravidade | Achado | Tratamento |
|---|---|---|
| Média, já existia | O plano B decidia sem olhar as mensagens recentes. Um nome dito só ao Groq podia ser proposto ao Ollama Cloud (sempre com `s`/`n`). A `ARQUITETURA.md` já dizia que essa checagem existia. | Corrigido. O antes e o depois estão no teste `plano_b_nome_dito_no_historico`. |
| Baixa, já existia | As funções que enviam a subida, o plano B e a verificação confiavam só em quem as chamava. | Agora recusam se rodarem fora da porta de ação. |
| Baixa, já existia | Um teste da ponte ("dois envios juntos") falha às vezes com a máquina ocupada: 11 de 12 vezes com seis cópias ao mesmo tempo, nenhuma em 3 vezes com a máquina livre. O teste troca a espera real por uma muito curta. | Registrado em **Depois**. A pasta `ponte/` está fora desta atualização. |

## Mudanças

1. **Separação (commit `7e8a535`), sem mudar comportamento.** `main.py` foi de 5.476 para 4.225 linhas, contando as mudanças da rodada.
   - `caminho_modelo.py`: rota, subida automática, plano B, verificação, tela e gravação, em passos com nome.
   - `contexto_modelo.py`: o texto que cada provedor recebe. A nuvem só vê o que nasceu nela.
   - `canal.py`: a entrada e a saída do núcleo. `tempo_resposta.py`: a medição de tempo.
   - As chaves que os avaliadores desligam (`PLANO_B_LIGADO`, `ESCOLHA_LOCAL_LIGADA`) existem só em `caminho_modelo.py`.
     Os dois avaliadores foram ajustados e **não foram executados**.
2. **Versão 1.1 (commit `c8c3e28`).** Plano B, recusa fora da porta e o resumo no `status` (`percurso_resposta.py`).
3. **Correções da revisão (commit `db0bbb1`).**
4. **Fechamento:** histórico, backlog, estado, este relatório e o prompt da 003.

O resumo do `status` guarda só metadados, só na memória do programa. Não guarda a pergunta nem a resposta, não grava em
disco e não envia nada. Não há comando novo, porque o backlog pede para esperar a integração da 5a. Não há permissão,
destino de rede nem local de gravação novos. O `autorizacao.py`, o guardião e a porta de ação não mudaram.

**Manifesto:** de 153 para 160 arquivos. O mínimo de testes e as regras de auditoria continuam iguais.
**Provas congeladas:** nenhuma foi regravada. Na transcrição revisada da 02.1 mudou só o número da versão.

## Testes

| Verificação | Resultado |
|---|---|
| Suíte do QUANTUM, Linux com desktop | 3.902 testes: 3.896 passaram, 6 pulados, nenhuma falha. 24 são novos |
| Antes e depois do caminho do modelo | 57 sessões gravadas em `e2f5122`: tela, perguntas, rede, auditoria, memória e registros. 56 iguais byte a byte; 1 muda de propósito (o plano B) |
| 1.418 sequências de comandos | Iguais entre a base e o código final, fora o número da versão |
| O que o `status` diz × a rede simulada | Batem nas 57 sessões |
| Defeitos plantados de propósito | 14 de 14 pegos pelos testes. Na primeira tentativa, 2 de 10 escaparam e ganharam teste |
| Auditoria do código, R1 a R5 | Zero achados, nenhuma regra incompleta |
| TEIA, com GCC e OpenMP | 505 de 505 |
| App, Node 22 e Chromium | 226 de 226. Reconstrução idêntica, espelho sem problema, 71 arquivos aguardando publicação |
| Ponte | 82 de 82 com a máquina livre; ver o teste intermitente acima |

Os 6 pulados dependem do Windows ou de um recurso ausente neste ambiente. **Não testado:** Windows, guardião
isolado, janela no PC, Android, modelos e serviços reais, medições e a exportação pública (precisa do repositório público).

```powershell
python -m unittest discover -s tests -t . -v
python -m unittest tests.test_caminho_modelo tests.test_rodadas tests.test_020_governanca
python -c "import auditoria_codigo as a; r = a.auditar(); print(r['contagem'], r['incompleto'])"
```

## Revisão independente

Um revisor separado, só de leitura, examinou uma vez o código e os documentos dos dois primeiros commits.
**0 crítico, 0 alto, 3 médios e 7 baixos.** Os três médios eram no texto novo do `status` e foram corrigidos:

1. Não dizia que o nome vai junto quando foi dito ao serviço. Agora diz, e um teste confere com a rede.
2. Um erro inesperado depois do envio podia virar "nada saiu". Agora cada envio nasce como "pode ter saído".
3. Depois de uma pesquisa, o resumo da pergunta anterior podia confundir. O título agora diz o que não entra.

Dos baixos, corrigi os textos imprecisos, o parâmetro opcional do plano B, a lista da barreira de vazamento e os documentos.
Dois ficaram em **Depois** por mudarem transcrição ou prompt medido: o aviso do plano B e a descrição de `status` na ajuda.
As correções e este fechamento **não tiveram segunda revisão**, como manda a regra. O revisor não rodou testes.

## Riscos e limites

- O contexto, o plano B e a verificação passam agora por arquivos novos. O risco principal é uma diferença que só
  apareça no Windows ou com um serviço real.
- O resumo do `status` cobre conversas. Pesquisas, análises e outros comandos mostram o próprio envio na hora.
- O filtro de nomes erra para o lado seguro: depois de "sou estudante de física", a palavra "física" pode impedir o plano B.

## Como conferir no PC

1. Abra o QUANTUM neste ramo e digite `versao`. Deve aparecer 1.1.
2. Pergunte `o que é um elétron?` e depois digite `status`. Deve dizer que nada saiu do computador nessa pergunta.
3. Se quiser testar a nuvem, use `usar groq`, faça uma pergunta sem dados pessoais e digite `status` de novo.
4. Rode `ferramentas\verificar-antes-de-juntar.ps1`.

**Para voltar atrás:** volte ao ramo anterior. Não há mudança no formato dos seus dados.

## Decisões do Flavio e situação

- Resolver o pagamento ou o limite de gasto do GitHub para o CI rodar. A regra atual pede CI verde para juntar.
- Integrar primeiro a 001 e depois a 002, cada uma com teste no PC, verificador e frase.
- Continuam pendentes as decisões A a F do backlog e os itens de parada.

**Situação:** em revisão, não integrada. **Próxima prioridade:** 6, a ficha única de ferramenta, com o Codex.
Prompt da próxima rodada: [PROMPT-CODEX.md](PROMPT-CODEX.md).
