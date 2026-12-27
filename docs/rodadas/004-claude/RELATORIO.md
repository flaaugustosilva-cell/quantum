# Rodada 004 · Claude → Codex

**27/12/2026 · QUANTUM 1.2 · Universidade 1.1 · TEIA 1.0 · em revisão, sem integração**

> **Atualização:** o Flavio autorizou e as duas janelas foram juntadas no ramo `claude/rodada-004-janela-unica` (QUANTUM 1.3). Veja a [junção](JUNCAO.md).
> O restante deste relatório descreve a 004 antes dela.

## Resumo

- A janela do PC foi refeita: nítida, com tema claro e escuro, sugestões de um clique e abertura cerca de três vezes mais rápida.
- Uma pergunta sobre algo que muda com o tempo ("quanto está o dólar") já traz a pesquisa pronta. Nada sai sem o seu `s`.
- O App mostra se os estudos estão sincronizados e envia sozinho quando a internet volta.
- Codex e Claude Code encontram 12 Skills do projeto. Um comando só roda todas as conferências.
- A primeira execução das suítes no Windows achou um defeito real do App e provas que só rodavam no Linux. Corrigidos.

## Objetivo, base e configuração

| Item | Valor |
|---|---|
| Autor e modelo | Claude, no Claude Code para Windows, direto no PC. Modelo informado pela sessão: Claude Opus 5.6 |
| Esforço | O máximo foi pedido. A sessão não mostra o nível, então **não pude confirmar** |
| Base | `4129e39`, ponta da 003 (PR 45), ramo `codex/rodada-003-ficha` |
| Ramo | `claude/rodada-004-skills-continuidade`. O hash final fica no PR |
| Ambiente | Windows 11, 8 GB de RAM, Python 3.14.8, Node 26.15.1, tela a 125% |

**Estimativas feitas antes do código** (julgamento, com poucos casos parecidos): janela, 70% a 85%; tarefa 8, 55% a 75%;
sincronização, 70% a 85%; Skills encontradas pelos dois agentes, 75% a 90%. **Critérios:** nenhuma ação nova; mesmas confirmações;
transcrições iguais, salvo o número da versão; 90% nos casos fixos da tarefa 8; nada perdido nem duplicado entre dois aparelhos.

## Auditoria das atualizações da 003

Escopo: `150c6bd` até `4129e39` e os impactos diretos. Li as fichas, as projeções de comandos, menu, ajuda e planejador, a
conferência de riscos na abertura e o registro do portão. O código corresponde ao relatório da 003. O cálculo dos hashes do manifesto e
as transcrições 02.1 e 5c passaram na base, no Windows.

A 003 nunca tinha rodado no Windows. Rodei a base antes de mudar qualquer coisa:

