import logging
from fastapi import APIRouter, Depends, HTTPException
from src.api.models.response_models import HistoryResponse
from src.api.dependencies import get_agent

router = APIRouter()
logger = logging.getLogger("legal_ai_copilot_api")

@router.get("/history", response_model=HistoryResponse)
async def get_history(agent=Depends(get_agent)):
    """
    Returns the current session conversation history.
    - Response body: HistoryResponse
    """
    try:
        turns = agent.conversation_history if hasattr(agent, 'conversation_history') else []
        response = HistoryResponse(
            session_id="default",
            turns=turns,
            total_turns=len(turns)
        )
        logger.info("/api/history GET success")
        return response
    except Exception as e:
        logger.error(f"Internal error in /api/history GET: {e}")
        raise HTTPException(status_code=500, detail=str(e) or "Internal server error.")

@router.delete("/history")
async def clear_history(agent=Depends(get_agent)):
    """
    Clears the conversation history for the current session.
    - Returns: Confirmation message and session_id
    """
    try:
        if hasattr(agent, 'conversation_history'):
            agent.conversation_history = []
        logger.info("/api/history DELETE success")
        return {"message": "Conversation history cleared", "session_id": "default"}
    except Exception as e:
        logger.error(f"Internal error in /api/history DELETE: {e}")
        raise HTTPException(status_code=500, detail=str(e) or "Internal server error.")
