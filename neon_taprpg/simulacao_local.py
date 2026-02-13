"""Modo de simulação sem Telegram para validar combate em CLI."""

from neon_taprpg.modelos import EstadoBatalha
from neon_taprpg.servicos.servico_combate import ServicoCombate


def executar_simulacao() -> None:
    servico = ServicoCombate()
    estado = EstadoBatalha(batalha_id="sim-1", turno=1, vida_heroi=80, vida_monstro=45)
    print("Simulação Neon TapRPG iniciada. Comandos: atacar, defender, fugir")
    while True:
        acao = input("ação> ").strip().lower()
        resultado = servico.aplicar_acao(estado, acao)
        print(resultado.descricao)
        print(f"Vida herói={estado.vida_heroi} | Vida monstro={estado.vida_monstro}")
        if resultado.batalha_finalizada:
            print(f"Batalha encerrada. Vencedor: {resultado.vencedor}")
            break


if __name__ == "__main__":
    executar_simulacao()
