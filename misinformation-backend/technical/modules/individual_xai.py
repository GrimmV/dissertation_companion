import json

from operations.utils.retrieve_datapoint import retrieve_datapoint
from workflow_settings import DATA_DIR, features


class IndividualXAIModule:
    def __init__(self, dataframe):
        self.df = dataframe
        with (DATA_DIR / "shap.csv").open(encoding="utf-8") as handle:
            self.contributions = {record["id"]: record for record in json.load(handle)}

    def get_shap_values(self, dp_id):
        record = self.contributions[dp_id]
        properties = retrieve_datapoint(self.df, dp_id)["properties"]
        feature_values = {
            name: {"shap_value": record["values"][name], "feature_value": properties[name]["value"]}
            for name in (feature["name"] for feature in features)
            if name in record["values"]
        }
        ranked = sorted(feature_values, key=lambda name: abs(feature_values[name]["shap_value"]), reverse=True)
        return {**record, "values": feature_values, "top_features": ranked}
