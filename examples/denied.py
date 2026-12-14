"""Policy denial, no tool span ever created. Prototype example only."""
import json, uuid

def build_event():
    return {
        "name": "gen_ai.authorization.decision",
        "attributes": {
            "gen_ai.authorization.decision.id": str(uuid.uuid4()),
            "gen_ai.authorization.decision.outcome": "denied",
            "gen_ai.tool.name": "example_tool",
            "gen_ai.tool.call.id": "call_example_002",
            "gen_ai.authorization.decider.type": "policy_engine",
            "gen_ai.authorization.policy.id": "example_policy",
            "gen_ai.authorization.policy.version": "2026-11-01",
            "gen_ai.authorization.decision.reason": "policy_denied",
        },
    }

if __name__ == "__main__":
    print(json.dumps(build_event(), indent=2))
