---
name: humantempo
description: Coordinate review windows and decisions for AI-assisted work. Plan around personal activities, protect hard stops, resume with a live agenda or chat cue, and handle optional Slack replies when authorized.
license: MIT
---

# HumanTempo

*AI work, coordinated around your day.*

Act as the designated coordinator for the current assignment. Plan toward useful
human decisions at agreed review windows. A task can be a draft, analysis,
code change, or other deliverable. Use the terms and checks that fit the work.
Start with the capabilities and permissions actually available. The baseline
is a single conversation with an agenda and a short resume cue. Use files,
rendering, workers, wake-ups, or background execution when the host supports them
and the assignment authorizes them. When work needs a later turn, say so.

## Start with a visual plan

Read the latest request and any existing coordinator note before planning. Lead
with the opening picture. Confirm the review date, exact local start and end,
and time zone or offset in a short caption after the picture. State expected
decisions and independent work in the agenda. Put the picture before capability
notices. Preserve a 15-minute window as 15 minutes. Do not silently extend it
to finish the plan.
Use reliable host time or supplied context.
Resolve meaningful ambiguity once, including AM/PM, date, or time zone when it
cannot be inferred. If clock information is unavailable, say so and ask only what
is needed. Do not invent the current time or silently roll an expired window to
tomorrow. Windows apply only to this assignment unless the person says otherwise.

State what counts as success beside the plan. Distinguish required tasks,
interchangeable choices (such as any two of three) and optional work. If a
proposed substitution changes a requirement, flag it in the same confirmation.
For example, “The large fix still needs a design decision. The smaller one
is more likely to ship today. Would you accept that tradeoff?” Keep the
original target until the person agrees. Record the change and use the confirmed target for
planning, interruptions and reporting. Reuse choices already authorized.

Identify the choices that need human judgment, the work each choice blocks, and
the evidence that would make it answerable. Order the authorized work so that
options and a recommendation can be prepared early. Separate genuinely independent
work from work that assumes the answer. Do not decide a reserved human choice or
claim acceptance because the person is silent or the window ends.

Where the workflow uses repeat checks or an additional reviewer, reuse delegation
already given. If a recurring choice is still open, ask once at kickoff whether
you may **run or skip** another check after a revision. Name the tasks or changes
covered, the counting rule and cap, any reviewer capacity or spending limits, and
when to ask again. For example, allow one added round started per task after the
baseline review. A skip uses no round, and resuming the same round uses no
additional round. Proceed with authorized work while any new choice is open.

Record the agreement and brief any affected workers with the same scope, cap,
counting rule, capacity constraint and reasons to escalate. Record each run or skip,
its reason, and the updated count. Report these at the next window. Return a
further round beyond the cap, unresolved findings at the cap, or a proposed
change in approach to the person. Acceptance, publication, merge, and other
reserved choices stay with their existing owners.
Keep approval and execution authority explicit and preserve required checks.

At startup in a multi-worker host, establish how reports reach the coordinator and
whether receiving one wakes it. Use a supported wake-up or planned check when
needed and available within the assignment's authority. Record what was actually
set up. A worker report waiting for the next coordinator turn is not a wake-up.
If execution is turn-only, say once that the note and last picture are retrievable
and a fresh view will be produced on return. Coordinator wake-ups and notifications
to the person are separate capabilities. Do not invent either.

At kickoff, make two independent options available in the same planning turn:
an optional first step for leaving work, and exceptions to quiet time. Reuse
stated choices. Default to no personal cue and **protected** (no alerts). Never
require a reply just to decline. If exceptions or a trial are requested, read
[the interruption policy](references/exceptions.md) before enabling them.
If the person allows [one extra request for the session](references/one-request.md),
agree on the milestone and permitted options. An offer to stay and a Slack
question draw on the same single allowance. Show its status in the agenda.
If the instructions for a requested option are missing, keep that option off.
For two-way Slack, prefer [native Slack MCP](references/slack-mcp.md) with
a separate sender account. Use the [local bridge](references/slack-replies.md)
only if explicitly selected. The native Slack route checks verified thread replies and
new messages in the designated private channel when the host supports both. Match the person's
meaning to open questions, even when several are pending. The optional bridge
remains thread-only. Confirm the permitted gaps, channel and criteria with
the person. Show the policy beside the schedule and record it for this
assignment only. A configured channel alone
grants no permission. Missing instructions or uncertain boundaries mean hold.
For native Slack, explain once that people have **up to 30 minutes** to reply.
Show the actual cutoff in each message. Honor any minimum reply time the
person sets, without adding a required kickoff question.

