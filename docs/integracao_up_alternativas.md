# Integração QUANTUM ↔ Universidade Pessoal: alternativas e contrato `quantum-up` v1 revisado (11/12/2026)

**Situação:** estudo. Nada é implementado agora.

- O Flavio aprovou o contrato v1 como conceito.
- A troca de arquivos é só a **primeira prova**. A meta é uma conversa contextual interativa, sem exportar e importar à mão no dia a dia.
- Ciclo: perceber (contexto) e agir (propor). Autonomia: nenhuma muda.

## 1. Regras fixas (valem para qualquer alternativa)

1. **A Universidade Pessoal nunca aprova ações do QUANTUM em nome do estudante.** A aprovação só existe na janela ou no terminal do guardião.
2. **O QUANTUM nunca modifica diretamente os registros acadêmicos.** Ele envia `proposta_registro`. A UP mostra a proposta, o estudante decide e quem grava é o núcleo de gravação da própria UP (`app/nucleo.js`).
3. **A parada imediata funciona sempre, sem depender da troca de arquivos.** O `parar` do QUANTUM e o do guardião existem desde já. Em qualquer alternativa interativa, o botão de parar da UP manda `parar` pelo canal ao vivo. Se o canal estiver caído, o QUANTUM não age a partir da UP (fail-safe).
4. A UP só manda o que o estudante acionou. Nada é enviado sozinho.
5. Independência: cada sistema funciona sem o outro, e nenhum repositório importa código do outro.
6. O repositório da UP é **público**: nada do QUANTUM vai para lá.

## 2. Alternativas para a comunicação definitiva

A UP é um aplicativo web (PWA) publicado no GitHub Pages, com os dados no navegador de cada aparelho. O QUANTUM roda no PC, em Python.

