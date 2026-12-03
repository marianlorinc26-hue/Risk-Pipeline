from pathlib import Path

import pytest

from risk_pipeline.config import COLUMNS
from risk_pipeline.data import (
    load_raw_data,
    query_risk_summary,
    save_to_sqlite,
    validate_data,
)

DATA_PATH = Path(__file__).resolve().parents[1] / "german.data"


def test_load_and_validate_german_data() -> None:
    df = load_raw_data(DATA_PATH)
    assert df.shape == (1000, 21)
    assert list(df.columns) == COLUMNS
    assert set(df["target"].unique()) == {0, 1}
    validate_data(df)


def test_validate_data_rejects_invalid_values() -> None:
    base_df = load_raw_data(DATA_PATH)
    invalid_cases = [
        ("checking_status", None),
        ("target", 99),
        ("checking_status", "INVALID"),
    ]
    for column, bad_value in invalid_cases:
        invalid_df = base_df.copy()
        invalid_df.loc[0, column] = bad_value
        with pytest.raises(ValueError):
            validate_data(invalid_df)


def test_sqlite_roundtrip_and_sql_summary(tmp_path: Path) -> None:
    df = load_raw_data(DATA_PATH)
    db_path = tmp_path / "test.db"
    save_to_sqlite(df, db_path)
    summary = query_risk_summary(db_path)

    assert set(summary.columns) == {
        "checking_status",
        "loan_count",
        "bad_rate_pct",
        "avg_credit_amount",
    }
    assert int(summary["loan_count"].sum()) == 1000


def test_train_and_evaluate_metrics() -> None:
    pytest.importorskip("sklearn")
    from risk_pipeline.model import train_and_evaluate

    df = load_raw_data(DATA_PATH)
    metrics = train_and_evaluate(df)

    assert 0.5 < metrics["roc_auc"] <= 1.0
    assert metrics["cost_penalty"] > 0
    assert metrics["tn"] + metrics["fp"] + metrics["fn"] + metrics["tp"] == 200
