# Implementierungsplan: Graph-Intelligence-Plattform

## 1. Zusammenfassung

Aufbau einer Python-basierten Graph-Intelligence-Plattform zur Aufdeckung zirkulärer Abhängigkeiten (z. B. USt-Karusselle, IT-Deadlocks, Supply-Chain-Engpässe). Das System nutzt RDFLib für semantische Datenmodellierung, NetworkX für Graph-Algorithmen, Agno für KI-gesteuerte Analyse, NiceGUI als Web-Interface und Pyvis für interaktive Visualisierungen.

## 2. Technologie-Stack

| Komponente | Technologie | Zweck |
|------------|-------------|-------|
| Semantic Data Layer | `rdflib` | RDF-Triple-Store, SPARQL-Abfragen |
| Graph Analysis | `networkx` | Zyklen, Pfade, Centrality, PageRank |
| AI Agent | `agno` | LLM-gesteuerte Analyse & Erklärung |
| Web UI | `nicegui` | Browser-basierte Bedienoberfläche |
| Visualization | `pyvis` | Interaktive Graph-Darstellung |
| Data Cleaning | `pandas`, `numpy` | CSV-Import, Normalisierung, Deduplizierung |
| Reporting | `weasyprint` | PDF-Berichtsgenerierung |
| Testing | `pytest` | Unit- & Integrationstests |

## 3. Verzeichnisstruktur

```
graph-intelligence-plattform/
├── app/
│   ├── core/
│   │   ├── __init__.py
│   │   ├── rdf_manager.py      # RDFLib: Triple-Store, SPARQL, Import/Export (.ttl)
│   │   ├── graph_analyzer.py   # NetworkX: Zyklen, Pfade, Metriken
│   │   └── data_cleaner.py     # Pandas: CSV-Parsing, Normalisierung, Deduplizierung
│   ├── api/
│   │   ├── __init__.py
│   │   └── agent.py            # Agno: Agent-Definition, Tools, Persona
│   ├── ui/
│   │   ├── __init__.py
│   │   ├── components.py       # NiceGUI: Wiederverwendbare UI-Elemente
│   │   └── main_page.py        # NiceGUI: Hauptlayout, Event-Handler
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── visualizer.py       # Pyvis: Graph-zu-HTML Konvertierung
│   │   ├── report_generator.py # WeasyPrint: HTML-to-PDF Berichte
│   │   └── test_data_generator.py # Szenario-Daten (IT, Logistik, IAM)
│   └── templates/
│       └── report_template.html # Jinja2-Template für PDF-Berichte
├── data/
│   ├── db/                     # SQLite-Rohdaten (optional)
│   ├── exports/                # Generierte .ttl Akten
│   └── test_scenarios/         # CSV-Testdaten
├── tests/
│   ├── __init__.py
│   ├── test_rdf_manager.py
│   ├── test_graph_analyzer.py
│   ├── test_data_cleaner.py
│   └── test_agent.py
├── main.py                     # Einstiegspunkt
├── pyproject.toml              # Projekt-Metadaten & Dependencies
├── requirements.txt            # Pinned Dependencies
└── .env                        # API-Keys (Agno/LLM)
```

## 4. Phasenplan

### Phase 1: Projekt-Setup & Abhängigkeiten
- [ ] `pyproject.toml` erweitern mit allen Dependencies
- [ ] Verzeichnisstruktur anlegen
- [ ] `.env`-Template erstellen
- [ ] `pytest`-Konfiguration
- [ ] README mit Installationsanleitung

**Dependencies:**
```toml
dependencies = [
    "rdflib>=7.0",
    "networkx>=3.2",
    "pandas>=2.0",
    "numpy>=1.26",
    "agno>=1.0",
    "nicegui>=2.0",
    "pyvis>=0.3",
    "weasyprint>=62.0",
    "jinja2>=3.1",
    "python-dotenv>=1.0"
]
```

