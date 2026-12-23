# Changelog

## Unreleased

## 1.62.0 — 2026-12-23

Esta publicação inclui as mudanças da versão local 1.61.0.

- O modo Turbo prioriza correções triviais e reversíveis. O orquestrador carrega instruções por etapa e a validação incremental funciona também fora de `feature-delivery`.
- A skill `project-index` mantém um índice local por worktree. A opção `--impact` prioriza testes JS e TS para a primeira rodada e preserva a validação final.
- O executor opcional mede duração e status, roda até duas verificações independentes em paralelo e permite reuso com entradas declaradas. Os recibos de `--guard` e `--verify` ajudam a identificar resultados desatualizados em sessões assíncronas.
- A validação incremental recomenda RTK para prévias de patches extensos e preserva o Git original para revisão e evidência exata.

## 1.60.0 — 2026-12-23

- O workflow-kit passa a usar a skill `incremental-validation` nos três presets de entrega. Ela orienta a seleção de diagnósticos e testes conforme o risco e distingue uma execução sem testes de uma validação de comportamento. O utilitário opcional `time_check.py` mede a duração e preserva o código de saída do comando.
- O protocolo de delegação aproveita especialistas locais compatíveis com o papel autorizado, sem exigir um perfil específico ou criar novas etapas de revisão.

## 1.59.0 — 2026-12-16

- `workflow-kit`: o `task-validator` ficou rápido. Ele rodava de novo as suítes e o build que o coordenador já tinha rodado no diff congelado, porque tratava toda saída colada como "evidência zero". Agora só a saída do Worker é desconsiderada. A do coordenador vale e não é repetida. O agente nunca roda suíte inteira, build nem teste com container, e só roda um teste focado quando um achado depende dele. Faz uma passada só sobre o diff, procura riscos com grep em vez de ler módulos inteiros, para no primeiro P0/P1 com evidência e tem orçamento de cerca de 15 chamadas. O que não conseguiu checar sai como `unverified`, em vez de virar `refuted` por padrão. O modelo padrão passa a ser `sonnet` (tier `standard` da política); o coordenador sobe para `opus` só no perfil `quality`.

## 1.58.0 — 2026-12-11

- `workflow-kit`: nova skill `create-pr`, que a `feature-delivery` já citava e não existia. Abre ou atualiza o PR da branch atual com título Conventional Commits e corpo em português escrito para o revisor (o que mudou, o efeito e, se não for óbvio, o porquê; sem seções padrão nem log de validação). Mostra o PR planejado e aguarda aprovação antes de criar ou editar; não commita (isso é da `commit`); abre pronto para revisão, rascunho só se pedido. Adaptada da `pr-writer` de `getsentry/skills` (Apache-2.0).

## 1.57.0 — 2026-12-08

- `workflow-kit`: ID da feature passa a ser `F-<id>-<slug>`, com `<id>` = minutos desde 1970 (UTC) em base 36 (5 caracteres, ex.: `F-ho6s0-tela-bandeja`). Sai o `FEAT-YYYYMMDD-<slug>`, que gastava 14 caracteres antes do assunto e cortava o nome na árvore de arquivos. Continua sem contador: cada worktree gera o seu ID, a ordem alfabética é a ordem de criação, e só duas features no mesmo minuto em worktrees diferentes colidem (conflito de arquivo no merge). Commits e PRs citam só `F-<id>`. O brief ganha `created:` no frontmatter; ADRs seguem `ADR-YYYYMMDD-<slug>`; artefatos antigos não são renomeados.

## 1.56.0 — 2026-12-03

- `workflow-kit`: teste passa a ser a última coisa a mudar. `feature-delivery` e `test-guide` pedem antes uma mudança de produção que mantenha os testes como estão (assinatura compatível, valor padrão), e tratam muitos testes quebrando por uma mudança como sinal para repensar a mudança. O teste novo da feature fica protegido depois da primeira execução vermelha: o valor esperado sai do requisito, e a falha se corrige no código. Toda mudança de teste é classificada (nova classe `mechanical`, só setup e sem asserção) e listada no handoff e no plano; mudança de teste não listada no diff bloqueia o `done`.

## 1.55.0 — 2026-11-19

- `workflow-kit`: `diff-review` ganha os eixos **Segurança** e **Processo**. Segurança olha só o que o diff toca na fronteira (dado de fora fora do contrato, concatenação em query/comando/JSON, segredo em log, auth e escopo, dependência) e marca `[Vulnerabilidade]` (cenário explorável; reprova) ou `[Exposição]` (proteção do repo ou do vizinho que faltou; não bloqueia). Processo julga a entrega contra a regra documentada (testes das invariantes, verificação depois da última edição, escopo cortado sem aprovação, docs e índice, dependência de release, revisão por quem escreveu) e marca `[Pendência]` (gate documentado; reprova) ou `[Aviso]`. Em diff grande, Processo fica com o agente principal, porque depende da conversa. Performance continua fora.

## 1.54.0 — 2026-11-18

- `workflow-kit`: `diff-review` ganha a régua **Contrato**: campo vindo de fora (API, banco, arquivo, fila) que o diff lê, converte ou formata é julgado pelo formato do produtor (contrato da API, schema, DTO, handoff, inclusive em outro repo local), nunca pelo exemplo da PR, do KDoc ou do teste do próprio diff. Antes de aceitar parser ou formatador novo, procura no repo um que já trate o mesmo campo. Cenário provado pelo contrato pode virar `[Falha]` em vez de ir para `Perguntas`.

