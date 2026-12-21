"""Duas formas de guardar premissas com a mesma interface: lista simples e TEIA v100."""
import json
from pathlib import Path
import sys


class MemoriaLista:
    nome = "lista em JSON"

    def __init__(self, pasta):
        self._arquivo = Path(pasta) / "lista.json"
        self._itens = json.loads(self._arquivo.read_text("utf-8")) if self._arquivo.exists() else []

    def _salvar(self):
        self._arquivo.write_text(json.dumps(self._itens, ensure_ascii=False), "utf-8")

    def adicionar(self, evidencia):
        self._itens.append({"ativa": True, "dado": evidencia})
        self._salvar()

    def retirar(self, identificador, motivo):
        for item in self._itens:
            if item["dado"]["id"] == identificador:
                item.update(ativa=False, motivo=motivo)
        self._salvar()

    def ativas(self):
        return [i["dado"] for i in self._itens if i["ativa"]]

    def provar(self, evidencia):
        return {"id": evidencia["id"], "fonte": evidencia["fonte"]}

    def historico(self):
        return [{"id": i["dado"]["id"], "motivo": i["motivo"]} for i in self._itens if not i["ativa"]]

    def fechar(self):
        pass


class MemoriaTeia:
    """Adaptador da v100. A TEIA decide quais premissas seguem ativas e devolve a prova com a origem."""
    nome = "TEIA v100"
    CONTEXTO = "aula-ondas"

    def __init__(self, pasta):
        raiz = str(Path(__file__).resolve().parents[1] / "teia")
        if raiz not in sys.path:
            sys.path.insert(0, raiz)
        from teia1000 import RegraDeComposicao, Teia
        self._registro = Teia.abrir_registro_deliberativo(str(Path(pasta) / "teia.sqlite"))
        self._regra = RegraDeComposicao("usa", "vale", "apoiada_em")
        self._db = self._registro._db  # leitura das observações ativas; a v100 não oferece listagem pública

    @staticmethod
    def _rotulos(e):
        return e["grandeza"] + ":" + e.get("momento", "fator" if "fator" in e else "regra"), \
            json.dumps({k: v for k, v in e.items() if k not in ("id", "fonte")}, sort_keys=True)

    def adicionar(self, e):
        sujeito, valor = self._rotulos(e)
        c = self.CONTEXTO
        self._registro.observar_lote([
            ("uso:" + e["id"], (c, "resposta", "usa", sujeito), 1, "contrato v1"),
            (e["id"], (c, sujeito, "vale", valor), 1, e["fonte"]),
        ])

    def retirar(self, identificador, motivo):
        self._registro.revisar("retirada:" + identificador, identificador, ativa=False, autor="estudante", motivo=motivo)

    def ativas(self):
        linhas = self._db.execute(
            "SELECT id,b,fonte FROM observacao69 WHERE c=? AND r='vale' AND ativa=1 ORDER BY id", (self.CONTEXTO,))
        return [{"id": i, "fonte": f, **json.loads(b)} for i, b, f in linhas]

    def provar(self, e):
        _, valor = self._rotulos(e)
        d = self._registro.consultar_derivacao_indexada((self.CONTEXTO, "resposta", "apoiada_em", valor), [self._regra])
        if d.estado != "derivada":
            raise RuntimeError("Premissa sem prova ativa na TEIA: " + e["id"])
        premissa = d.prova.premissas[1]
        return {"id": premissa.identificador, "fonte": premissa.fonte, "prova": [p.identificador for p in d.prova.premissas]}

    def historico(self):
        return [{"id": a, "motivo": m, "autor": u} for a, m, u in
                self._db.execute("SELECT alvo,motivo,autor FROM revisao69 WHERE ativa=0")]

    def fechar(self):
        self._registro.close()
