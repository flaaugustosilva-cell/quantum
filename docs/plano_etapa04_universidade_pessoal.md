# Ampliação estratégica: QUANTUM + Universidade Pessoal (planejamento, 11/12/2026)

**Situação:** só planejamento. Nada aqui é implementado agora.

- Ramo só de documentação: `planejamento-etapa04-universidade`. O ramo `etapa02-1-porta-acao` fica parado em `09472b2`, à espera da validação do Flavio.
- Ciclo afetado: todas as etapas, do perceber ao aprender.
- Autonomia: nenhuma muda agora. As capacidades da etapa 04 vão usar a autorização por categoria da 02.4.
- Base desta análise:
  - QUANTUM: `main` `a368455`, mais o ramo 02.1 em `09472b2`.
  - Universidade Pessoal: `flaaugustosilva-cell/universidade-pessoal-app`, commit `6113692` de 11/12/2026, lido sem alteração.

## 1. Atualização do planejamento estratégico

### 1.1 Objetivo ampliado (decisão permanente do Flavio, 11/12/2026)

O QUANTUM passa a ser também um **assistente pessoal, científico e pedagógico contextual**. As capacidades previstas são:

- ícone flutuante dentro da Universidade Pessoal;
- ícone flutuante no computador e, quando possível, no celular;
- conversa por texto e por voz;
- compreensão contextual do que o estudante está fazendo;
- interpretação de documentos, artigos, imagens, gráficos, vídeos e áudios;
- explicações ajustadas ao que o estudante já sabe;
- memória pedagógica personalizada;
- identificação de dificuldades e de conexões entre áreas;
- integração com o conhecimento produzido na Universidade Pessoal;
- dependência cada vez menor de serviços externos.

Nada disso altera o núcleo cognitivo, o portão, a porta de ação (02.1), as regras de privacidade nem o freio. Toda capacidade nova entra **por cima** deles.

### 1.2 Diretriz permanente de simplicidade

A complexidade técnica fica nos bastidores. Na frente, o Flavio deve encontrar:

- linguagem natural;
- poucos passos manuais;
- autonomia proporcional ao que ele autorizou;
- transparência sobre o que o QUANTUM fez e sobre quais dados usou;
- baixo consumo de recursos (notebook de 8 GB, sem GPU);
- um **botão de parar sempre visível e imediato**.

Regra prática para cada tarefa: se a segurança exigir um passo a mais, esse passo precisa ser **um só e claro**. Por exemplo, um `s/n` com o resumo do que vai sair, e nunca uma tela técnica.

### 1.3 Etapa 04 expandida

| # | Pacote | Depende de | Observação |
|---|---|---|---|
| 04.0 | Integração com a Universidade Pessoal: contrato versionado (seção 4), troca por arquivo primeiro | 02.1 juntada; 02.4 para contexto delegado | Começa sem porta de rede (v0 por arquivo) |
| 04.1 | Ícone flutuante e conversa contextual dentro da Universidade Pessoal | 04.0; 02.3 (aprovação fora do agente); **decisão nova sobre servidor local** (a T30 descartou página em `127.0.0.1`) | Ícone só propõe; nunca aprova |
| 04.2 | Leitura de documentos e artigos | `compreensao.py` e `leitor_paginas.py` atuais; 04.0 | Reaproveita o `analisar` e a T21 |
| 04.3 | Compreensão de imagens e gráficos | modelo local com visão que caiba em 8 GB, ou nuvem pelo portão | Medir antes (regra da estimativa) |
| 04.4 | Compreensão de vídeos e áudios | 04.3 e 04.5 (transcrição) | É o mais pesado; vem por último entre as leituras |
| 04.5 | Interação por voz | reconhecimento e síntese de fala locais (pacote leve, a medir) | Microfone só ligado por ação do Flavio |
| 04.6 | Memória pedagógica personalizada | 04.0 (IDs permanentes da UP), memória atual, 02.4 | Fica em `dados/` do QUANTUM; a UP continua dona do registro de domínio |
| 04.7 | Assistente flutuante no sistema operacional | T32 (sempre disponível), 02.3, 03 (celular) | Aprovação continua na janela do guardião |

