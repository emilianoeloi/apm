<div align="center">

# apm

### Versioned Lean Inception, Harness, and SDLC for development agents

[🇧🇷 Português](./README.md) | 🇺🇸 English | [🇨🇳 简体中文](./README-zh.md)

[![Release](https://img.shields.io/github/v/release/emilianoeloi/apm)](https://github.com/emilianoeloi/apm/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Contributions welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

</div>

---

## What is APM?

APM (Agent Package Manager) is a public, stack-neutral package of skills, agents, and hooks. It brings together **Lean Inception**, a project **Harness**, and a verifiable **software development lifecycle (SDLC)** for Claude Code and GitHub Copilot. Install it by version in projects using iOS, Rust, JavaScript, Go, or other stacks.

The SDLC links specification requirements to Gherkin scenarios and acceptance tests. A sensor checks the scenarios, and the reviewer checks that each scenario has a corresponding test.

## Screenshot

No screenshot (sem imagem): APM is a package of skills, agents, and hooks and has no visual interface of its own.

## How to run

Install the declared APM version with:

```bash
apm install --target claude,copilot
```

Set the desired version in the consuming project's `apm.yml` before running that command:

```yaml
dependencies:
  apm:
    - emilianoeloi/apm#v2.5.0
```

Requirements: the `apm` CLI and Python 3. OpenSpec CLI version 1 or newer is required for the specification workflow. Hooks are executable code; review their scripts before approving and installing the package.

## How to use

The workflow has three blocks:

1. **Lean Inception** shapes the product idea and its scope.
2. **Harness** prepares project guidance, configuration, and sensors.
3. **SDLC** plans, implements, reviews, and optionally audits each change.

The main session dispatches each agent in sequence; agents do not call one another.

| Agent | Role |
|---|---|
| `sdlc-planner` | Creates an OpenSpec proposal, analysis, and REASONS Canvas; does not write code. |
| `sdlc-coder` | Implements from the approved canvas and runs the configured sensors. |
| `sdlc-reviewer` | Checks implementation and tests in read-only mode and reports a verdict. |
| `sdlc-auditor` | Answers questions and audits compliance, architecture, and security in read-only mode. |

APM also includes OpenSpec and OpenSPDD skills, prompts, phase gates, and configurable hooks. See the [manual test walkthrough](docs/roteiro-de-teste.md) for evidence and known limitations.

## Warnings and migration

- Hooks are executable code. Review them before running `apm approve`.
- The reviewer and auditor are instructed and configured as read-only; check `git status` after a review.
- Loading the four agents in a real Copilot session has not been verified. Known limits and evidence are documented in the [test walkthrough](docs/roteiro-de-teste.md).
- Users of the previous package line should read the [migration guide](docs/migracao.md).

## Contributing and support

Contributions are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request. Report security issues privately using the instructions in [SECURITY.md](SECURITY.md). Community expectations are in [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

For version history, see [CHANGELOG.md](CHANGELOG.md). The release workflow is documented in [docs/releases.md](docs/releases.md), and development notes are in [docs/historico.md](docs/historico.md).

## License

APM is distributed under the [MIT License](LICENSE).
