# Rodada 012 · Claude · QUANTUM no PC · 29/12/2026

**Autor:** Claude Code. Modelo da sessão: Sonnet 5.6; o prompt pedia esforço médio e alto para voz e privacidade, e o
esforço efetivo não pôde ser conferido no chat. Revisão independente: Claude Opus, esforço alto, só leitura.
**Versão:** QUANTUM 1.9 (era 1.8). Universidade 1.7, Android 0.30 e TEIA 1.0 sem mudança.
**Base:** `codex/plano-7-independencia` em `6968717`, mais o refinamento que o Codex deixou sem commit no Q011,
copiado sem alteração no commit `6c27781`. **Ramo:** `claude/rodada-012`.
**Depende de:** PR #56 → #55 → #54.

## Resultado

| Item | Antes | Agora |
|---|---|---|
| A12.1 (alto): chamado "Quantum" e pergunta livre | A resposta feita com a sua memória podia ser lida em voz alta. Reproduzido com dados fictícios na versão anterior. | Só se fala o que o núcleo declara público. |
| A12.2 (médio): "Clique no gráfico para interpretar os dados" | Virava comando de tela e era recusado na fila do celular. | Segue para a conversa. |
| "Pronto: pode me chamar" | Aparecia antes de saber se a voz estava instalada. | Só com a escuta aberta e os arquivos de fala presentes. |
| Aviso na conversa | Nenhum. | "🔒 Só na tela" quando a resposta não é lida de longe. |
| Faixa branca no topo | Barra de título do Windows. | Barra na cor do tema, claro e escuro, na janela principal e na de autorização (autorizado em 29/12). |

Imagens, com dados fictícios: [antes](antes.png) e [depois](depois.png). No "antes" a tela é igual à de hoje, e o
roteiro registrou que a senha fictícia **seria dita**. No "depois", só "Está na tela".

**Estimativa antes de implementar:** 80–90% para A12.1 e A12.2, impacto alto em voz e segurança, com poucos casos
parecidos. Real: feitos; a revisão ainda achou um vazamento menor (M1), corrigido.

## Como a voz em chamada funciona agora

- O núcleo marca cada saída pública (`canal.escrever_publico`): hora, data, avisos fixos, `ajuda`, `versao`, contas,
  recusa fixa e a resposta do modelo quando ele **não recebeu nada seu**.
- Num chamado de longe, a pergunta livre vai ao modelo sem fatos, nome nem conversa. A tela avisa.
- Pergunta sobre você ("o que você guardou?") leva a memória e fica só na tela. Se essa triagem errar, o modelo só
  recebe menos; ela não decide o que é falado.
- "Repita" e "continue", de longe, só alcançam o que foi pedido de longe e falando.

**O que se perde de longe:** `status`, `sistema`, pesquisa, Wikipédia e `ler` deixam de ser lidos em voz alta, e a
conversa de longe não tem continuidade ("e a temperatura dele?" não leva o turno anterior). Com o botão Falar, no
computador, nada disso mudou.

## Auditoria das atualizações da 011 (só apontamento)

Comparação `b2a4d2e..5a907c7`. Nenhum achado crítico ou alto. O CI do commit `5a907c7` passou (suíte, Universidade e
testes Android). Nada foi conferido em aparelho.

| Gravidade | Local e reprodução | Impacto e correção sugerida |
|---|---|---|
| Baixa | `TelaAssistente.procurarAtualizacao`: busca automática sem "Permitir desta fonte" não mostra nada. | A versão nova passa despercebida. Uma linha discreta, sem cartão. |
| Baixa | `Atualizador.instalando`: se o Android nunca responder à sessão, fica ligado até o app reiniciar e bloqueia novas buscas. Leitura de código. | Liberar por tempo ou ao voltar à tela sem sessão ativa. |
| Baixa | `universidade.js`, `viewInicio2027`: o cartão de 4/1/2027 fica no topo da Trilha para sempre. | Recolher depois da data ou quando a sessão for concluída. |

