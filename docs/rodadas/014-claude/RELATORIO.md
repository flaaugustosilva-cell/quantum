# Rodada 014 · Claude · memória contextual e caixa da senha · 29/12/2026

QUANTUM **1.10**, ramo `claude/rodada-014`, árvore `Q014`, sobre `8de8e13` (`codex/rodada-013`). Conferido na abertura: `main` e `origin/main` em `bf7e5a7`; cópia instalada em `85163b8` (1.9). Autor Claude (Code, Sonnet 5.6; esforço não confirmável no chat). Revisão independente: Claude Opus, só leitura.

**Estimativa antes:** memória contextual 60% a 80% (impacto médio, habilidades 17 e 18; poucos casos parecidos). Caixa da senha 50% a 75% (nenhum caso parecido; a classe da janela não foi medida).

## O que mudou

- **Memória contextual** (`memoria_contextual.py`, governado). No modo local, o contexto ganha até 2 preferências sobre o jeito de responder e até 2 frases do mesmo assunto, ditas pelo próprio Flavio antes das 8 mensagens recentes. Sem evidência, nada entra. Ficam fora dado pessoal, senha, ordem, pergunta, prazo ("amanhã") e texto longo. Entra como registro da conversa, nunca como regra. Nuvem, voz em chamado e gravações não mudam. A tela avisa "↪ Lembrei …". Não cria nem apaga fato ou preferência (tarefa 13 segue parada).
- **Caixa da senha do guardião** (`ferramentas/abrir-guardiao.ps1`). Só aparecia no Alt+Tab. Causa medida no PC com a caixa do Flavio aberta: o Windows PowerShell 5.1 a prendeu à janela principal do Explorer (o script não tem janela própria), que está encoberta; a caixa nasce encoberta junto. Reproduzido com janela de teste fora da tela. O script agora mostra uma janela própria antes de pedir a senha. **O Flavio testou a caixa real pelo script da `Q014` em 29/12 e ela apareceu na tela.** O atalho só muda depois de juntar e atualizar o guardião. A primeira tentativa (trazer a caixa para cima por `user32`) não resolveria e foi retirada.
- **Frase mista** (`pedido_comum.py`): "Clique no gráfico para interpretar os dados e toque em Enviar" deixa de passar como aula.

## Comparação com dados fictícios

| Caso | Base (`8de8e13`) | Candidata |
|---|---|---|
| Frase antiga do mesmo assunto, fora das 8 recentes | não vai ao modelo | vai |
| Sem evidência ou assunto vizinho (Hooke × Ohm) | nada | nada |
| Nuvem ou provedor desconhecido | sem frase | sem frase |
| Chamado lido em voz alta | sem memória | sem memória |
| Registro estragado ou erro na seleção | não se aplica | conversa segue como antes |
| Aula + "toque em Enviar" | conversa | pedido de tela |

Não foi medido se a resposta do modelo melhora: exige modelo real.

## Auditoria das atualizações (013)

`ed63887..5051954`. O relatório da 013 declara pendentes Playwright e os testes Android; não os rodei. Na frente PC, o achado médio da frase mista foi reproduzido e corrigido. Li o diff do código Android (`android/codigo`) e do app (`universidade/app`); não revisei os testes novos linha a linha. Unitários Node: 101/101. Android e Playwright não executados. Nenhum crítico ou alto.

| Gravidade | Achado | Como reproduzir, impacto e correção |
|---|---|---|
| Baixa | `universidade/app/consulta.js`: respostas 503 (ponte desligada, cofre sem configuração, fila não respondeu) e 405 são dadas pela ponte antes de gravar, mas caem em "pode ter chegado" (`ponte/worker.js`, rota `fila`). | Com a ponte desligada, tocar no botão do computador e tocar de novo: o mesmo texto fica bloqueado até recarregar, com aviso enganoso. Tratar esses códigos de `erro` como recusa. |
| Baixa (já citada na 013) | `Atualizador.recebeu`: depois de o processo fechar, uma falha do instalador não é anotada. | A mesma versão pode ser oferecida de novo. Anotar a falha da sessão do próprio pacote. |
| Observação | `TelaAssistente`: o modo "chamado" só termina com toque em Falar, botão ou texto digitado; um atalho aberto depois segue mudo. | Erra para o lado da privacidade. Conferir no aparelho. |

Deduplicação da fila entre abas ou após recarregar depende da ponte e da fila compartilhadas: decisão do Flavio.

**PR 58:** ponta `680ea84`, rascunho, CI verde nos dois trabalhos, base ainda `claude/rodada-012`. Falta o verificador com a frase do Flavio. Não mexi.

## Revisão independente (Opus)

Sem crítico. A1, M2, M5 e B1 tratavam do ajudante, retirado depois do teste no PC (a troca por uma janela própria não passou por revisão). M1 foco: aviso no texto da caixa. M3 senha na memória: filtro R8. M4 limite dos papéis: a lembrança fica de fora perto do limite. B2 a B4: corrigidos, salvo formas como "e marca"/"e marque", deixadas fora para não recusar aulas. Não houve segunda revisão.

## CI do PR 59

Commit `3747ea4`: "Suíte do QUANTUM" e "Universidade" passaram. **Android falhou** (86 testes, 1 falha): `TelaTest.microfoneAbertoSoParaOSimFechaComOCartao`, linha 865. Vem da 013: `chamadaSemToque` entrou na guarda do "sim" falado (`TelaAssistente`), e depois de chamar "Quantum" o microfone não reabre para confirmar o cartão. Gravidade média (perde a confirmação sem as mãos; erra para o lado seguro). Minha auditoria por leitura não pegou. É da frente do Codex; não corrigi. A junção espera o CI verde.

## Testes

`python -m unittest discover -s tests -t . ` na `Q014` (venv da `QUANTUM-1.5`, Python 3.14.8, sem modelo, rede, microfone nem tela). A primeira execução completa teve 3 falhas minhas (resumo de estado, lista de módulos do `melhorias.py` e a regra R5, que acusou o ajudante por transformar texto em código; o ajudante foi reescrito, sem mudar a regra, depois da revisão Opus). Resultado final: **4.301 testes, 11 pulados, zero falhas e erros**. Testes novos em `tests/test_014_memoria_contextual.py`. O verificador com a frase não foi rodado.

## Como testar e voltar

1. Caixa da senha (sem administrador): feche qualquer caixa de senha e o guardião, e rode o script da `Q014` sem janela. A caixa deve aparecer sobre a janela "QUANTUM - senha do guardião". O guardião que abre é o instalado.
2. Para valer no atalho: rodar `ferramentas\preparar-conta-guardiao.ps1` como administrador, depois de juntar.
3. 1.9 instalada: teste da janela e da voz continua **pendente**.
4. Voltar: usar `8de8e13`; a memória gravada não muda de formato.

## Pendências

Frase do verificador (arquivos governados e manifesto); PR 58; teste da 1.9; medir a qualidade com a memória contextual; 015 auditar os apps. Ramo só no PC, sem push, PR, instalação ou publicação.

## Plano 7.0

Aprendizado, autonomia, dependência externa e as oito competências: **não medidos**. Reaproveitados o par aula/ordem da 012 e o padrão de memória falsa (minutos não cronometrados). Nenhum lote reservado.
