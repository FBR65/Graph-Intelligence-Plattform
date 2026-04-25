# Graph-Intelligence-Plattform

Eine Python-basierte Plattform zur Aufdeckung zirkulaerer Abhaengigkeiten in gerichteten Graphen. Das System unterstuetzt die Analyse von IT-Deadlocks, Supply-Chain-Engpaessen und IAM-Privilege-Escalation-Szenarien durch eine Kombination aus semantischer Datenmodellierung, Graph-Analyse und kuenstlicher Intelligenz.

## Funktionsumfang

- **Zyklus-Erkennung**: Identifizierung zirkulaerer Abhaengigkeiten in gerichteten Graphen mittels NetworkX-Algorithmen
- **Semantische Datenmodellierung**: RDF-basierte Triple-Store-Verwaltung mit SPARQL-Query-Unterstuetzung
- **Datenbereinigung**: Automatische Normalisierung, Deduplizierung und Validierung von CSV-Importen
- **KI-gestuetzte Analyse**: Integrierter Forensic-Agent auf Basis von Agno mit lokalem Ollama-Modell und regelbasiertem Fallback
- **Interaktive Visualisierung**: Pyvis-basierte Graph-Darstellung mit Zyklus-Highlighting und Barnes-Hut-Physik
- **PDF-Reporting**: WeasyPrint-basierte Berichtserstellung mit Jinja2-Templating
- **Web-Oberflaeche**: NiceGUI-basierte Bedienoberflaeche mit CSV-Upload, Chat-Interface und Steuerungselementen

## Technologie-Stack

| Komponente | Technologie | Version |
|------------|-------------|---------|
| Semantic Data Layer | RDFLib | >= 7.0 |
| Graph Analysis | NetworkX | >= 3.2 |
| AI Agent | Agno | >= 1.0 |
| Web UI | NiceGUI | >= 2.0 |
| Visualization | Pyvis | >= 0.3 |
| Data Cleaning | Pandas + NumPy | >= 2.0 / >= 1.26 |
| Scientific Computing | SciPy | >= 1.12 |
| Reporting | WeasyPrint | >= 62.0 |
| Templating | Jinja2 | >= 3.1 |
| Package Manager | uv | empfohlen |

## Systemanforderungen

- Python >= 3.12
- uv (empfohlener Package Manager) oder pip
- Optional: Ollama (fuer lokale LLM-Ausfuehrung, Modell `qwen2.5:latest`)

## Installation

### Mit uv (empfohlen)

```bash
uv sync
```

### Mit pip

```bash
pip install -e ".[dev]"
```

### Ollama-Modell einrichten (optional)

Fuer die KI-gestuetzte Analyse wird ein lokales Ollama-Modell empfohlen:

```bash
ollama pull qwen2.5:latest
```

Falls kein Ollama verfuegbar ist, arbeitet der Agent automatisch im regelbasierten Fallback-Modus.

## Nutzung

### Web-Oberflaeche starten

```bash
uv run python main.py
```

Die Anwendung ist anschliessend unter folgenden Adressen erreichbar:
- http://localhost:8080
- http://192.168.122.1:8080 (virtuelle Netzwerkschnittstelle)
- http://192.168.178.58:8080 (LAN-Schnittstelle)

### Bedienung der Web-Oberflaeche

1. **Datenimport**: Laden Sie eine CSV-Datei mit den Spalten `Absender`, `Empfaenger` und `Betrag` hoch, oder waehlen Sie eines der integrierten Test-Szenarien
2. **Graph-Visualisierung**: Der Graph wird als interaktives Info-Panel dargestellt. Ueber den Button "Interaktiven Graph oeffnen" kann die Pyvis-Visualisierung in einem neuen Browser-Tab geoeffnet werden
3. **Analyse**: Geben Sie einen Kontext ein (z.B. "IT", "Logistik") und starten Sie die Analyse. Der Forensic-Agent bewertet Zyklen hinsichtlich Risiko und gibt Handlungsempfehlungen
4. **Chat**: Stellen Sie dem Agenten gezielte Fragen zu den Analyseergebnissen
5. **Bericht**: Erzeugen Sie einen PDF-Bericht mit allen Ergebnissen

### Programmatische Nutzung

```python
from app.core.rdf_manager import RDFManager
from app.core.graph_analyzer import GraphAnalyzer
from app.core.data_cleaner import DataCleaner

# RDF-Graph initialisieren
rdf = RDFManager()

# CSV laden und bereinigen
df = DataCleaner.load_csv("data/test_scenarios/supply_chain.csv")
rdf.load_from_dataframe(df)

# Graph analysieren
analyzer = GraphAnalyzer()
analyzer.from_rdf_results(rdf.get_all_transactions())
cycles = analyzer.find_cycles()

# Ergebnisse auswerten
if cycles:
    print(f"Gefundene Zyklen: {len(cycles)}")
    for i, cycle in enumerate(cycles, 1):
        print(f"  Zyklus {i}: {' -> '.join(cycle)} -> {cycle[0]}")
else:
    print("Keine zirkulaeren Abhaengigkeiten erkannt.")
```

## Architektur

```
+--------------------------------------------------+
|  UI Layer (NiceGUI)                              |
|  CSV-Upload | Graph-Info-Panel | Chat-Agent      |
+--------------------------------------------------+
|  Service Layer (Agno)                            |
|  Forensischer Analyst mit Ollama/Fallback        |
+--------------------------------------------------+
|  Core Layer                                      |
|  RDFManager | GraphAnalyzer | DataCleaner         |
+--------------------------------------------------+
|  Utils                                           |
|  Pyvis-Visualizer | PDF-ReportGenerator         |
+--------------------------------------------------+
```

