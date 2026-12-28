# Rodada 003 · Uma ficha por ferramenta

27/12/2026 · Codex → Claude · QUANTUM 1.1, TEIA 1.0 e Universidade 1.0 · Proposta em revisão

## Resultado

A tarefa 6 reuniu os dados usados por 62 entradas de ajuda, 61 itens de menu, 17 entradas do planejador e 31 ações do portão. O código confere os nomes e riscos antes de abrir a porta de ação. Nenhum comando, aprovação, destino ou permissão foi acrescentado. A versão continua em 1.1 porque o uso e as transcrições continuam iguais.

## Auditoria das atualizações e testes

### Base e critérios definidos antes da mudança

Codex baseado em GPT-6. Foram pedidos o modelo mais capaz e esforço máximo. A sessão não permite comprovar a seleção máxima nem o esforço. Sem serviço contratado ou gasto adicional.

- Repositório privado. A main continua em `431d050`. O PR 43 em rascunho aponta para a main, com `codex/rodada-001-comandos` em `e2f5122`. Conferi a dependência sem repetir a auditoria da 001.
- O PR 44, também em rascunho, aponta para a 001. Comparei `e2f5122..150c6bd` (45 arquivos). A 003 está em `codex/rodada-003-ficha`, sobre `claude/wonderful-franklin-7hm1d4`, commit `150c6bdcda54d427010274dd06f101669d819210`. O PR e o chat registram a ponta da 003.
- Estimei 55% a 75% de preservar o comportamento. Julgamento com três precedentes (porta de ação, 5a/5b e 5c), impacto indireto alto nas habilidades 3 e 10. Critérios fixos de igualdade dos prompts, transcrições, registro, riscos e confirmações, sem comando ou permissão nova. O maior risco era confundir nível do plano com autorização.

### Revisão da 002

1. **5c, 7e8a535.** Comparei o antigo `main.py` com os quatro módulos. As três funções de contexto e as oito de tempo têm a mesma árvore sintática. Conferi a entrada e a saída em `canal.py` e a reorganização da rota em `caminho_modelo.py` com as sessões simuladas. Em `contexto_modelo.preparar_contexto`, a nuvem filtra a origem antes de selecionar o histórico e o nome exige a mesma origem.
2. **Privacidade, c8c3e28.** O defeito médio anterior do nome no histórico está corrigido. Em `caminho_modelo.py`, linhas 146–165 e 788, o plano B consulta o histórico do serviço atual antes da proposta. A reserva recebe o contexto dela. A subida (448) e as duas chamadas de `envios_reserva.py` (153 e 175) exigem autorização da ação. As recusas fora da porta passaram.
3. **db0bbb1.** Revalidei as três correções médias do resumo. `percurso_resposta.py` descreve o nome quando aplicável e começa cada envio como possível. `caminho_modelo.py` abre a anotação antes das chamadas de conversa (565), subida (713) e reserva ou conferência (236). `main.mostrar_status` delimita a última conversa. As provas incluem interrupção, erro inesperado, pesquisa posterior e comparação com a rede simulada. Os metadados ficam em memória.
4. **Avaliadores, só leitura.** Em `avaliar_roteiro.py` e `avaliar_t21.py`, os dois interruptores apontam para `caminho_modelo` e a impressão para `canal.print`. As consultas efetivas estão nesses módulos. As referências à análise e ao motor continuam no núcleo. Não executei os avaliadores.
5. **150c6bd.** Conferi passagem, versões e pendências. O histórico resumido da 002 pode dar a entender que as 57 sessões finais são iguais às da 001. São 56 iguais e uma diferença intencional, o nome no plano B. Não alterei a prova nem o histórico anterior.

Nenhuma regressão crítica ou alta identificada nesse escopo. As sobras baixas continuam no início de Depois em BACKLOG-REFERENCIA.md. Mudar os avisos ou o texto de status agora alteraria a referência. O filtro conservador de nomes, a resposta com texto nulo e a instabilidade da ponte seguem separados.

### O que mudou sobre 150c6bd

