import os
import re
from typing import Tuple

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

RAW_PATH = os.path.join("data", "raw", "reddit.csv")
PROCESSED_DIR = os.path.join("data", "processed")
TRAIN_PATH = os.path.join(PROCESSED_DIR, "train.csv")
TEST_PATH = os.path.join(PROCESSED_DIR, "test.csv")


URL_PATTERN = re.compile(r"https?://\S+|www\.\S+")
MENTION_PATTERN = re.compile(r"@[A-Za-z0-9_]+")
SPECIAL_CHARS_PATTERN = re.compile(r"[^\w\s.,!?']", re.UNICODE)


def clean_text(text: str) -> str:
    if not isinstance(text, str):
        return ""
    text = URL_PATTERN.sub("", text)
    text = MENTION_PATTERN.sub("", text)
    text = SPECIAL_CHARS_PATTERN.sub(" ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip().lower()


def load_raw_dataset() -> pd.DataFrame:
    if not os.path.exists(RAW_PATH):
        raise FileNotFoundError(f"Raw dataset not found at {RAW_PATH}. Run download_reddit_dataset.py first.")

    df = pd.read_csv(RAW_PATH)

    # Try to map columns to 'text' and 'label'
    if "text" not in df.columns or "label" not in df.columns:
        # assume first is text, last is label
        df = df.rename(columns={df.columns[0]: "text", df.columns[-1]: "label"})

    return df[["text", "label"]]


def exploratory_analysis(df: pd.DataFrame) -> None:
    print("\n=== Exploratory Data Analysis ===")
    print(f"Total comments: {len(df)}")

    print("\nLabel distribution (counts):")
    print(df["label"].value_counts())

    print("\nLabel distribution (%):")
    print((df["label"].value_counts(normalize=True) * 100).round(2))

    lengths = df["text"].astype(str).str.len()
    print("\nText length statistics (characters):")
    print(lengths.describe())


def maybe_handle_class_imbalance(df: pd.DataFrame, min_per_class: int = 300) -> pd.DataFrame:
    """Simple check: ensure at least min_per_class examples per label by downsampling to the smallest class.
    """
    label_counts = df["label"].value_counts()
    print("\nLabel counts before balancing:")
    print(label_counts)

    min_count = label_counts.min()
    if min_count < min_per_class:
        print(f"Warning: some classes have less than {min_per_class} samples (min={min_count}).")

    # Downsample all classes to min_count to get a balanced dataset
    balanced_frames = []
    for label, count in label_counts.items():
        class_df = df[df["label"] == label]
        sampled = class_df.sample(n=min_count, random_state=42)
        balanced_frames.append(sampled)

    balanced_df = pd.concat(balanced_frames).sample(frac=1.0, random_state=42).reset_index(drop=True)

    print("\nLabel counts after balancing:")
    print(balanced_df["label"].value_counts())
    return balanced_df


def split_train_test(df: pd.DataFrame, test_size: float = 0.2, random_state: int = 42) -> Tuple[pd.DataFrame, pd.DataFrame]:
    X_train, X_test, y_train, y_test = train_test_split(
        df["text"],
        df["label"],
        test_size=test_size,
        random_state=random_state,
        stratify=df["label"],
    )

    train_df = pd.DataFrame({"text": X_train, "label": y_train})
    test_df = pd.DataFrame({"text": X_test, "label": y_test})
    return train_df, test_df


def main() -> None:
    os.makedirs(PROCESSED_DIR, exist_ok=True)

    print(f"Loading raw dataset from {RAW_PATH}...")
    df = load_raw_dataset()

    print("Cleaning text...")
    df["text"] = df["text"].astype(str).apply(clean_text)
    
    # Remove any NaN or empty strings
    df = df.dropna(subset=["text", "label"])
    df = df[df["text"].str.strip() != ""]
    df = df.reset_index(drop=True)

    exploratory_analysis(df)

    balanced_df = maybe_handle_class_imbalance(df)

    train_df, test_df = split_train_test(balanced_df, test_size=0.2, random_state=42)

    train_df.to_csv(TRAIN_PATH, index=False)
    test_df.to_csv(TEST_PATH, index=False)

    print(f"\nSaved train set to {TRAIN_PATH} ({len(train_df)} rows)")
    print(f"Saved test set to {TEST_PATH} ({len(test_df)} rows)")


if __name__ == "__main__":
    main()
