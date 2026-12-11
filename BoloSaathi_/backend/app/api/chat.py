from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database.connection import SessionLocal
from ..schemas.chat import ChatRequest, ChatResponse
from ..services.intent_handler import detect_intent
from ..services.scheme_retriever import retrieve_schemes, score_schemes
from ..services.response_builder import build_response
from ..services.conversation_manager import get_context, set_context
from ..database.models import Scheme

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/chat", response_model=ChatResponse, tags=["Chat"])
async def chat_endpoint(request: ChatRequest, db: Session = Depends(get_db)):
    message = (request.message or "").strip()
    if not message:
        raise HTTPException(status_code=400, detail="Message cannot be empty")

    intent = detect_intent(message)
    scored = score_schemes(message, db)
    schemes = retrieve_schemes(message, db)
    names_scheme = bool(scored) and scored[0][1]

    # A follow-up ("what documents are required?") keeps the previous scheme,
    # unless the message names a scheme of its own.
    # Without a conversation_id there is no server-side context to share.
    conversation_id = request.conversation_id
    if intent in {"documents", "benefits", "eligibility", "application"} and not names_scheme:
        context_id = request.context_scheme_id or (
            get_context(conversation_id) if conversation_id else None)
        if context_id:
            previous = db.query(Scheme).filter(Scheme.id == context_id).first()
            if previous:
                schemes = [previous]

    if schemes and conversation_id:
        set_context(conversation_id, schemes[0].id)

    reply, needs_clarification, scheme_ids, source_urls = build_response(
        intent=intent,
        schemes=schemes,
        language=request.language,
        original_message=message,
    )
    return ChatResponse(
        reply=reply,
        language=request.language,
        intent=intent,
        schemes=scheme_ids,
        needs_clarification=needs_clarification,
        source_urls=source_urls,
    )
