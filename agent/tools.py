from dataclasses import dataclass, field
from typing import Any

import pandas as pd

from core.analytics import AnalyticsEngine
from core.visualization import VisualizationEngine


# =====================================================
# Common Response Object
# =====================================================

@dataclass
class ToolResponse:
    success: bool = True
    message: str = ""

    dataframe: pd.DataFrame | None = None
    figure: Any = None

    metadata: dict = field(default_factory=dict)

    error: str | None = None


# =====================================================
# Analytics Tool
# =====================================================

class AnalyticsTool:

    def __init__(self, dataframe: pd.DataFrame):
        self.engine = AnalyticsEngine(dataframe)

    # ----------------------------------------------

    def distribution(self, column: str) -> ToolResponse:

        try:
            df = self.engine.group_count(column)

            return ToolResponse(
                message=f"Distribution of '{column}'",
                dataframe=df,
            )

        except Exception as e:
            return ToolResponse(
                success=False,
                error=str(e),
            )

    # ----------------------------------------------

    def ranking(
        self,
        group_by: str,
        target: str,
        operation: str = "count",
        top_n: int = 10,
        filters: dict | None = None,
        date_filter: str | None = None,
        date_column: str = "survey_date",
    ) -> ToolResponse:

        try:

            df = self.engine.df

            # Apply date filter if specified
            if date_filter:
                df = self.engine.apply_date_filter(
                    date_column=date_column,
                    date_filter=date_filter,
                    df=df,
                )

            if filters:

                for col, value in filters.items():

                    df = self.engine.filter_equals(
                        col,
                        value,
                        df=df,
                    )

            result = self.engine.aggregate(
                group_by=group_by,
                target=target,
                operation=operation,
                df=df,
            )

            result = self.engine.top_n(
                result,
                top_n,
            )

            return ToolResponse(
                message=f"Top {top_n} {group_by}",
                dataframe=result,
            )

        except Exception as e:

            return ToolResponse(
                success=False,
                error=str(e),
            )

    # ----------------------------------------------

    def filtering(
        self,
        filters: dict,
    ) -> ToolResponse:

        try:

            df = self.engine.df

            for col, value in filters.items():

                df = self.engine.filter_equals(
                    col,
                    value,
                    df=df,
                )

            return ToolResponse(
                message="Filtered records",
                dataframe=df,
            )

        except Exception as e:

            return ToolResponse(
                success=False,
                error=str(e),
            )

    # ----------------------------------------------

    def missing(self, column: str) -> ToolResponse:

        try:

            df = self.engine.filter_missing(column)

            return ToolResponse(
                message=f"{len(df)} records have missing '{column}'",
                dataframe=df,
            )

        except Exception as e:

            return ToolResponse(
                success=False,
                error=str(e),
            )

    # ----------------------------------------------

    def aggregation(
        self,
        group_by: str,
        target: str,
        operation: str = "count",
        filters: dict | None = None,
        date_filter: str | None = None,
        date_column: str = "survey_date",
    ) -> ToolResponse:

        try:

            df = self.engine.df

            # Apply date filter if specified
            if date_filter:
                df = self.engine.apply_date_filter(
                    date_column=date_column,
                    date_filter=date_filter,
                    df=df,
                )

            if filters:
                for col, value in filters.items():
                    df = self.engine.filter_equals(col, value, df=df)

            result = self.engine.aggregate(
                group_by=group_by,
                target=target,
                operation=operation,
                df=df,
            )

            return ToolResponse(
                message=f"{operation.title()} of '{target}' grouped by '{group_by}'",
                dataframe=result,
            )

        except Exception as e:
            return ToolResponse(
                success=False,
                error=str(e),
            )

    # ----------------------------------------------

    def correlation(self, columns: list | None = None) -> ToolResponse:

        try:

            if columns is None or len(columns) < 2:
                columns = self.engine.df.select_dtypes(include=['number']).columns.tolist()

            if len(columns) < 2:
                return ToolResponse(
                    success=False,
                    error="Need at least 2 numeric columns for correlation analysis",
                )

            corr_matrix = self.engine.correlation(columns)

            return ToolResponse(
                message="Correlation matrix between numeric columns",
                dataframe=corr_matrix,
                metadata={"analysis_type": "correlation"},
            )

        except Exception as e:
            return ToolResponse(
                success=False,
                error=str(e),
            )

    # ----------------------------------------------

    def mapping(
        self,
        latitude_col: str = "latitude",
        longitude_col: str = "longitude",
        color_col: str | None = None,
        filters: dict | None = None,
    ) -> ToolResponse:

        try:

            df = self.engine.df

            if filters:
                for col, value in filters.items():
                    df = self.engine.filter_equals(col, value, df=df)

            # Validate coordinates exist
            if latitude_col not in df.columns or longitude_col not in df.columns:
                return ToolResponse(
                    success=False,
                    error=f"Geographic columns '{latitude_col}' or '{longitude_col}' not found",
                )

            # Remove rows with missing coordinates
            df = self.engine.filter_not_missing(latitude_col, df=df)
            df = self.engine.filter_not_missing(longitude_col, df=df)

            return ToolResponse(
                message=f"Geographic data: {len(df)} locations",
                dataframe=df[[latitude_col, longitude_col] + ([color_col] if color_col and color_col in df.columns else [])],
                metadata={
                    "visualization_type": "map",
                    "latitude_col": latitude_col,
                    "longitude_col": longitude_col,
                    "color_col": color_col,
                },
            )

        except Exception as e:
            return ToolResponse(
                success=False,
                error=str(e),
            )

    # ----------------------------------------------

    def summary(self) -> ToolResponse:

        try:

            return ToolResponse(
                message="Dataset Summary",
                dataframe=self.engine.summary(),
            )

        except Exception as e:

            return ToolResponse(
                success=False,
                error=str(e),
            )


