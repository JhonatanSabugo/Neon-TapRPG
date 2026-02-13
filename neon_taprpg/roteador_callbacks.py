from dataclasses import dataclass


@dataclass(frozen=True)
class CallbackInterpretado:
    versao: str
    contexto: str
    acao: str
    parametros: list[str]


def interpretar_callback(callback_data: str) -> CallbackInterpretado:
    partes = callback_data.split("|")
    if len(partes) < 3:
        raise ValueError("callback_data inválido")
    versao, contexto, acao, *parametros = partes
    if versao != "v1":
        raise ValueError("Versão de callback não suportada")
    return CallbackInterpretado(versao=versao, contexto=contexto, acao=acao, parametros=parametros)


def validar_contexto_callback(callback: CallbackInterpretado, contexto_servidor: str) -> bool:
    return callback.contexto == contexto_servidor
