---
name: openspec-workflow
description: Skill de governança SDLC com OpenSpec para desenvolvimento guiado por especificação (Spec-Driven Development). Use quando precisar planejar mudanças, executar opsx-propose, estruturar proposal.md, design.md e tasks.md, validar conformidade com openspec validate --strict e gerenciar o ciclo de vida de mudanças.
license: MIT
metadata:
  author: local
  version: "1.1"
---

# Skill — OpenSpec Workflow (SDLC)

Este skill define o padrão operacional do **OpenSpec** como framework obrigatório de especificação no SDLC (Software Development Life Cycle) do projeto.

> **Comandos vendorizados:** as operações abaixo são executadas pelas skills `openspec-*` e prompts `/opsx-*` entregues pelo APM (`/opsx-propose`, `/opsx-apply`, `/opsx-archive`…). Este skill acrescenta apenas o que é específico do projeto: a integração com o gate de fase do harness e as 5 fases do `tasks.md`.

---

## 🎯 Objetivo e Princípios

O OpenSpec estabelece o desenvolvimento guiado por especificação (*Spec-Driven Development*), garantindo que:
1. **Nenhum código é escrito sem especificação prévia.**
2. **Mudanças são atômicas, rastreáveis e versionadas em `openspec/changes/<change-name>/`.**
3. **O ciclo de vida da mudança é validado mecanicamente via CLI antes e depois da implementação.**
4. **Alinhamento com o Harness Gate**: O estado da mudança é sincronizado com o CLI de fases (`scripts/harness/phase_cli.py`).

---

## 📂 Estrutura de uma Change OpenSpec

Toda proposta de mudança reside em `openspec/changes/<change-name>/` e contém 4 artefatos canônicos:

```
openspec/changes/<change-name>/
├── .openspec.yaml    ← Metadados da change (schema, data, flags)
├── proposal.md       ← Motivação, escopo, capacidades e impacto
├── design.md         ← Decisões de arquitetura, contratos e alternativas
└── tasks.md          ← Checklist determinístico organizado por fases
```

---

## 🚀 Operações do Ciclo de Vida (SDLC)

### 1. `opsx-propose` (Proposição de Mudança)

Objetivo: Criar e validar os artefatos de planejamento sem tocar em código de produção.

#### Passo a Passo:
1. **Definir nome da change**: Formato estrito em kebab-case (ex.: `adicionar-operacao-modulo`, `implementar-funcao-logaritmo`).
2. **Definir fase no harness**:
   ```bash
   python3 scripts/harness/phase_cli.py set proposal <change-name>
   ```
   *Nota: O hook `pre-tool-write-guard.py` garante que apenas caminhos de planejamento (`openspec/`, `spdd/`) possam ser editados.*
3. **Criar diretório**: `openspec/changes/<change-name>/`.
4. **Criar `.openspec.yaml`**:
   ```yaml
   schema: spec-driven
   created: YYYY-MM-DD
   skip_specs: false # ou true se for documentação/tooling pura
   ```
5. **Criar `proposal.md`**:
   - `## Why`: Por que a mudança é necessária?
   - `## What Changes`: O que muda especificamente?
   - `## Capabilities`: Novas capacidades (`### New Capabilities`) e modificadas (`### Modified Capabilities`).
   - `## Impact`: Dependências, arquivos afetados, risco.
6. **Criar `design.md`**:
   - `## Context`: Estado atual do sistema.
   - `## Architecture & Design Decisions`: Decisões técnicas (ex.: estruturas de dados, interfaces entre módulos, tratamento de erro).
   - `## Trade-offs & Alternatives Considered`: Alternativas avaliadas.
7. **Criar `tasks.md`**:
   Checklist hierárquico estruturado pelas fases:
   - `## 1. Fase 1 - Propose (OpenSpec)`
   - `## 2. Fase 2 - Analysis (OpenSPDD)`
   - `## 3. Fase 3 - Canvas (OpenSPDD REASONS)`
   - `## 4. Fase 4 - Generate (Implementação)`
   - `## 5. Fase 5 - Review & Docs (Validação)`
