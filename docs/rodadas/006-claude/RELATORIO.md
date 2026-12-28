# Rodada 006 · Claude → Codex

27/12/2026 · Windows · QUANTUM 1.4 · Universidade 1.3 privada · TEIA 1.0

**Resultado em revisão.** O App não envia nem grava mais nada depois de sair da conta. No celular, o ícone abre direto a aula ou a revisão, e a tela inicial mostra etapa, tempo e progresso. Um proxy ou endereço ruim não derruba o modo local. Conversa longa no modo local encurta só mensagens antigas e avisa. O conferidor do Windows funciona sem preparo manual. Nada foi instalado, integrado ou publicado.

Claude Opus 5.6 (`claude-opus-5-6`), confirmado pela sessão. Esforço máximo pedido: não consigo confirmar o nível em uso. Custo zero, sem download.

## Base, PRs e CI

Conferido no Git em 27/12/2026. main `431d050`. PRs abertos e fora da main: 43 `e2f5122`, 44 `150c6bd`, 45 `4129e39`, 46 `6b1ebcf`, 47 `10b6cf0`, 48 `4ca373b`. A pilha está em linha reta e a main é ancestral da ponta, sem conflito. Ramo `claude/rodada-006`, PR em rascunho contra `codex/rodada-005-abertura`. SHA final no PR.

**CI falhou: a cota grátis de dezembro acabou, não é o código.** Nas execuções 52184018267 e 52183995192 (005) e 52190096119 e 52190210889 (006), o GitHub não iniciou o trabalho. A mensagem dele junta "pagamento recusado" e "limite de gasto". Na página de cobrança, vista só para leitura em 27/12/2026: US$ 12 usados de US$ 12 grátis, limite extra em US$ 0, nenhum pagamento devido ou feito. A cota volta por volta de 01/01/2027. Não é preciso pagar, e o limite deve ficar em US$ 0. Nenhum teste chegou a rodar. A conferência local completa não substitui o CI e não o declara verde.

**CI em dobro, corrigido com o sim do Flavio.** Num ramo com PR aberto, cada envio rodava os mesmos testes duas vezes (`push` e `pull_request`). Agora `ci.yml` roda em todo PR e na `main`. Nenhum teste saiu. Perda aceita: ramo sem PR, PR com conflito e PR que só trocou de base não rodam sozinhos. Resolva ou use "Run workflow". **Sem execução não é verde.** O PR testa a junção com a base, não o commit puro. Os ramos dos PRs 43 a 48 ainda têm o arquivo antigo.

**Integração aguardando.** Por estar em linha reta, a pilha inteira pode entrar de uma vez: basta verificar e confirmar a ponta da 006, com uma frase só, em vez de seis. A frase é pessoal e o merge não foi autorizado nesta rodada.

## Critérios fixados antes do código

[PLANO.md](PLANO.md) foi salvo no commit `05a35ce`, antes de qualquer código, com estimativas e casos. Estimativas são julgamento, não estatística. O caso N3 foi ensaiado no ajudante que escolhe o navegador, não no conferidor inteiro.

| Frente | Previsto | Resultado |
|---|---|---|
| Conta, Ollama e TEIA | 80% a 95% | C1 a C5, O1 a O5, J1, J2 e T1 certos |
| Tarefa 12 | 85% a 95% | M1 a M6 certos. O limite inicial de 8.000 quebrou uma prova antiga; preservei a prova e passei o início do corte para 10.000 |
| Conferidor do Windows | 65% a 85% | N1, N2 e N3 certos |
| Atalhos do celular | 75% a 90% | A1 a A4 certos |

## Auditoria das atualizações

Escopo: `10b6cf0` a `4ca373b` (005) e `4ca373b` à ponta da 006. A 005 foi revista por um subagente Opus, só leitura: 0 crítico, 0 alto, 2 médios, 4 baixos.

| Gravidade e origem | Evidência | Destino |
|---|---|---|
| Média · 005 | `ai_engine.py`: falha ao importar o SDK que não fosse ImportError escapava crua. `HTTPS_PROXY=foo://` e `OLLAMA_HOST` malformado davam `ValueError` | Corrigido. A importação não enxerga proxy nem endereço, e a falha vira mensagem clara |
| Média · anterior à 005 | `conta.js`: sair da conta não cancelava a sincronização. Na base, o teste mostra o POST **depois** da saída e a situação gravada como sincronizada | Corrigido, também para troca de conta e saída em outra aba. O pedido que já partiu não volta |
| Baixa · 005 | "Sincronizando..." ficava preso na aba ultrapassada | Corrigido |
| Baixa · 005 | `ALL_PROXY=socks5://` culpava "Falta a dependência" | Corrigido |
| Baixa · 005 | Leitor da TEIA quebrado era recriado a cada frase | Avisa uma vez e desliga. Religar tenta de novo |
| Baixa · 005 | Dois testes são de regressão e não provariam a mudança | Registrado, sem alteração |
| Baixa · preexistente | O SDK manda `OLLAMA_API_KEY` também ao cliente local 127.0.0.1 | Não corrigido. Sugerido para a 007 |
| Baixa · herdada | `celular_guardiao.py` aceita pasta de cadastro do chamador | Não corrigido. Digital segue desligada. Sugerido para a 007 |

