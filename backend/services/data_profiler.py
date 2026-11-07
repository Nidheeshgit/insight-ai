import pandas as pd


def profile_dataset(df: pd.DataFrame):
    return {
        "total_rows": int(df.shape[0]),
        "total_columns": int(df.shape[1]),
        "column_names": df.columns.tolist(),
        "data_types": df.dtypes.astype(str).to_dict(),
        "missing_values": {
            col: int(count)
            for col, count in df.isnull().sum().items()
        },
        "duplicate_rows": int(df.duplicated().sum()),
        "memory_usage_bytes": int(
            df.memory_usage(deep=True).sum()
        )
    }


def statistical_summary(df: pd.DataFrame):
    summary = df.describe(include="all")

    # Convert NaN values into None for JSON compatibility.
    summary = summary.astype(object).where(
        pd.notna(summary), None
    )

    return summary.to_dict()