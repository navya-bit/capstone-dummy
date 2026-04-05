"""
Shared dependencies (agent singleton + DI function).
Extracted from main.py to break the circular import between main.py and routes/*.py.
"""
import logging
from fastapi import HTTPException

logger = logging.getLogger("legal_ai_copilot_api")

# Agent singleton — set during startup in main.py
agent_instance = None


def get_agent():
    """
    Dependency to provide the LegalAgent singleton to routes.
    Raises HTTP 503 if agent is not initialized.
    """
    if agent_instance is None:
        raise HTTPException(
            status_code=503,
            detail="Agent not initialized. Check Neo4j and ChromaDB."
        )
    return agent_instance
