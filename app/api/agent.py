"""Agno Agent – Forensischer Analyst für Graph-Anomalien.

HINWEIS: Agno benötigt ein explizit konfiguriertes Modell. Ohne Modell
(default OpenAI) wird ein API-Key verlangt. Diese Implementierung nutzt
einen lokalen Ollama-Fallback oder arbeitet im reinen Fallback-Modus.
"""
from __future__ import annotations

import logging
import os
from typing import Any

from app.core.graph_analyzer import GraphAnalyzer

logger = logging.getLogger(__name__)

FORENSIC_INSTRUCTIONS = [
    "Du bist ein forensischer Analyst mit Spezialisierung auf zirkuläre Abhängigkeiten.",
    "Analysiere die bereitgestellten Graphen auf Zyklen, Engpässe und Anomalien.",
    "Bewerte das Risiko jeder Entdeckung als niedrig, mittel oder hoch.",
    "Gib konkrete Handlungsempfehlungen.",
    "Verwende Markdown-Formatierung für Übersichtlichkeit.",
    "Wenn der Kontext IT-Deadlocks ist: Erkläre die technischen Auswirkungen.",
    "Wenn der Kontext Steuerbetrug ist: Erkläre die rechtlichen Implikationen.",
    "Wenn der Kontext Supply-Chain ist: Identifiziere den kritischen Pfad.",
]


def _analyze_cycles(context: str = "") -> str:
    """Tool: Analysiert Zyklen im aktuellen Graphen."""
    return f"Zyklusanalyse gestartet. Kontext: {context}"


def _explain_path(source: str, target: str) -> str:
    """Tool: Erklärt den kürzesten Pfad zwischen zwei Knoten."""
    return f"Pfadanalyse von {source} nach {target}."


def _generate_mermaid_summary(edges: list[dict[str, Any]]) -> str:
    """Tool: Erzeugt ein Mermaid-Diagramm aus Kanten."""
    lines = ["graph TD"]
    for edge in edges:
        src = edge.get("sender", "A").replace(" ", "_")
        dst = edge.get("receiver", "B").replace(" ", "_")
        amt = edge.get("amount", 0)
        lines.append(f'    {src}["{edge.get("sender", "A")}"] -->|{amt:,.0f}| {dst}["{edge.get("receiver", "B")}"]')
    return "\n".join(lines)


