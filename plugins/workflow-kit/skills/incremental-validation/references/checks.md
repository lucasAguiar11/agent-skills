# Execução e medição local

Use Python 3.10+ e defina `runner` com o caminho absoluto de `scripts/run_checks.py` desta skill. Execute na raiz do projeto. Confira os scripts e o ambiente antes de passar comandos. Use apenas comandos autorizados, não interativos, sem segredos nos argumentos.

```sh
python3 "$runner" --jobs 2 -- lint pnpm check:changed ::: tipos pnpm check:types
```

Separe os comandos por `:::` e dê a cada um um nome curto e único. O padrão é sequencial. Use dois processos somente para comandos independentes. A saída dos filhos vai diretamente ao terminal e pode se intercalar. O executor espera ambos e devolve o primeiro erro na ordem declarada. Não divida operações que dependem umas das outras.

O resumo no stderr indica tempo de parede, duração e código de saída por comando executado, falhas e reuso. Para medir outras fases executáveis, escolha rótulos como `exploracao` ou `build`. O tempo total inclui a preparação do cache. Não some tempos sobrepostos. Use as métricas do host para tokens, agentes e tempo de raciocínio. Não há telemetria externa.

## Verificação em segundo plano

Use para comandos demorados e independentes, com entradas locais conhecidas. A sessão do host controla o processo. Não use processos soltos, loops de polling ou serviços permanentes. No Codex, inicie com uma espera inicial curta, guarde o ID retornado e faça trabalho independente. Se a execução já terminou, use a saída recebida. Caso contrário, aguarde pela sessão antes de concluir.

Crie um diretório privado temporário fora das entradas e reserve um caminho novo por execução. Exemplo para uma checagem TypeScript com dependências instaladas e estáveis. Inclua quaisquer outras configurações ou fontes relevantes. Use caminhos absolutos para o executor e o recibo ao trocar de sessão.

```sh
python3 "$runner" --guard "$receipt" --input src --input package.json --input tsconfig.json --input pnpm-lock.yaml -- types pnpm check:types
```

Após obter a saída e o status do processo original, compare novamente no mesmo projeto com os mesmos argumentos, trocando apenas a opção.

```sh
python3 "$runner" --verify "$receipt" --input src --input package.json --input tsconfig.json --input pnpm-lock.yaml -- types pnpm check:types
```

- O recibo só é emitido após sucesso e igualdade das entradas antes e depois. A comparação considera também os executáveis, argumentos e ambiente, exceto o identificador transitório CODEX_TOOL_CALL_ID. A opção `--verify` apenas compara, sem executar o comando.
- Status 75 com evidência ausente, indisponível ou desatualizada exige nova validação. Falhas dos comandos preservam o código original. Não aceite um recibo sem conferir a saída original e a cobertura. Remova os recibos ao encerrar a tarefa.
- Os limites do cache abaixo também valem para os recibos. A comparação por amostragem não monitora cada escrita. Não altere deliberadamente as entradas durante a execução. Preserve as verificações finais em diff congelado.

## Cache opcional por tarefa

Use somente para comandos determinísticos com entradas conhecidas. Crie um diretório privado temporário fora do projeto e escolha um arquivo exclusivo por grupo de comandos. Reutilize esse mesmo caminho durante a tarefa. Exemplo para um verificador Python local que depende apenas dos caminhos indicados e da biblioteca padrão:

```sh
evidence=$(mktemp -d)
python3 "$runner" --cache "$evidence/schema" --input scripts/check_schema.py --input schemas -- schema python3 -I -S scripts/check_schema.py schemas
```

A chave considera comandos, diretório atual, ambiente do processo, plataforma, runtime, executáveis e conteúdo e metadados das entradas declaradas, incluindo novos arquivos em diretórios. Só o resumo hash de um grupo aprovado e estável é salvo. Entradas ausentes ou links simbólicos nas árvores desativam o reuso. Mudanças de ambiente podem gerar uma nova execução. Não use o mesmo arquivo em processos concorrentes.

Inclua configurações, dependências reais e geradores relevantes. Se as entradas forem caras de enumerar ou dependerem de Git, rede, relógio, banco ou estado externo, omita o cache. Nunca armazene resultados de testes que aceitam seleção vazia. Um acerto reaproveita o status anterior, sem reproduzir logs ou comprovar cobertura. Preserve a evidência original. Para validação final use `--fresh` com as mesmas opções para remover a evidência anterior e executar sem salvar. Descarte os arquivos privados da tarefa ao terminar.
