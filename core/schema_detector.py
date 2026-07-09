class SchemaDetector:

    @staticmethod
    def detect_schema(df):

        schema = {}

        for col in df.columns:

            schema[col] = {
                "dtype": str(df[col].dtype),
                "missing_values": int(df[col].isna().sum()),
                "unique_values": int(df[col].nunique())
            }

        return schema