Plano do MVP:

## Perguntas objetivas (antes de começar)
1. O bot ficará em grupos/supergrupos ou somente em chat privado no MVP?
2. Quer suporte à classe **Medtech** já no MVP ou só no pós-MVP?
3. O PvP assíncrono deve permitir desafiar qualquer jogador ou apenas lista sugerida por ranking?
4. Deseja reset diário de loja em horário fixo (BRT) ou rotação por janela de horas corridas?
5. O admin será por whitelist de `user_id` apenas, ou whitelist + token secreto por comando?
6. Quer imagem por classe e por monstro já no capítulo 1 (URLs fixas), ou placeholders?
7. Qual teto de stamina inicial preferido: 100, 120 ou 150?
8. O ranking da Arena no MVP deve ser semanal com reset, ou acumulado contínuo?

> Se não houver resposta, defaults adotados: chat privado, 3 classes (Netrunner/Solo/Techie), PvP por ranking sugerido, rotação de loja diária em BRT, admin por whitelist+token, imagens por URL placeholder, stamina 120, ranking contínuo.

## 1) Plano do MVP
- **Biblioteca Telegram escolhida:** `python-telegram-bot v20+` em modo assíncrono ponta-a-ponta.
- **Banco:** Firestore com coleção de conteúdo separada de coleção de usuário.
- **Identidade:** `telegram_user_id` como chave primária.
- **Imagens MVP:** catálogo de URLs estáticas (Opção A), simplifica cache/CDN e evita custo inicial de Storage.
- **Execução local:** polling; produção futura: webhook.
- **Conteúdo base por seed:** classes, habilidades, itens, monstros, capítulo, loja rotativa.
- **Objetivo jogável:** tutorial + capítulo 1 (3 encontros, 1 boss), dungeon repetível, arena assíncrona determinística.

## 2) Arquitetura
- Camadas:
  - `apresentacao_telegram`: handlers de comandos e callbacks.
  - `aplicacao`: casos de uso (`iniciar_perfil`, `executar_acao_batalha`, `comprar_item`).
  - `dominio`: combate, economia, progressão, arena, antifraude.
  - `infra`: Firestore, logging, config, adaptadores polling/webhook.
- Adaptadores de ambiente:
  - `AdaptadorAtualizacoesPolling` (local)
  - `AdaptadorAtualizacoesWebhook` (produção)
- Regra: lógica de jogo não conhece Telegram nem ambiente.

## 3) Modelo de Dados (Firestore)
### Coleções de conteúdo (somente leitura do bot)
- `conteudo_classes`, `conteudo_habilidades`, `conteudo_itens`, `conteudo_monstros`, `conteudo_capitulos`, `conteudo_loja_rotacao`, `conteudo_balanceamento`.

### Coleções de usuário
- `usuarios/{user_id}`: perfil, economia, stamina, `save_schema_version`, `conteudo_versao`.
- `usuarios_inventario/{user_id}`: itens + equipamentos.
- `usuarios_progresso/{user_id}`: capítulo/etapas concluídas.
- `usuarios_sessoes/{user_id}`: tela atual e pilha de navegação.
- `usuarios_batalhas/{batalha_id}`: estado da batalha PvE com snapshot.
- `usuarios_duelos/{duelo_id}`: arena assíncrona com seed RNG + replay.
- `usuarios_eventos/{user_id:action_id}`: ledger idempotente.
- `transacoes_moeda/{transacao_id}`: trilha contábil.
- `audit_violacoes/{trace_id}`: antifraude e auditoria.
- `ranking_arena/{user_id}`: pontos e histórico resumido.

### Transações + idempotência + concorrência
- Toda ação crítica cria `action_id` UUID.
- Fluxo em transação:
  1. Verifica `usuarios_eventos/{user_id:action_id}`.
  2. Se existir: aborta (idempotência).
  3. Valida saldo/stamina/estado.
  4. Aplica mutações e incrementa `state_version`.
  5. Grava ledger e `usuarios_eventos`.

### Índices
- Duelo por defensor/status/data.
- Eventos por `user_id/action_id`.
- Ranking por pontos.
(arquivo `firestore.indexes.json`)

### Rules mínimas (MVP backend only)
- Negar toda leitura/escrita cliente (`allow false`) para evitar tampering.
- Apenas bot servidor usa SDK Admin e credencial segura.
(arquivo `firestore.rules`)

### Snapshots
- Em batalha/duelo: snapshot de atributos, equipamentos, buffs e seed RNG.
- Garantia de reprodutibilidade e auditoria de replay textual.

### Migrações
- Campo `save_schema_version` em `usuarios`.
- Função `migrar_salvamento` com exemplos:
  - v1→v2: adiciona `stamina_maxima/stamina_atual`.
  - v2→v3: injeta `kit_cura_basico` e `conteudo_versao`.

## 4) Fluxos do Bot (botões + comandos)
Comandos mínimos (equivalência integral):
- `/start`, `/menu`, `/ajuda`, `/personagem`, `/missoes`, `/dungeons`, `/arena`, `/inventario`, `/loja`, `/voltar`, `/batalha`, `/acao atacar|defender|fugir`, `/habilidade <id>`, `/usar_item <id>`, `/admin`.

