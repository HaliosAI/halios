# Halios CLI and Agent Skill

[![PyPI version](https://img.shields.io/pypi/v/haliosai-cli.svg)](https://pypi.org/project/haliosai-cli/)
[![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](https://github.com/HaliosAI/halios/blob/main/LICENSE)

Use Halios to test AI agents with fresh multi-turn user simulations, inspect OpenTelemetry tool-call evidence, and gate regressions in CI. The open-source Agent Skill lets Codex, Claude Code, Cursor, and other coding agents build and maintain evaluation scenarios and checks in your repository. The `halios` CLI connects to the Halios evaluation runtime and is published on PyPI as `haliosai-cli`.

---

## Quickstart

### 1. Install the Halios skill

```bash
npx skills add HaliosAI/halios --skill halios
```

Works with coding agents and harnesses that support the open Agent Skills format.

When you first set up evals, the skill checks for the separate `haliosai-cli>=2.0.9` tool.
The CLI requires Python 3.10+. If the tool is missing or out of date, the skill explains the
installation before proceeding.

For a CLI-only setup, install the package and check its version:

```bash
uv tool install 'haliosai-cli>=2.0.9,<3'
halios --version
```

### 2. Ask your coding agent

```text
Set up evals for this agent.
```

Your coding agent inspects the project and uses Halios to create an evaluation suite, connect your agent, and run an initial evaluation.

From there, keep working through prompts:

```text
Add adversarial scenarios around refund eligibility.
```

```text
Run the eval suite and investigate what failed.
```

```text
Add this production failure as a regression scenario.
```

```text
Add a GitHub Action that blocks regressions.
```

---

## Runnable example

[Reproduce an unauthorized refund](https://github.com/HaliosAI/halios/tree/main/examples/refund-regression) with a small Python agent, a three-turn failure, a passing fix, checked-in tool and ledger reports, and a CI job. The local smoke runs with a synthetic ledger. The included Halios suite connects the same application to fresh user simulations.

## Engineering guides on GitHub

- [Reproduce a multi-turn refund policy failure](https://github.com/HaliosAI/halios/blob/main/docs/guides/multi-turn-agent-testing.md)
- [Gate AI agent regressions in GitHub Actions](https://github.com/HaliosAI/halios/blob/main/docs/guides/regression-testing-in-github-actions.md)
- [Turn an agent trace into a regression case](https://github.com/HaliosAI/halios/blob/main/docs/guides/trace-to-regression-scenario.md)

## How it works

### Build

Your coding agent creates scenarios and checks based on your agent's code, tools, policies, and expected behavior. The evaluation suite lives in `.halios/` alongside your code.

### Run

Halios runs fresh multi-turn interactions against your agent and evaluates what actually happened across the resulting traces.

### Investigate

Ask your coding agent what failed, why it failed, or which behavior changed. Halios provides the evaluation results and trace evidence it needs to investigate.

### Improve

Make a change and run the evaluation again. Use the same suite during development, in CI, and against production traces to catch regressions and expand coverage over time.

---

## What Halios is opinionated about

**Evals live with your code.**  
Scenarios and checks are stored in your repository and versioned with the application they evaluate.

**Fresh runs over static replays.**  
Halios exercises the agent again instead of treating an old transcript as the test.

**Evaluate behavior, not frameworks.**  
Use Halios with OpenAI Agents SDK, LangChain, LlamaIndex, PydanticAI, or your own agent runtime.

**Standard OpenTelemetry.**  
Your application emits standard OpenTelemetry GenAI traces rather than depending on a proprietary tracing SDK or proxy.

**One evaluation loop.**  
Use the same scenarios and checks while developing locally, gating changes in CI, and learning from production failures.

---

## Resources

- [Run your first AI agent evaluation](https://docs.halios.ai/getting-started/run-your-first-eval)
- [Test an AI agent with multi-turn simulation](https://halios.ai/blog/test-ai-agent-multi-turn-simulation)
- [Run agent regression tests in GitHub Actions](https://docs.halios.ai/guides/agent-regression-testing-ci)
- [Create a regression scenario from a failed production trace](https://docs.halios.ai/guides/trace-to-regression-scenario)
- [CLI command reference](https://docs.halios.ai/reference/cli)
- [Halios](https://halios.ai)
- [Halios skill source](https://github.com/HaliosAI/halios/tree/main/skills/halios)
- [Python SDK](https://github.com/HaliosAI/haliosai-python-sdk)

---

## Development

```bash
git clone https://github.com/HaliosAI/halios.git
cd halios
python -m pip install -e '.[dev]'
python -m pytest -q
```

See [CONTRIBUTING.md](./CONTRIBUTING.md) for contribution guidelines.

---

## License

Apache 2.0 © Anomalytica Inc. 2026
