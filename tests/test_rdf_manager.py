"""Tests für RDFManager."""
import pandas as pd
import pytest

from app.core.rdf_manager import RDFManager


def test_add_transaction():
    mgr = RDFManager()
    mgr.add_transaction("Firma A", "Firma B", 250000)
    results = mgr.get_all_transactions()
    assert len(results) == 1
    assert "Firma_A" in results[0]["sender"]
    assert "Firma_B" in results[0]["receiver"]


def test_load_from_dataframe():
    mgr = RDFManager()
    df = pd.DataFrame({
        "Absender": ["A", "B"],
        "Empfänger": ["B", "C"],
        "Betrag": [100, 200],
    })
    mgr.load_from_dataframe(df)
    results = mgr.get_all_transactions()
    assert len(results) == 2


def test_export_import_ttl(tmp_path):
    mgr = RDFManager()
    mgr.add_transaction("X", "Y", 500)
    ttl_path = tmp_path / "test.ttl"
    mgr.export_ttl(ttl_path)
    assert ttl_path.exists()

    mgr2 = RDFManager()
    mgr2.import_ttl(ttl_path)
    results = mgr2.get_all_transactions()
    assert len(results) == 1


def test_clear():
    mgr = RDFManager()
    mgr.add_transaction("A", "B", 1)
    mgr.clear()
    results = mgr.get_all_transactions()
    assert len(results) == 0
