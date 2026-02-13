from collections import defaultdict
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Any


@dataclass
class ResultadoTransacao:
    atualizado: bool
    motivo: str


class RepositorioFirestoreMemoria:
    def __init__(self) -> None:
        self._dados: dict[str, dict[str, Any]] = defaultdict(dict)

    @contextmanager
    def transacao(self):
        yield self

    def obter_documento(self, colecao: str, doc_id: str) -> dict[str, Any] | None:
        return self._dados[colecao].get(doc_id)

    def salvar_documento(self, colecao: str, doc_id: str, dados: dict[str, Any]) -> None:
        self._dados[colecao][doc_id] = dados

    def processar_acao_idempotente(
        self,
        user_id: int,
        action_id: str,
        operacao: callable,
    ) -> ResultadoTransacao:
        chave_evento = f"{user_id}:{action_id}"
        if chave_evento in self._dados["usuarios_eventos"]:
            return ResultadoTransacao(atualizado=False, motivo="action_id já processado")
        operacao()
        self._dados["usuarios_eventos"][chave_evento] = {"status": "processado"}
        return ResultadoTransacao(atualizado=True, motivo="ok")

    def atualizar_com_versao(
        self,
        colecao: str,
        doc_id: str,
        versao_esperada: int,
        novos_dados: dict[str, Any],
    ) -> ResultadoTransacao:
        atual = self.obter_documento(colecao, doc_id)
        if atual is None:
            return ResultadoTransacao(False, "documento ausente")
        if atual.get("state_version") != versao_esperada:
            return ResultadoTransacao(False, "conflito de concorrência")
        novos_dados["state_version"] = versao_esperada + 1
        self.salvar_documento(colecao, doc_id, novos_dados)
        return ResultadoTransacao(True, "ok")
