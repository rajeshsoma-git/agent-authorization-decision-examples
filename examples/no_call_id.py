"""No model-supplied call id, local placeholder outside gen_ai.*. Prototype only."""
import json, uuid

def build_event():
    return {
        "name": "gen_ai.authorization.decision",
        "attributes": {
            "gen_ai.authorization.decision.id": str(uuid.uuid4()),
            "gen_ai.authorization.decision.outcome": "approved",
            "gen_ai.tool.name": "example_tool",
            "gen_ai.authorization.decider.type": "human",
            "gen_ai.authorization.decision.reason": "approved_by_reviewer",
            "local.correlation.id": str(uuid.uuid4()),
        },
    }

if __name__ == "__main__":
    print(json.dumps(build_event(), indent=2))