- `botoes_janela.py` mantém as fichas imutáveis, a ordem dos botões e as exceções. `comandos.py` deriva a lista, a ajuda e as entradas do plano. `planejador.py` conserva o catálogo somente para leitura e os validadores. A ordem do menu é independente da ordem medida do plano.
- `main.FICHAS_NUCLEO` completa a ficha de nota no único ponto de integração permitido pela T29. Na abertura, `main._montar_porta` recebe do núcleo os riscos esperados. `comandos.conferir_registro` recusa falta, sobra, troca de nome ou de risco antes de criar a porta. Os executores e suas definições de segurança continuam independentes. A ficha nunca concede uma permissão. Por exemplo, ler página e pesquisar têm nível 2 no plano, mas ler ainda exige a frase.
- `tests/test_fichas.py` acrescenta sete testes. Atualizei ARQUITETURA.md, PROJETO.md, docs/regras/governa-o-sistema.md, a lista de exclusão de ferramentas/verificar_vazamento.py e o manifesto (160 para 161 arquivos, mínimo mantido). Histórico, backlog, estado e passagem acompanham o código. Sem mudanças em TEIA, ponte, App ou nas provas anteriores.

### Evidências

Antes de editar a produção, calculei sete SHA-256 em `150c6bd` e rodei a prova nessa base. Acrescentei depois uma oitava referência usando os módulos originais da mesma revisão em pasta temporária. Todas coincidem. Pedido fixo em UTF-8, sem modelo.

| Texto | SHA-256 |
|---|---|
| Planejador | `96d40af212c1b261c164e2a130db625326637e7e7307fb8bffb5ddd411af612b` |
| Melhorar frase | `f50b803b7ec1505e8e2a2c24bc580e0f74a27adc84d10b13bba4761562713514` |
| 57 sessões de e2f5122, reproduzidas em memória e iguais ao arquivo congelado | `18610311622ae7cd078380b9a4ba95ee8a170b58168855bb38e27ba048d7ff7e` |
| 57 sessões de 150c6bd e da 003, idênticas entre si | `154283c707af9d5eb82c83875eeeef9b3f53cc81d90fe93272513b6d80814ae5` |

Para repetir a comparação, use os módulos de cada revisão com o mesmo gerador de testes da 002. Calcule em memória com `python -c "from tests import transcricao_caminho_modelo as t; import hashlib; print(hashlib.sha256(t.gerar().encode()).hexdigest())"`. Não indique arquivo de saída.

### Revisão independente e correções

Uma revisão de leitura pelo subagente Codex `revisao`, sem testes. Zero críticos, zero altos, um médio e um baixo.

- Médio. A primeira divisão quebrava a lista fechada de importações do módulo de botões. Inverti a dependência e mantive o módulo puro. A prova original está intacta.
- Baixo. A ajuda sem busca não mostrava todas as associações de menu. A oitava referência cobre as seções, as legendas e os destinos completos.
- A suíte revelou também dois problemas de integração de gravidade média. A T29 proíbe citar o nome interno da nota no menu, por isso só o núcleo liga a ação. E cinco testes do guardião constroem portas com registros parciais. A conferência pertence ao núcleo completo. Um novo teste remove uma ferramenta do núcleo simulado e exige recusa. Mantive as provas de isolamento e de montagem originais.
- Não houve segunda revisão. **Falta a revisão de governança pelo Claude Opus** sobre o resultado final, inclusive as correções posteriores.

### Validação local

Linux, Python 3.14.10 com requirements-lock.txt, Xvfb e Xfwm4, Node 24 e Chromium local. Tudo com dados fictícios e serviços simulados. A primeira tentativa no Python padrão parou na importação pela falta da dependência ollama. Usei um ambiente temporário com as 17 dependências fixadas.

