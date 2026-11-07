import pandas as pd


def get_dataset_summary(df):
    return {
        "rows": len(df),
        "columns": df.columns.tolist(),
        "data_types": df.dtypes.astype(str).to_dict(),
        "missing_values": df.isnull().sum().to_dict()
    }


def aggregate_sum(df, group_column, value_column):

    if group_column not in df.columns:
        raise ValueError("Invalid group column")

    if value_column not in df.columns:
        raise ValueError("Invalid value column")

    result = (
        df.groupby(group_column)[value_column]
        .sum()
        .sort_values(ascending=False)
    )

    return result.to_dict()