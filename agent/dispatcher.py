from agent.parser import AgentPlan
from agent.tools import AnalyticsTool, VisualizationTool, ToolResponse


class Dispatcher:

    def __init__(self, dataframe):
        self.analytics = AnalyticsTool(dataframe)
        self.visualization = VisualizationTool()

    def dispatch(self, plan: AgentPlan) -> ToolResponse:
        """
        Executes an AgentPlan and returns a ToolResponse.
        """

        # ===============================
        # ANALYTICS
        # ===============================

        if plan.intent == "distribution":

            response = self.analytics.distribution(
                column=plan.group_by
            )

        elif plan.intent == "ranking":

            response = self.analytics.ranking(
                group_by=plan.group_by,
                target=plan.target,
                operation=plan.operation,
                top_n=plan.top_n,
                filters=plan.filters,
                date_filter=plan.date_filter,
                date_column=plan.date_column,
            )

        elif plan.intent == "missing_data":

            response = self.analytics.missing(
                column=plan.target
            )

        elif plan.intent == "summary":

            response = self.analytics.summary()

        elif plan.intent == "filter":

            response = self.analytics.filtering(
                filters=plan.filters
            )

        elif plan.intent == "aggregation":

            response = self.analytics.aggregation(
                group_by=plan.group_by,
                target=plan.target,
                operation=plan.operation,
                filters=plan.filters,
                date_filter=plan.date_filter,
                date_column=plan.date_column,
            )

        elif plan.intent == "correlation":

            response = self.analytics.correlation(
                columns=plan.columns_to_correlate,
            )

        elif plan.intent == "map":

            response = self.analytics.mapping(
                latitude_col=plan.latitude_col,
                longitude_col=plan.longitude_col,
                color_col=plan.map_color_col,
                filters=plan.filters,
            )

        else:

            return ToolResponse(
                success=False,
                error=f"Unsupported intent: {plan.intent}"
            )

        # ===============================
        # STOP IF FAILED
        # ===============================

        if not response.success:
            return response

        # ===============================
        # VISUALIZATION
        # ===============================

        # Suggest visualization if not specified
        if not plan.visualization:
            if plan.intent == "distribution":
                plan.visualization = "pie"
            elif plan.intent in ["ranking", "aggregation"]:
                plan.visualization = "bar"
            elif plan.intent == "correlation":
                plan.visualization = "table"
            elif plan.intent == "missing_data":
                plan.visualization = "table"
            elif plan.intent == "filter":
                plan.visualization = "table"
            elif plan.intent == "map":
                plan.visualization = "map"
            elif plan.intent == "summary":
                plan.visualization = "table"

        if (
            plan.visualization
            and response.dataframe is not None
        ):

            figure_response = self.visualization.generate(
                dataframe=response.dataframe,
                chart_type=plan.visualization,
                x=response.dataframe.columns[0],
                y=response.dataframe.columns[1]
                if len(response.dataframe.columns) > 1
                else None,
            )

            if figure_response.success:
                response.figure = figure_response.figure

        return response