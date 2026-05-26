from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models.user import User
from models.document import Document
from models.chat import ChatMessage
from schemas.chat import ChatRequest, ChatMessageResponse, ChatResponse
from services.auth_service import get_current_user
from services.openrouter_service import call_openrouter_chat

router = APIRouter(prefix="/documents", tags=["Chat"])

CHAT_SYSTEM_PROMPT = """You are a legal document assistant. The user has uploaded a legal document and you have access to its full text below. Answer the user's questions about this document accurately and in simple, plain language.

Rules:
- Only answer based on what is in the document. Do not make up information.
- If something is not covered in the document, say "This document does not mention that."
- Explain legal terms in simple language when they appear.
- Be concise — keep answers to 3–5 sentences unless the user asks for more detail.
- If the user asks you to explain a specific clause, quote the relevant text first, then explain.

DOCUMENT TEXT:
{extracted_text}"""


@router.post("/{doc_id}/chat", response_model=ChatResponse)
def chat_with_document(
    doc_id: int,
    data: ChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    if doc.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="You do not have access to this document.")

    # Get chat history
    history = db.query(ChatMessage).filter(
        ChatMessage.document_id == doc_id
    ).order_by(ChatMessage.created_at.asc()).all()

    # Build messages array
    messages = []
    for msg in history:
        messages.append({"role": msg.role, "content": msg.content})
    messages.append({"role": "user", "content": data.message})

    # Build system prompt with document text
    system_prompt = CHAT_SYSTEM_PROMPT.format(extracted_text=doc.extracted_text[:8000])

    try:
        ai_response = call_openrouter_chat(system_prompt, messages)
    except Exception as e:
        raise HTTPException(status_code=503, detail="AI chat service is temporarily unavailable.")

    # Save user message
    user_msg = ChatMessage(
        document_id=doc_id,
        user_id=current_user.id,
        role="user",
        content=data.message
    )
    db.add(user_msg)

    # Save assistant message
    assistant_msg = ChatMessage(
        document_id=doc_id,
        user_id=current_user.id,
        role="assistant",
        content=ai_response
    )
    db.add(assistant_msg)
    db.commit()
    db.refresh(assistant_msg)

    return ChatResponse(response=ai_response, message_id=assistant_msg.id)


@router.get("/{doc_id}/chat/history", response_model=list[ChatMessageResponse])
def get_chat_history(
    doc_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    if doc.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="You do not have access to this document.")

    messages = db.query(ChatMessage).filter(
        ChatMessage.document_id == doc_id
    ).order_by(ChatMessage.created_at.asc()).all()

    return messages