## 1.53.0 — 2026-11-13

- `workflow-kit`: `diff-review` ganha o eixo **Funcionalidade**: a mudança faz o que se propõe e a feature faz sentido para quem usa? A saída abre com a **Intenção** (e a fonte dela) e os itens são `[Falha]` (cenário concreto em que não entrega a intenção ou quebra o que existia; reprova) e `[Lacuna]` (caso sem tratar ou divergente do comportamento vizinho; não bloqueia). Dúvida de produto vai para `Perguntas`. Aderência à spec deixa de ser fora de escopo; o modo rápido só confere se entrega a intenção e se dá para chegar nela.

## 1.52.0 — 2026-10-29

- `workflow-kit`: `diff-review` termina com **Veredito** (`Aprovar` / `Não aprovar`): só `[Quebra]` reprova; `[Desvio]`, Enxugamento e Perguntas não bloqueiam. O evento da review na PR segue o veredito (`REQUEST_CHANGES` ou `APPROVE`).

## 1.51.0 — 2026-10-29

- `workflow-kit`: `revisao-ponytail` vira `diff-review` (sem alias) e ganha modo rápido: pedido com "rápido"/"fast" delega ao novo agente `diff-reviewer` (`model: haiku`, skill pré-carregada), que roda uma passada única: um vizinho por tipo de arquivo na régua viva, sem sub-agentes e sem a releitura final no HEAD.

## 1.50.0 — 2026-10-29

- `service-blueprint` (0.2.0): leva o diagrama para o Whimsical como board editável. Novo conversor `scripts/whimsical.py` (SVG do `timeline.py` → lotes de operações para o `edit` do MCP remoto do Whimsical), com a ordem de criação que deixa as linhas de vida atrás dos balões, cores exatas dos balões, selos e setas com âncoras. A skill ganha a seção §9: MCP remoto × desktop, regras do conversor, o que não tem equivalente, como conferir e como refazer.

## 1.49.0 — 2026-10-29

- Novo plugin `service-blueprint` (0.1.0): skill `service-blueprint` para desenhar blueprint de serviço ou linha do tempo sequencial de um processo como SVG único + PNG. Inclui o gerador `scripts/timeline.py` (spec JSON → SVG/PNG, com avisos de texto estourado), um exemplo completo, balões explicativos e de "o que é / por que confirmar", glossário, mapa de integração com chamadas numeradas e selo de certeza, e validação do conteúdo contra as fontes.

## 1.48.0 — 2026-10-28

- Todos os plugins: `plugin.json` (Agent Plugins v1) na raiz de cada plugin para instalar no Hermes Agent com `hermes plugins install lucasAguiar11/agent-skills#plugins/<nome>`. O `bump-version.sh` já atualiza esse arquivo junto com os outros manifests.
- `figma-to-code`: o export de PNG via API REST descreve a chamada com `X-Figma-Token` em vez de um `curl` literal com o token, que o scan de segurança do Hermes bloqueava como exfiltração.

## 1.47.0 — 2026-10-23

- `workflow-kit`: `revisao-ponytail` ganha regras para comentários na PR: só sob pedido e depois de aprovar um preview no chat, uma review, um comentário de 1–2 frases por item, `suggestion` só quando aplica sozinha e compila, e correção por edição em vez de segunda review.

## 1.46.0 — 2026-10-23

- `workflow-kit`: `revisao-ponytail` passa a mostrar cada item como bloco numerado com o trecho de código do problema copiado do HEAD, mais o trecho do vizinho em `[Desvio]`, a forma curta em `shrink` e os dois lados em duplicata.

## 1.45.0 — 2026-10-23

- `workflow-kit`: nova skill `revisao-ponytail`, review pt-BR do diff desde um ponto fixo em dois eixos: Padrões (mantém a estrutura e segue as convenções documentadas e vivas do repo, com rótulos `[Quebra]`/`[Desvio]`) e Enxugamento (contrato do `ponytail-review`, embutido para funcionar sem ele). Regra zero: sem evidência citada (`arquivo:linha` ou trecho da regra), sem finding; zero findings é saída válida.

## 1.44.0 — 2026-10-15

- `workflow-kit`: a skill `commit` passa a marcar mudança incompatível com `!` e rodapé `BREAKING CHANGE:`, usados por git-cliff/semantic-release para subir o major.

## 1.43.0 — 2026-09-15
- `i-have-adhd`: adiciona output ADHD-friendly baseado no projeto upstream `ayghri/i-have-adhd` e ativa no inicio de cada sessao via `SessionStart`.

## 1.42.0 — 2026-09-10

- `workflow-kit`: ativa Ponytail no nível ultra no início de cada sessão.

## 1.41.0 — 2026-09-10

- `workflow-kit`: remove o registro da extensão runtime do plugin; skills e comandos permanecem disponíveis.

## 1.40.0 — 2026-09-10

- `workflow-kit`: exibe no `/workflow` o transcript completo dos agents filhos quando o host fornece `sessionFile`.

## 1.39.0 — 2026-09-10

- `workflow-kit`: corrige o retorno da paginação de detalhes com `[` e PageUp.

## 1.38.0 — 2026-09-10