# =====================================================
# Visualization Tool
# =====================================================

class VisualizationTool:

    def __init__(self):

        self.viz = VisualizationEngine()

        self.chart_map = {
            "pie": self.viz.pie,
            "bar": self.viz.bar,
            "line": self.viz.line,
            "scatter": self.viz.scatter,
            "histogram": self.viz.histogram,
            "map": self.viz.map,
            "metric": self.viz.metric,
            "table": self.viz.table,
        }

    # ----------------------------------------------

    def generate(
        self,
        dataframe: pd.DataFrame,
        chart_type: str,
        x: str | None = None,
        y: str | None = None,
    ) -> ToolResponse:

        try:

            chart_type_lower = chart_type.lower()

            # Table visualization - display the dataframe
            if chart_type_lower == "table":
                fig = self.viz.table(dataframe, title="Data Table")
                return ToolResponse(
                    message="Table visualization",
                    figure=fig,
                )

            # Metric visualization - for single KPI values
            if chart_type_lower == "metric":
                # Try to get the first numeric value from the dataframe
                if len(dataframe) == 1:
                    # Single row dataframe
                    numeric_cols = dataframe.select_dtypes(include=['number']).columns
                    if len(numeric_cols) > 0:
                        value = dataframe[numeric_cols[0]].iloc[0]
                        metric_title = numeric_cols[0]
                    else:
                        value = dataframe.iloc[0, 0]
                        metric_title = dataframe.columns[0]
                else:
                    # Multiple rows - sum them up
                    numeric_cols = dataframe.select_dtypes(include=['number']).columns
                    if len(numeric_cols) > 0:
                        value = dataframe[numeric_cols[0]].sum()
                        metric_title = numeric_cols[0]
                    else:
                        value = len(dataframe)
                        metric_title = "Count"

                fig = self.viz.metric(value, title=metric_title)
                return ToolResponse(
                    message="Metric visualization",
                    figure=fig,
                )

            # Map visualization
            if chart_type_lower == "map":
                fig = self.viz.map(dataframe)
                return ToolResponse(
                    message="Map visualization",
                    figure=fig,
                )

            chart = self.chart_map.get(chart_type_lower)

            if chart is None:
                return ToolResponse(
                    success=False,
                    error=f"Unsupported chart type '{chart_type}'",
                )

            if chart_type_lower == "pie":
                # For pie charts, use column names (x, y) not values
                # x should be the categorical column, y should be the count column
                names_col = x if x and x in dataframe.columns else dataframe.columns[0]
                values_col = y if y and y in dataframe.columns else (dataframe.columns[1] if len(dataframe.columns) > 1 else None)
                
                fig = chart(
                    dataframe,
                    names=names_col,
                    values=values_col,
                )
            else:
                fig = chart(
                    dataframe,
                    x=x,
                    y=y,
                )

            return ToolResponse(
                message=f"{chart_type.title()} chart generated.",
                figure=fig,
            )

        except Exception as e:
            return ToolResponse(
                success=False,
                error=str(e),
            )