### Kernkomponenten

#### RDFManager (`app/core/rdf_manager.py`)
- In-Memory RDF Triple-Store auf Basis von RDFLib
- Namespace-Verwaltung unter `http://betrugserkennung.de/tax#`
- SPARQL-Query-Unterstuetzung
- Import/Export im Turtle-Format
- Automatische CSV-Integration mit DataCleaner

#### GraphAnalyzer (`app/core/graph_analyzer.py`)
- NetworkX-basierte Analyse gerichteter Graphen
- Zyklus-Erkennung mittels `simple_cycles`
- Pfadanalyse (gewichtet und ungewichtet)
- Centrality-Metriken (PageRank, Betweenness)
- Subgraph-Extraktion fuer Zyklus-Visualisierung

#### DataCleaner (`app/core/data_cleaner.py`)
- Schema-Validierung (Pflichtspalten: Absender, Empfaenger, Betrag)
- Name-Normalisierung (Trim, Title-Case)
- Entfernung unvollstaendiger Datensaetze
- Deduplizierung durch Aggregation (Summierung der Betraege)

#### ForensicAgent (`app/api/agent.py`)
- Agno-basierter Agent mit forensischer Persona
- Explizite Ollama-Modell-Konfiguration (`qwen2.5:latest`)
- Regelbasierter Fallback-Modus bei Nichtverfuegbarkeit des LLM
- Extraktion von Antworttext aus verschiedenen Response-Typen

#### Visualizer (`app/utils/visualizer.py`)
- Pyvis-basierte interaktive Graph-Darstellung
- Barnes-Hut-Physik fuer automatisches Layout
- Zyklus-Highlighting (rote Knoten und Kanten)
- Mermaid-Diagramm-Generierung fuer Textausgaben

#### ReportGenerator (`app/utils/report_generator.py`)
- WeasyPrint-basierte HTML-to-PDF-Konvertierung
- Jinja2-Templating mit anpassbarem Layout
- Tabellarische Darstellung von SPARQL-Ergebnissen
- Zeitstempel und Metadaten-Verwaltung

## Test-Szenarien

Die Plattform enthaelt vier integrierte Test-Szenarien:

| Szenario | Datei | Beschreibung |
|----------|-------|--------------|
| IT-Deadlock | `it_dependency.csv` | Auth-Service -> Datenbank -> LDAP-Server -> Auth-Service |
| Supply-Chain | `supply_chain.csv` | Rohstofflieferant -> Schmelze -> Fabrik -> Lager -> Rohstofflieferant |
| IAM-Eskalation | `iam_permissions.csv` | Admin-Rolle -> User-Rolle -> Guest-Rolle -> Admin-Rolle |
| Noisy Data | `noisy_data.csv` | Unsaubere Daten mit Case-Fehlern, Dubletten und fehlenden Werten |

## Tests ausfuehren

```bash
uv run pytest tests/ -v
```

Das Test-Suite umfasst 18 Tests:

- **DataCleaner**: Normalisierung, Entfernung unvollstaendiger Datensaetze, Deduplizierung, Schema-Validierung, Pipeline-Integration
- **GraphAnalyzer**: Zyklus-Erkennung, Pfadanalyse, PageRank, Betweenness-Centrality
- **RDFManager**: Transaktionshinzufuegung, DataFrame-Import, TTL-Export/Import, Leerung
- **Integration**: Vollstaendige Pipeline-Tests fuer Supply-Chain und IT-Deadlock, Robustheitstests mit verrauschten Daten, Agent-Analyse

## Verzeichnisstruktur

```
.
├── app/
│   ├── api/
│   │   └── agent.py              # Agno Forensic Agent
│   ├── core/
│   ��   ├── data_cleaner.py       # CSV-Bereinigung
│   │   ├── graph_analyzer.py     # NetworkX-Analyse
│   │   └── rdf_manager.py        # RDFLib Triple-Store
│   ├── templates/
│   │   └── report_template.html  # WeasyPrint-Template
│   ├── ui/
│   │   └── main_page.py          # NiceGUI-Hauptseite
│   └── utils/
│       ├── report_generator.py   # PDF-Berichte
│       ├── test_data_generator.py # Test-Szenarien
│       └── visualizer.py         # Pyvis-Visualisierung
├── data/
│   ├── db/                       # RDF-Datenbank-Dateien
│   ├── exports/                  # Pyvis-HTML und PDF-Berichte
│   └── test_scenarios/           # CSV-Testdaten
├── plans/
│   └── IMPLEMENTATION_PLAN.md    # Implementierungsplan
├── tests/                        # pytest-Test-Suite
├── main.py                       # Einstiegspunkt
├── pyproject.toml                # Projekt-Konfiguration
└── README.md                     # Diese Datei
```

## Konfiguration

Umgebungsvariablen koennen in einer `.env`-Datei hinterlegt werden:

```bash
# Optional: Alternatives LLM-Backend (OpenAILike)
OPENAI_LIKE_BASE_URL=https://api.example.com/v1
OPENAI_LIKE_API_KEY=sk-...
OPENAI_LIKE_MODEL_ID=model-name
```

## Lizenz

MIT License
