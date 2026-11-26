import json

from modules.utils.label_mapper import label_map
from workflow_settings import DATA_DIR


class GlobalXAIModule:
    def __init__(self):
        with (DATA_DIR / "feature_importance.csv").open(encoding="utf-8") as handle:
            self.feature_importances = json.load(handle)
        with (DATA_DIR / "pdp.csv").open(encoding="utf-8") as handle:
            self.pdp = {record["feature"]: record["partial_dependence"] for record in json.load(handle)}

    def get_feature_importance(self, label):
        index = label_map[label]
        values = self.feature_importances[f"class_{index}"]
        top_features = sorted(values, key=values.get, reverse=True)[:3]
        return {"label": index, "values": values, "top_features": top_features}

    def get_partial_dependence(self, feature_name, label):
        curve = self.pdp[feature_name]
        return {
            "feature": feature_name,
            "class": label,
            "grid_values": curve["grid_values"][0],
            "average": curve["average"][label_map[label]],
        }
