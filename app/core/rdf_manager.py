"""RDFManager – In-Memory RDF Triple-Store mit SPARQL."""
from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import pandas as pd
from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import RDF, RDFS, XSD

from app.core.data_cleaner import DataCleaner

logger = logging.getLogger(__name__)

DEFAULT_NAMESPACE = "http://betrugserkennung.de/tax#"


class RDFManager:
    """Wrapper um rdflib.Graph mit Namespace-Handling und CSV-Import."""

    def __init__(self, namespace: str = DEFAULT_NAMESPACE) -> None:
        self.graph = Graph()
        self.TAX = Namespace(namespace)
        self.graph.bind("tax", self.TAX)
        self.graph.bind("rdf", RDF)
        self.graph.bind("rdfs", RDFS)
        self.graph.bind("xsd", XSD)

    # ------------------------------------------------------------------ #
    # Helpers
    # ------------------------------------------------------------------ #
    def _uri(self, name: str) -> URIRef:
        """Erzeugt eine URIRef aus einem Entity-Namen (URL-safe)."""
        safe = name.replace(" ", "_").replace("/", "_")
        return URIRef(self.TAX[safe])

    # ------------------------------------------------------------------ #
    # CRUD
    # ------------------------------------------------------------------ #
    def add_transaction(
        self,
        sender: str,
        receiver: str,
        amount: float,
        **attrs: Any,
    ) -> None:
        """Fügt eine Transaktion als RDF-Tripel hinzu."""
        sender_uri = self._uri(sender)
        receiver_uri = self._uri(receiver)

        self.graph.add((sender_uri, RDF.type, self.TAX.Company))
        self.graph.add((receiver_uri, RDF.type, self.TAX.Company))
        self.graph.add((sender_uri, self.TAX.transfersTo, receiver_uri))
        self.graph.add((sender_uri, self.TAX.amount, Literal(float(amount), datatype=XSD.float)))

        for key, value in attrs.items():
            pred = self.TAX[key]
            self.graph.add((sender_uri, pred, Literal(value)))

        logger.debug("Added transaction: %s → %s (%.2f)", sender, receiver, amount)

    def clear(self) -> None:
        """Leert den gesamten Graphen."""
        self.graph.remove((None, None, None))
        logger.info("RDF graph cleared")

    # ------------------------------------------------------------------ #
    # Import / Export
    # ------------------------------------------------------------------ #
    def load_from_csv(self, path: str | Path) -> None:
        """Lädt bereinigte CSV-Daten in den Graphen."""
        df = DataCleaner.load_csv(path)
        for _, row in df.iterrows():
            self.add_transaction(
                sender=row["Absender"],
                receiver=row["Empfänger"],
                amount=row["Betrag"],
            )
        logger.info("Loaded %d transactions from %s", len(df), path)

    def load_from_dataframe(self, df: pd.DataFrame) -> None:
        """Lädt ein bereits bereinigtes DataFrame in den Graphen."""
        df = DataCleaner.clean(df)
        for _, row in df.iterrows():
            self.add_transaction(
                sender=row["Absender"],
                receiver=row["Empfänger"],
                amount=row["Betrag"],
            )
        logger.info("Loaded %d transactions from DataFrame", len(df))

    def export_ttl(self, path: str | Path) -> None:
        """Serialisiert den Graphen als Turtle-Datei."""
        path = Path(path)
        path.write_text(self.graph.serialize(format="turtle"), encoding="utf-8")
        logger.info("Exported TTL to %s", path)

    def import_ttl(self, path: str | Path) -> None:
        """Lädt eine Turtle-Datei in den Graphen."""
        self.graph.parse(str(path), format="turtle")
        logger.info("Imported TTL from %s", path)

    # ------------------------------------------------------------------ #
    # SPARQL
    # ------------------------------------------------------------------ #
    def query(self, sparql: str) -> list[dict[str, Any]]:
        """Führt eine SPARQL-SELECT-Query aus und gibt Ergebnisse als Dict-Liste zurück."""
        results = []
        for row in self.graph.query(sparql):
            results.append({str(k): str(v) for k, v in row.asdict().items()})
        return results

    def get_all_transactions(self) -> list[dict[str, Any]]:
        """Holt alle Transaktionen (Sender, Empfänger, Betrag)."""
        q = """
        PREFIX tax: <http://betrugserkennung.de/tax#>
        SELECT ?sender ?receiver ?amount
        WHERE {
            ?sender tax:transfersTo ?receiver .
            ?sender tax:amount ?amount .
        }
        """
        return self.query(q)
