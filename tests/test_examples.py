import importlib.util, pathlib, re
ROOT = pathlib.Path(__file__).resolve().parents[1]
def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "examples" / f"{name}.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m.build_event()
REQUIRED = ["gen_ai.authorization.decision.id","gen_ai.authorization.decision.outcome","gen_ai.tool.name","gen_ai.authorization.decider.type"]
def check(event):
    a = event["attributes"]
    for k in REQUIRED: assert a.get(k), k
    assert a["gen_ai.authorization.decision.outcome"] in {"approved","denied"}
    assert a["gen_ai.authorization.decider.type"] in {"human","policy_engine","system"}
    if a["gen_ai.authorization.decider.type"] == "policy_engine":
        assert a.get("gen_ai.authorization.policy.id")
        assert a.get("gen_ai.authorization.policy.version")
    blob = str(a)
    assert not re.search(r"[\w.]+@[\w.]+\.\w+", blob), "personal identifier"
    return a
def test_approved(): assert check(load("approved"))["gen_ai.authorization.decision.outcome"] == "approved"
def test_denied():
    a = check(load("denied")); assert a["gen_ai.authorization.decision.outcome"] == "denied"
def test_async():
    e = load("async"); check(e); assert e["trace_id"] and e["span_id"]
def test_no_call_id():
    a = check(load("no_call_id")); assert "gen_ai.tool.call.id" not in a; assert a["local.correlation.id"]
def test_fresh_ids():
    assert load("approved")["attributes"]["gen_ai.authorization.decision.id"] != load("approved")["attributes"]["gen_ai.authorization.decision.id"]
