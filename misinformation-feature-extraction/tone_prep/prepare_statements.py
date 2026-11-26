"""Build the balanced 240-statement study table from the included local CSVs."""
from pathlib import Path

import pandas as pd


def sample_per_label(frame, count):
    # Each label starts with the same seed. Preserve the resulting order for ID assignment.
    return pd.concat(
        [group.sample(n=count, random_state=42) for _, group in frame.groupby("label")],
        ignore_index=True,
    )


def main():
    directory = Path(__file__).resolve().parent
    batches = pd.concat(
        [pd.read_csv(directory / f"input_batch_{batch}.csv") for batch in (1, 2)],
        ignore_index=True,
    ).rename(columns={"name": "speaker"})
    pool = pd.read_csv(directory / "input_pool.csv")
    pool["avatar"] = None

    per_label = int(batches["label"].value_counts().min())
    combined = pd.concat(
        [sample_per_label(batches, per_label), sample_per_label(pool[batches.columns], per_label)],
        ignore_index=True,
    )
    combined["id"] = combined.index
    statements = sample_per_label(combined, 40)
    output = directory / "statements.csv"
    statements.to_csv(output, index=False)
    print(f"Wrote {len(statements)} statements to {output.name}")


if __name__ == "__main__":
    main()