Padrão callback versionado:
- `v1|MENU|ARENA`
- `v1|BATALHA|ACAO|ATACAR`
- `v1|BATALHA|ACAO|HABILIDADE|net_estouro`
- `v1|LOJA|COMPRAR|kit_cura_basico`
- `v1|INV|USAR|kit_cura_basico`
- `v1|NAV|VOLTAR|MENU`

Spoofing/tampering:
- Callback validado com contexto servidor (`usuarios_sessoes`), `state_version`, ownership da batalha/duelo e assinatura de ação no backend.

UX de edição de mensagem:
- Telas: `editMessageText`/`editMessageMedia`.
- Mensagens novas: vitória/derrota/loot/notificação de stamina/resultado arena.

## 5) Combate por Turnos (state machine)
Estados:
- `AGUARDANDO_ACAO` → `PROCESSANDO_TURNO` → `VERIFICANDO_FIM` → (`VITORIA`|`DERROTA`|`FUGA`) ou volta para `AGUARDANDO_ACAO`.

Ações:
- Atacar, Defender, Habilidade (cooldown), Item, Fugir.

Regras:
- Server-side only.
- Cooldowns decrementam por turno.
- `state_version` incrementa por atualização válida.
- Finalização gera `action_id` de recompensa para evitar duplicidade.

## 6) PvP Arena (determinístico)
- Assíncrono por simulação, sem batalha simultânea em tempo real.
- Snapshot atacante/defensor no desafio.
- RNG determinístico com `seed` salva no duelo.
- Replay textual resumido no documento do duelo.
- Ranking por pontos (base ELO simplificado).
- Antifraude: custo de stamina, limite por janela, rate-limit por ação, debounce de clique.

## 7) Progressão e Balanceamento
### XP (nível 1–10)
| Nível | XP acumulada |
|---|---:|
|1|0|
|2|100|
|3|240|
|4|420|
|5|650|
|6|940|
|7|1300|
|8|1740|
|9|2270|
|10|2900|

### Stamina
- Máxima: **120**
- Custos: missão capítulo 6, dungeon 10, arena 12
- Regeneração: +1 a cada 5 min (12/hora)

### Recompensas
- Missão capítulo: 70–120 XP + 40–80 moeda
- Dungeon: 55 XP + 35 moeda + chance de loot
- Arena vitória: 90 XP + 60 moeda + pontos ranking
- Arena derrota: 30 XP + 20 moeda

### Loja / economia inicial
- `kit_cura_basico`: 35 moeda
- Equipamento comum rotativo: 120 moeda

### Loot por raridade
- Comum 70%
- Raro 24%
- Épico 5%
- Lendário 1%

### Meta de sessão (10 minutos)
- 1 encontro de campanha + 1 dungeon **ou** 1 arena + gestão de inventário.
- Progresso médio esperado: 120–180 XP e 70–130 moeda.

## 8) Checklist de Implementação
1. Estrutura de projeto e config por ambiente.
2. Handlers de comandos + callbacks com equivalência completa.
3. Serviço de combate e máquina de estados.
4. Repositório Firestore com transações/idempotência.
5. Arena determinística com seed/replay/ranking.
6. Antifraude (rate-limit, debounce, penalidade gradual).
7. Seeds versionadas e rotação de loja.
8. Admin MVP (ban/unban/grant/reset/logs/destravar).
9. Testes unitários mínimos.
10. Simulação local sem Telegram.

## 9) Código mínimo necessário em Python
- Esqueleto do projeto em `neon_taprpg/`.
- Parser/roteador de comandos e callbacks.
- Repositório com transação/idempotência/optimistic lock em memória (exemplo testável).
- Middleware rate-limit e idempotência.
- Seed script `scripts/semear_conteudo.py`.
- Simulação local CLI `neon_taprpg/simulacao_local.py`.
- Logs estruturados JSON.
- 5 testes mínimos em `tests/test_mvp.py`.

## 10) Plano de Migração para Produção (passo a passo)
1. **Config por ambiente**
   - Consolidar `.env.local`, `.env.staging`, `.env.prod`.
   - Segredos no gerenciador (ex.: Secret Manager).
2. **Polling → Webhook**
   - Substituir adaptador de atualizações.
   - Expor endpoint HTTPS e validar assinatura/origem.
3. **Emulator → Firebase real**
   - Reutilizar mesmas coleções, índices e rules.
   - Rodar script de verificação de contrato antes do cutover.
4. **Deploy**
   - Opções: Cloud Run (recomendado), Fly.io ou Render.
   - CI: lint + testes + deploy automatizado + smoke test `/start`.
5. **Segurança**
   - Rotação de chave de serviço.
   - TLS obrigatório.
   - Hardening de rate-limit e blacklist.
6. **Dados/migração**
   - Export inicial do emulator para fixture.
   - Migração controlada por `save_schema_version` e `conteudo_versao`.
   - Rollback via backup e toggles de feature.

## 11) Próximos Passos pós-MVP
- Pagamentos (Telegram Payments/Stripe): moeda premium, passe de temporada, bundles.
- Eventos sazonais com tabelas de loot temporárias.
- Guildas e raids cooperativas.
- Crafting e economia avançada.
- Escalabilidade: filas assíncronas, cache, particionamento de leaderboard.
