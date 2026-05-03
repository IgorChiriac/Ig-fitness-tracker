from fastapi import APIRouter, Depends, HTTPException
from typing import Optional
import uuid
from datetime import datetime
from app.models import ChatRequest, ChatResponse, ChatMessage
from app.services.claude_service import claude_service
from app.services.firebase_service import firebase_service

router = APIRouter(prefix="/chat", tags=["chat"])

async def get_current_user(authorization: Optional[str] = None) -> str:
    """Extract user ID from auth header"""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Unauthorized")
    user_id = authorization.replace("Bearer ", "")
    return user_id

@router.post("/message")
async def send_message(request: ChatRequest, user_id: str = Depends(get_current_user)) -> ChatResponse:
    """Send a message to Claude with health context"""
    try:
        # Get or create session (use user_id as session for simplicity, could be enhanced)
        session_id = f"session_{user_id}"

        # Send message to Claude
        response, context_used = claude_service.chat(user_id, request.message, request.include_context)

        # Save user message
        user_msg = ChatMessage(role="user", content=request.message)
        firebase_service.save_chat_message(user_id, session_id, user_msg)

        # Save assistant response
        assistant_msg = ChatMessage(role="assistant", content=response)
        firebase_service.save_chat_message(user_id, session_id, assistant_msg)

        return ChatResponse(
            response=response,
            context_used=context_used
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/history")
async def get_chat_history(limit: int = 50, user_id: str = Depends(get_current_user)):
    """Get chat history"""
    try:
        session_id = f"session_{user_id}"
        history = firebase_service.get_chat_history(user_id, session_id, limit=limit)

        return {
            "messages": history,
            "total_messages": len(history)
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/session")
async def create_session(user_id: str = Depends(get_current_user)):
    """Create a new chat session"""
    try:
        session_id = f"session_{uuid.uuid4()}"
        firebase_service.create_chat_session(user_id, session_id)

        return {
            "session_id": session_id,
            "created_at": datetime.utcnow().isoformat()
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
