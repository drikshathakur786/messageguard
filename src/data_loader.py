import io
import urllib.request
import zipfile
from pathlib import Path
import pandas as pd

DEFAULT_DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "raw" / "SMSSpamCollection"
UCI_DATASET_URL = "https://archive.ics.uci.edu/static/public/228/sms+spam+collection.zip"


def download_dataset(dest_path: Path = DEFAULT_DATA_PATH, timeout: int = 20) -> Path:
    """Downloads and extracts the SMS Spam Collection dataset from UCI."""
    dest_path = Path(dest_path)
    if dest_path.is_file():
        return dest_path

    dest_path.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(UCI_DATASET_URL, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        content = resp.read()

    with zipfile.ZipFile(io.BytesIO(content)) as zf:
        with zf.open("SMSSpamCollection") as src, open(dest_path, "wb") as dst:
            dst.write(src.read())

    return dest_path


def load_dataset(filepath: str | Path = DEFAULT_DATA_PATH, auto_download: bool = False) -> pd.DataFrame:
    """Loads and standardizes the SMS Spam Collection dataset."""
    path = Path(filepath)
    if not path.is_file():
        if auto_download:
            download_dataset(path)
        else:
            raise FileNotFoundError(f"Dataset file not found at: {path}")

    df = pd.read_csv(
        path,
        sep="\t",
        names=["label", "text"],
        header=None,
        quoting=3,
        encoding="utf-8",
        dtype={"label": "string", "text": "string"},
    )

    df["label"] = df["label"].str.strip().str.lower()
    df["text"] = df["text"].fillna("").str.strip()

    valid_labels = {"ham", "spam"}
    df = df[df["label"].isin(valid_labels)].copy()
    df = df[df["text"].str.len() > 0].reset_index(drop=True)

    df["is_spam"] = (df["label"] == "spam").astype(int)
    return df


def get_dataset_stats(df: pd.DataFrame) -> dict:
    """Calculates dataset distribution and data quality statistics."""
    total = len(df)
    counts = df["label"].value_counts().to_dict()
    duplicates = int(df.duplicated(subset=["text"]).sum())

    ham_count = counts.get("ham", 0)
    spam_count = counts.get("spam", 0)

    return {
        "total_messages": total,
        "ham_count": ham_count,
        "spam_count": spam_count,
        "spam_ratio": round(spam_count / total, 4) if total > 0 else 0.0,
        "duplicate_messages": duplicates,
    }


if __name__ == "__main__":
    df = load_dataset()
    stats = get_dataset_stats(df)
    print("Dataset Summary:")
    for key, value in stats.items():
        print(f"  {key}: {value}")
