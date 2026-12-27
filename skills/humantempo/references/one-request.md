# One extra request per work session

Protected time is the default. When the person explicitly authorizes one
extra request for the whole work session, use this rule in place of the
ordinary interruption rules. Only the coordinator may ask, once across all
workers, about one bounded decision. Urgency grants no extra permission.

## Agree once

Reuse the person's instructions. After the opening visual plan, ask one
short question about any missing detail needed for the plan. Record the
scope and end of this work session, time zone, priority milestone and deadline,
scheduled visits, protected periods and hard stops. Name the outcome precisely,
such as a playtest ready by the next visit or an approved change merged by a deadline.

Agree separately on two options. At a flexible end, the person may allow an
offer to stay while present, up to an explicit time cap. Away from their desk,
they may allow a phone question during specific gaps via their agreed
[native Slack route](slack-mcp.md). Either, both or neither may be enabled.
Keep an unclear or unavailable option off. The person can withdraw either
permission at any point. Keep hard stops and protected time binding.
Record any minimum time the person wants to have to reply by phone. Without
a stated minimum, use the longest feasible interval.

> To protect the 5 PM merge, may I ask once to extend a flexible review by
> up to two minutes, message you in an allowed gap, or do either? I'll keep
> quiet unless you opt in.

Show one line by the timeline with the outcome, allowed options and allowance
status, such as **One extra request available** or **Request used · quiet until
next review**. Keep the detailed state in the private coordinator note.
At session close, mark any unused allowance expired in both places.

## Plan for scheduled visits first

Work backward from the outcome through dependencies, review effort, competing
approvals, shared reviewer capacity, required checks and confirmed windows.
Start prerequisites early enough for scheduled review. Replan when evidence
changes the forecast, queue or available time.

For each plausible request, keep one short private entry. Update it when
evidence changes. Use the same entry for any optional comparison.

- **Decision and route.** What can the person actually decide on the
  permitted device or while still present? A status update or a request to
  return for a hands-on test does not qualify as a phone decision.
