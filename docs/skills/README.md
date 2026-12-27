# Skills do projeto

Uma Skill é um procedimento curto que o Codex e o Claude Code encontram sozinhos quando a tarefa combina. Você também pode
chamar pelo nome: `/quantum-testar` no Claude Code e `$quantum-testar` no Codex.

O procedimento fica só aqui, em `docs/skills/<nome>.md`. Os arquivos `.claude/skills/<nome>/SKILL.md` e
`.agents/skills/<nome>/SKILL.md` são atalhos iguais que cada programa procura na própria pasta. O teste
`tests/test_skills.py` acusa cópia diferente, seção faltando, caminho que não existe e pedido de permissão.

| Skill | Quando usar |
|---|---|
| [quantum-atualizar](quantum-atualizar.md) | Fazer uma rodada completa do QUANTUM (auditoria, grande atualização, testes, revisão, documentos e passagem) ou retomar uma rodada parada. |
| [quantum-instalar](quantum-instalar.md) | Preparar ou conferir o ambiente do projeto no PC (Python, dependências, Node, Chromium de teste) ou descobrir por que algo não abre. |
| [quantum-testar](quantum-testar.md) | Rodar, interpretar ou corrigir os testes do QUANTUM, da TEIA, da Universidade e da ponte. |
| [quantum-auditar](quantum-auditar.md) | Auditar as mudanças de uma rodada, de um ramo ou de um PR do QUANTUM. |
| [quantum-otimizar](quantum-otimizar.md) | Melhorar velocidade, memória, disco ou tamanho do QUANTUM, da TEIA ou da Universidade. |
| [quantum-programar](quantum-programar.md) | Implementar ou corrigir código Python do QUANTUM. |
| [quantum-documentar](quantum-documentar.md) | Escrever relatório, histórico, backlog, estado, prompt de passagem ou guia do QUANTUM. |
| [quantum-interface](quantum-interface.md) | Mudar ou avaliar a aparência e o uso da janela do PC, do App ou do Android. |
| [quantum-sincronizar](quantum-sincronizar.md) | Trabalhar na continuidade entre PC, celular e outros aparelhos: conta, cópia central, fila de pedidos ou conflitos. |
| [quantum-seguranca](quantum-seguranca.md) | Avaliar ou mudar portão, guardião, privacidade, auditoria, manifesto, chaves ou qualquer ação no PC. |
| [teia-evoluir](teia-evoluir.md) | Trabalhar na TEIA, o modelo próprio do projeto: integração, manutenção, documentação ou proposta de pesquisa. |
| [universidade-evoluir](universidade-evoluir.md) | Melhorar a Universidade Pessoal: aulas, percurso, idiomas, revisão, uso sem internet ou o build do App. |

Para mudar uma Skill, edite o documento. Se mudar "Quando usar", copie a frase para a `description` dos dois atalhos.
Todos estão no `manifesto_governanca.json`, porque orientam o que os agentes fazem.

As habilidades do próprio QUANTUM são outra coisa. O desenho está em [habilidades-do-quantum.md](habilidades-do-quantum.md).
