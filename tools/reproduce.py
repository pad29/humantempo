"""Run the editable example or regenerate the frozen HumanTempo studies."""

import argparse
import gzip
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys
from time import perf_counter


ROOT = Path(__file__).resolve().parents[1]
STUDIES = (
    ("chi-main-study", "study", False),
    ("chi-duration-aware", "duration_study", True),
    ("chi-intermediate-review", "intermediate_study", True),
    ("chi-quota", "quota_study", False),
)


def json_file(path):
    return json.loads(path.read_text(encoding="utf-8"))


def invoke(*args, capture=False):
    return subprocess.run(
        [sys.executable, *map(str, args)], cwd=ROOT, check=True,
        capture_output=capture, text=True, encoding="utf-8",
    ).stdout


def quick(output):
    original = ROOT / "scenarios/iui-figure-3.json"
    edited = json_file(original)
    edited["windows"][-1].update(start=70, end=72)
    copy = output / "iui-figure-3-later-window.json"
    copy.write_text(json.dumps(edited, indent=2) + "\n", encoding="utf-8")
    for label, path in (("original", original), ("later-window", copy)):
        result = invoke("-m", "agent_review_sim", path, "--trace", capture=True)
        runs = json.loads(result)["runs"]
        a_end = 62 if label == "original" else 72
        for order, end in (("A-first", a_end), ("B-first", 42)):
            metrics = runs[order]["metrics"]
            if (metrics["all_accepted_at"], metrics["switch_count"], metrics["review_time"]) != (end, 4, 4):
                raise ValueError(f"Quick example mismatch for {label}, {order}")
        (output / f"{label}.json").write_text(result, encoding="utf-8")


def compare(expected, actual, key="root"):
    if isinstance(expected, dict) and isinstance(actual, dict) and expected.keys() == actual.keys():
        for name in expected:
            compare(expected[name], actual[name], f"{key}.{name}")
    elif isinstance(expected, list) and isinstance(actual, list) and len(expected) == len(actual):
        for index, (left, right) in enumerate(zip(expected, actual)):
            compare(left, right, f"{key}[{index}]")
    elif type(expected) is float and type(actual) is float:
        if not math.isclose(expected, actual, rel_tol=0, abs_tol=1e-9):
            raise ValueError(f"Numerical mismatch at {key}: {expected} vs {actual}")
    elif type(expected) is not type(actual) or expected != actual:
        raise ValueError(f"Value or structure mismatch at {key}")


def check_trace(path, expected):
    digest = hashlib.sha256()
    rows = 0
    with gzip.open(path, "rt", encoding="utf-8") as stream:
        for line in stream:
            payload = json.dumps(json.loads(line), sort_keys=True, separators=(",", ":"), ensure_ascii=False)
            digest.update((payload + "\n").encode("utf-8"))
            rows += 1
    if {"rows": rows, "decoded_sha256": digest.hexdigest()} != expected:
        raise ValueError(f"Decoded trace mismatch: {path}")


def full(output):
    references = ROOT / "reference"
    digests = json_file(references / "trace-digests.json")
    timings = {}
    for name, module, needs_selection in STUDIES:
        started = perf_counter()
        manifest = ROOT / "experiments" / f"{name}.json"
        folder = output / name
        command = ("-m", f"agent_review_sim.{module}")
        if needs_selection:
            plan = folder / "plans.json"
            invoke(*command, "select", manifest, "--output", plan)
            compare(json_file(references / name / "plans.json"), json_file(plan))
            invoke(*command, "evaluate", manifest, "--selections", plan, "--output", folder)
        else:
            invoke(*command, manifest, "--output", folder)
        compare(json_file(references / name / "summary.json"), json_file(folder / "summary.json"))
        check_trace(folder / "runs.jsonl.gz", digests[name])
        timings[name] = round(perf_counter() - started, 2)
        print(f"{name}: matched reference summary and decoded trace ({timings[name]} s)", flush=True)
    write_paper_tables(output)
    return timings


def write_paper_tables(output):
    expected = json_file(ROOT / "reference/paper-cells.json")
    policies = ("batching", "point_forecast", "duration_aware")
    lines = ["# Paper tables", ""]
    for study, title, count in (("chi-duration-aware", "Table 2", False),
                                ("chi-intermediate-review", "Table 3", True)):
        settings = json_file(output / study / "summary.json")["settings"]
        lines.extend([
            f"## {title}", "",
            "Each cell gives switches / accepted goals" + (" / incomplete draws." if count else "."),
            "", "| Setting | Batching | Point forecast | Duration aware |", "|---|---:|---:|---:|",
        ])
        for setting, expected_cells in expected[study].items():
            data = settings[setting]
            cells = []
            for policy in policies:
                means = data["policy_means"][policy]
                cell = f"{means['switches']['mean']:.2f} / {means['goals_accepted']['mean']:.3f}"
                if count:
                    cell += f" / {round(means['incomplete_run']['mean'] * data['replicates'])}"
                cells.append(cell)
            if cells != expected_cells:
                raise ValueError(f"{title} displayed cells differ for {setting}")
            lines.append("| " + " | ".join((setting, *cells)) + " |")
        lines.append("")
    (output / "paper-tables.md").write_text("\n".join(lines), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path, help="new output directory")
    parser.add_argument("--full", action="store_true", help="also run all frozen paper studies")
    parser.add_argument("--figure", action="store_true", help="render Figure 1 with optional dependencies")
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    started = perf_counter()
    quick(output)
    timings = {"quick": round(perf_counter() - started, 2)}
    if args.full:
        timings.update(full(output))
    if args.figure:
        source = output / "chi-intermediate-review/runs.jsonl.gz" if args.full else ROOT / "reference/figure-1-draw.json"
        invoke(ROOT / "tools/figure_one.py", source, "--output", output / "figure-1")
    (output / "timings.json").write_text(json.dumps(timings, indent=2) + "\n", encoding="utf-8")
    print(f"Outputs: {output}")


if __name__ == "__main__":
    main()
