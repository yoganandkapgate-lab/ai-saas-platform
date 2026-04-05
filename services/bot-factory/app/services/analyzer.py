"""
Data Analyzer — reads CSV/Excel, generates stats, calls Claude for insights.
"""

import os
import io
import json
import pandas as pd
from anthropic import Anthropic

client = Anthropic(api_key=os.getenv("CLAUDE_API_KEY"))
MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-4-20250514")

MAX_ROWS_PREVIEW = 5
MAX_COLS = 20


def _build_data_summary(df: pd.DataFrame, filename: str) -> str:
    """Build a concise data summary for Claude."""
    rows, cols = df.shape
    cols = min(cols, MAX_COLS)
    df = df.iloc[:, :cols]

    summary_lines = [
        f"File: {filename}",
        f"Rows: {rows}, Columns: {df.shape[1]}",
        f"Columns: {', '.join(df.columns.tolist())}",
        "",
        "Data Types:",
        df.dtypes.to_string(),
        "",
        "Missing Values:",
        df.isnull().sum().to_string(),
        "",
        "Sample Data (first 5 rows):",
        df.head(MAX_ROWS_PREVIEW).to_string(index=False),
    ]

    # Numeric stats
    numeric_cols = df.select_dtypes(include="number")
    if not numeric_cols.empty:
        summary_lines += ["", "Numeric Summary:", numeric_cols.describe().to_string()]

    return "\n".join(summary_lines)


async def analyze_file(file_bytes: bytes, filename: str, question: str = "") -> dict:
    """
    Main entry point.
    Returns: { summary, insights, recommendations, chart_suggestions }
    """
    # Read file
    try:
        if filename.endswith(".csv"):
            df = pd.read_csv(io.BytesIO(file_bytes))
        elif filename.endswith((".xlsx", ".xls")):
            df = pd.read_excel(io.BytesIO(file_bytes))
        else:
            raise ValueError("Only CSV and Excel files supported")
    except Exception as e:
        raise ValueError(f"Could not read file: {e}")

    data_summary = _build_data_summary(df, filename)

    user_question = f"\n\nUser's specific question: {question}" if question else ""

    prompt = f"""You are a data analyst helping an Indian business owner understand their data.

Here is their data:

{data_summary}
{user_question}

Analyze this data and return a JSON response with EXACTLY this structure:
{{
  "summary": "2-3 sentence plain-language summary of what this data contains",
  "insights": [
    "Key insight 1 (specific, with numbers)",
    "Key insight 2 (specific, with numbers)",
    "Key insight 3 (specific, with numbers)",
    "Key insight 4 (specific, with numbers)",
    "Key insight 5 (specific, with numbers)"
  ],
  "recommendations": [
    "Actionable recommendation 1 for this business",
    "Actionable recommendation 2 for this business",
    "Actionable recommendation 3 for this business"
  ],
  "chart_suggestions": [
    {{"type": "bar/line/pie", "x": "column_name", "y": "column_name", "title": "Chart title"}}
  ],
  "answer": "Direct answer to user's specific question if asked, otherwise empty string"
}}

Rules:
- Use simple language — owner may not be technical
- Insights must have actual numbers from the data
- Recommendations must be practical and actionable for an Indian SMB
- Suggest max 2 charts that would be most useful
- If data has sales/revenue: highlight top performers, trends
- If data has customer info: highlight patterns
- Return ONLY valid JSON. No markdown, no explanation."""

    response = client.messages.create(
        model=MODEL,
        max_tokens=2048,
        messages=[{"role": "user", "content": prompt}],
    )

    text = response.content[0].text.strip()
    if text.startswith("```"):
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]
        text = text.strip()

    result = json.loads(text)
    result["rows"] = len(df)
    result["columns"] = df.shape[1]
    result["filename"] = filename

    return result