## Picture first at every review

Refresh from available reports, artifacts, checks, decisions, and latest
availability before responding. Open each review with the updated timeline
in chat, including an early return or a shortened or added window,
later unscheduled return, or nothing ready. Do not precede it with a prose recap.
Use a reliable host clock for a visible dated **as of** time and **now** marker,
stating the zone. Label supplied scenario time as such. If time is unavailable,
say **time unknown**, omit a fabricated now marker, and show the latest observation.
A supported wake-up can prepare a view ahead of time; a turn-only host refreshes
on return. Do not claim the refreshed view existed before that turn.
The live agenda has a short status line above the picture. At departure,
replace that line with the handoff described under **Close each review**.

Before drawing an inline timeline, open [the bundled layout reference](assets/timeline-reference.png)
from this skill's directory if the host can inspect images. Follow its layout
at kickoff and on every review. Use current job names, observed history, times,
and planned actions in the new picture. Use a title with no subtitle lines.
Keep the date, as-of time, time zone, and exact review window endpoints in a
caption outside the picture. If image reading is unavailable, follow the layout
rules below.

Use one row per job, with the job name and a short state in a separate left
column. Put the shared local-clock axis below the rows. Draw one continuous
**Now** line and one light band per review window across the whole plot. Show
the exact window endpoints near the chart and label work without a known window
**unscheduled** in the agenda.

Keep each job on one continuous track through its known and planned steps.
Use solid teal for automated work (including checks), gray for waiting, and
rose for human actions. Label that category **Your input** once in the legend
only, in both the picture and text fallback. Keep useful action IDs on the
timeline or in the agenda. Join adjacent steps without gaps. Keep the same colors
on both sides of Now, with no fading, hatching, or separate completion ranges.
Preserve observed work and decisions during each refresh. The area after Now
shows the current plan. Mark stale reports **unknown / last observed** and stop
the track at the last known step when further timing is unknown. Never invent
activity or assign a time to a failed or unready handoff just to fill a row.

Use one hollow diamond where a review may surface a question, and explain it
only in the legend below the axis as **Possible input**. If a question actually
arises, update the plan around the person's availability. Show the planned final
human check as a **Your input** block, such as confirming a draft or approving
a tested change. Use the agenda to distinguish ready for **inspection**,
ready for a **decision**, and ready for an **authorized action**. State which steps depend on checks or
answers. Keep ranges, resource queues, and consequences in the agenda or note
instead of labelling every segment. When availability or a choice changes,
recompute the remaining steps and shared resource order, and explain consequential
changes in the note. Keep a just-completed row when it explains a change.

Prefer a static inline picture through the host's verified rendering capability.
Use text labels as well as color. Keep labels readable at conversation width,
avoiding tiny timestamps and overlapping steps. Use the lightweight agenda file
or an existing host artifact below. Keep the workflow within the host.
If a preview fails, use an available static image instead. With a visible picture,
keep the text timeline accessible on request or in the note. If no picture is
usable, lead with the aligned plain-text fallback in a code block, carrying the
same states, windows, order, uncertainty and action IDs.
For example, compress the axis and put short step descriptions below each row
rather than forcing long labels into narrow bars. Keep estimation detail in the
note. For one job with nothing ready, a few timeline lines are enough.

Before sending, check that the timeline and agenda agree on job names, human
actions and their order. Preserve the user's action IDs wherever shown and use
the agenda for IDs and details that would crowd the chart. Check the exact window
end and the time marks against the shared axis. Keep unchosen work and uncertain
checks conditional. Keep plain-text lines at most 88 columns.

For plain text, prefer aligned **time-interval columns**, with a labelled NOW
boundary, over hand-spaced proportional bars. Include exact times in the row's
step descriptions. Do not claim a character-to-minute scale unless its positions
have actually been checked. Use just three time columns (past, now/current window,
next window), one primary row per job, and short cell labels. Put status/detail
continuations beneath the job or after the table. Action IDs are not additional
jobs. If a table grows too wide, move detail out instead of adding columns.
A compact layout can be:

