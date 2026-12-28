package br.quantum.assistente;

import br.quantum.assistente.Pedido.Tipo;
import java.util.ArrayList;
import java.util.EnumSet;
import java.util.List;
import java.util.Set;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * Um pedido com várias tarefas, para uma autorização só. Vale apenas se cada parte for uma tarefa conhecida:
 * na dúvida, a frase continua inteira e segue como sempre. Aqui nada é feito.
 */
final class Varios {
    private Varios() {}

    static final int MAX = 6;
    /** Abrem outra tela: cabe uma por pedido, e ela fica para o fim. */
    static final Set<Tipo> ABRE = EnumSet.of(Tipo.ABRIR_APP, Tipo.AJUSTES, Tipo.LIGAR, Tipo.MENSAGEM, Tipo.ROTA, Tipo.PESQUISA, Tipo.AGENDA, Tipo.ESTUDAR, Tipo.TOCAR, Tipo.CAMERA);
    /** Ficam de fora: cada um tem a sua própria resposta ou o seu próprio cartão. */
    private static final Set<Tipo> FAZ = EnumSet.of(Tipo.LANTERNA, Tipo.VOLUME, Tipo.MUSICA, Tipo.ALARME, Tipo.TIMER, Tipo.LEMBRAR, Tipo.GUARDAR);
    private static final Set<Tipo> SOZINHAS = EnumSet.of(Tipo.RESPONDER, Tipo.ESQUECER, Tipo.LEMBRETES_APAGAR, Tipo.AVISOS_LIMPAR, Tipo.AVISOS_ABRIR, Tipo.LIBERAR, Tipo.MEXER,
            Tipo.AVISOS_VER, Tipo.AVISOS_RESUMIR, Tipo.AGENDA_VER, Tipo.DIA, Tipo.LEMBRETES_VER, Tipo.MEMORIA_VER);
    /** O texto delas vai até o fim da frase: nada depois é separado. */
    private static final Set<Tipo> ATE_O_FIM = EnumSet.of(Tipo.MENSAGEM, Tipo.RESPONDER, Tipo.GUARDAR);
    /** Têm texto livre, que pode ter um "e abra" dentro, como um nome de música. */
    private static final Set<Tipo> LIVRE = EnumSet.of(Tipo.TOCAR, Tipo.PESQUISA, Tipo.ROTA, Tipo.LEMBRAR, Tipo.AGENDA, Tipo.ABRIR_APP);

    /** Só formas de ordem: "me lembre de comprar pão e ligar para a Ana" é um lembrete só. */
    private static final String ORDEM = "(?:ligue|liga|acenda|acende|desligue|desliga|apague|apaga|aumente|aumenta|suba|sobe|abaixe|abaixa|baixe|baixa|diminua|diminui|pause|pausa|pare|para|continue|continua|toque|toca|coloque|coloca|ponha|p[oõ]e|bote|bota|crie|cria|marque|marca|inicie|inicia|ative|ativa|desative|desativa|programe|programa"
            + "|abra|abre|me\\s+(?:lembre|lembra|avise|avisa|acorde|acorda|leve|leva)|lembre|guarde|guarda|anote|anota|agende|agenda|pesquise|pesquisa|procure|procura|busque|busca|mande|manda|envie|envia|telefone|tire|tira|bata|grave|grava|filme|pule|pula|passe|passa|mude|muda|responda|responde|esque[cç]a|limpe|limpa"
            + "|(?:me\\s+)?(?:diga|diz|mostre|mostra|fale|fala)|veja|que\\s+horas|como\\s+est[aá]|quanto|timer|alarme|despertador|lembrete)(?=\\s)";
    private static final Pattern ENTRE = Pattern.compile("(?iu)(?:\\s*[,;.]\\s*(?:e\\s+)?|\\s+e\\s+|\\s+(?=(?:depois|em\\s+seguida|tamb[eé]m)\\s))(?:(?:depois|em\\s+seguida|ent[aã]o|tamb[eé]m|a[ií]|j[aá])\\s*,?\\s+)*(?=" + ORDEM + ")");
    private static final Pattern DIGA = Pattern.compile("(?iu)^(?:me\\s+)?(?:diga|diz|mostre|mostra|fale|fala)\\s+");

    static final class Lista {
        final List<Pedido> tarefas = new ArrayList<>();
        /** O motivo de não fazer nenhuma, ou null. */
        String motivo;
    }

    /** Null se a frase é um pedido só. */
    static Lista entender(String bruto) {
        String t = bruto == null ? "" : bruto.trim().replaceFirst("(?iu)^" + Interprete.GENTILEZA, "");
        // Quem manda escrever ou tocar em outro app usa os passos daquele app.
        if (Interprete.entender(t).tipo == Tipo.MEXER) return null;
        List<Pedido> partes = new ArrayList<>();
        Matcher m = ENTRE.matcher(t);
        int de = 0;
        while (true) {
            int ate = m.find() ? m.start() : t.length();
            Pedido p = Interprete.entender(t.substring(de, ate));
            if (ATE_O_FIM.contains(p.tipo) && ate < t.length()) {
                p = Interprete.entender(t.substring(de));
                ate = t.length();
            }
            if (p.tipo == Tipo.PERGUNTA) p = Interprete.entender(DIGA.matcher(t.substring(de, ate)).replaceFirst(""));
            if (!FAZ.contains(p.tipo) && !ABRE.contains(p.tipo) && !SOZINHAS.contains(p.tipo) && !leitura(p)) return null;
            partes.add(p);
            if (ate == t.length()) break;
            de = m.end();
        }
        if (partes.size() < 2) return null;
        Lista l = new Lista();
        Pedido abre = null;
        for (Pedido p : partes) {
            if (SOZINHAS.contains(p.tipo)) l.motivo = "Responder a alguém, apagar, mexer em outro app e ver agenda, notificações, lembretes ou memória eu faço um por vez.";
            else if (!ABRE.contains(p.tipo)) l.tarefas.add(p);
            else if (abre == null) abre = p;
            else l.motivo = "Só consigo abrir uma tela por pedido, porque uma ficaria na frente da outra.";
        }
        if (abre != null) l.tarefas.add(abre);
        if (partes.size() > MAX) l.motivo = "São até " + MAX + " tarefas por pedido.";
        return l;
    }

    static boolean leitura(Pedido p) { return p.tipo == Tipo.HORA || p.tipo == Tipo.BATERIA || p.tipo == Tipo.ESPACO || p.tipo == Tipo.CONTA; }

    /** O nome do app não existe e veio depois de um texto livre: "toca Entra e Abre a Porta" é uma música, não duas tarefas. */
    static boolean podeSerUmSo(List<Pedido> tarefas) {
        for (Pedido p : tarefas) if (LIVRE.contains(p.tipo) && p.tipo != Tipo.ABRIR_APP) return true;
        return false;
    }
}
