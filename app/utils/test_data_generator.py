"""TestDataGenerator – Erzeugt CSV-Szenarien für Robustheitstests."""
from __future__ import annotations

import csv
import random
from pathlib import Path

SCENARIOS = Path(__file__).resolve().parents[2] / "data" / "test_scenarios"


def _write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["Absender", "Empfänger", "Betrag"])
        writer.writeheader()
        writer.writerows(rows)


def generate_it_dependency() -> Path:
    """IT-Deadlock: Auth → DB → LDAP → Auth."""
    rows = [
        {"Absender": "Auth-Service", "Empfänger": "Datenbank", "Betrag": 1},
        {"Absender": "Datenbank", "Empfänger": "LDAP-Server", "Betrag": 1},
        {"Absender": "LDAP-Server", "Empfänger": "Auth-Service", "Betrag": 1},
    ]
    path = SCENARIOS / "it_dependency.csv"
    _write_csv(path, rows)
    return path


def generate_supply_chain() -> Path:
    """Logistik-Engpass: Rohstoff → Schmelze → Fabrik → Lager → Rohstoff."""
    rows = [
        {"Absender": "Rohstofflieferant", "Empfänger": "Schmelze", "Betrag": 50000},
        {"Absender": "Schmelze", "Empfänger": "Fabrik", "Betrag": 45000},
        {"Absender": "Fabrik", "Empfänger": "Lager", "Betrag": 40000},
        {"Absender": "Lager", "Empfänger": "Rohstofflieferant", "Betrag": 35000},
    ]
    path = SCENARIOS / "supply_chain.csv"
    _write_csv(path, rows)
    return path


def generate_iam_permissions() -> Path:
    """IAM-Privilege Escalation: Admin → User → Guest → Admin."""
    rows = [
        {"Absender": "Admin-Rolle", "Empfänger": "User-Rolle", "Betrag": 1},
        {"Absender": "User-Rolle", "Empfänger": "Guest-Rolle", "Betrag": 1},
        {"Absender": "Guest-Rolle", "Empfänger": "Admin-Rolle", "Betrag": 1},
    ]
    path = SCENARIOS / "iam_permissions.csv"
    _write_csv(path, rows)
    return path


def generate_noisy_data() -> Path:
    """Unsaubere Daten: Case-Fehler, Dubletten, fehlende Werte."""
    rows = [
        {"Absender": "  alpha gmbh  ", "Empfänger": "Beta AG", "Betrag": 10000},
        {"Absender": "ALPHA GMBH", "Empfänger": "beta ag", "Betrag": 5000},
        {"Absender": "Beta AG", "Empfänger": "Gamma KG", "Betrag": 8000},
        {"Absender": "Gamma KG", "Empfänger": "  alpha gmbh", "Betrag": 12000},
        {"Absender": "", "Empfänger": "Delta OHG", "Betrag": 3000},
        {"Absender": "Delta OHG", "Empfänger": "", "Betrag": 4000},
    ]
    path = SCENARIOS / "noisy_data.csv"
    _write_csv(path, rows)
    return path


def generate_large_random(nodes: int = 100, edges: int = 300) -> Path:
    """Großer zufälliger Graph für Performance-Tests."""
    names = [f"Node_{i:03d}" for i in range(nodes)]
    rows = []
    for _ in range(edges):
        src, dst = random.sample(names, 2)
        amount = random.randint(1000, 100000)
        rows.append({"Absender": src, "Empfänger": dst, "Betrag": amount})
    path = SCENARIOS / f"random_{nodes}_{edges}.csv"
    _write_csv(path, rows)
    return path


def generate_all() -> list[Path]:
    """Erzeugt alle Standard-Testdaten."""
    paths = [
        generate_it_dependency(),
        generate_supply_chain(),
        generate_iam_permissions(),
        generate_noisy_data(),
    ]
    return paths
