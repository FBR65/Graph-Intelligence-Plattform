"""NiceGUI Hauptseite – Graph-Intelligence-Plattform UI."""
from __future__ import annotations

import asyncio
import logging
import time
from pathlib import Path

import pandas as pd
from nicegui import app, ui

from app.api.agent import ForensicAgent
from app.core.graph_analyzer import GraphAnalyzer
from app.core.rdf_manager import RDFManager
from app.utils.report_generator import ReportGenerator
from app.utils.test_data_generator import generate_all
from app.utils.visualizer import export_html

logger = logging.getLogger(__name__)

EXPORT_DIR = Path(__file__).resolve().parents[2] / "data" / "exports"

# Statische Dateien für Pyvis-Exporte bereitstellen
app.add_static_files("/exports", str(EXPORT_DIR))

# Globale Zustände (pro Session)
rdf_manager = RDFManager()
graph_analyzer = GraphAnalyzer()
forensic_agent = ForensicAgent()
report_generator = ReportGenerator()


def _refresh_graph() -> None:
    """Lädt RDF-Daten in den Analyzer und aktualisiert die Visualisierung."""
    results = rdf_manager.get_all_transactions()
    graph_analyzer.from_rdf_results(results)
    cycles = graph_analyzer.find_cycles()

    # Pyvis HTML als Datei exportieren
    export_html(graph_analyzer.nx_graph, cycles, filename="graph.html")

    # Zusammenfassung aktualisieren
    status_label.set_text(f"Status: {graph_analyzer.node_count()} Knoten, "
                          f"{graph_analyzer.edge_count()} Kanten, "
                          f"{len(cycles)} Zyklen")
    if cycles:
        status_label.classes("text-red-600 font-bold")
    else:
        status_label.classes("text-green-600")

    # Graph-Info-Panel aktualisieren
    _update_graph_info(cycles)


def _update_graph_info(cycles: list[list[str]]) -> None:
    """Aktualisiert das Info-Panel mit Graph-Details."""
    graph_info.clear()
    with graph_info:
        if cycles:
            ui.label(f"⚠️ {len(cycles)} Zyklus(se) gefunden").classes("text-red-600 font-bold")
            for i, cycle in enumerate(cycles, 1):
                cycle_str = " → ".join(cycle) + " → " + cycle[0]
                ui.label(f"Zyklus {i}: {cycle_str}").classes("text-sm")
        else:
            ui.label("✅ Keine Zyklen gefunden").classes("text-green-600")

        ui.separator()
        ui.label("Knoten:").classes("font-semibold text-sm")
        for node in sorted(graph_analyzer.nx_graph.nodes()):
            ui.label(f"• {node}").classes("text-sm ml-2")

        ui.separator()
        ui.label("Kanten:").classes("font-semibold text-sm")
        for src, dst, data in graph_analyzer.nx_graph.edges(data=True):
            weight = data.get("weight", 1)
            ui.label(f"• {src} → {dst} ({weight:,.0f})").classes("text-sm ml-2")


def open_graph_in_new_tab() -> None:
    """Öffnet den interaktiven Pyvis-Graph in einem neuen Tab."""
    ts = int(time.time())
    ui.run_javascript(f'window.open("/exports/graph.html?t={ts}", "_blank")')


async def handle_upload(e) -> None:
    """Verarbeitet CSV-Upload."""
    try:
        text = await e.file.text()
        temp_path = EXPORT_DIR / "upload.csv"
        temp_path.write_text(text, encoding="utf-8")
        rdf_manager.load_from_csv(temp_path)
        ui.notify(f"✅ CSV geladen: {e.file.name}", type="positive")
        _refresh_graph()
    except Exception as exc:
        ui.notify(f"❌ Fehler: {exc}", type="negative")
        logger.exception("Upload failed")


async def run_analysis() -> None:
    """Startet die Analyse und zeigt Agenten-Antwort (nicht-blockierend)."""
    cycles = graph_analyzer.find_cycles()
    context = context_input.value or "Allgemein"

    # Langlaufenden Agent-Aufruf in Thread auslagern, damit NiceGUI nicht "Connection lost" zeigt
    try:
        answer = await asyncio.to_thread(forensic_agent.analyze, cycles, context)
    except Exception as exc:
        logger.exception("Agent analysis failed")
        answer = f"[Fehler bei der Analyse: {exc}]"

    _append_chat_message("Forensic Agent", answer, sent=False)


async def send_chat_message() -> None:
    """Sendet eine Benutzer-Nachricht an den Agenten (nicht-blockierend)."""
    msg = chat_input.value.strip()
    if not msg:
        return
    chat_input.set_value("")
    _append_chat_message("User", msg, sent=True)

    try:
        answer = await asyncio.to_thread(forensic_agent.chat, msg)
    except Exception as exc:
        logger.exception("Agent chat failed")
        answer = f"[Fehler im Chat: {exc}]"

    _append_chat_message("Forensic Agent", answer, sent=False)


def _append_chat_message(name: str, text: str, sent: bool) -> None:
    """Fügt eine Nachricht zum Chat-Verlauf hinzu."""
    with chat_messages:
        ui.chat_message(text, name=name, sent=sent)
    # Auto-scroll zum Ende
    chat_scroll.scroll_to(percent=100)


