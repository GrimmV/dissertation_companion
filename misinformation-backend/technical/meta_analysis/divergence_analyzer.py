from llm.llm import configured_model
from meta_analysis.prompts.divergence_analysis import divergence_analysis_prompt
from meta_analysis.response_models.DivergenceAnalysis import DivergenceAnalysis


def analyze_divergence(trace, case_type, label, prediction, trustscore):
    prompt = divergence_analysis_prompt(
        trace=trace, case_type=case_type, label=label, prediction=prediction, trustscore=trustscore
    )
    response = configured_model("divergence").generate(
        prompt=prompt,
        response_model=DivergenceAnalysis,
        system_message="You are an expert analyst of LLM behavior in hybrid ML + XAI pipelines.",
    )
    return response.model_dump()
