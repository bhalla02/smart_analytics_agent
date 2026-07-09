import pandas as pd


class DataLoader:

    def __init__(self, ci_path, mi_path):
        self.ci_path = ci_path
        self.mi_path = mi_path

    @staticmethod
    def clean_columns(df):
        df.columns = (
            df.columns.astype(str)
            .str.strip()
            .str.lower()
            .str.replace(" ", "_")
        )
        return df

    @staticmethod
    def ensure_string_columns(df):
        """Ensure ID and code columns stay as strings for Streamlit compatibility."""
        string_columns = [
            col for col in df.columns 
            if any(keyword in col for keyword in ['_no', '_code', 'id', '_name'])
        ]
        for col in string_columns:
            if col in df.columns:
                df[col] = df[col].astype(str)
        return df

    def load_data(self):

        ci = pd.read_excel(self.ci_path)
        mi = pd.read_excel(self.mi_path)

        ci = self.clean_columns(ci)
        mi = self.clean_columns(mi)

        return ci, mi

    def merge_data(self):

        ci, mi = self.load_data()

        merge_key = "consumer_no"

        # Keep only columns that don't already exist in CI
        mi_unique_cols = [
            col for col in mi.columns
            if col not in ci.columns or col == merge_key
        ]

        merged = ci.merge(
            mi[mi_unique_cols],
            on=merge_key,
            how="left"
        )

        # Ensure ID and code columns are strings for Streamlit compatibility
        merged = self.ensure_string_columns(merged)

        return merged