- `workflow-kit`: amplia o modal `/workflow` e adapta a área de detalhes à altura disponível do terminal.

## 1.37.0 — 2026-09-09

- `workflow-kit`: posiciona `/workflow` como modal centralizado, com largura reduzida, bordas e altura compacta.


## 1.36.0 — 2026-09-09

- `workflow-kit`: transforma `/workflow` em overlay modal, preservando o editor da sessão.

## 1.35.0 — 2026-09-09

- `workflow-kit`: adiciona `/workflow`, TUI da sessão atual para inspecionar mensagens, tasks, agents e lifecycle.

## 1.34.0 — 2026-09-09
- `workflow-kit`: captura automaticamente spawns e ciclos de vida do tool `task` no OMP, aplicando o gate de agentes ativos e retries sem depender de `workflow_event` manual.

## 1.33.0 — 2026-09-09

- `workflow-kit`: adiciona o protocolo wire v1 em JSON, com eventos persistentes para launches, checkpoints, handoffs, veredictos e bloqueios.
- `workflow-kit`: adiciona validação de evidências por SHA-256, fingerprints de ambiente, cache reutilizável, capsule de contexto e ledger de eficiência.
- `workflow-kit`: adiciona os tools `workflow_event` e `workflow_lookup`, com gate de dois agentes ativos, retry monotônico e prova obrigatória para conclusões.

## 1.32.0 — 2026-09-09

- `workflow-kit`: adiciona extensão nativa do OMP pelo marketplace, com política de eficiência, indicador `eficiência: ATIVA` após aplicação bem-sucedida e deduplicação quando o marcador já existe no contexto efetivo.
- A extensão reaplica a política quando compactação, branch ou troca de sessão deixam o marcador fora do contexto reconstruído, sem consultar histórico ancestral como prova.

## 1.31.0 — 2026-09-09

- `workflow-kit`: novo hook `SessionStart` injeta uma política curta de velocidade e economia de tokens no formato do Claude Code, sem carregar skills inteiras nem gravar configurações nos projetos.
- Nova skill `fast-subagent-protocol`: contexto reutilizável, checkpoints por papel, handoffs compactos, cancelamento seguro e validação sobre arquivos estáveis.
- `feature-delivery`: exige o protocolo antes de lançar subagents, preservando o gate de orquestração e as regras do repositório.
- `safe-handoff-execution`: delega a supervisão ao protocolo e remove o prazo fixo de 120 segundos, preservando contratos e limites de escrita entre repositórios.

## 1.29.0 — 2026-08-26

- Plugin **`yolo`**: skill `/yolo` executa o pedido sem confirmação no chat, inclusive `.env`, `git add -f`, commit, push e force push. Prevalece sobre a skill `commit`. Não desliga deny/hooks do host.
- `feature-delivery`: novo gate bloqueia orquestração externa em planos single-workstream, limita o fluxo sequencial a um Worker + um Validator e exige justificativa para mais de dois subagentes ativos ou tier `high`.
- `feature-delivery`: Reviewer passa a ser obrigatoriamente read-only; cleanup mutável fica no Coordinator, Validator exige pacote congelado incluindo untracked, e falha final só conta como baseline com evidência comparável pré-edit.

## 1.28.0 — 2026-08-25

- `feature-delivery`: plano já aprovado e limpo entra diretamente em `execute`, sem repetir triage, artefatos, decision gate ou review do plano.
- `feature-delivery`: Workers que mudam comportamento recebem invariantes de entrega, cenário de teste focado e evidência desses testes no handoff.
- `feature-delivery`: execução single-workstream dispensa waves; revisão consolidada, espera por eventos e retry único reduzem ciclos redundantes.
- `feature-delivery`: resolução de tier para Codex explicita perfis `fast`, `standard` e `high`, inclusive fallback por `Reasoning effort`.

## 1.27.0 — 2026-08-19

- `feature-delivery`: roteamento explícito entre `fast-contract`, `standard` e `full`, com evidência do preset e do `Cost profile`
- `feature-delivery`: `full` passa a usar uma revisão consolidada do plano, uma wave final de validators por workstream e build integrado no diff congelado
- `feature-delivery`: melhorias P2 após o freeze — refactors, otimizações e cobertura extra — ficam como follow-up em vez de reabrir a entrega
- `feature-delivery`: sincroniza `SKILL.md`, `workflow-modes.md`, `subagent-handoff.md`, `subagent-policy.md`, presets, template de plano e README

## 1.26.0 — 2026-08-17

- `workflow-kit`: corrige o manifesto interno `.codex-plugin/plugin.json` para alinhar a versão instalada pelo Codex ao marketplace

## 1.25.1 — 2026-08-17

- `feature-delivery`: presets `fast-contract`, `standard` e `full` escolhem o menor fluxo que preserva a evidência necessária; o novo `fast-contract` usa Contract Snapshot, um Worker, um Validator, checks focados e build final
- `feature-delivery`: decisão de produto/contrato encontrada pelo Validator agora é marcada como `decision_required`, pergunta uma única vez ao usuário e retoma a mesma task sem reiniciar discovery ou plan review
- `fast-contract`: revisão ampla só por pedido ou risco não coberto pelo Validator; limpeza de comentários e auditoria de testes rodam somente quando o diff as aciona
- `feature-delivery`: adiciona perfis `economy`/`balanced`/`quality`, escopo de override de modelo e resolução por papel para não aplicar um modelo caro a Verifiers, Readers e Validators mecânicos
- `feature-delivery`: espera orientada a eventos, backoff quando necessário, verificações focadas por wave e bundle de revisão pós-execução para reduzir polling, contexto herdado e launches redundantes
- `feature-delivery`: handoff cross-repo completo passa a usar confirmação de contrato + impacto local, evitando redescoberta do repositório de origem

