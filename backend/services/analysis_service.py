
import pandas as pd


def filter_data(df, column, operator, value):
    if column not in df.columns:
        raise ValueError("Column does not exist")

    operations = {
        "==": lambda s: s == value,
        "!=": lambda s: s != value,
        ">": lambda s: s > value,
        "<": lambda s: s < value,
        ">=": lambda s: s >= value,
        "<=": lambda s: s <= value,
        "contains": lambda s: s.astype(str).str.contains(
            str(value), case=False, na=False
        )
    }

    if operator not in operations:
        raise ValueError("Unsupported operator")

    return df[operations[operator](df[column])]


def sort_data(df, column, ascending=True):
    if column not in df.columns:
        raise ValueError("Column does not exist")

    return df.sort_values(by=column, ascending=ascending)


def group_data(df, group_column, value_column):
    if group_column not in df.columns:
        raise ValueError("Invalid group column")

    if value_column not in df.columns:
        raise ValueError("Invalid value column")

    return (
        df.groupby(group_column)[value_column]
        .agg(["sum", "mean", "min", "max", "count"])
        .reset_index()
    )


def get_top_records(df, column, limit=5):
    if column not in df.columns:
        raise ValueError("Column does not exist")

    if not pd.api.types.is_numeric_dtype(df[column]):
        raise ValueError("Top records require a numeric column")

    if limit < 1 or limit > 100:
        raise ValueError("Limit must be between 1 and 100")

    return df.nlargest(limit, column)


def count_by_category(df, category_column):
    if category_column not in df.columns:
        raise ValueError(f"Column does not exist: {category_column}")

    return (
        df.groupby(category_column, dropna=False)
        .size()
        .reset_index(name="count")
    )
