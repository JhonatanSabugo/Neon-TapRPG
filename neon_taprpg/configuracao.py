from dataclasses import dataclass
import os


@dataclass(frozen=True)
class ConfiguracaoAmbiente:
    nome_ambiente: str
    token_bot: str
    usar_polling: bool
    projeto_firebase: str
    usar_emulador_firebase: bool


def carregar_configuracao() -> ConfiguracaoAmbiente:
    nome_ambiente = os.getenv("AMBIENTE", "local")
    return ConfiguracaoAmbiente(
        nome_ambiente=nome_ambiente,
        token_bot=os.getenv("TOKEN_BOT", "token_local"),
        usar_polling=os.getenv("USAR_POLLING", "1") == "1",
        projeto_firebase=os.getenv("PROJETO_FIREBASE", "neon-taprpg-local"),
        usar_emulador_firebase=os.getenv("USAR_EMULADOR_FIREBASE", "1") == "1",
    )
