import os
import requests
import pandas as pd

DATA_URL = "https://raw.githubusercontent.com/Himanshu-1703/reddit-sentiment-analysis/refs/heads/main/data/reddit.csv"
RAW_DIR = os.path.join("data", "raw")
OUTPUT_PATH = os.path.join(RAW_DIR, "reddit.csv")


def ensure_dirs() -> None:
    os.makedirs(RAW_DIR, exist_ok=True)


def download_dataset() -> pd.DataFrame:
    print(f"Downloading dataset from {DATA_URL}...")
    response = requests.get(DATA_URL)
    response.raise_for_status()

    ensure_dirs()
    with open(OUTPUT_PATH, "wb") as f:
        f.write(response.content)

    print(f"Saved dataset to {OUTPUT_PATH}")
    df = pd.read_csv(OUTPUT_PATH)
    return df


def show_basic_stats(df: pd.DataFrame) -> None:
    print("\n=== Dataset Info ===")
    print(f"Number of rows: {len(df)}")
    print(f"Columns: {list(df.columns)}")

    # Try to infer text/label columns
    text_col = "text" if "text" in df.columns else df.columns[0]
    label_col = "label" if "label" in df.columns else df.columns[1]

    print("\nSample rows:")
    print(df[[text_col, label_col]].head())

    print("\nLabel distribution:")
    print(df[label_col].value_counts(normalize=False))
    print("\nLabel distribution (%):")
    print((df[label_col].value_counts(normalize=True) * 100).round(2))


if __name__ == "__main__":
    df = download_dataset()
    show_basic_stats(df)
