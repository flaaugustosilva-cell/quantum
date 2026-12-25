# Revisão separada da candidata pública v100

Candidata `2c7fb9ecdcb424ba15d9d031c8376f7fbef1f64b`. O commit adiciona apenas `teia1000.py` e seu teste. A classe pública herda diretamente da v92 sem métodos próprios. O controle por introspecção confirmou que todos os atributos públicos da classe v92 são herdados por identidade e que os cinco tipos reexportados referenciam os objetos originais.

O comando `python -B -S -m unittest test_teia1000 -v` passou. O controle percorre aquisição, abstenção por marcador, diagnóstico com evidência insuficiente, decisão após duas fontes, prova pelo snapshot e revisão da premissa. A fotografia anterior permanece estável, a nova perde a prova e a conclusão não é promovida a fato.

A revisão separada cobriu o ponto de entrada e seu controle focal. A suíte integral, a matriz histórica, as verificações de integridade e as interrupções foram responsabilidades da avaliação formal.
