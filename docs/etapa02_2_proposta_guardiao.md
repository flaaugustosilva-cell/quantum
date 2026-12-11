# Etapa 02.2: guardião independente (v0). Proposta técnica para revisão (11/12/2026)

**Situação:** proposta. Não implementar antes da revisão do Flavio e da junção da 02.1.

- Ciclo: decidir, agir e verificar.
- Autonomia: nenhuma muda. As regras do portão são as mesmas; muda só o processo onde elas rodam.
- Lista de parada:
  - (c): é um canal de comunicação local novo, o pipe;
  - arquivos que governam o sistema.

  Por isso a proposta precisa do "sim" do Flavio e de revisão independente.
- Leva em conta o objetivo ampliado (`docs/plano_etapa04_universidade_pessoal.md`).

## 1. Objetivo

Tirar a **autoridade** de dentro do processo do agente. São quatro coisas:

- a decisão do portão;
- a aprovação;
- a auditoria;
- o freio.

Elas passam para um processo separado, o **guardião**, que o agente acessa por um **pipe local autenticado** e usando a mesma interface da porta de ação (contrato 2 da 02.1). A cognição não muda.

Esta é a base para a 02.3 (outra conta do Windows), para a 02.4 (autorizações por categoria) e para todos os canais novos da etapa 04, que vão falar com a porta e nunca direto com o guardião.

## 2. Escopo

**Dentro:**

1. Arquivo `guardiao.py`, ponto de entrada próprio, e pacote `guardiao/` com protocolo, servidor e catálogo.
2. **Iniciado pelo Flavio**, não pelo QUANTUM. Na v0, ele roda `python guardiao.py` num terminal. O QUANTUM continua sem `subprocess`.
3. Protocolo `quantum-guardiao/1`, descrito na seção 4.
4. `PortaGuardiao`, uma nova implementação de `PortaDeAcao` no agente, que só conversa pelo pipe.
5. Aprovação (`s/n` e frase) feita **no terminal ou na janela do guardião**, não mais no do agente.
6. Freio com o guardião como fonte da verdade. O `parar` do agente e o botão do guardião acionam o mesmo freio.
7. O guardião é o único que grava a auditoria do portão. No v0 o arquivo é o mesmo; a ACL e o encadeamento ficam para a 02.3.
8. Execução das ferramentas que alteram o sistema (`criar_nota`, `desfazer`) **dentro do guardião**, por catálogo fechado. A decisão D3 explica o motivo.

**Fora:**

- conta separada, ACL e auditoria encadeada (02.3);
- concessões delegadas (02.4);
- qualquer atuador novo;
- início automático com o Windows (apresentado à parte, com autorização própria);
- tudo da etapa 04.

## 3. Arquitetura

```
 Flavio ── terminal/janela do QUANTUM ──► AGENTE (núcleo, modelos, memória)
                                              │ PortaGuardiao (cliente)
                                              ▼  pipe local \\.\pipe\quantum-guardiao (AF_PIPE)
 Flavio ── terminal/janela do GUARDIÃO ─► GUARDIÃO (portão atual, catálogo fechado, auditoria, freio)
```

- **Transporte:** `multiprocessing.connection` da biblioteca padrão.
  - No Windows: `family="AF_PIPE"`.
  - Nos testes no Linux: `AF_UNIX`.
  - Usa `authkey`, que faz um desafio HMAC na conexão.
  - Sem dependência nova, sem porta TCP e sem `ctypes`.
- **Chave:** 32 bytes aleatórios gerados a cada vez que o guardião inicia, gravados numa pasta do guardião fora de `dados/`. No v0 o mesmo usuário pode lê-la. A chave só impede que *outros programas* conversem com o guardião; ela **não** protege contra o próprio agente, e essa fronteira só vem com a 02.3. Esse limite fica registrado como R1 ainda em aberto.
- **Sem fallback:** se o guardião não responder, a `PortaGuardiao` devolve `recusada_falha_porta` com `estado_execucao="nao_iniciada"` para tudo. O QUANTUM segue só com a conversa local e o chat na nuvem fica bloqueado (regra da 02.1). Não volta sozinho para o portão interno. A tela diz em uma linha como iniciar o guardião.

## 4. Protocolo `quantum-guardiao/1`

Envelope: `{"protocolo", "versao", "id", "contador", "tipo", "origem", "dados"}`.

- `contador` sempre cresce e o guardião recusa contador repetido ou menor. Isso é a proteção contra repetição.
- `origem` diz o canal: `terminal`, `janela`, `up`, `voz` ou `celular`. **Na v0 só `terminal` e `janela` são aceitos.** Os outros ficam prontos para a etapa 04 e recebem `erro: origem_nao_permitida`.

| Tipo | Do agente | Resposta do guardião |
|---|---|---|
| `ola` | versões aceitas | versão escolhida e estado do freio |
| `propor` | `ferramenta`, `argumentos`, `motivo` | resultado no contrato 2, ou `bilhete` (ver D3) |
| `resultado_leitura` | `bilhete`, resumo do resultado | `verificacao` e linha de auditoria |
| `desfazer` | `codigo` | contrato 2 |
| `recibos` | nada | lista |
| `freio` | nada | confirmação, sempre aceito |
| `estado` | nada | `freio`, versão, ferramentas |
| `auditar_envio_nuvem` | os campos da P3 | confirmação |

## 5. Decisões (com recomendação)

