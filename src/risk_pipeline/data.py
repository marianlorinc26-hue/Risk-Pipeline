import re
import sqlite3
from pathlib import Path

import pandas as pd

from .config import COLUMNS, VALID_CATEGORIES


def _validate_table_name(table_name: str) -> str:
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", table_name):
        raise ValueError(f"Invalid SQL table name: {table_name!r}")
    return table_name


def load_raw_data(file_path: Path) -> pd.DataFrame:
    df = pd.read_csv(
        file_path,
        sep=r"\s+",
        header=None,
        names=COLUMNS,
    )
    df["target"] = df["target"].map({1: 0, 2: 1})
    return df


def validate_data(df: pd.DataFrame) -> None:
    if df.empty:
        raise ValueError("DataFrame is empty.")

    if list(df.columns) != COLUMNS:
        raise ValueError(f"Columns mismatch: expected {COLUMNS}, got {list(df.columns)}.")

    if df.isna().any().any():
        null_cols = df.columns[df.isna().any()].tolist()
        raise ValueError(f"DataFrame contains null values in columns: {null_cols}.")

    target_values = set(df["target"].unique())
    if not target_values.issubset({0, 1}):
        raise ValueError(f"Invalid target values found: {sorted(target_values)}.")

    numeric_checks = (
        ("duration", df["duration"] <= 0, "must be > 0"),
        ("credit_amount", df["credit_amount"] <= 0, "must be > 0"),
        ("age", df["age"] < 18, "must be >= 18"),
    )
    for col, invalid_mask, rule in numeric_checks:
        if invalid_mask.any():
            raise ValueError(f"Column {col!r} violates constraint ({rule}).")

    for col, valid_codes in VALID_CATEGORIES.items():
        unexpected = set(df[col].unique()) - valid_codes
        if unexpected:
            raise ValueError(f"Column {col!r} has invalid codes: {sorted(unexpected)}.")


def save_to_sqlite(
    df: pd.DataFrame,
    db_path: Path,
    table_name: str = "german_credit",
) -> None:
    safe_table = _validate_table_name(table_name)
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    try:
        df.to_sql(safe_table, conn, if_exists="replace", index=False)
    finally:
        conn.close()


def query_risk_summary(
    db_path: Path,
    table_name: str = "german_credit",
) -> pd.DataFrame:
    safe_table = _validate_table_name(table_name)
    query = f"""
        SELECT
            checking_status,
            COUNT(*) AS loan_count,
            ROUND(AVG(target) * 100, 2) AS bad_rate_pct,
            ROUND(AVG(credit_amount), 2) AS avg_credit_amount
        FROM {safe_table}
        GROUP BY checking_status
        ORDER BY bad_rate_pct DESC
    """
    conn = sqlite3.connect(db_path)
    try:
        return pd.read_sql_query(query, conn)
    finally:
        conn.close()
