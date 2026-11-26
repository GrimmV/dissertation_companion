import os

import instructor
from openai import OpenAI


class StructuredModel:
    def __init__(self, model_name, base_url, key, max_retries=3):
        self.model_name = model_name
        self.max_retries = max_retries
        self.client = instructor.from_openai(OpenAI(base_url=base_url, api_key=key))

    def generate(self, prompt, response_model, system_message="You are a helpful assistant."):
        return self.client.chat.completions.create(
            model=self.model_name,
            messages=[
                {"role": "system", "content": system_message},
                {"role": "user", "content": prompt},
            ],
            max_retries=self.max_retries,
            response_model=response_model,
        )


def configured_model(role):
    if role == "divergence":
        return StructuredModel(
            os.environ["DIVERGENCE_MODEL"],
            os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1"),
            os.environ["API_KEY"],
        )
    name, endpoint = {
        "generation": ("MODEL_NAME", "OLLAMA_ENDPOINT"),
        "evaluation": ("MODEL_NAME_2", "OLLAMA_ENDPOINT_2"),
    }[role]
    return StructuredModel(os.environ[name], os.environ[endpoint], key="ollama")
