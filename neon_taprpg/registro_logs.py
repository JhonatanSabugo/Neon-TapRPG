import json
import logging
import time
from typing import Any


class FormatadorJson(logging.Formatter):
    def format(self, registro: logging.LogRecord) -> str:
        estrutura = {
            "nivel": registro.levelname,
            "mensagem": registro.getMessage(),
            "tempo": int(time.time() * 1000),
        }
        extras = {
            chave: valor
            for chave, valor in registro.__dict__.items()
            if chave in {"trace_id", "user_id", "action_id", "estado_atual", "resultado", "tempo_ms"}
        }
        estrutura.update(extras)
        return json.dumps(estrutura, ensure_ascii=False)


def criar_logger(nome: str = "neon_taprpg") -> logging.Logger:
    logger = logging.getLogger(nome)
    if logger.handlers:
        return logger
    logger.setLevel(logging.INFO)
    manipulador = logging.StreamHandler()
    manipulador.setFormatter(FormatadorJson())
    logger.addHandler(manipulador)
    return logger


def logar_evento(logger: logging.Logger, mensagem: str, **campos: Any) -> None:
    logger.info(mensagem, extra=campos)
