import pytest
from pathlib import Path
from src.data_loader import load_dataset, get_dataset_stats


def test_load_dataset_success():
    df = load_dataset()
    assert not df.empty
    assert set(["label", "text", "is_spam"]).issubset(df.columns)
    assert set(df["label"].unique()) == {"ham", "spam"}
    assert set(df["is_spam"].unique()) == {0, 1}


def test_missing_dataset_raises():
    with pytest.raises(FileNotFoundError):
        load_dataset(Path("data/raw/non_existent_file.csv"))


def test_dataset_stats_structure():
    df = load_dataset()
    stats = get_dataset_stats(df)
    assert stats["total_messages"] > 0
    assert stats["ham_count"] + stats["spam_count"] == stats["total_messages"]
    assert 0.0 < stats["spam_ratio"] < 1.0
