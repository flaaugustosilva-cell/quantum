package br.quantum.assistente;

import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.content.ServiceConnection;
import android.os.Binder;
import android.os.Bundle;
import android.os.Handler;
import android.os.IBinder;
import android.os.Looper;
import android.os.Parcel;
import android.os.RemoteException;

/**
 * Abre a Universidade no Chrome em tela cheia (Trusted Web Activity). O Chrome só tira a barra se o site declarar, em
 * /.well-known/assetlinks.json, que confia na assinatura deste app. Sem isso, ou sem resposta do Chrome, abre com a barra.
 * Fala direto o protocolo público das Custom Tabs, para não trazer uma biblioteca só por isto.
 */
final class SemBarra {
    static final String SESSAO = "android.support.customtabs.extra.SESSION";
    static final String TELA_CHEIA = "android.support.customtabs.extra.LAUNCH_AS_TRUSTED_WEB_ACTIVITY";
    static final String SERVICO = "android.support.customtabs.action.CustomTabsService";
    static final String PROTOCOLO = "android.support.customtabs.ICustomTabsService";
    static final int NOVA_SESSAO = 3;
    static final long ESPERA_MS = 2_000;
    private static final int ULTIMO_AVISO = 12;

    private final Activity tela;
    private final Handler principal = new Handler(Looper.getMainLooper());
    private ServiceConnection ligacao;
    private Intent pendente;
    private int codigo;
    private Runnable naoAbriu;

    SemBarra(Activity tela) { this.tela = tela; }

    /** Abre uma vez só: quando o Chrome responde ou quando a espera acaba. */
    void abrir(Intent i, int pedido, Runnable seNaoAbrir) {
        if (pendente != null) return;
        soltar();
        pendente = i;
        codigo = pedido;
        naoAbriu = seNaoAbrir;
        ServiceConnection nova = new ServiceConnection() {
            @Override public void onServiceConnected(ComponentName n, IBinder chrome) { if (ligacao == this) lancar(sessao(chrome)); }
            @Override public void onServiceDisconnected(ComponentName n) { }
            @Override public void onNullBinding(ComponentName n) { if (ligacao == this) lancar(null); }
        };
        ligacao = nova;
        boolean ligou;
        try {
            ligou = tela.bindService(new Intent(SERVICO).setPackage(i.getPackage()), nova, Context.BIND_AUTO_CREATE | Context.BIND_WAIVE_PRIORITY);
        } catch (SecurityException e) {
            ligou = false;
        }
        if (ligou) principal.postDelayed(() -> { if (ligacao == nova) lancar(null); }, ESPERA_MS);
        else lancar(null);
    }

    private void lancar(IBinder sessao) {
        Intent i = pendente;
        if (i == null) return;
        pendente = null;
        if (tela.isFinishing() || tela.isDestroyed()) return;
        Bundle b = new Bundle();
        b.putBinder(SESSAO, sessao);
        i.putExtras(b);
        if (sessao != null) i.putExtra(TELA_CHEIA, true);
        try {
            tela.startActivityForResult(i, codigo);
        } catch (ActivityNotFoundException | SecurityException e) {
            naoAbriu.run();
        }
    }

    /** Desiste do que ainda não abriu e solta o Chrome. */
    void soltar() {
        pendente = null;
        ServiceConnection l = ligacao;
        ligacao = null;
        if (l == null) return;
        try {
            tela.unbindService(l);
        } catch (IllegalArgumentException e) {
            // já estava solta
        }
    }

    /** Pede uma sessão ao Chrome: é por ela que ele sabe qual app está abrindo a página. Devolve null se ele recusar. */
    static IBinder sessao(IBinder chrome) {
        if (chrome == null) return null;
        IBinder minha = new Avisos();
        Parcel vai = Parcel.obtain();
        Parcel volta = Parcel.obtain();
        try {
            vai.writeInterfaceToken(PROTOCOLO);
            vai.writeStrongBinder(minha);
            if (!chrome.transact(NOVA_SESSAO, vai, volta, 0)) return null;
            volta.readException();
            return volta.readInt() != 0 ? minha : null;
        } catch (RemoteException | RuntimeException e) {
            return null;
        } finally {
            vai.recycle();
            volta.recycle();
        }
    }

    /** O Chrome avisa por aqui o que acontece na página. O QUANTUM não lê nem guarda nada disso. */
    private static final class Avisos extends Binder {
        @Override
        protected boolean onTransact(int qual, Parcel dados, Parcel resposta, int modo) throws RemoteException {
            if (qual < FIRST_CALL_TRANSACTION || qual > ULTIMO_AVISO) return super.onTransact(qual, dados, resposta, modo);
            if (resposta != null) {
                resposta.writeNoException();
                resposta.writeInt(0);
            }
            return true;
        }
    }
}
