package br.quantum.assistente;

/** O que o QUANTUM entendeu. É só uma proposta: nada acontece até o toque em "Fazer". */
public final class Pedido {
    public enum Tipo {
        // Só leem o aparelho e respondem na tela.
        AJUDA, HORA, BATERIA, ESPACO,
        // Pedem o toque em "Fazer".
        ABRIR_APP, AJUSTES, ALARME, TIMER, LANTERNA, VOLUME, LIGAR, MENSAGEM, ROTA, PESQUISA, AGENDA,
        // Notificações: ver só lê; resumir vira pergunta com cartão; abrir e limpar pedem o "Fazer".
        AVISOS_VER, AVISOS_RESUMIR, AVISOS_ABRIR, AVISOS_LIMPAR,
        // Pede o toque em "Fazer" e sai do aparelho, para a ponte.
        PERGUNTA,
        // Entendeu a intenção, mas falta um dado.
        FALTA
    }

    public final Tipo tipo;
    public final String texto;
    public final int a;
    public final int b;
    public final int dias;

    Pedido(Tipo tipo, String texto, int a, int b, int dias) {
        this.tipo = tipo;
        this.texto = texto;
        this.a = a;
        this.b = b;
        this.dias = dias;
    }

    static Pedido de(Tipo tipo) { return new Pedido(tipo, "", 0, 0, 0); }
    static Pedido de(Tipo tipo, String texto) { return new Pedido(tipo, texto, 0, 0, 0); }
    static Pedido de(Tipo tipo, int a, int b) { return new Pedido(tipo, "", a, b, 0); }

    public boolean soLeitura() {
        return tipo == Tipo.AJUDA || tipo == Tipo.HORA || tipo == Tipo.BATERIA || tipo == Tipo.ESPACO || tipo == Tipo.FALTA;
    }
}
