---
name: rust-servico-http
description: Use ao criar ou revisar um serviço em Rust (API HTTP, ferramenta local) com Cargo. Cobre como fixar a versão da toolchain, o que commitar, o que rodar no CI e o que conferir nas fontes oficiais antes de escolher bibliotecas.
license: MIT
metadata:
  author: Emiliano Barbosa
  version: "1.0"
---

# Skill — Serviço em Rust

Regras tiradas da documentação oficial, lida em 2026-12-27. A versão estável muda a cada ciclo:
confira em <https://blog.rust-lang.org/releases/> antes de fixar uma.

## Toolchain

- `rust-toolchain.toml` na raiz do crate ou do repositório, com a seção `[toolchain]`:

  ```toml
  [toolchain]
  channel = "<major.minor.patch>"
  components = ["rustfmt", "clippy"]
  profile = "minimal"
  ```

- `rust-version` em `[package]` declara a versão mínima: só número, sem operador nem sufixo.
- Fontes: <https://rust-lang.github.io/rustup/overrides.html> e
  <https://doc.rust-lang.org/cargo/reference/rust-version.html>.

## O que commitar

`Cargo.toml` e `Cargo.lock`. Na dúvida, o guia do Cargo manda commitar o lock:
<https://doc.rust-lang.org/cargo/guide/cargo-toml-vs-cargo-lock.html>.

## CI e sensores

```bash
cargo fmt --check
cargo clippy --all-targets -- -D warnings
cargo test
```

Rode o Clippy com a mesma toolchain que compila, e trate aviso como erro:
<https://doc.rust-lang.org/clippy/continuous_integration/index.html>.

## Bibliotecas

A escolha é do projeto e vai num ADR. Antes de adotar, confira na documentação do próprio crate:
versão atual, `rust-version` exigida, licença e data do último release. Não escreva versão de memória.

## Toolchain e imagem de contêiner

- A imagem oficial `rust` pode estar atrás da versão estável. Confira que a tag existe no registro
  antes de fixar o `channel`.
- Se a imagem já é da versão certa, não copie o `rust-toolchain.toml` para o build: o `rustup` pode
  tentar baixar componentes (inferência, não testado).
- No Windows, logo depois de instalar o `rustup`, o `cargo` pode não estar no `PATH` de terminais e
  hooks já abertos; ele fica em `%USERPROFILE%\.cargo\bin`.

## Cuidados ao receber dados

Observados em um serviço com axum, serde e time; confira na versão que você usar.

- O leitor RFC 3339 do `time` aceita separador diferente de `T` entre data e hora. Se o contrato
  exige `T`, confira à parte.
- O `serde` aceita uma lista no lugar de uma struct, mesmo com `deny_unknown_fields`.
- O extrator JSON do axum aceita também `application/*+json`.
- Limite o corpo por rota (`DefaultBodyLimit`) e converta a recusa para o formato de erro da API.

## Não coberto

Escolha de framework HTTP e de driver de banco: este skill não recomenda nenhum.