8. **Validar a Change**:
   ```bash
   openspec validate <change-name> --strict
   ```
9. **Fidelidade ao SPDD (`spdd-analysis` e `spdd-reasons-canvas`)**:
   Antes de gerar a análise estratégica e o REASONS Canvas na fase `proposal`, leia integralmente o `SKILL.md` correspondente de cada skill (`spdd-analysis` e `spdd-reasons-canvas`) para preservar sua estrutura canônica — incluindo a preservação verbatim do requisito original na análise e as 7 seções oficiais do Canvas (`Requirements`, `Entities` com `mermaid classDiagram`, `Approach`, `Structure`, `Operations`, `Norms`, `Safeguards`), sem improvisar acrônimos alternativos.
10. **Etapa com skill se invoca, não se imita**:
    Cada etapa do fluxo que tem skill (por exemplo, `spdd-analysis`, `spdd-reasons-canvas`, `spdd-generate`, `spdd-sync` e `skill-retrospective`) começa pela invocação dele, mesmo quando a sessão principal faz o papel do planner ou do coder. Sem a ferramenta de skills, leia o `SKILL.md` inteiro e siga-o: isso não é imitar. Escrever o artefato de memória produz um arquivo parecido, que passa no `openspec validate` e só um humano atento percebe. Antes de declarar `apply`, confira cada canvas novo:
    - nome no formato `<ticket>-<AAAAMMDDHHmm>-[<Tipo>]-<descrição>.md`;
    - as 7 seções, na ordem;
    - `Entities` com bloco `mermaid` iniciado por `classDiagram`, não uma lista.

    Se o projeto tem suíte de testes e ainda não faz essa conferência, inclua uma task para criar o teste na fase `apply`. Nunca escreva o teste na fase `proposal`.

---

### 2. `opsx-apply` (Acompanhamento e Conclusão)

Objetivo: Validar que todas as tarefas foram cumpridas pelo agente de código e que a mudança está pronta para archive.

#### Passo a Passo:
1. O agente de implementação marca as tarefas concluídas em `tasks.md`:
   ```markdown
   - [x] 1.1 Criar proposta OpenSpec
   - [x] 2.1 Concluir análise SPDD
   - [x] 3.1 Gerar REASONS Canvas
   - [x] 4.1 Implementar as Operations do canvas
   - [x] 4.2 Rodar o build do projeto
   - [x] 4.3 Passar nos sensores do projeto (comando em harness.config.json)
   ```
2. Executar validação final:
   ```bash
   openspec validate <change-name> --strict
   ```
3. **Verificação pela sessão principal quando o reviewer não tiver shell**:
   Se o subagente `sdlc-reviewer` operar em modo somente-leitura sem acesso a terminal/shell, a sessão principal deve executar explicitamente o `sensors_command` do `harness.config.json`, `openspec validate <change-name> --strict` e `git status --porcelain` (registrando os resultados reais) antes de aprovar o commit ou merge.

---

### 3. `opsx-archive` (Opcional - Arquivamento)

Quando a change é finalizada e mergeada:
```bash
openspec archive <change-name>
```

Depois do merge, rode a **retrospectiva de skills** (skill `skill-retrospective`): decida se algum
skill conhecido precisa de atualização ou se um skill novo deve nascer, e registre a decisão.

---

## 🛡️ Regras de Ouro OpenSpec

1. **Nunca pule `openspec validate <change-name> --strict`**. Se a validação falhar, o plano é inválido.
2. **Kebab-case obrigatório**: Sempre use nomes em minúsculas com hífen.
3. **Tarefas atômicas**: Cada item em `tasks.md` deve ser verificável com sim/não.
4. **Zero código na proposal**: Não edite `src/` ou `docs/` durante a fase `proposal`.

