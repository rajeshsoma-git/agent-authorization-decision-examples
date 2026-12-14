# agent-authorization-decision-examples

Runnable examples of one idea: when an agent asks to call a tool and a human, a policy engine, or a system default approves or denies it, record that decision against the specific call.

These are prototype examples, so don't treat them as production code. Nothing here is deployed anywhere. There's no employer code in the repo, and no architecture, prompts, thresholds or customer detail either. The shape below is the one I proposed in the OpenTelemetry GenAI semantic conventions discussion in [issue #766](https://github.com/open-telemetry/semantic-conventions-genai/issues/766). It's still a proposal under discussion. Nothing here is an adopted convention yet. This repository is a personal prototype, not an OpenTelemetry project, and it shouldn't be read as endorsed by OpenTelemetry or by my employer. No OpenTelemetry code is included.

## The problem

An agent framework can enforce an approval or policy check before a tool runs without recording that decision in telemetry, linked to the call it decided on. A denied call never executes, so it may never get a tool span. Afterwards an auditor asks who approved this, under which policy, and on which version of the request, and the trace can't answer.

## The shape

One log event per final decision: the completed evaluation that results in `approved` or `denied` for one call. Correlate it using the trace context captured when the call was proposed, normally the enclosing `invoke_agent` span, and timestamp it at decision time. If approval completes after that span has ended or in another process, emit the log record with the captured trace and span ids. The record's observed timestamp is the emission time, which may be later. If no agent span exists, emit uncorrelated rather than attaching to an unrelated active span. Late-arriving logs correlated to ended spans are backend-dependent and may not surface in trace views.

Event: `gen_ai.authorization.decision`

The requirement levels below are part of the proposal. They aren't OpenTelemetry requirement levels.

Required:

- `gen_ai.authorization.decision.id`, an opaque random join key
- `gen_ai.authorization.decision.outcome` (`approved` or `denied`)
- `gen_ai.tool.name`
- `gen_ai.authorization.decider.type` (`human`, `policy_engine`, or `system`). Here `system` means a platform fail-closed or default disposition where no policy was evaluated. If a policy was evaluated, the decider is `policy_engine` and the policy fields are present.

Conditionally required:

- `gen_ai.tool.call.id`, when the model or provider supplied one
- `gen_ai.authorization.policy.id` and `gen_ai.authorization.policy.version`, when a policy was evaluated. The version identifies the rules in effect. It shouldn't carry the limit value itself.

Recommended:

- `gen_ai.authorization.decision.reason`, a low-cardinality code with no free text. The examples use a fixed small code set. The vocabulary itself is still an open question.

Opt-in, omitted by default:

- `gen_ai.authorization.decider.reference`, an opaque reference or role, never a direct personal identifier such as a name or email. It's pseudonymous, and still personal data where it can be joined back to a person.
- `gen_ai.authorization.request.version`, an opaque version reference from the durable record of what was decided on, never the content itself

Tool arguments stay out on purpose, and so does the subject content. This event adds no arguments or content. It doesn't make the surrounding trace safe to share. Think of this event as correlation only. The audit log lives elsewhere, and so does the enforcement check. In this design, the durable decision record is committed before dispatch, and the telemetry event is emitted after that commit. If the record can't be written, there's no dispatch. Dispatch checks that the record matches the call and request version, hasn't expired, and hasn't already been consumed, and consumes it atomically. Sampled telemetry can drop the event, so the decision id, also held in the durable record, is the join key back to it.

Each final decision gets its own decision id. The durable record binds that approval to one call and one request version for one dispatch. The event records the identifiers that are present, and joins to that record by decision id. By default the event doesn't identify the decider or the exact request version. That's deliberate, and it's why the event alone can't reconstruct the decision. If `gen_ai.authorization.request.version` is omitted, that binding has to be checked in the durable decision record, not from this event alone.

Re-emitting the same decision reuses its decision id. A changed request, a re-decision, or a further dispatch attempt after an approval has been consumed needs a new decision and a new event. An approved event also doesn't mean the tool actually ran. If an approved dispatch fails before execution, this shape requires re-approval.

Pending and escalation emit nothing. A timeout emits nothing unless the platform converts it into a final denial, in which case the outcome is `denied`, the decider type is `system`, and the reason code says timeout.

V1 covers one final decision by one decider type for one call. Composite policy-and-human chains, overrides, approve-with-modification, batch approvals, and standing or session grants are out of scope.

## Examples

- `examples/approved.py` - a human approver approves before dispatch
- `examples/denied.py` - a policy denial where no tool span is ever created
- `examples/async.py` - approval completes after the agent span has ended, carried by the captured trace and span ids
- `examples/no_call_id.py` - no model-supplied call id. The example uses a clearly labelled local placeholder, outside the `gen_ai.*` namespace, to keep parallel calls to the same tool distinguishable. That placeholder isn't part of the proposed shape, and it only distinguishes decisions from each other. Joining an approved decision to the eventual tool span in this case is undefined unless the id is also carried to dispatch. Whether a local correlation id should reuse `gen_ai.tool.call.id` or get a separate name is still open in issue #766.

`schema/decision-event.json` holds the proposed attribute shape. It's a provisional JSON Schema for the attributes object only, not a normative definition and not the full log record. The tests in `tests/` check the example events for the required fields, the conditional fields, and direct personal identifiers in the events the tests emit.

Each example prints a JSON rendering of the event attributes. No exporter is configured, so the examples demonstrate the attribute shape and the correlation ids, not a live telemetry pipeline.

## Run it

The examples use only the Python standard library. Running the tests requires pytest.

```bash
python examples/approved.py
python examples/denied.py
python examples/async.py
python examples/no_call_id.py
python -m pytest tests/
```

Decision ids are generated fresh on each run, so the output differs every time. That's expected.

## Open questions

These questions are raised in issue #766 and aren't settled there. Log event as above, or attributes on the tool span with a fallback for denials? When no call id was supplied, should the local correlation id reuse `gen_ai.tool.call.id` or get a separate name? Is `gen_ai.authorization.*` the right prefix, or should everything sit under `gen_ai.tool.authorization.*`?

## Licence

Apache License 2.0. See the `LICENSE` file in this repository.