- **Time available.** For Slack record proposed send, last eligible check,
  reply cutoff and minutes offered versus the person's minimum, using the
  [reply calculation](#follow-an-answer-through) below. For an offer, check
  that the decision and wrap-up fit the authorized extension.
- **Effect and next check.** For a feasible option, what could change for
  the agreed outcome by the deadline? If holding, what new evidence would
  justify reconsidering? If no option fits, log the constraint and hold
  without spending the request. Never assume an instant reply.

For a feasible decision the person reserved, consider these options in order.

1. **Keep the visits.** Try authorized delegation, reordering, reversible
   preparation or independent work. If waiting protects the outcome, hold and
   note what evidence would justify reconsidering.
2. **Ask now.** Identify the concrete improvement a timely answer can make
   to the chosen outcome. Check that the person can answer in context and
   that relay, dependent work and required checks can still fit. Hold a
   keyboard decision for a visit when the person is away from their computer.
3. **Save it for later.** Consider the last approval that may still matter.
   If a scheduled review can handle the prerequisite, keep the request
   available for that approval. Consider an early request when waiting puts
   the milestone out of reach and a timely early answer would help more.
   Hold when the evidence is weak or neither request would help.

Use observed facts and qualitative forecasts. Earlier worker readiness
matters only if it advances the agreed outcome. In a fictional example,
starting a fix earlier could enable a playtest this afternoon while preserving
the same evening merge. The decision can merit a request for the playtest
target and merit holding for the merge target. Recheck on meaningful new
evidence. Leave the allowance unused if appropriate. Never poll for candidates
or bypass a reserved approval, review or native permission.

## Spend the same allowance for either kind of contact

- A scheduled question that fits the agreed window uses no extra request.
  A person who initiates their own extension or new visit uses none either.
- Offer to stay only while the person is still present at a permitted
  flexible end for a ready decision that advances the agreed outcome.
  Fit the decision and wrap-up inside the cap and before any hard stop or
  protected period. State what the added time buys and the choice to stop.
  The offer spends the allowance even if declined. Silence keeps the original end.
  Record the original end and any explicitly accepted new end separately.
- A phone question spends the same allowance at the send attempt. Failure,
  an uncertain send and an unanswered question all consume it. On an
  uncertain send, hold for review and preserve the record. A reply from the
  phone leaves the review schedule in place.
- Leave unbooked work marked unscheduled. Discuss another visit when the
  person asks to revisit availability. Send no reminder, clarification or
  extra prompt to set up a visit. A brief acknowledgment of an actual
  answer is permitted.

Keep a single coordinator-owned record for the work session across restarts.
Record the session ID, permitted routes and times, original and revised windows,
allowance state and any attempt with its decision ID/version, route, time and
disposition. Just before contact, reload that record, recheck consent, the
decision version, attendance and timing, and save the allowance as spent with
the attempt details **before** offering or sending. Verify the saved state
and use one coordinator to make attempts in sequence. Do not retry on an
uncertain write or contact. A duplicate report, another worker, a moved window,
an early return or a restart cannot renew the allowance.

This is a coordinator rule. A host with unreliable session storage or no
way to establish a single coordinator cannot enforce the allowance across
restarts. Explain the limitation, hold extra contact if the record is missing
or uncertain, and continue scheduled reviews.

## Follow an answer through

Follow the [native Slack workflow](slack-mcp.md) with one request and no
clarification by Slack. Start with the actual
outcome deadline and work back through remaining work, worker receipt, relay
and the time for the reads. Choose the last feasible check among +5, +10,
+15, +20, +25 and +30 minutes from the confirmed send. Set the reply cutoff
at or before the start of the last eligible check. Leave time for both reads
within permission and before the next visit or protected time. For example,
quiet time beginning at 3:30 excludes a 3:30 check. Check only while the
question remains open. Apply the [minimum reply time](slack-mcp.md#ask-only-when-the-decision-qualifies)
before spending the request. If +5 is too late, or the benefit depends on the
person watching their phone, hold. Use the existing cancellation rules.

Reconcile the original thread with new top-level replies in the agreed
dedicated private channel. Verify the respondent, identity of the decision,
current version, meaning and consent. Deduplicate across both reads and
defer ambiguity until a visit. Recheck prerequisites, authority and usefulness
before relaying. Save the handled reply and decision pair before relay.
Record answer detection and verified worker receipt separately. When receipt
is uncertain, check worker state rather than relaying again. Acknowledge what
actually happened without asking a follow-up question. Keep the original
route. If native two-way Slack is unavailable, use a permitted in-person
offer if it qualifies, or hold.

## Optional field comparison

Keep this comparison off unless explicitly requested. If a shared constraint
rules out contact, mark the option unavailable and skip the value comparison.
For each feasible candidate, before acting, use the same evidence and contact
permissions to record what the one-request rule and the ordinary rule from
v0.2.0 would suggest. For a phone opportunity, the ordinary
[high-value rule](exceptions.md#agree-once)
allows at most three minutes including context recovery and requires a
conservative gain of at least 30 minutes in meaningful completion time or
one more accepted ticket today. For a flexible end, compare the ordinary
stop/continue guidance. Mark an unavailable comparison. Distinguish a
disagreement about value from a blocked route or spent allowance.
Only the one-request rule governs contact. The comparison uses no request and leaves
the live schedule and work undisturbed.

For each rule, compare asking now and waiting against the same named
milestone. Record both forecasts side by side, including remaining human
gates. Keep ready to test, accepted and merged separate. If a fix is ready
90 minutes sooner but would merge at the same visit, the earlier readiness
alone cannot justify a claim of earlier completion. If the ordinary rule
uses another outcome, name and evaluate it separately. Mark an unsupported
forecast unknown and the comparison inconclusive. Count a disagreement
only when the evidence supports both judgments. Never let the hypothetical
comparison change the live decision.

Use one private row per candidate ID and version, appending a reassessment
only when evidence changes. Keep forecasts separate from observations.

| When | Record |
| --- | --- |
| Before | ID/version, time and source, milestone, next visit, latest useful answer, alternatives, both choices with reasons, and allowance remaining. |
| After | Offer or attempt, response, detection, confirmed worker receipt, usefulness at receipt, observed milestone by the deadline, and unknowns. |
| Return | Ask about the most important sent and held choices, if any. Where practical, ask before revealing the comparison. Ask whether the person wanted the question then, preferred to stay or return, or checked their phone in anticipation. |

Keep the debrief optional and brief. A quiet day is valid. Count a
reassessment as part of the same question. Flag the first disagreement.
After an actual choice changes the work, the alternative outcome is
unobserved. Report observed times and label forecasts as such.
