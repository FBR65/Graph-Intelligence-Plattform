"""End-to-End Integrationstests."""
from pathlib import Path

import pandas as pd

from app.api.agent import ForensicAgent
from app.core.graph_analyzer import GraphAnalyzer
from app.core.rdf_manager import RDFManager
from app.utils.report_generator import ReportGenerator
from app.utils.test_data_generator import generate_all
from app.utils.visualizer import export_html


def test_full_pipeline_supply_chain(tmp_path) -> None:
    """Supply-Chain: Upload → RDF → Analyse → Visualisierung → Bericht."""
    # 1. Testdaten erzeugen
    paths = generate_all()
    sc_path = [p for p in paths if "supply" in p.name][0]

    # 2. RDF laden
    rdf = RDFManager()
    rdf.load_from_csv(sc_path)
    assert len(rdf.get_all_transactions()) == 4

    # 3. Graph-Analyse
    analyzer = GraphAnalyzer()
    analyzer.from_rdf_results(rdf.get_all_transactions())
    cycles = analyzer.find_cycles()
    assert len(cycles) >= 1

    # 4. Visualisierung
    html_path = export_html(analyzer.nx_graph, cycles, filename="test_graph.html")
    assert html_path.exists()

    # 5. PDF-Bericht
    reporter = ReportGenerator()
    pdf_path = reporter.generate_pdf(
        cycles=cycles,
        sparql_results=rdf.get_all_transactions(),
        metadata={"title": "Testbericht", "version": "0.1.0"},
        filename="test_report.pdf",
    )
    assert pdf_path.exists()
    assert pdf_path.stat().st_size > 0


def test_full_pipeline_it_deadlock(tmp_path) -> None:
    """IT-Deadlock: 3-Knoten-Zyklus erkennen."""
    from app.utils.test_data_generator import generate_it_dependency

    path = generate_it_dependency()
    rdf = RDFManager()
    rdf.load_from_csv(path)

    analyzer = GraphAnalyzer()
    analyzer.from_rdf_results(rdf.get_all_transactions())
    cycles = analyzer.find_cycles()
    assert any(len(c) == 3 for c in cycles)


def test_noisy_data_robustness() -> None:
    """Noisy Data: Bereinigung muss funktionieren."""
    from app.utils.test_data_generator import generate_noisy_data

    path = generate_noisy_data()
    rdf = RDFManager()
    rdf.load_from_csv(path)
    results = rdf.get_all_transactions()
    # Leere Zeilen wurden entfernt, Dubletten zusammengefasst
    assert len(results) >= 2


def test_agent_analysis() -> None:
    """Agent liefert Analyse-Output."""
    agent = ForensicAgent()
    cycles = [["A", "B", "C"]]
    result = agent.analyze(cycles, context="Steuer")
    assert isinstance(result, str)
    assert len(result) > 0