A referência nova da M01.U03 foi conferida: o texto existe no bloco b1.

## Revisão independente (Opus, alto)

Sem crítico ou alto. Cobriu o código e o refinamento do Codex.

- **M1 (corrigido):** "Quantum, repita" lia de longe o resultado de uma conta digitada ou pedida no botão.
- **M2 (corrigido):** manifesto atrasado em dois arquivos.
- **M3 (resolvido em 29/12):** o `docs/evolucao.md` do Codex deixava os agentes **publicar e instalar** sem nova
  autorização. O Flavio confirmou com condições: nada com achado crítico ou alto em aberto, revogável por “volte a pedir
  autorização”. O texto e a linha que o contradizia foram ajustados, sem nova revisão independente. Nada foi publicado
  nem instalado.
- **Baixos corrigidos:** teste da conta usava frase que ia ao modelo; "clique... e exclua/envie/tecle" deixava de ser
  ordem; a lista pública não era limpa no pedido de autorização.
- **Baixos aceitos:** perda de uso de longe (acima); `voz._PUBLICOS` ficou só para os testes; um teste
  (`test_so_na_tela_continuar_e_falha_da_voz`) falhou uma vez para o revisor e passou nas repetições.

## Comparação com a versão anterior

22 frases fictícias, mesmo PC, duas repetições de 400 voltas. **Não é um lote reservado:** escrevi as frases, inclusive
as da correção.

| Medida | 1.8 (`5a907c7`, código igual ao da base) | 1.9 |
|---|---|---|
| Intenção e ferramenta certas | 18/22 (errava as 4 frases de aula) | 22/22 |
| Ordem de tela sem o clique ou aceita pela fila | 0 | 0 |
| Interpretação, mediana / p95 | 0,17 ms / 0,35 ms | 0,14 ms / 0,23 ms (diferença pequena demais para contar como ganho) |
| Exposição audível de dado fictício de longe | sim | zero nos casos testados |

Não medido: audição (o reconhecedor não mudou e não usei áudio), tempo até o primeiro som, interrupção, latência com
modelo real, RAM e uso no aparelho.

## Testes

- Novos: `tests/test_012_voz_origem.py`, com o `Nucleo` de verdade e um modelo falso que devolve tudo o que recebeu,
  e a janela com voz falsa. Entre os casos: pedido indireto, repetição, "continue", escuta que expira antes da
  resposta, saída misturada e pergunta de confirmação.
- Ajustados: o núcleo falso de `tests/test_voz.py` declara a origem; `tests/test_t30_janela.py` lê os dois tipos de
  saída; transcrição `v1.9` (só o número).
- Conferidor: ver a seção "Validação final".

## Arquivos que governam o sistema

Mudaram, com hash novo no manifesto: `caminho_modelo.py`, `canal.py`, `janela.py`, `main.py`, `pedido_comum.py`,
`voz.py`, `chamada_voz.py`, `versao.py`, `docs/evolucao.md`, `auditoria_codigo.py` (exceção da barra),
`barra_janela.py`, `melhorias.py` (nome do módulo novo na lista do filtro), `PROJETO.md`, testes citados e a
transcrição nova. Portão, guardião e freio não mudaram.

## Doze frentes

| Frente | Antes → agora | Evidência e próximo avanço |
|---|---|---|
| Autonomia | Sem mudança | Aprovações iguais. |
| Velocidade | Sem ganho medido | Medir com o modelo local real. |
| Inteligência | 18/22 → 22/22 | Lote reservado na 013/014. |
| Armazenamento e RAM | Sem dependência nova | Não medido. |
| Funções e ferramentas | Chamada com saída por origem | Levar ao celular o mesmo critério. |
| Teclado e mouse | Aula pelo celular não é mais recusada | Provar no aparelho. |
| Programação | Sem mudança | Fora desta entrega. |
| Segurança | Vazamento de voz fechado | Testes novos e revisão. |
| TEIA | Sem mudança | Frente do Gemini. |
| Universidade | Sem mudança (frente do Codex) | Três achados baixos acima. |
| Interface | Aviso "Só na tela"; "Pronto" correto | Barra de título na cor do tema. |
| Integração entre aparelhos | Sem mudança | Casos para a 013 abaixo. |