def clear_graph() -> None:
    """Leert den Graphen."""
    rdf_manager.clear()
    graph_analyzer.nx_graph.clear()
    graph_info.clear()
    with graph_info:
        ui.label("Bitte laden Sie CSV-Daten hoch oder wählen Sie ein Test-Szenario.") \
            .classes("text-gray-500")
    status_label.set_text("Status: Leer")
    status_label.classes("text-gray-600")
    ui.notify("🗑️ Graph geleert", type="info")


def generate_report() -> None:
    """Erzeugt einen PDF-Bericht."""
    cycles = graph_analyzer.find_cycles()
    results = rdf_manager.get_all_transactions()
    path = report_generator.generate_pdf(
        cycles=cycles,
        sparql_results=results,
        metadata={"title": "Graph-Analyse Bericht", "version": "0.1.0"},
    )
    ui.notify(f"📄 Bericht erstellt: {path.name}", type="positive")


def load_test_data(scenario: str) -> None:
    """Lädt ein eingebautes Test-Szenario."""
    from app.utils import test_data_generator as tdg
    paths = {
        "it": tdg.generate_it_dependency(),
        "supply": tdg.generate_supply_chain(),
        "iam": tdg.generate_iam_permissions(),
        "noisy": tdg.generate_noisy_data(),
    }
    path = paths.get(scenario)
    if path:
        rdf_manager.load_from_csv(path)
        ui.notify(f"🧪 Testdaten geladen: {path.name}", type="positive")
        _refresh_graph()


# ------------------------------------------------------------------ #
# Layout
# ------------------------------------------------------------------ #
@ui.page("/")
def main_page() -> None:
    ui.page_title("Graph-Intelligence-Plattform")
    ui.add_head_html("""
        <style>
            .graph-container { height: 600px; border: 1px solid #e5e7eb; border-radius: 8px; overflow: hidden; }
            .chat-scroll { height: 300px; border: 1px solid #e5e7eb; border-radius: 8px; padding: 8px; overflow-y: auto; }
        </style>
    """)

    with ui.header().classes("bg-slate-800 text-white p-4"):
        ui.label("🔍 Graph-Intelligence-Plattform").classes("text-xl font-bold")

    with ui.row().classes("w-full p-4 gap-4"):
        # Linke Spalte (1/3)
        with ui.column().classes("w-1/3 gap-4"):
            ui.label("📁 Datenimport").classes("text-lg font-semibold")
            ui.upload(on_upload=handle_upload, max_file_size=5_000_000) \
                .props("accept=.csv").classes("w-full")

            ui.separator()

            ui.label("🧪 Test-Szenarien").classes("text-lg font-semibold")
            with ui.row().classes("gap-2 flex-wrap"):
                ui.button("IT-Deadlock", on_click=lambda: load_test_data("it")).props("outline")
                ui.button("Supply-Chain", on_click=lambda: load_test_data("supply")).props("outline")
                ui.button("IAM-Eskalation", on_click=lambda: load_test_data("iam")).props("outline")
                ui.button("Noisy Data", on_click=lambda: load_test_data("noisy")).props("outline")

            ui.separator()

            ui.label("🤖 Analyse").classes("text-lg font-semibold")
            global context_input
            context_input = ui.input(
                label="Kontext (z.B. IT, Logistik)",
                value="Allgemein",
            ).classes("w-full")
            ui.button("🔎 Analyse starten", on_click=run_analysis).classes("w-full bg-blue-600 text-white")
            ui.button("📄 Bericht generieren", on_click=generate_report).classes("w-full")
            ui.button("🗑️ Graph leeren", on_click=clear_graph).classes("w-full")

            ui.separator()

            ui.label("💬 Chat mit Agent").classes("text-lg font-semibold")
            global chat_scroll, chat_messages, chat_input
            chat_scroll = ui.scroll_area().classes("chat-scroll w-full")
            with chat_scroll:
                chat_messages = ui.column().classes("w-full gap-2")
            with ui.row().classes("w-full gap-2"):
                chat_input = ui.input(
                    placeholder="Frage stellen...",
                ).classes("flex-grow")
                chat_input.on("keydown.enter", send_chat_message)
                ui.button("➤", on_click=send_chat_message).props("round dense")

        # Rechte Spalte (2/3)
        with ui.column().classes("w-2/3 gap-4"):
            ui.label("🕸️ Graph-Visualisierung").classes("text-lg font-semibold")
            global status_label
            status_label = ui.label("Status: Leer").classes("text-gray-600")

            ui.button("🔗 Interaktiven Graph öffnen", on_click=open_graph_in_new_tab) \
                .classes("w-full bg-emerald-600 text-white")

            global graph_info
            graph_info = ui.column().classes("graph-container w-full p-4 bg-white")
            with graph_info:
                ui.label("Bitte laden Sie CSV-Daten hoch oder wählen Sie ein Test-Szenario.") \
                    .classes("text-gray-500")

    with ui.footer().classes("bg-slate-100 text-slate-600 p-2 text-xs text-center"):
        ui.label("Graph-Intelligence-Plattform v0.1.0 | Reiner Python-Stack | RDFLib + NetworkX + NiceGUI")


def start() -> None:
    """Startet die NiceGUI-Anwendung."""
    ui.run(title="Graph-Intelligence-Plattform", port=8080, reload=False)