| # | Decisão | Opções | Recomendação e motivo |
|---|---|---|---|
| D1 | Quem inicia o guardião | (a) o Flavio, à mão; (b) o agente, com `subprocess`; (c) o Windows, na inicialização | **(a) na v0**, porque não muda nada no Windows dele. A (c) fica para depois e será apresentada à parte, como pede a diretriz. A (b) é proibida |
| D2 | Onde aparece a aprovação | (a) terminal do guardião; (b) janela Tk do guardião | **(a) na v0**, por ser o menor código. A (b) vem na 02.3, com um botão PARAR grande (diretriz de simplicidade) |
| D3 | Quem executa as ferramentas | (A) o guardião executa tudo, levando junto `ai_engine` e a rede; (B) o guardião executa só o que **altera o sistema**, por catálogo fechado; para leituras, emite um **bilhete** de uso único preso ao hash (inclusive o `hash_conteudo`), e o agente executa e devolve o resultado para a verificação e a auditoria | **(B)**. A opção (A) incharia o guardião, que passaria a usar rede e modelos, e foge da meta de guardião leve, com menos de 100 MB e sem modelo. Limite: na v0 o agente ainda consegue ler sem bilhete (R1). Na 02.3, a saída de rede poderá ser controlada |
| D4 | O guardião aceita mais de um cliente | só o agente; vários | **Desenhado para vários, mas só um aceito na v0.** A ponte da etapa 04 vira um cliente novo, com `origem` própria e menos poderes |
| D5 | Onde fica a auditoria | arquivo atual em `dados/`; pasta do guardião | **Pasta do guardião**, migrando com uma cópia conferida. Na 02.3 recebe ACL e encadeamento |
| D6 | O que acontece se o guardião cair no meio de uma ação | repetir; recusar e avisar | **`resultado_indeterminado`**, que já está no contrato 2. Nunca repete |
| D7 | A T32 (sempre disponível) proibia pipe | manter; rever | **Rever a regra:** só o guardião escuta e o agente só se conecta. Isso exige mudar o `docs/t32_sempre_disponivel.md` em ramo governado |
| D8 | `PortaLocal` depois da 02.2 | remover; manter só para testes | **Manter só para testes e para a comparação de transcrição.** O `main` usa sempre a `PortaGuardiao` |

## 6. Plano em três entregas (cada uma num ramo, com transcrição comparada)

1. **02.2a, protocolo e servidor:** `guardiao/` com o `PortaoAutorizacao` atual dentro, testado com `AF_UNIX` e com o servidor num fio do próprio teste (sem processo filho). Todos os testes do portão também rodam pelo pipe.
2. **02.2b, cliente:** `PortaGuardiao` no agente. O `main` troca para ela, sem fallback. Testes do contrato 2 com as duas implementações.
3. **02.2c, aprovação e freio no guardião:** o prompt `s/n` sai do agente e vai para o guardião. Teste de integração no Windows (`AF_PIPE`) feito pelo Flavio, com um roteiro curto.

## 7. Critérios de aceitação

1. Todos os testes atuais do portão passam também pela `PortaGuardiao` com o pipe.
2. A transcrição de referência só muda onde a aprovação passa a aparecer na janela do guardião, com cada diferença declarada.
3. Com o guardião fechado:
   - nenhuma ação, envio à nuvem ou nota acontece;
   - a conversa local funciona;
   - a mensagem diz como iniciar o guardião.
4. Uma mensagem repetida (mesmo `contador`) e uma aprovação reaproveitada são recusadas.
5. O `parar` dado no agente ou no guardião bloqueia tudo em menos de 1 segundo, inclusive o chat na nuvem.
6. O guardião usa menos de 100 MB de RAM e não carrega modelo.
7. A suíte roda sem chaves e sem rede. A revisão independente não deixa nenhum achado crítico ou alto em aberto. O verificador passa.
8. Nenhuma mudança na conta, nas permissões ou nos serviços do Windows.

## 8. Riscos

- **R1 continua parcial:** no mesmo usuário, o agente ainda pode ler a chave ou contornar o pipe. A 02.2 tira a autoridade do *processo*, não do *usuário*. O isolamento é da 02.3.
- **Janela em outra conta (02.3):** um processo de outra conta não mostra janela na sessão do Flavio sem um mecanismo próprio. É preciso testar no PC dele antes de desenhar a 02.3. Isso afeta a aprovação e o ícone flutuante (04.1 e 04.7).
- **DACL do pipe:** o padrão do Windows dá leitura a "Todos" ([Microsoft](https://learn.microsoft.com/en-ie/Windows/Win32/ipc/named-pipe-security-and-access-rights)). Na v0 isso é aceitável com o `authkey`. Na 02.3 talvez seja preciso `ctypes`, o que pede decisão.
- **Teste real só no Windows:** o `AF_PIPE` não roda no contêiner. O Flavio roda um roteiro curto.
- **Simplicidade:** passam a existir dois terminais na v0. O custo é aceito só como transição até a janela da 02.3.

## 9. Estimativa (regra de 28/10)

- **Chance de concluir sem retrabalho grande:** entre 45% e 65%. É um julgamento calibrado, não estatístico. O histórico tem **um** caso parecido de mudança estrutural (T30a, mais a 02.1), e nenhum caso com vários processos. A faixa é larga porque o `AF_PIPE` só pode ser testado no PC do Flavio.
- **Impacto:** alto, porque desbloqueia a 02.3, a 02.4 e a etapa 04. Habilidade do mapa: segurança e governo.
- **Modelo e esforço:** desenho final com Opus alto; código com Sonnet alto; revisão independente com Opus em cada entrega.

## 10. O que o Flavio decide nesta revisão

1. Aprovar D1 a D8 como recomendado, ou indicar mudanças.
2. Confirmar que a v0 pode ter dois terminais, como transição.
3. Autorizar a revisão da regra da T32 (D7) quando chegar a hora.
