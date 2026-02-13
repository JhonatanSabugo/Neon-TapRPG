from neon_taprpg.infra.repositorio_firestore import RepositorioFirestoreMemoria


class MiddlewareIdempotencia:
    def __init__(self, repositorio: RepositorioFirestoreMemoria) -> None:
        self.repositorio = repositorio

    def executar(self, user_id: int, action_id: str, funcao):
        return self.repositorio.processar_acao_idempotente(user_id, action_id, funcao)
