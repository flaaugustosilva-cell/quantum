# QUANTUM — Limpeza: scripts e classe B

Detalhes da "Limpeza" do `PROJETO.md`. A classe A (automática), a lista "Nunca" e os
"Modelos descartados" ficam em `docs/regras/fluxo-e-limpeza.md` (resumo no `PROJETO.md`); vale o texto mais restritivo.

**Scripts de apoio (pasta `ferramentas/`, fora do código do QUANTUM; o QUANTUM não os chama).**
Rodar com `powershell -ExecutionPolicy Bypass -File .\ferramentas\<script>.ps1` (vale só
para aquela execução). `limpar-ramos.ps1` faz a classe A (A1 a A5); só apaga no GitHub o
ramo cujo SHA seja igual ao que foi juntado. `testar-ramo.ps1 <ramo>` faz fetch, entra no
ramo, roda os testes e mostra a versão; não faz push, não apaga e **não faz `git pull`**:
rode `git pull origin <ramo>` antes se o ramo local puder estar atrasado.
`atualizar-clones.ps1` (rodar no fim de cada tarefa, depois do push do `main`): nas pastas
`C:\Users\flavi\quantum-gemini` e `C:\Users\flavi\QUANTUM`, **só se o ramo atual for `main`**,
faz `git fetch --prune`, `git pull --ff-only` e mostra `git log -1 --oneline`; se o ramo não for
`main`, pula a pasta e avisa. Nunca troca de ramo, nunca descarta nem apaga nada, nunca toca em `dados/`.


#### Classe B — detectar, mostrar e esperar o "sim" do Flavio

- **B1.** Modelos do Ollama que não estão na lista "Modelos descartados" e
  não são o padrão nem o rápido. Se o Flavio disser sim, acrescentar o modelo
  à lista "Modelos descartados", num ramo próprio.
- **B2.** Arquivo, script ou teste que nada mais usa: propor a remoção num
  ramo próprio, como qualquer tarefa.
- **B3.** Restos da T18b (`GEMINI_API_KEY`, `MISTRAL_API_KEY` e o pacote
  `google-genai`): verificar sem imprimir valor e perguntar antes de
  desinstalar.