### Phase 2: Core Layer – RDFManager
- [ ] Klasse `RDFManager` implementieren
  - [ ] Namespace-Definition (`http://betrugserkennung.de/tax#` bzw. generisch)
  - [ ] `add_transaction(sender, receiver, amount, **attrs)`
  - [ ] `load_from_csv(csv_path)` – Integration mit DataCleaner
  - [ ] `query(sparql: str) -> List[ResultRow]`
  - [ ] `export_ttl(path)` / `import_ttl(path)`
  - [ ] `clear()`
- [ ] Unit-Tests für SPARQL-Abfragen

### Phase 3: Core Layer – GraphAnalyzer
- [ ] Klasse `GraphAnalyzer` implementieren
  - [ ] `from_rdf_results(results)` – RDF → NetworkX DiGraph
  - [ ] `find_cycles() -> List[List[str]]`
  - [ ] `find_path(source, target) -> List[str]`
  - [ ] `calculate_centrality() -> Dict[str, float]` (PageRank, Betweenness)
  - [ ] `get_subgraph(nodes) -> nx.DiGraph`
- [ ] Unit-Tests für Zyklen- und Pfad-Erkennung

### Phase 4: Core Layer – DataCleaner
- [ ] Klasse `DataCleaner` implementieren
  - [ ] `normalize_names(df)` – Case-Insensitive, Strip, Title-Case
  - [ ] `remove_incomplete(df)` – Drop NaN in Sender/Receiver
  - [ ] `deduplicate(df)` – Groupby + Aggregate (Summe der Beträge)
  - [ ] `validate_schema(df)` – Prüfung auf Pflichtspalten
- [ ] Unit-Tests mit "noisy data" (Case-Fehler, Dubletten, Missing Values)

### Phase 5: Utils – Testdaten-Generator
- [ ] `generate_test_scenarios()`
  - [ ] `it_dependency.csv` – IT-Deadlock (Auth → DB → LDAP → Auth)
  - [ ] `supply_chain.csv` – Logistik-Engpass (Rohstoff → Schmelze → Fabrik → Lager)
  - [ ] `iam_permissions.csv` – Privilege Escalation (Zyklus in Berechtigungen)
  - [ ] `noisy_data.csv` – Unsaubere Daten für Robustheitstests
- [ ] Speicherung in `data/test_scenarios/`

### Phase 6: Service Layer – Agno Agent
- [ ] `analyze_and_explain_cycles(vat_id: str) -> dict`
  - [ ] Ruft GraphAnalyzer auf
  - [ ] Erzeugt Mermaid-Code für Chat-Ausgabe
  - [ ] Gibt strukturierte Antwort mit Zyklen, Pfaden, Risiko-Einschätzung
- [ ] Agent-Persona definieren:
  - [ ] „Du bist ein forensischer Analyst…“
  - [ ] Instruktionen für kontextspezifische Antworten (IT vs. Steuer)
- [ ] Tool-Integration in Agno

### Phase 7: UI Layer – NiceGUI
- [ ] `main_page.py` – Zwei-Spalten-Layout:
  - [ ] **Linke Spalte (1/3):**
    - [ ] CSV-Upload-Komponente (`ui.upload`)
    - [ ] SPARQL-Query-Eingabefeld (`ui.textarea`)
    - [ ] Aktions-Buttons: „Analyse starten“, „Graph leeren“, „Bericht generieren“
    - [ ] Agno-Agent Chat-Output (`ui.chat_message`)
  - [ ] **Rechte Spalte (2/3):**
    - [ ] IFrame für Pyvis-Visualisierung (`ui.html`)
    - [ ] Status-Anzeige
- [ ] Event-Handler für Upload → DataCleaner → RDFManager → Visualisierung