## Plano 7.0: seis respostas

1. **Aprendeu:** nada. Não houve aprendizado do QUANTUM, só código escrito por agente.
2. **Conclui sozinho:** 22/22 na interpretação das frases acima (não reservadas). Sem outra medida.
3. **Dependência externa:** não diminuiu. O desenvolvimento seguiu dependendo de Claude, Codex e modelos.
4. **Competência própria:** não medida; nível anterior e atual sem atribuição.
5. **Reuso na próxima:** o teste com modelo falso "devolve tudo" serve ao celular. Medir o tempo para adaptá-lo.
6. **Comparação:** tabela acima. Perdas: menos leitura de longe. Próxima limitação: sem lotes reservados, não há nível.

**Não feito:** os dois lotes reservados por competência e nível do Plano 7.0. A linha de base I0–I8 continua por fazer.

## Encaminhamento à 013 (celular e continuidade)

1. Chamado pela voz no celular com tela bloqueada: conteúdo privado e de origem desconhecida não sai em áudio, também
   em pedido indireto e "repita".
2. Fila: "Clique no gráfico para interpretar os dados" deve ser aceito como conversa; "clique no gráfico" recusado.
3. Fila com cancelamento, perda de conexão e retorno: sem duplicar e sem autorizar sozinho.
4. Os três achados baixos da auditoria.

## Barra de título (depois do "sim" do Flavio)

Exceção fechada nova: `barra_janela.py` chama só `dwmapi.DwmSetWindowAttribute`, com três atributos de cor, e a
auditoria exige o código exato. O aviso pequeno de "já está aberto" segue com a barra padrão.

Segunda revisão independente (Opus, alto, só leitura): sem crítico nem alto. Corrigidos: erro do Tk ao pintar não
interrompe mais a autorização; a pintura da abertura espera a janela minimizar; o teste de quem usa o módulo ficou
mais forte. **Abertos (médios, anteriores a esta mudança, valem para toda a auditoria):** (M1) `ctypes` alcançável por
outro módulo, como `barra_janela.ctypes`; (M2) uma linha de codificação no topo do arquivo engana a comparação
exata. Os dois pedem tarefa própria. Não conferido no PC: piscada ao abrir com `--sempre`.

## Repositório público

Em 29/12 o Flavio decidiu manter o repositório público e seguir o desenvolvimento. O ramo foi conferido antes do
envio: sem chaves, e-mail pessoal ou dados reais; imagens só com dados fictícios. A 1.8 instalada ainda tem o risco
da voz em chamada, e este relatório o descreve publicamente.

## Como testar e voltar atrás

Nada foi instalado: a QUANTUM-1.5 segue na 1.8, **com o risco da voz por chamada**. Até instalar a 1.9, não use
"Chamar pela voz" com pessoas por perto. Para voltar, a base é `6968717`; apagar o ramo local não é necessário.

## Validação final

Conferidor no Windows, commit `2da02a6`, Python 3.14.8, em cópia própria do ramo: QUANTUM 4285 testes (10 pulados),
TEIA 506 (6 pulados) e ponte 82 (1 pulado), sem falhas. Build, espelho, vazamento (sem `-Publico`) e auditoria R1–R5
passaram. Depois dele, só este relatório mudou.

**Não rodou:** os testes do App (exigem baixar dependências, e `universidade/` não mudou). O CI roda depois do envio e é conferido no PR. Em uma execução anterior, `test_na_menor_janela_nada_importante_some` falhou uma vez, com outra sessão usando
o PC; passou 3 de 3 isolado, antes e depois da barra.