| # | Gravidade | Achado na base | Destino |
|---|---|---|---|
| 1 | Média | **App:** no fim da página, em algumas larguras, o primeiro toque em "Guardar resposta" se perdia. O aviso do rascunho encurtava, a página encolhia e o botão saía do lugar | Corrigido em `visual.css`. Prova nova falha no código antigo e passa no novo |
| 2 | Média | **Janela do PC:** a 125% de escala o Windows ampliava a imagem e a letra saía borrada | Corrigido em `aparencia.py` |
| 3 | Baixa | Dois testes do espelho liam texto sem dizer a codificação e falhavam no Windows | Corrigida só a leitura. O que a prova exige não mudou |
| 4 | Baixa | Testes do App chamavam `python3`, importavam caminho `C:\` e comparavam a quebra de linha da área de transferência | Corrigida só a execução |
| 5 | Baixa | TEIA, `test_salvar_igual`: o Python 3.14 do Windows comprime com outra biblioteca e gera outros bytes. **O conteúdo descompactado é idêntico** | Registrado. A pasta é congelada e não foi alterada |
| 6 | Informativa | Com `node_modules` dentro do projeto, três testes da auditoria acusam arquivos de terceiros | O novo conferidor usa uma cópia em TEMP |

### Revisão independente

Feita por um subagente **Claude Opus**, só de leitura, sem acesso à minha conversa. O tipo `revisor-independente` não estava disponível
nesta sessão. Por isso ele recebeu o texto desse papel como instrução. Uma rodada, como manda a regra.

- **Governança da 003 (pendência do Claude Opus): feita.** Nenhum achado crítico, alto ou médio. Um baixo: a conferência de riscos era
  opcional na chamada. Agora é obrigatória.
- **Mudanças da 004:** nenhum crítico ou alto, 5 médios e 8 baixos.

| Médio | Correção |
|---|---|
| Ctrl+C na pergunta da pesquisa era lido como "não", e a frase seguia ao modelo, até na nuvem | Ctrl+C agora para tudo. O teste antigo não pegava o caso e foi trocado |
| "quanto é 2026 / 2" virava proposta de pesquisa | A calculadora vem antes |
| Três Skills tinham cabeçalho inválido para leitores estritos | Aspas em todas e teste que exige aspas |
| `-PrepararApp` rodava o npm com as chaves no ambiente | Chaves retiradas e scripts de instalação desligados |
| Se o núcleo e o terminal falhassem juntos, a janela ficava presa | Libera sempre, com teste |

Baixos corrigidos: frases pessoais sem "meu", foco depois da sugestão, campo limpo ao esconder a conversa, janela de autorização maior
que a tela, linha da Ponte no conferidor, volta da internet durante um envio que falhava, manifesto e três frases de documentos.
O revisor leu a segunda forma das regras de fato atual. As correções vieram depois e **não tiveram segunda revisão**.

## O que mudou

**Janela do PC** (`janela.py`, `aparencia.py`, `botoes_janela.py`, `entrada_tela.py`, `versao.py`)

- A janela aparece antes de carregar o núcleo. Tema claro ou escuro, igual ao do Windows, com troca na hora. Letra de 9 a 18.
- As cores são as mesmas do App, e a versão aparece ao lado do nome.
- Sugestões acima do campo: escreva "som" e "Conferir o som" aparece. Só itens do menu, com a mesma trava. Nada roda sem clique.
- Seta para cima repete um pedido. A lista fica só na memória e some ao limpar a tela.

| Antes | Depois |
|---|---|
| ![Janela antes](imagens/janela-antes.png) | ![Janela depois](imagens/janela-depois-claro.png) |

[Tema escuro](imagens/janela-depois-escuro.png). As conversas são fictícias.

**Tarefa 8, parte simulada** (`proposta_comando.py`, `main.py`). Regras fixas reconhecem cargo, preço, clima, notícia, versão e
semelhantes. A proposta passa pelo portão, com o destino e a frase inteira à vista. Com `n`, o modelo responde e avisa. Dado sensível,
assunto pessoal, "sem pesquisar", freio ou falta de chave: nenhuma proposta. O planejador continua desligado.

**Universidade 1.1** (`app/conta.js`, `app/universidade.js`, `fonte/`). Sinal da Conta QUANTUM no topo, envio quando a internet volta,
uma nova leitura sozinha quando outro aparelho envia no meio, e versão visível. [Celular](imagens/app-depois-celular.png) · [PC](imagens/app-depois-pc.png).

**Skills** (`docs/skills/`, `.claude/skills/`, `.agents/skills/`). Doze procedimentos num lugar só, com atalhos iguais para os dois
agentes. O desenho das [habilidades do próprio QUANTUM](../../skills/habilidades-do-quantum.md) usa a ficha única e não tem código em uso.

**Automação** (`ferramentas/conferir-tudo.ps1`). Mostra o ambiente e roda QUANTUM, TEIA, espelho, ponte e App.

**Guia e regras.** As 12 prioridades, a melhoria visual por rodada, o trabalho direto no PC e a continuidade das Skills saíram da
descrição do PR 45 e entraram em `docs/evolucao.md`, no backlog e em `docs/regras/rodadas.md`.

## Há duas janelas para juntar

Soube durante a rodada que o QUANTUM instalado (`dc2bf25`, ramo `claude/project-thread-1073cn`, PR 36) já tem uma **janela única**, testada
pelo Flavio. Ela tem o visual escuro, o botão Estudar e a autorização num cartão. Ela depende do guardião novo e vem com o código da
digital, fora da `main`. Por isso não a trouxe para cá. As duas mudam `janela.py` e vão conflitar.

**Não instale a janela da 004 por cima da instalada.** Ao juntar, a base deve ser a janela única. Da 004 entram a nitidez, a abertura
antes do núcleo, as sugestões, os pedidos anteriores, o tema claro e o tamanho da letra. `visual_janela.py` e `aparencia.py` viram um
arquivo só, e `testar-tudo.ps1` e `conferir-tudo.ps1` também. Aquele ramo já ajusta o teste da TEIA do achado 5.

## As 12 frentes

| Frente | Antes (003) | Agora | Melhoria e evidência | Resultado medido | Próximo avanço |
|---|---|---|---|---|---|
| 1. Autonomia | Era preciso pedir "pesquisar…" | A proposta aparece pronta | `tests/test_fato_atual.py` | Casos fixos: 48 de 48. Frases novas: a 1ª forma acertou só 11 de 20, foi refeita, e a 2ª acertou 22 de 24 inéditas | Medir o Bloco G no uso real |
| 2. Velocidade | Janela esperava o núcleo | Janela primeiro, núcleo depois | 5 aberturas alternadas, mesmo PC, núcleo fictício | Mediana de 1.121 ms para 388 ms. O tempo até conversar **não** foi medido | Medir a abertura completa |
| 3. Inteligência | Sem distinção de fato atual | Regras com casos positivos e negativos | Casos escritos antes do código, pelo mesmo autor | Mesmo conjunto da frente 1. Não mede a qualidade das respostas | Casos inéditos de outra pessoa |
| 4. Disco e RAM | 69,2 MB na abertura | 41,0 MB na abertura | Mesmas 5 aberturas | Menos 28 MB **só até o núcleo carregar**. Depois disso não há ganho demonstrado | Carregar o `ollama` só quando preciso |
| 5. Funções | Menu e texto | Sugestões, pedidos anteriores, conferidor único | `tests/test_aparencia.py` | 4 funções novas de uso, nenhuma ação nova | Habilidades, etapa H1 |
| 6. Teclado e mouse | 2 cliques para um item do menu | 1 clique nos atalhos | Contagem na interface | 2 → 1 clique. Pesquisa de fato atual: 10 letras a menos. Testes do Flavio: 5 comandos → 1 | Reduzir passos da integração |
| 7. Programação | Procedimentos espalhados | 12 Skills e testes que rodam no Windows | Descoberta conferida nos dois programas | 12 de 12 no Codex e no Claude Code | Usar e corrigir as Skills na 005 |
| 8. Segurança | Portão e fichas da 003 | Mesmo portão, com casos novos | Casos proibidos sem envio; revisão independente | Nenhum envio nos casos com recusa, freio, sem chave ou dado sensível | Teste do guardião isolado |
| 9. TEIA | 1 falha sem explicação no Windows | Causa provada | Conteúdo descompactado comparado | Sem mudança na TEIA e sem ganho medido | Decisão do Flavio sobre pesquisa |
| 10. Universidade | Toque em Guardar podia se perder | O botão não sai do lugar | Prova em 320, 390, 600 e 1280 px | 4 de 4 larguras | Aula de ondas, com o Flavio |
| 11. Interface | Cinza e borrada a 125% | Nítida, dois temas, cores do App | Imagens acima; contraste mínimo de 4,5 em todos os pares; escalas simuladas de 100%, 125%, 150% e 200% | Nada cortado nas 4 escalas | Android e janela do guardião |
| 12. Integração | Situação escondida na conta | Situação no topo e envio na volta da internet | Dois aparelhos fictícios com a ponte de verdade simulada no Node | Edição simultânea, resposta perdida, volta da rede e revogação: nada perdido nem duplicado | Dois aparelhos reais |

## Skills e instalação local

O Codex 0.180 listou as 12 (`codex debug prompt-input`). Ele mostrou só os nomes, sem as descrições: há 40 Skills instaladas nesse
PC. O Claude Code 2.1.289 também listou as 12 numa sessão nova. **Um registro:** eu esperava que essa checagem não chamasse modelo, mas o
Claude Code gerou uma resposta curta (218 tokens de saída, equivalente a US$ 0,17 no uso do seu plano). Não houve compra.

Instalei de verdade só o Chromium de teste do Playwright (em `%LOCALAPPDATA%\ms-playwright`) e as dependências de teste do App
numa cópia em TEMP. Não mudei o QUANTUM instalado, o guardião, contas, permissões nem o registro do Windows.

## Testes no conjunto final (Windows)

| Suíte | Base 003 neste PC | Conjunto final da 004 |
|---|---|---|
| QUANTUM | 3.909 testes, 5 falhas, 10 pulados | **3.938 testes, 0 falhas, 10 pulados** |
| TEIA | 505 testes, 1 falha, 6 pulados | 505 testes, **a mesma falha** (achado 5), 6 pulados |
| Universidade | Falhas de ambiente e o achado 1 | **228 de 228** |
| Ponte | 82 de 82 | **82 de 82**, sozinha |
| Espelho | Sem problemas | Sem problemas, 71 arquivos esperando publicação |

Três das 5 falhas da base vinham do meu `node_modules` dentro do projeto (achado 6). As outras duas são o achado 3. A primeira execução
completa da 004 achou duas falhas minhas (hash curto no estado e módulos novos fora de uma lista). Corrigi e repeti a suíte do QUANTUM
inteira. As outras não mudaram depois disso. R1 a R5, manifesto e as transcrições fazem parte da suíte do QUANTUM. Na transcrição 02.1
mudou só a linha da versão.

Por causa da falha da TEIA, `conferir-tudo.ps1` termina dizendo "Ainda não está tudo certo". Isso é esperado neste PC. O resultado do
CI está no PR.

## Limitações e riscos

- Os testes da sincronização são simulados. Não houve teste em celular, TalkBack, guardião isolado, ponte publicada ou rede real.
- A janela foi testada com o núcleo real só na montagem dos testes, sem modelo. Falta o uso do dia a dia.
- As frases inéditas foram escritas pelo próprio autor. As regras de fato atual erram por falta em frases incomuns. Nesse caso a pergunta segue ao modelo, como antes.
- As escalas foram simuladas no Tk. Só 125% é a escala real deste PC.
- `ferramentas\verificar-antes-de-juntar.ps1` chama `python`, que não está no PATH deste PC. Ative o `.venv` antes, como abaixo.

## Como testar

```powershell
.venv\Scripts\Activate.ps1
```

```powershell
ferramentas\conferir-tudo.ps1
```

```powershell
python janela.py
```

Na janela: escreva `som` e veja a sugestão. Clique em "Tema escuro" e em A+. Pergunte "quanto está o dólar" e responda não. Nada deve sair.
Esta cópia pode não falar com o guardião instalado, que é mais novo. Aí o topo mostra "Guardião: fechado", e isso não estraga nada.

## Como voltar atrás

Antes de integrar, volte ao ramo anterior com `git switch codex/rodada-003-ficha`. Depois, `git revert` do commit da 004. Não há
migração: nenhum formato de dados mudou.

## O que ainda depende exclusivamente do Flavio

1. **Cobrança do GitHub Actions.** Sem ela o CI não roda, e a regra pede CI verde para juntar.
2. **Integrar na ordem 001, 002, 003, 004**, com a frase no verificador em cada uma.
3. **Autorizar a junção das duas janelas** num ramo de trabalho, sem ligar a digital.
4. **Decisão A (tarefa 7):** ligar ou não o planejador por padrão.
5. **Medições no PC:** tarefa 1 e Bloco G do `roteiro_avaliacao.md`, em dois dias.
6. **Testes reais:** guardião isolado, Android, TalkBack e a sincronização entre o PC e o celular.
7. Publicar o App, implantar a ponte, ligar a digital e nova pesquisa da TEIA continuam só com autorização sua.

## Próxima prioridade

A 005 é do Codex: auditar a 004, corrigir as Skills pelo uso e avançar a primeira tarefa liberada. Se a 003 e a 004 estiverem integradas,
a etapa H1 das habilidades (8b) é a candidata. [Prompt da 005](PROMPT-CODEX.md).
