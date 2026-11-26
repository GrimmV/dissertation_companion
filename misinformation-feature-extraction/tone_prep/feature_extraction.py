import pandas as pd
import nltk
from nltk.tokenize import word_tokenize
from nltk.tag import pos_tag

import argparse
from pathlib import Path


nltk.data.path.insert(0, str(Path(__file__).resolve().parent.parent / "nltk_data"))


def get_char_count(text):
    """Count the number of characters in the text."""
    if pd.isna(text):
        return 0
    return len(str(text))


def get_word_count(text):
    """Count the number of words in the text."""
    if pd.isna(text):
        return 0
    words = word_tokenize(str(text))
    # Filter out punctuation-only tokens
    words = [w for w in words if w.isalnum()]
    return len(words)


def get_upper_case_word_count(text):
    """Count the number of words that are entirely uppercase."""
    if pd.isna(text):
        return 0
    words = word_tokenize(str(text))
    # Count words that are entirely uppercase and contain at least one letter
    upper_words = [w for w in words if w.isupper() and w.isalpha()]
    return len(upper_words)


def get_word_density(text):
    """Calculate word density: average word length."""
    if pd.isna(text):
        return 0.0
    words = word_tokenize(str(text))
    words = [w for w in words if w.isalnum()]
    if len(words) == 0:
        return 0.0
    total_chars = sum(len(w) for w in words)
    return total_chars / len(words)


def get_pos_counts(text):
    """
    Count parts of speech: Nouns, Verbs, Adjectives, Pronouns, Adverbs.
    Returns a dictionary with counts for each POS category.
    """
    if pd.isna(text):
        return {
            'nouns': 0,
            'verbs': 0,
            'adjectives': 0,
            'pronouns': 0,
            'adverbs': 0
        }
    
    # Tokenize and tag
    tokens = word_tokenize(str(text))
    pos_tags = pos_tag(tokens)
    
    # NLTK POS tags:
    # Nouns: NN, NNS, NNP, NNPS
    # Verbs: VB, VBD, VBG, VBN, VBP, VBZ
    # Adjectives: JJ, JJR, JJS
    # Pronouns: PRP, PRP$, WP, WP$
    # Adverbs: RB, RBR, RBS
    
    counts = {
        'nouns': 0,
        'verbs': 0,
        'adjectives': 0,
        'pronouns': 0,
        'adverbs': 0
    }
    
    for word, tag in pos_tags:
        if tag.startswith('NN'):  # Nouns
            counts['nouns'] += 1
        elif tag.startswith('VB'):  # Verbs
            counts['verbs'] += 1
        elif tag.startswith('JJ'):  # Adjectives
            counts['adjectives'] += 1
        elif tag.startswith('PRP') or tag.startswith('WP'):  # Pronouns
            counts['pronouns'] += 1
        elif tag.startswith('RB'):  # Adverbs
            counts['adverbs'] += 1
    
    return counts


def extract_all_features(text):
    """
    Extract all features from a text statement.
    Returns a dictionary with all feature values.
    """
    pos_counts = get_pos_counts(text)
    
    features = {
        'char_count': get_char_count(text),
        'word_count': get_word_count(text),
        'upper_case_word_count': get_upper_case_word_count(text),
        'word_density': get_word_density(text),
        'nouns': pos_counts['nouns'],
        'verbs': pos_counts['verbs'],
        'adjectives': pos_counts['adjectives'],
        'pronouns': pos_counts['pronouns'],
        'adverbs': pos_counts['adverbs']
    }
    
    return features


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Add the nine NLTK linguistic features to a statement CSV.")
    parser.add_argument("--input", type=Path, default=Path("tone_prep/statements.csv"))
    parser.add_argument("--output", type=Path, default=Path("generated/linguistic.csv"))
    args = parser.parse_args()
    df = pd.read_csv(args.input)
    values = [extract_all_features(text) for text in df["statement"]]
    features = pd.DataFrame(values)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    pd.concat([df, features], axis=1).to_csv(args.output, index=False)
    print(f"Wrote {len(df)} rows to {args.output}")
