from neon_taprpg.infra.repositorio_firestore import RepositorioFirestoreMemoria
from neon_taprpg.middlewares.idempotencia import MiddlewareIdempotencia
from neon_taprpg.middlewares.rate_limit import MiddlewareRateLimit
from neon_taprpg.migracoes_salvamento import migrar_salvamento
from neon_taprpg.modelos import EstadoBatalha
from neon_taprpg.roteador_callbacks import interpretar_callback
from neon_taprpg.roteador_comandos import interpretar_comando, mapear_equivalencia_botao
from neon_taprpg.servicos.servico_combate import ServicoCombate


def test_parser_comando_e_equivalencia():
    comando = interpretar_comando("/acao atacar")
    assert comando.comando == "acao"
    assert mapear_equivalencia_botao(comando) == "v1|BATALHA|ACAO|ATACAR"


def test_parser_callback():
    callback = interpretar_callback("v1|BATALHA|ACAO|HABILIDADE|net_estouro")
    assert callback.contexto == "BATALHA"
    assert callback.parametros[-1] == "net_estouro"


def test_combate_basico():
    servico = ServicoCombate()
    estado = EstadoBatalha("b1", turno=1, vida_heroi=40, vida_monstro=10)
    resultado = servico.aplicar_acao(estado, "atacar")
    assert resultado.batalha_finalizada is True
    assert resultado.vencedor == "heroi"


def test_idempotencia():
    repositorio = RepositorioFirestoreMemoria()
    middleware = MiddlewareIdempotencia(repositorio)
    contador = {"valor": 0}

    def operacao():
        contador["valor"] += 1

    primeiro = middleware.executar(1, "acao-1", operacao)
    segundo = middleware.executar(1, "acao-1", operacao)
    assert primeiro.atualizado is True
    assert segundo.atualizado is False
    assert contador["valor"] == 1


def test_rate_limit_e_migracao_salvamento():
    limitador = MiddlewareRateLimit(limite=2, janela_segundos=10)
    assert limitador.permitir(10, "callback") is True
    assert limitador.permitir(10, "callback") is True
    assert limitador.permitir(10, "callback") is False

    doc = {"save_schema_version": 1}
    migrado = migrar_salvamento(doc)
    assert migrado["save_schema_version"] == 3
    assert migrado["inventario"]["kit_cura_basico"] == 2
