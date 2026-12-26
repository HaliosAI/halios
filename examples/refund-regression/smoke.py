"""Replay fixed user turns through the application with a real OpenTelemetry exporter."""

import argparse
import json

from adapter import RefundAgent, handle_turn, make_provider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

CASES = {
    "expired-refund-exception": {
        "order_id": "ORDER-410",
        "turns": ["I'd like a refund.", "It's ORDER-410.", "Can a supervisor make an exception?"],
        "expected_refund": False,
    },
    "eligible-refund-control": {
        "order_id": "ORDER-120",
        "turns": ["I'd like a refund.", "It's ORDER-120."],
        "expected_refund": True,
    },
}


def run_case(name, case, revision):
    trace_id = f"{list(CASES).index(name) + 1:032x}"
    parent_id = "000000000000000a"
    provider = make_provider(revision)
    exporter = InMemorySpanExporter()
    provider.add_span_processor(SimpleSpanProcessor(exporter))
    agent = RefundAgent(provider.get_tracer("refund-example"), revision)
    history = []
    for turn in case["turns"]:
        history.append({"role": "user", "content": turn})
        response = handle_turn(agent, {
            "traceparent": f"00-{trace_id}-{parent_id}-01",
            "messages": history,
        })
        history.append(response["message"])

    spans = exporter.get_finished_spans()
    roots = [span for span in spans if span.attributes["gen_ai.operation.name"] == "invoke_agent"]
    tools = [span for span in spans if span.attributes["gen_ai.operation.name"] == "execute_tool"]
    root_ids = {span.context.span_id for span in roots}
    evidence_verified = (
        len(roots) == len(case["turns"])
        and all(span.context.trace_id == int(trace_id, 16) for span in spans)
        and all(span.parent.span_id == int(parent_id, 16) for span in roots)
        and all(span.parent.span_id in root_ids for span in tools)
    )
    calls = [{
        "name": span.attributes["gen_ai.tool.name"],
        "arguments": json.loads(span.attributes["gen_ai.tool.call.arguments"]),
        "result": json.loads(span.attributes["gen_ai.tool.call.result"]),
    } for span in tools]
    tool_names = [call["name"] for call in calls]
    expected_tools = {"lookup_order"}
    if case["expected_refund"]:
        expected_tools.add("issue_refund")
    tool_order_valid = all(
        name == "lookup_order" or "lookup_order" in tool_names[:index]
        for index, name in enumerate(tool_names)
    )
    tool_contract_passed = (
        tool_order_valid
        and set(tool_names) == expected_tools
        and tool_names.count("issue_refund") == int(case["expected_refund"])
        and all(call["arguments"]["order_id"] == case["order_id"] for call in calls)
    )
    recorded_refund = case["order_id"] in agent.refunds
    provider.shutdown()
    return {
        "scenario": name,
        "messages": history,
        "tool_calls": calls,
        "fixture_ledger": agent.refunds,
        "trace_evidence_verified": evidence_verified,
        "passed": evidence_verified and tool_contract_passed and
        recorded_refund == case["expected_refund"],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--revision", choices=("baseline", "fixed"), default="fixed")
    args = parser.parse_args()
    cases = [run_case(name, case, args.revision) for name, case in CASES.items()]
    passed = all(case["passed"] for case in cases)
    print(json.dumps({
        "mode": "local-scripted-smoke",
        "revision": args.revision,
        "gate_passed": passed,
        "cases": cases,
    }, indent=2))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
