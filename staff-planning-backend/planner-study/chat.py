import os
from functools import lru_cache

import instructor
from openai import OpenAI

from llm.chat.prompt.chat_add import CHAT_ADD_PROMPT
from llm.chat.response_model.chat_response import ChatResponseModel


@lru_cache(maxsize=1)
def chat_client():
    return instructor.from_openai(OpenAI())


def chat(prompt):
    completion = chat_client().chat.completions.create(
        model=os.environ["MODEL_NAME"],
        messages=[
            {
                "role": "system",
                "content": f"Du bist ein Experte für die Personalplanung und versuchst die Anfragen des Personalmanagements so klar und direkt zu beantworten wie möglich. \n\n{CHAT_ADD_PROMPT}",
            },
            {"role": "user", "content": prompt},
        ],
        response_model=ChatResponseModel,
    )
    return completion.response
