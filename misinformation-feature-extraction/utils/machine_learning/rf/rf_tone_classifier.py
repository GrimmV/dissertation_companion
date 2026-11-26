from sklearn.ensemble import RandomForestClassifier
import argparse
from pathlib import Path
import pickle

import pandas as pd


def _relabel(x):
    if x in [0, 1]:
        return 0
    elif x in [2, 3]:
        return 1
    elif x in [4, 5]:
        return 2
    raise ValueError("Expected integer labels from 0 to 5.")


def prediction_parser():
    parser = argparse.ArgumentParser(description="Fit the study random forest and export its predictions on the supplied rows.")
    parser.add_argument("--input", type=Path, help="Override the condition's feature CSV.")
    parser.add_argument("--output", type=Path, help="Override the prediction CSV.")
    parser.add_argument("--model", type=Path, help="Override the fitted forest path.")
    return parser


def train_prediction_table(train_cols, max_depth, input_path, output_path, model_path):
    output_path = Path(output_path)
    model_path = Path(model_path)
    data = pd.read_csv(input_path)
    X = data[train_cols]
    y = [_relabel(x) for x in data["label"]]
    model = RandomForestClassifier(n_estimators=100, random_state=43, max_depth=max_depth)
    model.fit(X, y)
    model_path.parent.mkdir(parents=True, exist_ok=True)
    with model_path.open("wb") as file:
        pickle.dump(model, file)
    data = data.drop(columns=[f"prob_class_{c}" for c in model.classes_], errors="ignore")
    data["prediction"] = model.predict(X)
    data["new_label"] = y
    probabilities = pd.DataFrame(model.predict_proba(X), columns=[f"prob_class_{c}" for c in model.classes_])
    output_path.parent.mkdir(parents=True, exist_ok=True)
    pd.concat([data, probabilities], axis=1).to_csv(output_path, index=False)
    print(f"Wrote {len(data)} predictions to {output_path} and the fitted forest to {model_path}.")