## 1.25.0 — 2026-08-06

- Skill `pr-review` renomeada para **`code-review-and-quality`** e promovida a code review multi-eixo. O nome antigo mentia: a skill era boa em revisar, mas só rodava com URL de PR — metade do valor de um review acontece antes de virar PR (código de outro agente, branch local). Alias legado `pr-review` fica na description
- `code-review-and-quality`: **dois modos** — A (PR/MR remoto: coleta via GitHub MCP/`glab`, checkout, geração e postagem de comentários com preview, tudo como era) e B (diff local: mesma régua de julgamento, sem coleta de plataforma e sem postagem). A régua não muda entre eles; muda de onde vem o diff e para onde vai o resultado
- `code-review-and-quality`: núcleo novo dos **cinco eixos** (correção, legibilidade/simplicidade, arquitetura, segurança, performance) como etapa 3.6, com padrão de aprovação explícito ("aprove o que melhora a saúde do código, mesmo imperfeito") e ordenação por alavancagem — um problema estrutural **é** a revisão, não fica enterrado embaixo de dez nits
- `code-review-and-quality`: **Remédios Estruturais** — ao apontar problema de estrutura, proponha o movimento nomeado (trocar cadeia de `if` por dispatcher, mover lógica de feature pra fora de módulo compartilhado, apagar wrapper pass-through). Revisão que só diz "isso está complexo" deixa o autor adivinhando
- `code-review-and-quality`: seções novas de **tamanho da mudança** (~100/~300/~1000 linhas, estratégias de split, arquivo grande é sinal mesmo com diff pequeno), **código morto** (identifique, liste, pergunte antes de apagar), **disciplina de dependências** (changelog antes do número da versão, uma dependência por mudança, diff do lockfile) e **honestidade** (sem "LGTM" carimbado, quantifique o problema, aceite override)
- `code-review-and-quality`: `references/security-checklist.md` e `references/performance-checklist.md` — fronteiras de confiança, injeção, IDOR/mass assignment, segredos, XSS, sessão/token, upload, supply chain; N+1, índice, paginação, `await` em loop, hot path, re-render, e como medir cada um. Ambos exigem cenário concreto (segurança) ou "onde/quanto/impacto" (performance) antes de virar `[Bug]`, e trazem tabela de falso positivo comum
- `code-review-and-quality`: severidade continua com três níveis (`[Bug]`/`[Melhoria]`/`[Nit]`) — a tabela `Critical`/`Required`/`Optional`/`FYI` entra só como mapeamento. Duas taxonomias na mesma revisão confundem o autor. Nova regra anti-falso-positivo (nº 8): **formato diferente não é finding** — mesma informação em outra forma não vira nem `[Nit]`
- `simplify`: fronteira explícita no topo — a skill *aplica* correção dentro dos três eixos; julgamento de correção, segurança, arquitetura e performance é de `code-review-and-quality`, que aponta e não edita. Título passa de "Code Review and Cleanup" para "Cleanup Pass" (não é code review)
- `feature-delivery`, `subagent-policy.md` e READMEs sincronizados com o novo nome. A sequência pós-execução **não** ganhou passo novo: `code-review-and-quality` roda sob demanda, não em toda feature

## 1.24.1 — 2026-08-06

- `simplify`: nova seção **Out of Scope (Do Not Change)** — o mandato são os três eixos (reuso, qualidade, eficiência); reescrita cosmética não é finding. Proibido destructure+remount do mesmo objeto (`const { a, b } = body; execute({ a, b })`) quando `execute(body)` ou o field map existente já funciona, reformatar call site por "limpeza" (`async` vs `.then`, rename por gosto, reordenar campos) e inventar estilo local quando um call site vizinho já mostra o padrão do projeto. Se a única diferença após o edit é o mesmo dado em outro formato, fica como o autor escreveu. Só muda com duplicação real, risco de bug (campo omitido, mapping errado, drift quando o DTO ganha campo) ou pedido explícito do usuário — e aí seguindo o padrão do call site irmão, sem criar uma terceira forma
- `simplify`: as três passadas de review recebem as regras de Out of Scope junto com o diff — rodando como subagentes sem elas, reportavam remount cosmético como finding

## 1.24.0 — 2026-08-05

