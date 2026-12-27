---
name: sqlite-app-local
description: Use ao guardar dados de uma aplicação local em SQLite, inclusive num volume de contêiner. Cobre quando usar, PRAGMAs a declarar em cada conexão, WAL, tabelas STRICT, versão do esquema, backup e o que conferir nos testes.
license: MIT
metadata:
  author: Emiliano Barbosa
  version: "1.0"
---

# Skill — SQLite em aplicação local

Regras tiradas de <https://www.sqlite.org>, lidas em 2026-12-27.

## Quando usar

Dado local, poucos escritores ao mesmo tempo, bem abaixo de um terabyte. Há um só escritor por vez.
Muitas máquinas acessando o mesmo arquivo, ou muita escrita concorrente, pedem banco cliente-servidor.
Fonte: <https://www.sqlite.org/whentouse.html>.

## Conexão

```sql
PRAGMA journal_mode = WAL;      -- persiste no arquivo
PRAGMA foreign_keys = ON;       -- desligado por padrão; não tem efeito dentro de transação
PRAGMA busy_timeout = 5000;     -- milissegundos; o valor é escolha do projeto
```

`synchronous = NORMAL` em WAL deixa de sincronizar o WAL a cada commit: troca durabilidade por
velocidade. Mantenha `FULL` se perder o último commit numa queda de energia for inaceitável.
Fonte: <https://www.sqlite.org/pragma.html>.

## WAL

- Todos os processos precisam estar na mesma máquina. WAL não funciona em sistema de arquivos de rede.
- Os arquivos `-wal` e `-shm` fazem parte do banco: copie, mova e monte a **pasta**, não só o `.db`.
- Há um defeito de reinício do WAL entre 3.7.0 e 3.51.2, com duas ou mais conexões escrevendo ou
  fazendo checkpoint. Use 3.51.3 ou mais nova, ou 3.44.6 / 3.50.7. Confira a versão que a biblioteca
  empacota.
- Fonte: <https://www.sqlite.org/wal.html>.

## Esquema

- `CREATE TABLE ... ) STRICT;` (3.37.0 ou mais nova) recusa tipo errado. Tipos: `INT`, `INTEGER`,
  `REAL`, `TEXT`, `BLOB`, `ANY`. Fonte: <https://www.sqlite.org/stricttables.html>.
- `PRAGMA user_version` guarda a versão do esquema, para as migrações.

## Backup

Com o banco em uso, use a API de backup, `VACUUM INTO` ou `sqlite3_rsync`. Copiar o arquivo faz os
escritores esperarem e pode corromper a cópia numa queda. Fonte: <https://www.sqlite.org/backup.html>.

## Testes que valem a pena

- O dado continua depois de reabrir o banco, e depois de recriar o contêiner.
- Uma violação de chave estrangeira falha.
- A chave de idempotência é uma restrição `UNIQUE`, não só uma checagem no código.

## Durabilidade e idempotência

- Declare `PRAGMA synchronous = FULL;` junto dos outros PRAGMAs quando o último commit não puder se
  perder; não conte com o padrão.
- Ao tratar "já existe", distinga o código estendido de `UNIQUE` do de `PRIMARY KEY`: só o da chave
  de idempotência é repetição; o outro é erro.
- O teste de chave estrangeira só se aplica a esquema que tenha uma.