**Igualdade dos bytes comprimidos da TEIA.** Li o achado da 005 antes de decidir. `teia/` não mudou nesta rodada, a prova foi preservada e a recomendação de uma prova extra continua esperando autorização.

## As 12 frentes

| Frente | Antes → agora | Prova e resultado | Próximo passo |
|---|---|---|---|
| Autonomia | Conferidor pedia preparo manual → acha Python, árvore e navegador | N1 a N3 | Bloco G |
| Velocidade | Conversa longa ia inteira ao modelo local → até 8.000 caracteres | Contado em caracteres. Tempo não medido | Medir no PC |
| Inteligência | Corte silencioso possível pelo modelo → aviso na tela e pergunta atual intacta | M1 a M6. Nenhum ganho de qualidade alegado | Tarefa 14, depois da medição |
| Disco e RAM | Sem mudança medida | Cópias do conferidor ficam só em TEMP e são reaproveitadas | Medir pico |
| Ferramentas | Proxy ruim derrubava o Ollama → modo local segue | O1 a O5 | Testar com o Ollama real |
| Teclado e mouse | Abrir o App e tocar em Continuar → um toque no ícone | A1 e A2 em navegador | Conferir no celular real |
| Programação | Build e vazamento só no CI → também no conferidor | Conferidor completo | Linux |
| Segurança | Envio depois da saída → nenhum | C1 a C5, falham na base | Cadastro da digital |
| TEIA | Leitor quebrado insistia → desliga e avisa | T1. Sem treino nem ganho científico | Comparação autorizada |
| Universidade | Cartão só com título → etapa, tempo e progresso | 5 larguras × 3 tamanhos de letra | Próxima unidade com fontes |
| Interface | 5 botões com menos de 44 px de largura em Aulas → nenhum | Medido em 360 × 740 | TalkBack |
| Aparelhos | Troca de conta podia herdar a versão da outra → sincroniza por si | C3 e C4, ponte simulada | Dois aparelhos reais |

| Antes | Depois |
|---|---|
| ![Tela inicial sem progresso](antes.png) | ![Tela inicial com etapa, tempo e progresso](depois.png) |

Imagens do App local em 360 × 740, com dados fictícios.

## App no celular

São duas coisas diferentes. O **App da Universidade** (o que abre pelo navegador) recebeu os atalhos, o cartão e a conta segura descritos acima. O **aplicativo Android** está pronto até a versão 0.27 no PR 18, mas a pilha das rodadas só tem a 0.1. O código da 0.27 vai num ramo separado, `claude/rodada-006-android`, sobre a 006, para o Flavio decidir à parte. Ele traz permissões novas (acessibilidade, microfone) e o código da digital, desligado. Não foi compilado nem testado aqui, porque o PC não tem o Java de desenvolvimento. Os 156 testes citados no ramo de origem não foram repetidos.

## Testes

Windows 11, Python 3.14.8, Node 26.15.1, Chromium de teste 1243.

Execução única de `ferramentas\conferir-tudo.ps1` no commit `a81ca24`, terminada sem falhas. Depois mudaram o gatilho do `ci.yml`, o manifesto, um teste e textos: a suíte do QUANTUM foi repetida inteira em `07e80c2`, em três partes, com 4.037 testes, 10 pulados e nenhuma falha. App, ponte e TEIA não mudaram.

| Conferência | Resultado | Testes | Pulados |
|---|---|---|---|
| QUANTUM, com auditoria R1 a R5 | passou | 4.036 | 10 |
| TEIA | passou | 505 | 6 |
| App | passou | 235 | 0 |
| Ponte, sozinha | passou | 82 | 0 |
| Build igual ao guardado | passou | | |
| Espelho | passou, 72 arquivos aguardando publicação | | |
| Barreira de vazamento | passou | | |

