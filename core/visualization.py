from __future__ import annotations

import plotly.express as px
import plotly.graph_objects as go


class VisualizationEngine:
    """
    Responsible only for generating visualizations.

    Input  -> Pandas DataFrame
    Output -> Plotly Figure
    """

    # -------------------------------------------------
    # PIE CHART
    # -------------------------------------------------

    @staticmethod
    def pie(
        df,
        names,
        values,
        title="Pie Chart",
    ):

        fig = px.pie(
            df,
            names=names,
            values=values,
            title=title,
            hole=0.4,
        )

        fig.update_layout(
            template="plotly_white",
            height=500,
            showlegend=True,
            legend=dict(
                orientation="v",
                yanchor="middle",
                y=0.5,
                xanchor="left",
                x=1.0,
            ),
            hovermode="closest",
        )

        return fig

    # -------------------------------------------------
    # BAR CHART
    # -------------------------------------------------

    @staticmethod
    def bar(
        df,
        x,
        y,
        title="Bar Chart",
        horizontal=False,
    ):

        if horizontal:

            fig = px.bar(
                df,
                x=y,
                y=x,
                orientation="h",
                title=title,
            )

        else:

            fig = px.bar(
                df,
                x=x,
                y=y,
                title=title,
            )

        fig.update_layout(
            template="plotly_white",
            height=500,
            hovermode="x unified",
            xaxis_tickangle=-45,
        )

        fig.update_traces(hovertemplate="<b>%{x}</b><br>Count: %{y}<extra></extra>")

        return fig

    # -------------------------------------------------
    # LINE CHART
    # -------------------------------------------------

    @staticmethod
    def line(
        df,
        x,
        y,
        title="Line Chart",
    ):

        fig = px.line(
            df,
            x=x,
            y=y,
            markers=True,
            title=title,
        )

        fig.update_layout(
            template="plotly_white",
            height=500,
            hovermode="x unified",
        )

        fig.update_traces(
            marker=dict(size=6),
            hovertemplate="<b>%{x}</b><br>Value: %{y}<extra></extra>"
        )

        return fig

    # -------------------------------------------------
    # SCATTER
    # -------------------------------------------------

    @staticmethod
    def scatter(
        df,
        x,
        y,
        color=None,
        title="Scatter Plot",
    ):

        fig = px.scatter(
            df,
            x=x,
            y=y,
            color=color,
            title=title,
        )

        fig.update_layout(
            template="plotly_white",
            height=500,
            hovermode="closest",
        )

        fig.update_traces(
            marker=dict(size=8),
            hovertemplate="<b>%{x}</b><br>Value: %{y}<extra></extra>"
        )

        return fig

    # -------------------------------------------------
    # HISTOGRAM
    # -------------------------------------------------

    @staticmethod
    def histogram(
        df,
        column,
        title="Histogram",
    ):

        fig = px.histogram(
            df,
            x=column,
            title=title,
        )

        fig.update_layout(
            template="plotly_white",
            height=500,
        )

        return fig

    # -------------------------------------------------
    # MAP
    # -------------------------------------------------

    @staticmethod
    def map(
        df,
        latitude="latitude",
        longitude="longitude",
        hover_name="consumer_name",
        zoom=10,
    ):

        fig = px.scatter_map(
            df,
            lat=latitude,
            lon=longitude,
            hover_name=hover_name,
            zoom=zoom,
        )

        fig.update_layout(
            height=650,
            hovermode="closest",
            margin=dict(r=0, t=30, l=0, b=0),
        )

        return fig

    # -------------------------------------------------
    # METRIC (KPI Card)
    # -------------------------------------------------

    @staticmethod
    def metric(
        value,
        title="Metric",
        suffix="",
    ):
        """
        Create a metric/KPI card using a simple indicator.
        Returns a Plotly figure with a single large value.
        """

        fig = go.Figure(
            data=[go.Indicator(
                mode="number",
                value=value,
                title={"text": title},
                number={"suffix": suffix, "font": {"size": 50}},
            )]
        )

        fig.update_layout(
            height=300,
            template="plotly_white",
        )

        return fig

    # -------------------------------------------------
    # TABLE (for displaying dataframe)
    # -------------------------------------------------

    @staticmethod
    def table(
        df,
        title="Data Table",
    ):
        """
        Create a table visualization from dataframe.
        """

        fig = go.Figure(
            data=[go.Table(
                header=dict(
                    values=list(df.columns),
                    fill_color='paleturquoise',
                    align='left',
                    font=dict(size=12),
                ),
                cells=dict(
                    values=[df[col] for col in df.columns],
                    fill_color='lavender',
                    align='left',
                    font=dict(size=11),
                    height=30,
                )
            )]
        )

        fig.update_layout(
            height=500,
            title=title,
            margin=dict(l=0, r=0, b=0, t=40),
        )

        return fig