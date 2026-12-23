---
name: incremental-validation
description: Use durante implementação, correção de bugs ou refatoração para escolher diagnósticos e testes por risco, investigar falhas e medir verificações locais antes da validação final.
---

# Validação incremental

Execute no próprio fluxo de trabalho. Não crie plano, agente ou relatório extra para aplicar esta skill.

## Antes de editar

1. Confira instruções locais, estado inicial do diff e escopo autorizado. Identifique a mudança esperada e uma forma observável de detectar regressão. Preserve o baseline exigido pelo preset.
2. Reutilize a evidência disponível. Para estrutura use a ferramenta de grafo indicada pelo projeto. Para referências de símbolos prefira LSP ou Serena, para literais use busca textual e para conceitos use busca semântica se necessário. Se o índice estiver incompleto, confira o trecho na fonte. Amplie a leitura só para resolver uma dúvida concreta.
3. Confira comandos reais nos scripts do projeto e na CI, incluindo pré-requisitos e efeitos externos. Identifique se o seletor compara com HEAD, uma base da branch ou apenas arquivos no disco. Inclua mudanças já commitadas e arquivos novos quando fizerem parte da tarefa.

## Após um conjunto coerente de edições

- Consulte diagnósticos dos arquivos editados se o servidor da linguagem estiver disponível e atualizado. Sem diagnósticos confiáveis, use compilação ou checagem de tipos do projeto. Execute o lint aplicável e um teste que exercite o comportamento afetado. Para documentação, valide exemplos, referências e formato.
- Se houver lint e tipos agregados, execute o agregado uma vez. Verifique separadamente a cobertura de comportamento. Se a seleção relacionada vier vazia, escolha um teste explícito ou informe a lacuna. Se alcançar quase toda a suíte, rode um caso representativo durante a iteração e reserve a abrangência necessária para a etapa final.
- Ao excluir ou mover arquivos, alterar geradores, configuração ou código compartilhado, confira também os consumidores que o filtro por arquivo pode omitir. Para APIs compare tipos, campos ausentes, nulos e erros nos dois lados. Para dinheiro verifique arredondamento, totais e reprocessamento conforme o contrato.
- Confira destinos de banco, filas e cache antes de rodar testes que inicializam serviços, inclusive unitários. Use fixtures isoladas. Se o ambiente impedir a execução, continue as verificações independentes e identifique a pendência.
- Na falha, localize a primeira divergência, compare com o baseline e reproduza no menor cenário. Corrija a causa, repita o teste e amplie conforme o impacto. Uma execução interrompida continua sem resultado conclusivo.

## Evidência

Registre no handoff existente o escopo, comando sem segredos, resultado, contagens disponíveis e lacunas. Invalide evidência afetada por alterações posteriores. Preserve os gates de revisão e a suíte ou build final do preset sobre o diff congelado.

Para medir duração quando útil, execute `python3 <diretório desta skill>/scripts/time_check.py -- <comando> [argumentos]` no diretório do projeto. O utilitário repassa a saída do processo e escreve apenas duração e status próprios no stderr. Não use credenciais em argumentos. Sem Python, use o tempo informado pelo host. Só compare execuções equivalentes e só reporte tokens ou cache quando medidos.

## Exemplo com pnpm

Se os scripts locais confirmarem que `pnpm check:fast` agrega lint e tipos, rode-o seguido de um teste específico ou `pnpm test:related`. Confira o número de testes e a base usada. Antes de `pnpm check:full`, confira se inclui integração, build ou ações externas. Adapte aos comandos do repositório.
