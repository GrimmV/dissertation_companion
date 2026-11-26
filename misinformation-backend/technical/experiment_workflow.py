from agentic_assessment_sync import agentic_assessment
from init_phoenix import init_phoenix
from llm.llm import configured_model
from modules.call_module import ModuleCaller
from operations.agent_handler import AgentHandler
from operations.utils.retrieve_datapoint import retrieve_datapoint
from workflow_settings import RF_CSV

import pandas as pd

tracer = init_phoenix("misinformation-assessment")
df = pd.read_csv(RF_CSV)
agent_handler = AgentHandler(configured_model("generation"), df, tracer)
module_caller = ModuleCaller(df, tracer)


def experiment_workflow(datapoint_id):
    if isinstance(datapoint_id, dict):
        datapoint_id = datapoint_id["dp_id"]
    post = retrieve_datapoint(df, datapoint_id)
    statement = f"{post['author']} ({post['date']}): {post['statement']}"
    return agentic_assessment(
        predicted_label=post["prediction"]["label"],
        statement=statement,
        module_caller=module_caller,
        agent_handler=agent_handler,
        dp_id=datapoint_id,
    )