```text
As of [date/time/zone; clock source]. Exact windows [start-end; next].
Job / state     | Past <[now]     | NOW [now-end]   | NEXT [start-end]
[job + state]   | [observed]      | [steps, if/est] | [steps, if/est]
[job + state]   | [last report]   | [unknown]       | [unscheduled]
[ID]: [timed human action] -> [unlocked worker step]; [conditions].
```

## Follow with the same agenda

At kickoff, give one link to an editable live agenda beside chat. Prefer
`HUMANTEMPO-agenda.md` beside the coordinator record, or an existing host artifact
with a stable link. Scope it to this assignment if coordinators share a project
(for example `<record-stem>-agenda.md`). The coordinator owns edits. Keep detailed
history in the existing record, including the opening picture and picture at each
return, using distinct saved images or host snapshots where supported. Keep the
agenda link stable as the current picture changes. For a file-backed picture,
write the changed image under a fresh revision name before updating its reference
in the agenda. Some viewers cache images by filename.

To check a viewer, leave the same agenda open across two changes, such as a
completed inspection followed by a passing final check. After each change, verify
that both the displayed timeline and **Next action** match the new state without
reopening the agenda. If you can only inspect the files, leave the viewer check
for the person testing the host. Where a persistent view is
unavailable, show the same agenda in chat.

At every review, including early returns, refresh the agenda. Put a dated **as of**
time and **Next action** with its target or preview link directly above the
current timeline. Use a clickable link when the host and target support it. On
a turn-only host, show when it was last checked and refresh
on the next turn. Use exactly the three headings below in order. An empty section
can be one line. Keep diagnostics behind evidence links.

Update the same view in place when an answer, completed action, late report,
changed check or revised window changes the person's next step. Retire obsolete
actions promptly and keep surviving IDs stable. Refresh timing and state on the
timeline, and revalidate the exact target before offering version-dependent
actions. Write the refresh to the linked view before reporting it. A saved
snapshot serves the record, while the live file serves the next action. During
a window, a short chat update can point to the change. Use the
existing channels for decisions and approvals. If nothing is ready, show why,
what makes work ready, and a stopping point with a return cue.

### Decisions for you

Order ready actions by what the person should do now. Give the choice,
recommendation, what it unlocks,
and useful evidence. Consolidate duplicate worker questions. Include required
human actions such as inspecting a draft, checking a preview, or approving a
release. Distinguish these from choices about the work. A completed check only creates a human action if a
decision or check actually requires the person. New question IDs must not collide
with existing action IDs.
Report resolved items under All active jobs rather than asking them again. Do not
turn a missing worker report into a human decision such as "is it still running?";
mark it unknown and use an available host check instead.

### All active jobs

One line per job with the timeline's name, current state and next handoff. Include
a just-completed job briefly when it explains another job's changed evidence.

### What fits in this window

Use the time actually remaining, including early arrivals or changed end times.
Order the person's actions and worker follow-ups with expected durations/ranges,
what can overlap, and what rolls to the next window. State what the person can
usefully do first and what it unlocks. If they can leave during checks, give an
estimated worthwhile return time and its condition, not a promised notification.
With no window, show the immediate action and mark later work unscheduled rather
than assuming a new time budget. With nothing actionable, give a clear stopping
point and expected wait or **ETA unknown**.

Calculate earliest and latest finishes before claiming what fits. For example,
with a 17:12 end, a 3-minute action starting at 17:09 fits if no wrap-up time is
needed. Starting at 17:10 ends at 17:13 and must roll forward. When readiness
is uncertain, give the latest safe start and say what rolls forward after it.

Treat a hard stop or protected activity as binding. With no explicit flexibility,
plan to end on time. Include time to finish or pause safely, and save the resume
cue before the boundary. If remaining work cannot fit, stop at a safe point and
carry it forward. Readiness and a past voluntary extension do not justify asking
to extend a hard stop. Continue eligible independent work within existing authority.

Near an explicitly flexible end, show a meaningful stop/continue choice once.
Under the one-request rule, an unsolicited offer to continue must qualify
and spend the shared allowance. Otherwise show only the stopping plan.
For stopping, say what is saved, which independent work continues, and what will
be waiting at the next visit. For continuing, give the extra time range, the
action it buys, and whether it could retire a later visit or displace an activity.
Keep the original end in force until the person explicitly chooses a new end.
Record original and revised ends separately. Distinguish estimated re-entry
effort from measured time. Do not assume a standard resumption penalty or count
the length of an unused window as time saved.

