import os

from openinference.instrumentation.openai import OpenAIInstrumentor
from phoenix.otel import register


def init_phoenix(project_name):
    endpoint = os.environ["PHOENIX_COLLECTOR_ENDPOINT"].rstrip("/")
    tracer_provider = register(project_name=project_name, endpoint=f"{endpoint}/v1/traces")
    OpenAIInstrumentor().instrument(tracer_provider=tracer_provider)
    return tracer_provider.get_tracer(__name__)
