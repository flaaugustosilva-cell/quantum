package br.quantum.assistente;

import android.content.Intent;
import android.os.RemoteException;
import android.speech.RecognitionService;
import android.speech.SpeechRecognizer;

/** O Android obriga o assistente a declarar um serviço de voz. Este sempre recusa: nenhum outro app ouve por aqui. */
public final class SemReconhecimento extends RecognitionService {
    @Override
    protected void onStartListening(Intent pedido, Callback retorno) {
        try {
            retorno.error(SpeechRecognizer.ERROR_CLIENT);
        } catch (RemoteException e) {
            // quem pediu já saiu
        }
    }

    @Override
    protected void onCancel(Callback retorno) {}

    @Override
    protected void onStopListening(Callback retorno) {}
}