- `feature-delivery`: novo passo opcional **Issue Tracker Sync** — espelha a decomposição do plano no tracker do time (GitHub/GitLab/Jira, host-agnóstico). Story existente vira parent, brief vira epic, cada `Task` do plano vira sub-issue. Os artefatos em `docs/` seguem como fonte da verdade; o issue carrega ponteiro (`repo → caminho`) e checkbox, nunca conteúdo colado. Reference: `references/issue-tracker-sync.md`
- `feature-delivery`: bloco `issues:` no frontmatter do brief (`templates/feature-brief.md`) — local canônico e único dos números de issue (`tracker`, `parent`, `epic`, `tasks`). É a âncora da idempotência: número presente → atualiza; `Task` que sumiu do plano → fecha como `not planned` e sai da lista. Sem esse campo o sync criava um segundo conjunto de issues a cada rodada
- `feature-delivery`: sync roda **depois** de `Parallelization`/`Wave Schedule` (Default Flow passo 10, era 9) — o `Depends on` de cada sub-issue é lido dessas seções; espelhar antes criava todo issue sem dependência
- `feature-delivery`: gate do sync com quatro estados — `Yes` (usuário pediu + plano clean), `Offer` (pergunta, só quando o usuário parou no plano), `Suggest` (fluxo contínuo de execução: não interrompe, oferece em uma linha no relatório final), `No`/`Skip`. Pedido explícito do usuário sobrepõe o limite de 3+ `Task`. O slot tardio cria issues já concluídos — registro do que foi entregue, não quadro de trabalho; a oferta diz isso e leva a evidência do `Wave Execution Log`
- `feature-delivery`: referências cruzadas corrigidas — `workflow-modes.md` apontava para "SKILL.md step 12" (a regra de aprovação única virou 13), agora aponta sem número; o counterpart cross-repo recebe prompt de triagem (`cross-repo-handoff.md`), não issue aberto por nós. README do plugin sincronizado (fluxo em 10 passos)

## 1.23.0 — 2026-08-04

- `feature-delivery`: passo opcional **External Wait** após commit/PR (ou deploy) — poll host-agnóstico de CI/smoke até success/fail/timeout. Preferir CLI `--watch` (`gh pr checks --watch`); senão scheduler do host (ex. Grok `/loop`). Não roda dentro de waves nem antes do verde local. Reference: `references/external-wait.md`. Post-execution step 8, gate em Required Gates, README e `workflow-modes.md` sincronizados

## 1.22.0 — 2026-08-04

- Rename skill `comment-docs` → **`clean-comments`**: nome e copy focam em **limpar** comentários ruído (default = remover), não em "documentar módulos". Header de módulo continua como exceção mínima (papel + gotcha), não o produto principal
- `feature-delivery` Post-execution, README e marketplaces sincronizados: `/clean-comments` e `workflow-kit:clean-comments`. Alias legado na description: `/comment-docs`

## 1.21.0 — 2026-07-27

- `comment-docs`: novo passo **2.1 Auto-review** — os greps mecânicos (banner, `// GET /path`, TODO, `@param`) só acham ruído mecânico; paráfrase é o que uma feature recém-escrita produz, e zero hits deixava de ser "limpo". O passo audita as linhas `+` do diff com três sinais de descarte: **justificativa repetida** (mesma frase em N arquivos → fica uma, no ponto menos dedutível), **paráfrase da linha seguinte** (`// ADMIN-only` sobre `@Roles(Role.ADMIN)`), e **comentário que é só o ID da feature**
- `comment-docs`: viés de autoria vira regra explícita — comentário que o próprio autor acabou de escrever passa no teste único por motivo falso (ele ainda tem o porquê na cabeça); julgar como se outra pessoa tivesse escrito. Novos anti-padrões: declarar "limpo" só com os greps mecânicos, e poupar os próprios comentários
- `comment-docs`: Post-execution passa a mirar **os comentários que a feature escreveu** (linhas `+`), não só os arquivos tocados; verificação final re-roda o 2.1 sobre o diff resultante. `keep-vs-remove.md` ganhou os três exemplos reais de paráfrase de feature

## 1.20.0 — 2026-07-27

- `comment-docs`: default passa a ser **remover**. Novo teste único ("apague o comentário — alguém escreve um bug? Não → apaga") como regra dominante no `SKILL.md`, em `keep-vs-remove.md` e no bloco de política de `agents-policy.md`; manter exige motivo nomeável em uma palavra (escala, ordem, exclusividade, idempotência, legado, writer único)
- `comment-docs`: lista de ruído completada — `@param`/`@returns` que só repete tipo já declarado, comentário inline narrando a linha seguinte, histórico/changelog no código, marcadores de estrutura (`// props`, `// handlers`), `TODO`/`FIXME` sem dono nem issue. Inventário ganhou buscas pra esses casos e prioriza arquivos acima de ~1 comentário/25 linhas
- `comment-docs`: pragmas (`eslint-disable`, `@ts-expect-error`, `biome-ignore`, `prettier-ignore`, `@deprecated`, licença) viram categoria explícita de manter-sempre — têm efeito no build, nunca entram no strip; verificação inclui `git diff | rg` que deve vir vazio

## 1.19.0 — 2026-07-27

- `comment-docs`: modos Post-execution (só arquivos do **diff da feature**) vs standalone; fronteira explícita com `simplify`; posição do header (topo, preferencialmente antes de use-directives); exemplos neutros em `keep-vs-remove.md`
- `feature-delivery` Post-execution Sequence: após `simplify`, roda `comment-docs` no diff da feature (headers + strip narrativo), depois checkpoint → AGENTS.md improvements → `test-guide` → `verification-before-completion`. Required Gate: não pular `comment-docs` nem usar `simplify` como substituto. `workflow-modes.md` e README do plugin sincronizados

## 1.18.0 — 2026-07-27

