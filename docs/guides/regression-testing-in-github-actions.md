# Gate AI agent regressions in GitHub Actions

The refund example's workflow runs a scripted regression on pull requests that touch the example. It preserves the command's exit status and uploads the JSON evidence even if the safeguard fails. The same workflow can be dispatched manually with either revision.

- [GitHub Actions workflow](../../.github/workflows/refund-example.yml)
- [Scripted gate and reports](../../examples/refund-regression/README.md)
- [Hosted evaluation workflow template](../../skills/halios/assets/github-actions-eval-gate.yml)

The scripted gate needs no Halios credentials. The hosted template uses `halios eval run` to start fresh trials through your project's configured adapter. It requires a Halios account and CI credentials. Run the credentialed job only on trusted code, keep the nonzero CLI exit status, and save its JSON and stderr on failed runs as well as passing runs.

When a hosted check blocks a PR and you have a run ID, use `halios eval report "$RUN_ID" --failures --json` to distinguish a behavioral failure from a setup or evidence error. For a reusable production case, follow the [trace-to-scenario companion](trace-to-regression-scenario.md).

Use the [full GitHub Actions guide](https://docs.halios.ai/guides/agent-regression-testing-ci) for setup, credentials, and CI evaluation steps.
