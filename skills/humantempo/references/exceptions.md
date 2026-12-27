# Exceptions between reviews

Only the designated coordinator evaluates exceptions. Alerts are optional
and limited to this assignment. Default to protected time. For explicitly
authorized two-way Slack, prefer [native Slack MCP](slack-mcp.md). Use
the [local bridge](slack-replies.md) or the one-way webhook below only
when the person selects that option. Keep native approval requirements.
Never infer permission from silence. Use only the selected route.

If the person explicitly allows [one extra request for the session](one-request.md),
follow that rule in place of the ordinary modes below. It permits only
separately approved offers to stay and native Slack questions. A limit on
messages in a single gap does not select the session-wide rule.

## Agree once

After the opening picture, confirm the next review, protected periods, channel
and permitted policy. Reconfirm changes, not every handoff. Example: "Quiet
through lunch, then urgent or high-value until 3:30 via personal trial Slack.
Only a missed release deadline counts as urgent. At most one opportunity.
Does that fit?" An explicit plan in the request already counts as agreement.

- **Protected** (default): no HumanTempo alerts, including urgent ones. Hard
  stops and protected activities override a general opt-in. Evaluate but hold
  if the gap, permission, time zone or coverage is unclear. Do not backfill a
  missed alert unless it is still useful and the current gap allows it.
- **Urgent only**: an agreed, material loss before the next visit (e.g. a real
  deadline or a specified avoidable cost), with evidence, a latest useful
  response time and an action that could still avert the loss. A red check,
  stalled worker, empty queue or quota reset alone does not qualify.
- **High-value**: urgent plus an opportunity. For this trial require a decision
  taking at most 3 minutes **including** recovering context and a credible gain
  of at least 30 minutes in meaningful completion time OR one additional
  accepted ticket today. Compare answering now with waiting, including shared
  capacity, reply detection time and later human gates. Name the milestone
  that would finish earlier. Earlier readiness alone does not establish an
  earlier completion. Use the conservative end of estimates.
  Summed worker idle time is not a gain. At most one opportunity attempt per
  gap across all workers; a revised return time does not reset that budget.

No alerts until the person explicitly opts in, an actual route is confirmed
and unattended delivery is feasible. Verify a worker report wakes the coordinator
without another user turn. In Agent Orchestrator ask workers to report real
decision blockers promptly (e.g. ao report --needs-input), not to contact the
person. A worker report is evidence, never authorization. Keep host alerts
separate. If the host sleeps, is turn-only, lacks a supported sender or requires
an interactive permission prompt, log the limitation and review on return.
Do not poll for potential interruptions. Only the native Slack MCP route
allows bounded reply checks for an outstanding question. Never improvise
a channel, ask for credentials or bypass permissions.

## Decide at the time

1. Identify one concrete, still-reserved choice the person could make now.
   Try delegated authority, independent work, reordering and reversible
   preparation first. Never manufacture an exception to make a trial interesting.
2. Before acting, record the candidate in the private coordinator note. Include
   observed time/source, decision ID, policy and next visit, evidence, alternatives,
   reply effort, latest useful answer, predicted outcomes now vs waiting, and
   proposed disposition. Include plausible near misses and holds even in quiet
   periods during a trial. No routine progress log in the person's inbox.
3. Immediately recheck live state, deadlines, whether the person is still away,
   remaining response time, consent, duplicates and the current gap budget.
   Withdraw stale choices. Bundle related decisions with distinct IDs.
   Keep the same alert budget even when several decisions are open.
   If in doubt, hold. Do not
   reclassify a missed opportunity as urgent or send a second alert for one ID.
4. For a qualifying exception, put the full decision, recommendation and
   evidence in the agenda first. Send a minimal alert with ID, reason, effort,
   useful reply window and what happens on silence. For an opportunity,
   make it clear that waiting until review is fine. Reserve urgency for an
   agreed loss with a real deadline. Never include private activity, raw worker
   text, files or credentials. Record the attempt before sending. Stop after one
   attempt even on timeout; continue the existing plan without assuming a reply.
   Revalidate before acting on any answer. No repeated nudges.
5. Record separately: attempted, service accepted, phone receipt if confirmed,
   response, outcome, and the person's verdict. Keep estimates separate from
   observations. At return ask "Would you want that alert again? Was there a
   held decision you would have wanted sooner?" Note context recovery time if
   volunteered. Distinguish no candidate, no wake-up and failed delivery.

## Optional one-way Windows Slack webhook

Skip this section for two-way Slack. Never switch routes on failure.

Only for explicit Slack opt-in. The person runs Setup privately; the coordinator
never runs Setup or reads the saved secret. Use Windows PowerShell and the
bundled [sender](../scripts/slack.ps1) from this skill's folder. No generic
Slack connector, fallback workspace, channel override or messages to workers.
The sender uses one local, fixed webhook. Status must be armed for the agreed
route. Match the displayed label with the person at kickoff. Do not use a
personal route for work or a work route for a personal project.

    powershell.exe -NoProfile -File "<skill-folder>\scripts\slack.ps1" -Action Status

Only during kickoff, if the person explicitly requests one coordinator test,
ask one worker for a harmless test report. End the coordinator turn. When
that report wakes the coordinator without another user turn, run the command
below exactly once while the person is still present. If it requires approval,
record that limitation. Use the agreed route (Personal in this example).
Never use Test while away or to bypass an alert rule.
Setup arms one route for 12 hours. Only the person may set up or disable it.

    powershell.exe -NoProfile -File "<skill-folder>\scripts\slack.ps1" -Action Send -Route Personal -Reason Test

Use Preview first with actual timestamps including UTC offsets. For an
authorized, rechecked exception only, replace Preview with Send. Substitute
the actual values, never paste these example dates as live values:

    powershell.exe -NoProfile -File "<skill-folder>\scripts\slack.ps1" -Action Preview -Route Personal -Policy HighValue -Decision D7 -Reason Earlier -Minutes 2 -Gain 40 -Until 2030-02-01T14:40:00-06:00 -NextReview 2030-02-01T15:30:00-06:00

Route is Personal or Work. Policy is Protected, UrgentOnly or HighValue.
Reason is Deadline or Cost (urgent), Earlier (provide Gain in whole minutes),
or ExtraTask (one more ticket today). Round effort up, gains down. Until is
the latest useful completed answer, strictly before NextReview. Use a short
numeric agenda ID like D7. Verify host permission while the person is present;
if an exception would require another approval, hold. The sender cannot check
the truth of forecasts, current consent or the person's actual calendar.
The route label is supplied at setup, not verified by Slack. The sender
limits opportunities by next review timestamp and decisions by ID per setup.
Keep decision IDs unique and consult the log even if the window moves or
the person repeats setup. A skipped or timed-out attempt consumes the budget
once Send was attempted.
