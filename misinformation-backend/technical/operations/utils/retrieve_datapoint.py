from workflow_settings import features


def retrieve_datapoint(df, dp_id, with_label=False):
    row = df[df["id"] == dp_id]

    raw_label = int(row["prediction"].iloc[0])
    true_raw_label = int(row["label"].iloc[0])

    if raw_label == 0:
        label = "False"
    elif raw_label == 1:
        label = "Neither"
    elif raw_label == 2:
        label = "True"
        
    if true_raw_label == 0 or true_raw_label == 1:
        true_label = 0
    elif true_raw_label == 4 or true_raw_label == 5:
        true_label = 2
    else:
        true_label = 1
        

    datapoint = {
        "author": row["speaker"].iloc[0],
        "statement": row["statement"].iloc[0],
        "date": row["date"].iloc[0],
        "avatar": row["avatar"].iloc[0],
        "dp_id": dp_id,
        "prediction": {
            "label": label,
            "probas": {
                "False": "%.2f" % (float(row["prob_class_0"].iloc[0]) * 100) + " %",
                "Neither": "%.2f" % (float(row["prob_class_1"].iloc[0]) * 100) + " %",
                "True": "%.2f" % (float(row["prob_class_2"].iloc[0]) * 100) + " %",
            },
        },
        "properties": {
            elem["name"]: {
                "value": float(row[elem["name"]].iloc[0]),
                "min": elem["min"],
                "max": elem["max"],
                "description": elem["description"],
            } for elem in features
        },
    }
    
    if with_label:
        datapoint["label"] = true_label

    return datapoint