Ordem recomendada: 04.0, 04.2, 04.6, 04.1, 04.5, 04.3, 04.4, 04.7. O motivo é começar pelo que não abre porta nem liga microfone e deixar para depois o que pesa na RAM ou exige o isolamento da 02.3.

## 2. Impactos sobre a arquitetura existente

| Peça atual | Impacto | O que muda (quando chegar a hora) |
|---|---|---|
| `Nucleo.processar` e os canais (`CanalTerminal`, `CanalColetor`, janela T30) | **Favorável:** o núcleo já foi separado da tela (T30a). Um canal "Universidade" ou "voz" entra como canal novo | Acrescentar `origem` ao canal (terminal, janela, up, voz, celular) para a auditoria e para as regras |
| Porta de ação (02.1) | **Favorável:** é o ponto único para trocar a execução pelo guardião | A proposta passa a levar `origem` (de qual canal veio) |
| Portão e aprovação | **Restrição:** aprovar continua sendo digitar no terminal ou na janela do QUANTUM | O ícone flutuante e a UP **nunca** aprovam. A aprovação vai para a janela do guardião (02.3) |
| T30 (decisão de 22/10: sem servidor em `127.0.0.1`) | **Conflito direto com 04.1** | A 04.1 exige um desenho novo e cai na lista de parada (c), por ser destino de rede novo. A 04.0 em v0 evita o conflito usando arquivo |
| T32 (sempre disponível, sem pipe nem porta) | **Conflito com 04.7 e com o guardião** | O guardião da 02.2 usa um pipe local. A T32 precisa ser revista para conviver com ele (só o guardião escuta) |
| Privacidade (domínios por provedor, P1, P3) | Dado pedagógico é dado pessoal | Novo domínio "universidade": nada dele vai à nuvem sem autorização; o filtro P1 vale também para o texto vindo da UP |
| Texto vindo da UP | É conteúdo de terceiros (materiais, links) | Tratado como texto externo: `limpeza_texto` e defesa contra instrução embutida (como no `analisar`) |
| Recursos (8 GB) | Voz, visão e vídeo locais disputam RAM com o `gemma4:e2b` | Um modelo carregado por vez; voz com pacote pequeno; visão e vídeo medidos antes de adotar |
| `subprocess` proibido | Voz e vídeo costumam usar ffmpeg ou binários | Só bibliotecas Python sem processo filho, ou o guardião executando com catálogo fechado (nunca comando genérico) |

## 3. Dependências e riscos de retrabalho por etapa

