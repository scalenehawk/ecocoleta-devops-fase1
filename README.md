# EcoColeta - API de pontos de coleta

Projeto das Fases 1 e 2 de DevOps na Prática. A API recebe e consulta pontos de coleta seletiva. A mesma regra de negócio funciona como função Lambda (Fase 1) e como servidor HTTP em contêiner (Fase 2).

Repositório: https://github.com/scalenehawk/ecocoleta-devops-fase1

## Escopo

- `GET /pontos?material=papel`: lista os pontos, com filtro opcional por material.
- `POST /pontos`: cadastra um ponto com nome, bairro e materiais aceitos.
- Persistência planejada em Amazon DynamoDB.
- Execução planejada em AWS Lambda, exposta por API Gateway HTTP API.

O ambiente AWS não foi criado. O template CloudFormation e o script de empacotamento da Fase 1 estão prontos para revisão. A Fase 2 usa DynamoDB Local, sem credenciais ou custos AWS.

## Executar testes

Requer Python 3.13 ou superior. Não há dependências externas para executar os testes.

```bash
python -m unittest discover -s tests -v
```

## Estrutura

- `src/app.py`: validação, rotas e respostas HTTP.
- `src/repository.py`: acesso à tabela DynamoDB.
- `tests/`: casos de sucesso e erro com repositório em memória.
- `.github/workflows/ci.yml`: CI, demonstração em Compose e entrega de imagem Docker versionada após push na `main`.
- `infra/template.yaml`: recursos de API Gateway, Lambda, DynamoDB e permissões.
- `scripts/package.py`: gera o ZIP da função Lambda para publicação em S3.
- `scripts/check_package.py`: verifica a integridade e o conteúdo do pacote gerado.
- `Dockerfile`: imagem Python com usuário sem privilégio e adaptador HTTP.
- `compose.yaml`: API, DynamoDB Local e inicialização da tabela.
- `scripts/deploy_local.py`: sobe, consulta e encerra o ambiente de contêineres.
- `scripts/smoke_http.py`: demonstra cadastro e consulta reais por HTTP.
- `scripts/check_release.py`: verifica o checksum da imagem baixada do Actions.

## Demonstração da Fase 2

Requer Docker Engine com o plugin Docker Compose e Python 3.13+. Execute na raiz do repositório:

```bash
python scripts/deploy_local.py up
python scripts/smoke_http.py
python scripts/deploy_local.py status
python scripts/deploy_local.py down
```

O `up` constrói a imagem, inicia o DynamoDB Local, cria `EcoColetaPontos` e só então inicia a API. A aplicação atende em `http://127.0.0.1:8080`. O teste faz `GET /health`, `POST /pontos` e `GET /pontos?material=papel`, verificando a persistência e a filtragem. O DynamoDB Local usa memória: os dados da demonstração são descartados ao encerrar os contêineres.

## Integração e entrega contínua

1. Em push ou pull request, o job `testar` verifica sintaxe, sete testes unitários, CloudFormation e o pacote Lambda.
2. O job `demonstrar` valida Compose, constrói e sobe os contêineres, testa o fluxo HTTP e encerra o ambiente temporário.
3. Em push aprovado na `main`, o job `publicar` gera a imagem `ecocoleta-api:<SHA>`, exporta `ecocoleta-image.tar.gz` com checksum SHA-256 e disponibiliza ambos no artefato `ecocoleta-image-<SHA>` do GitHub Actions por sete dias.
4. O job `validar_entrega` baixa o artefato em outro runner, confere o checksum, carrega a imagem sem recompilar, sobe Compose com `up-image` e repete o teste HTTP. Assim, a imagem entregue é a mesma exercitada na implantação temporária.

Exemplo de uso do CD: uma alteração em `src/app.py` enviada à `main` passa por testes e demonstração. Se ambos forem aprovados, o workflow entrega automaticamente uma imagem Docker identificada pelo SHA do commit e a reimplanta em outro runner para validação. Para reproduzir, baixe o artefato do Actions, extraia os dois arquivos na raiz do repositório, execute `python scripts/check_release.py`, `docker load -i ecocoleta-image.tar.gz`, `python scripts/deploy_local.py up-image` e `python scripts/smoke_http.py`. Depois execute `python scripts/deploy_local.py down`. Os comandos funcionam em PowerShell e Bash.

O contêiner da API roda como usuário sem privilégio. `/health` fornece uma checagem de processo, e os logs do Compose são exibidos quando a demonstração falha. A entrega tem retenção de sete dias e depende do acesso ao Actions. Ainda não há observabilidade contínua, verificação de vulnerabilidades, segredos de produção nem rollback automático.

## Implantação AWS planejada na Fase 1

1. Executar os testes locais e revisar o template.
2. Criar um bucket S3 para armazenar `lambda.zip`.
3. Executar `python scripts/package.py` e enviar o artefato ao bucket.
4. Implantar `infra/template.yaml` com os parâmetros `ArtifactBucket` e `ArtifactKey`.
5. Confirmar o endpoint gerado pela pilha e testar as rotas.

Os passos 2 a 5 são planos de implantação; não foram executados neste projeto.