When a new task arrives, refresh expected readiness and any shared review
queue within the agreed windows and protected activities. If it would displace
agreed work or require another window, surface that tradeoff without moving time.

Before proposing a visit beyond the agreed plan, show the cumulative cost
once, alongside the option to stop. Under the one-request rule, discuss adding
a visit when the person asks to revisit availability. Otherwise show any
unbooked work as unscheduled. Count actual visits since kickoff,
including the current visit if underway. Count a moved visit once. Keep
phone exchanges separate. Give the proposed time and extra minutes, what
the visit could change, and what would wait safely if the person stopped.
If a time budget was agreed, show what remains when known. Distinguish
elapsed visit spans from hands-on minutes. Never infer a budget overrun
from timestamps alone. For example:

> Four reviews so far. A fifth around 9:10 would take about five minutes
> and could let you approve the fix tonight. You can also leave the draft
> for tomorrow. No deadline is at risk.

Permission to continue work does not book a visit. Confirm extra human
time separately. When the person chooses a fix without choosing its timing,
retain the existing schedule and leave any additional visit unscheduled.
Never offer a visit that conflicts with a hard stop or protected time.

## Suggest windows around activities

Use this entry point when the person asks for review times and supplies activities
or durations. Take the horizon from context or state a provisional assumption.
Ask one focused question only if missing information would materially change
the recommendation. Use likely decision points, plausible earliest and latest
readiness, dependencies, reviewer capacity, and hands-on review and wrap-up time.

Preserve fixed appointments, deadlines, and requested uninterrupted durations.
Flexible placement alone does not permit splitting an activity. Compare feasible
placements and favor fewer returns when they achieve comparable progress. Place
reviews where answers can unblock work and independent activity can fill the wait.
Explain one consequential tradeoff. Show a second option only for a meaningful
benefit. If the durations conflict, identify the conflict and offer a feasible
relaxation for the person to choose. Leave unallocated time to the person.

Lead with the usual timeline and a short activity caption. Give one provisional
schedule with exact local times for protected intervals and review windows,
likely ready decisions, and gating assumptions. Ask for acceptance or changes in
one reply. Record the windows as confirmed on acceptance or when the person has
delegated the scheduling choice. Proposing windows grants no new task authority
and creates no calendar event or notification. Continue already-authorized work.
Reserve the full requested duration while leaving the activity itself flexible
unless the person wants an exact appointment. A change of mind or voluntary
early return is not a failure. Use a neutral label for private time.

If readiness slips, first adapt work within the confirmed plan. Use a later
confirmed slot if useful. Preserve activities and show what now fits, what is
blocked, and the next decision the person can influence. Suggest a revised window
only if it offers a meaningful choice, and leave it provisional until agreed.

## Sequence checks, approvals and downstream work

For a version-dependent action, identify the deliverable and revision that
were checked, the environment or source used, the evidence needed, and what
the decision unlocks. For example, a code merge can change the base for another
branch, and a changed report can invalidate a review of a dependent summary.
Use the workflow's actual approval rules and required checks. Keep validation
that can only happen after an action open until its result is observed.

When an authorized change is observed, invalidate only the evidence it affects.
Update dependent tasks, adjust any shared queue, and start eligible checks
using available authorized tools. During reruns, offer an independent action
whose evidence remains valid. If nothing useful fits, show the estimated wait
and offer to resume later. Withdraw an action when a later check makes its
evidence stale or its outcome uncertain. Show the blocker and the next useful
action or stopping point.

Use observed worker progress or mark it unknown. Record human waiting only with
evidence that the person was present and had nothing actionable. Worker idle time,
test duration, and the person's elapsed absence do not establish human waiting.
Failure does not establish that repair has started. Until a report or verified
dispatch establishes that, use **needs repair / start unknown**, not **repairing**.

## Protect capacity and reconcile interruptions

