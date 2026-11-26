"""Export the experiment runs for the configured feature representation."""
import argparse
import json
import os

import requests

from workflow_settings import OUTPUT_DIR, REPRESENTATION


STRATA = ("pof", "false", "mostly_false", "half_true", "mostly_true", "true")


def get_json(session, url, **params):
    response = session.get(url, params=params, timeout=60)
    response.raise_for_status()
    return response.json()


def datasets(session, base):
    cursor = None
    while True:
        page = get_json(session, f"{base}/v1/datasets", cursor=cursor)
        yield from page["data"]
        cursor = page.get("next_cursor")
        if not cursor:
            return


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-cases", type=int, help="Use the same case limit as the generation run.")
    args = parser.parse_args()
    if args.max_cases is not None and args.max_cases < 1:
        parser.error("--max-cases must be positive")
    suffix = f"_first_{args.max_cases}" if args.max_cases else ""
    names = {f"misinformation_{REPRESENTATION}_{label}{suffix}": label for label in STRATA}
    destination = OUTPUT_DIR / f"experiments{suffix}"
    base = os.environ["PHOENIX_REST_URL"].rstrip("/")
    count = 0
    with requests.Session() as session:
        for dataset in datasets(session, base):
            label = names.get(dataset["name"])
            if label is None:
                continue
            experiments = get_json(session, f"{base}/v1/datasets/{dataset['id']}/experiments")["data"]
            for number, run in enumerate(sorted(experiments, key=lambda item: item["created_at"]), start=1):
                records = get_json(session, f"{base}/v1/experiments/{run['id']}/json")
                path = destination / label / f"exp-{number}.json"
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
                count += 1
    if count == 0:
        parser.exit(1, "No matching experiment runs found in Phoenix. Check the case limit and representation.\n")
    print(f"Exported {count} runs to {destination}")


if __name__ == "__main__":
    main()
