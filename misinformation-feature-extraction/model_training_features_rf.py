from utils.machine_learning.rf.rf_tone_classifier import prediction_parser, train_prediction_table


FEATURES = [
    "char_count",
    "word_count",
    "upper_case_word_count",
    "word_density",
    "nouns",
    "verbs",
    "adjectives",
    "pronouns",
    "adverbs",
]


if __name__ == "__main__":
    args = prediction_parser().parse_args()
    train_prediction_table(
        FEATURES,
        max_depth=5,
        input_path=args.input or "generated/linguistic.csv",
        output_path=args.output or "data_features/linguistic_predictions.csv",
        model_path=args.model or "model/linguistic_model_rf.pkl",
    )