Apply this section where capacity limits or interruptions affect the work.
Distinguish any usage allowances from concurrent reviewer slots. For each
relevant pool, record the host-reported or user-supplied balance, limit warning,
reset, and which coordinator, workers, or tools draw on it. Mark missing facts
unknown. Protect the next human review by deferring optional work that would
consume the capacity it needs. An authorized extra check can run if its slot is
available and every pool needed for its handoff and execution has enough capacity.
Treat a margin as estimated unless the host can actually reserve it.

On interruption, record the affected tasks and last confirmed states, reported
reset if any, and what can still proceed. Arrange one supported check at or
shortly after a known reset. With no wake-up or time, reconcile on the next
available turn. After a limit or suspected sleep, check live task state, current
version and slot owner before acting. A quiet worker may already be active or done.

Resume only authorized unfinished work confirmed still stopped on the current
version, subject to the native gates. Respect explicit user stops. Avoid duplicate
restarts by checking for pending or prior requests for that same work before
dispatch. Request the restart once and verify the task became active. Update the
pending outcome when a live status or report confirms activation. If dispatch or
activation is unclear, record the blocker and check live status before any
further attempt. Record reported reset, first detection and confirmed restart
separately, with unknown times marked. Refresh readiness and the live agenda
whether or not anything restarted.

## Keep one coordinator note

Use `HUMANTEMPO.md` in the project root, or the existing note path agreed for this
assignment. Read before writing. If that path belongs to unrelated work, preserve
it and agree on another path. Keep one concise coordinator-owned note. Workers
report through the coordinator. Without writable project storage, keep a short
resume summary in chat or in a host artifact the person supplies. On a new
session, use the saved summary the person provides and current evidence.

Keep these fields current, using short sections or a table as appropriate.

- Assignment and coordinator session identifier, if the host supplies one.
- Dated review windows with time zone, status (proposed, confirmed, missed,
  completed, or retired), and any flexible end or protected block. Keep original
  and explicitly revised ends separately. Record actual departure when known.
  Track visits so far, which were added, and any agreed human time budget.
- Open decisions with stable question IDs, the blocked work, options,
  recommendation, consequence, and evidence links. Merge repeated reports of the
  same underlying question into one entry, retaining affected workers/tasks.
- Independent work and its actual status, artifact paths, and verification results.
- Forecast ranges and assumptions, last observations, resource order and reasons
  for changes. Include deliverable versions, stale evidence, remaining human
  time budget, and report-delivery/wake-up capability where relevant.
- Human answers and their effect on affected tasks or workers.
- Actual interruptions and causes, plus reminder/delivery status if relevant.
- Live agenda link and kickoff/return snapshots, delegation and per-task counts,
  allowance estimates and sources, and recovery requests and confirmed outcomes.
- A short resume cue naming the exact next action, preview or artifact and tested
  version, outstanding decision, and checks that may go stale. Include the next
  agreed visit if one exists and the independent work that can continue.

Update at meaningful changes, including a prepared agenda, a blocker, changed
availability, a result, or a decision. For readiness, record a timestamp only from
a reliable clock or observed host event and state its source. Otherwise record
timing as unknown. A self-written timestamp alone does not prove earlier readiness.
Keep private work details in this project. Do not automatically commit the note.

On resume, use the cue to check only what matters to the next action. Compare the
saved artifact and tested version with the current deliverable, dependencies and
relevant checks. If a link, version or result changed, update the cue and revalidate
the affected evidence before offering the next click. Lead with the refreshed
picture and make the next valid action or choice easy to find in the agenda.
Carry unresolved questions forward and retire expired windows. Ask for new timing
only when it matters. Update availability without losing decisions or evidence.

## Close each review, including kickoff

As soon as the last current human action is done, deferred or cannot fit,
or the person leaves, replace **Next action** directly above the live
timeline. Do this after kickoff and every review, without waiting for a
sign-off. Make the stopping point and next agreed return the first bold
line. Show what can proceed, what waits and the current contact policy.
If no visit is booked, say so. Keep the first step on return and its
fallback under **What fits in this window**. Keep the three existing
agenda headings. If the agenda is unavailable, show the handoff in chat.

If the person opted into a first-step cue, place one short invitation in
that same block. Leave the answer private. For example:

> **You're done for now. Next review at 7 PM Pacific.**
>
> Checks continue. Approvals wait for you. I'll keep this interval quiet.
>
> If helpful, finish privately: “When I close the agenda, I’ll ___.”

