"""Linguistic measurements reported by the classifier."""

features = [
    {
        "name": "char_count",
        "min": 0,
        "max": None,
        "description": "Total number of characters in the text. Measures the length of the statement.",
    },
    {
        "name": "word_count",
        "min": 0,
        "max": None,
        "description": "Total number of words in the text. Measures the lexical length of the statement.",
    },
    {
        "name": "upper_case_word_count",
        "min": 0,
        "max": None,
        "description": "Number of words written entirely in uppercase letters. Indicates emphasis or shouting.",
    },
    {
        "name": "word_density",
        "min": 0,
        "max": None,
        "description": "Average number of characters per word. Higher values indicate longer, potentially more complex words.",
    },
    {
        "name": "nouns",
        "min": 0,
        "max": None,
        "description": "Count of nouns in the text. Nouns represent entities, objects, or concepts mentioned.",
    },
    {
        "name": "verbs",
        "min": 0,
        "max": None,
        "description": "Count of verbs in the text. Verbs represent actions, states, or processes described.",
    },
    {
        "name": "adjectives",
        "min": 0,
        "max": None,
        "description": "Count of adjectives in the text. Adjectives modify nouns and add descriptive detail.",
    },
    {
        "name": "pronouns",
        "min": 0,
        "max": None,
        "description": "Count of pronouns in the text. Pronouns refer to entities without naming them explicitly.",
    },
    {
        "name": "adverbs",
        "min": 0,
        "max": None,
        "description": "Count of adverbs in the text. Adverbs modify verbs, adjectives, or other adverbs, indicating manner, time, or degree.",
    },
]
