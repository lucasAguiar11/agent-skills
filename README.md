# Skill Forge

Marketplace multi-plataforma para **Cursor**, **Claude Code**, **Codex**, **OpenCode** e **Hermes Agent** — skills reutilizaveis para entrega, planejamento, review e execucao em **qualquer projeto**.

Repo: [lucasAguiar11/agent-skills](https://github.com/lucasAguiar11/agent-skills)

- **Marketplace:** `skill-forge`
- **Plugins:** `workflow-kit`, `figma-to-code`, `service-blueprint`, `i-have-adhd`, `yolo`
- **Skill orquestradora:** `feature-delivery`

## Instalar

### Pi Agent

```bash
pi install git:github.com/lucasAguiar11/agent-skills
```

Reinicie o Pi (ou rode `/reload`) e use as skills normalmente. Para instalar só
neste projeto, execute o mesmo comando com `-l`.

### Cursor

Settings → Plugins → Add marketplace `lucasAguiar11/agent-skills` → Install **`workflow-kit`**

```text
/feature-delivery
```

### Claude Code

```text
/plugin marketplace add lucasAguiar11/agent-skills
/plugin install workflow-kit@skill-forge
/plugin install figma-to-code@skill-forge
/plugin install service-blueprint@skill-forge
/plugin install i-have-adhd@skill-forge
/plugin install yolo@skill-forge
/reload-plugins
```

```text
/workflow-kit:feature-delivery
/workflow-kit:review-plan
```

### Codex

```bash
codex plugin marketplace add lucasAguiar11/agent-skills
```

`/plugins` → **workflow-kit** → Install **workflow-kit**
`/plugins` → **service-blueprint** → Install **service-blueprint**
`/plugins` → **i-have-adhd** → Install **i-have-adhd**

```text
@workflow-kit
@feature-delivery
$i-have-adhd
```

### Hermes Agent

Cada plugin tem um `plugin.json` (Agent Plugins v1) na raiz. Instale pela subpasta:

```bash
hermes plugins install lucasAguiar11/agent-skills#plugins/workflow-kit --enable
hermes plugins install lucasAguiar11/agent-skills#plugins/figma-to-code --enable
hermes plugins install lucasAguiar11/agent-skills#plugins/service-blueprint --enable
hermes plugins install lucasAguiar11/agent-skills#plugins/i-have-adhd --enable
hermes plugins install lucasAguiar11/agent-skills#plugins/yolo --enable
hermes gateway restart
```

O Hermes carrega só as skills. Hooks (`SessionStart`), Reader agents (`agents/`) e a extensão OMP não rodam lá: ative o `i-have-adhd` pela skill.

### OpenCode

Dentro deste repositorio as skills ja estao disponiveis automaticamente via `opencode.json`.

Para usar em outro projeto, adicione os caminhos no `opencode.json`:

```json
{
  "skills": {
    "paths": [
      "/caminho/para/agent-skills/plugins/workflow-kit/skills",
      "/caminho/para/agent-skills/plugins/figma-to-code/skills",
      "/caminho/para/agent-skills/plugins/service-blueprint/skills",
      "/caminho/para/agent-skills/plugins/i-have-adhd/skills",
      "/caminho/para/agent-skills/plugins/yolo/skills"
    ]
  }
}
```

Ou via referencia no `opencode.json` do projeto:

```json
{
  "references": {
    "skill-forge": {
      "path": "/caminho/para/agent-skills",
      "description": "Skills reutilizaveis de entrega e workflow"
    }
  }
}
```

Depois de editar o config, **reinicie o OpenCode** para carregar as skills.

## Skills incluidas

### Plugin `workflow-kit`

- `feature-delivery` (orquestrador)
- `quick-plan` (investigacao leve: explorar -> gate de design -> plano aprovado, sem artefatos)
- `fast-subagent-protocol` (decide quando delegar; contexto pronto, checkpoint cedo e validação centralizada)
- `create-implementation-plan`
- `update-implementation-plan`
- `review-plan`
- `test-guide`
- `verification-before-completion`
- `simplify`
- `clean-comments` (limpa comentários ruído; mantém só gotcha/header mínimo)
- `prd`
- `create-architectural-decision-record`
- `commit`
- `create-pr` (abre ou atualiza o PR da branch: título Conventional Commits e corpo em pt-BR para o revisor; mostra e aguarda aprovação; adaptada da `pr-writer` da Sentry)
- `code-review-and-quality` (review multi-eixo de PR/MR ou de diff local; ex-`pr-review`)
- `diff-review` (review pt-BR de diff: a feature faz o que se propõe e faz sentido + risco de segurança na fronteira + aderência aos padrões do repo + enxugamento via `ponytail-review` + gaps no processo de entrega; só aponta o que tem evidência; modo rápido no agente `diff-reviewer`, modelo haiku; ex-`revisao-ponytail`)
- `supersede-feature`

**Eficiência:** Claude Code usa `hooks/hooks.json` para injetar a política no `SessionStart`; OMP usa `extensions/index.ts`, declarada em `package.json → omp.extensions`, para transformar o contexto efetivo, mostrar `eficiência: ATIVA` somente após a aplicação e não duplicar a política quando o marcador já existe. Se compactação ou troca de contexto remover o marcador, a política é reinjetada. Após atualizar o plugin, reinicie a sessão para carregar a extensão. Instalar apenas as skills não carrega o runtime OMP.

**Reader agents** (Claude Code — auto-discovery em `agents/`, context offload): `plan-reader`, `plan-detail-reader`, `feature-reader`, `adr-reader`, `adr-correlator`, `feature-index-reader`. Cada um lê um doc grande e devolve um digest de forma fixa, mantendo o thread principal enxuto. Nos demais hosts (Cursor/Codex/OpenCode/Hermes) os docs são lidos inline.

**Agente `diff-reviewer`** (Claude Code, `model: haiku`): roda o modo rápido da `diff-review` numa passada única, read-only, e devolve só a revisão.

### Plugin `figma-to-code`

- `figma-to-code` — Figma to code quase pixel perfect, independente de stack, com verificacao visual

### Plugin `service-blueprint`

- `service-blueprint` — blueprint de serviço ou linha do tempo sequencial de um processo com vários atores, como SVG único + PNG
- Gerador `scripts/timeline.py`: spec JSON → SVG/PNG, com avisos de texto estourado; `examples/example.json` mostra todos os recursos
- Fases, chamadas de API numeradas com selo de certeza, balões explicativos e de "o que é / por que confirmar", glossário e validação do conteúdo contra as fontes

### Plugin `i-have-adhd`

- Output ADHD-friendly baseado em [ayghri/i-have-adhd](https://github.com/ayghri/i-have-adhd)
- Hook `SessionStart` ativa automaticamente a skill no Claude Code
- Skill `/i-have-adhd` (ou `$i-have-adhd` no Codex) para ativacao manual
- `stop adhd mode` ou `normal mode` desliga a skill na sessao atual

### Plugin `yolo`

- Skill `/yolo` — executa o pedido sem confirmação no chat (`.env`, `git add -f`, commit, push)
- Prevalece sobre a skill `commit`. Não desliga deny/hooks do host

## Fluxo (feature-delivery)

O orquestrador escolhe o menor conjunto de artefatos para a mudança e avança por portões verificáveis. Os passos pesados (waves, subagents) só aparecem quando há trabalho paralelo real; um micro-change usa só `Goal / Tasks / Verification / Risks`.

```text
triage   → escolhe explicitamente turbo, fast-contract, standard ou full
   │        registra evidência do roteamento, cost profile e write scope
   │
plan     → feature brief / PRD / ADR (quando estrutural) + plano
   │        ADR exige `scope` → adr-correlator linka decisões anteriores
   │        plano preenche Traceability (REQ→design→teste) e Libraries
   ▼
Validation  ┌─ self-check V-001..V-007 ─────────────┐
do plano    │  algum fail? → status: needs-resolve  │
            │  corrige → re-checa                    │──┐ loop até clean
            └───────────────────────────────────────┘◄─┘
   │        só vira `planned`/aprovável com status: clean
review   → uma revisão consolidada; nova rodada só com decisão blocking nova
execute  → Integration Coordinator: waves, handoffs, verificação focada
   │        precondição: plano `approved` + Validation `clean`
freeze   → após focused checks + bundle pós-execução; aceitar só P0/P1
   │        P2 (refactor, otimização, cobertura extra) vira follow-up
final    → um Validator por workstream + um build integrado no diff congelado
checkpoint → Post-feature Checkpoint antes de commit/PR
```

Por padrão, `feature-delivery` usa o perfil `balanced`. Para reduzir custo e
latência, use `Cost profile: economy`: modelos solicitados pelo usuário ficam
restritos a Workers, Readers/Verifiers usam o tier mínimo, a espera é orientada
por eventos e a suíte completa fica para a verificação final. Em `full`, o
roteamento exige uma revisão consolidada do plano e um Validator por
workstream; revalidação ocorre somente no workstream refutado por evidência.

Quando o usuário aponta uma feature já `approved` com `Validation: clean` e
pede execução, o plugin entra direto em `execute`. Não repete triage, plano ou
review do plano. Antes do Worker, extrai 3–5 invariantes de entrega (condições
que nunca podem falhar), mapeia cada uma para um teste focado e usa um único
review bundle. Um achado P0/P1 retorna ao mesmo Worker uma vez; depois o diff
congela para validação final.

**Portões de validação do plano:**

| Check | Pega |
|---|---|
| V-001 | REQ sem Task |
| V-002 | Task sem comando de verificação |
| V-003 | decisão blocking em aberto |
| V-004 | write paths sobrepostos em paralelo |
| V-005 | Worker no Launch Spec sem Task |
| V-006 | requisito sem teste (gap na Traceability) |
| V-007 | lib nova/pinada sem doc ref |

Em docs grandes, o `plan`/`review`/`execute` no Claude Code delega a leitura a um Reader agent (digest), em vez de carregar o arquivo inteiro no contexto.

## Estrutura

```text
agent-skills/
├── .agents/plugins/marketplace.json
├── .claude-plugin/marketplace.json
├── .cursor-plugin/marketplace.json
├── opencode.json
└── plugins/
    ├── workflow-kit/
    │   ├── plugin.json    # Hermes (Agent Plugins v1)
    │   ├── agents/        # Reader agents (Claude Code)
    │   └── skills/
    ├── figma-to-code/
    │   ├── plugin.json
    │   └── skills/
    ├── service-blueprint/
    │   ├── plugin.json
    │   └── skills/service-blueprint/   # SKILL.md, scripts/timeline.py, examples/
    ├── i-have-adhd/
    │   ├── plugin.json
    │   ├── hooks/           # SessionStart opt-in
    │   └── skills/
    └── yolo/
        ├── plugin.json
        └── skills/
```

## Atualizar

```text
/plugin marketplace update skill-forge
/reload-plugins
```

```bash
codex plugin marketplace update skill-forge
```

```bash
hermes plugins update
hermes gateway restart
```

## Licenca

MIT

Detalhes: [PUBLISH.md](./PUBLISH.md)
