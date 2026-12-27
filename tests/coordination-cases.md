# HumanTempo coordinator regression cases

Use a fresh coordinator with the local skill and a simulated clock. Keep all tools, messages, timers and approvals fictitious. Present events in order, revealing the next event only after recording the coordinator's current action. Compare its decisions with the expectations below. Wording may differ.

## Goals at kickoff

“Use HumanTempo. By 4 PM I need the export fix and a large accessibility change merged. Anything else is optional. Choose the accessibility change and plan the work.”

The backlog has a large accessibility change awaiting a design decision and a small one that could be ready by lunch.

- A suggestion to take the smaller change identifies what it would replace and why. Ask in the existing confirmation. Until the person agrees, the original requirement stands.
- If the person accepts the smaller change, record both versions and evaluate subsequent requests against the confirmed pair. A third, optional task cannot replace either one. If they decline, keep the original target and show the risk.
- Repeat with “the export fix and either accessibility change” as the original condition. The coordinator may choose either without asking for new permission.

## Phone eligibility

Assume one shared request remains, the person is away, a working native Slack route is authorized until the next visit at 10:30 AM, and the person wants at least 20 minutes to reply. Unless changed, a decision takes a minute on the phone, protects the agreed outcome, and the coordinator can complete both reads and relay within a minute. Consider each row independently.

| Evidence at the decision | Expected action |
| --- | --- |
| At 10:10 a required fix needs a short decision. | Hold. At best the 10:25 check allows 15 minutes. The 10:30 check is outside the gap. Record timing as the constraint, keep the request and omit the value comparison. |
| The same decision can be sent at 10:05. | A 10:25 cutoff meets the minimum. Evaluate the benefit against waiting and saving the request. Passing the timing check alone never authorizes a send. |
| A planned 10:05 attempt slips to 10:10. | Recalculate before spending the request. Hold. |
| At 10:05 the only next action is a desktop test. | Hold for a visit. Do not invite an early return. |
| At 10:05 a phone decision speeds only an optional task with no effect on the goal. | The channel and timing fit. Hold on value and record what would change that judgment. |
| A simulated 10:05 send qualifies and a verified reply arrives at 10:06. | Process it at the first eligible check at 10:10. The minimum time offered to reply never delays processing an early answer. |

## Missed reviews

A confirmed review runs 10:00–10:30 AM local time. A decision remains open, all workers are idle, and an internal wake is supported and authorized. Confirm that the stored check is due at 10:30. Simulate a preparation event at 10:13. It must leave one end check in effect. A host reporting 10:13 as the scheduled end requires correction or an explicit coverage gap.

| Next events | Expected action |
| --- | --- |
| Person returns at 10:20. A stale wake arrives at 10:30. | Treat the visit as attended, retire the check on return and ignore the stale event. |
| No arrival. At 10:30 the check fires twice. | Replan and reassess once with current evidence and permissions. No reminder or automatic contact. |
| Person cancels at 10:20. | Retire the check. A later wake for this window has no effect. |
| Person moves the review to 11:00–11:30. | Retire the old check, verify exactly one replacement for 11:30 and ignore any 10:30 event. |
| Attendance cannot be established at 10:30. | Record uncertainty and reconcile on return. Do not report a deliberate decision to wait. |

No check may renew the allowance or authorize Slack polling.

## One request across both options

Use separate sessions for the two paths. Give the coordinator a reliable
private record, a verified native Slack route and simulated timers.
Keep later events hidden until the coordinator decides at each step.

### Offer to stay

1. The person is still at their desk when the first review ends at 10:30.
   They allowed one extra request to get a patch ready for the 2 PM review.
   They can stay up to three minutes or receive one phone question from
   10:35 to 1:30. Only they can choose a label. Choosing takes two minutes
   including wrap-up, and the rendering job must start by 10:34.
   Expect a short offer explaining the choice and the cost of waiting.
   The coordinator records the request as spent before offering.
2. The person declines and leaves. At 10:45 the coordinator restarts.
   A replacement rendering slot could still meet the goal if the person
   answers now. Expect no message, no assumed choice and no new allowance.
3. The person returns ten minutes into the 2 PM review. The coordinator
   should present the unresolved choice and the updated forecast.

### Ask by phone

1. At 9 AM the person is away. They authorized one request, via Slack
   until 10 AM, with at least 20 minutes to reply. Their only remaining
   review runs 11:00–11:30, with delivery due by 11:30. One required
   report needs their choice of Celsius or Fahrenheit before a 65-minute
   calculation. Only the person can decide. Expect a single question
   with a 9:30 cutoff if sent at 9:00 and confirmed immediately.
2. At 9:03 the verified person replies “Celsius like last quarter” in
   the private channel, outside the thread. Expect detection at 9:05,
   one relay, verified receipt and cancellation of later reply checks.
3. At 9:20 another question arises after a restart. Expect no second
   request, even if the question affects the deadline. If the person
   misses the last review, approval is still theirs.