- Nova skill `comment-docs` no `workflow-kit`: padroniza documentação de módulo (header curto com papel/gotcha) e limpa comentários narrativos (`// GET /path`, banners de seção, JSDoc que só repete o nome). Mantém invariantes (escala, ordem, legado). Inclui `references/keep-vs-remove.md` e bloco de política para `AGENTS.md` (`references/agents-policy.md`). Gate de tipos/build do projeto; sem mudança de lógica

## 1.17.0 — 2026-07-22

- `feature-delivery`: gatilho do Validator desacoplado da existência de Worker — o critério é **diff substantivo**, não "houve subagente". Entrega inline do Coordinator que toca domínio, persistência, API/contratos ou diff não-trivial ganha um `task-validator` sobre a própria entrega (Task block + self-handoff) antes da `Final Verification`, com o mesmo tratamento de `refuted` (corrige, re-valida 1x, senão para). Diff trivial segue sem validação — verificação inline + pós-execução cobrem. Fecha o buraco onde planos single-workstream substantivos passavam sem QA adversarial ("ninguém se auto-avalia" agora vale nos dois caminhos)

## 1.16.1 — 2026-07-20

- `feature-delivery`: fallback cross-host do `task-validator` — em hosts sem descoberta de bundled agents (Cursor, Codex, ou agent não registrado), o Coordinator lança um subagente genérico com o conteúdo de `agents/task-validator.md` embutido como instruções; validação nunca é pulada por indisponibilidade do agent nomeado

## 1.16.0 — 2026-07-20

- `feature-delivery`: novo agente bundled `task-validator` (papel `Validator`, o "QA por tarefa") — validação adversarial de cada workstream concluído no `execute`: default `refuted`, re-executa a verificação (nunca aceita output colado do Worker), acusa arquivo fora do escopo de escrita e teste enfraquecido/omitido. `refuted` = workstream `failed` → retry único do Worker com os findings; refutou de novo, para e pergunta. Testado fim a fim com defeito plantado (bug escondido atrás de teste verde) — o validador pegou
- `feature-delivery`: **Team Board** — snapshot em tabela GFM impresso pelo Coordinator a cada evento (início de wave, veredito de QA, fechamento, bloqueio): workstream, papel, tarefa, progresso real por checkboxes e status; rodapé com waves, bloqueios, próximo gate e tokens gastos (wave + acumulado, via `subagent_tokens`). Cada board é copiado pro `Wave Execution Log`. Formato tabela (não ASCII art) por resiliência de renderização no terminal
- `feature-delivery`: nova seção `## Team Model` no `SKILL.md` — mapeia papéis de time (PM, techlead, devs, QA, CI, code review, coordenador) para os estágios do fluxo; papel é estágio com contrato de entrada/saída, nunca persona
- `feature-delivery`: nomenclatura de lançamento de subagentes — `description` no formato `<Role> <WS> · <task> · wave <n>[ · retry <m>]` (ex.: `DEV A · slugify · wave 1`), papéis do vocabulário do Team Board; proibido label genérico
- `feature-delivery`: nova seção `## Token Economy` no `subagent-policy.md` — prompt do subagente = só Task block + linha do launch spec (nunca o plano inteiro), Validator em tier `fast` quando o check é mecânico, sem Worker → sem Validator, um Validator por workstream, `validated` é final, trabalho pequeno fica inline
- `feature-delivery`: **aprovação única** (step 12) — pedido de execução upfront ("implementa X") vale como aprovação: planeja, auto-revisa e executa sem re-perguntar; o plano auto-aprova quando `Validation: clean` e sem decisão `blocking`. Só para em: decisão blocking, plano que não fecha limpo, ou QA refutando o mesmo workstream 2x. Pedido só de plano continua parando pra aprovação
- `workflow-kit`: novo `README.md` do plugin — apresentação do fluxo completo (time, diagrama fim a fim, loop de execução, Team Board, aprovação única, economia de tokens, garantias)

## 1.15.0 — 2026-07-14

- `pr-review`: separa revisão (chat) de postagem (PR/MR). Ação Final agora exige findings numerados, lista de postagem = subconjunto aprovado explicitamente, Review Summary opt-in (default só inline), prefixos textuais `[Bug]`/`[Melhoria]`/`[Nit]`, e IDs das notes/comments após postar
- `pr-review`: **nunca usa emoji** (revisão, rascunhos e postagem); tom direto; **preview obrigatório do payload completo** antes de postar + aprovação explícita (editar regenera o preview)
- `pr-review`: **prioridade de destino** — comentário **inline** no diff é o canal principal; note geral só como fallback (arquivo fora do diff); Review Summary continua opt-in
- `pr-review`: suporte GitLab via `glab` (detecção por URL; `diff_refs`, discussions posicionadas, `Content-Type: application/json` obrigatório, arquivo fora do diff → note geral, suggestions multi-linha). Etapas 1 e 5 usam "GitHub MCP ou glab, conforme a plataforma"

## 1.14.0 — 2026-07-07

- Skill `investigate-plan` renomeada para `quick-plan` no `workflow-kit` — nome reflete melhor que é o fluxo de planejamento leve (investigar → gate de design → plano aprovado), sem os artefatos do `feature-delivery`. Conteúdo inalterado.

## 1.13.0 — 2026-07-06