### Phase 8: Visualisierung – Pyvis-Integration
- [ ] `create_visual_graph()`
  - [ ] NetworkX → Pyvis Übersetzung
  - [ ] Farb-Codierung: Sender (blau), Empfänger (rot)
  - [ ] Zyklus-Highlighting: Knoten in Zyklen → rot, groß, fett; Kanten → dick, rot
  - [ ] Physik-Simulation (Barnes-Hut) für „Obsidian-Feel“
  - [ ] HTML-Export mit Cache-Busting (`?v=random`)
- [ ] `generate_mermaid(subgraph) -> str` – Für Chat-Ausgabe

### Phase 9: Reporting – PDF-Generator
- [ ] `ReportGenerator` Klasse
  - [ ] Jinja2-Template (`report_template.html`) mit:
    - [ ] Header (Titel, Vertraulichkeitsvermerk)
    - [ ] Zusammenfassungs-Box (rote Warnung bei Zyklen)
    - [ ] Tabellen: Zyklen-Details, SPARQL-Results
    - [ ] Audit-Informationen (Datum, Engine-Versionen)
    - [ ] Footer
  - [ ] `generate_pdf(cycles, sparql_results, metadata) -> Path`
  - [ ] WeasyPrint HTML → PDF Konvertierung

### Phase 10: Integration & End-to-End-Tests
- [ ] `main.py` – App-Start (`ui.run`)
- [ ] End-to-End-Test:
  1. [ ] Upload `it_dependency.csv`
  2. [ ] Prüfung: Graph zeigt 3-Knoten-Zyklus
  3. [ ] Agno-Agent erklärt Deadlock
  4. [ ] PDF-Bericht wird generiert
- [ ] Performance-Test mit 10.000+ Knoten
- [ ] Dokumentation finalisieren

## 5. Architektur-Diagramm

```mermaid
flowchart TB
    subgraph UI["UI Layer (NiceGUI)"]
        U1["CSV Upload"]
        U2["SPARQL Eingabe"]
        U3["Chat / Agent Output"]
        U4["Pyvis IFrame"]
    end

    subgraph Service["Service Layer (Agno)"]
        S1["Agent Persona"]
        S2["Tool: analyze_cycles"]
        S3["Tool: explain_path"]
    end

    subgraph Core["Core Layer"]
        C1["RDFManager (RDFLib)"]
        C2["GraphAnalyzer (NetworkX)"]
        C3["DataCleaner (Pandas)"]
    end

    subgraph Utils["Utils"]
        V1["Visualizer (Pyvis)"]
        R1["ReportGenerator (WeasyPrint)"]
        T1["TestDataGenerator"]
    end

    U1 --> C3
    C3 --> C1
    C1 --> C2
    C2 --> V1
    V1 --> U4
    C2 --> S2
    S2 --> S1
    S1 --> U3
    C2 --> R1
    R1 --> U3
    T1 --> C3
```

## 6. Wichtige Design-Entscheidungen

1. **Keine externe DB (Neo4j ausgeschlossen):** RDFLib hält den Graphen im Speicher. Für Persistenz wird SQLite oder `.ttl` Export genutzt.
2. **Kein Obsidian:** Statt Markdown-Dateien wird ein HTML/PDF-Bericht generiert.
3. **Reiner Python-Stack:** Alle Dependencies sind pip-installierbar und benötigen keine Softwarekatalog-Genehmigung.
4. **Modularität:** Core-Layer kennt weder NiceGUI noch Agno. UI und Agent sind austauschbar.
5. **Buzzword-Compliance:** RDF, SPARQL, Graph-Topologie-Algorithmen, semantische Datenstrukturen – alles im Standard-Python-Stack.

## 7. Nächste Schritte

1. Phase 1 ausführen (Setup)
2. Parallel Phase 2 & 3 beginnen (Core Layer)
3. Testdaten (Phase 5) früh bereitstellen für kontinuierliches Testen
4. UI (Phase 7) iterativ aufbauen, sobald Core stabil ist
