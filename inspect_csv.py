import argparse
import sys
from pathlib import Path

import pandas as pd


def inspect_csv(file_path: Path, sep: str = ",", encoding: str = "utf-8", head_rows: int = 5) -> None:
    if not file_path.is_file():
        print(f"Error: File not found: {file_path}", file=sys.stderr)
        sys.exit(1)

    df = pd.read_csv(file_path, sep=sep, encoding=encoding)

    print("=== Shape ===")
    print(f"Rows: {df.shape[0]}, Columns: {df.shape[1]}\n")

    print("=== Info ===")
    df.info()
    print()

    print(f"=== First {head_rows} Rows ===")
    print(df.head(head_rows), "\n")

    print("=== Missing Values ===")
    print(df.isna().sum(), "\n")

    print("=== Duplicates ===")
    print(f"Duplicate rows: {df.duplicated().sum()}\n")

    print("=== Summary Statistics ===")
    print(df.describe(include="all"))


def main() -> None:
    parser = argparse.ArgumentParser(description="Load a CSV file with Pandas and display dataset info.")
    parser.add_argument("csv_path", type=Path, help="Path to the CSV file")
    parser.add_argument("--sep", default=",", help="Column delimiter (default: ,)")
    parser.add_argument("--encoding", default="utf-8", help="File encoding (default: utf-8)")
    parser.add_argument("--rows", type=int, default=5, help="Number of preview rows (default: 5)")
    args = parser.parse_args()

    inspect_csv(args.csv_path, sep=args.sep, encoding=args.encoding, head_rows=args.rows)


if __name__ == "__main__":
    main()
