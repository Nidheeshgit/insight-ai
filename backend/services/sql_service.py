"""
INSIGHT AI — DuckDB SQL Execution Service
Safe, read-only analytical queries only.
"""
import re
import time
import duckdb
import pandas as pd
from pathlib import Path
from core.config import DUCKDB_PATH
from core.logging_config import logger

# Ensure DuckDB parent directory exists before database access
if DUCKDB_PATH and DUCKDB_PATH != ":memory:":
    try:
        Path(DUCKDB_PATH).parent.mkdir(parents=True, exist_ok=True)
    except Exception:
        pass

# SQL keywords and functions that are never allowed
_BLOCKED = re.compile(
    r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|TRUNCATE|EXEC|EXECUTE"
    r"|PRAGMA|ATTACH|DETACH|COPY|LOAD|IMPORT|EXPORT|CALL|BEGIN|COMMIT"
    r"|ROLLBACK|GRANT|REVOKE"
    r"|READ_CSV|READ_CSV_AUTO|READ_PARQUET|READ_JSON|READ_JSON_AUTO|READ_TEXT|READ_BLOB"
    r"|SCAN_PARQUET|GLOB)\b",
    re.IGNORECASE,
)


def validate_sql(sql: str) -> tuple[bool, bool, str | None]:
    """
    Returns (valid, safe, error_message).
    - valid: syntactically parseable
    - safe: only SELECT statements, no dangerous keywords
    """
    stripped = sql.strip()
    if not stripped:
        return False, False, "SQL query is empty."

    if not re.match(r"^\s*SELECT\b", stripped, re.IGNORECASE):
        return True, False, "Only SELECT queries are permitted."

    if _BLOCKED.search(stripped):
        m = _BLOCKED.search(stripped)
        return True, False, f"Keyword '{m.group()}' is not allowed in queries."

    return True, True, None


def execute_safe_sql(df: pd.DataFrame, sql: str, table_name: str = "dataset") -> dict:
    """
    Register df as a DuckDB table named `table_name`, execute SELECT, return results.
    """
    valid, safe, err = validate_sql(sql)
    if not safe:
        raise ValueError(err or "Unsafe SQL detected.")

    # Replace generic table references with actual table name
    con = duckdb.connect(config={"enable_external_access": False})
    try:
        con.register(table_name, df)
        t0 = time.perf_counter()
        result = con.execute(sql).df()
        elapsed = (time.perf_counter() - t0) * 1000

        # Convert to JSON-safe format
        result_clean = result.astype(object).where(pd.notna(result), None)

        columns = result_clean.columns.tolist()
        rows = result_clean.values.tolist()

        logger.info(f"SQL executed in {elapsed:.1f}ms — {len(rows)} rows returned")
        return {
            "columns": columns,
            "rows": rows,
            "row_count": len(rows),
            "execution_time_ms": round(elapsed, 2),
        }
    finally:
        con.close()


def generate_sql_with_llm(df: pd.DataFrame, question: str, table_name: str = "dataset") -> dict:
    """
    Ask Groq to generate a SQL query for the given question.
    Returns { sql, explanation }.
    """
    from services.llm_service import client, MODEL

    col_info = []
    for col in df.columns:
        dtype = str(df[col].dtype)
        sample = df[col].dropna().head(3).tolist()
        col_info.append(f"  {col} ({dtype}): e.g. {sample}")

    schema = "\n".join(col_info)
    prompt = f"""You are an expert SQL analyst.

Table name: `{table_name}`
Columns:
{schema}

User question: "{question}"

Write a single valid DuckDB SELECT query that answers this question.
Respond in JSON format:
{{
  "sql": "SELECT ...",
  "explanation": "This query ..."
}}

Rules:
- Only SELECT statements
- No INSERT/UPDATE/DELETE/DROP
- Use exact column names from the schema
- DuckDB SQL dialect
- Return only the JSON, no extra text"""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
    )

    import json
    content = response.choices[0].message.content.strip()
    # Strip markdown code blocks if present
    content = re.sub(r"```(?:json)?\s*", "", content).strip("```").strip()
    try:
        parsed = json.loads(content)
        return {"sql": parsed.get("sql", ""), "explanation": parsed.get("explanation", "")}
    except json.JSONDecodeError:
        # Fallback: extract SQL between backticks
        sql_match = re.search(r"SELECT.*?;", content, re.DOTALL | re.IGNORECASE)
        sql = sql_match.group(0) if sql_match else ""
        return {"sql": sql, "explanation": content}
