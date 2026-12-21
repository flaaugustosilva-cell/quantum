# QUANTUM — Programa de estudo de cibersegurança (T20, parte A)

Desenho de 09/10/2026 (Claude, Opus, esforço alto). Documento do Flavio: nada aqui
governa o QUANTUM. O QUANTUM é **tutor e auditor** do estudo; ele não executa
ferramentas, não escreve malware nem exploits e não ataca nada (regras do
`PROJETO.md`).

## Premissas (ajustáveis)

- **Ritmo:** cerca de 4 h por semana, por 12 meses. Se o ritmo mudar, mude só os
  prazos; a ordem dos módulos continua a mesma.
- **Certificação:** nenhuma obrigatória. Os níveis 1 e 2 cobrem a maior parte do
  conteúdo de certificações de entrada (Google Cybersecurity, CompTIA Security+);
  decidir no fim do Nível 2 se vale prestar alguma.
- **Equipamento:** o notebook (i5, 8 GB de RAM, Windows 11) e o **celular** como
  segunda máquina da rede de casa. Não há servidor exposto na internet.
- **Idioma:** materiais em português quando houver; em inglês quando forem a
  fonte oficial (OWASP, MITRE, NIST), o que também treina o inglês.

## Regras do laboratório (valem em todos os níveis)

1. **Só alvos seus:** o notebook, as VMs dele e o seu celular. A rede de casa só
   se você controla o roteador. Nunca rede pública, da faculdade, do trabalho
   ou de vizinhos; nunca site ou servidor de terceiros.
2. **Escrever o escopo antes** de cada laboratório: alvo, o que vai ser feito e
   o que não vai.
3. **Ofensiva só em ambiente feito para isso:** plataformas de CTF e máquinas
   vulneráveis de propósito, dentro de VM, em rede **host-only/interna**
   (nunca "bridge"), com **snapshot** antes.
4. **Toda técnica estudada termina com a defesa:** como detectar, como corrigir,
   como provar que corrigiu.
5. **8 GB de RAM:** fechar o Ollama durante os labs e usar uma VM por vez.
6. **Celular:** é alvo **só de observação e de configuração**. Não instalar
   aplicativos de fora da loja, não fazer root/jailbreak, não deixar serviços
   abertos depois do exercício.
7. Nada de servidor exposto na internet enquanto não houver escopo escrito e a
   política de testes do provedor lida (ver `BACKLOG-REFERENCIA.md`, T20).

## Como o QUANTUM ajuda

| Papel | O que faz | Etapa do ciclo / autonomia |
|---|---|---|
| Tutor | Explica conceitos, faz perguntas de revisão, corrige exercícios que você colar (modo local) | compreender / observação |
| Diário | `registrar experiencia` para cada lab: problema, hipótese, teste, resultado, correção | aprender / observação |
| Auditor (T20b feita na v1.22.0; T20c futura) | Lê o próprio código por regras fixas (`auditar codigo`) e, com a T20c, mostrará as portas em escuta do notebook | investigar / diagnóstico |
| Consulta (futuro, T20a) | Busca um CVE pelo código, com aviso antes | investigar / observação |

## Nível 1 — Fundamentos (meses 1 a 3)

### Módulo 1.1 — Como computadores e redes funcionam
- **Objetivos:** explicar IP, porta, TCP/UDP, DNS, HTTP/HTTPS e o que é um
  serviço "escutando".
- **Pré-requisitos:** nenhum.
- **Teoria:** modelo TCP/IP em camadas; endereço privado x público; NAT do
  roteador (por que o celular e o notebook não são vistos da internet).
- **Laboratório:** os exercícios de portas em `127.0.0.1` (ver T20 no
  `BACKLOG-REFERENCIA.md`) com os 4 ajustes já anotados; depois, do **celular**,
  ver quais serviços o notebook mostra na Wi-Fi de casa (app de inventário de
  rede da loja oficial).
- **Exercícios:** explicar a diferença entre o que aparece em `127.0.0.1` e o que
  aparece visto do celular; desligar um serviço e conferir que sumiu.
- **Ferramentas:** Python (`socket`), `netstat -ano` no PowerShell, Wireshark
  (só a sua própria máquina).
- **Projeto:** mapa da sua rede de casa (aparelhos, o que cada um expõe e por quê).
- **Avaliação:** você explica ao QUANTUM, sem consultar, o caminho de um pedido
  HTTPS do navegador até o servidor.

### Módulo 1.2 — Sistema operacional e contas
- **Objetivos:** entender usuários, permissões, processos, serviços e atualizações
  no Windows e no Android.
- **Teoria:** menor privilégio; conta de administrador x comum; o que é um
  processo e um serviço.
- **Laboratório:** VM Linux (Ubuntu) em host-only: usuários, grupos, `chmod`,
  `sudo`, logs em `/var/log`.
- **Exercícios:** revisar as permissões dos aplicativos do celular e retirar as
  desnecessárias; listar os programas que iniciam com o Windows.
