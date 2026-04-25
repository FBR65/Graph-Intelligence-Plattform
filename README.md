# Graph-Intelligence-Plattform

Python-basierte Plattform zur Aufdeckung zirkulärer Abhängigkeiten

## Technologie-Stack

| Komponente | Technologie |
|------------|-------------|
| Semantic Data Layer | [RDFLib](https://rdflib.readthedocs.io/) |
| Graph Analysis | [NetworkX](https://networkx.org/) |
| AI Agent | [Agno](https://docs.agno.com/) |
| Web UI | [NiceGUI](https://nicegui.io/) |
| Visualization | [Pyvis](https://pyvis.readthedocs.io/) |
| Data Cleaning | [Pandas](https://pandas.pydata.org/) + NumPy |
| Reporting | [WeasyPrint](https://weasyprint.org/) |

## Installation

```bash
# Mit uv (empfohlen)
uv sync

# Oder klassisch
pip install -e ".[dev]"
```

## Nutzung

### Web-UI starten
```bash
uv run python main.py
```
Die Anwendung ist dann unter `http://localhost:8080` erreichbar.

### Testdaten generieren
```python
from app.utils.test_data_generator import generate_all
generate_all()
```

### Programmatische Nutzung
```python
from app.core.rdf_manager import RDFManager
from app.core.graph_analyzer import GraphAnalyzer

rdf = RDFManager()
rdf.load_from_csv("data/test_scenarios/vat_carousel.csv")

analyzer = GraphAnalyzer()
analyzer.from_rdf_results(rdf.get_all_transactions())
cycles = analyzer.find_cycles()
print(f"Gefundene Zyklen: {cycles}")
```

## Tests

```bash
uv run pytest tests/ -v
```

## Architektur

```
┌─────────────────────────────────────────┐
│  UI Layer (NiceGUI)                     │
│  CSV-Upload | SPARQL-Query | Chat-Agent │
├─────────────────────────────────────────┤
│  Service Layer (Agno)                   │
│  Forensischer Analyst mit Tools           │
├─────────────────────────────────────────┤
│  Core Layer                               │
│  RDFManager | GraphAnalyzer | DataCleaner │
├─────────────────────────────────────────┤
│  Utils                                    │
│  Pyvis-Visualizer | PDF-ReportGenerator │
└─────────────────────────────────────────┘
```

## Lizenz

MIT
