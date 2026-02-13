from dataclasses import dataclass, field
from typing import Dict, List


@dataclass
class EstadoBatalha:
    batalha_id: str
    turno: int
    vida_heroi: int
    vida_monstro: int
    defesa_ativa: bool = False
    cooldowns: Dict[str, int] = field(default_factory=dict)
    historico: List[str] = field(default_factory=list)
    state_version: int = 0


@dataclass
class ResultadoAcao:
    descricao: str
    batalha_finalizada: bool
    vencedor: str | None = None


@dataclass
class PerfilUsuario:
    user_id: int
    nome: str
    classe: str
    nivel: int
    xp: int
    moeda: int
    stamina_atual: int
    stamina_maxima: int
    save_schema_version: int
    conteudo_versao: str
