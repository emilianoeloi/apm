---
name: docker-compose-local
description: Use ao subir um serviço local com Docker e Docker Compose sem expô-lo na rede. Cobre publicação só em 127.0.0.1, volume nomeado, healthcheck, imagem multi-stage, usuário sem privilégio, .dockerignore e a conferência depois de subir.
license: MIT
metadata:
  author: Emiliano Barbosa
  version: "1.0"
---

# Skill — Serviço local com Docker Compose

Regras tiradas de <https://docs.docker.com>, lidas em 2026-12-27.

## Publicar só na própria máquina

```yaml
services:
  api:
    build: .
    ports:
      - "127.0.0.1:4000:4000"
    volumes:
      - dados:/dados
    restart: unless-stopped

volumes:
  dados:
```

- Sem o IP, a porta é publicada em `0.0.0.0` e passa por cima do firewall do host.
- Em versões do Docker Engine anteriores à 28.0.0, máquinas do mesmo segmento de rede alcançam portas
  publicadas em `127.0.0.1`. Confira com `docker version`.
- Fontes: <https://docs.docker.com/engine/network/port-publishing/> e
  <https://docs.docker.com/reference/compose-file/workload-spec/>.
- Dentro do contêiner o processo costuma precisar escutar em `0.0.0.0` para a publicação funcionar.
  A restrição à máquina local fica no `ports`. (Não conferido nas páginas acima.)

## Dados

Volume nomeado no topo do arquivo. O Compose o cria se não existir, e `docker compose down` o mantém
se não receber `--volumes`. Fonte: <https://docs.docker.com/reference/compose-file/volumes/>.

## Saúde

`healthcheck` com `test`, `interval`, `timeout`, `retries` e `start_period`. Quem depende do serviço usa
`depends_on` com `condition: service_healthy`. O comando do `test` precisa existir na imagem final.

## Imagem

- Multi-stage: compila num estágio e copia só o necessário para o final.
- `USER` sem privilégio, com UID e GID explícitos. A pasta do volume precisa ser dele.
- `.dockerignore` na raiz do contexto, com artefatos de build, dados e segredos.
- Fixe a imagem base por tag e, para reprodutibilidade, por digest.
- `CMD` na forma exec (`["programa", "arg"]`) e `WORKDIR` absoluto.
- Fonte: <https://docs.docker.com/build/building/best-practices/>.

## Conferir depois de subir

```bash
docker compose up -d --build
docker compose ps
docker compose port api 4000     # esperado: 127.0.0.1:4000
docker compose down              # sem --volumes
```

Repita o `up` e confira que o dado continua. De outro aparelho na rede, o IP da máquina não pode responder.

## Cuidados com o processo e o projeto

- Sem `curl` na imagem final, dê ao próprio binário um subcomando de saúde e use-o no `healthcheck`.
- O processo do `CMD` na forma exec é o PID 1: trate o `SIGTERM`, ou o `docker stop` espera o prazo.
- Fixe `name:` no topo do Compose para o volume ser o mesmo em qualquer pasta ou clone.
- Com `USER` sem privilégio, algumas ferramentas de Node gravam um temporário ao ler a configuração
  (o `vite preview`, em `node_modules/.vite-temp`): crie a pasta e entregue a ele no build.
- Serviço que não precisa de internet: ponha-o só numa rede `internal: true` e deixe o serviço com
  quem ele fala nas duas redes. A porta publicada segue pela rede normal. Prove de dentro do contêiner
  que a saída falha.
- App no Compose e testes de aceitação na máquina: o servidor de teste usa porta própria, sem
  reaproveitar o que já responde (no Playwright, `reuseExistingServer: false`). Senão o teste passa
  contra o contêiner, com o código antigo.
- Não use `network_mode: host`: o processo que escuta em `0.0.0.0` ficaria exposto na rede.

## Não coberto

Um Dockerfile pronto por linguagem, rede entre hosts, produção e orquestração.
