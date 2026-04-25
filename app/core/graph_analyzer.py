"""GraphAnalyzer – NetworkX-basierte Graph-Analyse."""
from __future__ import annotations

import logging
from typing import Any

import networkx as nx

logger = logging.getLogger(__name__)


class GraphAnalyzer:
    """Analysiert RDF-Transaktionsdaten mit NetworkX-Algorithmen."""

    def __init__(self) -> None:
        self.nx_graph: nx.DiGraph = nx.DiGraph()

    # ------------------------------------------------------------------ #
    # Construction
    # ------------------------------------------------------------------ #
    def from_rdf_results(self, results: list[dict[str, Any]]) -> None:
        """Baut einen NetworkX DiGraph aus RDF-Query-Ergebnissen auf."""
        self.nx_graph.clear()
        for row in results:
            sender = row.get("sender", "").split("#")[-1].replace("_", " ")
            receiver = row.get("receiver", "").split("#")[-1].replace("_", " ")
            amount = float(row.get("amount", 0))
            if sender and receiver:
                self.nx_graph.add_edge(sender, receiver, weight=amount)
        logger.info("Built NetworkX graph with %d nodes and %d edges",
                    self.nx_graph.number_of_nodes(),
                    self.nx_graph.number_of_edges())

    def from_edges(self, edges: list[tuple[str, str, float]]) -> None:
        """Baut den Graphen direkt aus einer Kantenliste auf."""
        self.nx_graph.clear()
        for src, dst, weight in edges:
            self.nx_graph.add_edge(src, dst, weight=weight)

    # ------------------------------------------------------------------ #
    # Cycle detection
    # ------------------------------------------------------------------ #
    def find_cycles(self) -> list[list[str]]:
        """Gibt alle einfachen Zyklen im gerichteten Graphen zurück."""
        cycles = list(nx.simple_cycles(self.nx_graph))
        logger.info("Found %d cycles", len(cycles))
        return cycles

    def has_cycle(self) -> bool:
        """Prüft, ob mindestens ein Zyklus existiert."""
        try:
            next(nx.simple_cycles(self.nx_graph))
            return True
        except StopIteration:
            return False

    # ------------------------------------------------------------------ #
    # Path analysis
    # ------------------------------------------------------------------ #
    def find_path(self, source: str, target: str) -> list[str] | None:
        """Kürzester Pfad (unweighted) zwischen zwei Knoten."""
        try:
            return nx.shortest_path(self.nx_graph, source=source, target=target)
        except nx.NetworkXNoPath:
            return None

    def find_weighted_path(self, source: str, target: str) -> list[str] | None:
        """Kürzester Pfad (gewichtet nach Betrag) zwischen zwei Knoten."""
        try:
            return nx.shortest_path(
                self.nx_graph, source=source, target=target, weight="weight"
            )
        except nx.NetworkXNoPath:
            return None

    # ------------------------------------------------------------------ #
    # Centrality
    # ------------------------------------------------------------------ #
    def calculate_pagerank(self) -> dict[str, float]:
        """Berechnet PageRank für alle Knoten."""
        return nx.pagerank(self.nx_graph, weight="weight")

    def calculate_betweenness(self) -> dict[str, float]:
        """Berechnet Betweenness-Centrality für alle Knoten."""
        return nx.betweenness_centrality(self.nx_graph, weight="weight")

    def calculate_centrality(self) -> dict[str, dict[str, float]]:
        """Kombinierte Centrality-Metriken."""
        return {
            "pagerank": self.calculate_pagerank(),
            "betweenness": self.calculate_betweenness(),
        }

    # ------------------------------------------------------------------ #
    # Subgraph helpers
    # ------------------------------------------------------------------ #
    def get_subgraph(self, nodes: list[str]) -> nx.DiGraph:
        """Extrahiert einen induzierten Subgraphen aus den gegebenen Knoten."""
        return self.nx_graph.subgraph(nodes).copy()

    def get_cycle_subgraphs(self) -> list[nx.DiGraph]:
        """Gibt für jeden Zyklus einen Subgraphen zurück."""
        cycles = self.find_cycles()
        subgraphs = []
        for cycle in cycles:
            nodes = set(cycle)
            subgraphs.append(self.get_subgraph(list(nodes)))
        return subgraphs

    # ------------------------------------------------------------------ #
    # Metrics
    # ------------------------------------------------------------------ #
    def density(self) -> float:
        """Kantendichte des Graphen."""
        return nx.density(self.nx_graph)

    def node_count(self) -> int:
        return self.nx_graph.number_of_nodes()

    def edge_count(self) -> int:
        return self.nx_graph.number_of_edges()
