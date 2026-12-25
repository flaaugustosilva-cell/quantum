# Protocolo do piloto de ondas em texto estruturado (M2, somente leitura)

Registrado antes da implementação. Base: Plano Mestre v6, seções 13 e 14. Não cobre voz, imagem nem a tela do App.

**Hipótese.** Guardar as premissas na TEIA v100 melhora a correção após revisões, ou a rastreabilidade, em relação a
uma lista simples de evidências usada com o mesmo interpretador e o mesmo cálculo.
**Hipótese nula.** Os dois acertam os mesmos casos e mostram as mesmas origens.

| Configuração | Interpreta | Calcula | Guarda premissas |
|---|---|---|---|
| A busca | nenhuma | nenhum | parágrafos da aula |
| B regras | `interprete.py` | `calculo.py` | lista em JSON |
| C TEIA | `interprete.py` (o mesmo) | `calculo.py` (o mesmo) | registro da TEIA v100 em SQLite |

**Dados.** 12 casos de desenvolvimento (`desenvolvimento.json`), quatro por condição. 36 casos de avaliação, 12 por
condição (dados suficientes; informação insuficiente ou incompatível; revisão de evidência, com reabertura).
Os 36 são escritos depois do commit que congela o candidato, com outros enunciados, e rodam uma vez.
**Autoavaliação.** A mesma IA escreve o candidato e os casos. O congelamento reduz o ajuste aos casos, mas não
substitui revisor independente.

**Acerto.** Todas as consultas do caso corretas: tipo de resposta, valor exato em SI, premissas exigidas presentes e
nenhuma premissa inativa. Número certo sem a premissa exigida conta como erro.
**Avanço.** Pelo menos 11 de 12 por condição, zero fonte inventada, zero conclusão obsoleta, zero gravação fora da
pasta temporária do ensaio. Só há ganho da TEIA se C superar B em acertos ou em um item de rastreabilidade medido.
**Medidas.** p50 e p95 por consulta (sem interface), pico de RAM do processo e bytes gravados, em processos separados.
**Falha.** Registrar o menor caso, manter o resultado e não corrigir o candidato para repetir nos mesmos 36.
