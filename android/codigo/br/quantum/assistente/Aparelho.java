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

    private final Activity tela;

    Aparelho(Activity tela) { this.tela = tela; }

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
            case FALTA:
                return p.texto;
            default:
                return "Eu entendo pedidos como:\n"
                        + "• estudar\n• abrir WhatsApp\n• alarme às 7h30\n• timer de 10 minutos\n• ligar a lanterna\n• aumentar o volume\n"
                        + "• ligar para 190\n• mandar mensagem dizendo já chego\n• rota para a rodoviária\n• pesquisar previsão do tempo\n"
                        + "• agendar dentista amanhã às 15h\n• ver as notificações, resumir as notificações\n• abrir a notificação do WhatsApp, limpar as notificações\n• responder a Ana no WhatsApp dizendo chego em 10 minutos\n• me lembre de tomar o remédio às 15h, ver os lembretes\n• como está meu dia?, o que tenho hoje?, agenda de amanhã\n• guarde que meu sapato é 42, o que você sabe sobre mim, esqueça o sapato\n• bateria, que horas são, espaço livre\n\n"
                        + "Qualquer outra frase vira uma pergunta para a IA. Antes de agir, eu mostro o que vou fazer e espero seu toque. Na conversa por voz (botão Falar), só as perguntas vão direto.";
        }
    }

    /** Monta a ação sem executar nada. Devolve null se não achou o app pedido. */
    Acao preparar(Pedido p) {
        switch (p.tipo) {
            case ABRIR_APP: {
                PackageManager pm = tela.getPackageManager();
                List<ResolveInfo> apps = pm.queryIntentActivities(new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER), 0);
                List<String> nomes = new ArrayList<>();
                for (ResolveInfo r : apps) nomes.add(r.loadLabel(pm).toString());
                int i = Interprete.melhorApp(p.texto, nomes);
                if (i < 0) return null;
                ResolveInfo r = apps.get(i);
                return new Acao("Abrir o app " + nomes.get(i) + "\n(" + r.activityInfo.packageName + ")", new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER)
                        .setComponent(new ComponentName(r.activityInfo.packageName, r.activityInfo.name)).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));
            }
            case ESTUDAR:
                return new Acao("Abrir a Universidade, com o progresso que já está neste celular.", null);
            case AJUSTES:
                if (p.texto.equals("internet")) return new Acao("Abrir o painel de internet", new Intent(Settings.Panel.ACTION_INTERNET_CONNECTIVITY));
                if (p.texto.equals("bluetooth")) return new Acao("Abrir os ajustes de Bluetooth", new Intent(Settings.ACTION_BLUETOOTH_SETTINGS));
                return new Acao("Abrir as configurações do celular", new Intent(Settings.ACTION_SETTINGS));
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

    /** Executa depois do toque em "Fazer". Devolve o texto do resultado. */
    String executar(Pedido p, Acao a) {
        try {
            if (p.tipo == Pedido.Tipo.ESTUDAR) return estudar();
            if (p.tipo == Pedido.Tipo.LANTERNA) return lanterna(p.a == 1);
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
     * O progresso dos estudos mora no Chrome, onde o App foi instalado. Por isso a Universidade abre pelo App instalado ou pelo
     * Chrome, e nunca dentro de uma janela própria, que começaria do zero.
     */
    String estudar() {
        Intent i = new Intent(Intent.ACTION_VIEW, Uri.parse(UNIVERSIDADE)).addCategory(Intent.CATEGORY_BROWSABLE).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
        String app = null;
        String chrome = null;
        for (ResolveInfo r : tela.getPackageManager().queryIntentActivities(i, PackageManager.MATCH_ALL)) {
            String pacote = r.activityInfo.packageName;
            if (pacote.startsWith("org.chromium.webapk.")) app = pacote;
            else if (pacote.equals("com.android.chrome")) chrome = pacote;
        }
        for (String pacote : new String[] {app, chrome}) {
            if (pacote == null) continue;
            try {
                tela.startActivity(new Intent(i).setPackage(pacote));
                return "Abri a Universidade.";
            } catch (android.content.ActivityNotFoundException | SecurityException e) {
                // tenta o próximo
            }
        }
        try {
            tela.startActivity(i);
            return "Abri a Universidade no seu navegador. Se o progresso não aparecer, abra pelo ícone do App, onde você costuma estudar.";
        } catch (android.content.ActivityNotFoundException | SecurityException e) {
            return "Não achei um navegador para abrir a Universidade.";
        }
    }

    private String lanterna(boolean ligar) throws CameraAccessException {
        CameraManager m = (CameraManager) tela.getSystemService(Context.CAMERA_SERVICE);
        for (String id : m.getCameraIdList()) {
            if (Boolean.TRUE.equals(m.getCameraCharacteristics(id).get(CameraCharacteristics.FLASH_INFO_AVAILABLE))) {
                m.setTorchMode(id, ligar);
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
