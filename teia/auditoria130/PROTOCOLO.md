# v130: ler os fatos da unidade 5 (protocolo antes da prova)

25/12/2026. O Flavio pediu que a TEIA treine com as aulas (16h28). O caminho (só a U05, até 2 tentativas) foi
escolhido pelo coordenador do projeto, que não é o Flavio. Se as duas reprovarem, o treino para até haver pedidos reais.

**Tarefa:** "O teste muda uma coisa só, ou mais de uma coisa muda junto?"
**Ideia:** ler cada situação como fatos (de um grupo, do outro, de todos; ligado ou não à pergunta) e aprender a regra
em poucos números. As expressões que marcam grupo e igualdade foram escritas à mão, olhando só o treino.

**Exercícios:** 120 pares novos escritos por outro agente (Sonnet), que não viu o modelo: 40 de treino e duas provas de 40.
Quem programa não leu as provas. O treino junta 11 pares antigos. Treino e provas têm o mesmo autor: é um limite.
- PROVA-A `bf6a3b83…` (1ª tentativa), PROVA-B `4728ce4d…` (só para a 2ª, se houver).
- Validação cruzada no treino: 83 de 102. É otimista, porque os fatos foram ajustados ali.

| Portão | Mínimo (80 itens, 40 pares) |
|---|---|
| 1. Certas | 56 (acaso 40) |
| 2. Acima da v129 com o mesmo treino e da regra "tem mesmo/igual, então é justa" | 6 a mais que a melhor |
| 3. Pares com os dois certos | 20 (acaso 10) |
| 4. "Sei" | em 24 ou mais, com 85% de acerto |
| 5. Tempo e sementes | até 20 ms; PYTHONHASHSEED 1 e 2 iguais |

**Previsão:** 50% a 70%. Cumprir significa que ela reconhece esta ideia em situações novas do mesmo estilo; não é
domínio da unidade nem do módulo. Informa: os 5 pares da reserva da v129, de outro autor.

## 2ª e última tentativa (escrito antes de abrir a PROVA-B)
A 1ª (f0c37dd) acertou 61 de 80 (v129: 52), com 22 pares, mas reprovou no portão 4: disse saber em 56 e acertou 43 (77%).
Mudanças:
- A PROVA-A, já usada, entra no treino (91 pares ao todo).
- Cinco números novos: o que sobra de informação própria em cada grupo, medidas diferentes, "não muda" e parecidos.
- O "sei" fica mais exigente: 93% em ao menos 40 exercícios refeitos sem o par (antes, 90% em 20).
Validação cruzada: 147 de 182. **Os portões são os mesmos.** Previsão: 50% a 65%.
