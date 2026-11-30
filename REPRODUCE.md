# Reproduce the HumanTempo simulations

Run these commands from the source root. Verified on Windows build 26300 with Python
3.12.14 and SimPy 4.1.2. Use the environment's Python directly if you prefer
to skip activation.

```sh
python -m venv .venv
```

Activate with `source .venv/bin/activate` on POSIX or
`& .\.venv\Scripts\Activate.ps1` in PowerShell. Then run:

```sh
python -m pip install -r requirements.txt
python -m agent_review_sim scenarios/iui-figure-3.json
python -m unittest discover -s tests -v
```

The default Batching rule serves reviews inside staffed windows. With one
worker, A-first runs A through minute 20. B first reaches approval at minute
30 and resumes at minute 32, so it just misses the window ending at 42. The
next joint acceptance is 60–62. B-first reaches approval at 10–12. A runs
until 30 while that approval is available, so B can finish at 40 and both
tasks are accepted at 42. Both orders use two separate two-minute reviews.
Entering and leaving each produces four switches, for four active review
minutes in either order.

Copy `scenarios/iui-figure-3.json` to `scratch/iui-later-window.json`, creating
`scratch/` first. In the last object of `windows` (ID `window-60`), change only
`"start": 60` to `"start": 70` and `"end": 62` to `"end": 72`. Keep the ID.

```sh
python -m agent_review_sim scratch/iui-later-window.json --trace
```

| Last review window | A-first accepted | B-first accepted | Switches per order | Review minutes per order |
|---|---:|---:|---:|---:|
| 60–62 | 62 | 42 | 4 | 4 |
| 70–72 | 72 | 42 | 4 | 4 |

Next try `workers`, stage and approval dependencies (`after` and
`ready_after`), review windows, review durations, and duration variability
(`spread_transfer` in a copy of the study inputs). Keep edited inputs and
generated results separate from the frozen files. [Scenario](scenarios/iui-figure-3.json)

For the local browser example, run `python -m agent_review_sim.browser` and
open the loopback URL printed by the server. It shows synthetic activity for
two scheduling policies.

## One command for the frozen run

`--output` must name a directory that does not exist. The quick command copies
and edits the example and saves both traces. The full command additionally
regenerates and compares the four studies. Install the optional plotting
dependency for Figure 1.

```sh
python tools/reproduce.py --output scratch/quick
python -m pip install -r requirements-figures.txt
python tools/reproduce.py --full --figure --output scratch/paper
```

Omit `--figure` to run all studies with SimPy alone. For a quick figure,
use `--figure` without `--full` to render from the bundled Figure 1 draw.
The full command renders from its regenerated trace. The renderer writes
PNG, PDF, and a machine-readable check of the caption facts. Plotting was
verified with Matplotlib 3.10.7.

The driver invokes the existing `agent_review_sim.study`,
`duration_study select` and `evaluate`, `intermediate_study select` and
`evaluate`, and `quota_study` modules using the manifests in `experiments/`.
Each selected plan is regenerated before its fresh evaluation run. The
driver checks integer counts and structure exactly, and checks summary floats
with absolute tolerance 1e-9. It hashes decoded, key-sorted JSON Lines in
record order, including event sequences. That compares the entire decoded
trace while allowing different gzip headers or JSON key order. The expected
digests come from the previously saved outputs. The program reports failures
without changing the references.

On an AMD Ryzen AI 7 350 Windows workstation, the quick run took 0.26 s.
The four studies took 4.17, 28.55, 54.49, and 0.88 s respectively, about 88 s
combined before plotting. Output directories contain `timings.json`.

## Follow a number to its draw

The [artifact index](ARTIFACTS.md) lists the seeds and policies. Summaries
are grouped by setting or allowance. Match the `setting` or `condition`
and `seed` in the corresponding regenerated `runs.jsonl.gz` row. Inspect
`outcomes` for per-policy measures and `runs` for the detailed events.
Forecast seed ranges and evaluation ranges do not overlap. The trace clocks
use seconds in the studies and minutes in the introductory scenario.
Aggregated effort and delays are labeled in their stated units. See the
[frozen protocols](ARTIFACTS.md#frozen-studies) for the metric definitions.
