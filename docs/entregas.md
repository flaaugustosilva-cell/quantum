# QUANTUM — as quatro entregas (diretriz permanente do Flavio, 16/12/2026)

Referência estratégica: Plano de Continuidade v1.1 (16/12/2026). Este arquivo é o controle interno.
O Flavio vê só as quatro entregas. Os marcos antigos (Q*, 02.x, frentes A–E, etapas 03–07) continuam
valendo como subdivisões técnicas, sem interação individual com ele. Nenhum objetivo, requisito
pedagógico ou mecanismo de segurança anterior foi retirado.

**Como trabalhar.** Desde 27/12/2026, Codex e Claude se alternam conforme [o fluxo de rodadas](regras/rodadas.md). O agente da vez faz o ciclo inteiro (diagnosticar → planejar → implementar → testar →
auditar → corrigir → validar) dentro do escopo aprovado. A comunicação com o Flavio diz só o que funciona,
o que falta e qual ação dele é indispensável. As autorizações ficam agrupadas numa lista única (fim deste
arquivo). Ainda precisam de aprovação: publicação, governança relevante, custos, novas permissões e ações
sensíveis.

**Prioridade:** utilidade para o estudo > segurança e dados > simplicidade > menos participação do Flavio >
confiabilidade > custo zero > velocidade > expansão.

## 1 · Universidade Inteligente (imediata)

| Pacote | Conteúdo (marcos internos) | Estado em 16/12 | Depende de |
|---|---|---|---|
| U-A Disponibilizar | Q1.1 (botões da ponte, assinatura do aparelho) + Q2.0 (contexto da aula) | Juntados no privado (`dee2d84`, `c8a6c85`); PR público 16 (`f47d54b`, app 99/99) aguardando o "pode publicar" | autorização de publicação |
| U-B Ativar a IA | Conta Groq + Cloudflare grátis, chave só no Secret, impressão do aparelho, ligar a ponte, roteiro real de 10 itens no Android com o notebook desligado (`docs/q1_1_ativacao.md`, `docs/q1_1_validacao.md`) | Pronto para configurar; ponte desligada | U-A; o Flavio cria as contas; autorização de ligar |
| U-C Estudo diário | Rotina diária/semanal ("Continuar meus estudos", "Tenho menos tempo hoje", dia de 1 hora), registro de evidências (objetivo, data, tarefa, resposta, ajuda, feedback), revisão espaçada adaptativa (1/7/30/90 como referência), lembrete de backup. Tudo local e offline. Aproveita `revisar.js`, `recomendacoes.js`, `trilha.js`, `backup.js` | Plano do dia (3 h / 1 h), atalhos, síntese no diário e lembrete de cópia feitos em 17/12; a revisão espaçada e a avaliação com evidência já existiam; falta adaptar o intervalo ao histórico | nada (não precisa da IA) |
| U-D Tutor | Q2.1 explicação contextual; Q2.2 três modos (avaliação, aprendizagem, correção; MAPII/PELA); a IA nunca atribui NA/D0–D5; resposta assistida não é evidência de domínio | Planejado (`docs/q2_tutor_contextual.md` v2) | U-B validado (Q2.1); Q2.2 protege avaliações |
| U-E Fontes e conexões | Q2.3 referências só da Biblioteca (V0–V4 + extensão), Q2.4 idiomas (pt/en/zh, proficiência avaliada à parte), Q2.5 conexões interdisciplinares; leitura de documentos com extração local | Planejado | U-D |
| U-F Memória acadêmica | Q3 memória editável (consultar, corrigir, exportar, excluir), objetivos formais das unidades, conflitos e cópias antigas | Planejado; backup e conflitos básicos já existem | U-C |

Primeira versão útil = U-A + U-C (funciona sem IA), com U-B logo que o Flavio configurar as contas.
Teste de referência: M01.U03 (Lógica e argumentação).

## 2 · Assistente Pessoal (alta)

B1 agenda e lembretes, B2 rotina, B3 Windows, B4 Android nativo, B5 sincronização privada, B6 voz, B7 Q
universal, B8 documentos, B9 automações, B10 proatividade supervisionada; etapas 03 (celular) e 04.7.
Começa pelo que é só leitura ou sugestão (N0–N1: agenda proposta, lembretes no próprio app). Nada que
altere arquivos, contas ou outros apps antes da Entrega 3 cobrir a categoria.

## 3 · Autonomia Segura (alta, em paralelo)

01, 02.0 e 02.1 juntadas. A ordem continua 02.2 guardião independente → 02.3 isolamento e proteção →
02.4 autorizações delegadas por categoria. D1–D8 da 02.2 aprovadas (11/12). **D9 (recibos para desfazer)
aguarda o Flavio**. Guardião e isolamento vêm antes de ampliar ações protegidas, e a delegação vem antes
das automações correspondentes. O verificador, o manifesto e a revisão independente continuam.

## 4 · Inteligência Avançada (progressiva)

Q4–Q5 coordenação entre modelos e pesquisa; Q6–Q7 documentos, multimídia e adaptação; Q8–Q10
laboratório, manutenção assistida e integração cognitiva supervisionada; QL (modelo no aparelho); frentes
D (D2–D8) e E (E1–E8); etapas 05–07. O autoaperfeiçoamento é sempre supervisionado e passa pela lista de
parada.

## Autorizações pendentes (lista única)

1. **Publicar o PR 16** (Q1.1 + Q2.0 no app): só interface; a ponte continua desligada.
2. **Contas Groq e Cloudflare** (o Flavio cria, no plano grátis, sem cartão), seguindo o guia; a chave
   nunca passa pelo chat.
3. **Ligar a ponte** (`PONTE_LIGADA=sim`) depois do passo 2, para o roteiro real no Android.
4. **D9 da 02.2**: o guardião grava um recibo por ação protegida (caminho, tamanho, SHA-256 antes e
   depois, estado: não iniciada, concluída, parcial ou indeterminada), sem o conteúdo das notas. Isso
   permite conferir a execução, achar uma falha parcial, desfazer e ver o resultado final. É um novo
   local de gravação em disco (lista de parada c). Recomendação: aprovar.