| Etapa | Decisão que influencia a integração | Risco se for tomada sem pensar na etapa 04 | Recomendação |
|---|---|---|---|
| **02.2** guardião v0 | Formato do protocolo agente↔guardião | Protocolo só para o terminal; depois seria preciso refazer para vários canais e clientes | Mensagens versionadas com `origem` e `id`; o guardião aceita **vários clientes autenticados**, mas só o agente na v0 |
| **02.2** | Quem executa as ferramentas | Executar tudo no agente deixa as leituras pedagógicas fora do guardião | Catálogo fechado no guardião para o que altera o sistema; leituras com "bilhete" de uso único do guardião (seção 6) |
| **02.3** isolamento | Guardião em outra conta do Windows | **Risco alto:** um processo de outra conta não mostra janela na sessão do Flavio sem truques. O ícone flutuante e a aprovação podem ficar no lugar errado | Decidir na 02.3 onde a aprovação aparece. A recomendação é uma janela do próprio guardião, iniciada na sessão do Flavio, mas rodando com a identidade do guardião. Isso precisa de teste no PC dele antes do desenho final |
| **02.3** | ACL do pipe | O DACL padrão de um pipe dá leitura a "Todos" ([Microsoft](https://learn.microsoft.com/en-ie/Windows/Win32/ipc/named-pipe-security-and-access-rights)). Com outra conta, o agente precisa de acesso explícito | Definir o DACL na 02.3. Pode exigir `ctypes`, hoje proibido pela T32 D3, o que pede decisão do Flavio |
| **02.4** autorizações delegadas | Catálogo de categorias | Categorias pensadas só para o PC; depois seria preciso remendá-las para o pedagógico | Já prever `ler_contexto_universidade`, `registrar_memoria_pedagogica`, `propor_registro_na_universidade`, com escopo e prazo |
| **02.4** | Delegação por canal | Uma concessão dada no terminal valeria para a UP | A concessão diz de quais canais aceita pedido |
| **03** multidispositivo | Como o celular fala com o QUANTUM | O app da UP roda no navegador do celular (GitHub Pages) e o QUANTUM está no PC. Uma interface só para `127.0.0.1` não chega ao celular | O contrato da seção 4 é independente do transporte. Começa no PC e depois ganha rede local com pareamento e TLS, sem mudar as mensagens |
| **03** | Dados da UP ficam no `localStorage` de cada aparelho | Celular e PC têm registros diferentes, e o QUANTUM não lê o `localStorage` | A UP envia o contexto de forma explícita. Sincronizar aparelhos é tarefa da UP, não do QUANTUM |

**Incompatibilidades a decidir antes da 04.1:**

1. **Servidor local (T30) e Local Network Access no Chrome.** Desde 2025, o Chrome pede permissão ao usuário quando um site público acessa `localhost` ou a rede local ([Chrome](https://developer.chrome.com/blog/local-network-access), [guia](https://developer.chrome.com/docs/modern-web-guidance/guides/security/local-network-access)). Funciona, mas é mais um aviso na frente do estudante, o que contraria a diretriz de simplicidade.
2. **Proibição de `ctypes` e de dependência nova (T32 D3)** versus ACL de pipe, voz e visão.
3. **Repositório da UP é público; o do QUANTUM é privado.** O contrato pode ser público. Código, chaves e dados do QUANTUM nunca vão para o repositório da UP.

## 4. Proposta preliminar de comunicação: contrato `quantum-up`, versão 1 (não implementar)

> **Revisado em 11/12/2026:** o Flavio aprovou o contrato como conceito. A versão revisada (sem tipo de
> aprovação, `parar` independente da troca de arquivos, QUANTUM só propõe registros) e a comparação das
> alternativas de integração estão em `docs/integracao_up_alternativas.md`. Prevalece aquela versão; o texto
> abaixo fica como histórico.

**Princípios:**

1. **Independência.** Cada sistema funciona sem o outro. Sem o QUANTUM, o ícone da UP não aparece. Sem a UP, o QUANTUM segue igual.
2. **Contrato, não código.** Os dois repositórios só compartilham este documento de mensagens (JSON). Nenhum importa código do outro.
3. **Mínimo de dados.** A UP só manda o que o estudante acionou. Nunca manda o `localStorage` inteiro sozinha.
4. **A UP é um canal de confiança menor.** Ela pode pedir, perguntar e parar. **Nunca aprova** ação do QUANTUM, e o QUANTUM **nunca escreve** no armazenamento da UP: ele só **propõe** um registro, e o estudante aceita na própria UP.
5. **Versionado.**
   - Versão maior: quebra compatibilidade.
   - Versão menor: só acrescenta.
   - Campo desconhecido é ignorado. Tipo desconhecido recebe `erro: nao_suportado`.
   - Cada lado anuncia as versões que aceita na mensagem `ola`.

**Envelope (toda mensagem):**

```json
{
  "protocolo": "quantum-up",
  "versao": "1.0",
  "id": "uuid",
  "em_resposta_a": "uuid ou null",
  "tipo": "ola | contexto | pergunta | resposta | proposta_registro | decisao_registro | parar | estado | erro",
  "emitido_em": "2026-12-11T21:00:00Z",
  "origem": {"sistema": "universidade-pessoal | quantum", "versao_app": "texto", "dispositivo": "pc | celular"},
  "dados": {}
}
```

**Tipos:**

| Tipo | Quem manda | Conteúdo de `dados` |
|---|---|---|
| `ola` | os dois | versões aceitas e capacidades (`voz`, `imagem`, ...) |
| `contexto` | UP | `area`, `unidade` (`Mxx.Uyy`), `bloco`, `objetivo` e `item` (IDs permanentes da UP), `atividade` (aula, prática, revisão, trilha), `nivel_dominio` (NA, D0–D5) e `trecho` (só o texto que o estudante selecionou) |
| `pergunta` | UP | `texto` e `contexto_id` (o `id` de um `contexto`) |
| `resposta` | QUANTUM | `texto`, `fontes` (lista), `verificacao` (estado do verificador), `estado` (`ok`, `parcial`, `recusado`) e `usou_nuvem` (bool) |
| `proposta_registro` | QUANTUM | sugestão de anotação, cartão de revisão ou conexão entre áreas, com o `item` de destino. A UP mostra e o estudante decide |
| `decisao_registro` | UP | `aceito` ou `recusado` (o QUANTUM aprende com isso na memória pedagógica) |
| `parar` | os dois | interrompe na hora. Sempre aceito, sem confirmação |
| `estado` | QUANTUM | `ocupado`, `livre`, `sem_modelo` ou `freio_acionado` (para o ícone mostrar) |
| `erro` | os dois | `codigo` e `texto` curto |

**Transporte, em fases (as mensagens não mudam):**

- **v0, na 04.0:** troca **por arquivo**. A UP exporta um `contexto` e o QUANTUM importa. Não abre porta e não usa rede.
- **v1, na 04.1:** ponte local no PC.
  - Endereço só em `127.0.0.1`.
  - Lista fechada de `Origin` (a URL exata da UP publicada).
  - Token de pareamento gerado pelo QUANTUM e digitado uma vez na UP.
  - Mensagens com `id` único, sem repetição aceita.
  - Precisa de desenho próprio e entra na lista de parada (c).
- **v2, na etapa 03:** a mesma ponte pela rede local para o celular, com pareamento e TLS.

**Na ponte, o QUANTUM trata o que vem da UP assim:**

- o texto passa pela `limpeza_texto` e pelas defesas contra instrução embutida;
- toda ação passa pela porta de ação com `origem="up"`;
- a auditoria registra a origem;
- a nuvem só entra com autorização, e o domínio de privacidade é "universidade".

## 5. Requisitos para quem desenvolve a Universidade Pessoal (desde agora)

1. **Manter os IDs permanentes** (`Mxx.Uyy`, `p01`, `x01`, slugs do glossário) e nunca reaproveitar ID. O PR 2 já faz isso, e é a base da memória pedagógica.
2. **Documentar o formato exportável** do estado pedagógico (domínio NA, D0–D5, revisões, evidências) com `esquema` versionado, como o `esquema: 2` atual, num arquivo de contrato no próprio repositório.
3. **Ter uma função pura `contextoAtual()`** que diga área, unidade, bloco, objetivo e atividade sem ler a tela (DOM), testável com dados fictícios.
4. **Reservar um único ponto de integração** (por exemplo, um futuro `app/assistente.js`). Fora dele, nenhum código depende do QUANTUM, e o app funciona inteiro sem ele.
5. **Não pôr nada do QUANTUM no repositório público:** nem código, nem token, nem endereço, nem dado pessoal. O token de pareamento fica só no aparelho.
6. **Nunca enviar dados automaticamente.** Todo envio ao assistente nasce de uma ação do estudante, com indicação visível do que vai.
7. **Reservar espaço para o ícone flutuante** (canto inferior, também no modo retrato do celular) e um **botão de parar** sempre visível quando o assistente estiver ativo.
8. **Aceitar propostas sem gravação automática.** Um registro sugerido pelo QUANTUM só é gravado pelo núcleo de gravação da UP (`app/nucleo.js`) depois do "aceito" do estudante.
9. **Continuar offline-first**, com testes só com dados fictícios, como hoje.
10. **Planejar o CSP e o service worker** para uma futura conexão local opcional (`connect-src` com o endereço da ponte), sem ativá-la agora.

## 6. Proposta técnica da 02.2: ver `docs/etapa02_2_proposta_guardiao.md`

Decisões D1–D8 aprovadas pelo Flavio em 11/12/2026 (D3 provisória, com limites documentados). Diretriz:
início manual e aprovação por terminal são provisórios; o destino é interface gráfica simples.

## 7. O que este documento não decide

- Implementação de qualquer item da etapa 04.
- Mudança no repositório da UP.
- Servidor local, porta de rede, `ctypes` ou dependência nova.

Tudo isso fica para a revisão do Flavio e para o desenho próprio de cada pacote.

**Pendência registrada:** levar a diretriz de simplicidade e o objetivo ampliado para o `PROJETO.md`. É um arquivo governado: vai em ramo próprio, com revisão independente, hash novo no manifesto e verificador.