## Depois do `openspec archive` de uma capability nova

Quando `openspec archive` cria uma spec principal nova (capability que não existia antes),
ele escreve um `## Purpose` provisório: `TBD - created by archiving change <change>. Update
Purpose after archive.`. Esse texto reprova `openspec validate --specs --strict` com o aviso
"Purpose section is still a placeholder". Troque-o por uma frase real do que a capability
faz, editando a spec principal diretamente — um `## Purpose` dentro de uma change/delta só é
lido quando a capability nasce, então não serve para corrigir isso depois.

## Requisitos curtos

Mantenha cada `### Requirement:` abaixo de 500 caracteres. `openspec validate --strict` avisa
("Requirement text is very long") quando um requisito mistura a regra geral com exemplos e
casos de borda no mesmo parágrafo. Em vez de um requisito longo, separe: a regra geral num
`### Requirement:`, e cada exemplo ou caso de borda num `#### Scenario:` dentro dele, ou num
segundo `### Requirement:` quando o caso de borda for, na prática, outra regra (por exemplo,
"qual rótulo alimenta este campo" separado de "o campo sempre existe e nunca é undefined").

## Armadilhas que só `openspec validate --specs --strict` pega

A validação da change (`openspec validate <change> --strict`) passa e a das specs principais reprova.
Rode `openspec validate --specs --strict` depois do `archive` e antes do PR:

- **Purpose "TBD"**: o `openspec archive` de uma capability nova deixa o `## Purpose` como
  `TBD - created by archiving change ...`, sem avisar. Troque-o na spec principal (veja a seção
  "Depois do `openspec archive` de uma capability nova").
- **Requisito com mais de 500 caracteres**: a checagem conta o texto do requisito **antes do bloco
  `gherkin`** (o parágrafo normativo). Na validação da change o mesmo requisito passa. Antes de arquivar,
  confira o tamanho desse parágrafo e mova exemplos e casos de borda para `#### Scenario:` ou para outro
  requisito (veja "Requisitos curtos"). Corrigir depois do `archive` exige editar a spec principal.

## Cenários Gherkin nas specs

Cada `### Requirement:` novo ou modificado (`ADDED`/`MODIFIED`) traz **um** bloco cercado
```` ```gherkin ````, em português, para a intenção ficar testável e legível por máquina.

- **Posição**: depois do parágrafo normativo (`SHALL`/`MUST`) e antes do primeiro `#### Scenario:`.
- **Conteúdo**: ao menos um `Cenário: <título>` com `Dado`, `Quando` e `Então`, nessa ordem, um passo por
  linha. `E` e `Mas` continuam o passo anterior; linhas vazias e comentários `#` são aceitos. `Então` leva
  acento (`Entao` reprova).
- **Rastro**: o título do `Cenário:` repete o de um `#### Scenario:` do mesmo requisito.
- **Convivência**: os `#### Scenario:` com `WHEN`/`THEN` permanecem em todo requisito; `openspec validate
  --strict` passa com os dois. Requisitos em `REMOVED` não levam bloco.

Exemplo:

````
### Requirement: Exemplo
O sistema SHALL fazer algo.

```gherkin
Cenário: Caso feliz
  Dado um estado inicial
  E uma condição extra
  Quando a ação acontece
  Então o resultado é observado
```

#### Scenario: Caso feliz
- **WHEN** a ação acontece
- **THEN** o resultado é observado
````

## Roteiro manual e spec devem bater com o código

Roteiros de verificação manual, README e specs descrevem comportamento: confira-os contra o
código antes de arquivar. Um roteiro dizia "abre em nova aba" e o código não definia o alvo do
link; o revisor achou a divergência. Ao fechar a change, reconcilie o canvas, a spec e o
roteiro com o que foi implementado (nomes, ordens de decisão, textos).
