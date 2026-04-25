"""DataCleaner – CSV-Parsing, Normalisierung, Deduplizierung."""
from __future__ import annotations

import logging
from pathlib import Path

import pandas as pd

logger = logging.getLogger(__name__)

REQUIRED_COLUMNS = {"Absender", "Empfänger", "Betrag"}


class DataCleaner:
    """Bereinigt Roh-CSV-Daten für den Import in den RDF-Graph."""

    @staticmethod
    def normalize_names(df: pd.DataFrame) -> pd.DataFrame:
        """Entfernt Leerzeichen, konvertiert in Title-Case."""
        df = df.copy()
        for col in ("Absender", "Empfänger"):
            if col in df.columns:
                df[col] = (
                    df[col]
                    .astype(str)
                    .str.strip()
                    .str.title()
                )
        return df

    @staticmethod
    def remove_incomplete(df: pd.DataFrame) -> pd.DataFrame:
        """Entfernt Zeilen mit fehlenden oder leeren Absender-/Empfänger-Werten."""
        before = len(df)
        # Leere Strings als NaN behandeln
        df = df.replace({"Absender": {"": pd.NA}, "Empfänger": {"": pd.NA}})
        df = df.dropna(subset=["Absender", "Empfänger"])
        after = len(df)
        if before != after:
            logger.info("Removed %d incomplete rows", before - after)
        return df

    @staticmethod
    def deduplicate(df: pd.DataFrame) -> pd.DataFrame:
        """Aggregiert Dubletten (gleicher Absender→Empfänger) durch Summierung."""
        before = len(df)
        df = (
            df.groupby(["Absender", "Empfänger"], as_index=False)
            .agg({"Betrag": "sum"})
        )
        after = len(df)
        if before != after:
            logger.info("Deduplicated %d rows → %d unique edges", before, after)
        return df

    @staticmethod
    def validate_schema(df: pd.DataFrame) -> None:
        """Prüft, ob alle Pflichtspalten vorhanden sind."""
        missing = REQUIRED_COLUMNS - set(df.columns)
        if missing:
            raise ValueError(f"Missing required columns: {missing}")

    @classmethod
    def clean(cls, df: pd.DataFrame) -> pd.DataFrame:
        """Führt alle Bereinigungsschritte sequentiell aus."""
        cls.validate_schema(df)
        df = cls.normalize_names(df)
        df = cls.remove_incomplete(df)
        df = cls.deduplicate(df)
        return df

    @classmethod
    def load_csv(cls, path: str | Path) -> pd.DataFrame:
        """Lädt und bereinigt eine CSV-Datei in einem Schritt."""
        path = Path(path)
        logger.info("Loading CSV: %s", path)
        df = pd.read_csv(path)
        return cls.clean(df)
