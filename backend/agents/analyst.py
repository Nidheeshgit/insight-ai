"""
INSIGHT AI — DataAnalystAgent
Groq-powered agentic analyst with tool calling, session memory, and structured responses.
"""
import json
import uuid
import re
from typing import Generator

import pandas as pd

from services.llm_service import client, MODEL
from services import memory_store
from services.data_profiler import profile_dataset, statistical_summary
from services.data_cleaner import run_quality_analysis
from services.analysis_service import (
    filter_data, sort_data, group_data, get_top_records, count_by_category
)
from services.visualization_service import (
    create_chart, create_category_count_chart
)
from services.anomaly_detector import detect_iqr_anomalies, detect_zscore_anomalies
from services.sql_service import execute_safe_sql
from core.config import MAX_TOOL_ITERATIONS
from core.logging_config import logger


# ── Tool definitions for Groq function calling ────────────────────────────────

TOOLS: list[dict] = [
    {
        "type": "function",
        "function": {
            "name": "profile_dataset",
            "description": "Get dataset overview: row count, column count, data types, missing values, duplicates. Use this first to understand what data is available.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "statistical_summary",
            "description": "Compute descriptive statistics (mean, min, max, std, quartiles) for all numeric columns.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "detect_missing_values",
            "description": "Return the count and percentage of missing values per column.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "detect_duplicates",
            "description": "Return the number and percentage of duplicate rows.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "group_data",
            "description": "Group rows by a categorical column and aggregate a numeric column (sum, mean, min, max, count). Use for 'which category has the highest X' or 'total X by Y' questions.",
            "parameters": {
                "type": "object",
                "properties": {
                    "group_column": {"type": "string", "description": "Categorical column to group by"},
                    "value_column": {"type": "string", "description": "Numeric column to aggregate"},
                },
                "required": ["group_column", "value_column"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "filter_data",
            "description": "Filter rows using a column, operator, and value.",
            "parameters": {
                "type": "object",
                "properties": {
                    "column":   {"type": "string"},
                    "operator": {"type": "string", "enum": ["==", "!=", ">", "<", ">=", "<=", "contains"]},
                    "value":    {"type": ["string", "number"]},
                },
                "required": ["column", "operator", "value"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "sort_data",
            "description": "Sort the dataset by a column in ascending or descending order.",
            "parameters": {
                "type": "object",
                "properties": {
                    "column":    {"type": "string"},
                    "ascending": {"type": "boolean"},
                },
                "required": ["column"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_top_records",
            "description": "Get the top N rows sorted by a numeric column (highest values first). Use for 'top 5', 'best', 'highest' questions.",
            "parameters": {
                "type": "object",
                "properties": {
                    "column": {"type": "string"},
                    "limit":  {"type": "integer", "default": 5},
                },
                "required": ["column"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "count_by_category",
            "description": "Count records per category in a column. Use ONLY when the user asks for record counts or frequencies, NOT when they ask for a sum or metric.",
            "parameters": {
                "type": "object",
                "properties": {
                    "category_column": {"type": "string"},
                },
                "required": ["category_column"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "detect_iqr_anomalies",
            "description": "Detect outliers in a numeric column using the IQR method. Returns anomaly values, reason, and score.",
            "parameters": {
                "type": "object",
                "properties": {
                    "column": {"type": "string"},
                },
                "required": ["column"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "detect_zscore_anomalies",
            "description": "Detect outliers in a numeric column using Z-score method. Returns anomaly values and their Z-scores.",
            "parameters": {
                "type": "object",
                "properties": {
                    "column":    {"type": "string"},
                    "threshold": {"type": "number", "default": 3.0},
                },
                "required": ["column"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "create_chart",
            "description": "Generate a chart visualization. Use when user asks for a chart, graph, plot, or visual. Choose chart_type carefully.",
            "parameters": {
                "type": "object",
                "properties": {
                    "chart_type": {
                        "type": "string",
                        "enum": ["bar", "hbar", "line", "pie", "scatter", "histogram", "box"],
                        "description": "bar=vertical bars, hbar=horizontal bars, line=trend, pie=distribution, scatter=correlation, histogram=distribution of single numeric column, box=box plot",
                    },
                    "x_column": {"type": "string", "description": "X-axis column (or category for pie/hbar)"},
                    "y_column": {"type": "string", "description": "Y-axis numeric column (empty for histogram)"},
                    "title":    {"type": "string"},
                },
                "required": ["chart_type", "x_column", "y_column"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "execute_safe_sql",
            "description": "Run a DuckDB SELECT query against the dataset (table name: 'dataset'). Only use when SQL is explicitly needed or for complex multi-step aggregations.",
            "parameters": {
                "type": "object",
                "properties": {
                    "sql": {"type": "string", "description": "A valid DuckDB SELECT query. Table name is always 'dataset'."},
                },
                "required": ["sql"],
            },
        },
    },
]


def _build_system_prompt(df: pd.DataFrame) -> str:
    """Build a rich system prompt with dataset context."""
    col_summary = []
    for col in df.columns:
        dtype = str(df[col].dtype)
        n_missing = int(df[col].isnull().sum())
        n_unique = int(df[col].nunique(dropna=True))
        if pd.api.types.is_numeric_dtype(df[col]):
            mn = df[col].min()
            mx = df[col].max()
            sample = f"range [{mn:.2f} – {mx:.2f}]"
        else:
            sample_vals = df[col].dropna().unique()[:4].tolist()
            sample = f"e.g. {sample_vals}"
        col_summary.append(
            f"  • {col} [{dtype}] — {n_unique} unique, {n_missing} missing — {sample}"
        )

    cols_text = "\n".join(col_summary)

    return f"""You are INSIGHT AI — a world-class data analyst with deep expertise in statistics, business intelligence, and data science.

DATASET CONTEXT:
  Rows: {df.shape[0]:,}  |  Columns: {df.shape[1]}

COLUMNS:
{cols_text}

YOUR RULES:
1. NEVER invent numerical results. Always use a tool to compute actual values.
2. NEVER use column names that don't exist in the schema above.
3. NEVER replace a requested metric (e.g., revenue) with a record count unless explicitly asked.
4. Use tools in a logical sequence: profile → analyze → visualize.
5. If a question is ambiguous, state your interpretation clearly.
6. After getting tool results, explain them in plain language for a business audience.
7. Structure responses with clear headings. Keep analysis sharp and actionable.
8. When generating a chart, pick the most appropriate chart_type for the data.
9. SQL table name is always: `dataset`
10. Limit responses to what's relevant — no padding.

RESPONSE FORMAT (always structure like this):
**Direct Answer**: [1-2 sentence direct answer]

**Key Findings**:
- Finding 1
- Finding 2
- Finding 3

**Analysis**:
[Detailed explanation with numbers from tools]

**Recommendation** (if applicable):
[Actionable insight]"""


class DataAnalystAgent:
    def __init__(self, df: pd.DataFrame, session_id: str = "default", user_id: str = "anonymous"):
        self.df = df
        self.session_id = session_id
        self.user_id = user_id
        self.last_chart_json: str | None = None

    def _execute_tool(self, name: str, args: dict) -> dict:
        """Execute a validated tool and return JSON-serializable result."""
        df = self.df

        if name == "profile_dataset":
            return profile_dataset(df)

        elif name == "statistical_summary":
            return statistical_summary(df)

        elif name == "detect_missing_values":
            missing = df.isnull().sum()
            total = len(df)
            return {
                col: {
                    "count": int(cnt),
                    "percentage": round(cnt / total * 100, 2) if total else 0,
                }
                for col, cnt in missing.items()
            }

        elif name == "detect_duplicates":
            dup_count = int(df.duplicated().sum())
            return {
                "duplicate_rows": dup_count,
                "percentage": round(dup_count / len(df) * 100, 2) if len(df) else 0,
            }

        elif name == "group_data":
            result_df = group_data(df, args["group_column"], args["value_column"])
            return result_df.to_dict(orient="records")

        elif name == "filter_data":
            result_df = filter_data(df, args["column"], args["operator"], args["value"])
            return {
                "matched_rows": len(result_df),
                "preview": result_df.head(10).astype(object).where(pd.notna(result_df.head(10)), None).to_dict(orient="records"),
            }

        elif name == "sort_data":
            result_df = sort_data(df, args["column"], args.get("ascending", True))
            return result_df.head(10).astype(object).where(pd.notna(result_df.head(10)), None).to_dict(orient="records")

        elif name == "get_top_records":
            result_df = get_top_records(df, args["column"], args.get("limit", 5))
            safe = result_df.astype(object).where(pd.notna(result_df), None)
            return safe.to_dict(orient="records")

        elif name == "count_by_category":
            result_df = count_by_category(df, args["category_column"])
            return result_df.to_dict(orient="records")

        elif name == "detect_iqr_anomalies":
            result = detect_iqr_anomalies(df, args["column"])
            self.last_chart_json = result.chart_data
            return {
                "method": result.method,
                "column": result.column,
                "lower_limit": result.normal_range.lower,
                "upper_limit": result.normal_range.upper,
                "anomaly_count": result.anomaly_count,
                "total": result.total_count,
                "anomaly_percentage": result.anomaly_percentage,
                "anomalies": [a.model_dump() for a in result.anomalies[:20]],
            }

        elif name == "detect_zscore_anomalies":
            result = detect_zscore_anomalies(df, args["column"], args.get("threshold", 3.0))
            self.last_chart_json = result.chart_data
            return {
                "method": result.method,
                "column": result.column,
                "lower_limit": result.normal_range.lower,
                "upper_limit": result.normal_range.upper,
                "anomaly_count": result.anomaly_count,
                "total": result.total_count,
                "anomaly_percentage": result.anomaly_percentage,
                "anomalies": [a.model_dump() for a in result.anomalies[:20]],
            }

        elif name == "create_chart":
            chart_json = create_chart(
                df,
                args["chart_type"],
                args["x_column"],
                args["y_column"],
                title=args.get("title"),
            )
            self.last_chart_json = chart_json
            return {
                "chart_generated": True,
                "chart_type": args["chart_type"],
                "x": args["x_column"],
                "y": args["y_column"],
            }

        elif name == "execute_safe_sql":
            return execute_safe_sql(df, args["sql"], table_name="dataset")

        else:
            raise ValueError(f"Unknown tool: {name}")

    def _build_messages(self, question: str) -> list[dict]:
        """Combine session history + new question into messages list."""
        history = memory_store.get_messages(self.session_id, user_id=self.user_id)
        system = {"role": "system", "content": _build_system_prompt(self.df)}
        messages = [system] + history + [{"role": "user", "content": question}]
        return messages

    def ask(self, question: str) -> dict:
        """
        Non-streaming analysis. Returns:
        { answer, chart, key_findings, analysis_type }
        """
        self.last_chart_json = None
        messages = self._build_messages(question)

        for iteration in range(MAX_TOOL_ITERATIONS):
            response = client.chat.completions.create(
                model=MODEL,
                messages=messages,
                tools=TOOLS,
                tool_choice="auto",
                temperature=0,
            )
            message = response.choices[0].message
            logger.info(f"Iteration {iteration+1} — tool_calls: {bool(message.tool_calls)}")

            if not message.tool_calls:
                answer = message.content or "No response generated."
                # Persist to memory
                new_turns = [
                    {"role": "user",      "content": question},
                    {"role": "assistant", "content": answer},
                ]
                memory_store.append_messages(self.session_id, new_turns, user_id=self.user_id)
                return {
                    "answer":        answer,
                    "chart":         self.last_chart_json,
                    "key_findings":  _extract_findings(answer),
                    "analysis_type": _classify_question(question),
                }

            messages.append(message.model_dump(exclude_none=True))

            for tool_call in message.tool_calls:
                name = tool_call.function.name
                try:
                    args = json.loads(tool_call.function.arguments)
                    result = self._execute_tool(name, args)
                    output = {"success": True, "result": result}
                    logger.info(f"Tool '{name}' executed successfully")
                except Exception as exc:
                    output = {"success": False, "error": str(exc)}
                    logger.warning(f"Tool '{name}' failed: {exc}")

                messages.append({
                    "role":         "tool",
                    "tool_call_id": tool_call.id,
                    "content":      json.dumps(output, default=str)[:6000],
                })

        return {
            "answer": "Analysis stopped: too many tool calls. Please ask a more specific question.",
            "chart":  self.last_chart_json,
            "key_findings": [],
            "analysis_type": "general",
        }

    def ask_stream(self, question: str) -> Generator[dict, None, None]:
        """
        Streaming analysis.
        Yields dicts: {"text": "..."} or {"chart": "..."} or {"done": True}
        """
        self.last_chart_json = None
        messages = self._build_messages(question)
        full_answer_parts: list[str] = []

        for iteration in range(MAX_TOOL_ITERATIONS):
            response = client.chat.completions.create(
                model=MODEL,
                messages=messages,
                tools=TOOLS,
                tool_choice="auto",
                temperature=0,
            )
            message = response.choices[0].message

            if not message.tool_calls:
                break

            messages.append(message.model_dump(exclude_none=True))

            for tool_call in message.tool_calls:
                name = tool_call.function.name
                try:
                    args = json.loads(tool_call.function.arguments)
                    result = self._execute_tool(name, args)
                    output = {"success": True, "result": result}
                except Exception as exc:
                    output = {"success": False, "error": str(exc)}

                messages.append({
                    "role":         "tool",
                    "tool_call_id": tool_call.id,
                    "content":      json.dumps(output, default=str)[:6000],
                })
        else:
            yield {"text": "Analysis stopped: too many tool calls. Please ask a more specific question."}
            yield {"done": True}
            return

        # Stream the final explanation
        stream = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            temperature=0,
            stream=True,
        )

        for chunk in stream:
            delta = chunk.choices[0].delta
            content = delta.content
            if content:
                full_answer_parts.append(content)
                yield {"text": content}

        # Emit chart if any
        if self.last_chart_json:
            yield {"chart": self.last_chart_json}

        # Persist session
        full_answer = "".join(full_answer_parts)
        new_turns = [
            {"role": "user",      "content": question},
            {"role": "assistant", "content": full_answer},
        ]
        memory_store.append_messages(self.session_id, new_turns, user_id=self.user_id)

        yield {"done": True}


# ── Helpers ───────────────────────────────────────────────────────────────────

def _extract_findings(text: str) -> list[str]:
    """Pull bullet points from the AI response as key findings."""
    lines = text.split("\n")
    findings = []
    for line in lines:
        line = line.strip()
        if line.startswith(("- ", "• ", "* ")):
            clean = re.sub(r"^[-•*]\s+", "", line).strip()
            if clean and len(clean) > 10:
                findings.append(clean)
    return findings[:6]


def _classify_question(question: str) -> str:
    q = question.lower()
    if any(w in q for w in ["chart", "graph", "plot", "visual", "show me"]):
        return "visualization"
    if any(w in q for w in ["anomal", "outlier", "unusual", "weird", "abnormal"]):
        return "anomaly"
    if any(w in q for w in ["missing", "null", "empty", "duplicate", "quality"]):
        return "quality"
    if any(w in q for w in ["sql", "query", "select"]):
        return "sql"
    if any(w in q for w in ["trend", "over time", "monthly", "weekly", "yearly"]):
        return "trend"
    if any(w in q for w in ["top", "best", "highest", "lowest", "worst", "ranking"]):
        return "ranking"
    if any(w in q for w in ["compare", "versus", "vs", "difference", "between"]):
        return "comparison"
    return "general"
