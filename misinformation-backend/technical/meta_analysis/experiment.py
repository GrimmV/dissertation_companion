"""Select divergent Phoenix cases and obtain a fresh diagnosis for each selected case."""
import argparse
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from workflow_settings import OUTPUT_DIR, RF_CSV
from experiment_setup import assess_case


def experiment(run, labels):
    cases = []
    for example in json.loads(run.read_text(encoding="utf-8")):
        case = labels.loc[example["input"]["dp_id"]]
        # The RF uses three classes. The six reference levels map to consecutive pairs.
        reference_label = int(case["label"]) // 2
        output = example["output"]
        trace = [
            {field: value for field, value in step.items()
             if field not in ("module_output", "laymans_summary")}
            for step in output["trace"]
        ]
        cases.append(assess_case(trace, reference_label, int(case["prediction"]),
                                 output["conclusion"]["judgement_rating"]))
    return cases


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runs", nargs="+", type=Path, help="Selected <stratum>/exp-<number>.json files")
    parser.add_argument("--output", type=Path, default=OUTPUT_DIR / "divergence.json")
    args = parser.parse_args()
    labels = pd.read_csv(RF_CSV, usecols=["id", "prediction", "label"]).set_index("id", verify_integrity=True)
    results = {}
    for run in args.runs:
        key = f"{run.parent.name}/{run.name}"
        if key in results:
            parser.error(f"Duplicate experiment key: {key}")
        results[key] = experiment(run, labels)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {args.output}")