| Verificação | Resultado |
|---|---|
| Python, primeira execução completa | 3.908 descobertos, 5 erros de registro parcial, 4 falhas (2 subcasos de restaurar janela sem gerenciador, formato da data no resumo e isolamento T29), 6 pulados |
| Python, conjunto corrigido | 3.909 descobertos, 3.903 passaram, 6 pulados, zero falhas e erros. R1–R5 completas sem achados. |
| Provas dirigidas | 24 da 5c na base, 192 na primeira implementação e 73 após correções, sem falhas nesses grupos. Os grupos se sobrepõem |
| R1–R5 | Zero achados e nenhuma regra incompleta. Antes, a pasta temporária node_modules do App deixava quatro regras incompletas. Retirei as dependências da árvore depois do teste |
| TEIA | 499 passaram e 6 pulados sem módulos nativos. Com GCC e OpenMP, 505 passaram |
| Universidade | 226 passaram, zero pulados. Build idêntico no Git, espelho com zero problemas e 71 pendências |
| Ponte | Primeiro 81 passaram e o navegador faltou no teste integrado. Depois 81 passaram e falhou “dois envios juntos” com o App em execução. Por fim 82 passaram, zero pulados, com Chromium e máquina livre. Não alterei o teste |

Os seis pulados do Python são cinco casos de trava com msvcrt e uma junção indisponível no Linux. Comandos usados, após preparar as dependências e o desktop de teste, na raiz do projeto ou na pasta indicada.

```sh
python -m unittest discover -s tests -t . -v
python -m unittest tests.test_rodadas tests.test_estado_atual tests.test_fichas tests.test_020_governanca tests.test_caminho_modelo tests.test_021_transcricao tests.test_item11b2_ligacao.TestRegistroReal
python -c "import auditoria_codigo as a; r=a.auditar(); print(r['contagem'],r['incompleto'])"
(cd teia && for n in 260 270 450; do gcc -O2 -shared -fPIC -fopenmp paralelo$n.c -o /tmp/t$n.so; done)
(cd teia && TEIA_NATIVE=/tmp/t260.so TEIA_NATIVE27=/tmp/t270.so TEIA_NATIVE45=/tmp/t450.so TEIA29_LIB=/tmp/t270.so OMP_NUM_THREADS=2 python -m unittest discover)
(cd universidade && python fonte/build_app.py && npm test)
python ferramentas/espelho_universidade.py conferir
(cd ponte && npm test)
git diff --check
```

### Integração e próximos passos

O [CI do PR 44](https://github.com/flaaugustosilva-cell/quantum/actions/runs/52081485311) não iniciou por pagamento ou limite de gasto segundo a anotação do GitHub. Conferir o CI da 003 no PR após o envio. Suíte local não substitui CI. Não fiz exportação pública, publicação, ensaio em Windows, guardião isolado, Android ou TalkBack. Não rodei medições, modelos ou serviços reais. A digital permanece desligada.

No PC, conferir `versao`, `ajuda buscar som` e o menu Meu PC. A busca deve indicar o caminho do áudio sem executar o comando. Rodar os testes acima e o verificador `ferramentas\verificar-antes-de-juntar.ps1`. O Flavio resolve a cobrança, testa o ambiente real, digita a frase e decide a integração. Ordem 001, 002, 003. A cada integração, conferir a nova base, redirecionar para main e validar novamente. Se houver recusa, reconciliar o histórico antes de continuar. Para desfazer antes da integração, voltar à base 150c6bd em uma árvore limpa. Não há migração de dados.

A 004 é do Claude. Verificar medições disponíveis da 1 e a decisão A antes da 7. Sem liberação, avaliar a parte da 8 que permite simulação, sem prometer qualidade medida. A 5a precisa entrar antes de qualquer comando novo. [Prompt da 004](PROMPT-CLAUDE.md).

### Complemento solicitado após a entrega técnica

O commit de implementação é `ec08069`. O complemento documental registra as [dez frentes de evolução](../../evolucao.md) no backlog e na passagem para o Claude. O objetivo é acumular ganhos verificáveis e reduzir trabalho manual. Nesta rodada há evidência de compatibilidade e da nova conferência de segurança. Não foram medidos ganhos de velocidade, consumo de recursos, autonomia, programação ou inteligência. As fichas mantiveram as ferramentas e a interação existentes. TEIA e Universidade passaram nos testes de regressão e preservaram seus marcos. O complemento não altera código, permissões ou versões.
