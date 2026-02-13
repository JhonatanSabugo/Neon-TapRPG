def migrar_salvamento(documento_usuario: dict) -> dict:
    versao_atual = documento_usuario.get("save_schema_version", 1)

    if versao_atual < 2:
        documento_usuario.setdefault("stamina_maxima", 120)
        documento_usuario.setdefault("stamina_atual", 120)
        versao_atual = 2

    if versao_atual < 3:
        inventario = documento_usuario.setdefault("inventario", {})
        inventario.setdefault("kit_cura_basico", 2)
        documento_usuario.setdefault("conteudo_versao", "v1")
        versao_atual = 3

    documento_usuario["save_schema_version"] = versao_atual
    return documento_usuario
