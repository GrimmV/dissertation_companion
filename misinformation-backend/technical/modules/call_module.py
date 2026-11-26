from opentelemetry.trace import StatusCode

from modules.distributions import DistributionModule
from modules.global_xai import GlobalXAIModule
from modules.individual_xai import IndividualXAIModule
from modules.performance import PerformanceModule


class ModuleCaller:
    def __init__(self, dataframe, tracer):
        self.tracer = tracer
        distributions = DistributionModule(dataframe)
        global_xai = GlobalXAIModule()
        individual_xai = IndividualXAIModule(dataframe)
        performance = PerformanceModule()
        self.modules = {
            "feature distribution": distributions.get_distribution_1d,
            "feature distribution 2D": distributions.get_distribution_2d,
            "performance metrics": performance.get_performances,
            "confusion matrix": performance.get_confusion,
            "global feature importance": global_xai.get_feature_importance,
            "partial dependence plot": global_xai.get_partial_dependence,
            "individual feature importance": individual_xai.get_shap_values,
        }

    def call_module(self, module_name, params, datapoint_id):
        function = self.modules[module_name]
        if module_name == "individual feature importance":
            params = {"dp_id": datapoint_id}
        with self.tracer.start_as_current_span(module_name, openinference_span_kind="chain") as span:
            span.set_input({"params": params, "function": function.__name__})
            result = function(**params)
            span.set_output(result)
            span.set_status(StatusCode.OK)
        return result
