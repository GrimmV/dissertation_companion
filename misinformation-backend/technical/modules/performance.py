import json

from workflow_settings import DATA_DIR


class PerformanceModule:
    def __init__(self):
        with (DATA_DIR / "metrics.csv").open(encoding="utf-8") as handle:
            self.metrics = json.load(handle)
        with (DATA_DIR / "confusion.csv").open(encoding="utf-8") as handle:
            self.confusion = json.load(handle)

    def get_performances(self):
        return self.metrics

    def get_confusion(self):
        return {
            "confusion": self.confusion,
            "note": "First column/row  is the False label, second column/row is the Neither label and third column/row is the True label.",
        }
