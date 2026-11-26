from concurrent.futures import ThreadPoolExecutor
from typing import Dict
from calculate_diff import calculate_diff
from llm.prompts.AssessmentPrompt import ASSESSMENT_PROMPT
from llm.response_models.Assessment import Assessment
from typing import List
from opentelemetry.trace import StatusCode
from llm.helper.cache import retrieve_cached_result, cache_result
from llm.response_models.Summary import TabelleSummary
from llm.prompts.Summary import SUMMARY_PROMPT
from llm.prompts.StatisticsSummary import STATISTICS_SUMMARY_PROMPT
from llm.response_models.StatisticsSummary import StatisticsSummary

from functools import lru_cache


@lru_cache(maxsize=1)
def model_service():
    from llm.helper.init_phoenix import init_phoenix
    return init_phoenix(project_name="staff-planning-v2")

model = "gpt-5.4"

def evaluate_diff(diff: Dict, new_mas: List[str]) -> Dict:

    setting_str = f"diff: {diff}, new_mas: {new_mas}"
    cached_result = retrieve_cached_result(setting_str)
    if cached_result is not None:
        print(f"Cached result found")
        return cached_result

    vorher = diff["vorher"]
    nachher = diff["nachher"]

    model_service()
    with ThreadPoolExecutor(max_workers=2) as executor:
        stats_future = executor.submit(get_statistics_summary, diff["stats"])
        summary_future = executor.submit(get_assignments_summary, vorher, nachher)
        statistics_summary = stats_future.result()
        summary = summary_future.result()

    assessment = get_assessment(summary["änderungen"], statistics_summary["relevant_changes"])
    
    assessment["änderungen"] = summary["änderungen"]
    assessment["statistiken"] = statistics_summary

    cache_result(setting_str, assessment)
    return assessment

def get_statistics_summary(diff_stats) -> Dict:
    client, tracer = model_service()
    with tracer.start_as_current_span(
        "statistics_summary", openinference_span_kind="chain"
    ) as span:
        prompt = STATISTICS_SUMMARY_PROMPT.format(
            diff_stats=diff_stats
        )
        span.set_input(prompt)
        response = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            response_model=StatisticsSummary,
        )
        span.set_output(response.model_dump())
        span.set_status(StatusCode.OK)
        statistics_summary = response.model_dump()
    return statistics_summary

def get_assignments_summary(vorher, nachher) -> Dict:
    client, tracer = model_service()
    with tracer.start_as_current_span(
        "summary", openinference_span_kind="chain"
    ) as span:
        prompt = SUMMARY_PROMPT.format(
            plan_diff=f"vorher: {vorher}, nachher: {nachher}"
        )
        span.set_input(prompt)
        response = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            response_model=TabelleSummary,
        )
        span.set_output(response.model_dump())
        span.set_status(StatusCode.OK)
        summary = response.model_dump()
    return summary

def get_assessment(summary_änderungen, diff_stats) -> Dict:
    client, tracer = model_service()
    with tracer.start_as_current_span(
        "assessment", openinference_span_kind="chain"
    ) as span:
        prompt = ASSESSMENT_PROMPT.format(
            plan_diff=f"relevanteste Veränderungen: {summary_änderungen}, statistiken: {diff_stats}"
        )
        span.set_input(prompt)
        response = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            response_model=Assessment
        )
        span.set_output(response.model_dump())
        span.set_status(StatusCode.OK)
        assessment = response.model_dump()
    
    return assessment

