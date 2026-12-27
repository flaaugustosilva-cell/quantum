"""Envio do App ao público (27/12/2026): as travas do script não podem sumir. O ensaio completo é manual."""

import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "ferramentas" / "publicar-app.sh"


class TestPublicarApp(unittest.TestCase):
    def setUp(self):
        self.texto = SCRIPT.read_text(encoding="utf-8")
        self.comandos = [l.strip() for l in self.texto.splitlines() if l.strip() and not l.strip().startswith("#")]

    def _posicao(self, trecho):
        self.assertIn(trecho, self.texto)
        return self.texto.index(trecho)

    def test_so_um_envio_e_nunca_na_main(self):
        envios = [l for l in self.comandos if "git push" in l]
        self.assertEqual(envios, ['git push -q origin "HEAD:refs/heads/$ramo"'])
        self.assertIn('ramo="publicar/', self.texto)
        self.assertEqual(self.texto.count(" push "), 1)
        self.assertNotIn("config user", self.texto)
        self.assertNotIn("gh ", self.texto)

    def test_conferencias_vem_antes_do_envio(self):
        envio = self._posicao("git push -q")
        for trava in ("set -euo pipefail", "verificar_vazamento.py", "&& npm test) || parar",
                      "git diff --cached --quiet HEAD -- android || parar", 'git rev-parse origin/main)" ] || parar',
                      'conferir "$TMP/site"', '[ -z "$solto" ] || parar', '[ "$aceitar" = "$commit" ] || parar',
                      'diff -r "$TMP/novo" "$TMP/enviado" || parar', '"$arvore" ] || parar',
                      "export GIT_AUTHOR_NAME=Claude GIT_AUTHOR_EMAIL=noreply@anthropic.com",
                      "export GIT_COMMITTER_NAME=Claude GIT_COMMITTER_EMAIL=noreply@anthropic.com", 'if [ "$acao" = preparar ]'):
            self.assertLess(self._posicao(trava), envio, trava)

    def test_instalador_do_android_fica_de_fora_da_troca(self):
        self.assertIn("! -name .git ! -name android -exec rm -rf", self.texto)

    def test_registrar_so_importa_quando_publico_e_quantum_sao_iguais(self):
        trava = self._posicao('diff -r "$TMP/novo" "$TMP/site" >/dev/null || parar')
        self.assertLess(trava, self._posicao("importar "))

    def test_enviar_exige_testes(self):
        self.assertIn('enviar) [ "$testes" = sim ] || parar', self.texto)


if __name__ == "__main__":
    unittest.main()
