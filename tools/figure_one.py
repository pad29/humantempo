"""Draw the paper's early-checkpoint Figure 1 from simulated event records."""

import argparse
import gzip
import json
from pathlib import Path


SEED = 2026116002
STAGES = {
    "explore": ("EXP", "#147477"),
    "document": ("DOC", "#65529e"),
    "specify": ("SPEC", "#386bb0"),
    "implement": ("I1", "#87500c"),
    "implement-continue": ("I2", "#87500c"),
}


def load_draw(path):
    if path.suffix == ".gz":
        with gzip.open(path, "rt", encoding="utf-8") as stream:
            matches = [r for r in map(json.loads, stream)
                       if r["setting"] == "early" and r["seed"] == SEED]
        if len(matches) != 1:
            raise ValueError(f"Expected exactly one early draw with seed {SEED}")
        return matches[0]
    draw = json.loads(path.read_text(encoding="utf-8"))
    if (draw["setting"], draw["seed"]) != ("early", SEED):
        raise ValueError("Expected the frozen early-checkpoint draw")
    return draw


def intervals(events, kinds, key):
    start_kind, end_kind = kinds
    open_events = {}
    spans = []
    for event in events:
        if event["kind"] == start_kind:
            open_events[event[key]] = event
        elif event["kind"] == end_kind:
            start = open_events.pop(event[key])
            spans.append({**start, "end": event["time"]})
    if open_events:
        raise ValueError(f"Unfinished intervals: {list(open_events)}")
    return spans


def render(draw, output):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch

    expected_reviews = {
        "batching": [(647, 767), (959, 1079), (1800, 1920), (2037, 2097), (3600, 3660)],
        "point_forecast": [(959, 1079), (1800, 1920), (1920, 2040), (2040, 2100), (3600, 3660)],
    }
    if draw["runs"]["point_forecast"] != draw["runs"]["duration_aware"]:
        raise ValueError("The planned policies should share the same trace for this draw")
    fig, axes = plt.subplots(2, 1, figsize=(10.5, 4.2), sharex=True, layout="constrained")
    checks = {}
    for ax, (policy, name) in zip(axes, (("batching", "Batching"), ("point_forecast", "Planned dispatch"))):
        events = draw["runs"][policy]["events"]
        stages = intervals(events, ("stage_started", "stage_completed"), "stage_id")
        reviews = intervals(events, ("review_started", "review_completed"), "review_id")
        windows = intervals(events, ("window_opened", "window_closed"), "window_id")
        accepted = [e for e in events if e["kind"] == "task_accepted"]
        active = sum(e["end"] - e["time"] for e in reviews)
        work = sum(e["end"] - e["time"] for e in stages)
        observed_reviews = [(e["time"], e["end"]) for e in reviews]
        if (observed_reviews != expected_reviews[policy] or len(accepted) != 4
                or max(e["time"] for e in accepted) != 3660 or active != 480 or work != 3083):
            raise ValueError(f"Caption check failed for {policy}")
        checks[policy] = {
            "reviews_seconds": [
                {"id": e["review_id"], "start": e["time"], "end": e["end"]} for e in reviews
            ],
            "accepted": {e["task_id"]: e["time"] for e in accepted},
            "worker_seconds": work,
            "active_review_seconds": active,
            "switches": draw["outcomes"][policy]["switches"],
        }
        for window in windows:
            ax.axvspan(window["time"] / 60, window["end"] / 60, color="#fae6ed", linewidth=0, zorder=0)
        for stage in stages:
            label, color = STAGES[stage["stage_id"]]
            start, end = stage["time"] / 60, stage["end"] / 60
            lane = 3 - stage["worker"]
            ax.barh(lane, end - start, left=start, height=.45, color=color)
            ax.text((start + end) / 2, lane, label, ha="center", va="center", color="white", fontsize=8)
        for review in reviews:
            start, end = review["time"] / 60, review["end"] / 60
            ax.barh(0, end - start, left=start, height=.45, color="#a43466")
        ax.axvline(61, color="#484454", linestyle="--", linewidth=1)
        ax.text(61.6, 2, "All accepted", fontsize=9, va="center", color="#484454")
        ax.set_title(name, loc="left", fontweight="semibold")
        ax.set_yticks([0, 1, 2], ["Review", "Worker 2", "Worker 1"])
        ax.set_ylim(-.5, 2.65)
        ax.tick_params(axis="y", length=0)
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
    axes[-1].set_xlim(0, 90)
    axes[-1].set_xlabel("Simulated time (minutes)")
    axes[0].legend(handles=[Patch(facecolor="#fae6ed", label="Review window"),
                            Patch(facecolor="#a43466", label="Active review")],
                   loc="upper right", frameon=False)
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output.with_suffix(".png"), dpi=160)
    fig.savefig(output.with_suffix(".pdf"))
    plt.close(fig)
    output.with_suffix(".json").write_text(json.dumps(checks, indent=2) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trace", type=Path, help="frozen draw JSON or regenerated JSONL.gz")
    parser.add_argument("--output", type=Path, required=True, help="output filename prefix")
    args = parser.parse_args()
    render(load_draw(args.trace), args.output)


if __name__ == "__main__":
    main()
