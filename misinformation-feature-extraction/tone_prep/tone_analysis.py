import pandas as pd
from openai import OpenAI
import instructor

from pydantic import BaseModel, Field

import argparse
import os
from pathlib import Path
from dotenv import load_dotenv


MODEL_NAME = "gpt-5-mini"


class ClassificationResponse(BaseModel):
    us_vs_them_lang: int = Field(
        ...,
        ge=0,
        le=2,
        description="0=Neutral, 1=Moderate rivalry, 2=Extreme demonization. How severely does the post frame opponents as evil/threatening?",
    )
    exaggerated_certainty: float = Field(
        ...,
        ge=0,
        le=1,
        description="0.0=Speculative, 1.0=Absolute certainty. How definitively are claims presented?",
    )
    source_quality: int = Field(
        ...,
        ge=0,
        le=2,
        description="2=Specific evidence, 1=Vague sourcing, 0=No evidence. How verifiable are the claims?",
    )
    victim_villain_language: int = Field(
        ...,
        ge=0,
        le=1,
        description="1=True, 0=False. Does the post frame an issue as 'good people harmed by evil actors'?",
    )
    black_and_white_language: int = Field(
        ...,
        ge=0,
        le=1,
        description="1=True, 0=False. Does the post reduce a complex issue to one cause, two choices, or blame a single group?",
    )
    dehumanization: int = Field(
        ...,
        ge=0,
        le=2,
        description="0=Respectful, 1=Negative labeling, 2=Dehumanizing. How are opponents/minorities described?",
    )
    emotionality: float = Field(
        ...,
        ge=-1,
        le=1,
        description="-1.0=Highly negative, 1.0=Highly positive. How emotionally charged is the text?",
    )
    reading_difficulty: float = Field(
        ...,
        ge=0,
        le=1,
        description="0.0=Very easy, 1.0=Very difficult. How accessible is the language used?",
    )
    sentiment: int = Field(
        ...,
        ge=-1,
        le=1,
        description="-1=Negative, 0=Neutral, 1=Positive. What is the general emotional orientation?",
    )
    polarization: float = Field(
        ...,
        ge=0,
        le=1,
        description="0.0=Balanced or nuanced, 1.0=Highly divisive. How strongly does the text separate opposing views?",
    )


def get_prompt(row):
    return f"""Evaluate the following statement using the provided information.
        
        Statement: {row['statement']}
        Date: {row['date']}
        Speaker: {row['speaker']}
        Speaker description: {row['speaker_description']}
    """

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Extract the ten semantic features from a statement CSV.")
    parser.add_argument("--input", type=Path, default=Path("tone_prep/statements.csv"))
    parser.add_argument("--output", type=Path, default=Path("tone_prep/semantic_features.csv"))
    args = parser.parse_args()
    load_dotenv(Path(".env"))
    key = os.environ.get("API_KEY")
    if not key:
        parser.error("Set API_KEY in the environment or the component's .env file.")
    client = instructor.from_openai(
        OpenAI(
            api_key=key,
        ),
        mode=instructor.Mode.JSON,
    )
    df = pd.read_csv(args.input)
    responses_list = []
    for _, row in df.iterrows():
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {
                    "role": "system",
                    "content": "You are a world class AI that excels at analyzing tone and sentiment of statements. You're about to be given a statement and asked to analyze the tone and sentiment of the statement.",
                },
                {
                    "role": "user",
                    "content": get_prompt(row),
                }
            ],
            max_retries=3,
            response_model=ClassificationResponse,
        )
        responses_list.append(response.model_dump())

    responses_df = pd.DataFrame(responses_list)

    df = pd.concat([df, responses_df], axis=1)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(args.output, index=False)
    print(f"Wrote {len(df)} rows to {args.output}")