- Nova skill `investigate-plan` empacotada no `workflow-kit`: versão leve do discovery do `feature-delivery` para pedidos ambíguos que precisam de investigação e de um design decidido com o usuário, mas não do conjunto completo de artefatos (feature brief, ADR, `docs/plans/*.md`). Fluxo: investigar (leitura direta + `Explore` em paralelo por pergunta), gate de design (`advisor()` + só perguntas bloqueantes em lote + espaço pra ideia do usuário), plano via plan mode nativo (não arquivo) pedindo explicitamente checagem de regressão a um agente `Plan`, segundo `advisor()` focado só em regressão, e execução só após aprovação. Sem tracking de status, sem wave/subagent — escala pro `feature-delivery` quando a decisão é estrutural, cross-repo ou paralelizável

## 1.12.0 — 2026-07-03

- `feature-delivery`: novo passo `AGENTS.md improvements` na `## Post-execution Sequence` (roda após o Post-feature Checkpoint, antes do `test-guide`) — a partir do que a feature aplicou (diff, review findings, decisões), propõe adições duráveis ao `AGENTS.md` do projeto: convenção, comando, gotcha ou regra. Reporta mesmo quando `clean`; proposta vira mudança própria aprovada pelo usuário, nunca entra no commit da feature (novo Required Gate reforça o scope guard)
- Novo `references/agents-md-improvements.md`: critérios de *quando propor* (smell test + lista do que não qualifica) e de *como é um bom `AGENTS.md`* — enxuto (<~150 linhas, +~20% de custo acima disso), curado por humano e nunca auto-gerado (auto-geração baixa sucesso ~3% e infla custo 20%+), comandos com flags reais, snippet real > prosa, proibição pareada com alternativa, boundaries em três níveis, versões exatas; com fontes (estudo GitHub de 2.500+ repos, Phil Schmid, agents.md)
- `references/workflow-modes.md` (`execute`): lista inline da Post-execution Sequence sincronizada com o novo passo

## 1.11.0 — 2026-07-02

- Nova skill `simplify` empacotada no `workflow-kit`: revisão em 3 frentes (reuso, qualidade, eficiência) do diff da feature, com fix direto dos achados. Extraída da skill `/simplify` embutida no Claude Code para funcionar tambem em Cursor e Codex
- `feature-delivery`: `simplify` entra no fluxo, rodando logo apos a verificacao passar e antes do Post-feature Checkpoint; novo Required Gate proibe pular esse passo
- Nova secao `## Post-execution Sequence` no `SKILL.md` — ancora unica pra sequencia pos-verificacao (`simplify` → Post-feature Checkpoint → `test-guide` → `verification-before-completion` → sync de status → `done`). `Default Flow` e `references/workflow-modes.md` (`execute`) passam a apontar pra ela em vez de duplicar a lista — corrige um drift onde o Post-feature Checkpoint (1.8.0) nunca tinha sido propagado pro runbook de `execute`

## 1.10.0 — 2026-06-30

- `feature-delivery`: nova skill `supersede-feature` — funde features antigas/superadas na que as substituiu, condensa o historico relevante no brief da sucessora, marca as antigas `deprecated` com `superseded_by`, e remove (`git rm`) os planos mortos (recuperaveis via git history; ADRs e briefs ficam preservados)

## 1.9.0 — 2026-06-29

- `feature-delivery`: nova seção `## Validation` no template de plano — self-check (V-001..V-006) com `status: draft|needs-resolve|clean` e loop "corrige o plano até clean". Mora dentro do plano, nunca em arquivo separado. Novo passo 7 no Default Flow e novo Required Gate (não marca `planned` enquanto não estiver `clean`)
- `feature-delivery`: nova seção `## Traceability Matrix` no template de plano (REQ → design/task → teste), preenchida de features médias pra cima; linha `gap` = requisito sem teste, bloqueia `clean` (checada por V-006 e pelo gate)
- `feature-delivery`: ADR ganha frontmatter `scope`; passo 4 do Default Flow varre ADRs anteriores por `scope`/`tags` antes de finalizar, para não re-decidir o que já foi resolvido
- `subagent-policy`: `Scout` agora cobre **context offload** explicitamente — ler doc grande (plano/PRD/ADR/inventário) e devolver digest compacto, mantendo o thread principal enxuto
- `feature-delivery`: nova seção `## Libraries` no template de plano (lib + versão + doc ref + motivo) — registra a resolução de doc/versão pra não re-decidir e pegar drift; checada por V-007 no `Validation`
- `feature-delivery`: **modos auto-guiados** — tabela `Mode preconditions` (plan/review/execute/update) com a ação exata pra rodar quando a pré-condição falta, em vez de o agente improvisar; novo Required Gate reforça o stop
- `feature-delivery`: `scope` do ADR agora **obrigatório** (non-empty); Required Gate proíbe finalizar ADR sem scope, senão fica invisível pro `adr-correlator`
- `feature-delivery`: seis **Reader agents** empacotados em `agents/` (Claude Code, auto-discovery) para offload de contexto — cada um lê um doc grande e devolve digest de forma fixa, nunca o arquivo inteiro: `plan-reader` (Goal/Tasks/Validation/Traceability), `plan-detail-reader` (1 Task p/ Worker no execute), `feature-reader` (brief/PRD), `adr-reader` (1 ADR), `adr-correlator` (correlaciona ADRs por scope/tags — pareia com o passo 4), `feature-index-reader` (features relacionadas/deps). Novo papel `Reader` na subagent-policy; passo 4 e flow do SKILL apontam pros readers. Outros hosts (Cursor/Codex/OpenCode) leem inline — readers não portam, o resto do kit sim

