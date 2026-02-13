import time
from collections import defaultdict, deque


class MiddlewareRateLimit:
    def __init__(self, limite: int = 8, janela_segundos: int = 5) -> None:
        self.limite = limite
        self.janela_segundos = janela_segundos
        self._historico = defaultdict(deque)

    def permitir(self, user_id: int, tipo_acao: str) -> bool:
        chave = f"{user_id}:{tipo_acao}"
        agora = time.time()
        fila = self._historico[chave]
        while fila and (agora - fila[0]) > self.janela_segundos:
            fila.popleft()
        if len(fila) >= self.limite:
            return False
        fila.append(agora)
        return True