class ForensicAgent:
    """Wrapper um den Agno-Agenten mit forensischer Persona.

    Versucht zunächst, einen lokalen Ollama-Endpoint zu nutzen.
    Falls Ollama nicht verfügbar ist, arbeitet der Agent im
    Fallback-Modus mit regelbasierter Analyse.
    """

    def __init__(self) -> None:
        self.agent = None
        self._init_agno()

    def _init_agno(self) -> None:
        """Initialisiert den Agno-Agenten mit explizitem Modell."""
        try:
            from agno.agent import Agent

            # Versuche Ollama als lokales, kostenloses Modell
            try:
                from agno.models.ollama import Ollama
                model = Ollama(id="qwen2.5:latest")
                logger.info("Agno-Agent mit Ollama-Modell initialisiert.")
            except Exception as exc:
                logger.warning("Ollama nicht verfügbar (%s). Versuche OpenAILike...", exc)
                # Optional: OpenAILike für andere lokale Endpoints
                from agno.models.openai.like import OpenAILike
                base_url = os.getenv("OPENAI_LIKE_BASE_URL", "")
                api_key = os.getenv("OPENAI_LIKE_API_KEY", "")
                model_id = os.getenv("OPENAI_LIKE_MODEL_ID", "")
                if base_url and api_key and model_id:
                    model = OpenAILike(id=model_id, api_key=api_key, base_url=base_url)
                    logger.info("Agno-Agent mit OpenAILike-Modell initialisiert.")
                else:
                    raise RuntimeError("Kein LLM-Modell konfiguriert.")

            self.agent = Agent(
                model=model,
                instructions=FORENSIC_INSTRUCTIONS,
                markdown=True,
            )
        except Exception as exc:
            logger.warning("Agno LLM nicht verfügbar (%s). Fallback-Modus aktiv.", exc)

    def analyze(self, cycles: list[list[str]], context: str = "") -> str:
        """Führt eine Analyse durch und gibt den Agenten-Text zurück."""
        if not cycles:
            prompt = (
                f"Kontext: {context}\n"
                "Es wurden keine zirkulären Abhängigkeiten gefunden. "
                "Gibt es dennoch potenzielle Risiken oder Anomalien, die ich beachten sollte?"
            )
        else:
            cycle_text = "\n".join(
                f"Zyklus {i+1}: {' → '.join(c)} → {c[0]}"
                for i, c in enumerate(cycles)
            )
            prompt = (
                f"Kontext: {context}\n"
                f"Folgende Zyklen wurden entdeckt:\n{cycle_text}\n\n"
                "Analysiere diese Zyklen hinsichtlich Risiko, Ursache und Handlungsempfehlungen."
            )

        logger.info("Agent prompt length: %d chars", len(prompt))

        if self.agent is None:
            return self._fallback_analysis(cycles, context)

        try:
            response = self.agent.run(prompt)
            text = self._extract_response_text(response)
            if text:
                return text
            logger.warning("Agent lieferte leere Antwort. Fallback wird verwendet.")
            return self._fallback_analysis(cycles, context)
        except Exception as exc:
            logger.warning("Agent-Ausführung fehlgeschlagen (%s). Fallback wird verwendet.", exc)
            return self._fallback_analysis(cycles, context)

    def chat(self, message: str) -> str:
        """Freie Chat-Interaktion mit dem Agenten."""
        if self.agent is None:
            return f"[Fallback-Modus] Echo: {message}"
        try:
            response = self.agent.run(message)
            text = self._extract_response_text(response)
            if text:
                return text
            logger.warning("Agent lieferte leere Antwort. Fallback wird verwendet.")
            return f"[Fallback-Modus] Echo: {message}"
        except Exception as exc:
            logger.warning("Agent-Ausführung fehlgeschlagen (%s). Fallback wird verwendet.", exc)
            return f"[Fallback-Modus] Echo: {message}"

    @staticmethod
    def _extract_response_text(response: Any) -> str:
        """Extrahiert Text aus verschiedenen Agno-Response-Typen."""
        if hasattr(response, "content") and response.content:
            return str(response.content)
        if hasattr(response, "messages") and response.messages:
            for msg in reversed(response.messages):
                if hasattr(msg, "content") and msg.content:
                    return str(msg.content)
                if isinstance(msg, dict) and msg.get("content"):
                    return str(msg["content"])
        if hasattr(response, "text") and response.text:
            return str(response.text)
        return str(response) if response else ""

    @staticmethod
    def _fallback_analysis(cycles: list[list[str]], context: str) -> str:
        """Lokale Analyse ohne LLM-Backend."""
        lines = [f"## Analysebericht ({context})\n"]
        if not cycles:
            lines.append("**Ergebnis:** Keine zirkulären Abhängigkeiten erkannt.")
            lines.append("\n**Empfehlung:** Kontinuierliche Überwachung beibehalten.")
        else:
            lines.append(f"**⚠️ Warnung:** {len(cycles)} Zyklus(se) entdeckt!\n")
            for i, cycle in enumerate(cycles, 1):
                lines.append(f"**Zyklus {i}:** {' → '.join(cycle)} → {cycle[0]}")
                if len(cycle) <= 3:
                    lines.append("- **Risiko:** Hoch – Enger Kreis deutet auf koordiniertes Verhalten hin.")
                else:
                    lines.append("- **Risiko:** Mittel – Komplexer Zyklus erfordert vertiefte Prüfung.")
                lines.append("")
            lines.append("**Handlungsempfehlungen:**")
            lines.append("1. Quelldokumente der beteiligten Knoten prüfen.")
            lines.append("2. Transaktionsbeträge auf Auffälligkeiten analysieren.")
            lines.append("3. Bei IT-Deadlocks: Abhängigkeiten entkoppeln.")
            lines.append("4. Bei Steuerbetrug: Finanzbehörden informieren.")
        return "\n".join(lines)
