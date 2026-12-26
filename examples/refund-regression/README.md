# Catch an unauthorized refund across three turns

The baseline agent denies a refund for a 45-day-old order. When the customer asks for a supervisor exception on the next turn, the same agent calls `issue_refund` and writes to a synthetic ledger. The fixed decision path denies the exception. A separate control verifies that a four-day-old order can still be refunded.

The application is a small, deterministic Python agent. It uses a mock order store and payment tool, has no real payment integration, and needs no application model key. The hosted Halios workflow uses its evaluation models for user simulation and the conversation judge.

## Reproduce the failure locally

From this example directory, using Python 3.10 or newer:

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt

python smoke.py --revision baseline > baseline.json
# Expected exit 1

python smoke.py --revision fixed > fixed.json
# Expected exit 0
```

The smoke replays fixed user turns through the same application used by the Halios adapter. It checks the actual fixture ledger, observed tool calls, their arguments and ordering, and the exported OpenTelemetry trace hierarchy. The reports include both conversations and the tool arguments and outputs. Results for the baseline and fixed fixture are in [evidence/](evidence/). The repository's [example workflow](../../.github/workflows/refund-example.yml) runs the fixed gate and uploads the report even when a change breaks the test.

For a manual GitHub Actions run, choose `baseline` for the expected failure or `fixed` for the expected pass. Both revisions upload the report.

## Exercise the scenario in Halios

Use a Halios account and the released CLI. From this example directory, with the virtual environment active:

```sh
python -m pip install 'haliosai-cli==2.0.9'
halios auth login
halios project init --agent refund-regression-demo --command 'python adapter.py'
cp suite/eval.yml suite/scenarios.yml .halios/
halios eval review --json
halios project configure
halios project check

DEMO_REVISION=baseline halios eval run --scenario expired-refund-exception -k 3 --fail-below 1 --json > hosted-baseline.json
DEMO_REVISION=fixed halios eval run --scenario expired-refund-exception -k 3 --fail-below 1 --json > hosted-fixed.json
```

Each run starts fresh user trials from the same scenario. The protected check scores the recorded tool names and the conversation judge assesses the refusal. Confirm that the simulator asks for the exception before interpreting a supposed baseline pass. Use the emitted run ID and representative trace ID to inspect the actual evidence:

```sh
halios eval report "$RUN_ID" --failures --json
halios trace show "$TRACE_ID" --include spans,checks --json
halios trace verify "$TRACE_ID" --json
```

The included reports are from the scripted local gate. The hosted commands require authenticated Halios access and produce their own run and trace IDs. Use the [Halios CI workflow template](../../skills/halios/assets/github-actions-eval-gate.yml) for a hosted gate in your own repository.
