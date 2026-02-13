"""Seed de conteúdo base versionado para o MVP."""

import json
from pathlib import Path

CONTEUDO_BASE = {
    "conteudo_versao": "v1",
    "classes": [
        {"id": "netrunner", "nome": "Netrunner", "atributos": {"vida": 75, "ataque": 11}},
        {"id": "solo", "nome": "Solo", "atributos": {"vida": 95, "ataque": 10}},
        {"id": "techie", "nome": "Techie", "atributos": {"vida": 85, "ataque": 9}},
    ],
    "habilidades": [
        {"id": "net_estouro", "classe": "netrunner", "cooldown": 2},
        {"id": "net_pulso", "classe": "netrunner", "cooldown": 3},
        {"id": "solo_corte", "classe": "solo", "cooldown": 2},
        {"id": "solo_guarda", "classe": "solo", "cooldown": 3},
        {"id": "tec_drone", "classe": "techie", "cooldown": 2},
        {"id": "tec_emp", "classe": "techie", "cooldown": 4},
    ],
}


def gerar_seed(arquivo_saida: str = "docs/conteudo_seed_v1.json") -> None:
    caminho = Path(arquivo_saida)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(json.dumps(CONTEUDO_BASE, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Seed gerada em {caminho}")


if __name__ == "__main__":
    gerar_seed()
