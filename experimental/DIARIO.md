# Diário experimental

Base validada em Linux no commit `91b046f7fe74b1ef3e47dc7f27d1db3729601aa9`. O checkout tinha 142 arquivos rastreados e estava limpo. A descoberta inicial executou 205 testes, com seis saltos sem C. A execução com os três motores GCC/OpenMP passou nos 205 testes. O trabalho segue num clone local sem remoto.

## v51

Hipótese de que lotes indexados bastam para selecionar evidências locais com custo dependente da vizinhança. As somas de cada rodada leem o mesmo estado anterior. O teste verificou convergência, inibição e orçamento. A fronteira é limitada a 128 nós e o método interrompe quando o orçamento impedir uma rodada completa. A ordenação usa ativação, peso e IDs para desempate. A consulta da v50 permanece disponível. Hubs podem provocar truncamento antes de qualquer seleção útil.
