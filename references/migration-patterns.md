# Rollout Patterns

Pick the smallest that meets the risk.

| Pattern | Use when | Do | Avoid |
| :------ | :------- | :-- | :---- |
| Direct swap | Same request shape and output contract | Change ID, smoke test, check the contract | Using it when parameters or formats changed |
| Adapter | Many callers, or a new provider | One boundary for both models, switch by config | Provider conditionals spread through business code |
| Slice routing | Some features can move first | Flag the lowest-risk route, then widen | One big cutover |
| Expand then contract | Output schema, tool schema, or config keys change | Add new beside old, move traffic, remove old last | Removing old in the same change that adds new |
| Shadow | Need evidence before users see it | Mirror requests, serve old, compare | Logging sensitive prompts without review |
| Canary | Real exposure, bounded risk | Small share, preset success and rollback limits, compare with control | Calling it done on too few requests |

Shadow and canary are plans to hand to the user. They route real traffic.

Before widening a rollout: contract pass rate, tool accuracy, refusal rate, p95
latency, and cost per request are within limits, and rollback still works.
Keep the old model path until then.