| Alternativa | Como funciona | Segurança | Privacidade | Facilidade de uso | Manutenção | Desempenho | Custo | Offline | Celular |
|---|---|---|---|---|---|---|---|---|---|
| **A. Ponte local autorizada** (HTTP/WebSocket em `127.0.0.1`) | A página da UP conversa com um servidor local do QUANTUM, com lista fechada de `Origin`, checagem de `Host` e token de pareamento | Média: abre uma porta local e exige defesas contra outros sites (`Origin`, `Host`, token) | Boa (tudo local) | Média: o Chrome pede permissão de "rede local" ([Chrome](https://developer.chrome.com/blog/local-network-access)), mais o pareamento | Média | Boa | Zero | Sim | Só com a etapa 03 (rede local, HTTPS); difícil |
| **B. Aplicativo auxiliar para computador** (QUANTUM abre a UP numa janela própria com painel do assistente) | Componente de navegador embutido (WebView2) dentro de um app do QUANTUM | Alta: sem porta aberta | Boa | Alta no PC: um só app | Alta: dependência nova e atualizações | WebView2 pesa de 100 a 200 MB a mais (a medir) | Zero | Sim | Não |
| **C. Extensão de navegador + "native messaging"** | Uma extensão só para o endereço da UP conversa com um programa local que o **navegador** inicia por entrada e saída padrão, sem porta ([Chrome](https://developer.chrome.com/docs/extensions/develop/concepts/native-messaging)) | Alta: sem porta, só a extensão autorizada fala com o programa, o canal é privado | Boa | Boa: instalar a extensão uma vez; o ícone aparece sobre a UP | Média: regras de extensão (Manifest V3) e registro do programa local no Windows | Leve | Zero (instalação local); publicar na loja tem taxa | Sim | Não (o Chrome do Android não tem extensões) |
| **D. Integração nativa** (a UP servida pelo próprio QUANTUM, ou reescrita como app nativo) | QUANTUM e UP no mesmo endereço ou no mesmo app | Alta | Boa | Alta | **Muito alta**: acopla os projetos e quebra a independência | Boa | Alto (retrabalho) | Sim | Exige app próprio |
| **E. Troca de arquivos** (v0) | Exporta e importa | Muito alta | Muito boa | **Baixa** (manual) | Baixa | Boa | Zero | Sim | Manual |

**Pontos que pesam:**

- **B e D mudam onde ficam os dados do estudante.** O armazenamento do navegador depende do endereço: a UP aberta em outro endereço ou numa janela embutida não vê o progresso salvo no navegador de sempre. Isso exigiria uma migração do lado da UP.
- **C** respeita a regra "QUANTUM sem `subprocess`", porque quem inicia o programa local é o navegador. Porém ela **muda o Windows**: instala uma extensão e grava uma chave no registro que aponta o programa local. Por isso precisa da sua autorização à parte.
- **A** contraria a decisão da T30 (sem servidor local) e cai na lista de parada (c).

**Recomendação (a confirmar com um protótipo depois da 02.3):**

1. **PC:** a **C (extensão com native messaging)** como caminho definitivo, porque é a mais segura sem porta aberta, a mais leve e mantém o ícone sobre a própria UP. A **A** fica como alternativa se a extensão não servir.
2. **Celular:** fica para o desenho da etapa 03. As opções são um aplicativo companheiro no celular falando com o QUANTUM do PC pela rede local, com pareamento, ou um assistente reduzido no próprio celular. Nenhuma das alternativas de PC resolve o celular sozinha.
3. **E** continua como prova de integração (04.0) e como modo de reserva sem rede.

Tudo isso passa pela ponte com `origem="up"` e pela porta de ação: a UP pede, e o guardião autoriza.

## 3. Contrato `quantum-up` v1 revisado

**Mudanças em relação a `c7f48bb`:**

- as regras 1 a 3 da seção 1;
- os tipos `cancelar` e `estado` com o motivo;
- os campos `sequencia` e `uso`;
- uma lista de códigos de erro;
- limites de tamanho;
- o formato do arquivo da v0.

**Envelope:**

```json
{
  "protocolo": "quantum-up",
  "versao": "1.0",
  "id": "uuid",
  "sequencia": 17,
  "em_resposta_a": "uuid ou null",
  "tipo": "ola",
  "emitido_em": "2026-12-11T21:00:00Z",
  "origem": {"sistema": "universidade-pessoal", "versao_app": "texto", "dispositivo": "pc"},
  "dados": {}
}
```

- `tipo`: `ola`, `contexto`, `pergunta`, `resposta`, `proposta_registro`, `decisao_registro`, `cancelar`, `parar`, `estado` ou `erro`.
- `origem.sistema`: `universidade-pessoal` ou `quantum`. `origem.dispositivo`: `pc` ou `celular`.
- **Versão:** a versão maior quebra a compatibilidade e a menor só acrescenta. Campo desconhecido é ignorado; tipo desconhecido recebe `erro` com o código `nao_suportado`. As versões aceitas são combinadas no `ola`.
- **`sequencia`:** cresce a cada mensagem de cada lado. Repetida ou menor é recusada com `fora_de_ordem`.
- **Limites:** 64 KiB por mensagem; `trecho` de no máximo 4.000 caracteres.

| Tipo | Quem manda | `dados` |
|---|---|---|
| `ola` | os dois | `versoes`, `capacidades` (`texto`, `voz`, `imagem`, ...) |
| `contexto` | UP | `area`, `unidade` (`Mxx.Uyy`), `bloco`, `objetivo`, `item` (IDs permanentes), `atividade`, `nivel_dominio` (NA, D0–D5), `trecho` (só o que o estudante selecionou) e `uso` (`so_esta_resposta` ou `memoria_pedagogica`, este só com consentimento dado na UP) |
| `pergunta` | UP | `texto`, `contexto_id` |
| `resposta` | QUANTUM | `texto`, `fontes`, `verificacao`, `estado` (`ok`, `parcial` ou `recusado`), `usou_nuvem` |
| `proposta_registro` | QUANTUM | `tipo_registro` (anotação, cartão ou conexão), `item` de destino, `conteudo`. **Só sugestão** |
| `decisao_registro` | UP | `proposta_id`, `aceito` ou `recusado`. Quem grava é a UP |
| `cancelar` | UP | `id` da pergunta em andamento |
| `parar` | os dois | sem dados. Sempre aceito; interrompe tudo na hora |
| `estado` | QUANTUM | `livre`, `ocupado`, `sem_modelo`, `freio_acionado` ou `sem_canal` |
| `erro` | os dois | `codigo` e `texto` curto |

`codigo` de `erro` aceita: `nao_suportado`, `mensagem_invalida`, `fora_de_ordem`, `nao_pareado`, `recusado_pelo_guardiao`, `freio_acionado`, `limite` ou `interno`.

**Não existe tipo para aprovar.** Qualquer mensagem da UP que tente aprovar é recusada com `mensagem_invalida`.

**v0 por arquivo (04.0):**

- um arquivo por mensagem: `quantum-up_<id>.json`, numa pasta escolhida pelo estudante;
- validade de 10 minutos;
- o QUANTUM só lê depois do comando `ler universidade`, digitado pelo Flavio;
- o `parar` da v0 é o do próprio QUANTUM e o do guardião, nunca um arquivo.

## 4. Requisitos novos para a Universidade Pessoal (acrescentam aos 10 de `plano_etapa04_universidade_pessoal.md`)

11. Não criar nenhuma tela ou botão que "aprove" ações do assistente.
12. Ter um botão **Parar** do assistente sempre visível quando ele estiver ativo, e que funcione mesmo sem resposta do QUANTUM. Nesse caso, a UP simplesmente para de mostrar e de enviar.
13. Gravar uma proposta do QUANTUM **só** pelo fluxo normal da UP, depois do "aceito" do estudante, com registro de que veio do assistente.
14. Para o futuro caminho C: manter o app funcionando sem a extensão e não depender de permissões amplas.
