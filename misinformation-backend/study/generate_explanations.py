"""Build a fresh, study-readable cache from model calls or saved experiment exports."""
import argparse
import asyncio
import csv
import json
import os
import sys
from pathlib import Path
from shutil import rmtree
from uuid import uuid4

from study_cases import CACHE_FILE, STUDY_CASES

HERE = Path(__file__).resolve().parent
TECHNICAL = HERE.parent / "technical"
STRATA = {0: "pof", 1: "false", 4: "mostly_true", 5: "true"}


def ready(output):
    if not isinstance(output, dict) or not output.get("trace"):
        return False
    conclusion = output.get("conclusion") or {}
    return (conclusion.get("judgement_rating") in (0, 1)
            and bool(conclusion.get("judgement_reason_short"))
            and bool(conclusion.get("judgement_reason")))


def read_export(source, source_file, selections):
    records = {}
    for group in set(selections.values()):
        path = source / group / source_file
        for entry in json.loads(path.read_text(encoding="utf-8")):
            post = entry["input"]["dp_id"]
            if selections.get(post) == group and post not in records and ready(entry.get("output")):
                records[post] = {"input": {"dp_id": post}, "output": entry["output"]}
    return records


async def generate(selections, input_dir):
    os.environ["FEATURE_REPRESENTATION"] = "semantic"
    directory = input_dir or TECHNICAL / "data"
    os.environ["XAI_DATA_DIR"] = str(directory)
    os.environ["RF_CSV"] = str(directory / "semantic_predictions.csv")
    sys.path.insert(0, str(TECHNICAL))
    os.chdir(TECHNICAL)
    from experiment_workflow import experiment_workflow

    records = {}
    for post in selections:
        output = await experiment_workflow({"dp_id": post})
        if not ready(output):
            raise ValueError(f"The model produced an incomplete assessment for case {post}")
        records[post] = {"input": {"dp_id": post}, "output": output}
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("quantitative", "qualitative", "analysis"), required=True)
    parser.add_argument("--output", type=Path, required=True, help="New cache directory. Must not already exist.")
    parser.add_argument("--from-exports", type=Path, help="Read exported Phoenix arrays instead of calling the generator.")
    parser.add_argument("--source-file", help="Repetition filename inside each source stratum, e.g. exp-1.json.")
    parser.add_argument("--case-id", type=int, help="Generate only this study case for a smoke test.")
    parser.add_argument("--input-dir", type=Path, help="Use a rebuilt RF table and matching XAI files for this mode.")
    args = parser.parse_args()
    target = args.output.resolve()
    if target.exists():
        parser.error("Choose a new output directory to preserve existing assessments.")
    if args.source_file and (not args.from_exports or Path(args.source_file).name != args.source_file):
        parser.error("--source-file takes a filename and requires --from-exports.")
    if args.input_dir and args.from_exports:
        parser.error("--input-dir is for model generation. Export conversion reads existing assessments.")
    interface = "quantitative" if args.mode == "analysis" else args.mode
    case_ids = STUDY_CASES[interface]
    if args.case_id is not None:
        if args.case_id not in case_ids:
            parser.error("--case-id must belong to the selected study interface.")
        case_ids = (args.case_id,)
    with (HERE / "data/semantic_predictions.csv").open(encoding="utf-8", newline="") as handle:
        labels = {int(row["id"]): int(row["label"]) for row in csv.DictReader(handle)}
    selections = {post: STRATA[labels[post]] for post in case_ids}
    filename = CACHE_FILE["qualitative" if args.mode == "analysis" else interface]
    if args.from_exports:
        records = read_export(args.from_exports.resolve(), args.source_file or filename, selections)
    else:
        directory = args.input_dir.resolve() if args.input_dir else None
        records = asyncio.run(generate(selections, directory))
    missing = sorted(selections.keys() - records.keys())
    if missing:
        parser.error(f"Missing or incomplete assessments for {len(missing)} selected cases: {missing}")

    target.parent.mkdir(parents=True, exist_ok=True)
    cache = target.parent / f".{target.name}.{uuid4().hex}.tmp"
    cache.mkdir(mode=0o777 if os.name == "nt" else 0o700)
    try:
        for group in STRATA.values():
            group_dir = cache / group
            group_dir.mkdir(parents=True)
            rows = [records[post] for post in selections if selections[post] == group]
            (group_dir / filename).write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
        cache.rename(target)
    finally:
        if cache.exists():
            rmtree(cache)
    print(f"Wrote {len(records)} assessments for {args.mode} to {target}")


if __name__ == "__main__":
    main()
