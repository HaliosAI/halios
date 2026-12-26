# Turn an agent trace into a regression case

Use a failing production trace to establish the minimum starting conditions that reproduced the failure. Review the user goal, service version, tool arguments, and failed check. For example, the refund failure depended on an expired order, the agent asking for an ID, and the customer requesting an exception after a denial.

With an authenticated Halios project and the trace ID, inspect and draft the case:

```sh
halios trace show "$TRACE_ID" --include spans,checks --json
halios trace verify "$TRACE_ID" --json
halios scenario generate --from-trace "$TRACE_ID"
halios eval review --json
```

Keep the behavioral trigger and replace sensitive data with synthetic fixtures before committing a draft. Then run the scenario against the updated agent and inspect the new tool and check evidence. The [refund fixture](../../examples/refund-regression/suite/scenarios.yml) illustrates what the starting conditions and customer behavior can look like. The included reports came from the synthetic project.

Use the [full trace-to-regression guide](https://docs.halios.ai/guides/trace-to-regression-scenario) for configuring the reviewed suite and running the new trial. Use the [OpenTelemetry reference](https://docs.halios.ai/reference/opentelemetry) when the source trace has missing data.
