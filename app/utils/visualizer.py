"""Visualizer – Pyvis-basierte interaktive Graph-Darstellung."""
from __future__ import annotations

import logging
import random
from pathlib import Path

import networkx as nx
from pyvis.network import Network

logger = logging.getLogger(__name__)

EXPORT_DIR = Path(__file__).resolve().parents[2] / "data" / "exports"

# Farbpalette
COLOR_NORMAL_NODE = "#97c2fc"
COLOR_CYCLE_NODE = "#ff6b6b"
COLOR_NORMAL_EDGE = "#848484"
COLOR_CYCLE_EDGE = "#ff0000"


def create_visual_graph(
    nx_graph: nx.DiGraph,
    cycles: list[list[str]] | None = None,
    title: str = "Graph-Analyse",
    height: str = "600px",
) -> Network:
    """Erzeugt ein Pyvis-Network aus einem NetworkX-DiGraph."""
    cycles = cycles or []
    cycle_nodes: set[str] = set()
    cycle_edges: set[tuple[str, str]] = set()

    for cycle in cycles:
        cycle_nodes.update(cycle)
        for i in range(len(cycle)):
            src = cycle[i]
            dst = cycle[(i + 1) % len(cycle)]
            cycle_edges.add((src, dst))

    net = Network(height=height, width="100%", directed=True, bgcolor="#ffffff")
    net.heading = title

    # Barnes-Hut Physik für Obsidian-Feel
    net.barnes_hut(
        gravity=-8000,
        central_gravity=0.3,
        spring_length=200,
        spring_strength=0.04,
        damping=0.09,
        overlap=0.5,
    )

    # Knoten
    for node in nx_graph.nodes():
        is_cycle = node in cycle_nodes
        size = 30 if is_cycle else 20
        color = COLOR_CYCLE_NODE if is_cycle else COLOR_NORMAL_NODE
        font = {"size": 16 if is_cycle else 12, "color": "#000000"}
        net.add_node(
            node,
            label=node,
            size=size,
            color=color,
            font=font,
            title=f"Knoten: {node}",
        )

    # Kanten
    for src, dst, data in nx_graph.edges(data=True):
        is_cycle = (src, dst) in cycle_edges
        weight = data.get("weight", 1)
        color = COLOR_CYCLE_EDGE if is_cycle else COLOR_NORMAL_EDGE
        width = 4 if is_cycle else 1
        net.add_edge(
            src,
            dst,
            value=weight,
            color=color,
            width=width,
            title=f"Betrag: {weight:,.0f}",
            arrows="to",
        )

    return net


def export_html(
    nx_graph: nx.DiGraph,
    cycles: list[list[str]] | None = None,
    filename: str = "graph.html",
) -> Path:
    """Exportiert den Graphen als interaktive HTML-Datei."""
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    path = EXPORT_DIR / filename
    net = create_visual_graph(nx_graph, cycles)
    net.write_html(str(path))
    logger.info("Exported Pyvis HTML to %s", path)
    return path


def generate_mermaid(nx_graph: nx.DiGraph, cycles: list[list[str]] | None = None) -> str:
    """Erzeugt Mermaid-Diagramm-Code für Chat-Ausgaben."""
    cycles = cycles or []
    cycle_nodes: set[str] = set()
    for cycle in cycles:
        cycle_nodes.update(cycle)

    lines = ["graph TD"]
    for src, dst, data in nx_graph.edges(data=True):
        weight = data.get("weight", 1)
        style = ":::cycle" if src in cycle_nodes and dst in cycle_nodes else ""
        lines.append(f'    {src.replace(" ", "_")}["{src}"] -->|{weight:,.0f}| {dst.replace(" ", "_")}["{dst}"]{style}')

    if cycle_nodes:
        lines.append("    classDef cycle fill:#ff6b6b,stroke:#ff0000,stroke-width:2px;")

    return "\n".join(lines)
