"""Input and output paths for the misinformation experiment."""
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()
REPRESENTATION = os.environ.get("FEATURE_REPRESENTATION", "semantic")
if REPRESENTATION == "semantic":
    from descriptions.features import features
    default_dir = "data"
elif REPRESENTATION == "linguistic":
    from descriptions.features_lingu import features
    default_dir = "data_features"
else:
    raise ValueError("FEATURE_REPRESENTATION must be semantic or linguistic")

DATA_DIR = Path(os.environ.get("XAI_DATA_DIR") or default_dir)
RF_CSV = Path(os.environ.get("RF_CSV") or DATA_DIR / f"{REPRESENTATION}_predictions.csv")
OUTPUT_DIR = Path(os.environ.get("OUTPUT_DIR") or "outputs")