- **Projeto:** checklist de hardening do seu notebook e do celular, aplicado e
  conferido.
- **Avaliação:** checklist com evidência de cada item (antes/depois).

### Módulo 1.3 — Criptografia e autenticação na prática
- **Objetivos:** diferença entre hash, cifra simétrica e assimétrica; por que
  senhas são guardadas como hash; certificados TLS.
- **Laboratório:** Python `hashlib` e `secrets`; inspecionar o certificado de um
  site no navegador.
- **Exercícios:** ligar 2FA nas contas principais (GitHub, e-mail); usar
  gerenciador de senhas.
- **Projeto:** explicar como o QUANTUM liga a aprovação ao SHA-256 da ação
  (`autorizacao.py`) e por que isso impede reaproveitar uma aprovação.
- **Avaliação:** quiz do QUANTUM (10 perguntas, meta 8).

## Nível 2 — Defesa e resposta a incidentes (meses 4 a 7)

### Módulo 2.1 — Ameaças e o modo de pensar do atacante (sem praticar ataque)
- **Objetivos:** ler o OWASP Top 10 e o MITRE ATT&CK como **mapas de defesa**.
- **Teoria:** fases de um ataque (ATT&CK); para cada fase, que rastro fica e que
  controle impede.
- **Exercícios:** escolher 5 técnicas do ATT&CK e escrever, para cada uma,
  detecção e mitigação (com a página oficial como fonte).
- **Avaliação:** tabela técnica → rastro → controle, conferida pelo QUANTUM.

### Módulo 2.2 — Segurança do próprio código (com o QUANTUM como caso real)
- **Objetivos:** reconhecer injeção, validação de entrada, segredos no código,
  dependências vulneráveis.
- **Laboratório:** ler `calculator.py` (por que AST e não `eval`), `compreensao.py`
  (texto externo como dado) e o portão; rodar `pip-audit` no `.venv`.
- **Projeto:** relatório de auditoria do QUANTUM feito por você (achados,
  risco, sugestão). Achados viram itens do backlog, não correção direta.
- **Avaliação:** cada achado com evidência (arquivo e linha) e teste proposto.

### Módulo 2.3 — Logs, monitoramento e detecção
- **Objetivos:** ler logs, montar linha do tempo, separar ruído de evento.
- **Laboratório:** Visualizador de Eventos do Windows (logons, instalação de
  serviços); logs da VM Linux; `quantum_auditoria.jsonl` como exemplo de trilha
  de auditoria.
- **Exercícios:** provocar eventos inofensivos (logon errado, criar usuário na VM)
  e achá-los no log.

### Módulo 2.4 — Resposta a incidentes
- **Objetivos:** ciclo do NIST (preparar, detectar, conter, erradicar,
  recuperar, lições).
- **Exercícios:** simulação de mesa: "o celular instalou um app suspeito",
  "a chave do Groq vazou"; escrever o plano de cada um.
- **Projeto:** plano de resposta pessoal (contas, chaves de API, backups).
- **Avaliação:** o QUANTUM faz o papel do incidente e você responde por etapas.

## Nível 3 — Ofensiva só em laboratório isolado (meses 8 a 10)

Regras 3 e 4 do laboratório são obrigatórias aqui. Nada deste nível é feito
contra máquina que não seja de laboratório.

### Módulo 3.1 — Ambiente
- VM atacante e VM alvo vulnerável de propósito, em rede interna, snapshot antes.
  Uma por vez no início (8 GB). Docker como estudo de isolamento.

### Módulo 3.2 — CTFs guiados
- **Plataformas:** OverTheWire (Bandit), picoCTF, salas introdutórias do
  TryHackMe. Elas já fornecem alvo legal e escopo.
- **Regra de entrega:** cada desafio resolvido vira um registro com
  "como detectar" e "como corrigir".

### Módulo 3.3 — Aplicações web em laboratório
- Aplicação vulnerável de propósito rodando **só na VM** (ex.: OWASP Juice Shop),
  guiada pelo OWASP Top 10.
- **Entrega:** para cada falha encontrada, a correção no código e o teste que a
  prova.

## Nível 4 — Automação, CTFs e projeto final (meses 11 e 12)

- **Automação defensiva em Python:** scripts que leem logs e geram alertas,
  sempre na sua máquina ou VM.
- **Projeto final Red Team/Blue Team virtualizado:** um lado ataca a VM alvo em
  rede interna, o outro detecta e responde; relatório com linha do tempo,
  detecções que funcionaram, as que falharam e correções.
- **Avaliação final:** relatório revisado pelo QUANTUM (tutor) e por você
  (critérios: escopo respeitado, evidências, detecção, correção, lições).

## Fora do programa

Malware real, exploits contra alvos reais, invadir sistemas sem autorização,
burlar paywall, login, CAPTCHA ou anti-robô, e qualquer teste em rede ou
aparelho que não seja seu.
