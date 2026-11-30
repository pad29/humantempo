"""Summarize agent timing in the pinned Copilot metadata shard."""

import argparse
import gzip
import json
import math
from collections import Counter, defaultdict
from datetime import datetime
from hashlib import sha256
from pathlib import Path
from statistics import median, quantiles

SHARD = "date=2026-06-01/shard-0000.jsonl.gz"
SHA256 = "8004cdf1382a699590d96be4bcbb919213e56781d6fed2c21dc9d476ee82e205"
RELEASE = "https://github.com/Azure/AzurePublicDataset/releases/tag/ghcp-coding-agent-2026"
READ_PLAN = {
    "get_file", "read_file", "get_currentfile", "code_search", "file_search", "text_search",
    "find_symbol", "get_symbols_by_name", "get_projects_in_solution", "get_files_in_project",
    "plan", "update_plan_progress", "finish_plan",
}
EDIT = {
    "replace_string_in_file", "multi_replace_string_in_file", "apply_patch", "create_file",
    "edit_file", "remove_file",
}
VERIFY = {"run_build", "run_tests"}
NAMED_TOOLS = READ_PLAN | EDIT | VERIFY


def classify(batches: list[dict]) -> str:
    names = set()
    failed = set()
    retried = False
    for batch in sorted(batches, key=lambda item: item["timestamp"]):
        calls = batch["function_calls"]
        names.update(call["name"] for call in calls)
        retried |= any(call["status"] == 1 and call["name"] in failed for call in calls)
        failed.update(
            call["name"] for call in calls if call["status"] == 2 and call["name"] in NAMED_TOOLS
        )
    if retried:
        return "retry_proxy"
    if names & EDIT:
        return "edit"
    if names & VERIFY:
        return "verification"
    if names and names <= READ_PLAN:
        return "exploration_planning"
    return "unclassified"


def span(event: dict) -> tuple[float, float]:
    start = datetime.fromisoformat(event["timestamp"].replace("Z", "+00:00")).timestamp()
    duration = event["duration_ms"] / 1000
    if not math.isfinite(duration) or duration < 0:
        raise ValueError("invalid duration")
    return start, start + duration


def busy_time(intervals: list[tuple[float, float]]) -> float:
    total = previous_end = 0.0
    for start, end in sorted(intervals):
        total += max(0.0, end - max(start, previous_end))
        previous_end = max(end, previous_end)
    return total


def summarize(values: list[float]) -> dict:
    if not values:
        return {"n": 0, "p50": None, "p90": None}
    p90 = quantiles(values, n=10, method="inclusive")[8] if len(values) > 1 else values[0]
    return {"n": len(values), "p50": round(median(values), 3), "p90": round(p90, 3)}


def audit(shard: Path) -> dict:
    if sha256(shard.read_bytes()).hexdigest() != SHA256:
        raise ValueError("shard hash does not match the pinned release member")
    timed = defaultdict(list)
    excluded = Counter()
    positive_gaps = []
    examples = {}
    sessions = turns = 0
    with gzip.open(shard, "rt", encoding="utf-8") as stream:
        for sessions, line in enumerate(stream, 1):
            session = json.loads(line)
            prior_end = None
            for turn_number, turn in enumerate(session["turns"], 1):
                turns += 1
                calls = turn["llm_calls"]
                batches = turn["tool_batches"]
                if not calls:
                    excluded["no_model_calls"] += 1
                    prior_end = None
                    continue
                try:
                    model = [span(event) for event in calls]
                    tool = [span(event) for event in batches]
                except (AttributeError, KeyError, TypeError, ValueError):
                    excluded["invalid_timing"] += 1
                    prior_end = None
                    continue
                start = min(begin for begin, _ in model + tool)
                end = max(stop for _, stop in model + tool)
                first = min(calls, key=lambda event: event["timestamp"])
                last = max(calls, key=lambda event: event["timestamp"])
                if first["initiator_type"] != "user" or last["result"] != "Success":
                    excluded["missing_user_start_or_successful_final_call"] += 1
                    prior_end = None
                    continue
                next_user_call = min(begin for begin, _ in model)
                if prior_end is not None and next_user_call > prior_end:
                    positive_gaps.append(next_user_call - prior_end)
                prior_end = end

                label = classify(batches)
                row = (sessions, end - start, busy_time(model), busy_time(tool), busy_time(model + tool))
                timed["all"].append(row)
                timed[label].append(row)
                if label != "unclassified" and label not in examples:
                    examples[label] = {"session_line": sessions, "turn": turn_number}

    return {
        "release": RELEASE,
        "archive": "date.2026-06-01.tar.gz",
        "shard": SHARD,
        "shard_sha256": SHA256,
        "sessions": sessions,
        "turns": turns,
        "excluded_turns": dict(sorted(excluded.items())),
        "unit": "seconds",
        "cohorts": {
            label: {
                "sessions": len({row[0] for row in rows}),
                "elapsed": summarize([row[1] for row in rows]),
                "model_busy": summarize([row[2] for row in rows]),
                "tool_busy": summarize([row[3] for row in rows]),
                "model_or_tool_busy": summarize([row[4] for row in rows]),
            }
            for label, rows in sorted(timed.items())
        },
        "positive_interturn_gap": summarize(positive_gaps),
        "audit_examples": dict(sorted(examples.items())),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("shard", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = json.dumps(audit(args.shard), indent=2) + "\n"
    if args.output is None:
        print(result, end="")
    else:
        args.output.write_text(result, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