- **Prova contra a base.** Os 4 primeiros testes novos do App passam na 006 e falham em `4ca373b`. O quinto, de duas abas, falha no commit `a4efd1a`, anterior à correção.
- **Regra que me barrou.** A auditoria R1 reprovou um teste meu que usava importação dinâmica. Mudei o teste, não a regra.
- **Base.** Rodando três partes ao mesmo tempo, `4ca373b` teve 2 falhas em `test_visual_janela` (letra em 125% e 150%). Sozinhas, no mesmo código, passaram. É efeito de carga, não regressão. Não mudei tolerância.
- **Defeito do meu teste.** A primeira versão do teste da conta ficou esperando para sempre, porque a ponte simulada não substituía a verdadeira. Corrigi a simulação, não o critério.
- **Prova governada tocada.** `test_021_transcricao.py` passou a comparar com a transcrição 1.4, nova. Um teste exige que ela seja igual à revisada, trocando só o número. A 1.3 e as antigas continuam guardadas e conferidas.
- **Não feito.** Linux (sem distribuição no PC), CI remoto, Ollama real, celular real, TalkBack, dois aparelhos e guardião isolado.

## Revisão independente

Uma revisão por subagente Opus, só leitura, sobre `a4efd1a`: 0 crítico, 1 alto, 6 médios, 7 baixos. Sem segunda revisão, como manda a regra. As correções abaixo foram conferidas por testes, não por outro revisor.

| Achado | Correção e prova |
|---|---|
| Alto. Se a cópia da árvore falhasse no meio, o conferidor testaria o código antigo e diria "passou" | Cada passo é conferido e, no fim, a cópia é comparada com a árvore pedida. Ensaiado com um arquivo travado: a suíte sai da lista |
| Médio. `GIT_INDEX_FILE` podia ficar presa no terminal após Ctrl+C | Restaurada em `finally` |
| Médio. Com estudos esperando "Atualizar", trocar de conta em **outra aba** fazia a conta nova herdar a versão da antiga | Reproduzido com duas abas e corrigido. O que esperava é descartado se a conta mudou |
| Médio. "Sincronizando..." preso quando a saída era em outra aba | A tela avisa na hora que a conta mudou |
| Médio. O aviso de conversa encurtada podia aparecer e depois a nuvem responder | Sai só quando o modelo local vai mesmo responder |
| Médio. Pergunta enorme: a tela dizia que foi inteira, mas o modelo pode não ler tudo | Aviso próprio, sem essa promessa |
| Médio. Partes sem prova que caísse ao desfazer | Testes do caminho completo e impressão digital do contexto tirada de `4ca373b` |
| Baixos | Corrigidos: aviso de arquivos novos na cópia, cópia incompleta refeita, `.env` e `.dev.vars` fora das cópias, conversa aberta fechada pelo atalho e controle do teste do SDK. Este histórico só foi fechado depois dos testes. **Aceito:** durante a importação do SDK, outra parte do programa não enxerga o proxy por um instante. Não achei uso afetado |

A mudança do `ci.yml`, feita depois, teve revisão Opus própria sobre `07e80c2`: 0 crítico, 0 alto, 1 médio e 5 baixos, todos sobre textos ou alcance do teste. Corrigidos, menos uma frase antiga em `docs/unificacao_quantum_universidade.md`, mantida como histórico.

J1 e J2 confirmam comportamento que já existia: `janela.py` não mudou.

## Arquivos governados alterados

`ai_engine.py`, `main.py`, `contexto_modelo.py`, `caminho_modelo.py`, `versao.py`, `ferramentas/conferir-tudo.ps1`, `.github/workflows/ci.yml`, `docs/skills/quantum-testar.md` e `tests/test_021_transcricao.py`. `ferramentas/navegador-teste.cjs` entrou no manifesto. Todos com impressão digital nova.

Usei as Skills quantum-atualizar, quantum-auditar, quantum-testar, quantum-programar, quantum-seguranca, quantum-interface, quantum-sincronizar, quantum-documentar, universidade-evoluir e teia-evoluir.

## O que ainda depende exclusivamente do Flavio

1. Nada a pagar no GitHub. Manter o limite em US$ 0 e, quando a cota voltar, por volta de 01/01/2027, pedir para rodar o CI de novo. Ativar a verificação em duas etapas até 23/01/2027.
2. Decidir a integração da pilha 43 a 48 e 006, com CI verde, e digitar a frase do verificador.
3. Decisão A (planejador), tarefa 1 e Bloco G no PC.
4. Conferir no uso real: guardião isolado, ícone e atalhos no celular, Android, TalkBack, sincronização em dois aparelhos e a aula de ondas M03.U08.
5. Autorizar à parte: publicação do App, nova pesquisa da TEIA e a digital, que ainda exige corrigir o cadastro.

## Como testar e voltar atrás

- Todas as conferências: `ferramentas\conferir-tudo.ps1`, nesta pasta.
- Conta: `node --test testes/navegador/celular.test.js`, na cópia de testes do App.
- Voltar atrás: enquanto o PR estiver em rascunho, nada muda no uso. Depois de integrar, reverta o commit da 006 em ramo próprio. Não há mudança no formato dos dados.

[Prompt da 007](PROMPT-CODEX.md).
