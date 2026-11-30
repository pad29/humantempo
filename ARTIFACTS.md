# Paper artifact index

The studies evaluate policies on synthetic workloads. Switch Count measures
transitions into and out of review, rather than context switching inferred
from chat. Other measures include accepted goals, hold time, full-horizon
and pending-work review-free gaps, active review minutes, and effort.

## Frozen studies

| Paper item | Inputs and policies | Evaluation seeds | References |
|---|---|---|---|
| Initial policy comparison | [Eight-condition protocol](experiments/chi-main-protocol.md). Immediate, Batching, and deterministic point-plan Optimized. Predictable/uncertain durations crossed with two workload graphs and two review capacities. | 2026111000–2026111511, 512 shared draws per condition. Separate stress rows. | [Summary](reference/chi-main-study/summary.json) |
| Table 2 | [Duration-aware protocol](experiments/chi-duration-aware-protocol.md). Batching, Point forecast, and Duration aware. 256 forecast draws per condition starting at 2026112000. | 2026113000–2026113511, 512 fresh draws per condition in eight conditions. | [Plans](reference/chi-duration-aware/plans.json) · [Summary](reference/chi-duration-aware/summary.json) |
| Table 3 and Figure 1 | [Intermediate-review protocol](experiments/chi-intermediate-review-protocol.md). Same three policies across final-only, early and late checkpoint graphs. 256 forecast draws starting at 2026115000. | 2026116000–2026116511. Figure 1 is early draw 2026116002. | [Plans](reference/chi-intermediate-review/plans.json) · [Summary](reference/chi-intermediate-review/summary.json) · [Figure draw](reference/figure-1-draw.json) · [Rendered figure](reference/figure-1.png) |
| Shared-quota follow-up | [Quota protocol](experiments/chi-quota-protocol.md). Ample/scarce allowance crossed with reserve off/on. | 2026114000–2026114511, 512 draws. | [Summary](reference/chi-quota/summary.json) |

The full run writes formatted Table 2 and Table 3 cells. Table 2 has mean
switches and mean goals accepted out of four. Table 3 adds incomplete-run
counts. Figure 1 uses matched seconds and reviews under the early checkpoint.
Both panels accept four goals at minute 61 using eight review minutes and the
same worker time. Planned dispatch groups the specification, exploration and
checkpoint reviews at minutes 30–35. Batching gives 10 switches in this draw,
whereas the planned order gives 6. The early graph averages 7.02 versus 6.52
switches over its 512 draws.

With scarce allowance, reservation reduced quota-missed windows from 713 to
zero across the 512 draws. Mean goals accepted rose from 3.16 to 3.73.
Exploration started 23.09 minutes later on average and 0.71 fewer stages
completed before refill. The ample-reserve outcomes matched on every draw.

## Timing provenance

The [aggregate summary](calibration/copilot-timing-summary.json) covers a
single GitHub Copilot Coding Agent shard with 500 sessions and 1,982 turns,
of which 1,686 had usable endpoint-filtered timings. P50 and P90 of the union
of model and tool-batch busy time inform lognormal spread ratios. Read/planning
informs exploration and specification, pooled turns inform documentation,
and named edits inform implementation. The modeled predictable and uncertain
spreads use one-quarter and one-half of the mapped log ratio respectively.

The absolute stage medians, mappings, transfer factors, independent lognormal
sampling, workload graphs, prescribed approvals, windows, deadlines, worker
count and two-minute active review service are modeling assumptions. The
checkpoint graphs split the two-minute final review into one minute at a
checkpoint and one at acceptance. Elapsed inter-turn gaps do not measure
active human review. Raw trace calibration is optional and has no additional
Python dependency. The frozen runs consume the bundled summary.
[Retrieval, hash and attribution](THIRD_PARTY_NOTICES.md#optional-calibration)

## Other evidence

- **Task characterization.** Targeted literature synthesis of coding work,
  correction, clarification, retry and human decision events. Units and samples
  differ across sources. These links provide source material without
  republishing excerpt cards, transcripts, or datasets. [Anthropic Claude Code
  expertise](https://www.anthropic.com/research/claude-code-expertise) ·
  [SWE-chat v2](https://arxiv.org/html/2604.20779v2) ·
  [Copilot characterization v1](https://arxiv.org/html/2608.00101v1) ·
  [TraceLab v2](https://arxiv.org/html/2606.30560v2)
- **Scripted replay.** The [skill guide](TRY-THE-SKILL.md) includes a fictional exercise.
  Earlier orchestrator adapters, native approval experiments, and terminal
  worker workflows are outside this reproduction package.
- **Field observations.** The manuscript describes first-person use of the
  skill. The package keeps the skill and its fictional graphics. The account,
  notes, real projects, transcripts, and screenshots were not included.
