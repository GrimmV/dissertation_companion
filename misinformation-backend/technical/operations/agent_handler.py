import json
import os
from typing import Any, Dict, List

from pydantic import BaseModel, Field
from opentelemetry.trace import StatusCode

from operations.utils.retrieve_datapoint import retrieve_datapoint
from prompt_templates.module_summarization import module_summarization_prompt
from prompt_templates.trust_assessment import trust_assessment_prompt


no_thinking_command = "/no_think" if os.getenv("NO_THINKING", "True") == "True" else ""


class TrustAssessment(BaseModel):
    judgement_rating: int = Field(
        description="Rating for the predictions trustwortiness: either 0 (Unreliable) or 1 (Reliable)",
        ge=0,
        le=1,
    )
    judgement_reason: str = Field(description="A reason for the judgement rating")
    judgement_reason_short: str = Field(
        description="One sentence summary of the judgement reason in a way that is understandable by a 5th grader. Avoid technical terms such as SHAP values, feature importance, etc."
    )
    most_relevant_modules: List[str] = Field(
        min_length=1,
        max_length=2,
        description="The most relevant modules for the judgement rating (max 2)",
    )


class ModuleSummarization(BaseModel):
    summarization: str
    laymans_summary: str = Field(
        description="A laymans summary of the summarization being understandable by a 5th grader. Avoid technical terms such as SHAP values, feature importance, etc."
    )


class AgentHandler:
    def __init__(self, llm, dataframe, tracer):
        self.df = dataframe
        self.llm = llm
        self.tracer = tracer

    def module_summarization(self, module: dict, dp_id: int) -> dict:

        datapoint = retrieve_datapoint(self.df, dp_id)

        supportive_information = f"""
            Values: {datapoint["properties"]}
            Prediction: {datapoint["prediction"]["label"]}
        """

        prompt = module_summarization_prompt(json.dumps(module), supportive_information)

        with self.tracer.start_as_current_span("module_summarization", openinference_span_kind="llm") as span:
            
            span.set_input(prompt)
            
            response = self.llm.generate(
                prompt,
                response_model=ModuleSummarization,
                system_message=f"You are an expert in explainable AI. {no_thinking_command}",
            )
            
            span.set_output(response.model_dump())
            span.set_status(StatusCode.OK)

        return response.model_dump()

    def trust_assessment(self, trace: List[Dict[str, Any]], statement: str) -> dict:

        prompt = trust_assessment_prompt(trace, statement)
        
        with self.tracer.start_as_current_span("trust_assessment", openinference_span_kind="llm") as span:
            
            span.set_input(prompt)
            
            response = self.llm.generate(
                prompt,
                response_model=TrustAssessment,
                system_message=f"You are an expert in explainable AI. {no_thinking_command}",
            )
            
            span.set_output(response.model_dump())
            span.set_status(StatusCode.OK)

        return response.model_dump()
