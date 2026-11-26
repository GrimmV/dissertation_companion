"""Semantic fields for the misinformation classifier."""

features = [
    {
        "name": 'us_vs_them_lang',
        "min": 0,
        "max": 2,
        "description": '0=Neutral, 1=Moderate rivalry, 2=Extreme demonization. How severely does the post frame opponents as evil/threatening?',
    },
    {
        "name": 'exaggerated_certainty',
        "min": 0,
        "max": 1,
        "description": '0.0=Speculative, 1.0=Absolute certainty. How definitively are claims presented?',
    },
    {
        "name": 'source_quality',
        "min": 0,
        "max": 2,
        "description": '2=Specific evidence, 1=Vague sourcing, 0=No evidence. How verifiable are the claims?',
    },
    {
        "name": 'victim_villain_language',
        "min": 0,
        "max": 1,
        "description": "1=True, 0=False. Does the post frame an issue as 'good people harmed by evil actors'?",
    },
    {
        "name": 'black_and_white_language',
        "min": 0,
        "max": 1,
        "description": '1=True, 0=False. Does the post reduce a complex issue to one cause, two choices, or blame a single group?',
    },
    {
        "name": 'dehumanization',
        "min": 0,
        "max": 2,
        "description": '0=Respectful, 1=Negative labeling, 2=Dehumanizing. How are opponents/minorities described?',
    },
    {
        "name": 'emotionality',
        "min": -1,
        "max": 1,
        "description": '-1.0=Highly negative, 1.0=Highly positive. How emotionally charged is the text?',
    },
    {
        "name": 'reading_difficulty',
        "min": 0,
        "max": 1,
        "description": '0.0=Very easy, 1.0=Very difficult. How accessible is the language used?',
    },
    {
        "name": 'sentiment',
        "min": -1,
        "max": 1,
        "description": '-1=Negative, 0=Neutral, 1=Positive. What is the general emotional orientation?',
    },
    {
        "name": 'polarization',
        "min": 0,
        "max": 1,
        "description": '0.0=Balanced or nuanced, 1.0=Highly divisive. How strongly does the text separate opposing views?',
    },
]
