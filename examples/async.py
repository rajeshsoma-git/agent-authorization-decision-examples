"""Approval after agent span ended, captured trace/span ids. Prototype only."""
import json, uuid

def build_event():
    return {
        "name": "gen_ai.authorization.decision",
        "trace_id": "0123456789abcdef0123456789abcdef",
        "span_id": "0123456789abcdef",
        "attributes": {
            "gen_ai.authorization.decision.id": str(uuid.uuid4()),
            "gen_ai.authorization.decision.outcome": "approved",
            "gen_ai.tool.name": "example_tool",
            "gen_ai.tool.call.id": "call_example_003",
            "gen_ai.authorization.decider.type": "human",
            "gen_ai.authorization.decision.reason": "approved_by_reviewer",
        },
    }

if __name__ == "__main__":
    print(json.dumps(build_event(), indent=2))
