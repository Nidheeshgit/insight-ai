"""
INSIGHT AI — Visualization Service
Applies brand color scheme to all charts and returns Plotly JSON.
"""
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np

# Brand palette
COLORS = ["#17243A", "#F07868", "#9857F5", "#183F35", "#E9DFC9", "#F5F0E6",
          "#2E4A6A", "#FF9A8E", "#B891F7", "#2E6B5A"]

LAYOUT_DEFAULTS = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Inter, system-ui, sans-serif", color="#17243A", size=12),
    margin=dict(l=40, r=30, t=55, b=45),
    colorway=COLORS,
    legend=dict(bgcolor="rgba(0,0,0,0)"),
    xaxis=dict(gridcolor="#E9DFC9", linecolor="#E9DFC9"),
    yaxis=dict(gridcolor="#E9DFC9", linecolor="#E9DFC9"),
)


def _apply_layout(fig: go.Figure, title: str) -> go.Figure:
    fig.update_layout(title=dict(text=title, font=dict(size=15, color="#17243A")),
                      **LAYOUT_DEFAULTS)
    return fig


def _safe_title(title: str | None, default: str) -> str:
    return title if title else default


def _require_numeric(df: pd.DataFrame, col: str) -> None:
    if not pd.api.types.is_numeric_dtype(df[col]):
        raise ValueError(f"Column '{col}' must be numeric for this chart type.")


def _require_col(df: pd.DataFrame, *cols: str) -> None:
    for col in cols:
        if col not in df.columns:
            raise ValueError(f"Column '{col}' not found in dataset.")


# ── Chart generators ──────────────────────────────────────────────────────────

def create_bar_chart(df: pd.DataFrame, x: str, y: str, title: str | None = None,
                     color: str | None = None) -> str:
    _require_col(df, x, y)
    _require_numeric(df, y)
    fig = px.bar(df, x=x, y=y, color=color, color_discrete_sequence=COLORS,
                 title=_safe_title(title, f"{y} by {x}"), text_auto=True)
    return _apply_layout(fig, fig.layout.title.text).to_json()


def create_hbar_chart(df: pd.DataFrame, x: str, y: str, title: str | None = None,
                      color: str | None = None) -> str:
    _require_col(df, x, y)
    fig = px.bar(df, x=y, y=x, orientation="h", color=color,
                 color_discrete_sequence=COLORS,
                 title=_safe_title(title, f"{y} by {x}"), text_auto=True)
    fig.update_layout(height=max(400, len(df) * 30))
    return _apply_layout(fig, fig.layout.title.text).to_json()


def create_line_chart(df: pd.DataFrame, x: str, y: str, title: str | None = None,
                      color: str | None = None) -> str:
    _require_col(df, x, y)
    _require_numeric(df, y)
    fig = px.line(df, x=x, y=y, color=color, color_discrete_sequence=COLORS,
                  title=_safe_title(title, f"{y} over {x}"), markers=True)
    return _apply_layout(fig, fig.layout.title.text).to_json()


def create_pie_chart(df: pd.DataFrame, x: str, y: str, title: str | None = None,
                     color: str | None = None) -> str:
    _require_col(df, x, y)
    _require_numeric(df, y)
    agg = df.groupby(x, dropna=False)[y].sum().reset_index()
    fig = px.pie(agg, names=x, values=y, color_discrete_sequence=COLORS, hole=0.35,
                 title=_safe_title(title, f"{y} Distribution by {x}"))
    return _apply_layout(fig, fig.layout.title.text).to_json()


def create_scatter_chart(df: pd.DataFrame, x: str, y: str, title: str | None = None,
                         color: str | None = None) -> str:
    _require_col(df, x, y)
    _require_numeric(df, x)
    _require_numeric(df, y)
    fig = px.scatter(df, x=x, y=y, color=color, color_discrete_sequence=COLORS,
                     title=_safe_title(title, f"{y} vs {x}"), trendline="ols",
                     trendline_color_override="#F07868")
    return _apply_layout(fig, fig.layout.title.text).to_json()


