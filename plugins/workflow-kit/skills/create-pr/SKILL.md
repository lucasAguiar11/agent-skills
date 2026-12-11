---
name: create-pr
description: Abre ou atualiza o pull request da branch atual com título Conventional Commits e corpo em português escrito para o revisor. Mostra o PR planejado e aguarda aprovação antes de criar ou editar. Use ao abrir PR, atualizar título ou corpo, ou preparar a branch para revisão.
---

# Create PR

Adaptado de `pr-writer` ([getsentry/skills](https://github.com/getsentry/skills), Apache-2.0). Mudanças: português, tipo `refactor`, PR pronto para revisão em vez de rascunho, aprovação antes de criar ou editar.

O corpo é uma nota para o revisor. Não é changelog, template, log de validação nem lista de arquivos.

**IMPORTANTE:**
- Título e corpo em **português**
- **Mostrar o PR planejado e aguardar aprovação antes de criar ou editar**
- Esta skill não commita. Mudança da feature sem commit → parar e usar a skill `commit`
- Sem `Co-Authored-By`. Rodapé exigido pelo host (ex.: linha de atribuição) vai no fim do corpo; nada além disso

## 1. Inspecionar

Requer `gh` autenticado.

```bash
git branch --show-current
git status --porcelain
gh pr view --json number,title,body,url,baseRefName,headRefName,isDraft
gh repo view --json defaultBranchRef
```

- `gh pr view` dizendo que não há PR → criação. Erro de autenticação ou rede → parar; não é "sem PR".
- Base: a do PR existente; senão a regra do repositório (`AGENTS.md`/`CLAUDE.md`, ex.: PR para `staging`); senão a branch padrão.
- Na branch base ou padrão → parar e pedir uma branch de trabalho.
- Branch sem push ou com commits locais à frente do remoto → o push entra no PR planejado.

Com `BASE` definido, ler a branch inteira, não só o último commit nem o corpo antigo:

```bash
git fetch origin "$BASE"
git log "origin/$BASE"..HEAD --oneline
git diff "origin/$BASE"...HEAD
```

Se existir `.github/pull_request_template.md` (ou pasta `PULL_REQUEST_TEMPLATE/`), seguir o template e trocar placeholder por conteúdo real ou `N/A`.

## 2. Título

`<tipo>(<escopo>): <assunto>` ou `<tipo>: <assunto>`. Português, imperativo, sem ponto final, até 72 caracteres.

Tipos: `feat`, `fix`, `refactor`, `perf`, `docs`, `test`, `build`, `ci`, `chore`, `style`, `revert`.

- Descrever a mudança dominante da branch inteira, com o tipo e o escopo mais estreitos que continuem verdadeiros.
- Branch com um commit só → o título costuma ser o do commit.
- `!` só quando quebra contrato externo; o corpo explica a superfície afetada.
- Evitar assunto vago: "atualizar", "ajustes", "melhorias", "corrigir coisas", "endereçar review".
- Manter o título existente só se ainda descrever o diff inteiro.

## 3. Corpo

Escolher a menor forma útil:

| Mudança | Incluir |
|--------|---------|
| Pequena ou óbvia | Um parágrafo curto, sem títulos. |
| Feature, correção ou refatoração | O comportamento que mudou e o efeito; causa, o que não mudou ou abordagem não óbvia quando ajudar. |
| Contrato ou breaking change | API, schema, payload, config, permissão, storage ou CLI afetados; compatibilidade e migração. |
| Operação, visual ou fluxo | Efeito para usuário ou operador, impacto medido, modos de falha. |
| Ampla, gerada ou transversal | O princípio que organiza, por que precisa ser ampla e por onde começar a revisão. |

Padrão:

```markdown
<O que mudou e qual o efeito.>

<Por que a abordagem, o risco, a migração ou o foco de revisão importam, se não for óbvio.>
```

Ao atualizar depois de review, descrever o PR como está agora, sem narrar a sequência de revisões.

Ajudas ao revisor, só quando poupam trabalho de reconstrução:

- antes/depois compacto ou exemplo de interface para contrato que mudou;
- diagrama Mermaid pequeno para fluxo assíncrono ou transição de estado;
- screenshot quando existir evidência visual;
- nota de rollout, compatibilidade, risco ou ordem de revisão.

Apresentar cada ajuda com uma frase dizendo o que o revisor deve notar.

### Limites

- Sem seções padrão `Resumo`, `Mudanças` ou `Test plan`.
- Validação de rotina fica de fora, a menos que mude a avaliação de risco ou explique cobertura de regressão relevante. Em docs, skills, texto ou config, omitir.
- Não colar comandos, logs de CI, saída de validação, log de commits, placeholders nem lista exaustiva de arquivos.
- Nunca incluir nome de cliente ou organização, e-mail, conteúdo de ticket de suporte, segredo ou dado pessoal.
- Caminho só relativo ao repositório; nunca caminho absoluto da máquina local.
- Issue só quando confirmada pelo usuário, branch, commits, discussão do PR ou tracker. `Fixes <issue>` fecha; `Refs <issue>` só vincula.
- Ao atualizar, nunca remover imagem do corpo existente.

## 4. Aprovação

Antes de qualquer escrita no remoto, mostrar:

```text
## PR planejado

Ação: criar | atualizar #<N>
Base: <base> ← <branch>
Push antes: sim | não

Título: <título>

Corpo:
<corpo>

Posso abrir?
```

Aguardar aprovação. Ajuste pedido → mostrar de novo.

## 5. Criar ou atualizar

Gravar o corpo num arquivo temporário (`mktemp`) e passar por arquivo, nunca por stdin.

Logo antes de criar, repetir `gh pr view` para confirmar que o PR ainda não existe.

```bash
git push -u origin "$(git branch --show-current)"   # se o plano disse "Push antes: sim"
gh pr create --base "$BASE" --title '<título>' --body-file "$BODY"
```

Rascunho só se o usuário pedir (`--draft`).

Atualizar com `gh api` (o `gh pr edit` falha em alguns repositórios):

```bash
gh api -X PATCH "repos/{owner}/{repo}/pulls/<N>" \
  -f title='<título>' \
  -F body=@"$BODY"
```

Nunca mudar o estado de rascunho de um PR existente. Reportar a URL.

Atualizar título e corpo quando commits novos mudarem escopo, abordagem, quebra de contrato, risco, migração ou o que o revisor precisa olhar. Pular commits só de typo, formatação ou renomeação.

## Exemplos

Pequena:

```markdown
O handoff do hub dizia que o bridge responde `{ items, nextCursor, hasMore }` na raiz. A resposta real vem em `{ success: true, payload: { … } }`, conferida no pod na v1.4.0. Sem a correção, quem implementar o hub procura `items` no lugar errado e recebe lista vazia.
```

Contrato que quebra:

````markdown
O log de execução passa a gravar um registro por bloco em vez de um por skill. Quem lê `findings` no topo precisa iterar `chunk.findings` em cada registro.

Antes:

```json
{"skill": "security-review", "findings": [...]}
```

Depois:

```json
{"schemaVersion": 1, "chunk": {"index": 1, "findings": [...]}}
```
````
