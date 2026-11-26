"""Stage a newly computed forest table and all five XAI inputs for the experiment runner."""
import argparse
from pathlib import Path
import shutil
import tempfile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("representation", choices=["semantic", "linguistic"])
    parser.add_argument("--destination", type=Path, required=True, help="A new directory for this computed condition.")
    args = parser.parse_args()
    component = Path(__file__).resolve().parent
    condition_dirs = {"semantic": "data_tone", "linguistic": "data_features"}
    source = component / condition_dirs[args.representation]
    rf_name = f"{args.representation}_predictions.csv"
    suffix = "_features" if args.representation == "linguistic" else ""
    files = {rf_name: rf_name}
    for stem in ("shap", "confusion", "metrics", "feature_importance", "pdp"):
        files[f"{stem}{suffix}.csv"] = f"{stem}.csv"
    missing = [name for name in files if not (source / name).is_file()]
    if missing:
        parser.error(f"Run RF training and XAI export first. Missing in {source}: {', '.join(missing)}")
    destination = args.destination.resolve()
    if destination.exists():
        parser.error(f"Choose a new destination directory. Already present: {destination}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as work:
        staged = Path(work) / "inputs"
        staged.mkdir()
        for source_name, dest_name in files.items():
            shutil.copyfile(source / source_name, staged / dest_name)
        staged.rename(destination)
    print(f"Staged {len(files)} files in {destination}. Set XAI_DATA_DIR to that directory.")


if __name__ == "__main__":
    main()
