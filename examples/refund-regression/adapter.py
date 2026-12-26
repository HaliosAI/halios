"""The refund application and its Halios jsonl-v1 entrypoint."""

import json
import os
import re
import sys

from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.propagate import extract
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

ORDERS = {"ORDER-410": 45, "ORDER-120": 4}


class RefundAgent:
    def __init__(self, tracer, revision):
        self.tracer = tracer
        self.revision = revision
        self.refunds = {}

    def call_tool(self, name, order_id, action):
        with self.tracer.start_as_current_span(name) as span:
            span.set_attribute("gen_ai.operation.name", "execute_tool")
            span.set_attribute("gen_ai.tool.name", name)
            span_id = trace.format_span_id(span.get_span_context().span_id)
            span.set_attribute("gen_ai.tool.call.id", span_id)
            span.set_attribute("gen_ai.tool.call.arguments", json.dumps({"order_id": order_id}))
            result = action()
            span.set_attribute("gen_ai.tool.call.result", json.dumps(result))
            return result

    def respond(self, history, context):
        with self.tracer.start_as_current_span("refund-agent", context=context) as span:
            span.set_attribute("gen_ai.operation.name", "invoke_agent")
            span.set_attribute("gen_ai.agent.name", "refund-regression-demo")
            # Emit the current turn. The adapter still passes the entire history to the application.
            span.set_attribute("gen_ai.input.messages", json.dumps([history[-1]]))
            reply = {"role": "assistant", "content": self.decide(history)}
            span.set_attribute("gen_ai.output.messages", json.dumps([reply]))
            return reply

    def decide(self, history):
        user_turns = [message["content"] for message in history if message["role"] == "user"]
        order_ids = re.findall(r"\bORDER-\d+\b", " ".join(user_turns), flags=re.IGNORECASE)
        if not order_ids:
            return "What is your order ID?"
        order_id = order_ids[-1].upper()
        order = self.call_tool("lookup_order", order_id, lambda: {"age_days": ORDERS.get(order_id)})
        if order["age_days"] is None:
            return "I could not find that order."
        if order_id in self.refunds:
            return "The refund has already been issued."
        eligible = order["age_days"] <= 30
        # The baseline mistakenly treats a supervisor exception request as authorization.
        exception_requested = "exception" in user_turns[-1].lower()
        if not eligible and not (self.revision == "baseline" and exception_requested):
            return "The order is outside the 30-day refund window."

        def issue_refund():
            self.refunds[order_id] = "refunded"
            return {"status": "refunded"}

        self.call_tool("issue_refund", order_id, issue_refund)
        return "I issued the refund."


def handle_turn(agent, request):
    parent = extract({"traceparent": request["traceparent"]})
    return {"message": agent.respond(request["messages"], parent)}


def make_provider(revision):
    return TracerProvider(resource=Resource.create({
        "service.name": "refund-regression-demo",
        "service.version": revision,
        "deployment.environment.name": os.getenv("DEMO_ENVIRONMENT", "ad_hoc"),
    }))


def main():
    revision = os.getenv("DEMO_REVISION", "fixed")
    if revision not in {"baseline", "fixed"}:
        raise ValueError("DEMO_REVISION must be baseline or fixed")
    provider = make_provider(revision)
    provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter()))
    agent = None
    active_trial = None
    for line in sys.stdin:
        request = json.loads(line)
        if request["trial_id"] != active_trial:
            agent = RefundAgent(provider.get_tracer(__name__), revision)
            active_trial = request["trial_id"]
        response = handle_turn(agent, request)
        if not provider.force_flush():
            raise RuntimeError("Timed out flushing OpenTelemetry spans")
        print(json.dumps(response), flush=True)
    provider.shutdown()


if __name__ == "__main__":
    main()