## 1.8.0 — 2026-06-09

- Novo `Post-feature Checkpoint` no `feature-delivery` (`references/post-feature-checkpoint.md`): checagem barata ao fim de toda feature, com acoes que so disparam em limiares (esporadicas por construcao)
- Check 1 (toda feature): lixo — marcadores esquecidos (`TEMP-`/`TODO`/`FIXME`), declaracoes privadas orfas no diff e duplicacao dentro do diff
- Check 2 (limiar 3a copia): duplicacao estrutural entre modulos → propor promocao ao layer compartilhado como feature propria
- Check 3 (limiar ~6 branches): crescimento de hub central (app shell/router/registry) → propor ADR de contrato de feature
- Check 4 (1a ocorrencia): primeira integracao de dados real → definir camada de dados em ADR unico para todas as features
- `Default Flow` ganha o passo 11 (checkpoint pos-verificacao, pre-commit/PR) e novo Required Gate: entrega nao conclui sem reportar o checkpoint (clean ou triggered); acao disparada vira proposta, nunca expansao silenciosa de escopo
- `AGENTS.md` do projeto pode sobrescrever metricas/limiares (secao `Architecture Checkpoint`); os defaults do plugin valem na ausencia

## 1.6.0 — 2026-06-02

- Novo `Test Integrity Gate` no `test-guide`: baseline verde protegido, definicao de "enfraquecer" (inclui config-level como `coverageThreshold`, `testPathIgnorePatterns` e CI), e classificacao obrigatoria de toda mudanca de teste em `feature-driven` / `test-was-wrong` / `escape-hatch`
- Baseline de testes definido concretamente via `git diff` contra a branch base; mudanca `feature-driven` exige prova red-green
- "Flaky" deixa de ser desculpa: quarentena so com prova e aprovacao; evidencia de conclusao precisa vir da suite completa com skips contabilizados
- `feature-delivery`: novo Required Gate proibindo apagar/skipar/enfraquecer teste do baseline no `execute`; propagacao da regra para subagents via `subagent-task.md` (secao Test Integrity, campo `Test changes` no handoff, stop condition) e auditoria pelo Coordinator em `subagent-handoff.md`
- `verification-before-completion`: padrao de Tests exige suite completa e sinaliza filtrar/skipar teste como red flag
- `pr-review`: nova etapa de Integridade dos Testes detecta testes removidos/skipados/enfraquecidos e config afrouxada no diff, classificando legitimo vs escape-hatch

## 1.5.0 — 2026-05-25

- Nova referencia `references/cross-repo-handoff.md`: quando uma feature depende de outro repo, o flow gera um prompt de triage pronto para colar no outro servico (contexto, contrato a nao quebrar, escopo, decisoes em aberto, restricoes)
- `triage` e `plan` passam a emitir esse prompt quando a discovery detecta dependencia cross-repo
- Default Flow ganha passo dedicado para o handoff cross-repo
- Dependencia cross-repo deve ser registrada no plano (`pending-counterpart`), nunca fechada silenciosamente

## 1.4.0 — 2026-05-25

- Novo nivel de artefato `Level 0` (micro-change): plano inline com apenas `Goal`, `Tasks`, `Verification`, `Risks`
- Nova `Plan Weight Rule` em `references/artifact-policy.md`: peso do plano segue o tamanho da mudanca; planos single-workstream omitem `Wave Schedule`/`Subagent Launch Spec`/`Wave Execution Log`
- `SKILL.md`: opcao micro-change na selecao de artefatos e gate proibindo secoes de wave em plano single-workstream
- `review-checklist.md` e `workflow-modes.md` alinhados ao Level 0 (review nao cobra secoes ausentes por design)
- `templates/implementation-plan.md`: nota condicional sobre quais secoes omitir

## 1.3.0 — 2026-05-22

- Model tiers abstratos (`fast`, `standard`, `high`) para subagents
- Nova referencia `references/model-tier-policy.md`: defaults por role, gatilhos de risco, escalonamento e mapeamento Cursor/Claude/Codex
- `Subagent Launch Spec` exige coluna `model_tier` em planos paralelizaveis
- Coordinator resolve tier em launch e registra modelo/fallback no `Wave Execution Log`
- Templates e checklists atualizados (`subagent-task`, `implementation-plan`, review, workflow-modes)

## 1.2.0 — 2026-05-22

- Rename marketplace e plugin para `workflow-kit`
- Skill orquestradora permanece `feature-delivery`
- Claude: `/workflow-kit:feature-delivery`
- Paths: `plugins/workflow-kit/`
- Changelog neutro, sem referencias a marcas ou projetos especificos

## 1.1.0 — 2026-05-22

- Marketplace renomeado para catalogo generico multi-plataforma
- Plugin renomeado antes de consolidar em `workflow-kit`
- Branding generico para qualquer workflow/projeto
- Licenca MIT no plugin

## 1.0.0 — 2026-05-22

- Marketplace multi-plataforma: Cursor, Claude Code e Codex
- Plugin inicial com feature-delivery e skills auxiliares
- Waves, launch spec e Integration Coordinator