def create_histogram(df: pd.DataFrame, x: str, y: str = "", title: str | None = None,
                     color: str | None = None) -> str:
    _require_col(df, x)
    _require_numeric(df, x)
    fig = px.histogram(df, x=x, color=color, color_discrete_sequence=COLORS,
                       title=_safe_title(title, f"Distribution of {x}"), nbins=30)
    return _apply_layout(fig, fig.layout.title.text).to_json()


def create_box_chart(df: pd.DataFrame, x: str, y: str, title: str | None = None,
                     color: str | None = None) -> str:
    _require_col(df, y)
    _require_numeric(df, y)
    kwargs = dict(x=x) if x and x in df.columns else {}
    fig = px.box(df, y=y, color_discrete_sequence=COLORS,
                 title=_safe_title(title, f"{y} Distribution"), **kwargs)
    return _apply_layout(fig, fig.layout.title.text).to_json()


def create_category_count_chart(df: pd.DataFrame, category_column: str) -> str:
    if category_column not in df.columns:
        raise ValueError(f"Column '{category_column}' not found.")
    agg = (df.groupby(category_column, dropna=False)
             .size().reset_index(name="count")
             .sort_values("count", ascending=True))
    fig = px.bar(agg, x="count", y=category_column, orientation="h",
                 color_discrete_sequence=COLORS,
                 title=f"Record Count by {category_column}", text="count")
    fig.update_layout(height=max(400, len(agg) * 32))
    return _apply_layout(fig, fig.layout.title.text).to_json()


# ── Anomaly chart ─────────────────────────────────────────────────────────────

def create_anomaly_chart(df: pd.DataFrame, column: str,
                         lower: float, upper: float) -> str:
    _require_col(df, column)
    series = df[column].dropna()
    is_anomaly = (series < lower) | (series > upper)

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=series[~is_anomaly].index.tolist(),
        y=series[~is_anomaly].tolist(),
        mode="markers", name="Normal",
        marker=dict(color="#17243A", size=5, opacity=0.6),
    ))
    fig.add_trace(go.Scatter(
        x=series[is_anomaly].index.tolist(),
        y=series[is_anomaly].tolist(),
        mode="markers", name="Anomaly",
        marker=dict(color="#F07868", size=8, symbol="x"),
    ))
    fig.add_hline(y=upper, line_dash="dash", line_color="#9857F5",
                  annotation_text=f"Upper: {upper:.2f}", annotation_position="top right")
    fig.add_hline(y=lower, line_dash="dash", line_color="#9857F5",
                  annotation_text=f"Lower: {lower:.2f}", annotation_position="bottom right")
    return _apply_layout(fig, f"Anomaly Detection — {column}").to_json()


# ── Main dispatcher ───────────────────────────────────────────────────────────

def create_chart(df: pd.DataFrame, chart_type: str, x_column: str, y_column: str,
                 title: str | None = None, color_column: str | None = None) -> str:
    ct = chart_type.lower()
    dispatch = {
        "bar":       create_bar_chart,
        "hbar":      create_hbar_chart,
        "line":      create_line_chart,
        "pie":       create_pie_chart,
        "scatter":   create_scatter_chart,
        "histogram": create_histogram,
        "box":       create_box_chart,
    }
    if ct not in dispatch:
        raise ValueError(f"Unsupported chart type '{ct}'. Choose from: {', '.join(dispatch)}")
    return dispatch[ct](df, x_column, y_column, title=title, color=color_column)


def get_column_groups(df: pd.DataFrame) -> dict:
    numeric = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]
    dt_cols = [c for c in df.columns if pd.api.types.is_datetime64_any_dtype(df[c])]
    cat_cols = [c for c in df.columns if c not in numeric and c not in dt_cols]
    return {"numeric": numeric, "categorical": cat_cols, "datetime": dt_cols}
