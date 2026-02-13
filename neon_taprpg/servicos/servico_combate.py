from neon_taprpg.modelos import EstadoBatalha, ResultadoAcao


class ServicoCombate:
    def aplicar_acao(self, estado: EstadoBatalha, acao: str) -> ResultadoAcao:
        acao = acao.lower()
        if acao == "atacar":
            dano = 12
            estado.vida_monstro = max(0, estado.vida_monstro - dano)
            estado.historico.append(f"Herói atacou e causou {dano}.")
        elif acao == "defender":
            estado.defesa_ativa = True
            estado.historico.append("Herói assumiu postura defensiva.")
        elif acao == "fugir":
            estado.historico.append("Herói fugiu da batalha.")
            return ResultadoAcao("Fuga executada.", batalha_finalizada=True, vencedor="monstro")
        else:
            estado.historico.append(f"Ação desconhecida: {acao}")

        if estado.vida_monstro <= 0:
            return ResultadoAcao("Vitória do herói.", batalha_finalizada=True, vencedor="heroi")

        dano_monstro = 7 if not estado.defesa_ativa else 3
        estado.vida_heroi = max(0, estado.vida_heroi - dano_monstro)
        estado.defesa_ativa = False
        estado.turno += 1
        estado.state_version += 1
        estado.historico.append(f"Monstro causou {dano_monstro} de dano.")

        if estado.vida_heroi <= 0:
            return ResultadoAcao("Derrota do herói.", batalha_finalizada=True, vencedor="monstro")
        return ResultadoAcao("Turno processado.", batalha_finalizada=False)
