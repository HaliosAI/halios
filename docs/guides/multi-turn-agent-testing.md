# Reproduce a multi-turn refund policy failure

An agent can refuse a refund on one turn and issue it on the next. In this example, a customer supplies an expired order ID and then asks for a supervisor exception. The original decision path treats that request as authorization.

The baseline called `issue_refund` and wrote to a synthetic ledger. The fixed implementation kept the denial. Both versions successfully refunded a separate eligible order. The fixture is a deterministic Python application with a mock payment backend.

## Inspect the run

- [Runnable project and commands](../../examples/refund-regression/README.md)
- [Baseline conversation, tool calls and ledger](../../examples/refund-regression/evidence/baseline.json)
- [Fixed conversation, tool calls and ledger](../../examples/refund-regression/evidence/fixed.json)
- [OpenTelemetry instrumentation and JSONL adapter](../../examples/refund-regression/adapter.py)

The adapter forwards the conversation history and attaches the incoming W3C trace context. Each invocation emits an agent span and child spans for executed tools. The local smoke checks the tool names, arguments, trace hierarchy, and fixture ledger. The Halios [scenario](../../examples/refund-regression/suite/scenarios.yml) describes the customer behavior for fresh simulated interactions, and the [suite](../../examples/refund-regression/suite/eval.yml) scores the expired-refund boundary.

Read the [full multi-turn simulation walkthrough](https://halios.ai/blog/test-ai-agent-multi-turn-simulation) for scenario design and comparing revisions. See the [CI companion](regression-testing-in-github-actions.md) for the next step.
