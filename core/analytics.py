from __future__ import annotations

from typing import Any, Dict, List, Optional

import pandas as pd


class AnalyticsEngine:
    """
    Analytics Engine

    This class contains all dataframe operations.
    LangChain will call these methods instead of writing Pandas code.
    """

    def __init__(self, dataframe: pd.DataFrame):
        self.df = dataframe.copy()

    # ============================================================
    # Validation
    # ============================================================

    def _validate_column(self, column: str):

        if column not in self.df.columns:
            raise ValueError(
                f"{column} not found.\nAvailable columns:\n{list(self.df.columns)}"
            )

    # ============================================================
    # Basic Info
    # ============================================================

    def total_records(self) -> int:
        return len(self.df)

    def columns(self) -> List[str]:
        return self.df.columns.tolist()

    def unique_values(self, column: str):

        self._validate_column(column)

        return sorted(
            self.df[column]
            .dropna()
            .unique()
            .tolist()
        )

    # ============================================================
    # Filtering
    # ============================================================

    def filter_equals(
        self,
        column: str,
        value: Any,
        df: Optional[pd.DataFrame] = None,
    ):

        self._validate_column(column)

        if df is None:
            df = self.df

        return df[df[column] == value]

    def filter_contains(
        self,
        column: str,
        text: str,
        df: Optional[pd.DataFrame] = None,
    ):

        self._validate_column(column)

        if df is None:
            df = self.df

        return df[
            df[column]
            .astype(str)
            .str.contains(text, case=False, na=False)
        ]

    def filter_in(
        self,
        column: str,
        values: List[Any],
        df: Optional[pd.DataFrame] = None,
    ):

        self._validate_column(column)

        if df is None:
            df = self.df

        return df[df[column].isin(values)]

    def filter_missing(
        self,
        column: str,
        df: Optional[pd.DataFrame] = None,
    ):

        self._validate_column(column)

        if df is None:
            df = self.df

        return df[df[column].isna()]

    def filter_not_missing(
        self,
        column: str,
        df: Optional[pd.DataFrame] = None,
    ):

        self._validate_column(column)

        if df is None:
            df = self.df

        return df[df[column].notna()]

    def filter_range(
        self,
        column: str,
        minimum=None,
        maximum=None,
        df=None,
    ):

        self._validate_column(column)

        if df is None:
            df = self.df

        if minimum is not None:
            df = df[df[column] >= minimum]

        if maximum is not None:
            df = df[df[column] <= maximum]

        return df

    # ============================================================
    # Date Filters
    # ============================================================

    def last_n_days(
        self,
        date_column: str,
        days: int,
        df: Optional[pd.DataFrame] = None,
    ):

        self._validate_column(date_column)

        if df is None:
            df = self.df.copy()
        else:
            df = df.copy()

        df[date_column] = pd.to_datetime(
            df[date_column],
            errors="coerce",
        )

        cutoff = pd.Timestamp.today() - pd.Timedelta(days=days)

        return df[df[date_column] >= cutoff]

    def apply_date_filter(
        self,
        date_column: str,
        date_filter: str,
        df: Optional[pd.DataFrame] = None,
    ):
        """
        Apply predefined date filters: this_month, last_month, last_30_days, last_90_days
        """

        self._validate_column(date_column)

        if df is None:
            df = self.df.copy()
        else:
            df = df.copy()

        df[date_column] = pd.to_datetime(df[date_column], errors="coerce")

        today = pd.Timestamp.today()

        if date_filter == "this_month":
            start = pd.Timestamp(year=today.year, month=today.month, day=1)
            df = df[df[date_column] >= start]

        elif date_filter == "last_month":
            last_month = today.replace(day=1) - pd.Timedelta(days=1)
            start = last_month.replace(day=1)
            df = df[(df[date_column] >= start) & (df[date_column] < pd.Timestamp(year=today.year, month=today.month, day=1))]

        elif date_filter == "last_30_days":
            cutoff = today - pd.Timedelta(days=30)
            df = df[df[date_column] >= cutoff]

        elif date_filter == "last_90_days":
            cutoff = today - pd.Timedelta(days=90)
            df = df[df[date_column] >= cutoff]

        else:
            raise ValueError(f"Unsupported date filter: {date_filter}")

        return df

    # ============================================================
    # Counting
    # ============================================================

    def count(
        self,
        df: Optional[pd.DataFrame] = None,
    ):

        if df is None:
            df = self.df

        return len(df)

    # ============================================================
    # Group By Count
    # ============================================================

    def group_count(
        self,
        group_by: str,
        df: Optional[pd.DataFrame] = None,
    ):

        self._validate_column(group_by)

        if df is None:
            df = self.df

        return (
            df.groupby(group_by)
            .size()
            .reset_index(name="count")
            .sort_values("count", ascending=False)
        )

    # ============================================================
    # Aggregate
    # ============================================================

    def aggregate(
        self,
        group_by: str,
        target: str,
        operation: str,
        df: Optional[pd.DataFrame] = None,
    ):

        self._validate_column(group_by)
        self._validate_column(target)

        if df is None:
            df = self.df

        operations = {
            "count": "count",
            "sum": "sum",
            "mean": "mean",
            "avg": "mean",
            "max": "max",
            "min": "min",
            "median": "median",
        }

        if operation not in operations:
            raise ValueError(
                f"Unsupported operation: {operation}"
            )

        result = (
            df.groupby(group_by)
            .agg({target: operations[operation]})
            .reset_index()
        )

        result = result.sort_values(
            target,
            ascending=False,
        )

        return result

    # ============================================================
    # Ranking
    # ============================================================

    def top_n(
        self,
        dataframe: pd.DataFrame,
        n: int = 10,
    ):

        return dataframe.head(n)

    def bottom_n(
        self,
        dataframe: pd.DataFrame,
        n: int = 10,
    ):

        return dataframe.tail(n)

    # ============================================================
    # Correlation
    # ============================================================

    def correlation(
        self,
        columns: Optional[List[str]] = None,
    ):
        """
        Calculate correlation matrix for specified numeric columns.
        If columns is None, uses all numeric columns.
        """

        if columns is None:
            # Use all numeric columns
            numeric_df = self.df.select_dtypes(include=['number'])
        else:
            # Validate and select specified columns
            for col in columns:
                self._validate_column(col)
            numeric_df = self.df[columns].select_dtypes(include=['number'])

        if numeric_df.shape[1] < 2:
            raise ValueError("Need at least 2 numeric columns for correlation analysis")

        # Calculate correlation matrix
        corr_matrix = numeric_df.corr(numeric_only=True)

        # Convert to a more readable format
        corr_melted = (
            corr_matrix.reset_index()
            .melt(id_vars=['index'])
            .rename(columns={'index': 'column1', 'variable': 'column2', 'value': 'correlation'})
        )

        # Remove self-correlations and duplicates
        corr_melted = corr_melted[corr_melted['column1'] < corr_melted['column2']].reset_index(drop=True)
        corr_melted = corr_melted.sort_values('correlation', ascending=False, key=abs)

        return corr_melted

    # ============================================================
    # Missing Summary
    # ============================================================

    def missing_summary(self):

        return (
            self.df.isna()
            .sum()
            .reset_index()
            .rename(
                columns={
                    "index": "column",
                    0: "missing_values",
                }
            )
            .sort_values(
                "missing_values",
                ascending=False,
            )
        )

    # ============================================================
    # Dataset Summary
    # ============================================================

    def summary(self):

        return self.df.describe(include="all")

    # ============================================================
    # Sample Rows
    # ============================================================

    def head(self, n=5):

        return self.df.head(n)

    def tail(self, n=5):

        return self.df.tail(n)