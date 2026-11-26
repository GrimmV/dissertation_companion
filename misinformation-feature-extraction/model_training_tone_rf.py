from utils.machine_learning.rf.rf_tone_classifier import prediction_parser, train_prediction_table


FEATURES = [
    "us_vs_them_lang",
    "exaggerated_certainty",
    "source_quality",
    "victim_villain_language",
    "black_and_white_language",
    "dehumanization",
    "emotionality",
    "reading_difficulty",
    "sentiment",
    "polarization",
]


if __name__ == "__main__":
    args = prediction_parser().parse_args()
    train_prediction_table(
        FEATURES,
        max_depth=12,
        input_path=args.input or "tone_prep/semantic_features.csv",
        output_path=args.output or "data_tone/semantic_predictions.csv",
        model_path=args.model or "model/tone_model_rf.pkl",
    )
