<div align="center">

# apm

### 面向开发代理的版本化 Lean Inception、Harness 与 SDLC

[🇧🇷 Português](./README.md) | [🇺🇸 English](./README-en.md) | 🇨🇳 简体中文

[![Release](https://img.shields.io/github/v/release/emilianoeloi/apm)](https://github.com/emilianoeloi/apm/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![欢迎贡献](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

</div>

---

## 什么是 APM？

APM（Agent Package Manager）是一个公开、与技术栈无关的软件包，包含技能、代理和钩子。它为 Claude Code 和 GitHub Copilot 提供 **Lean Inception**、项目 **Harness** 和可验证的 **软件开发生命周期（SDLC）**。可按版本安装到使用 iOS、Rust、JavaScript、Go 或其他技术栈的项目中。

SDLC 将规格要求与 Gherkin 场景及验收测试关联起来。传感器会检查场景，审查代理会检查每个场景是否有对应测试。

## 截图

暂无图片（sem imagem）：APM 是由技能、代理和钩子组成的软件包，没有自己的可视化界面。

## 如何运行

使用以下命令安装已声明的 APM 版本：

```bash
apm install --target claude,copilot
```

运行命令前，请在使用方项目的 `apm.yml` 中设置所需版本：

```yaml
dependencies:
  apm:
    - emilianoeloi/apm#v2.5.0
```

依赖：`apm` CLI 和 Python 3。规格工作流需要 OpenSpec CLI 1 或更高版本。钩子是可执行代码；批准并安装软件包前，请先检查相关脚本。

## 如何使用

工作流包含三个部分：

1. **Lean Inception**：梳理产品想法和范围。
2. **Harness**：准备项目指南、配置和传感器。
3. **SDLC**：规划、实现、审查并按需审计每项变更。

主会话按顺序调用各代理；代理之间不会互相调用。

| 代理 | 职责 |
|---|---|
| `sdlc-planner` | 创建 OpenSpec 提案、分析和 REASONS Canvas；不编写代码。 |
| `sdlc-coder` | 根据已批准的 Canvas 实现功能，并运行已配置的传感器。 |
| `sdlc-reviewer` | 以只读方式检查实现和测试，并给出审查结论。 |
| `sdlc-auditor` | 以只读方式回答问题并审计合规性、架构和安全性。 |

APM 还包括 OpenSpec 和 OpenSPDD 技能、提示词、阶段门和可配置钩子。证据及已知限制请参阅[手动测试指南](docs/roteiro-de-teste.md)。

## 注意事项与迁移

- 钩子是可执行代码。运行 `apm approve` 前请先检查它们。
- Reviewer 和 auditor 被指示并配置为只读；审查结束后请检查 `git status`。
- 尚未在真实 Copilot 会话中验证四个代理的加载情况。已知限制和现有证据记录在[测试指南](docs/roteiro-de-teste.md)中。
- 使用上一代软件包的用户请阅读[迁移指南](docs/migracao.md)。

## 贡献与支持

欢迎贡献。提交 pull request 前，请阅读[贡献指南](CONTRIBUTING.md)。安全问题请按照[安全政策](SECURITY.md)中的说明私下报告。社区规范见[行为准则](CODE_OF_CONDUCT.md)。

版本历史见 [CHANGELOG.md](CHANGELOG.md)。发布流程见 [docs/releases.md](docs/releases.md)，开发记录见 [docs/historico.md](docs/historico.md)。

## 许可证

APM 采用 [MIT 许可证](LICENSE)发布。
