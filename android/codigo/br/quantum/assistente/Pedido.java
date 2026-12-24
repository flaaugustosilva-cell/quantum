package br.quantum.assistente;

/** O que o QUANTUM entendeu. É só uma proposta: nada acontece até o toque em "Fazer". */
public final class Pedido {
    public enum Tipo {
        // Só leem o aparelho e respondem na tela.
        AJUDA, HORA, BATERIA, ESPACO,
        // Conta ou data já resolvida aqui: "texto" é a resposta.
        CONTA,
        // Pedem o toque em "Fazer".
        ABRIR_APP, AJUSTES, ALARME, TIMER, LANTERNA, VOLUME, LIGAR, MENSAGEM, ROTA, PESQUISA, AGENDA, ESTUDAR,
        // MUSICA: a = tecla de mídia. TOCAR: "texto" é o que procurar no app de música. CAMERA: a = 1 para vídeo.
        MUSICA, TOCAR, CAMERA,
        // Notificações: ver só lê; resumir vira pergunta com cartão; abrir e limpar pedem o "Fazer".
        AVISOS_VER, AVISOS_RESUMIR, AVISOS_ABRIR, AVISOS_LIMPAR,
        // Responde uma conversa pela notificação dela: "quem" diz a conversa, "texto" vai exatamente como foi dito.
        RESPONDER,
        // Lembretes do próprio QUANTUM. Em LEMBRAR, a = hora e b = minuto; a = -1 quer dizer "daqui a b segundos".
        LEMBRAR, LEMBRETES_VER, LEMBRETES_APAGAR,
        // Lê a agenda do celular: a = daqui a quantos dias começa, b = quantos dias.
        AGENDA_VER,
        // Agenda, lembretes e notificações de hoje, juntos e só na tela.
        DIA,
        // Memória do celular. Em MEMORIA_VER, "quem" guarda a frase inteira: sem nota sobre o assunto, ela vira pergunta.
        GUARDAR, MEMORIA_VER, ESQUECER,
        // Tocar e digitar em outro app: "quem" diz o app, "texto" os passos. LIBERAR: a = 1 põe o app na lista, 0 tira, -1 mostra.
        MEXER, LIBERAR,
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
    public final String quem;

    Pedido(Tipo tipo, String texto, int a, int b, int dias) { this(tipo, texto, a, b, dias, ""); }

    private Pedido(Tipo tipo, String texto, int a, int b, int dias, String quem) {
        this.tipo = tipo;
        this.texto = texto;
        this.a = a;
        this.b = b;
        this.dias = dias;
        this.quem = quem;
    }

    static Pedido responder(String quem, boolean grupo, String texto) { return new Pedido(Tipo.RESPONDER, texto, grupo ? 1 : 0, 0, 0, quem); }
    static Pedido lembrar(String assunto, String frase) { return new Pedido(Tipo.MEMORIA_VER, assunto, 0, 0, 0, frase); }
    static Pedido mexer(String app, String passos) { return new Pedido(Tipo.MEXER, passos, 0, 0, 0, app); }
    static Pedido liberar(String app, int como) { return new Pedido(Tipo.LIBERAR, "", como, 0, 0, app); }
    static Pedido de(Tipo tipo) { return new Pedido(tipo, "", 0, 0, 0); }
    static Pedido de(Tipo tipo, String texto) { return new Pedido(tipo, texto, 0, 0, 0); }
    static Pedido de(Tipo tipo, int a, int b) { return new Pedido(tipo, "", a, b, 0); }

    public boolean soLeitura() {
        return tipo == Tipo.AJUDA || tipo == Tipo.HORA || tipo == Tipo.BATERIA || tipo == Tipo.ESPACO || tipo == Tipo.CONTA || tipo == Tipo.FALTA;
    }
}
