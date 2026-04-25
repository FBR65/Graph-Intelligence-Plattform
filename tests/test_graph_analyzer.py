"""Tests für GraphAnalyzer."""
import networkx as nx

from app.core.graph_analyzer import GraphAnalyzer


def test_find_cycles():
    analyzer = GraphAnalyzer()
    analyzer.from_edges([
        ("A", "B", 100),
        ("B", "C", 200),
        ("C", "A", 300),
    ])
    cycles = analyzer.find_cycles()
    assert len(cycles) >= 1
    assert any("A" in c and "B" in c and "C" in c for c in cycles)


def test_no_cycles():
    analyzer = GraphAnalyzer()
    analyzer.from_edges([
        ("A", "B", 100),
        ("B", "C", 200),
    ])
    cycles = analyzer.find_cycles()
    assert len(cycles) == 0


def test_find_path():
    analyzer = GraphAnalyzer()
    analyzer.from_edges([
        ("A", "B", 100),
        ("B", "C", 200),
        ("C", "D", 300),
    ])
    path = analyzer.find_path("A", "D")
    assert path == ["A", "B", "C", "D"]


def test_pagerank():
    analyzer = GraphAnalyzer()
    analyzer.from_edges([
        ("A", "B", 100),
        ("B", "C", 200),
        ("C", "A", 300),
    ])
    pr = analyzer.calculate_pagerank()
    assert set(pr.keys()) == {"A", "B", "C"}
    assert all(0 < v < 1 for v in pr.values())


def test_betweenness():
    analyzer = GraphAnalyzer()
    analyzer.from_edges([
        ("A", "B", 1),
        ("B", "C", 1),
        ("A", "C", 1),
    ])
    bc = analyzer.calculate_betweenness()
    assert "B" in bc
