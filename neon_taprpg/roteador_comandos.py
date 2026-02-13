from dataclasses import dataclass


@dataclass(frozen=True)
class ComandoInterpretado:
    comando: str
    argumentos: list[str]


def interpretar_comando(texto: str) -> ComandoInterpretado:
    partes = texto.strip().split()
    if not partes:
        raise ValueError("Comando vazio")
    comando = partes[0].lstrip("/").lower()
    argumentos = partes[1:]
    return ComandoInterpretado(comando=comando, argumentos=argumentos)


def mapear_equivalencia_botao(comando: ComandoInterpretado) -> str:
    mapa = {
        "menu": "v1|MENU|ABRIR",
        "arena": "v1|MENU|ARENA",
        "missoes": "v1|MENU|MISSOES",
        "dungeons": "v1|MENU|DUNGEONS",
        "inventario": "v1|MENU|INVENTARIO",
        "loja": "v1|MENU|LOJA",
        "voltar": "v1|NAV|VOLTAR|MENU",
    }
    if comando.comando == "acao" and comando.argumentos:
        return f"v1|BATALHA|ACAO|{comando.argumentos[0].upper()}"
    if comando.comando == "habilidade" and comando.argumentos:
        return f"v1|BATALHA|ACAO|HABILIDADE|{comando.argumentos[0]}"
    if comando.comando == "usar_item" and comando.argumentos:
        return f"v1|INV|USAR|{comando.argumentos[0]}"
    return mapa.get(comando.comando, "v1|MENU|ABRIR")
