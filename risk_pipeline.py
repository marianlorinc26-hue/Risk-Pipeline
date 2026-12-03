import json
import sys
from pathlib import Path


def main() -> None:
    base_dir = Path(__file__).resolve().parent
    src_dir = str(base_dir / "src")
    if src_dir not in sys.path:
        sys.path.insert(0, src_dir)

    from risk_pipeline.data import (
        load_raw_data,
        query_risk_summary,
        save_to_sqlite,
        validate_data,
    )

    try:
        from risk_pipeline.model import train_and_evaluate
    except ModuleNotFoundError as exc:
        if exc.name == "sklearn" or (exc.name or "").startswith("sklearn."):
            print(
                "Missing scikit-learn. Install it with: python -m pip install scikit-learn",
                file=sys.stderr,
            )
            sys.exit(1)
        raise

    data_path = base_dir / "german.data"
    csv_path = base_dir / "german_credit.csv"
    db_path = base_dir / "data" / "risk.db"
    metrics_path = base_dir / "artifacts" / "metrics.json"

    df = load_raw_data(data_path)
    validate_data(df)
    df.to_csv(csv_path, index=False)

    save_to_sqlite(df, db_path)
    summary = query_risk_summary(db_path)

    print(f"Loaded {df.shape[0]} rows, {df.shape[1]} columns")
    print("=== SQLite Risk Summary ===")
    print(summary.to_string(index=False), "\n")

    results = train_and_evaluate(df)

    metrics = {
        key: results[key]
        for key in ("roc_auc", "cost_penalty", "confusion_matrix", "tn", "fp", "fn", "tp")
    }
    metrics_path.parent.mkdir(parents=True, exist_ok=True)
    metrics_path.write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    print("=== Confusion Matrix (rows=actual, cols=pred) ===")
    print(results["confusion_matrix"], "\n")
    print("=== Classification Report ===")
    print(results["classification_report"])
    print(f"ROC-AUC: {results['roc_auc']:.4f}")
    print(f"Cost Matrix Penalty: {results['cost_penalty']}")


if __name__ == "__main__":
    main()
