"""
A18 RAG RADAR — Pilot RAG API Contract v1.0

Read-only Flask integration adapter.

Does not:
- modify pilot evidence;
- modify EvaluatorOracle;
- create audit verdicts;
- write files.
"""

from __future__ import annotations

from flask import jsonify

from modules.a18_rag_radar.pilot_rag_service import (
    get_pilot_status,
)


def register_pilot_rag_api(app) -> None:
    """Register read-only pilot status endpoint."""

    @app.get("/api/rag/pilot")
    def pilot_status():
        return jsonify(get_pilot_status())
