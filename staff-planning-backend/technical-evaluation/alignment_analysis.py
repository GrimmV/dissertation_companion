"""Shared helpers for silver-label vs. assessment alignment analysis."""

from __future__ import annotations

import json
import os
import re
from typing import Any, Dict, List, Literal, Optional, Tuple

import numpy as np

CACHE_ROOT = "cache_experiments"
CACHE_DIFFS = os.path.join(CACHE_ROOT, "cache_diffs")
CACHE_SIMPLE_DIFFS = os.path.join(CACHE_ROOT, "cache_simple_diffs")
CACHE_SILVER_LABELS = os.path.join(CACHE_ROOT, "cache_silver_labels")
CACHE_COMPLEXITY = os.path.join(CACHE_ROOT, "cache_complexity")
CACHE_EVALUATIONS = os.path.join(CACHE_ROOT, "cache_evaluations")
BALANCED_SAMPLE_PATH = os.path.join(CACHE_ROOT, "cache_balanced_sample.json")

BALANCE_TARGET_LABELS: Tuple[ScoreLabel, ...] = (
    "ablehnen",
    "eher ablehnen",
    "eher akzeptieren",
)

EVALUATION_MODES: Tuple[str, ...] = ("full", "simple", "simple_direct")

ScoreLabel = Literal["ablehnen", "eher ablehnen", "eher akzeptieren"]
SCORE_ORDINAL: Dict[ScoreLabel, int] = {
    "eher akzeptieren": 0,
    "eher ablehnen": 1,
    "ablehnen": 2,
}


def sanitize_model_name(model_name: str) -> str:
    return model_name.replace(".", "_").replace("/", "_")


def load_json(path: str) -> Dict[str, Any]:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save_json(path: str, payload: Any) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)


def diff_key(date_folder: str, filename: str) -> str:
    return f"{date_folder}/{filename}"


def triggered_rules_key(triggered_rules: List[str]) -> str:
    if not triggered_rules:
        return "(none)"
    return "|".join(sorted(triggered_rules))


def compute_complexity_quartile_breakpoints(
    complexities: Dict[str, int],
) -> Tuple[float, float, float]:
    if not complexities:
        raise ValueError("Cannot compute complexity quartiles from an empty set.")
    values = np.array(list(complexities.values()), dtype=float)
    q1, q2, q3 = np.quantile(values, [0.25, 0.5, 0.75])
    return float(q1), float(q2), float(q3)


def complexity_quartile_group(
    complexity: int,
    breakpoints: Tuple[float, float, float],
) -> str:
    q1, q2, q3 = breakpoints
    if complexity <= q1:
        return "Q1"
    if complexity <= q2:
        return "Q2"
    if complexity <= q3:
        return "Q3"
    return "Q4"


def complexity_quartile_labels(
    breakpoints: Tuple[float, float, float],
) -> Dict[str, str]:
    """Describe the same disjoint, right-closed intervals used for assignment."""
    q1, q2, q3 = breakpoints
    return {
        "Q1": f"c ≤ {q1:g}",
        "Q2": f"{q1:g} < c ≤ {q2:g}",
        "Q3": f"{q2:g} < c ≤ {q3:g}",
        "Q4": f"c > {q3:g}",
    }


def load_balanced_sample(path: str = BALANCED_SAMPLE_PATH) -> Dict[str, Any]:
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"Balanced sample manifest not found at {path}. "
            "Run balance_dataset.py first."
        )
    return load_json(path)


def load_balanced_diff_keys(path: str = BALANCED_SAMPLE_PATH) -> set[str]:
    manifest = load_balanced_sample(path)
    return set(manifest["diff_keys"])


def filter_dict_by_diff_keys(
    mapping: Dict[str, Any],
    allowed_diff_keys: set[str],
) -> Dict[str, Any]:
    return {key: value for key, value in mapping.items() if key in allowed_diff_keys}


def load_silver_label_records() -> Dict[str, Dict[str, Any]]:
    records: Dict[str, Dict[str, Any]] = {}
    if not os.path.isdir(CACHE_SILVER_LABELS):
        return records

    for date_folder in sorted(os.listdir(CACHE_SILVER_LABELS)):
        date_path = os.path.join(CACHE_SILVER_LABELS, date_folder)
        if not os.path.isdir(date_path):
            continue
        for filename in sorted(os.listdir(date_path)):
            if not filename.endswith(".json"):
                continue
            records[diff_key(date_folder, filename)] = load_json(
                os.path.join(date_path, filename)
            )
    return records


def load_balanced_silver_label_records(
    path: str = BALANCED_SAMPLE_PATH,
) -> Dict[str, Dict[str, Any]]:
    allowed = load_balanced_diff_keys(path)
    return filter_dict_by_diff_keys(load_silver_label_records(), allowed)


def load_complexity_by_diff() -> Dict[str, int]:
    complexities: Dict[str, int] = {}
    if not os.path.isdir(CACHE_COMPLEXITY):
        return complexities

    for date_folder in sorted(os.listdir(CACHE_COMPLEXITY)):
        date_path = os.path.join(CACHE_COMPLEXITY, date_folder)
        if not os.path.isdir(date_path):
            continue
        for filename in sorted(os.listdir(date_path)):
            if not filename.endswith(".json"):
                continue
            payload = load_json(os.path.join(date_path, filename))
            complexities[diff_key(date_folder, filename)] = payload["complexity"]
    return complexities


def discover_model_slug(
    requested_model: Optional[str],
    required_modes: Optional[set[str]] = None,
) -> str:
    if not os.path.isdir(CACHE_EVALUATIONS):
        raise FileNotFoundError(f"Missing evaluations directory: {CACHE_EVALUATIONS}")

    required = required_modes or set(EVALUATION_MODES)
    pattern = re.compile(r"^(full|simple|simple_direct)__(.+)$")
    slugs: Dict[str, set[str]] = {}
    for entry in os.listdir(CACHE_EVALUATIONS):
        match = pattern.match(entry)
        if not match or not os.path.isdir(os.path.join(CACHE_EVALUATIONS, entry)):
            continue
        mode, slug = match.groups()
        slugs.setdefault(slug, set()).add(mode)

    complete = [slug for slug, modes in slugs.items() if required.issubset(modes)]
    if not complete:
        raise FileNotFoundError(
            f"No evaluation cache folder contains all required modes ({', '.join(sorted(required))})."
        )

    if requested_model is None:
        return sorted(complete)[0]

    requested_slug = sanitize_model_name(requested_model)
    if requested_slug in complete:
        return requested_slug
    if requested_model in complete:
        return requested_model

    raise ValueError(
        f"Model '{requested_model}' not found. Available model slugs: "
        f"{', '.join(sorted(complete))}"
    )


def evaluation_dir(mode: str, model_slug: str) -> str:
    return os.path.join(CACHE_EVALUATIONS, f"{mode}__{model_slug}")
