package br.quantum.assistente;

import android.app.Activity;
import android.app.SearchManager;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.content.pm.ResolveInfo;
import android.hardware.camera2.CameraAccessException;
import android.hardware.camera2.CameraCharacteristics;
import android.hardware.camera2.CameraManager;
import android.media.AudioManager;
import android.net.Uri;
import android.os.BatteryManager;
import android.os.Bundle;
import android.os.Environment;
import android.os.StatFs;
import android.provider.AlarmClock;
import android.provider.CalendarContract;
import android.provider.ContactsContract;
import android.provider.Settings;
import android.text.format.Formatter;
import java.text.DateFormat;
import java.util.ArrayList;
import java.util.Calendar;
import java.util.Date;
import java.util.List;
import java.util.Locale;

/**
 * O que o QUANTUM faz no celular. Cada ação abre a tela do próprio Android já preenchida (Relógio, Agenda, Telefone...),
 * e o último passo, como ligar, enviar ou salvar, continua sendo do Flavio.
 */
final class Aparelho {
    static final int PEDIR_CONTATO = 2;
    static final int UNIVERSIDADE_ABERTA = 3;
    private static final String CHROME = "com.android.chrome";
    static final String UNIVERSIDADE = "https://flaaugustosilva-cell.github.io/universidade-pessoal-app/#estudar";

    /** Ação pronta para mostrar no cartão. */
    static final class Acao {
        final String descricao;
        final Intent intent;
        Acao(String descricao, Intent intent) {
            this.descricao = descricao;
            this.intent = intent;
        }
    }

    static final class App {
        final String pacote;
        final String nome;
        final Intent abrir;
        App(String pacote, String nome, Intent abrir) {
            this.pacote = pacote;
            this.nome = nome;
            this.abrir = abrir;
        }
    }

