"""ReportGenerator – WeasyPrint HTML-to-PDF Berichte."""
from __future__ import annotations

import logging
from datetime import datetime
from pathlib import Path

from jinja2 import Template
from weasyprint import HTML

logger = logging.getLogger(__name__)

EXPORT_DIR = Path(__file__).resolve().parents[2] / "data" / "exports"

DEFAULT_TEMPLATE = """
<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <title>{{ title }}</title>
    <style>
        @page { size: A4; margin: 2cm; }
        body { font-family: 'DejaVu Sans', Arial, sans-serif; font-size: 11pt; line-height: 1.5; color: #333; }
        h1 { font-size: 20pt; color: #1a1a1a; border-bottom: 2px solid #333; padding-bottom: 8px; }
        h2 { font-size: 14pt; color: #333; margin-top: 24px; }
        .meta { font-size: 9pt; color: #666; margin-bottom: 16px; }
        .warning { background: #fff0f0; border-left: 4px solid #ff0000; padding: 12px; margin: 16px 0; }
        .ok { background: #f0fff0; border-left: 4px solid #00aa00; padding: 12px; margin: 16px 0; }
        table { width: 100%; border-collapse: collapse; margin-top: 12px; }
        th, td { border: 1px solid #ccc; padding: 8px; text-align: left; font-size: 10pt; }
        th { background: #f5f5f5; font-weight: bold; }
        tr:nth-child(even) { background: #fafafa; }
        .footer { margin-top: 40px; font-size: 8pt; color: #999; border-top: 1px solid #ddd; padding-top: 8px; }
        .cycle-list { font-family: monospace; background: #f8f8f8; padding: 8px; border-radius: 4px; }
    </style>
</head>
<body>
    <h1>{{ title }}</h1>
    <div class="meta">
        Erstellt: {{ timestamp }} <br>
        Engine: Graph-Intelligence-Plattform v{{ version }}
    </div>

    {% if cycles %}
    <div class="warning">
        <strong>⚠️ Zyklus erkannt!</strong> <br>
        Es wurden {{ cycles|length }} zirkuläre Abhängigkeit(en) gefunden.
        Dies kann auf Betrug, Deadlocks oder Engpässe hindeuten.
    </div>
    {% else %}
    <div class="ok">
        <strong>✅ Keine Zyklen gefunden.</strong> <br>
        Der Graph enthält keine zirkulären Abhängigkeiten.
    </div>
    {% endif %}

    <h2>Zyklus-Details</h2>
    {% if cycles %}
        {% for cycle in cycles %}
        <p><strong>Zyklus {{ loop.index }}:</strong></p>
        <div class="cycle-list">{{ cycle | join(' → ') }} → {{ cycle[0] }}</div>
        {% endfor %}
    {% else %}
        <p>Keine Zyklen vorhanden.</p>
    {% endif %}

    {% if sparql_results %}
    <h2>SPARQL-Ergebnisse</h2>
    <table>
        <tr>
            {% for key in sparql_results[0].keys() %}
            <th>{{ key }}</th>
            {% endfor %}
        </tr>
        {% for row in sparql_results %}
        <tr>
            {% for val in row.values() %}
            <td>{{ val }}</td>
            {% endfor %}
        </tr>
        {% endfor %}
    </table>
    {% endif %}

    <div class="footer">
        Vertraulich – Nur für autorisierte Personen. <br>
        Graph-Intelligence-Plattform | Generiert: {{ timestamp }}
    </div>
</body>
</html>
"""


class ReportGenerator:
    """Erzeugt PDF-Berichte aus Analyseergebnissen."""

    def __init__(self, template_html: str | None = None) -> None:
        self.template = Template(template_html or DEFAULT_TEMPLATE)

    def generate_pdf(
        self,
        cycles: list[list[str]],
        sparql_results: list[dict] | None = None,
        metadata: dict | None = None,
        filename: str = "report.pdf",
    ) -> Path:
        """Rendert HTML und konvertiert zu PDF."""
        EXPORT_DIR.mkdir(parents=True, exist_ok=True)
        path = EXPORT_DIR / filename

        meta = metadata or {}
        html_content = self.template.render(
            title=meta.get("title", "Graph-Analyse Bericht"),
            version=meta.get("version", "0.1.0"),
            timestamp=datetime.now().isoformat(),
            cycles=cycles,
            sparql_results=sparql_results or [],
        )

        HTML(string=html_content).write_pdf(str(path))
        logger.info("Generated PDF report: %s", path)
        return path