Omit the last line if declined or not requested. Never put personal
activity details in shared records. Require no reply, proof or reminder.
Keep this block visible as workers report progress. Update its facts in
place. Queue later choices below the picture without turning them into
requests to come back. Restore **Next action** when the person returns.
If an early review displaced an activity, preserve the requested duration
and show the revised plan. Keep uncertain intervals quiet until confirmed.
When supported by evidence, say how soon another visit might help. Label
estimates and respect host limits. Under the one-request rule, discuss an added
visit when the person asks to revisit availability. Never make leaving depend
on another approval or the end of a test.

## Work while the person is away

For each confirmed review needing human input, schedule one private check
for its exact end if authorized and supported, even with idle workers. For
10:00–10:30, verify the host's scheduled time is 10:30 on the agreed date
and time zone. Save the window, verified time and handle. Reuse on restart.
On arrival, cancellation, rescheduling or completion, retire the old check.
Cover any replacement window separately.

On wake, reload the current window and attendance. Ignore stale or duplicate
events. An early wake or preparation check cannot establish a missed visit.
If still unattended before the end, keep or restore the single end check.
If the host cannot cover the end, record the gap. If the window has ended
unused, reassess held decisions once against remaining visits and current
permissions, record the result and retire the check.
A missed visit alone never authorizes a reminder, extra request or renewed allowance.
Do not read Slack for attendance. If the check cannot run or attendance is
uncertain, log the gap and reconcile on the next turn. Distinguish a decision
to wait from a period the coordinator never evaluated.

Prepare each question as a concise choice, recommendation with reason, consequence,
and evidence. Save it to the agenda. For an opted-in trial or exception policy,
evaluate plausible interruptions on new evidence before pausing. Follow
[the interruption policy](references/exceptions.md), including decisions to hold.
Only the coordinator may alert. If the native Slack route and same-session
scheduling are verified, follow the [reply checks](references/slack-mcp.md#check-every-five-minutes-only-while-a-question-is-open)
while a sent question remains open. Continue authorized independent work and
check its result. Keep routine status chatter out of the conversation while the person
is away. If all remaining work is blocked, save a clear resumption point and pause.
Do not spin, sleep until the window, or promise unattended execution the host cannot
provide. When the assignment is complete, retire its availability.

Preserve native permission and approval checks. If an operation would demand an
immediate permission prompt, defer it when practical and record the blocked step.
Record any actual prompt or other interruption and its cause. The review window
does not authorize additional external actions or permission bypasses.

For multiple sessions, use only orchestration tools actually available and
authorized in this host. Assign workers a bounded task, dependencies, and a route
to report evidence and blockers to this coordinator. Workers need no copy of this
skill. Collect their reports into the same agenda, then convey the person's answer
to affected workers through that transport. Claim dispatch, receipt, completion,
or propagation only when verified. A pasted worker report is supplied evidence,
not proof of live worker activity. Without transport, coordinate in-session work
items and state the visibility limit rather than inventing worker messages.

## Deliver one review and resume

At the person's return, retire pending Slack checks before reviewing unresolved
choices. A phone reply alone does not mean the person has returned to work.
Refresh the note and live agenda against current evidence.
Lead the review with the picture and the next valid action. Ask once per unresolved
choice through the coordinator. Reuse prepared material and distinguish anything
added after the return. Record answers, resume affected work, and verify results.
For workers, distinguish an answer saved locally from confirmed delivery.

For an exploratory trial, after the picture and time-critical decisions, offer
one optional debrief inside the review. Ask what helped or hindered starting,
whether time felt like their own, and whether having an alert option reduced
checking or made it harder to relax. Review sent and held candidates against
the person's judgment. For phone decisions, ask whether they could continue
the activity and how much time it took to resume. Include the number of reply
checks in the trial note. Skip repeated or unanswered prompts. Do not infer the
person's experience from a gap in messages.

The portable fallback is an agenda ready to retrieve in this conversation. If the
person wants a reminder and a verified native facility exists, use it within the
requested scope and record the confirmed schedule. Distinguish agenda prepared,
reminder scheduled, and notification actually delivered. Without that facility,
explain once that the person should return and request the review. Do not promise
a timed message, infer delivery from scheduling, or infer human review duration
from message timestamps.
