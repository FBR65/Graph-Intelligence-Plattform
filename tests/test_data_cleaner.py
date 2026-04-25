"""Tests für DataCleaner."""
import pandas as pd
import pytest

from app.core.data_cleaner import DataCleaner


def test_normalize_names():
    df = pd.DataFrame({
        "Absender": ["  alpha gmbh  ", "BETA AG"],
        "Empfänger": ["Gamma Kg", " delta ohg "],
        "Betrag": [100, 200],
    })
    result = DataCleaner.normalize_names(df)
    assert result["Absender"].tolist() == ["Alpha Gmbh", "Beta Ag"]
    assert result["Empfänger"].tolist() == ["Gamma Kg", "Delta Ohg"]


def test_remove_incomplete():
    df = pd.DataFrame({
        "Absender": ["A", "", "B"],
        "Empfänger": ["B", "C", ""],
        "Betrag": [100, 200, 300],
    })
    result = DataCleaner.remove_incomplete(df)
    assert len(result) == 1
    assert result["Absender"].iloc[0] == "A"


def test_deduplicate():
    df = pd.DataFrame({
        "Absender": ["A", "A"],
        "Empfänger": ["B", "B"],
        "Betrag": [100, 200],
    })
    result = DataCleaner.deduplicate(df)
    assert len(result) == 1
    assert result["Betrag"].iloc[0] == 300


def test_validate_schema_missing():
    df = pd.DataFrame({"sender": ["A"], "receiver": ["B"]})
    with pytest.raises(ValueError, match="Missing required columns"):
        DataCleaner.validate_schema(df)


def test_clean_pipeline():
    df = pd.DataFrame({
        "Absender": ["  alpha gmbh  ", "ALPHA GMBH", ""],
        "Empfänger": ["Beta Ag", "beta ag", "Gamma Kg"],
        "Betrag": [10000, 5000, 8000],
    })
    result = DataCleaner.clean(df)
    assert len(result) == 1
    assert result["Absender"].iloc[0] == "Alpha Gmbh"
    assert result["Empfänger"].iloc[0] == "Beta Ag"
    assert result["Betrag"].iloc[0] == 15000
