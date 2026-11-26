import numpy as np
from modules.utils.label_mapper import label_map


class DistributionModule:

    def __init__(self, dataframe):
        self.df = dataframe

    def get_distribution_1d(self, feature_name, label, **kwargs):

        my_label = label_map[label]

        class_df = self.df[self.df["new_label"] == my_label]
        
        num_unique_values = len(class_df[feature_name].unique())

        n_bins = 20 if num_unique_values > 20 else num_unique_values

        counts, bin_edges = np.histogram(class_df[feature_name], bins=n_bins)

        raw = {"counts": counts.astype(int).tolist(), "edges": bin_edges.astype(float).tolist()}

        return raw

    def get_distribution_2d(self, feature_name_1, feature_name_2, label, **kwargs):

        my_label = label_map[label]

        class_df = self.df[self.df["new_label"] == my_label]

        col1 = class_df[feature_name_1]
        col2 = class_df[feature_name_2]
        
        x_bins = 5 if len(col1.unique()) > 5 else len(col1.unique())
        y_bins = 5 if len(col2.unique()) > 5 else len(col2.unique())

        counts, xedges, yedges = np.histogram2d(col1, col2, bins=(x_bins, y_bins))

        raw = {"counts": counts.tolist(), "xedges": xedges.tolist(), "yedges": yedges.tolist(), "feature_name_1": feature_name_1, "feature_name_2": feature_name_2}
        
        return heatmap_to_markdown(raw)


def heatmap_to_markdown(heatmap_data):
    counts = heatmap_data['counts']
    xedges = heatmap_data['xedges']
    yedges = heatmap_data['yedges']
    xname = heatmap_data['feature_name_1']
    yname = heatmap_data['feature_name_2']

    # Build column headers for yedges
    y_labels = [f"{yedges[i]:.2f}–{yedges[i+1]:.2f}" for i in range(len(yedges)-1)]
    x_labels = [f"{xedges[i]:.2f}–{xedges[i+1]:.2f}" for i in range(len(xedges)-1)]

    # Header row
    header = [f"{xname} ↓ \\ {yname} →"] + y_labels
    separator = ["---"] * len(header)

    # Data rows
    rows = []
    for i, x_label in enumerate(x_labels):
        row = [x_label]
        for j in range(len(y_labels)):
            count = counts[i][j]
            row.append(str(int(count)) if count.is_integer() else f"{count:.2f}")
        rows.append(row)

    # Combine everything into markdown
    lines = [
        "| " + " | ".join(header) + " |",
        "| " + " | ".join(separator) + " |"
    ]
    for row in rows:
        lines.append("| " + " | ".join(row) + " |")

    return "\n".join(lines)