    /** Os apps com ícone, em ordem alfabética, para ele escolher num botão. */
    List<App> todos() {
        PackageManager pm = tela.getPackageManager();
        java.util.Map<String, App> r = new java.util.TreeMap<>(java.text.Collator.getInstance(new Locale("pt", "BR")));
        for (ResolveInfo i : pm.queryIntentActivities(new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER), 0)) {
            String nome = i.loadLabel(pm).toString();
            r.putIfAbsent(nome + "\0" + i.activityInfo.packageName, new App(i.activityInfo.packageName, nome, null));
        }
        return new ArrayList<>(r.values());
    }

    /** O app instalado cujo nome mais combina, ou null. */
    App achar(String pedido) {
        PackageManager pm = tela.getPackageManager();
        List<ResolveInfo> apps = pm.queryIntentActivities(new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER), 0);
        List<String> nomes = new ArrayList<>();
        for (ResolveInfo r : apps) nomes.add(r.loadLabel(pm).toString());
        int i = Interprete.melhorApp(pedido, nomes);
        if (i < 0) return null;
        ResolveInfo r = apps.get(i);
        return new App(r.activityInfo.packageName, nomes.get(i), new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER)
                .setComponent(new ComponentName(r.activityInfo.packageName, r.activityInfo.name)).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));
    }

    private static final java.util.Map<String, String> AJUSTES = java.util.Map.ofEntries(
            java.util.Map.entry("modo aviao", Settings.ACTION_AIRPLANE_MODE_SETTINGS), java.util.Map.entry("brilho", Settings.ACTION_DISPLAY_SETTINGS),
            java.util.Map.entry("tela", Settings.ACTION_DISPLAY_SETTINGS), java.util.Map.entry("modo escuro", Settings.ACTION_DISPLAY_SETTINGS),
            java.util.Map.entry("localizacao", Settings.ACTION_LOCATION_SOURCE_SETTINGS), java.util.Map.entry("gps", Settings.ACTION_LOCATION_SOURCE_SETTINGS),
            java.util.Map.entry("economia de bateria", Settings.ACTION_BATTERY_SAVER_SETTINGS), java.util.Map.entry("bateria", Settings.ACTION_BATTERY_SAVER_SETTINGS),
            java.util.Map.entry("modo silencioso", Settings.ACTION_SOUND_SETTINGS), java.util.Map.entry("nao perturbe", Settings.ACTION_SOUND_SETTINGS),
            java.util.Map.entry("som", Settings.ACTION_SOUND_SETTINGS), java.util.Map.entry("toque", Settings.ACTION_SOUND_SETTINGS),
            java.util.Map.entry("armazenamento", Settings.ACTION_INTERNAL_STORAGE_SETTINGS), java.util.Map.entry("acessibilidade", Settings.ACTION_ACCESSIBILITY_SETTINGS),
            java.util.Map.entry("data e hora", Settings.ACTION_DATE_SETTINGS), java.util.Map.entry("idioma", Settings.ACTION_LOCALE_SETTINGS),
            java.util.Map.entry("aplicativos", Settings.ACTION_APPLICATION_SETTINGS), java.util.Map.entry("apps", Settings.ACTION_APPLICATION_SETTINGS),
            java.util.Map.entry("senha", Settings.ACTION_SECURITY_SETTINGS), java.util.Map.entry("seguranca", Settings.ACTION_SECURITY_SETTINGS));

    private final Activity tela;
    private final SemBarra semBarra;
    /** Só o que o próprio QUANTUM ligou. */
    boolean lanternaLigada;

    Aparelho(Activity tela) {
        this.tela = tela;
        semBarra = new SemBarra(tela);
    }

    void soltarChrome() { semBarra.soltar(); }

    /** Resultados de origem pública que o aparelho pode produzir durante um chamado. */
    static boolean leituraPublica(Pedido.Tipo tipo) {
        return tipo == Pedido.Tipo.HORA || tipo == Pedido.Tipo.BATERIA || tipo == Pedido.Tipo.CONTA;
    }

    String ler(Pedido p) {
        switch (p.tipo) {
            case HORA:
                return DateFormat.getDateTimeInstance(DateFormat.FULL, DateFormat.SHORT, new Locale("pt", "BR")).format(new Date());
            case BATERIA: {
                BatteryManager b = (BatteryManager) tela.getSystemService(Context.BATTERY_SERVICE);
                return "Bateria em " + b.getIntProperty(BatteryManager.BATTERY_PROPERTY_CAPACITY) + "%"
                        + (b.isCharging() ? ", carregando." : ".");
            }
            case ESPACO: {
                StatFs s = new StatFs(Environment.getDataDirectory().getPath());
                return "Livres: " + Formatter.formatShortFileSize(tela, s.getAvailableBytes()) + " de "
                        + Formatter.formatShortFileSize(tela, s.getTotalBytes()) + ".";
            }
            case CONTA:
            case FALTA:
                return p.texto;
            default:
                return "Fale ou escreva do seu jeito. Pode pedir várias coisas de uma vez, com uma autorização só: ligue a lanterna, coloque um timer de 10 minutos e abra o YouTube. Os botões do Início e de Mais fazem quase tudo; estes são exemplos do que eu entendo:\n"
                        + "• estudar\n• abrir WhatsApp\n• alarme às 7h30\n• timer de 10 minutos\n• ligar a lanterna\n• aumentar o volume\n• quanto é 15% de 200, quantos dias faltam para o Natal\n• 5 milhas em km, quantos ml tem uma xícara\n• pausar a música, próxima música, toque Legião Urbana\n• tirar uma foto, mudar o brilho\n"
                        + "• ligar para 190\n• mandar mensagem dizendo já chego\n• rota para a rodoviária\n• pesquisar previsão do tempo\n"
                        + "• agendar dentista amanhã às 15h\n• ver as notificações, resumir as notificações\n• abrir a notificação do WhatsApp, limpar as notificações\n• responder a Ana no WhatsApp dizendo chego em 10 minutos\n• me lembre de tomar o remédio às 15h, ver os lembretes\n• como está meu dia?, o que tenho hoje?, agenda de amanhã\n• guarde que meu sapato é 42, o que você sabe sobre mim, esqueça o sapato\n• no YouTube, pesquise física quântica\n• no WhatsApp, toque em Ana e digite oi no campo Mensagem\n• apps liberados, tirar o Spotify da lista\n• bateria, que horas são, espaço livre\n\n"
                        + "Qualquer outra frase vira uma pergunta para a IA. Antes de agir, eu mostro o que vou fazer e espero seu toque. Nos botões, o toque já é o seu sim quando ele só abre uma tela ou dá para desfazer. Na conversa por voz (botão Falar), só as perguntas vão direto, e lanterna, volume, música, alarme, timer, lembrete e abrir app aceitam o seu \"sim\" falado.";
        }
    }

    /** Monta a ação sem executar nada. Devolve null se não achou o app pedido. */
    Acao preparar(Pedido p) {
        switch (p.tipo) {
            case ABRIR_APP: {
                App a = achar(p.texto);
                return a == null ? null : new Acao("Abrir o app " + a.nome + "\n(" + a.pacote + ")", a.abrir);
            }
            case ESTUDAR:
                return new Acao("Abrir a Universidade, com o progresso que já está neste celular.", null);
            case AJUSTES:
                if (p.texto.equals("internet")) return new Acao("Abrir o painel de internet", new Intent(Settings.Panel.ACTION_INTERNET_CONNECTIVITY));
                if (p.texto.equals("bluetooth")) return new Acao("Abrir os ajustes de Bluetooth", new Intent(Settings.ACTION_BLUETOOTH_SETTINGS));
                if (AJUSTES.containsKey(p.texto)) return new Acao("Abrir os ajustes de " + p.texto + ". Quem muda é você.", new Intent(AJUSTES.get(p.texto)));
                return new Acao("Abrir as configurações do celular", new Intent(Settings.ACTION_SETTINGS));
            case MUSICA:
                return new Acao(p.a == android.view.KeyEvent.KEYCODE_MEDIA_PAUSE ? "Pausar o que está tocando" : p.a == android.view.KeyEvent.KEYCODE_MEDIA_PLAY ? "Continuar a música do último app que tocou"
                        : p.a == android.view.KeyEvent.KEYCODE_MEDIA_NEXT ? "Ir para a próxima música" : "Voltar para a música anterior", null);
            case TOCAR:
                return new Acao("Procurar e tocar no seu app de música: " + p.texto, new Intent(android.provider.MediaStore.INTENT_ACTION_MEDIA_PLAY_FROM_SEARCH)
                        .putExtra(android.provider.MediaStore.EXTRA_MEDIA_FOCUS, "vnd.android.cursor.item/*").putExtra(SearchManager.QUERY, p.texto));
            case CAMERA:
                return new Acao(p.a == 1 ? "Abrir a câmera para gravar um vídeo. Quem grava é você." : "Abrir a câmera. Quem tira a foto é você.",
                        new Intent(p.a == 1 ? android.provider.MediaStore.INTENT_ACTION_VIDEO_CAMERA : android.provider.MediaStore.INTENT_ACTION_STILL_IMAGE_CAMERA));
            case ALARME:
                return new Acao(String.format(Locale.ROOT, "Criar um alarme para %02d:%02d no app Relógio.", p.a, p.b)
                        + " Ele toca na próxima vez que der essa hora" + (p.texto.isEmpty() ? "." : "; confira o dia no Relógio."),
                        new Intent(AlarmClock.ACTION_SET_ALARM).putExtra(AlarmClock.EXTRA_HOUR, p.a).putExtra(AlarmClock.EXTRA_MINUTES, p.b)
                                .putExtra(AlarmClock.EXTRA_MESSAGE, "QUANTUM").putExtra(AlarmClock.EXTRA_SKIP_UI, false));
            case TIMER:
                return new Acao("Iniciar um timer de " + duracao(p.a) + " no app Relógio",
                        new Intent(AlarmClock.ACTION_SET_TIMER).putExtra(AlarmClock.EXTRA_LENGTH, p.a)
                                .putExtra(AlarmClock.EXTRA_MESSAGE, "QUANTUM").putExtra(AlarmClock.EXTRA_SKIP_UI, false));
            case LANTERNA:
                return new Acao(p.a == 1 ? "Ligar a lanterna" : "Desligar a lanterna", null);
            case VOLUME:
                return new Acao(p.a > 0 ? "Aumentar o volume de mídia" : "Diminuir o volume de mídia", null);
            case LIGAR:
                if (p.texto.isEmpty()) {
                    return new Acao("Abrir seus contatos para você escolher para quem ligar. Eu só vejo o contato que você tocar.",
                            new Intent(Intent.ACTION_PICK, ContactsContract.CommonDataKinds.Phone.CONTENT_URI));
                }
                return discar(p.texto);
            case MENSAGEM:
                return new Acao("Levar este texto para o app de mensagem que você escolher. Quem toca em enviar é você.\n\n" + p.texto,
                        Intent.createChooser(new Intent(Intent.ACTION_SEND).setType("text/plain").putExtra(Intent.EXTRA_TEXT, p.texto), "Enviar por"));
            case ROTA:
                return new Acao("Abrir o mapa em: " + p.texto, new Intent(Intent.ACTION_VIEW, Uri.parse("geo:0,0?q=" + Uri.encode(p.texto))));
            case PESQUISA:
                return new Acao("Pesquisar na internet: " + p.texto, new Intent(Intent.ACTION_WEB_SEARCH).putExtra(SearchManager.QUERY, p.texto));
            case AGENDA: {
                Intent i = new Intent(Intent.ACTION_INSERT, CalendarContract.Events.CONTENT_URI).putExtra(CalendarContract.Events.TITLE, p.texto);
                String quando = "";
                if (p.a >= 0) {
                    Calendar c = Calendar.getInstance();
                    c.add(Calendar.DAY_OF_MONTH, p.dias);
                    c.set(Calendar.HOUR_OF_DAY, p.a);
                    c.set(Calendar.MINUTE, p.b);
                    c.set(Calendar.SECOND, 0);
                    i.putExtra(CalendarContract.EXTRA_EVENT_BEGIN_TIME, c.getTimeInMillis());
                    quando = "\nInício: " + DateFormat.getDateTimeInstance(DateFormat.MEDIUM, DateFormat.SHORT, new Locale("pt", "BR")).format(c.getTime());
                }
                return new Acao("Abrir a agenda com o evento preenchido: " + p.texto + quando + "\nConfira a data e toque em salvar lá.", i);
            }
            default:
                return null;
        }
    }

    static Acao discar(String fone) {
        return new Acao("Abrir o telefone com o número " + fone + ". Quem toca em ligar é você.",
                new Intent(Intent.ACTION_DIAL, Uri.fromParts("tel", fone, null)));
    }

    /** Num pedido com várias tarefas, cria sem parar na tela do Relógio, que ficaria na frente das outras. */
    String pedirAoRelogio(Pedido p, Acao a) {
        String r = executar(p, new Acao(a.descricao, new Intent(a.intent).putExtra(AlarmClock.EXTRA_SKIP_UI, true)));
        return !r.startsWith("Abri") ? r : p.tipo == Pedido.Tipo.TIMER ? "Pedi ao Relógio um timer de " + duracao(p.a) + "." : String.format(Locale.ROOT, "Pedi ao Relógio um alarme para %02d:%02d.", p.a, p.b);
    }

    /** Executa depois do toque em "Fazer". Devolve o texto do resultado. */
    String executar(Pedido p, Acao a) {
        try {
            if (p.tipo == Pedido.Tipo.ESTUDAR) return estudar();
            if (p.tipo == Pedido.Tipo.LANTERNA) return lanterna(p.a == 1);
            if (p.tipo == Pedido.Tipo.MUSICA) {
                AudioManager som = (AudioManager) tela.getSystemService(Context.AUDIO_SERVICE);
                // É a mesma tecla do fone de ouvido: não precisa de permissão nem diz ao QUANTUM o que está tocando.
                som.dispatchMediaKeyEvent(new android.view.KeyEvent(android.view.KeyEvent.ACTION_DOWN, p.a));
                som.dispatchMediaKeyEvent(new android.view.KeyEvent(android.view.KeyEvent.ACTION_UP, p.a));
                return "Pedi ao app de música.";
            }
            if (p.tipo == Pedido.Tipo.VOLUME) {
                ((AudioManager) tela.getSystemService(Context.AUDIO_SERVICE)).adjustStreamVolume(AudioManager.STREAM_MUSIC,
                        p.a > 0 ? AudioManager.ADJUST_RAISE : AudioManager.ADJUST_LOWER, AudioManager.FLAG_SHOW_UI);
                return "Volume ajustado.";
            }
            if (Intent.ACTION_PICK.equals(a.intent.getAction())) tela.startActivityForResult(a.intent, PEDIR_CONTATO);
            else tela.startActivity(a.intent);
            return "Abri para você.";
        } catch (android.content.ActivityNotFoundException e) {
            return "Não achei no celular um app que faça isso.";
        } catch (CameraAccessException | RuntimeException e) {
            return "O Android não deixou fazer isso agora.";
        }
    }

    /**
     * O progresso dos estudos mora no Chrome. A Universidade abre dentro do QUANTUM numa aba do próprio Chrome (Custom Tab), que
     * usa esse mesmo armazenamento. Uma janela do app (WebView) teria outro e começaria do zero.
     */
    String estudar() {
        Intent i = new Intent(Intent.ACTION_VIEW, Uri.parse(UNIVERSIDADE)).addCategory(Intent.CATEGORY_BROWSABLE);
        PackageManager pm = tela.getPackageManager();
        String app = null;
        boolean chrome = false;
        for (ResolveInfo r : pm.queryIntentActivities(i, PackageManager.MATCH_ALL)) {
            String pacote = r.activityInfo.packageName;
            if (pacote.startsWith("org.chromium.webapk.")) app = pacote;
            else if (pacote.equals(CHROME)) chrome = true;
        }
        // Instalado por outro navegador, o progresso está nele: continua abrindo pelo ícone antigo.
        if (app != null && !doChrome(pm, app)) {
            try {
                tela.startActivity(new Intent(i).setPackage(app).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));
                return "Abri a Universidade pelo app antigo. Não remova o ícone dele: seu progresso está no navegador que o instalou.";
            } catch (android.content.ActivityNotFoundException | SecurityException e) {
                // tenta o próximo
            }
        }
        if (chrome) {
            // Sem tarefa nova: fica dentro do QUANTUM, e "voltar" traz de volta à conversa.
            semBarra.abrir(new Intent(i).setPackage(CHROME)
                    .putExtra("android.support.customtabs.extra.TOOLBAR_COLOR", 0xFF1A2038)
                    .putExtra("android.support.customtabs.extra.TITLE_VISIBILITY", 1)
                    .putExtra("android.support.customtabs.extra.ENABLE_URLBAR_HIDING", true)
                    .putExtra("androidx.browser.customtabs.extra.SHARE_STATE", 2), UNIVERSIDADE_ABERTA, () -> abrirNoNavegador(i));
            return "Abrindo a Universidade.";
        }
        return abrirNoNavegador(i);
    }

    private String abrirNoNavegador(Intent i) {
        try {
            tela.startActivity(i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));
            return "Abri a Universidade no seu navegador. Se o progresso não aparecer, abra pelo ícone do App, onde você costuma estudar.";
        } catch (android.content.ActivityNotFoundException | SecurityException e) {
            return "Não achei um navegador para abrir a Universidade.";
        }
    }

    /** Sem a informação de quem instalou, vale o Chrome. */
    private static boolean doChrome(PackageManager pm, String app) {
        String dono = dono(pm, app);
        return dono == null || dono.equals(CHROME);
    }

    /** O app instalado por um navegador diz qual foi. */
    private static String dono(PackageManager pm, String app) {
        try {
            Bundle m = pm.getApplicationInfo(app, PackageManager.GET_META_DATA).metaData;
            return m == null ? null : m.getString("org.chromium.webapk.shell_apk.runtimeHost");
        } catch (PackageManager.NameNotFoundException e) {
            return null;
        }
    }

    /** O ícone antigo da Universidade, só se com certeza foi o Chrome que o instalou: aí o progresso não está nele. */
    String iconeAntigo() {
        PackageManager pm = tela.getPackageManager();
        for (ResolveInfo r : pm.queryIntentActivities(new Intent(Intent.ACTION_VIEW, Uri.parse(UNIVERSIDADE)).addCategory(Intent.CATEGORY_BROWSABLE), PackageManager.MATCH_ALL)) {
            String pacote = r.activityInfo.packageName;
            if (pacote.startsWith("org.chromium.webapk.") && CHROME.equals(dono(pm, pacote))) return pacote;
        }
        return null;
    }

    private String lanterna(boolean ligar) throws CameraAccessException {
        CameraManager m = (CameraManager) tela.getSystemService(Context.CAMERA_SERVICE);
        for (String id : m.getCameraIdList()) {
            if (Boolean.TRUE.equals(m.getCameraCharacteristics(id).get(CameraCharacteristics.FLASH_INFO_AVAILABLE))) {
                m.setTorchMode(id, ligar);
                lanternaLigada = ligar;
                return ligar ? "Lanterna ligada." : "Lanterna desligada.";
            }
        }
        return "Este aparelho não tem lanterna.";
    }

    static String duracao(int s) {
        StringBuilder t = new StringBuilder();
        if (s >= 3600) t.append(s / 3600).append(" h ");
        if (s % 3600 >= 60) t.append(s % 3600 / 60).append(" min ");
        if (s % 60 > 0) t.append(s % 60).append(" s");
        return t.toString().trim();
    }
}
